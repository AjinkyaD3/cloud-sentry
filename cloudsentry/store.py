"""SQLite store: scans, findings, incidents (Open -> Acknowledged -> Resolved, reopen)."""
import sqlite3, json, time

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY, repo TEXT, branch TEXT, commit_sha TEXT, ts REAL, score INTEGER, n_new INT, n_existing INT, n_fixed INT);
CREATE TABLE IF NOT EXISTS findings(id INTEGER PRIMARY KEY, scan_id INT, fingerprint TEXT, data TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS incidents(id INTEGER PRIMARY KEY, repo TEXT, fingerprint TEXT, title TEXT, severity TEXT,
    status TEXT, opened_ts REAL, resolved_ts REAL, opened_commit TEXT, history TEXT);
CREATE TABLE IF NOT EXISTS explanations(fingerprint TEXT PRIMARY KEY, data TEXT);
"""

class Store:
    def __init__(self, path="cloudsentry.db"):
        self.db = sqlite3.connect(path); self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def last_scan_fps(self, repo, branch):
        r = self.db.execute("SELECT id FROM scans WHERE repo=? AND branch=? ORDER BY id DESC LIMIT 1", (repo, branch)).fetchone()
        if not r: return set(), None
        fps = {x["fingerprint"] for x in self.db.execute("SELECT fingerprint FROM findings WHERE scan_id=?", (r["id"],))}
        return fps, r["id"]

    def save_scan(self, repo, branch, sha, findings, n_new, n_existing, n_fixed, score, now=None):
        now = now or time.time()
        cur = self.db.execute("INSERT INTO scans(repo,branch,commit_sha,ts,score,n_new,n_existing,n_fixed) VALUES(?,?,?,?,?,?,?,?)",
                              (repo, branch, sha, now, score, n_new, n_existing, n_fixed))
        sid = cur.lastrowid
        for f in findings:
            self.db.execute("INSERT INTO findings(scan_id,fingerprint,data,status) VALUES(?,?,?,?)",
                            (sid, f["fingerprint"], json.dumps(f), "open"))
        self.db.commit(); return sid

    # ---- incident engine ----
    def update_incidents(self, repo, findings, fixed_fps, sha, now=None):
        now = now or time.time(); events = []
        for f in findings:
            if f["severity"] not in ("CRITICAL", "HIGH"): continue
            row = self.db.execute("SELECT * FROM incidents WHERE repo=? AND fingerprint=?", (repo, f["fingerprint"])).fetchone()
            title = f"{f['rule_id']} in {f['file']}" + (f":{f['line_start']}" if f["line_start"] else "")
            if not row:
                self.db.execute("INSERT INTO incidents(repo,fingerprint,title,severity,status,opened_ts,opened_commit,history) VALUES(?,?,?,?,?,?,?,?)",
                                (repo, f["fingerprint"], title, f["severity"], "OPEN", now, sha, json.dumps([[now, "OPEN", sha]])))
                events.append(("OPENED", title, f["severity"]))
            elif row["status"] == "RESOLVED":
                h = json.loads(row["history"]) + [[now, "REOPENED", sha]]
                self.db.execute("UPDATE incidents SET status='OPEN', resolved_ts=NULL, history=? WHERE id=?", (json.dumps(h), row["id"]))
                events.append(("REOPENED", row["title"], row["severity"]))
        for fp in fixed_fps:
            row = self.db.execute("SELECT * FROM incidents WHERE repo=? AND fingerprint=? AND status!='RESOLVED'", (repo, fp)).fetchone()
            if row:
                h = json.loads(row["history"]) + [[now, "RESOLVED", sha]]
                self.db.execute("UPDATE incidents SET status='RESOLVED', resolved_ts=?, history=? WHERE id=?", (now, json.dumps(h), row["id"]))
                events.append(("RESOLVED", row["title"], row["severity"], now - row["opened_ts"]))
        self.db.commit(); return events

    def acknowledge(self, incident_id, now=None):
        now = now or time.time()
        row = self.db.execute("SELECT history FROM incidents WHERE id=?", (incident_id,)).fetchone()
        h = json.loads(row["history"]) + [[now, "ACKNOWLEDGED", None]]
        self.db.execute("UPDATE incidents SET status='ACKNOWLEDGED', history=? WHERE id=? AND status='OPEN'", (json.dumps(h), incident_id))
        self.db.commit()

    def incidents(self, repo):
        return [dict(r) for r in self.db.execute("SELECT * FROM incidents WHERE repo=? ORDER BY id", (repo,))]

    def scans(self, repo):
        return [dict(r) for r in self.db.execute("SELECT * FROM scans WHERE repo=? ORDER BY id", (repo,))]

    def get_expl(self, fp):
        r = self.db.execute("SELECT data FROM explanations WHERE fingerprint=?", (fp,)).fetchone()
        return json.loads(r["data"]) if r else None

    def put_expl(self, fp, data):
        self.db.execute("INSERT OR REPLACE INTO explanations VALUES(?,?)", (fp, json.dumps(data))); self.db.commit()
