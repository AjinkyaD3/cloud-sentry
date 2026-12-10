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
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            import anthropic
            c = anthropic.Anthropic()
            prompt = (f"Finding: rule={f['rule_id']} cwe={f.get('cwe')} severity={f['severity']} file={f['file']}\nCode:\n{redact(f['snippet'])}\n"
                      'Return JSON only: {"what_is_wrong":"<=60 words","why_it_matters":"<=50 words","how_to_fix":"<=80 words","fixed_code":"or null"}')
            msg = c.messages.create(model=os.environ.get("CS_MODEL", "claude-sonnet-4-5"), max_tokens=500,
                                    system="You are a secure-code reviewer. Answer only from the finding. Never invent CVEs. JSON only.",
                                    messages=[{"role": "user", "content": prompt}])
            STATS["llm_calls"] += 1
            e = {**json.loads(msg.content[0].text), "source": "claude"}
        except Exception:
            pass
    if e["source"] == "template": STATS["template"] += 1
    e["label"] = "AI-generated suggestion - review before applying" if e["source"] == "claude" else "Built-in guidance (offline template) - review before applying"
    store.put_expl(f["fingerprint"], e)
    return e
