"""Builds the demo repo (3 commits), scans each one with the real engines, writes sample outputs.
Usage: python demo/make_demo.py [--steps 3]   (the web app's Demo Lab can apply commit 4 live)."""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import story
from cloudsentry import report, explain
from cloudsentry.store import Store

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--steps", type=int, default=3); a = ap.parse_args()
    story.DB.unlink(missing_ok=True)
    store = Store(str(story.DB))
    res = story.seed(store, a.steps)
    root = story.ROOT
    if len(res) >= 2: (root / "demo" / "pr_comment_commit2.md").write_text(res[1]["comment"], encoding="utf-8")
    if len(res) >= 3: (root / "demo" / "pr_comment_commit3.md").write_text(res[2]["comment"], encoding="utf-8")
    last = res[-1]
    (root / "demo" / "dashboard.html").write_text(report.dashboard_html(story.REPO_NAME, store.scans(story.REPO_NAME), store.incidents(story.REPO_NAME), last["findings"],
                                                  lambda f: explain.explain(f, store)), encoding="utf-8")
    print("\nEngines used:", {k: v.get("tool") for k, v in last["info"].items() if isinstance(v, dict)})
    print("Incident events by scan:")
    for i, r in enumerate(res, 1):
        for ev in r["events"]: print(f"  scan {i}:", ev[0], "-", ev[1], f"({ev[2]})")
