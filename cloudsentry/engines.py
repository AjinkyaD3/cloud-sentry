"""Scan engines. Each returns a list of RAW findings (dicts) in a common minimal shape.
SAST  -> Semgrep (real engine, local rules)
SCA   -> bundled mini advisory DB (prototype stand-in for Trivy/OSV)
SECRET-> regex scanner (prototype stand-in for Gitleaks)
"""
import json, os, re, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}

def run_semgrep(repo: Path):
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as t:
        out = t.name
    cmd = ["semgrep", "--config", str(HERE / "rules" / "rules.yml"), "--json",
           "--json-output", out, "--metrics=off", "--disable-version-check", "--quiet", str(repo)]
    subprocess.run(cmd, capture_output=True, text=True)
    data = json.load(open(out)); os.unlink(out)
    raw = []
    for r in data.get("results", []):
        meta = r["extra"].get("metadata", {})
        cwe = meta.get("cwe"); cwe = cwe[0] if isinstance(cwe, list) and cwe else cwe
        raw.append(dict(tool="semgrep", category="SAST", rule_id=r["check_id"][r["check_id"].index("cs."):] if "cs." in r["check_id"] else r["check_id"],
                        file=os.path.relpath(r["path"], repo), line_start=r["start"]["line"],
                        line_end=r["end"]["line"], message=r["extra"]["message"],
                        raw_severity=r["extra"]["severity"], cs_severity=meta.get("cs_severity"),
                        cwe=cwe))
    return raw

ADVISORIES = json.load(open(HERE / "rules" / "advisories.json"))

def _ver(v):  # "4.17.4" -> (4,17,4)
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])

def run_sca(repo: Path):
    raw = []
    for f in repo.rglob("*"):
        if any(p in SKIP_DIRS for p in f.parts) or not f.is_file():
            continue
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
                                    file=str(f.relative_to(repo)), line_start=None, line_end=None,
                                    message=adv["title"], raw_severity=adv["severity"], cs_severity=adv["severity"],
                                    cwe=adv.get("cwe"), package=name, version=ver, fixed_version=adv["fixed"]))
    return raw

SECRET_PATTERNS = [
    ("aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("generic-password", re.compile(r"(?i)(password|passwd|secret|api[_-]?key|token)\s*=\s*['\"][^'\"\s]{6,}['\"]")),
    ("private-key", re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----")),
]

def run_secrets(repo: Path):
    raw = []
    for f in repo.rglob("*"):
        if any(p in SKIP_DIRS for p in f.parts) or not f.is_file() or f.suffix in {".png", ".jpg", ".json"} and f.name == "advisories.json":
            continue
        try: lines = f.read_text(errors="ignore").splitlines()
        except Exception: continue
        for i, ln in enumerate(lines, 1):
            for name, rx in SECRET_PATTERNS:
                if rx.search(ln):
                    raw.append(dict(tool="secret-scan", category="SECRET", rule_id=f"secret.{name}",
                                    file=str(f.relative_to(repo)), line_start=i, line_end=i,
                                    message="Possible hard-coded secret committed to the repository.",
                                    raw_severity="ERROR", cs_severity="CRITICAL", cwe="CWE-798"))
    return raw

def scan_all(repo: Path):
    return run_semgrep(repo) + run_sca(repo) + run_secrets(repo)
