# DEMO_SCRIPT — 7-minute viva walkthrough

**Start:** `.un_demo.bat` in PowerShell (the `.\` matters) or double-click it; Linux/macOS `./run_demo.sh`. Takes ~40 s to build the demo story, then the browser opens. Login `demo@cloudsentry.dev` / `demo123`. Browser opens at http://127.0.0.1:5000.
Before the exam: run it once with internet (Trivy downloads its vulnerability DB on first run; after that it is cached and works offline).
If anything is missing the app still runs: engines fall back to labelled stand-ins (see the engine badges on the Overview).

> Say up front: *"We reuse proven engines (Semgrep, Trivy, Gitleaks). Our work is the integration: one schema, fingerprints, new-vs-existing comparison, AI explanation, PR gating, incident lifecycle and the dashboard. This is the Stage I demo — GitHub App, Spring Boot/Redis/PostgreSQL and the Next.js UI are the Stage II architecture."*

| Time | Screen | What to do / say | Report module · objective |
|---|---|---|---|
| 0:00 | **Overview** | Security score, open incidents, MTTR, trend chart across 3 scans. Point at the engine badges: Semgrep / Trivy / Gitleaks marked REAL. "Detect · Explain · Resolve." | M7 dashboard · Obj. 7 |
| 1:00 | **Scans** | Three scans = three commits (baseline, partial fix + new issues, cleanup). Open scan 1: engines, duration. | M3 scan pipeline · Obj. 2 |
| 1:45 | **Findings** (scan 2) | Filter State=NEW → only the 2 findings introduced by commit 2 (unsafe `yaml.load`, leaked AWS key). Show EXISTING and FIXED badges. Severity filter. "One schema for code, dependency and secret findings." | M4 normalize/compare · Obj. 3 · FR-13..16, TC-19 |
| 2:45 | **Finding detail** | Open the AWS key: masked snippet (secret never displayed), AI explanation (what / why / fix / fixed code), label "offline template — review" (Claude if `ANTHROPIC_API_KEY` is set). Then an SCA finding: fixed version + upgrade command. History across scans. | M5 AI layer · Obj. 4 · FR-18..21 |
| 3:30 | **PR Comment** (scan 2) | GitHub-style preview: check FAILED, only NEW findings, collapsible fixes. "Existing backlog is not repeated — alert fatigue." | M2 PR bot · Obj. 5 · FR-23..25 |
| 4:15 | **Incidents** | Board Open / Acknowledged / Resolved. Click Acknowledge on one, open its timeline (OPENED → ACKNOWLEDGED). Show an auto-resolved one (AUTO_RESOLVED) and the MTTR. Alert log: opened alerts. | M6 incident engine · Obj. 6 · FR-27..31 |
| 5:15 | **Demo Lab** | Click **Apply next commit & scan** (commit 4 = `git revert` of the cleanup). Wait ~10 s → back on Incidents: resolved incidents are **REOPENED**. This is live. | TC-17 · FR-29 |
| 6:00 | **Demo Lab → Webhook tester** | Valid signed PR event → 202 + scan; bad signature → 401, nothing stored; replay same delivery id → duplicate ignored. | M2 webhook · FR-5, NFR-3/4 · TC-01..03 |
| 6:45 | **Wrap-up** | State honestly: what is real (engines, fingerprints, incidents, webhook HMAC), what is a stand-in/Stage II (see below). | Report ch. 6 "Early prototype / work remaining" |

## What is real vs fallback vs Stage II
- **Real:** Semgrep (local rules in `rules/rules.yml`), Trivy (CVE DB), Gitleaks; normalizer, fingerprints, new/existing/fixed, security score, incident lifecycle with auto-resolve/reopen and MTTR, HMAC webhook with delivery-id idempotency, PR comment markdown + pass/fail.
- **Fallback (labelled automatically):** built-in pattern checker if Semgrep is absent; bundled advisory list if Trivy or its DB is unavailable; regex scanner if Gitleaks is absent; offline explanation templates unless `ANTHROPIC_API_KEY` is set; email alerts are logged (SMTP via Mailpit is part of M2).
- **Stage II / not claimed:** GitHub OAuth and App installation, posting to a live GitHub PR, AWS/Vercel deployment, nightly scans, roles/organisations, false-positive marking, inline PR comments, PDF export, container sandbox limits, benchmark evaluation (Juice Shop/WebGoat/DVWA), user survey, every NFR measurement. **No accuracy or performance numbers are claimed.**
- The demo numbers (e.g. 20 findings in commit 1) describe the *demo repository only*; they differ from the early-prototype figures in the report (9 findings) because the report's prototype used a 5-entry advisory file instead of Trivy.

## 15 likely examiner questions (short answers)
1. **Why Semgrep + Trivy (+ Gitleaks)?** Semgrep: open source, many languages, JSON output, no build step — finds insecure code patterns. Trivy: one tool for dependency CVEs (also IaC/secrets) using public vulnerability databases. Gitleaks: lightweight secret detection. Together they cover code, dependencies and secrets; a single scanner is not enough (Li et al. 2023 found tools together still miss most real-world vulnerabilities).
2. **Isn't this just a wrapper?** The engines are deliberately reused. The contribution is the unified model, fingerprint de-duplication, new-vs-base comparison, AI explanation with cost control, incident lifecycle with auto-close, and the dashboard.
3. **How do fingerprints survive line shifts?** SAST/secret: `sha256(rule_id | normalized path | hash(whitespace-normalized snippet))` — no line number. SCA: `sha256(CVE | package | manifest path)`. Unit test: moving code 30 lines and re-spacing keeps the same fingerprint (TC-08).
4. **Why do PRs only show new findings?** Alert fatigue (Wadhams et al.; Rajapakse et al.). New = in the PR scan but not in the base branch's scan (set difference). The gate uses only NEW, so old backlog never blocks a developer.
5. **How do incidents auto-close?** After each scan of the default branch, open/acknowledged incidents whose fingerprint is in the FIXED set become RESOLVED (event AUTO_RESOLVED) and the time to resolve is stored; if the fingerprint returns the incident REOPENS (shown live in Demo Lab with `git revert`).
6. **Which findings become incidents?** Only Critical/High on the default branch. Medium/Low are tracked as findings but never open incidents (unit-tested).
7. **How is LLM cost controlled?** Explanations are generated only for fingerprints without a cached explanation (cache keyed by fingerprint), only for new findings, with a small max-token JSON answer; repeats are cache hits (counter in `explain.STATS`; test TC-11). Cost figures are *not* measured yet.
8. **How are secrets redacted?** Gitleaks runs with `--redact`; stored snippets of secret findings are masked; `explain.redact()` strips keys/quoted secrets before any text goes to an LLM (TC-12). Secrets are never logged.
9. **What if the AI is wrong?** Output is advisory and labelled; it never auto-applies fixes; CVE and fixed-version data come from Trivy, not from the model; guardrail "answer only from the finding".
10. **Is it really using Trivy / Semgrep?** Yes — see engine badges (REAL) and `python -m cloudsentry.doctor`. If a tool is missing the UI says STAND-IN; we never hide it.
11. **How is the webhook secured?** HMAC-SHA256 over the raw body with `X-Hub-Signature-256` (constant-time compare); bad signature → 401 and nothing stored; `X-GitHub-Delivery` id de-duplicates replays (at-least-once delivery made idempotent).
12. **How does it differ from SonarQube/Snyk/GitHub Advanced Security?** Not better detection (we do not claim that). It adds one unified model for code+dependencies+secrets, built-in explanations, new-only PR gating and an incident lifecycle with MTTR, designed to be free and self-hostable for small teams.
13. **Where is "cloud"?** Target architecture: Spring Boot API + Redis queue + Docker scan workers on AWS EC2, PostgreSQL on RDS, Next.js on Vercel (report ch. 5). The Stage I demo runs locally; deployment is Stage II.
14. **How is the security score computed?** `100 − (25·Critical + 10·High + 3·Medium + 1·Low)` over the findings still open, floor 0; a simple, explainable design choice, not a standard metric.
15. **What is Stage II?** GitHub App + live PR comments/checks, Spring Boot/Redis/PostgreSQL/Docker workers, Next.js dashboard, AWS deployment, live Claude explanations at scale, evaluation on Juice Shop/WebGoat/DVWA with a user survey, and measuring the NFRs.
