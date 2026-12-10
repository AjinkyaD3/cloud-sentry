# M1 web demo — build spec (Flask + Tailwind) for Codex

Goal: a clean, professional, **offline-capable** web UI over the existing Python engine. Do NOT change scanning,
fingerprint, comparison or incident logic (`cloudsentry/*`). Only add the `webapp/` package, tests and templates.
Read first: `AGENTS.md`, `docs/DEMO_SCOPE.md`, `cloudsentry/store.py` (the data API), `cloudsentry/cli.py::do_scan`,
`cloudsentry/explain.py`, `cloudsentry/report.py`, `demo/story.py`.

## Files to create
```
webapp/__init__.py
webapp/app.py            create_app(db_path=None) -> Flask ; `python -m webapp` runs on 127.0.0.1:5000 (env PORT overrides)
webapp/__main__.py       calls create_app().run(...)  (debug=False, threaded=True)
webapp/templates/*.html  base.html + one per page (Jinja2)
webapp/static/vendor/tailwind.js   ALREADY PRESENT (Tailwind play script, local). Use <script src="/static/vendor/tailwind.js">. NO external CDN, NO internet.
tests/test_web.py
```
Config: DB path = arg or env `CS_DB` or `demo/demo.db`. `app.secret_key` fixed. Webhook secret = env `CS_WEBHOOK_SECRET`
default `cloudsentry-demo-secret`. Open a `Store(db)` per request (`cloudsentry.store.Store`). All files UTF-8.

## Auth
Session login at `/login` (only user: `demo@cloudsentry.dev` / `demo123`). Every page except `/login`, `/static/*`
and `/api/webhooks/github` requires login (HTML pages redirect to /login; `/api/*` returns 401 JSON `{"code":"unauthorized","message":"..."}`).
Show the logged-in email and a Logout button in the sidebar.

## Layout / branding
Left dark sidebar (slate-900) with inline-SVG shield logo + wordmark **CloudSentry**, tagline "Detect · Explain · Resolve".
Nav: Overview, Findings, Incidents, Scans, PR Comment, Demo Lab. Top bar: repo name, branch, "Scan now" button.
Light content area (slate-50), white rounded cards with soft shadow, readable tables, severity badges:
CRITICAL red-600, HIGH orange-500, MEDIUM amber-500, LOW sky-500. State badges: NEW (green-ish "NEW"), EXISTING (slate), FIXED (emerald outline).
Incident status chips: OPEN red, ACKNOWLEDGED amber, RESOLVED green. Everything must look good at 1366x768. No JS framework; tiny vanilla JS only.
Long actions (scan, demo step, reset) are synchronous POSTs: on submit show a full-screen "Scanning…" overlay (vanilla JS), the server then redirects.
Footer on every page: "CloudSentry Stage I demo — SAST/SCA/secret results come from the tools labelled in the engine badges."

## Pages (query param `?repo=<name>`, default = first repo in `store.repos()`)
1. **GET /** Overview. Cards: Security score (big number + letter band A≥90,B≥75,C≥60,D≥40,F<40; formula caption "100 − (25·C + 10·H + 3·M + 1·L)"),
   Open incidents (count of OPEN+ACKNOWLEDGED), Findings in latest scan, MTTR (mean resolved_ts−opened_ts of resolved incidents, formatted "2d 4h" / "3m" /
   "—"; also show mean time-to-acknowledge if any acked_ts). Severity counts row for open findings of latest scan (state != FIXED).
   **Trend chart**: inline SVG (server-rendered, no libs) across all COMPLETED scans of the repo: line of open findings count + line of score,
   x = scan (label short sha), hover titles. Latest scan strip: commit, time, duration, NEW/EXISTING/FIXED counts, PR check pass/fail badge.
   **Engine badges** from the latest scan's `engines` JSON (`sast`,`sca`,`secrets`): each shows tool name + version and a green "REAL" or amber "STAND-IN" chip;
   if `*_error` keys exist show them in a small amber note. "Open incidents" mini list (top 5). Scan-now form: text input prefilled with the repo path (editable) + button.
2. **POST /scan** (form: repo, path) → `do_scan(Path(path), store, trigger="MANUAL", repo_name=repo)` for the registered repo (if the user edits the path to
   another folder, upsert it as a repo named after the folder, default_branch "main"). If the path does not exist or isn't a directory → still call do_scan
   (it records a FAILED scan) then flash the error. Redirect to `/scans/<scan_id>` (or `/scans` if no id).
3. **GET /findings** table for a scan (`?scan=<id>`, default latest): columns Severity, Type (SAST/SCA/SECRET) + tool, Location (`file:line` or file + `pkg version`),
   Issue (message), State badge. Filters (GET form, preserved in URL): `severity` (all/CRITICAL/HIGH/MEDIUM/LOW), `state` (all/NEW/EXISTING/FIXED), `type` (all/SAST/SCA/SECRET).
   Default `state=all` shows NEW+EXISTING+FIXED (FIXED rows greyed + strikethrough). Count line "N of M findings". Each row links to `/findings/<row_id>`.
4. **GET /findings/<row_id>** Finding detail: header (severity, state, rule_id, CWE/CVE link text, tool), code block with the stored snippet
   (monospace, line number if known; secrets are already masked in storage — never print raw secrets), for SCA: package, installed version, fixed version.
   "AI explanation" card from `explain.explain(finding, store)` (note: `finding` dict is the stored JSON; `explain` caches by fingerprint): sections What is wrong /
   Why it matters / How to fix / Fixed code (code block) / Upgrade command (if present); the `label` text; a chip showing source ("Claude" or "Offline template").
   History table across scans (`store.finding_history`): scan #, commit, time, state. Link to its incident if one exists (match by fingerprint).
5. **GET /incidents** Kanban board: three columns OPEN / ACKNOWLEDGED / RESOLVED, each card = id, severity, title, age (or time-to-resolve), opened commit.
   OPEN card has **Acknowledge** and **Resolve** buttons; ACKNOWLEDGED card has **Resolve**; POSTs `/incidents/<id>/ack` and `/incidents/<id>/resolve` (redirect back).
   Metrics bar: MTTR, mean time-to-acknowledge, open count, resolved count. Under the board: "Alert log" table from `store.alerts(repo)` labelled
   "Email alerts (logged; SMTP delivery arrives with the Mailpit setup in M2)".
6. **GET /incidents/<id>** detail with **timeline** parsed from the `history` JSON list `[ts, type, sha]` (types OPENED, ACKNOWLEDGED, AUTO_RESOLVED, RESOLVED, REOPENED) as a vertical timeline
   with human times, plus the `detail` JSON (message, file, package …) and buttons.
7. **GET /scans** list: id, commit, branch, trigger, time, duration, score, NEW/EXISTING/FIXED, status (COMPLETED/FAILED with error text), links to findings and PR comment.
   **GET /scans/<id>**: summary + engines + links.
8. **GET /pr-comment** (`?scan=<id>`, default latest COMPLETED scan): GitHub-style card showing the stored `pr_comment` markdown rendered with the `markdown` package
   (extensions: tables, fenced_code; raw `<details>` must work), a header "CloudSentry / scan — check **failed/passed**" with red/green badge from `pr_failed`,
   and a line "Only NEW findings are listed; existing findings are not repeated." plus a "Raw markdown" collapsible. Also a select to choose another scan.
9. **GET /demo** Demo Lab: explains the 4-commit story (titles from `demo/story.py::TITLES`, mark which are done via `story.steps_done()`);
   buttons: **Apply next commit & scan** (POST /demo/next → `story.apply_step(n)` then `do_scan(story.REPO, store, trigger="PUSH", repo_name=story.REPO_NAME)`,
   only if n ≤ 4; disabled when all 4 done), **Reset demo (re-seed 3 commits)** (POST /demo/reset → close nothing, delete DB rows by recreating the DB file is NOT allowed while open:
   instead call a helper that drops all rows from every table (scans, findings, incidents, explanations, deliveries, alerts, repos) and then `story.seed(store, 3)`);
   and a **Webhook tester** with three buttons that POST to the app's own webhook via `app.test_client()` / urllib and show the HTTP status + JSON response:
   (a) valid signed `pull_request` event, (b) same event with a bad signature, (c) replay of the last valid delivery id. (These demonstrate TC-01/02/03.)
   Also show the last 10 `store.deliveries()`.
10. **/login**, **/logout**.

## Webhook `POST /api/webhooks/github` (public, HMAC-verified)
1. Read raw body. Compute `hmac.new(secret, body, sha256).hexdigest()`; compare with header `X-Hub-Signature-256` (`sha256=<hex>`) using `hmac.compare_digest`.
   Missing/invalid → **401** `{"code":"invalid_signature","message":"..."}`; **no scan, no DB write**. Never log the secret or body.
2. `X-GitHub-Delivery` required (else 400). If `store.seen_delivery(id)` → **200** `{"status":"duplicate","delivery":id}` and nothing else happens (idempotent, TC-03).
3. Event `X-GitHub-Event`: `ping` → 200 `{"status":"pong"}` (record delivery). `push` (payload `ref` = `refs/heads/<branch>`, `repository.name`) → scan.
   `pull_request` with action in {opened, synchronize, reopened} (payload `pull_request.head.ref`, `pull_request.base.ref`, `number`, `repository.name`) → scan with
   `branch=head.ref, base_branch=base.ref, trigger="PR", pr_number=number`. Other events/actions → 200 `{"status":"ignored"}` (record delivery).
   Repo lookup by `repository.name` in `store.repos()`; unknown → 404 `{"code":"unknown_repo",...}`.
4. Scan = `do_scan(Path(repo["path"]), store, branch=..., default_branch=repo["default_branch"], base_branch=..., trigger=..., pr_number=..., repo_name=name)` (synchronous).
   `store.record_delivery(delivery, event, name, scan_id)`. Respond **202** `{"status":"scan_completed","scan_id":..,"check":"failure"|"success","new":n,"fixed":n}`.
   For a PR scan the `check` is "failure" when `do_scan` returned `failed=True` (new HIGH/CRITICAL findings vs base branch), else "success". Wrap in try/except → 500 `{code,message}` without leaking paths.

## JSON API (login required; subset of SRS C7), all JSON, errors `{code,message}`
`GET /api/repos`, `GET /api/repos/<name>/scans`, `GET /api/scans/<id>`, `GET /api/repos/<name>/findings?severity=&state=&type=` (latest scan),
`GET /api/findings/<row_id>`, `GET /api/repos/<name>/incidents`, `PATCH /api/incidents/<id>` body `{"action":"acknowledge"|"resolve"}`,
`GET /api/repos/<name>/metrics` → `{score, band, open_incidents, mttr_seconds, mtta_seconds, trend:[{scan_id,sha,ts,open_findings,score}]}`, `GET /healthz` (public) → `{"status":"ok"}`.
Findings JSON must never include secrets (snippets for SECRET are already masked).

## Tests (`tests/test_web.py`, pytest, hermetic, fast)
Set env `CS_DISABLE_SEMGREP=1 CS_DISABLE_TRIVY=1 CS_DISABLE_GITLEAKS=1` BEFORE importing cloudsentry (monkeypatch/conftest) so the built-in stand-ins run.
Create a tiny git repo in `tmp_path` (a vulnerable `app.py` with `eval(...)`, a `requirements.txt` with `flask==0.12`) and a temp DB; register it as repo `t-repo`.
Cover: login required (302 for pages, 401 for api); wrong password rejected; **TC-01** valid signed `pull_request` → 202 + scan row exists; **TC-02** bad signature → 401 and scans
count unchanged; **TC-03** same delivery id twice → second is 200 duplicate and scans count unchanged; ping; **TC-19** `/api/repos/t-repo/findings?severity=CRITICAL` returns only CRITICAL;
overview and findings pages render 200 after a manual `POST /scan`; incident ack/resolve endpoints change status; a scan of a non-existent path creates a FAILED scan (TC-06 path) and does not 500.
Run `python -m pytest -q tests` — all existing 6 tests must still pass.

## Constraints
No new third-party packages except `flask` and `markdown` (already installed). No network access. Do not modify `docs/stage1/`. Do not touch `cloudsentry/` except
if a bug blocks you — report it instead. Keep code readable, under ~700 lines for app.py. When finished print a short list of routes and test results.
