"""Scan engines. Each returns a list of RAW findings (dicts) in a common minimal shape.

SAST   -> Semgrep with local rules (real). If Semgrep is unavailable: built-in pattern checker (labelled stand-in).
SCA    -> Trivy (real, JSON parser). If Trivy/its DB is unavailable: bundled advisory list (labelled stand-in).
SECRET -> Gitleaks (real, JSON parser). If unavailable: regex scanner (labelled stand-in).

A scan NEVER crashes because a tool is missing: each engine falls back and records what it used in `info`.
"""
import json, os, re
from pathlib import Path
from . import tools

HERE = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}
TRIVY_SEV = {"CRITICAL": "CRITICAL", "HIGH": "HIGH", "MEDIUM": "MEDIUM", "LOW": "LOW", "UNKNOWN": "LOW"}


def _walk(repo: Path):
    for f in repo.rglob("*"):
        if any(p in SKIP_DIRS for p in f.relative_to(repo).parts) or not f.is_file():
            continue
        yield f


def rel_path(path: str, repo: Path, tool_root: str) -> str:
    """Make a tool-reported path relative to the scanned repo, whatever form the tool printed
    (WSL /mnt/c form, native Windows form, or already relative)."""
    p = path.replace("\\", "/")
    roots = {tool_root.replace("\\", "/"), str(repo.resolve()).replace("\\", "/"), str(repo).replace("\\", "/")}
    for root in sorted(roots, key=len, reverse=True):
        root = root.rstrip("/")
        if root and p.lower().startswith(root.lower() + "/"):
            return p[len(root) + 1:]
    return p[2:] if p.startswith("./") else p


# --------------------------------------------------------------------------- SAST
def parse_semgrep(data: dict, repo: Path, tool_root: str):
    raw = []
    for r in data.get("results", []):
        meta = r["extra"].get("metadata", {})
        cwe = meta.get("cwe"); cwe = cwe[0] if isinstance(cwe, list) and cwe else cwe
        cid = r["check_id"]
        path = rel_path(r["path"], repo, tool_root)
        raw.append(dict(tool="semgrep", category="SAST", rule_id=cid[cid.index("cs."):] if "cs." in cid else cid,
                        file=path, line_start=r["start"]["line"], line_end=r["end"]["line"],
                        message=r["extra"]["message"], raw_severity=r["extra"]["severity"],
                        cs_severity=meta.get("cs_severity"), cwe=cwe))
    return raw


def run_semgrep(repo: Path, info=None):
    if tools.available("semgrep"):
        try:
            root = tools.to_tool_path("semgrep", repo)
            r = tools.run("semgrep", ["--config", tools.to_tool_path("semgrep", HERE / "rules" / "rules.yml"), "--json",
                                      "--metrics=off", "--disable-version-check", "--quiet", root], timeout=600)
            data = json.loads(r.stdout)
            if info is not None:
                info["sast"] = dict(tool="Semgrep", version=tools.version("semgrep"), real=True)
            return parse_semgrep(data, repo, root)
        except Exception as ex:  # fall through to stand-in
            if info is not None:
                info["sast_error"] = f"Semgrep failed ({type(ex).__name__}); used built-in checker"
    if info is not None:
        info.setdefault("sast", dict(tool="Built-in pattern checker (Semgrep not available)", version=None, real=False))
    return run_builtin_sast(repo)


# built-in stand-in implementing the same rule ids as rules/rules.yml (used only when Semgrep is missing)
_PY_RULES = [
    ("cs.python.eval-injection", re.compile(r"(?<![\w.])eval\s*\("), "ERROR", "CRITICAL", "CWE-95",
     "eval() on untrusted data allows arbitrary code execution."),
    ("cs.python.shell-injection", re.compile(r"subprocess\.\w+\(.*shell\s*=\s*True"), "ERROR", "HIGH", "CWE-78",
     "subprocess call with shell=True can allow OS command injection."),
    ("cs.python.sql-string-concat", re.compile(r"\.execute\(\s*(f[\"']|[\"'][^\"']*[\"']\s*(\+|%)|.*\+\s*\w|[\"'][^\"']*[\"']\.format\()"),
     "ERROR", "HIGH", "CWE-89", "SQL query built with string formatting/concatenation is vulnerable to SQL injection."),
    ("cs.python.yaml-unsafe-load", re.compile(r"yaml\.load\(\s*[^,)]+\)"), "WARNING", "HIGH", "CWE-502",
     "yaml.load without SafeLoader can execute arbitrary objects."),
    ("cs.python.weak-hash", re.compile(r"hashlib\.(md5|sha1)\("), "WARNING", "MEDIUM", "CWE-327",
     "MD5/SHA1 are weak hashes; do not use for passwords or integrity."),
    ("cs.flask.debug-enabled", re.compile(r"\.run\(.*debug\s*=\s*True"), "WARNING", "MEDIUM", "CWE-489",
     "Flask debug mode exposes an interactive debugger; disable in production."),
]
_JS_RULES = [("cs.js.eval", re.compile(r"(?<![\w.])eval\s*\("), "ERROR", "HIGH", "CWE-95",
              "eval() on untrusted input allows code execution.")]


def run_builtin_sast(repo: Path):
    raw = []
    for f in _walk(repo):
        rules = _PY_RULES if f.suffix == ".py" else _JS_RULES if f.suffix in {".js", ".mjs"} else []
        if not rules:
            continue
        for i, ln in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            if ln.lstrip().startswith(("#", "//")):
                continue
            for rid, rx, sev, cs, cwe, msg in rules:
                if rx.search(ln):
                    raw.append(dict(tool="builtin-sast", category="SAST", rule_id=rid, file=f.relative_to(repo).as_posix(),
                                    line_start=i, line_end=i, message=msg, raw_severity=sev, cs_severity=cs, cwe=cwe))
    return raw


# --------------------------------------------------------------------------- SCA
def parse_trivy(data: dict):
    raw, seen = [], set()
    for res in data.get("Results") or []:
        target = res.get("Target", "").replace("\\", "/")
        for v in res.get("Vulnerabilities") or []:
            key = (v["VulnerabilityID"], v["PkgName"], target)
            if key in seen:
                continue
            seen.add(key)
            sev = TRIVY_SEV.get(v.get("Severity", "MEDIUM").upper(), "MEDIUM")
            cwes = v.get("CweIDs") or []
            fixed = re.sub(r"^[<>=~^\s]+", "", (v.get("FixedVersion") or "").split(",")[0].strip()) or None   # ">=4.17.19" -> "4.17.19"
            raw.append(dict(tool="trivy", category="SCA", rule_id=v["VulnerabilityID"], file=target,
                            line_start=None, line_end=None, message=v.get("Title") or v.get("Description", "")[:140],
                            raw_severity=sev, cs_severity=sev, cwe=cwes[0] if cwes else None,
                            package=v["PkgName"], version=v["InstalledVersion"], fixed_version=fixed))
    return raw


def run_trivy(repo: Path, info=None):
    """Real Trivy. Tries a normal run (refreshes its DB if due); if that fails (e.g. no internet in the exam hall)
    retries with the cached DB (--skip-db-update). Only if both fail do we use the labelled advisory stand-in."""
    if tools.available("trivy"):
        base = ["fs", "--scanners", "vuln", "--format", "json", "--quiet"]
        skip = ["--skip-db-update", "--skip-java-db-update"]
        attempts = [skip] if os.environ.get("CS_TRIVY_OFFLINE") == "1" else [[], skip]
        err = None
        for i, extra in enumerate(attempts):
            try:
                r = tools.run("trivy", base + extra + [tools.to_tool_path("trivy", repo)], timeout=150 if not extra else 300)
                data = json.loads(r.stdout)           # raises if DB missing/download failed (empty stdout)
                if info is not None:
                    info["sca"] = dict(tool="Trivy", version=tools.version("trivy"), real=True)
                    if i > 0 and len(attempts) > 1:
                        info["sca_note"] = "Trivy DB refresh failed; used the cached vulnerability DB"
                return parse_trivy(data)
            except Exception as ex:
                err = ex
        if info is not None:
            info["sca_error"] = f"Trivy unavailable or no cached DB ({type(err).__name__}); used bundled advisories"
    if info is not None:
        info.setdefault("sca", dict(tool="Bundled advisory list (rules/advisories.json) - stand-in for Trivy", version=None, real=False))
    return run_sca_standin(repo)


ADVISORIES = json.load(open(HERE / "rules" / "advisories.json"))


def _ver(v):  # "4.17.4" -> (4,17,4)
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def run_sca_standin(repo: Path):
    raw = []
    for f in _walk(repo):
        pkgs = []
        if f.name == "requirements.txt":
            for ln in f.read_text().splitlines():
                m = re.match(r"\s*([A-Za-z0-9_.\-]+)\s*==\s*([\d.]+)", ln)
                if m: pkgs.append(("pypi", m.group(1).lower(), m.group(2)))
        elif f.name == "package.json":
            try: deps = json.loads(f.read_text()).get("dependencies", {})
            except Exception: deps = {}
            for n, v in deps.items():
                m = re.search(r"[\d.]+", v)
                if m: pkgs.append(("npm", n.lower(), m.group(0)))
        for eco, name, ver in pkgs:
            for adv in ADVISORIES:
                if adv["ecosystem"] == eco and adv["package"] == name and _ver(ver) < _ver(adv["fixed"]):
                    raw.append(dict(tool="advisory-db", category="SCA", rule_id=adv["id"],
                                    file=f.relative_to(repo).as_posix(), line_start=None, line_end=None,
                                    message=adv["title"], raw_severity=adv["severity"], cs_severity=adv["severity"],
                                    cwe=adv.get("cwe"), package=name, version=ver, fixed_version=adv["fixed"]))
    return raw


# --------------------------------------------------------------------------- SECRETS
def parse_gitleaks(items, tool_root: str, repo: Path = Path(".")):
    raw = []
    for it in items or []:
        path = rel_path(it.get("File", ""), repo, tool_root)
        raw.append(dict(tool="gitleaks", category="SECRET", rule_id=f"secret.{it['RuleID']}", file=path,
                        line_start=it.get("StartLine"), line_end=it.get("EndLine") or it.get("StartLine"),
                        message=f"Possible hard-coded secret ({it.get('Description', it['RuleID'])}) committed to the repository.",
                        raw_severity="ERROR", cs_severity="CRITICAL", cwe="CWE-798"))
    return raw


def run_gitleaks(repo: Path, info=None):
    if tools.available("gitleaks"):
        try:
            root = tools.to_tool_path("gitleaks", repo)
            r = tools.run("gitleaks", ["dir", root, "--report-format", "json", "--report-path", "-", "--redact",
                                       "--no-banner", "--exit-code", "0", "--log-level", "error"], timeout=300)
            txt = r.stdout.strip()
            items = json.loads(txt[txt.index("["):]) if "[" in txt else []
            if info is not None:
                info["secrets"] = dict(tool="Gitleaks", version=tools.version("gitleaks"), real=True)
            return parse_gitleaks(items, root, repo)
        except Exception as ex:
            if info is not None:
                info["secrets_error"] = f"Gitleaks failed ({type(ex).__name__}); used regex scanner"
    if info is not None:
        info.setdefault("secrets", dict(tool="Regex scanner - stand-in for Gitleaks", version=None, real=False))
    return run_secrets_standin(repo)


SECRET_PATTERNS = [
    ("aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("generic-password", re.compile(r"(?i)(password|passwd|secret|api[_-]?key|token)\s*=\s*['\"][^'\"\s]{6,}['\"]")),
    ("private-key", re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----")),
]


def run_secrets_standin(repo: Path):
    raw = []
    for f in _walk(repo):
        if f.suffix in {".png", ".jpg", ".json"}:
            continue
        try: lines = f.read_text(errors="ignore").splitlines()
        except Exception: continue
        for i, ln in enumerate(lines, 1):
            for name, rx in SECRET_PATTERNS:
                if rx.search(ln):
                    raw.append(dict(tool="secret-scan", category="SECRET", rule_id=f"secret.{name}",
                                    file=f.relative_to(repo).as_posix(), line_start=i, line_end=i,
                                    message="Possible hard-coded secret committed to the repository.",
                                    raw_severity="ERROR", cs_severity="CRITICAL", cwe="CWE-798"))
    return raw


# --------------------------------------------------------------------------- entry points
def scan_all(repo: Path, info=None):
    """Run SAST + SCA + secrets in parallel. `info` (dict) is filled with which engine really ran."""
    from concurrent.futures import ThreadPoolExecutor
    info = info if info is not None else {}
    fns = (run_semgrep, run_trivy, run_gitleaks)
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = [(fn, ex.submit(fn, repo, info)) for fn in fns]
    raw = []
    for fn, fu in futs:
        try:
            raw += fu.result()
        except Exception as e:   # never crash a scan
            info.setdefault("errors", []).append(f"{fn.__name__}: {e}")
    return raw
