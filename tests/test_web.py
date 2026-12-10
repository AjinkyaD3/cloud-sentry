"""HTTP acceptance tests for the offline Stage I web application."""
import hashlib
import hmac
import json
import subprocess

import pytest

REPO = "t-repo"
SECRET = "test-webhook-secret"
HOOK = "/api/webhooks/github"
CREDENTIALS = {"email": "demo@cloudsentry.dev", "password": "demo123"}
PR = {
    "action": "opened",
    "number": 3,
    "repository": {"name": REPO},
    "pull_request": {"head": {"ref": "feature/demo"}, "base": {"ref": "main"}},
}


@pytest.fixture
def web(tmp_path, monkeypatch):
    for tool in ("SEMGREP", "TRIVY", "GITLEAKS"):
        monkeypatch.setenv(f"CS_DISABLE_{tool}", "1")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("CS_WEBHOOK_SECRET", SECRET)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "empty-git-config"))

    from cloudsentry.store import Store
    from demo import story
    from webapp import create_app

    repo = tmp_path / REPO
    repo.mkdir()
    (repo / "app.py").write_text("def calculate(text):\n    return eval(text)\n", encoding="utf-8")
    (repo / "requirements.txt").write_text("flask==0.12\npyyaml==5.3\n", encoding="utf-8")
    for args in (
        ("init", "-b", "main"),
        ("add", "."),
        ("-c", "user.name=Test", "-c", "user.email=test@example.test", "commit", "-m", "Fixture"),
    ):
        subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)

    db_path = tmp_path / "web.db"
    store = Store(db_path)
    try:
        store.upsert_repo(REPO, repo)
    finally:
        store.db.close()
    monkeypatch.setattr(story, "REPO", tmp_path / story.REPO_NAME)
    app = create_app(db_path)
    app.config["TESTING"] = True
    return app.test_client(), repo


def login(client):
    assert client.post("/login", data=CREDENTIALS).status_code == 302


def webhook(client, *, delivery="delivery-1", event="pull_request", payload=PR, valid=True):
    body = json.dumps(payload).encode()
    signed = hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    return client.post(HOOK, data=body, content_type="application/json", headers={
        "X-GitHub-Delivery": delivery,
        "X-GitHub-Event": event,
        "X-Hub-Signature-256": "sha256=" + (signed if valid else "0" * 64),
    })


def manual_scan(client, repo, name=REPO):
    response = client.post("/scan", data={"repo": name, "path": str(repo)})
    assert response.status_code == 302
    assert response.location.startswith("/scans/")
    return response.location


def test_auth(web):
    client, _ = web
    assert client.get("/").location == "/login"
    response = client.get("/api/repos")
    assert response.status_code == 401
    assert response.json["code"] == "unauthorized"
    assert client.get("/healthz").json == {"status": "ok"}
    assert client.get("/static/vendor/tailwind.js").status_code == 200
    assert client.post("/login", data=dict(CREDENTIALS, password="wrong")).status_code == 200
    assert client.get("/").status_code == 302
    login(client)
    assert client.get("/api/repos").json[0]["name"] == REPO
    assert client.post("/logout").location == "/login"
    assert client.get("/").status_code == 302


def test_signed_pull_request_creates_scan(web):
    client, _ = web
    response = webhook(client)
    assert response.status_code == 202
    assert response.json["status"] == "scan_completed"
    assert response.json["check"] == "failure"
    assert response.json["new"] > 0
    login(client)
    scan = client.get(f"/api/scans/{response.json['scan_id']}").json
    assert (scan["branch"], scan["base_branch"], scan["trigger_type"], scan["pr_number"]) == (
        "feature/demo", "main", "PR", 3,
    )
    assert scan["status"] == "COMPLETED"
    assert client.get(f"/api/repos/{REPO}/incidents").json == []


def test_invalid_signature_never_scans_or_records_delivery(web):
    client, _ = web
    response = webhook(client, valid=False)
    assert response.status_code == 401
    assert response.json["code"] == "invalid_signature"
    login(client)
    assert client.get(f"/api/repos/{REPO}/scans").json == []
    assert b"delivery-1" not in client.get("/demo").data


def test_duplicate_delivery_does_not_create_second_scan(web):
    client, _ = web
    assert webhook(client).status_code == 202
    response = webhook(client)
    assert response.status_code == 200
    assert response.json == {"status": "duplicate", "delivery": "delivery-1"}
    login(client)
    assert len(client.get(f"/api/repos/{REPO}/scans").json) == 1


def test_ping_and_ignored_actions_are_recorded(web):
    client, _ = web
    assert webhook(client, event="ping", payload={}).json == {"status": "pong"}
    assert webhook(client, event="ping", payload={}).json["status"] == "duplicate"
    closed = dict(PR, action="closed")
    assert webhook(client, delivery="closed", payload=closed).json == {"status": "ignored"}
    assert webhook(client, delivery="closed", payload=closed).json["status"] == "duplicate"
    assert webhook(client, delivery="").status_code == 400


def test_push_baseline_leaves_unchanged_pr_passing(web):
    client, _ = web
    push = webhook(client, delivery="push", event="push", payload={
        "ref": "refs/heads/main", "repository": {"name": REPO},
    })
    assert push.status_code == 202
    pr = webhook(client)
    assert pr.status_code == 202
    assert (pr.json["check"], pr.json["new"], pr.json["fixed"]) == ("success", 0, 0)


def test_manual_scan_pages_and_filtered_findings(web):
    client, repo = web
    login(client)
    location = manual_scan(client, repo)
    root = f"/api/repos/{REPO}"
    critical = client.get(f"{root}/findings?severity=CRITICAL").json
    assert critical
    assert {item["severity"] for item in critical} == {"CRITICAL"}
    assert len(client.get(f"{root}/findings").json) > len(critical)
    finding_id = critical[0]["row_id"]
    assert client.get(f"/api/findings/{finding_id}").json["explanation"]["source"] == "template"
    for path in ("/", "/findings", f"/findings/{finding_id}", "/scans", location, "/incidents"):
        assert client.get(path).status_code == 200, path
    preview = client.get("/pr-comment")
    assert preview.status_code == 200
    assert b"<details><summary>How to fix:" in preview.data
    assert b"<table>" in preview.data
    metrics = client.get(f"{root}/metrics").json
    assert metrics["open_incidents"] > 0
    assert len(metrics["trend"]) == 1


def test_incident_ack_and_resolve(web):
    client, repo = web
    login(client)
    manual_scan(client, repo)
    first, second, *_ = client.get(f"/api/repos/{REPO}/incidents").json
    path = f"/incidents/{first['id']}"
    assert client.post(path + "/ack").status_code == 302
    assert b"ACKNOWLEDGED" in client.get(path).data
    assert client.post(path + "/resolve").status_code == 302
    assert b"RESOLVED" in client.get(path).data

    api_path = f"/api/incidents/{second['id']}"
    assert client.patch(api_path, json={"action": "acknowledge"}).json["status"] == "ACKNOWLEDGED"
    assert client.patch(api_path, json={"action": "resolve"}).json["status"] == "RESOLVED"
    assert client.patch(api_path, json={"action": "resolve"}).status_code == 409


@pytest.mark.parametrize("as_file", [False, True])
def test_invalid_manual_scan_path_records_failure(web, as_file):
    client, repo = web
    login(client)
    path = repo.parent / "invalid-repo"
    if as_file:
        path.touch()
    location = manual_scan(client, path)
    response = client.get(location)
    assert response.status_code == 200
    assert b"Scan path does not exist or is not a directory." in response.data
    rows = client.get("/api/repos/invalid-repo/scans").json
    assert len(rows) == 1
    assert rows[0]["status"] == "FAILED"


def test_demo_reset_next_and_webhook_tester(web):
    client, _ = web
    login(client)
    assert client.post("/demo/reset").location == "/demo"
    assert [repo["name"] for repo in client.get("/api/repos").json] == ["shop-api"]
    scans = "/api/repos/shop-api/scans"
    assert len(client.get(scans).json) == 3
    assert client.post("/demo/next").location == "/demo"
    assert len(client.get(scans).json) == 4
    assert client.post("/demo/next").location == "/demo"
    assert len(client.get(scans).json) == 4

    for mode, status, expected in (
        ("valid", 202, b"scan_completed"),
        ("invalid", 401, b"invalid_signature"),
        ("replay", 200, b"duplicate"),
    ):
        response = client.post(f"/demo/webhook/{mode}", follow_redirects=True)
        assert f"HTTP {status}".encode() in response.data
        assert expected in response.data
    assert len(client.get(scans).json) == 5
