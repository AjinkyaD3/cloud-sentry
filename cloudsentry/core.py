"""Normalizer + fingerprint + comparison + scoring."""
import hashlib, re
from pathlib import Path

SEV_ORDER = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
RAW_MAP = {"ERROR": "HIGH", "WARNING": "MEDIUM", "INFO": "LOW",
           "CRITICAL": "CRITICAL", "HIGH": "HIGH", "MEDIUM": "MEDIUM", "LOW": "LOW"}

def snippet(repo: Path, f):
    if not f["line_start"]:
        return ""
    try:
        lines = (repo / f["file"]).read_text(errors="ignore").splitlines()
        return "\n".join(lines[f["line_start"] - 1: f["line_end"]])
    except Exception:
        return ""

def normalize_text(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()

def fingerprint(f, snip: str) -> str:
    """Stable id: survives line-number shifts and whitespace edits (spec: file 03)."""
    path = f["file"].replace("\\", "/")
    if f["category"] == "SCA":
        key = f"{f['rule_id']}|{f.get('package')}|{path}"
    else:
        key = f"{f['rule_id']}|{path}|{hashlib.sha256(normalize_text(snip).encode()).hexdigest()[:16]}"
    return hashlib.sha256(key.encode()).hexdigest()[:20]

def normalize(repo: Path, raw):
    out, seen = [], set()
    for f in raw:
        sev = RAW_MAP.get((f.get("cs_severity") or f["raw_severity"]).upper(), "MEDIUM")
        snip = snippet(repo, f)
        fp = fingerprint(f, snip)
        if fp in seen:                 # de-duplicate identical findings within one scan
            continue
        seen.add(fp)
        if f["category"] == "SECRET":   # fingerprint uses the raw line; the stored/displayed snippet never contains the secret
            from .explain import redact
            snip = redact(snip)
        out.append({**f, "severity": sev, "snippet": snip, "fingerprint": fp})
    out.sort(key=lambda x: (-SEV_ORDER[x["severity"]], x["file"], x["line_start"] or 0))
    return out

def security_score(findings):
    w = {"CRITICAL": 25, "HIGH": 10, "MEDIUM": 3, "LOW": 1}
    return max(0, 100 - sum(w[f["severity"]] for f in findings))

def compare(current, previous_fps):
    cur = {f["fingerprint"]: f for f in current}
    new = [f for fp, f in cur.items() if fp not in previous_fps]
    existing = [f for fp, f in cur.items() if fp in previous_fps]
    fixed = [fp for fp in previous_fps if fp not in cur]
    return new, existing, fixed
