"""Flask interface for the existing CloudSentry prototype."""
import hashlib
import hmac
import json
import os
import time
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from statistics import mean
from threading import RLock
from uuid import uuid4

import markdown
from flask import (
    Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for,
)
from markupsafe import Markup
from werkzeug.exceptions import HTTPException

from cloudsentry import explain
from cloudsentry.cli import do_scan
from cloudsentry.store import Store
from demo import story

EMAIL = "demo@cloudsentry.dev"
SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
STATES = ("NEW", "EXISTING", "FIXED")
INCIDENT_STATES = ("OPEN", "ACKNOWLEDGED", "RESOLVED")
FILTERS = {"severity": SEVERITIES, "state": STATES, "type": ("SAST", "SCA", "SECRET")}
RESET_TABLES = ("findings", "alerts", "deliveries", "incidents", "scans", "explanations", "repos")


class CommentHTML(HTMLParser):
    """Allow formatting and disclosure elements in Markdown derived from scanned files."""

    tags = frozenset("""
        h1 h2 h3 h4 h5 h6 p strong em ul ol li blockquote table thead tbody
        tr th td pre code details summary br hr
    """.split())

    def __init__(self, source):
        super().__init__()
        self.parts = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in self.tags:
            self.parts.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in self.tags:
            self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        self.parts.append(escape(data))


def comment_html(source):
    rendered = markdown.markdown(source or "", extensions=["tables", "fenced_code"])
    return Markup("".join(CommentHTML(rendered).parts))


def duration(seconds):
    if seconds is None:
        return "—"
    minutes = int(max(0, seconds) // 60)
    days, remaining = divmod(minutes, 1440)
    hours, minutes = divmod(remaining, 60)
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def timestamp(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%d %b %Y, %H:%M UTC") if ts else "—"


def scan_time(seconds):
    return f"{seconds:.2f}s" if seconds is not None else "—"


def latest(rows):
    return rows[-1] if rows else None


def get_store():
    if "store" not in g:
        with g.write_lock:
            g.store = Store(g.db_path)
    return g.store


def repo_or_404(name):
    repo = get_store().repo(name)
    if repo is None:
        abort(404, description="Repository not found.")
    return repo


def selected_repo():
    name = request.args.get("repo")
    if name:
        return repo_or_404(name)
    repos = get_store().repos()
    return repos[0] if repos else None


def scan_for_page(repo, completed=False):
    scan_id = request.args.get("scan")
    if scan_id is not None:
        if not scan_id.isascii() or not scan_id.isdecimal() or len(scan_id) > 18:
            abort(404, description="Scan not found.")
        return row_or_404(get_store().scan, int(scan_id), "Scan")
    scans = get_store().scans(repo["name"]) if repo else []
    return latest([s for s in scans if s["status"] == "COMPLETED"] if completed else scans)


def row_or_404(lookup, row_id, label):
    if row_id > 2**63 - 1:
        abort(404, description=f"{label} not found.")
    row = lookup(row_id)
    if row is None:
        abort(404, description=f"{label} not found.")
    return row


def filtered_findings(rows):
    fields = {"severity": "severity", "state": "state", "type": "category"}
    return [
        row for row in rows
        if all(request.args.get(key, "all") in ("all", row[field])
               for key, field in fields.items())
    ]


def display_finding(row):
    row = dict(row)
    snippet = row.get("snippet") or ""
    if row["category"] == "SECRET":
        # Older scanners do not guarantee that every credential format is masked.
        row["snippet"] = "[REDACTED]" if snippet else ""
    elif snippet:
        row["snippet"] = explain.redact(snippet)
    return row


def incident_metrics(incidents):
    resolved = [row["resolved_ts"] - row["opened_ts"] for row in incidents
                if row["status"] == "RESOLVED" and row["resolved_ts"] is not None]
    acknowledged = [row["acked_ts"] - row["opened_ts"] for row in incidents
                    if row["acked_ts"] is not None]
    return {
        "open_incidents": sum(row["status"] in INCIDENT_STATES[:2] for row in incidents),
        "mttr_seconds": mean(resolved) if resolved else None,
        "mtta_seconds": mean(acknowledged) if acknowledged else None,
    }


def health_scans(repo, scans):
    """Repo health (score, trend, counts) is judged on completed scans of the default branch; PR scans are shown on Scans / PR Comment."""
    done = [s for s in scans if s["status"] == "COMPLETED"]
    main = [s for s in done if repo and s["branch"] == repo["default_branch"]]
    return main or done


def metrics(scans, incidents):
    current = latest(scans)
    score = current["score"] if current else None
    band = next((band for limit, band in ((90, "A"), (75, "B"), (60, "C"), (40, "D"), (0, "F"))
                 if score is not None and score >= limit), None)
    return dict(score=score, band=band, **incident_metrics(incidents), trend=[
        dict(scan_id=s["id"], sha=s["commit_sha"], ts=s["ts"],
             open_findings=s["n_new"] + s["n_existing"], score=s["score"])
        for s in scans if s["status"] == "COMPLETED"
    ])


def chart_points(trend):
    ceiling = max((p["open_findings"] for p in trend), default=0) or 1
    return [
        dict(p, x=40 + i * 640 / max(1, len(trend) - 1),
             finding_y=150 - 125 * p["open_findings"] / ceiling,
             score_y=150 - 125 * p["score"] / 100)
        for i, p in enumerate(trend)
    ]


def clear_demo(store):
    with store.db:
        for table in RESET_TABLES:
            store.db.execute(f"DELETE FROM {table}")


def run_scan(path, store, **options):
    """Adapt the prototype's missing-path and missing failed-scan-ID behavior."""
    invalid = not path.is_dir()
    if invalid:
        # A missing directory can produce an empty completed scan in the prototype.
        # Suppress incident updates for that run before labeling its result failed.
        options["default_branch"] = ""
    result = do_scan(path, store, quiet=True, **options)
    if invalid:
        message = "Scan path does not exist or is not a directory."
        if result["scan_id"] is not None:
            with store.db:
                store.db.execute(
                    "UPDATE scans SET status='FAILED', error=?, n_new=0, n_existing=0, "
                    "n_fixed=0, pr_comment=NULL, pr_failed=NULL WHERE id=?",
                    (message, result["scan_id"]),
                )
                store.db.execute("DELETE FROM findings WHERE scan_id=?", (result["scan_id"],))
        result.update(status="FAILED", error=message, failed=True)
    if result["scan_id"] is None:
        saved = latest(store.scans(result["name"]))
        result["scan_id"] = saved["id"] if saved else None
    return result


def error(code, message, status):
    return jsonify(code=code, message=message), status


def signature(secret, body):
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def create_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = "cloudsentry-stage-one-demo-session"
    app.config.update(
        CS_DB=db_path or os.getenv("CS_DB") or "demo/demo.db",
        CS_WEBHOOK_SECRET=os.getenv("CS_WEBHOOK_SECRET", "cloudsentry-demo-secret"),
    )
    write_lock = RLock()

    @app.before_request
    def authorize():
        g.db_path = app.config["CS_DB"]
        g.write_lock = write_lock
        if request.endpoint in {"login", "static", "github_webhook", "health"}:
            return
        if session.get("email") != EMAIL:
            if request.path.startswith("/api/"):
                return error("unauthorized", "Sign in to use the API.", 401)
            return redirect(url_for("login"))

    @app.teardown_request
    def close_store(_exception):
        if "store" in g:
            g.store.db.close()

    @app.errorhandler(HTTPException)
    def http_error(exc):
        if request.path.startswith("/api/"):
            code = exc.name.lower().replace(" ", "_")
            response = exc.get_response()
            response.set_data(app.json.dumps(dict(code=code, message=exc.description)))
            response.content_type = "application/json"
            return response
        return exc

    @app.errorhandler(500)
    def server_error(exc):
        if request.path.startswith("/api/"):
            return error("internal_error", "The request could not be completed.", 500)
        return exc

    app.jinja_env.filters.update(duration=duration, timestamp=timestamp, scan_time=scan_time)
    app.jinja_env.globals.update(
        severities=SEVERITIES, states=STATES, incident_states=INCIDENT_STATES,
    )

    @app.get("/healthz")
    def health():
        return jsonify(status="ok")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if request.form.get("email") == EMAIL and request.form.get("password") == "demo123":
                session.clear()
                session["email"] = EMAIL
                return redirect(url_for("overview"))
            flash("Incorrect email or password.", "error")
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/")
    def overview():
        store = get_store()
        repo = selected_repo()
        scans = health_scans(repo, store.scans(repo["name"]) if repo else [])
        incidents = store.incidents(repo["name"]) if repo else []
        scan = latest(scans)
        findings = store.scan_findings(scan["id"]) if scan else []
        open_findings = [row for row in findings if row["state"] != "FIXED"]
        counts = {sev: sum(row["severity"] == sev for row in open_findings) for sev in SEVERITIES}
        data = metrics(scans, incidents)
        return render_template(
            "overview.html", repo=repo, scan=scan, metrics=data, counts=counts,
            engines=json.loads(scan["engines"] or "{}") if scan else {},
            points=chart_points(data["trend"]), finding_count=len(open_findings),
            open_incidents=[row for row in incidents if row["status"] in INCIDENT_STATES[:2]][:5],
        )

    @app.post("/scan")
    def scan_now():
        store = get_store()
        name = request.form.get("repo")
        path_value = request.form.get("path", "").strip()
        if not path_value:
            flash("Enter a repository path.", "error")
            return redirect(url_for("overview", repo=name or None))
        path = Path(path_value).resolve()
        with write_lock:
            repo = store.repo(name) if name else None
            if repo is None or Path(repo["path"]).resolve() != path:
                name = path.name or name or "repository"
                store.upsert_repo(name, path)
                repo = store.repo(name)
            result = run_scan(path, store, trigger="MANUAL", repo_name=name,
                              default_branch=repo["default_branch"])
        if result["status"] == "FAILED":
            flash(result["error"] or "Scan failed.", "error")
        if result["scan_id"] is not None:
            return redirect(url_for("scan_detail", scan_id=result["scan_id"]))
        return redirect(url_for("scans_page", repo=name))

    @app.get("/findings")
    def findings_page():
        store = get_store()
        repo = selected_repo()
        scan = scan_for_page(repo)
        rows = store.scan_findings(scan["id"]) if scan else []
        return render_template(
            "findings.html", repo=store.repo(scan["repo"]) if scan else repo, scan=scan,
            rows=filtered_findings(rows), total=len(rows), filters=FILTERS,
        )

    def finding_details(row_id):
        store = get_store()
        row = display_finding(row_or_404(store.finding_row, row_id, "Finding"))
        with write_lock:
            explanation = explain.explain(row, store)
        return row, explanation

    @app.get("/findings/<int:row_id>")
    def finding_detail(row_id):
        store = get_store()
        row, explanation = finding_details(row_id)
        history = store.finding_history(row["repo"], row["fingerprint"])
        incident = next((i for i in store.incidents(row["repo"])
                         if i["fingerprint"] == row["fingerprint"]), None)
        return render_template(
            "finding.html", repo=store.repo(row["repo"]), row=row, explanation=explanation,
            history=history, incident=incident,
        )

    @app.get("/incidents")
    def incidents_page():
        store = get_store()
        repo = selected_repo()
        rows = store.incidents(repo["name"]) if repo else []
        groups = {state: [i for i in rows if i["status"] == state] for state in INCIDENT_STATES}
        return render_template(
            "incidents.html", repo=repo, groups=groups, now=time.time(),
            metrics=incident_metrics(rows), alerts=store.alerts(repo["name"]) if repo else [],
        )

    @app.get("/incidents/<int:incident_id>")
    def incident_detail(incident_id):
        store = get_store()
        row = row_or_404(store.incident, incident_id, "Incident")
        return render_template(
            "incident.html", repo=store.repo(row["repo"]), row=row,
            detail=json.loads(row["detail"] or "{}"), history=json.loads(row["history"] or "[]"),
        )

    def change_incident(incident_id, action):
        store = get_store()
        with write_lock:
            row_or_404(store.incident, incident_id, "Incident")
            if not action(incident_id):
                abort(409, description="This transition is unavailable for the incident's current status.")
            return store.incident(incident_id)

    @app.post("/incidents/<int:incident_id>/ack")
    def acknowledge_incident(incident_id):
        row = change_incident(incident_id, get_store().acknowledge)
        return redirect(url_for("incidents_page", repo=row["repo"]))

    @app.post("/incidents/<int:incident_id>/resolve")
    def resolve_incident(incident_id):
        row = change_incident(incident_id, get_store().resolve)
        return redirect(url_for("incidents_page", repo=row["repo"]))

    @app.get("/scans")
    def scans_page():
        repo = selected_repo()
        rows = get_store().scans(repo["name"]) if repo else []
        return render_template("scans.html", repo=repo, rows=rows[::-1])

    @app.get("/scans/<int:scan_id>")
    def scan_detail(scan_id):
        store = get_store()
        scan = row_or_404(store.scan, scan_id, "Scan")
        return render_template(
            "scan.html", repo=store.repo(scan["repo"]), scan=scan,
            engines=json.loads(scan["engines"] or "{}"),
        )

    @app.get("/pr-comment")
    def pr_comment():
        store = get_store()
        repo = selected_repo()
        scan = scan_for_page(repo, completed=True)
        if scan:
            repo = store.repo(scan["repo"])
        scans = store.scans(scan["repo"] if scan else repo["name"]) if scan or repo else []
        return render_template(
            "pr_comment.html", repo=repo, scan=scan, rows=scans[::-1],
            rendered=comment_html(scan["pr_comment"]) if scan else "",
        )

    @app.get("/demo")
    def demo_page():
        return render_template(
            "demo.html", repo=selected_repo(), titles=story.TITLES, done=story.steps_done(),
            deliveries=get_store().deliveries(10), result=session.pop("webhook_result", None),
        )

    @app.post("/demo/next")
    def demo_next():
        store = get_store()
        with write_lock:
            step = story.steps_done() + 1
            if step in story.TITLES:
                if step == 1:
                    story.reset_repo()
                store.upsert_repo(story.REPO_NAME, story.REPO)
                story.apply_step(step)
                run_scan(story.REPO, store, trigger="PUSH", repo_name=story.REPO_NAME)
        return redirect(url_for("demo_page"))

    @app.post("/demo/reset")
    def demo_reset():
        store = get_store()
        with write_lock:
            clear_demo(store)
            story.seed(store, 3, quiet=True)
        session.pop("last_demo_delivery", None)
        session.pop("webhook_result", None)
        return redirect(url_for("demo_page"))

    @app.post("/demo/webhook/<mode>")
    def demo_webhook(mode):
        if mode not in {"valid", "invalid", "replay"}:
            abort(404)
        prior = session.get("last_demo_delivery")
        if mode == "replay" and prior is None:
            flash("Send a valid delivery before replaying it.", "error")
            return redirect(url_for("demo_page"))
        repo = get_store().repo(story.REPO_NAME) or selected_repo()
        name = prior["repo"] if mode == "replay" else (repo["name"] if repo else story.REPO_NAME)
        base = prior["base"] if mode == "replay" else (repo["default_branch"] if repo else "main")
        delivery = prior["id"] if mode == "replay" else uuid4().hex
        body = json.dumps(dict(
            action="opened", number=1, repository={"name": name},
            pull_request={"head": {"ref": "demo-pr"}, "base": {"ref": base}},
        )).encode()
        digest = signature(app.config["CS_WEBHOOK_SECRET"], body)
        # Supply a separate request context so the webhook owns its Store and teardown.
        with app.app_context():
            response = app.test_client().post(
                "/api/webhooks/github", data=body, content_type="application/json",
                headers={"X-Hub-Signature-256": "sha256=" + "0" * 64 if mode == "invalid" else digest,
                         "X-GitHub-Delivery": delivery, "X-GitHub-Event": "pull_request"},
            )
        if mode == "valid" and response.status_code == 202:
            session["last_demo_delivery"] = dict(id=delivery, repo=name, base=base)
        session["webhook_result"] = dict(status=response.status_code, body=response.get_json())
        return redirect(url_for("demo_page"))

    @app.post("/api/webhooks/github")
    def github_webhook():
        body = request.get_data()
        supplied = request.headers.get("X-Hub-Signature-256", "")
        expected = signature(app.config["CS_WEBHOOK_SECRET"], body)
        if not supplied.isascii() or not hmac.compare_digest(supplied, expected):
            return error("invalid_signature", "The webhook signature is invalid.", 401)
        delivery = request.headers.get("X-GitHub-Delivery", "").strip()
        if not delivery:
            return error("missing_delivery", "X-GitHub-Delivery is required.", 400)
        event = request.headers.get("X-GitHub-Event", "")
        try:
            with write_lock:
                return process_delivery(delivery, event, body)
        except Exception:
            return error("scan_error", "The webhook could not be processed.", 500)

    @app.get("/api/repos")
    def api_repos():
        return jsonify(get_store().repos())

    @app.get("/api/repos/<name>/scans")
    def api_scans(name):
        return jsonify(get_store().scans(repo_or_404(name)["name"]))

    @app.get("/api/scans/<int:scan_id>")
    def api_scan(scan_id):
        return jsonify(row_or_404(get_store().scan, scan_id, "Scan"))

    @app.get("/api/repos/<name>/findings")
    def api_findings(name):
        store = get_store()
        scan = latest(store.scans(repo_or_404(name)["name"]))
        rows = store.scan_findings(scan["id"]) if scan else []
        return jsonify([display_finding(row) for row in filtered_findings(rows)])

    @app.get("/api/findings/<int:row_id>")
    def api_finding(row_id):
        row, explanation = finding_details(row_id)
        return jsonify(dict(row, explanation=explanation))

    @app.get("/api/repos/<name>/incidents")
    def api_incidents(name):
        return jsonify(get_store().incidents(repo_or_404(name)["name"]))

    @app.patch("/api/incidents/<int:incident_id>")
    def api_change_incident(incident_id):
        data = request.get_json(silent=True)
        action = data.get("action") if isinstance(data, dict) else None
        if action not in ("acknowledge", "resolve"):
            return error("invalid_action", "Choose acknowledge or resolve.", 400)
        store = get_store()
        return jsonify(change_incident(incident_id, store.acknowledge if action == "acknowledge" else store.resolve))

    @app.get("/api/repos/<name>/metrics")
    def api_metrics(name):
        store = get_store()
        repo_or_404(name)
        return jsonify(metrics(health_scans(store.repo(name), store.scans(name)), store.incidents(name)))

    return app


def process_delivery(delivery, event, body):
    store = get_store()
    if store.seen_delivery(delivery):
        return jsonify(status="duplicate", delivery=delivery)
    if event == "ping":
        store.record_delivery(delivery, event, None)
        return jsonify(status="pong")
    if event not in {"push", "pull_request"}:
        store.record_delivery(delivery, event, None)
        return jsonify(status="ignored")
    try:
        payload = json.loads(body)
    except (ValueError, UnicodeError):
        return error("invalid_payload", "Expected a JSON object.", 400)
    if not isinstance(payload, dict):
        return error("invalid_payload", "Expected a JSON object.", 400)
    repository = payload.get("repository")
    name = repository.get("name") if isinstance(repository, dict) else None
    if not isinstance(name, str):
        name = None
    base = number = None
    if event == "pull_request":
        if payload.get("action") not in ("opened", "synchronize", "reopened"):
            store.record_delivery(delivery, event, name)
            return jsonify(status="ignored")
        try:
            branch = payload["pull_request"]["head"]["ref"]
            base = payload["pull_request"]["base"]["ref"]
            number = payload["number"]
        except (KeyError, TypeError):
            return error("invalid_payload", "PR head, base, and number are required.", 400)
        if not all(isinstance(ref, str) and ref for ref in (branch, base)) or type(number) is not int:
            return error("invalid_payload", "PR head, base, and number are required.", 400)
        trigger = "PR"
    else:
        ref = payload.get("ref")
        if not isinstance(ref, str) or not ref:
            return error("invalid_payload", "Push ref is required.", 400)
        if not ref.startswith("refs/heads/") or ref == "refs/heads/":
            store.record_delivery(delivery, event, name)
            return jsonify(status="ignored")
        branch = ref.removeprefix("refs/heads/")
        trigger = "PUSH"
    repo = store.repo(name) if name else None
    if repo is None:
        return error("unknown_repo", "Repository is not registered.", 404)
    result = run_scan(
        Path(repo["path"]), store, branch=branch, default_branch=repo["default_branch"],
        base_branch=base, trigger=trigger, pr_number=number, repo_name=name,
    )
    store.record_delivery(delivery, event, name, result["scan_id"])
    if result["status"] == "FAILED":
        return error("scan_error", "The repository scan failed.", 500)
    return jsonify(
        status="scan_completed", scan_id=result["scan_id"],
        check="failure" if result["failed"] else "success",
        new=len(result["new"]), fixed=len(result["fixed"]),
    ), 202
