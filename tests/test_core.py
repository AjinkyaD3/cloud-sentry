import tempfile, time
from pathlib import Path
from cloudsentry import core
from cloudsentry.store import Store

def f(rule="cs.python.eval-injection", file="a.py", line=3, sev="CRITICAL"):
    return dict(tool="semgrep", category="SAST", rule_id=rule, file=file, line_start=line, line_end=line,
                message="m", raw_severity="ERROR", cs_severity=sev, cwe=None)

def test_fingerprint_stable_when_line_moves_and_whitespace_changes():
    a = core.fingerprint(f(line=3), "x = eval(a)")
    b = core.fingerprint(f(line=40), "x   =  eval(a)")
    assert a == b

def test_fingerprint_changes_with_code():
    assert core.fingerprint(f(), "eval(a)") != core.fingerprint(f(), "eval(b)")

def test_compare_new_existing_fixed():
    cur = [{"fingerprint": "A"}, {"fingerprint": "B"}]
    new, existing, fixed = core.compare(cur, {"B", "C"})
    assert [x["fingerprint"] for x in new] == ["A"] and len(existing) == 1 and fixed == ["C"]

def test_score():
    assert core.security_score([{"severity": "CRITICAL"}, {"severity": "HIGH"}]) == 65
    assert core.security_score([{"severity": "CRITICAL"}] * 5) == 0

def test_incident_lifecycle_open_resolve_reopen(tmp_path):
    s = Store(str(tmp_path / "t.db")); t = time.time()
    fi = {"fingerprint": "F1", "severity": "HIGH", "rule_id": "r", "file": "a.py", "line_start": 1}
    assert s.update_incidents("repo", [fi], [], "c1", t)[0][0] == "OPENED"
    assert s.update_incidents("repo", [], ["F1"], "c2", t + 3600)[0][0] == "RESOLVED"
    assert s.update_incidents("repo", [fi], [], "c3", t + 7200)[0][0] == "REOPENED"
    assert s.incidents("repo")[0]["status"] == "OPEN"

def test_medium_never_opens_incident(tmp_path):
    s = Store(str(tmp_path / "t.db"))
    fi = {"fingerprint": "M", "severity": "MEDIUM", "rule_id": "r", "file": "a.py", "line_start": 1}
    assert s.update_incidents("repo", [fi], [], "c1") == []
