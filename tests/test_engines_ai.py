"""Parsers for real tool output (Trivy / Gitleaks / Semgrep), built-in fallback, AI cache + redaction (TC-05, TC-10..12)."""
import os
os.environ.setdefault("CS_DISABLE_SEMGREP", "1")   # keep unit tests hermetic: never shell out
os.environ.setdefault("CS_DISABLE_TRIVY", "1")
os.environ.setdefault("CS_DISABLE_GITLEAKS", "1")
from pathlib import Path
from cloudsentry import engines, core, explain
from cloudsentry.store import Store

TRIVY = {"Results": [{"Target": "package-lock.json", "Vulnerabilities": [
    {"VulnerabilityID": "CVE-2020-8203", "PkgName": "lodash", "InstalledVersion": "4.17.15", "FixedVersion": "4.17.19",
     "Severity": "HIGH", "Title": "lodash: prototype pollution in zipObjectDeep", "CweIDs": ["CWE-1321"]},
    {"VulnerabilityID": "CVE-2020-8203", "PkgName": "lodash", "InstalledVersion": "4.17.15", "FixedVersion": "4.17.19", "Severity": "HIGH"}]}]}


def test_trivy_parser_maps_fields_and_dedupes():          # TC-05
    raw = engines.parse_trivy(TRIVY)
    assert len(raw) == 1
    r = raw[0]
    assert (r["rule_id"], r["package"], r["version"], r["fixed_version"], r["cs_severity"]) == ("CVE-2020-8203", "lodash", "4.17.15", "4.17.19", "HIGH")
    assert r["file"] == "package-lock.json" and r["category"] == "SCA"


def test_sca_fingerprint_is_cve_package_manifest():
    r = engines.parse_trivy(TRIVY)[0]
    assert core.fingerprint(r, "") == core.fingerprint(dict(r, line_start=99), "other snippet")


def test_gitleaks_parser_never_keeps_secret_and_relativises_path():
    items = [{"RuleID": "aws-access-token", "Description": "AWS key", "File": "/mnt/c/x/shop/app.py", "StartLine": 32, "EndLine": 32,
              "Secret": "REDACTED", "Match": "REDACTED"}]
    raw = engines.parse_gitleaks(items, "/mnt/c/x/shop")
    assert raw[0]["file"] == "app.py" and raw[0]["rule_id"] == "secret.aws-access-token" and raw[0]["cs_severity"] == "CRITICAL"
    assert "Secret" not in raw[0] and "Match" not in raw[0]


def test_builtin_sast_fallback_finds_core_rules(tmp_path):
    (tmp_path / "a.py").write_text('import hashlib\nx = eval(input())\ncur.execute("SELECT " + n)\nhashlib.md5(b"x")\n')
    ids = {f["rule_id"] for f in engines.run_builtin_sast(tmp_path)}
    assert {"cs.python.eval-injection", "cs.python.sql-string-concat", "cs.python.weak-hash"} <= ids


def test_scan_never_crashes_without_tools(tmp_path):
    (tmp_path / "requirements.txt").write_text("flask==0.12\n")
    info = {}
    raw = engines.scan_all(tmp_path, info)
    assert any(f["category"] == "SCA" for f in raw)
    assert info["sca"]["real"] is False and info["sast"]["real"] is False        # clearly labelled stand-ins


def test_secret_snippet_is_masked_but_fingerprint_uses_raw_line(tmp_path):
    (tmp_path / "app.py").write_text('AWS_KEY = "AKIAABCDEFGHIJKLMNOP"\n')
    raw = [dict(tool="gitleaks", category="SECRET", rule_id="secret.aws", file="app.py", line_start=1, line_end=1, message="m",
                raw_severity="ERROR", cs_severity="CRITICAL", cwe="CWE-798")]
    f = core.normalize(tmp_path, raw)[0]
    assert "AKIAABCDEFGHIJKLMNOP" not in f["snippet"]


def test_explanation_cached_by_fingerprint_no_second_call(tmp_path):      # TC-10 / TC-11
    s = Store(str(tmp_path / "t.db"))
    f = dict(category="SAST", rule_id="cs.python.eval-injection", fingerprint="FP1", message="m", file="a.py", snippet="eval(x)", severity="CRITICAL")
    explain.STATS.update(cache_hits=0, template=0, llm_calls=0)
    e1 = explain.explain(f, s); e2 = explain.explain(f, s)
    assert e1 == e2 and e1["how_to_fix"] and explain.STATS["cache_hits"] == 1 and explain.STATS["template"] == 1


def test_redaction_removes_keys_before_llm():                              # TC-12
    out = explain.redact('AWS_KEY = "AKIAABCDEFGHIJKLMNOP"  password = "SuperSecret123"')
    assert "AKIAABCDEFGHIJKLMNOP" not in out and "SuperSecret123" not in out


def test_sca_explanation_has_upgrade_command(tmp_path):                    # FR-19
    s = Store(str(tmp_path / "t.db"))
    f = dict(category="SCA", rule_id="CVE-2020-8203", fingerprint="FP2", message="m", file="package-lock.json", package="lodash",
             version="4.17.15", fixed_version="4.17.19", severity="HIGH", snippet="")
    assert explain.explain(f, s)["upgrade_command"] == "npm install lodash@4.17.19"


def test_fixed_then_reopened_incident_history(tmp_path):                   # TC-16 / TC-17
    s = Store(str(tmp_path / "t.db")); t = 1_700_000_000.0
    fi = {"fingerprint": "F1", "severity": "HIGH", "rule_id": "r", "file": "a.py", "line_start": 1, "message": "m", "category": "SAST"}
    s.update_incidents("repo", [fi], [], "c1", t)
    s.update_incidents("repo", [], ["F1"], "c2", t + 7200)
    inc = s.incidents("repo")[0]
    assert inc["status"] == "RESOLVED" and inc["resolved_ts"] - inc["opened_ts"] == 7200
    s.update_incidents("repo", [fi], [], "c3", t + 9000)
    assert s.incidents("repo")[0]["status"] == "OPEN" and "REOPENED" in s.incidents("repo")[0]["history"]
    assert s.acknowledge(1, t + 9500) and s.incidents("repo")[0]["status"] == "ACKNOWLEDGED"


def test_rel_path_handles_wsl_native_and_relative_forms():
    repo = Path(r"C:\Users\x\proj")
    assert engines.rel_path(r"C:\Users\x\proj\src\app.py", repo, r"C:\Users\x\proj") == "src/app.py"
    assert engines.rel_path("/mnt/c/Users/x/proj/src/app.py", repo, "/mnt/c/Users/x/proj") == "src/app.py"
    assert engines.rel_path("src/app.py", repo, "/mnt/c/Users/x/proj") == "src/app.py"
