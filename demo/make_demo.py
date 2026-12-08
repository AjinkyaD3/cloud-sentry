"""Builds a demo git repo with 3 commits and 'scans' each one, simulating CI over time."""
import subprocess, shutil, time, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cloudsentry.cli import do_scan
from cloudsentry.store import Store
from cloudsentry import report, explain

root = Path(__file__).resolve().parent.parent
repo = root / "demo" / "shop-api"; db = root / "demo" / "demo.db"
shutil.rmtree(repo, ignore_errors=True); db.unlink(missing_ok=True); repo.mkdir(parents=True)
def g(*a): subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)
def commit(msg): g("add", "-A"); g("-c", "user.name=dev", "-c", "user.email=d@x.io", "commit", "-m", msg)
g("init", "-b", "main")

V1 = '''import sqlite3, subprocess, hashlib, yaml
from flask import Flask, request
app = Flask(__name__)
DB_PASSWORD = "SuperSecret123"

@app.route("/user")
def user():
    name = request.args["name"]
    cur = sqlite3.connect("shop.db").cursor()
    cur.execute("SELECT * FROM users WHERE name = '" + name + "'")
    return str(cur.fetchall())

@app.route("/ping")
def ping():
    host = request.args["host"]
    return subprocess.check_output("ping -c 1 " + host, shell=True)

@app.route("/calc")
def calc():
    return str(eval(request.args["expr"]))

def token(p):
    return hashlib.md5(p.encode()).hexdigest()

if __name__ == "__main__":
    app.run(debug=True)
'''
(repo / "app.py").write_text(V1)
(repo / "requirements.txt").write_text("flask==0.12\npyyaml==5.3\nrequests==2.31.0\n")
(repo / "package.json").write_text('{"dependencies": {"lodash": "4.17.4", "express": "4.18.2"}}')
commit("initial import of shop-api")
store = Store(str(db)); now = time.time()
def scan(label, ts):
    r = do_scan(repo, store, now=ts); print("  ->", label)
    return r
r1 = scan("commit 1: baseline scan on main", now - 6 * 86400)

# commit 2: dev fixes the SQL injection + eval, but introduces a NEW yaml issue and a leaked AWS key
V2 = V1.replace('''cur.execute("SELECT * FROM users WHERE name = '" + name + "'")''', '''cur.execute("SELECT * FROM users WHERE name = ?", (name,))''') \
       .replace('return str(eval(request.args["expr"]))', 'import ast\n    return str(ast.literal_eval(request.args["expr"]))')
V2 += '''
def load_cfg(text):
    return yaml.load(text)

AWS_KEY = "AKIAABCDEFGHIJKLMNOP"
'''
(repo / "app.py").write_text(V2); commit("fix SQLi + eval; add config loader")
r2 = scan("commit 2: after partial fix + new issues", now - 2 * 86400)

# commit 3: remove leaked key, upgrade vulnerable deps
V3 = V2.replace('AWS_KEY = "AKIAABCDEFGHIJKLMNOP"\n', 'import os\nAWS_KEY = os.environ.get("AWS_KEY")\n')
(repo / "app.py").write_text(V3)
(repo / "requirements.txt").write_text("flask==2.3.3\npyyaml==5.3\nrequests==2.31.0\n")
(repo / "package.json").write_text('{"dependencies": {"lodash": "4.17.21", "express": "4.18.2"}}')
commit("rotate key to env, upgrade flask + lodash")
r3 = scan("commit 3: after cleanup", now)

(root / "demo" / "pr_comment_commit2.md").write_text(r2["comment"])
(root / "demo" / "pr_comment_commit3.md").write_text(r3["comment"])
(root / "demo" / "dashboard.html").write_text(report.dashboard_html("shop-api", store.scans("shop-api"), store.incidents("shop-api"), r3["findings"], lambda f: explain.explain(f, store)))
print("\nIncident events by scan:")
for i, r in enumerate((r1, r2, r3), 1):
    for ev in r["events"]: print(f"  scan {i}:", ev[0], "-", ev[1], f"({ev[2]})")
