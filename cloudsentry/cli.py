import argparse, subprocess, sys, time
from pathlib import Path
from . import engines, core, report, explain
from .store import Store

def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout.strip()

def do_scan(repo: Path, store: Store, branch=None, default_branch="main", now=None, quiet=False,
            base_branch=None, trigger="MANUAL", pr_number=None, sha=None, repo_name=None):
    """One full scan. `base_branch`: compare against that branch's last scan (PR gating = NEW vs base only).
    Incidents are only touched for scans of the default branch. Never raises for tool problems."""
    sha = sha or git(repo, "rev-parse", "HEAD") or "0000000"
    branch = branch or git(repo, "rev-parse", "--abbrev-ref", "HEAD") or "main"
    name = repo_name or repo.name
    t0 = time.time(); info = {}
    try:
        if not repo.is_dir():
            raise FileNotFoundError(f"repository path not found: {repo.name}")   # TC-06: clone/checkout failure -> FAILED scan
        findings = core.normalize(repo, engines.scan_all(repo, info))
    except Exception as ex:      # e.g. repo path vanished: record a FAILED scan (TC-06) instead of crashing
        store.save_scan(name, branch, sha, [], 0, 0, 0, 100, now, duration=time.time() - t0, engines=info, trigger=trigger,
                        pr_number=pr_number, status="FAILED", error=str(ex), base_branch=base_branch)
        return dict(findings=[], new=[], existing=[], fixed=[], score=100, events=[], comment="", failed=True, name=name,
                    status="FAILED", error=str(ex), info=info, scan_id=None)
    prev, _ = store.last_scan_fps(name, base_branch or branch)
    new, existing, fixed_fps = core.compare(findings, prev)
    fixed = store.fixed_findings_data(name, base_branch or branch, fixed_fps)
    score = core.security_score(findings)
    comment, failed = report.pr_comment(sha, new, existing, fixed_fps, lambda f: explain.explain(f, store))
    sid = store.save_scan(name, branch, sha, findings, len(new), len(existing), len(fixed_fps), score, now,
                          new_fps={f["fingerprint"] for f in new}, fixed=fixed, duration=time.time() - t0, engines=info,
                          trigger=trigger, pr_number=pr_number, pr_comment=comment, pr_failed=failed, base_branch=base_branch)
    events = store.update_incidents(name, findings, fixed_fps, sha, now) if branch == default_branch else []
    if not quiet:
        print(f"[scan] {name}@{branch} {sha[:7]}  {len(findings)} findings in {time.time()-t0:.1f}s | score {score} | new {len(new)} existing {len(existing)} fixed {len(fixed_fps)}")
    return dict(findings=findings, new=new, existing=existing, fixed=fixed, score=score, events=events, comment=comment,
                failed=failed, name=name, status="COMPLETED", error=None, info=info, scan_id=sid)

def main(argv=None):
    ap = argparse.ArgumentParser("cloudsentry")
    ap.add_argument("repo"); ap.add_argument("--db", default="cloudsentry.db")
    ap.add_argument("--html", help="write dashboard html here"); ap.add_argument("--pr-comment", help="write PR comment md here")
    a = ap.parse_args(argv)
    store = Store(a.db); repo = Path(a.repo).resolve()
    r = do_scan(repo, store)
    for ev in r["events"]: print("[incident]", *ev)
    if a.pr_comment: Path(a.pr_comment).write_text(r["comment"], encoding="utf-8")
    if a.html:
        Path(a.html).write_text(report.dashboard_html(r["name"], store.scans(r["name"]), store.incidents(r["name"]), r["findings"], lambda f: explain.explain(f, store)), encoding="utf-8")
        print("[report]", a.html)
    sys.exit(1 if r["failed"] else 0)

if __name__ == "__main__":
    main()
