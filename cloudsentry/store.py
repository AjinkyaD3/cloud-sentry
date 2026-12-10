"""SQLite store: scans, findings, incidents (Open -> Acknowledged -> Resolved, reopen), webhook deliveries, alert log.
(Report: PostgreSQL in the target architecture; SQLite is the Stage I prototype store. Schema mirrors SRS B6 conceptually.)"""
import sqlite3, json, time

SCHEMA = """
CREATE TABLE IF NOT EXISTS repos(name TEXT PRIMARY KEY, path TEXT, default_branch TEXT DEFAULT 'main', blocking_severity TEXT DEFAULT 'HIGH');
CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY, repo TEXT, branch TEXT, commit_sha TEXT, ts REAL, score INTEGER, n_new INT, n_existing INT, n_fixed INT);
CREATE TABLE IF NOT EXISTS findings(id INTEGER PRIMARY KEY, scan_id INT, fingerprint TEXT, data TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS incidents(id INTEGER PRIMARY KEY, repo TEXT, fingerprint TEXT, title TEXT, severity TEXT,
    status TEXT, opened_ts REAL, resolved_ts REAL, opened_commit TEXT, history TEXT);
CREATE TABLE IF NOT EXISTS explanations(fingerprint TEXT PRIMARY KEY, data TEXT);
CREATE TABLE IF NOT EXISTS deliveries(id TEXT PRIMARY KEY, ts REAL, event TEXT, repo TEXT, scan_id INT);
CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY, incident_id INT, channel TEXT, ts REAL, subject TEXT, status TEXT);
"""
# columns added after the first prototype (added with ALTER so old DBs keep working)
MIGRATIONS = {
    "scans": [("duration", "REAL"), ("engines", "TEXT"), ("trigger_type", "TEXT"), ("pr_number", "INT"),
              ("status", "TEXT DEFAULT 'COMPLETED'"), ("error", "TEXT"), ("pr_comment", "TEXT"), ("pr_failed", "INT"),
              ("base_branch", "TEXT")],
    "findings": [("state", "TEXT DEFAULT 'EXISTING'")],
    "incidents": [("detail", "TEXT"), ("acked_ts", "REAL")],
}


class Store:
    def __init__(self, path="cloudsentry.db"):
        self.db = sqlite3.connect(path, check_same_thread=False); self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        for tbl, cols in MIGRATIONS.items():
            have = {r["name"] for r in self.db.execute(f"PRAGMA table_info({tbl})")}
            for c, t in cols:
                if c not in have:
                    self.db.execute(f"ALTER TABLE {tbl} ADD COLUMN {c} {t}")
        self.db.commit()

    # ---- repos ----
    def upsert_repo(self, name, path, default_branch="main", blocking_severity="HIGH"):
        self.db.execute("INSERT OR REPLACE INTO repos VALUES(?,?,?,?)", (name, str(path), default_branch, blocking_severity)); self.db.commit()

    def repos(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM repos ORDER BY name")]

    def repo(self, name):
        r = self.db.execute("SELECT * FROM repos WHERE name=?", (name,)).fetchone()
        return dict(r) if r else None

    # ---- scans / findings ----
    def last_scan_fps(self, repo, branch):
        r = self.db.execute("SELECT id FROM scans WHERE repo=? AND branch=? AND status='COMPLETED' ORDER BY id DESC LIMIT 1", (repo, branch)).fetchone()
        if not r: return set(), None
        fps = {x["fingerprint"] for x in self.db.execute("SELECT fingerprint FROM findings WHERE scan_id=? AND state!='FIXED'", (r["id"],))}
        return fps, r["id"]

    def fixed_findings_data(self, repo, branch, fixed_fps):
        """Finding payloads for fingerprints that disappeared (taken from the previous scan of that branch)."""
        _, sid = self.last_scan_fps(repo, branch)
        out = []
        for fp in fixed_fps:
            r = self.db.execute("SELECT data FROM findings WHERE scan_id=? AND fingerprint=?", (sid, fp)).fetchone()
            if r: out.append(json.loads(r["data"]))
        return out

    def save_scan(self, repo, branch, sha, findings, n_new, n_existing, n_fixed, score, now=None, *,
                  new_fps=None, fixed=None, duration=None, engines=None, trigger="MANUAL", pr_number=None,
                  status="COMPLETED", error=None, pr_comment=None, pr_failed=None, base_branch=None):
        now = now or time.time(); new_fps = new_fps or set()
        cur = self.db.execute(
            "INSERT INTO scans(repo,branch,commit_sha,ts,score,n_new,n_existing,n_fixed,duration,engines,trigger_type,pr_number,status,error,pr_comment,pr_failed,base_branch)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (repo, branch, sha, now, score, n_new, n_existing, n_fixed, duration, json.dumps(engines or {}), trigger, pr_number,
             status, error, pr_comment, None if pr_failed is None else int(pr_failed), base_branch))
        sid = cur.lastrowid
        for f in findings:
            self.db.execute("INSERT INTO findings(scan_id,fingerprint,data,status,state) VALUES(?,?,?,?,?)",
                            (sid, f["fingerprint"], json.dumps(f), "open", "NEW" if f["fingerprint"] in new_fps else "EXISTING"))
        for f in fixed or []:
            self.db.execute("INSERT INTO findings(scan_id,fingerprint,data,status,state) VALUES(?,?,?,?,?)",
                            (sid, f["fingerprint"], json.dumps(f), "fixed", "FIXED"))
        self.db.commit(); return sid

    def scans(self, repo):
        return [dict(r) for r in self.db.execute("SELECT * FROM scans WHERE repo=? ORDER BY id", (repo,))]

    def scan(self, sid):
        r = self.db.execute("SELECT * FROM scans WHERE id=?", (sid,)).fetchone()
        return dict(r) if r else None

    def scan_findings(self, sid):
        out = []
        for r in self.db.execute("SELECT id, fingerprint, data, state FROM findings WHERE scan_id=? ORDER BY id", (sid,)):
            d = json.loads(r["data"]); d["row_id"] = r["id"]; d["state"] = r["state"]; out.append(d)
        return out

    def finding_row(self, row_id):
        r = self.db.execute("SELECT f.id, f.scan_id, f.fingerprint, f.data, f.state, s.repo, s.commit_sha, s.ts FROM findings f JOIN scans s ON s.id=f.scan_id WHERE f.id=?", (row_id,)).fetchone()
        if not r: return None
        d = json.loads(r["data"]); d.update(row_id=r["id"], scan_id=r["scan_id"], state=r["state"], repo=r["repo"], commit_sha=r["commit_sha"], scan_ts=r["ts"])
        return d

    def finding_history(self, repo, fp):
        return [dict(sid=r["scan_id"], state=r["state"], sha=r["commit_sha"], ts=r["ts"]) for r in self.db.execute(
            "SELECT f.scan_id, f.state, s.commit_sha, s.ts FROM findings f JOIN scans s ON s.id=f.scan_id WHERE s.repo=? AND f.fingerprint=? ORDER BY s.id", (repo, fp))]

    # ---- incident engine ----
    def update_incidents(self, repo, findings, fixed_fps, sha, now=None):
        now = now or time.time(); events = []
        for f in findings:
            if f["severity"] not in ("CRITICAL", "HIGH"): continue
            row = self.db.execute("SELECT * FROM incidents WHERE repo=? AND fingerprint=?", (repo, f["fingerprint"])).fetchone()
            title = f"{f['rule_id']} in {f['file']}" + (f":{f['line_start']}" if f["line_start"] else "")
            if not row:
                detail = json.dumps({k: f.get(k) for k in ("message", "category", "file", "line_start", "package", "version", "fixed_version", "rule_id", "cwe")})
                cur = self.db.execute("INSERT INTO incidents(repo,fingerprint,title,severity,status,opened_ts,opened_commit,history,detail) VALUES(?,?,?,?,?,?,?,?,?)",
                                      (repo, f["fingerprint"], title, f["severity"], "OPEN", now, sha, json.dumps([[now, "OPENED", sha]]), detail))
                events.append(("OPENED", title, f["severity"]))
                self.db.execute("INSERT INTO alerts(incident_id,channel,ts,subject,status) VALUES(?,?,?,?,?)",
                                (cur.lastrowid, "EMAIL", now, f"[CloudSentry] {f['severity']} incident opened: {title}", "LOGGED"))
            elif row["status"] == "RESOLVED":
                h = json.loads(row["history"]) + [[now, "REOPENED", sha]]
                self.db.execute("UPDATE incidents SET status='OPEN', resolved_ts=NULL, acked_ts=NULL, history=? WHERE id=?", (json.dumps(h), row["id"]))
                events.append(("REOPENED", row["title"], row["severity"]))
                self.db.execute("INSERT INTO alerts(incident_id,channel,ts,subject,status) VALUES(?,?,?,?,?)",
                                (row["id"], "EMAIL", now, f"[CloudSentry] {row['severity']} incident REOPENED: {row['title']}", "LOGGED"))
        for fp in fixed_fps:
            row = self.db.execute("SELECT * FROM incidents WHERE repo=? AND fingerprint=? AND status!='RESOLVED'", (repo, fp)).fetchone()
            if row:
                h = json.loads(row["history"]) + [[now, "AUTO_RESOLVED", sha]]
                self.db.execute("UPDATE incidents SET status='RESOLVED', resolved_ts=?, history=? WHERE id=?", (now, json.dumps(h), row["id"]))
                events.append(("RESOLVED", row["title"], row["severity"], now - row["opened_ts"]))
        self.db.commit(); return events

    def acknowledge(self, incident_id, now=None):
        now = now or time.time()
        row = self.db.execute("SELECT history, status FROM incidents WHERE id=?", (incident_id,)).fetchone()
        if not row or row["status"] != "OPEN": return False
        h = json.loads(row["history"]) + [[now, "ACKNOWLEDGED", None]]
        self.db.execute("UPDATE incidents SET status='ACKNOWLEDGED', acked_ts=?, history=? WHERE id=? AND status='OPEN'", (now, json.dumps(h), incident_id))
        self.db.commit(); return True

    def resolve(self, incident_id, now=None):
        """Manual resolve (UI button). A later scan that still reports the fingerprint will REOPEN it."""
        now = now or time.time()
        row = self.db.execute("SELECT history, status FROM incidents WHERE id=?", (incident_id,)).fetchone()
        if not row or row["status"] == "RESOLVED": return False
        h = json.loads(row["history"]) + [[now, "RESOLVED", "manual"]]
        self.db.execute("UPDATE incidents SET status='RESOLVED', resolved_ts=?, history=? WHERE id=?", (now, json.dumps(h), incident_id))
        self.db.commit(); return True

    def incidents(self, repo):
        return [dict(r) for r in self.db.execute("SELECT * FROM incidents WHERE repo=? ORDER BY id", (repo,))]

    def incident(self, iid):
        r = self.db.execute("SELECT * FROM incidents WHERE id=?", (iid,)).fetchone()
        return dict(r) if r else None

    def alerts(self, repo, limit=30):
        return [dict(r) for r in self.db.execute(
            "SELECT a.* FROM alerts a JOIN incidents i ON i.id=a.incident_id WHERE i.repo=? ORDER BY a.id DESC LIMIT ?", (repo, limit))]

    # ---- webhook idempotency ----
    def seen_delivery(self, delivery_id):
        return self.db.execute("SELECT 1 FROM deliveries WHERE id=?", (delivery_id,)).fetchone() is not None

    def record_delivery(self, delivery_id, event, repo, scan_id=None, now=None):
        self.db.execute("INSERT OR IGNORE INTO deliveries VALUES(?,?,?,?,?)", (delivery_id, now or time.time(), event, repo, scan_id)); self.db.commit()

    def deliveries(self, limit=20):
        return [dict(r) for r in self.db.execute("SELECT * FROM deliveries ORDER BY ts DESC LIMIT ?", (limit,))]

    # ---- explanations cache ----
    def get_expl(self, fp):
        r = self.db.execute("SELECT data FROM explanations WHERE fingerprint=?", (fp,)).fetchone()
        return json.loads(r["data"]) if r else None

    def put_expl(self, fp, data):
        self.db.execute("INSERT OR REPLACE INTO explanations VALUES(?,?)", (fp, json.dumps(data))); self.db.commit()
