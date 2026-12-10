"""AI explanation layer. Cached by fingerprint; secrets redacted; falls back to templates.
Uses the Claude API only if ANTHROPIC_API_KEY is set; otherwise offline template (labelled)."""
import json, os, re

TEMPLATES = {
 "cs.python.eval-injection": ("User-controlled text reaches eval(), so an attacker can run arbitrary Python.", "Remote code execution on your server.", "Parse data with ast.literal_eval() or json.loads() instead of eval().", "value = ast.literal_eval(user_input)"),
 "cs.python.shell-injection": ("A shell command is built from input and run with shell=True.", "An attacker can append commands (e.g. '; rm -rf').", "Pass a list of arguments and drop shell=True.", "subprocess.run(['ping', '-c', '1', host], check=True)"),
 "cs.python.sql-string-concat": ("The SQL query is assembled by joining strings with user input.", "SQL injection can leak or delete the whole database.", "Use parameterised queries.", "cur.execute('SELECT * FROM users WHERE name = ?', (name,))"),
 "cs.python.yaml-unsafe-load": ("yaml.load() without a safe loader can build arbitrary Python objects.", "Malicious YAML can execute code.", "Use yaml.safe_load().", "data = yaml.safe_load(text)"),
 "cs.python.weak-hash": ("MD5/SHA-1 are broken for security use.", "Hashes can be forged or cracked quickly.", "Use SHA-256, or bcrypt/argon2 for passwords.", "hashlib.sha256(data).hexdigest()"),
 "cs.flask.debug-enabled": ("Flask debug mode is switched on.", "The Werkzeug debugger can give attackers a shell.", "Set debug=False (or use an env flag) in production.", "app.run(debug=False)"),
 "cs.js.eval": ("eval() runs a string as code.", "Code injection in the browser or Node.", "Use JSON.parse() or a proper parser.", "const v = JSON.parse(input)"),
}

def redact(s: str) -> str:
    s = re.sub(r"AKIA[0-9A-Z]{16}", "AKIA****REDACTED", s)
    return re.sub(r"(['\"])[^'\"\s]{6,}(['\"])", r"\1****\2", s) if re.search(r"(?i)(password|secret|token|key)", s) else s

STATS = {"llm_calls": 0, "cache_hits": 0, "template": 0}   # cost-control evidence (TC-11)

def upgrade_command(f):
    """FR-19: exact upgrade command for dependency findings."""
    pkg, fx, path = f.get("package"), f.get("fixed_version"), f.get("file", "")
    if not (pkg and fx): return None
    if path.endswith("package.json") or path.endswith("package-lock.json"): return f"npm install {pkg}@{fx}"
    if path.endswith("pom.xml"): return f"mvn versions:use-dep-version -Dincludes={pkg} -DdepVersion={fx}"
    return f"pip install --upgrade '{pkg}>={fx}'"

SYSTEM = "You are a secure-code reviewer. Answer only from the finding. Never invent CVEs. JSON only."


def llm_provider():
    """CS_LLM=claude|gemini|offline forces a choice; otherwise Claude if ANTHROPIC_API_KEY, else Gemini if GEMINI_API_KEY, else offline."""
    forced = os.environ.get("CS_LLM", "").lower()
    if forced == "offline": return None
    if forced == "claude" or (not forced and os.environ.get("ANTHROPIC_API_KEY")): return "claude" if os.environ.get("ANTHROPIC_API_KEY") else None
    if forced == "gemini" or (not forced and os.environ.get("GEMINI_API_KEY")): return "gemini" if os.environ.get("GEMINI_API_KEY") else None
    return None


def build_prompt(f):
    """Only the finding's (redacted) snippet and metadata leave the machine."""
    return (f"Finding: rule={f['rule_id']} cwe={f.get('cwe')} severity={f['severity']} file={f['file']}\nCode:\n{redact(f.get('snippet') or '')}\n"
            'Return JSON only: {"what_is_wrong":"<=60 words","why_it_matters":"<=50 words","how_to_fix":"<=80 words","fixed_code":"or null"}')


def _parse_llm_json(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    return json.loads(text)


def _call_llm(provider, f):
    prompt = build_prompt(f)
    if provider == "claude":
        import anthropic
        msg = anthropic.Anthropic().messages.create(model=os.environ.get("CS_MODEL", "claude-sonnet-4-5"), max_tokens=500, system=SYSTEM,
                                                    messages=[{"role": "user", "content": prompt}])
        return msg.content[0].text
    import urllib.request
    model = os.environ.get("CS_GEMINI_MODEL", "gemini-2.5-flash")
    body = json.dumps({"systemInstruction": {"parts": [{"text": SYSTEM}]},
                       "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 500, "temperature": 0.2}}).encode()
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=body,
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["candidates"][0]["content"]["parts"][0]["text"]


def explain(f, store):
    cached = store.get_expl(f["fingerprint"])
    if cached:
        STATS["cache_hits"] += 1
        return cached
    if f["category"] == "SCA":
        e = dict(what_is_wrong=f"{f['package']} {f['version']} has a known vulnerability ({f['rule_id']}).",
                 why_it_matters=f["message"] + ".", how_to_fix=f"Upgrade {f['package']} to {f['fixed_version']} or later.",
                 fixed_code=None, upgrade_command=upgrade_command(f), source="template")
    elif f["category"] == "SECRET":
        e = dict(what_is_wrong="A credential appears to be committed in source code.", why_it_matters="Anyone with repo access (or leaked history) can use it.",
                 how_to_fix="Revoke/rotate the secret now, remove it from code, load it from an environment variable or secret manager.",
                 fixed_code="password = os.environ['DB_PASSWORD']", source="template")
    else:
        t = TEMPLATES.get(f["rule_id"])
        e = dict(what_is_wrong=t[0], why_it_matters=t[1], how_to_fix=t[2], fixed_code=t[3], source="template") if t else \
            dict(what_is_wrong=f["message"], why_it_matters="See rule documentation.", how_to_fix="Review and fix the flagged code.", fixed_code=None, source="template")
    prov = llm_provider()
    if prov:
        try:
            out = _parse_llm_json(_call_llm(prov, f))
            STATS["llm_calls"] += 1
            e = {**e, **{k: out[k] for k in ("what_is_wrong", "why_it_matters", "how_to_fix", "fixed_code") if k in out}, "source": prov}
        except Exception:
            pass   # any provider problem (quota, network, bad JSON) -> keep the offline template
    if e["source"] == "template": STATS["template"] += 1
    e["label"] = "AI-generated suggestion - review before applying" if e["source"] in ("claude", "gemini") else "Built-in guidance (offline template) - review before applying"
    store.put_expl(f["fingerprint"], e)
    return e
