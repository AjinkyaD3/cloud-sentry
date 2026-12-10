# CloudSentry: Cloud-Based Incident and Issue Detectors Platform

Early **prototype** (Stage I, B.E. IT, Sinhgad College of Engineering, Pune, team *Builders*).

CloudSentry watches a code repository, **detects** vulnerabilities (code, dependencies, secrets), **explains** how to fix them, comments only on **new** problems in a pull request, and **tracks serious findings as incidents** until they are fixed.

## Run the demo (Stage I)
**One command** (Windows PowerShell: `.\run_demo.bat` — note the `.\`; or double-click it; Linux/macOS: `./run_demo.sh`). It installs the Python deps, runs the
3-commit demo story from `demo/story.py` through the real scanners (~40 s), and opens the web app at http://127.0.0.1:5000.

**Login:** `demo@cloudsentry.dev` / `demo123` &nbsp;·&nbsp; `.\run_demo.bat quick` reuses existing demo data.
Check what is real on your machine: `python -m cloudsentry.doctor`.

| Part | Real | Fallback (shown as STAND-IN in the UI) |
|---|---|---|
| SAST | Semgrep with `rules/rules.yml` | built-in pattern checker (same rule ids) |
| SCA | Trivy (CVE database, JSON parsed) | bundled `rules/advisories.json` |
| Secrets | Gitleaks (`--redact`) | regex scanner |
| Explanations | Gemini (free tier) if `GEMINI_API_KEY` is set, or Claude if `ANTHROPIC_API_KEY` is set (`CS_LLM=gemini\|claude\|offline` forces one) | offline templates (labelled), cached by fingerprint; also used automatically if the API call fails |
| Alerts | - | logged in an alert table (SMTP/Mailpit = M2) |
| Webhook | HMAC-SHA256 + delivery-id de-duplication | - |

On Windows the scanners run inside WSL Ubuntu (`~/.local/bin`: `pip3 install --user semgrep`, plus the Trivy and Gitleaks release binaries);
see `DECISIONS.md` D3. First Trivy run downloads its vulnerability DB (needs internet once). Demo walkthrough and viva answers: `DEMO_SCRIPT.md`.
Scope vs the report: `docs/DEMO_SCOPE.md`. Tests: `python -m pytest -q tests`.

### Milestone status (honest)
- **M1 (Flask demo, tag `demo-m1`) — working and verified in a browser.** This is the demo to present. Results: `TEST_RESULTS.md`; screenshots: `docs/images/ui10…ui17`.
- **M2 (Spring Boot / Redis / PostgreSQL / Docker workers / Next.js) — not started: blocked on Docker** (not installed on the dev machine, so docker-compose could not be run or verified). It remains the Stage II architecture in the report; see `docs/design/BUILD_SPEC.md`.

## Prototype status table (Stage I)
| Stage | Status |
|---|---|
| SAST scan | ✅ real, Semgrep with our local rules (`rules/rules.yml`); built-in fallback if Semgrep is missing |
| Dependency (SCA) scan | ✅ real Trivy (JSON parser) when installed; 🟡 bundled advisory list (`rules/advisories.json`) as labelled fallback |
| Secret scan | ✅ real Gitleaks when installed; 🟡 regex fallback |
| Normalizer + fingerprint + dedup | ✅ real (`cloudsentry/core.py`), survives line shifts/whitespace edits |
| New / Existing / Fixed comparison | ✅ real |
| Security score, severity mapping | ✅ real |
| Incident engine (Open → Acknowledged → Resolved, reopen, MTTR) | ✅ real (`cloudsentry/store.py`, SQLite) |
| AI explanations | 🟡 offline templates by default; uses Claude API if `ANTHROPIC_API_KEY` is set (cached by fingerprint, secrets redacted) |
| PR comment + pass/fail check | ✅ generated as Markdown (not yet posted to GitHub) |
| Dashboard | ✅ Flask + Tailwind web app (`webapp/`), plus static HTML export (`demo/dashboard.html`) |
| Signed webhook receiver (HMAC + delivery-id dedupe) | ✅ real (`webapp/app.py`) |
| GitHub App install / live PR posting / queue / Docker workers / Postgres / Next.js / AWS | ❌ Stage II, see `docs/design/BUILD_SPEC.md` |

## Run it
```bash
pip install -r requirements.txt
python demo/make_demo.py          # builds a demo repo with 3 commits and scans each one
open demo/dashboard.html          # security score, incidents, findings, scan history
cat demo/pr_comment_commit2.md    # what the PR bot would post
python -m pytest -q tests         # 29 tests
# scan any local repo:
python -m cloudsentry.cli path/to/repo --html report.html --pr-comment pr.md
```
Exit code is `1` when a NEW finding is High or Critical (i.e., the PR check would fail).

### Demo story (`demo/make_demo.py`)
1. **Commit 1**, vulnerable app: SQL injection, `eval`, shell injection, weak hash, debug mode, vulnerable pyyaml/flask/requests/lodash → with real Trivy 20 findings, 12 incidents opened, score 0 (the report's earlier figure of 9 findings came from the 5-entry advisory stand-in).
2. **Commit 2**, dev fixes SQLi + `eval` but adds a YAML issue and leaks an AWS key → comment shows only the **2 new** findings; 2 incidents auto-resolve, 2 new open.
3. **Commit 3**, key removed, dependencies upgraded → 7 more incidents resolve; MTTR computed.
4. **Commit 4** (live, Demo Lab button): `git revert` of commit 3 → the 7 resolved incidents **reopen**.

## Repo layout
```
cloudsentry/   engines.py (scanners) · core.py (normalize/fingerprint/compare/score) · store.py (SQLite + incidents)
               explain.py (AI layer) · report.py (PR comment + dashboard) · cli.py
rules/         rules.yml (Semgrep rules) · advisories.json (SCA stand-in)
demo/          make_demo.py · sample outputs
tests/         unit tests
docs/          README.md (index) · stage1/ (college deliverables: letter → report) · design/ (spec for Claude Code/Codex) · reference/
```

## Next steps
Follow `docs/design/BUILD_SPEC.md` (task order with acceptance criteria). Read `AGENTS.md` first if you use Claude Code / Codex.
