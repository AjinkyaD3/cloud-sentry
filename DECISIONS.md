# DECISIONS.md — small decisions made during the demo build (newest last)

| # | Decision | Why |
|---|---|---|
| D1 | Work on branch `feat/stage1-demo`; tags `demo-m1`, `demo-m2`… mark last-known-good states. Git author `ajinkyad3 <ajinkyadhotre201@gmail.com>`. | Per brief / AGENTS.md. |
| D2 | `git pull` first (24 commits of docs, report rewrite). Nothing in `docs/stage1/` modified. | Brief: do not touch stage1. |
| D3 | Semgrep, Trivy, Gitleaks are installed **inside WSL Ubuntu** (`~/.local/bin`), not natively (Windows has no Semgrep build; Docker is not installed). `cloudsentry/tools.py` runs native binaries if present, else the same binary via `wsl`. | Gives real scanners on this laptop with zero Docker. |
| D4 | Every engine has a **labelled stand-in fallback** (built-in pattern checker / bundled advisories / regex secrets). A scan never crashes if a tool or the Trivy DB is missing; the UI shows REAL vs STAND-IN per engine. | "THIS MUST WORK NO MATTER WHAT" (M1). |
| D5 | Default SCA = real Trivy → demo numbers differ from the report's early-prototype numbers (report: 9 findings/7 incidents/score 24, which came from the 5-entry advisory file). Real run on the 3-commit story: 20 → 20 → 12 findings. The report's numbers are not edited; DEMO_SCRIPT explains the difference. | Brief says use real Trivy/Gitleaks if installable; report says its figures describe the stand-in prototype only. |
| D6 | Demo repo uses `package-lock.json` (Trivy needs a lockfile for npm) and `lodash 4.17.15` (the TC-05 example in the SRS). Express dropped (noise). Demo secret uses a higher-entropy value; Gitleaks (real) flags the AWS key but not the weak-entropy password — shown honestly. | Real tool behaviour. |
| D7 | Secrets: Gitleaks runs with `--redact`; stored/displayed snippets for SECRET findings are masked (`explain.redact`) while the fingerprint is computed from the raw line. | AGENTS.md: never log secrets. |
| D8 | Incident history event for auto-close is now `AUTO_RESOLVED` (SRS B6 enum); manual resolve logs `RESOLVED`. Manual resolve is overridden by a later scan that still reports the finding (REOPENED). | Matches SRS; keeps the "auto-resolve/reopen" rule. |
| D9 | PR scans compare against the **base branch's** last scan (`base_branch`), as SRS C4 says; push scans compare with the previous scan of the same branch. Incidents are only touched for scans of the default branch. | SRS C4/C5. |
| D10 | Fixed findings are stored as `state=FIXED` rows in the scan where they disappeared (mirrors `finding_occurrences.state`). | Lets the UI show NEW/EXISTING/FIXED badges. |
| D11 | Email alerts in M1 are written to an `alerts` log table only (label says so). Real SMTP → Mailpit arrives with M2. | No SMTP server in M1. |
| D12 | UI is Flask + Tailwind (vendored locally in `webapp/static/vendor/tailwind.js`, no CDN) so the demo works without internet. Trend chart is server-rendered SVG. | Exam-hall Wi-Fi risk. |
| D13 | Codex CLI 0.174 has no `--full-auto`; used `codex exec -s workspace-write -C .`. | CLI differences. |
| D14 | Docker is **not installed** on this machine, so docker-compose/M2 container pieces cannot be run or verified here. See M2 status in README. | Environment limit; no claims about unrun things. |
| D15 | `pip install -r requirements.txt` also installs a **native Windows Semgrep**, so on Windows the scan may use native Semgrep (Trivy/Gitleaks via WSL). `engines.rel_path` normalises WSL/native/relative paths so fingerprints stay identical either way (bug found and fixed during verification). | Found when `run_demo.bat` produced absolute paths. |
| D16 | Overview score/trend/counts use completed scans of the **default branch**; PR scans (webhook) appear under Scans / PR Comment only. | A PR scan must not move the repo's health score. |
| D17 | Codex wrote `webapp/` + `tests/test_web.py` from `docs/design/M1_WEB_SPEC.md`; I reviewed and verified every screen in a browser. A stray folder `UsersAJINKYA…` left by Codex's sandbox could not be deleted (access denied) and is git-ignored. | Delegation per brief. |
