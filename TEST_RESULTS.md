# TEST_RESULTS — Stage I demo (M1), TC-01 … TC-20

Only what was actually run or observed is marked **Pass**. Anything else is **Partial**, **Not met** or **Stage II**.
Environment: Windows 11, Python 3.14; Semgrep 1.189.0 (native), Trivy 0.77.0 and Gitleaks 8.30.1 (inside WSL Ubuntu); date of runs 2026-12-10.
Automated: `python -m pytest -q tests` → **29 passed** (6 original prototype tests + 23 added). Manual: browser walkthrough of every screen on the
`demo/shop-api` repo (screenshots `docs/images/ui10…ui17`). These results describe the **demo repository only**; they are not accuracy or performance results.

| TC | Test | Result | Evidence |
|---|---|---|---|
| TC-01 | Valid signed PR webhook → scan created | **Pass** (scan). GitHub "pending" status check is **not posted** (no live GitHub App: Stage II) | `tests/test_web.py::test_signed_pull_request_creates_scan`; browser: Demo Lab → "Valid signed pull request" → HTTP 202, scan row |
| TC-02 | Invalid signature → 401, no scan | **Pass** | `test_invalid_signature_never_scans_or_records_delivery`; browser: HTTP 401 `invalid_signature` |
| TC-03 | Duplicate delivery id ignored | **Pass** | `test_duplicate_delivery_does_not_create_second_scan`; browser replay → 200 `duplicate` |
| TC-04 | Known SQL injection → Semgrep finding with CWE-89 | **Pass** (real Semgrep) | Demo scan 1: `cs.python.sql-string-concat`, CWE-89, `app.py` |
| TC-05 | Vulnerable lodash → CVE + fixed version | **Pass** (real Trivy) | lodash 4.17.15 → CVE-2020-8203 fixed 4.17.19, CVE-2021-23337 fixed 4.17.21, …; parser test `test_trivy_parser_maps_fields_and_dedupes` |
| TC-06 | Clone failure → scan FAILED | **Pass** for a missing repository path (FAILED scan recorded, no 500). GitHub "error" status check **not posted** | `test_invalid_manual_scan_path_records_failure` |
| TC-07 | Same issue from two tools/scans → one finding, sources merged | **Partial / not met**: duplicate fingerprints inside one scan are dropped (`core.normalize`) and the same finding across scans keeps one fingerprint; **cross-tool source merging is not implemented** and has no dedicated test | `cloudsentry/core.py` |
| TC-08 | Code moves → fingerprint unchanged | **Pass** | `test_fingerprint_stable_when_line_moves_and_whitespace_changes` (line 3 → 40 + whitespace change) |
| TC-09 | Fix + re-scan → FIXED | **Pass** | `test_compare_new_existing_fixed`; browser: scan 3 shows FIXED 8 |
| TC-10 | New finding → explanation saved (what/why/fix) | **Pass** with **offline templates**. Claude API path **not exercised** (no `ANTHROPIC_API_KEY`) | `test_explanation_cached_by_fingerprint_no_second_call`; finding detail page |
| TC-11 | Repeated fingerprint → no new LLM call | **Pass** (cache hit counter) | same test (`explain.STATS`) |
| TC-12 | Snippet with API key → key redacted | **Pass** for `explain.redact()` and for stored secret snippets; the outgoing Claude request itself was **not** exercised | `test_redaction_removes_keys_before_llm`, `test_secret_snippet_is_masked_but_fingerprint_uses_raw_line` |
| TC-13 | New critical in PR → comment + failure | **Partial**: PR comment markdown generated and check shown FAILED in the preview; **not posted to GitHub** | browser: PR Comment, scan 2 ("FAILED · 2 new") |
| TC-14 | Only old backlog → success | **Pass** (computed in-app, not posted to GitHub) | scan 3 and webhook PR scan: NEW 0 → PASSED; `test_push_baseline_leaves_unchanged_pr_passing` |
| TC-15 | Critical on main → incident OPEN + email | **Partial**: incidents open (**Pass**); email is only written to an alert log table, **no SMTP delivery** (Mailpit/SMTP = M2, not built) | browser: Incidents board, alert log |
| TC-16 | Fix on main → auto-RESOLVED, MTTR | **Pass** (demo timestamps are back-dated by the seed script to show days) | `test_fixed_then_reopened_incident_history`; browser: AUTO_RESOLVED events, MTTR shown |
| TC-17 | Fix reverted → REOPENED | **Pass** | unit test above + live in Demo Lab (commit 4 = `git revert`): 7 incidents REOPENED |
| TC-18 | Other org's repo → 403 | **Stage II** (no organisations / multi-tenancy in M1) | — |
| TC-19 | Filter findings by severity | **Pass** | `test_manual_scan_pages_and_filtered_findings`; browser: severity/state/type filters |
| TC-20 | 5 scans queued together | **Stage II / not run** (scans run synchronously; no queue/workers in M1) | — |

## Other things verified (not in TC list)
- Real engines end-to-end on the 3-commit story: 20 → 20 → 12 findings; commit 2 NEW = 2 (AWS key via Gitleaks, `yaml.load` via Semgrep); commit 3 FIXED = 8; commit 4 NEW = 8 (reverted findings return).
- Fallbacks: built-in SAST / advisory list / regex secrets used when tools are disabled (`test_scan_never_crashes_without_tools`); Trivy retries with its cached DB if the refresh fails (`test_trivy_retries_with_cached_db_when_refresh_fails`).
- Launcher: `run_demo.bat` (clean DB → doctor → 3 scans → server) ran end to end and the app answered `/healthz`.
- Scan durations of ~9–15 s for the tiny demo repo on this laptop (WSL start-up dominates). **No performance claim is made** (NFR-1 is a Stage II measurement).
- Gemini explanation path: tested only with a mocked HTTP call (redacted prompt, cache, fallback to template on failure: `test_gemini_*`); **not run against the real Gemini API**.
- Not tested: real Claude/Gemini API calls, live GitHub posting, concurrency, large repositories, any browser other than the in-app one.
