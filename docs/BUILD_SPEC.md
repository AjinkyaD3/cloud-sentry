# Deliverable 9 — Plan, team split and build spec (for Claude Code / Codex)


# PART A — PROJECT PLAN

## A1. Team structure (suggested; swap by comfort)
| Member | Primary responsibility | Also |
|---|---|---|
| Ajinkya | Scan pipeline (M3), GitHub integration (M2), architecture, repo and spec owner | Normalizer (M4) |
| Soham | AI explanation service (M5), literature survey, report lead, paper | Evaluation prompts/data |
| Vedant | Dashboard (M7), diagrams (UML/DFD/ER), PPT fixes | Auth pages (M1 UI) |
| Avadhut | PR bot, incident engine and alerts (M6), AWS deployment (M8) | User survey for paper |
Everyone: test cases for their module, 10-minute walkthrough of their own code before the viva.

## A2. Schedule (Gantt, weeks from 8 Dec 2026; compress to the real exam date)
```mermaid
gantt
  title CloudSentry — Stage I plan
  dateFormat  YYYY-MM-DD
  axisFormat  %d %b
  section Paperwork
  Booklet/log book/approvals       :a1, 2026-12-08, 7d
  section Documents
  SRS + use cases                  :b1, 2026-12-15, 7d
  Diagrams (DFD/UML/ER)            :b2, 2026-12-15, 10d
  Literature survey (10 papers)    :b3, 2026-12-15, 14d
  Report chapters 1-7              :b4, 2026-12-29, 21d
  PPT update                       :b5, 2026-12-29, 10d
  Paper 1 writing                  :b6, 2027-01-12, 21d
  Plagiarism check + final         :b7, 2027-02-02, 5d
  section Build (3-4 modules)
  Repo, schema, Docker compose     :c1, 2026-12-15, 7d
  Webhook + queue + workers        :c2, 2026-12-22, 10d
  Normalizer + fingerprint         :c3, 2026-12-29, 10d
  AI explanation service           :c4, 2027-01-05, 10d
  PR bot                           :c5, 2027-01-12, 7d
  Incident engine                  :c6, 2027-01-19, 7d
  Dashboard                        :c7, 2026-12-29, 21d
  Integration + tests              :c8, 2027-01-26, 7d
  section Reviews
  Review I (scope)                 :milestone, m1, 2026-12-18, 0d
  Review II (design + modules)     :milestone, m2, 2027-01-15, 0d
  Term work exam (date TBA)        :milestone, m3, 2027-02-08, 0d
```
> The exam date is not yet announced. Adjust. Stage II continues: full build, evaluation, paper 2, final report (Jan–Apr 2027 per booklet week numbers).

## A3. Stage II outline (for reference)
Review III (week 6, 50% implementation, partial results) → Review IV (week 10, 100% implementation, testing, results, final report, publications) → final report week 12.

## A4. Effort and cost estimate (fill-in guide)
- Effort: ~6 weeks × 4 people × ~10 hrs/week = ~240 person-hours for Stage I build + docs (adjust to reality).
- Infrastructure: AWS EC2 t3.small/medium ~₹[...]/month, RDS free tier or small ~₹[...]/month, domain optional; Vercel free; GitHub free; LLM evaluation budget ~₹[...] (cache + small repos keep this low).
- Total Stage I+II infra budget: ~₹[...] (check current AWS/LLM pricing before quoting).

## A5. Risk table
(See report ch.6.)

---

# PART B — BUILD SPEC (copy into repo root as `AGENTS.md` / `CLAUDE.md`)

> Purpose: let four people use Claude Code / Codex on separate folders without breaking each other's work. Edit freely; commit changes via PR.

## B1. Repo layout (monorepo)
```
cloudsentry/
  AGENTS.md  (this spec)   docker-compose.yml   .env.example
  backend/                     # Spring Boot 3, Java 17, Maven
    src/main/java/com/cloudsentry/
      auth/        # M1 GitHub OAuth, JWT
      github/      # M2 webhooks, checks API, PR comments, installation tokens
      scan/        # M3 job model, queue producer, worker client, adapters (Semgrep, Trivy)
      normalize/   # M4 schema mapper, fingerprint, severity, comparison
      ai/          # M5 explanation service, redaction, cache
      incident/    # M6 incident engine, alerts
      api/         # REST controllers + DTOs
      domain/      # JPA entities + repositories
    src/main/resources/db/migration/   # Flyway SQL
  worker/                      # scan worker (Docker image: semgrep + trivy + git); Java or small Python service
  frontend/                    # Next.js 14/15 + TypeScript + Tailwind (M7)
  docs/                        # diagrams, SRS, report drafts
  evaluation/                  # scripts + results for benchmark runs
```

## B2. Conventions
- Java 17, Spring Boot 3.x, package-by-feature; Flyway migrations; JUnit 5 + Mockito + Testcontainers.
- All API responses JSON; errors use `{code, message}`; auth via JWT cookie; webhook route is public but signature-verified.
- Secrets only in env vars (`.env`), never committed; `.env.example` lists all.
- Branching: `main` protected; feature branches `feat/<module>-<short>`; PR + 1 review; CloudSentry scans its own repo in CI (extra).
- Commit messages: conventional commits (`feat:`, `fix:`, `docs:`).
- Each module has a README with: purpose, public interface, how to run tests.

## B3. Contracts (freeze first; everyone builds against these)
**Finding schema:** see `03` C1. **DB schema:** see `03` B6 (Flyway V1). **REST API:** see `03` C7.
**Scan job message (Redis):**
```json
{"scanId": 123, "repoFullName": "org/repo", "commitSha": "abc...", "branch": "feature-x", "baseBranch": "main", "prNumber": 12, "installationId": 999, "tools": ["SEMGREP","TRIVY"], "ignorePaths": ["test/**"]}
```
**Worker result message:** `{"scanId":123,"status":"COMPLETED","tools":{"SEMGREP":{...raw...},"TRIVY":{...raw...}},"durationMs":..}`
**AI explanation response (validated JSON):** `{"what":"","why_dangerous":"","fix_steps":[""],"fixed_code":"","upgrade_command":null}`

## B4. Build order and acceptance criteria
| # | Task | Acceptance |
|---|---|---|
| 1 | Skeleton: Spring Boot + Postgres + Redis + Flyway + docker-compose | `docker compose up` starts all; health endpoint OK |
| 2 | GitHub App + webhook receiver with signature check + delivery dedupe | Valid PR event creates a QUEUED scan; invalid signature → 401 |
| 3 | Worker: clone commit, run Semgrep + Trivy in container, return JSON | Seeded repo yields raw results for both tools |
| 4 | Normalizer + fingerprint + comparison + persistence | TC-04…TC-09 pass |
| 5 | Dashboard v0: login, repos, scan list, findings list/filter, finding detail | Browse a real scan in the UI |
| 6 | AI explanation service + cache + redaction | TC-10…TC-12 pass |
| 7 | PR bot (comment + status) | TC-13, TC-14 pass on a test repo |
| 8 | Incident engine + email alert + MTTR + auto-close/reopen | TC-15…TC-17 pass |
| 9 | Dashboard: incidents board, trends, security score | Demo flow works end-to-end |
| 10 | Deploy to AWS; HTTPS; env config | Public URL runs the demo |
| 11 | Evaluation scripts on Juice Shop / WebGoat / DVWA | Results CSV + charts |

**Stage I target (Review II):** tasks 1-4 done (3-4 working modules) + task 5 minimal + task 6 if time permits.

## B5. Per-person prompts (paste into Claude Code / Codex)
- **Ajinkya:** "Read AGENTS.md. Implement tasks 1-4 in `backend/` and `worker/`: Flyway V1 from the SQL in docs, GitHub webhook controller with HMAC verification and delivery-id idempotency, Redis job producer, a worker that clones a commit and runs Semgrep and Trivy with JSON output, then the normalizer/fingerprint/comparison classes with unit tests."
- **Soham:** "Implement `backend/.../ai`: ExplanationService that takes a Finding + code context, redacts secrets, calls the Claude API with a prompt returning the JSON contract in AGENTS.md, validates it, caches by fingerprint in the explanations table, with retries and unit tests using a mocked client."
- **Vedant:** "Build `frontend/` (Next.js + TypeScript + Tailwind): GitHub login, repo list, scan list, findings table with filters, finding detail with explanation and code snippet, incidents board, trend chart. Use mock data matching the REST contracts in AGENTS.md until the backend is ready."
- **Avadhut:** "Implement `backend/.../github` PR bot (comment + check run) and `backend/.../incident` engine: create incidents for Critical/High on default branch, acknowledge/assign/resolve endpoints, auto-resolve/reopen on re-scan, MTTR metric, email alert via SMTP. Add tests TC-13…TC-17."

## B6. Definition of done (every task)
Code merged via PR; unit tests pass; README updated; log-book entry written with commit link; screenshot saved in `docs/`.

## B7. Demo repository
Create `cloudsentry-demo-app` with: a Java or Node endpoint with SQL injection, a hard-coded fake API key, and an old vulnerable dependency (e.g., an outdated lodash/log4j version). Use it for the live demo and TC cases.
