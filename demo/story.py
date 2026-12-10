"""The demo story as reusable steps (used by make_demo.py and by the web app's "Demo Lab").

Repo: demo/shop-api (a tiny Flask shop, deliberately vulnerable).
  step 1  baseline import: SQLi, eval, shell injection, weak hash, debug mode, vulnerable deps
  step 2  dev fixes SQLi + eval but adds unsafe yaml.load and leaks an AWS key
  step 3  key moved to env, flask + lodash upgraded
  step 4  `git revert` of step 3 -> findings return -> incidents REOPEN   (TC-17)
"""
import json, os, shutil, stat, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
REPO = ROOT / "demo" / "shop-api"
DB = ROOT / "demo" / "demo.db"
REPO_NAME = "shop-api"

TITLES = {
    1: "Commit 1: baseline import of shop-api",
    2: "Commit 2: fix SQLi + eval, but add yaml.load and leak an AWS key",
    3: "Commit 3: rotate key to env var, upgrade flask + lodash",
    4: "Commit 4: git revert of commit 3 (regression) - incidents reopen",
}

V1 = '''import sqlite3, subprocess, hashlib, yaml
from flask import Flask, request
app = Flask(__name__)
DB_PASSWORD = "xK9#mP2$vL8qR5nTz4"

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


def _lock(lodash):
    return json.dumps({"name": "shop-api", "version": "1.0.0", "lockfileVersion": 3, "requires": True, "packages": {
        "": {"name": "shop-api", "version": "1.0.0", "dependencies": {"lodash": lodash}},
        "node_modules/lodash": {"version": lodash, "resolved": f"https://registry.npmjs.org/lodash/-/lodash-{lodash}.tgz"}}}, indent=2)


def _pkg(lodash):
    return json.dumps({"name": "shop-api", "version": "1.0.0", "dependencies": {"lodash": lodash}}, indent=2)


def _g(*a, check=True):
    return subprocess.run(["git", "-C", str(REPO), *a], check=check, capture_output=True, text=True)


def _commit(msg):
    _g("add", "-A"); _g("-c", "user.name=dev", "-c", "user.email=dev@shop.example", "commit", "-m", msg)


def _rm_readonly(func, path, _):
    os.chmod(path, stat.S_IWRITE); func(path)


def reset_repo():
    if REPO.exists():
        shutil.rmtree(REPO, onerror=_rm_readonly)
    REPO.mkdir(parents=True)
    _g("init", "-b", "main")


def steps_done():
    if not (REPO / ".git").exists():
        return 0
    r = _g("rev-list", "--count", "HEAD", check=False)
    return int(r.stdout.strip() or 0) if r.returncode == 0 else 0


def apply_step(n):
    """Mutate the working repo to step n and commit it. Returns the commit sha."""
    if n == 1:
        (REPO / "app.py").write_text(V1, encoding="utf-8")
        (REPO / "requirements.txt").write_text("flask==0.12\npyyaml==5.3\nrequests==2.31.0\n", encoding="utf-8")
        (REPO / "package.json").write_text(_pkg("4.17.15"), encoding="utf-8")
        (REPO / "package-lock.json").write_text(_lock("4.17.15"), encoding="utf-8")
        _commit("initial import of shop-api")
    elif n == 2:
        v2 = V1.replace('''cur.execute("SELECT * FROM users WHERE name = '" + name + "'")''', '''cur.execute("SELECT * FROM users WHERE name = ?", (name,))''') \
               .replace('return str(eval(request.args["expr"]))', 'import ast\n    return str(ast.literal_eval(request.args["expr"]))')
        v2 += '\ndef load_cfg(text):\n    return yaml.load(text)\n\nAWS_KEY = "AKIAABCDEFGHIJKLMNOP"\n'
        (REPO / "app.py").write_text(v2, encoding="utf-8")
        _commit("fix SQLi + eval; add config loader")
    elif n == 3:
        v3 = (REPO / "app.py").read_text(encoding="utf-8").replace('AWS_KEY = "AKIAABCDEFGHIJKLMNOP"\n', 'import os\nAWS_KEY = os.environ.get("AWS_KEY")\n')
        (REPO / "app.py").write_text(v3, encoding="utf-8")
        (REPO / "requirements.txt").write_text("flask==2.3.3\npyyaml==5.3\nrequests==2.31.0\n", encoding="utf-8")
        (REPO / "package.json").write_text(_pkg("4.17.21"), encoding="utf-8")
        (REPO / "package-lock.json").write_text(_lock("4.17.21"), encoding="utf-8")
        _commit("rotate key to env, upgrade flask + lodash")
    elif n == 4:
        _g("-c", "user.name=dev", "-c", "user.email=dev@shop.example", "revert", "--no-edit", "HEAD")
    else:
        raise ValueError("no such step")
    return _g("rev-parse", "HEAD").stdout.strip()


def seed(store, steps=3, backdate=True, quiet=False):
    """Build the repo up to `steps` commits, scanning each; returns the list of scan results."""
    from cloudsentry.cli import do_scan
    reset_repo()
    store.upsert_repo(REPO_NAME, REPO, "main", "HIGH")
    now = time.time(); offs = {1: 6 * 86400, 2: 2 * 86400, 3: 0, 4: -0}
    out = []
    for n in range(1, steps + 1):
        apply_step(n)
        ts = now - offs[n] if backdate else None
        out.append(do_scan(REPO, store, now=ts, quiet=quiet, trigger="PUSH", repo_name=REPO_NAME))
    return out


def next_step_title():
    n = steps_done() + 1
    return n, TITLES.get(n)
