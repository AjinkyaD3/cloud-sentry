import argparse, subprocess, sys, time
from pathlib import Path
from . import engines, core, report, explain
from .store import Store

def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout.strip()

def do_scan(repo: Path, store: Store, branch=None, default_branch="main", now=None, quiet=False):
    sha = git(repo, "rev-parse", "HEAD") or "0000000"
    branch = branch or git(repo, "rev-parse", "--abbrev-ref", "HEAD") or "main"
    name = repo.name
    t0 = time.time()
    findings = core.normalize(repo, engines.scan_all(repo))
    prev, _ = store.last_scan_fps(name, branch)
    new, existing, fixed = core.compare(findings, prev)
    score = core.security_score(findings)
    store.save_scan(name, branch, sha, findings, len(new), len(existing), len(fixed), score, now)
    events = store.update_incidents(name, findings, fixed, sha, now) if branch == default_branch else []
    comment, failed = report.pr_comment(sha, new, existing, fixed, lambda f: explain.explain(f, store))
    if not quiet:
        print(f"[scan] {name}@{branch} {sha[:7]}  {len(findings)} findings in {time.time()-t0:.1f}s | score {score} | new {len(new)} existing {len(existing)} fixed {len(fixed)}")
    return dict(findings=findings, new=new, existing=existing, fixed=fixed, score=score, events=events, comment=comment, failed=failed, name=name)

def main(argv=None):
    ap = argparse.ArgumentParser("cloudsentry")
    ap.add_argument("repo"); ap.add_argument("--db", default="cloudsentry.db")
    ap.add_argument("--html", help="write dashboard html here"); ap.add_argument("--pr-comment", help="write PR comment md here")
    a = ap.parse_args(argv)
    store = Store(a.db); repo = Path(a.repo).resolve()
    r = do_scan(repo, store)
    for ev in r["events"]: print("[incident]", *ev)
    if a.pr_comment: Path(a.pr_comment).write_text(r["comment"])
    if a.html:
        Path(a.html).write_text(report.dashboard_html(r["name"], store.scans(r["name"]), store.incidents(r["name"]), r["findings"], lambda f: explain.explain(f, store)))
        print("[report]", a.html)
    sys.exit(1 if r["failed"] else 0)

if __name__ == "__main__":
    main()
