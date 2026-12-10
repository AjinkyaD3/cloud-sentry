# DEMO_SCOPE — what the Stage I report/PPT promise, and what the demo covers

Source of truth for scope: `docs/design/*` (PROJECT_CORE, SRS_AND_DESIGN, BUILD_SPEC) and `docs/stage1/*.md`
(report, PPT, viva Q&A, checklist). `docs/stage1/` is **not modified** by this work.

Legend — **P** = already working in the Python prototype · **M1** = built in the Flask demo (this milestone) ·
**M2** = built in the report architecture (Spring Boot / Redis / Postgres / Next.js) · **S2** = Stage II, out of scope.

## 1. Tech stack exactly as the report states it
Spring Boot 3 (Java 17) API/orchestrator · PostgreSQL 15+ (Flyway) · Redis 7 (job queue + idempotency) · Docker scan workers ·
Semgrep (SAST) · Trivy (SCA/IaC) · Gitleaks (secrets, optional) · Claude API (explanations, cached by fingerprint) ·
Next.js 14/15 + Tailwind (dashboard) · GitHub App + signed webhooks · AWS EC2/RDS + Vercel (deployment) · Docker Compose (local).
Early prototype (Stage I, as the report says): Python, Semgrep with local rules, bundled advisory file instead of Trivy,
regex secrets instead of Gitleaks, SQLite instead of PostgreSQL, template explanations (Claude optional).

## 2. Objectives (report §1.4)
| # | Objective | Status |
|---|---|---|
| 1 | Literature study | Done (docs) |
| 2 | Unified SAST+SCA pipeline on push/PR | P (scan_all) → M1 (Scan now + webhook) → M2 (queue + worker) |
| 3 | Normalize, de-duplicate, rank | P → M1/M2 |
| 4 | LLM plain-English explanations | P (offline templates + optional Claude) → M1 UI; M2 service |
| 5 | PR comment + failing check | P (markdown + pass/fail) → M1 preview page; M2 GitHub API if token set |
| 6 | Incident lifecycle, auto-close, MTTR | P → M1 board + timeline; M2 + email (Mailpit) |
| 7 | Cloud dashboard with trends | M1 (Flask+Tailwind) → M2 (Next.js). AWS deploy = S2 |
| 8 | Evaluation on Juice Shop/WebGoat/DVWA | S2 (never claimed; no numbers invented) |

## 3. Modules (report §5)
| Module | Promise | Status |
|---|---|---|
| M1 Auth & repo mgmt | GitHub OAuth, App install, roles, per-repo policy | **Demo login only** (demo@cloudsentry.dev). GitHub OAuth/App install/roles = S2 |
| M2 GitHub integration | Signed webhooks, PR comments, check runs | M1: webhook with HMAC + delivery-id dedupe, PR-comment preview. M2: GitHub API calls if `GITHUB_TOKEN`. Real GitHub App = S2 |
| M3 Scan orchestration & workers | Queue + isolated Docker workers | P: in-process scan. M2: Redis queue + worker image. Sandbox limits = S2 (needs Docker) |
| M4 Normalize/fingerprint/compare | One schema, fingerprints, new/existing/fixed | **P** (fully working) |
| M5 AI explanation | Redaction, cache by fingerprint, Claude | **P** (offline fallback + optional Claude, cached, redacted) |
| M6 Incident engine & alerts | Open/ack/resolve, auto-resolve, reopen, MTTR, email | P (no email). M1: board + timeline; email alert = M2 (Mailpit) |
| M7 Dashboard & reports | Findings, incidents, trends, score | M1 / M2 |
| M8 Deployment | Docker, AWS, Vercel | Compose = M2 (not verifiable here: Docker not installed). AWS/Vercel = S2 |

## 4. Functional requirements FR-1…FR-38
| FR | Summary | Status |
|---|---|---|
| FR-1 | GitHub OAuth sign-in | S2 (demo login in M1) |
| FR-2 | Install GitHub App, select repos | S2 |
| FR-3 | Per-repo settings (branches, blocking severity, ignore paths) | M1: blocking severity + default branch shown/used; ignore paths S2 |
| FR-4 | Teams/roles/invites (extra) | S2 |
| FR-5 | Scan on push/PR via webhook | M1 (webhook endpoint triggers scan of a configured repo path) |
| FR-6 | Manual Scan now | M1 |
| FR-7 | Nightly scan (extra) | S2 |
| FR-8 | SAST with Semgrep | P (real Semgrep; M1 adds clearly labelled built-in fallback if Semgrep missing) |
| FR-9 | SCA with Trivy | P stand-in (advisory file) → M1 real Trivy if installable → else stand-in labelled |
| FR-10 | Gitleaks secrets, IaC (extra) | P stand-in regex → M1 real Gitleaks if installable; IaC = S2 |
| FR-11 | Queue + isolated workers with limits | M2 (queue/worker); network isolation/limits = S2 |
| FR-12 | Scan status + duration | M1 (duration, status) |
| FR-13 | One finding schema | P |
| FR-14 | Fingerprint + dedupe | P |
| FR-15 | Severity mapping | P |
| FR-16 | new/existing/fixed vs previous scan | P |
| FR-17 | False positive / accepted risk (extra) | S2 |
| FR-18 | AI explanation what/why/fix/snippet | P |
| FR-19 | SCA fixed version + upgrade command | P (fixed version in text) — upgrade command added in M1 |
| FR-20 | Cache by fingerprint | P |
| FR-21 | Redact secrets before LLM | P |
| FR-22 | Explanation rating (extra) | S2 |
| FR-23 | PR summary comment | P (markdown) → M1 preview page |
| FR-24 | Pass/fail status check | P → M1 |
| FR-25 | Gate on new findings only | P |
| FR-26 | Inline PR comments (extra) | S2 |
| FR-27 | Incident for Critical/High on default branch | P |
| FR-28 | Lifecycle Open→Ack→Resolved with timeline | P (ack in store) → M1 buttons + timeline |
| FR-29 | Auto-resolve and reopen | P |
| FR-30 | Time-to-ack and MTTR | P MTTR → M1 shows MTTR (+ time-to-ack) |
| FR-31 | Email on incident creation | M2 (Mailpit); M1 alert log only |
| FR-32 | Assignment, SLA, digest (extra) | S2 |
| FR-33 | Severity counts, open incidents, score | M1 |
| FR-34 | Trend chart | M1 |
| FR-35 | Findings list with filters | M1 (severity, status, tool/type) |
| FR-36 | Finding detail | M1 |
| FR-37 | Incident board | M1 |
| FR-38 | PDF/CSV export, badge (extra) | S2 (M1 may add CSV) |

## 5. Non-functional requirements
NFR-3 idempotent webhooks (M1: delivery-id dedupe) · NFR-4 HMAC verification, no secrets in logs (M1) ·
NFR-5 redaction before LLM (P) · NFR-9 explain only new fingerprints/cache (P) · NFR-1/2/6/7/8/10 are **targets to be measured in
Stage II**; nothing is measured or claimed here. NFR-4 AES-256 token encryption / RBAC / sandbox = S2.

## 6. Test cases TC-01…TC-20 (planned status; results go in TEST_RESULTS.md only if actually run)
| TC | Module | Plan |
|---|---|---|
| TC-01 | Valid signed webhook → scan | M1 (HTTP test) |
| TC-02 | Invalid signature → 401 | M1 (HTTP test) |
| TC-03 | Duplicate delivery id ignored | M1 (HTTP test) |
| TC-04 | Known SQLi → Semgrep finding CWE-89 | P (needs Semgrep; verify in WSL) |
| TC-05 | Vulnerable dependency → CVE + fixed version | P stand-in / M1 Trivy if available |
| TC-06 | Clone failure → scan FAILED, check error | M2 (worker) / M1 error path (bad path → FAILED) |
| TC-07 | Same issue from two tools/scans → one finding | P (dedupe) + M2 JUnit |
| TC-08 | Line shift → same fingerprint | P (pytest) |
| TC-09 | Fix + rescan → FIXED | P (pytest/demo) |
| TC-10 | AI explanation saved | P |
| TC-11 | Cache hit, no second LLM call | P (test to add) |
| TC-12 | Key redacted in prompt | P (test to add) |
| TC-13 | New critical in PR → comment + failure | P/M1 |
| TC-14 | Only backlog → success | P/M1 |
| TC-15 | Critical on main → incident OPEN, email | P (OPEN) ; email = M2 |
| TC-16 | Fix on main → auto-RESOLVED, MTTR | P |
| TC-17 | Revert → REOPENED | P (pytest) + M1 4th commit in demo |
| TC-18 | Other org's repo → 403 | S2 (no multi-tenant in M1) |
| TC-19 | Filter findings by severity | M1 |
| TC-20 | 5 concurrent scans | S2 / M2 only if worker runs; else not claimed |

## 7. Demo story (report §6.9 + PPT slide 24)
3-commit "shop-api": commit 1 baseline (many findings, incidents open) → commit 2 partial fix, new YAML issue + leaked AWS key
(PR comment shows only the NEW ones, check FAILS) → commit 3 cleanup (auto-resolve, MTTR). Added for TC-17: commit 4 reverts
the dependency fix → incident REOPENED. Numbers in the report ("9 findings, 7 incidents, final score 24") are **re-verified**
against actual runs; any difference is recorded in DECISIONS.md rather than silently changed.

## 8. Explicitly Stage II / not claimed
GitHub OAuth & App install, real GitHub posting on a live repo, AWS/Vercel deploy, nightly scans, orgs/roles, false-positive marking,
feedback ratings, inline PR comments, PDF export, sandbox limits, benchmark evaluation (Juice Shop/WebGoat/DVWA), user survey, LLM
cost measurements, all NFR measurements.
