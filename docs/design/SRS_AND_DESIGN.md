# 03 — SRS and Design Pack (requirements, models, schema, APIs, algorithms, tests)

Diagrams are given as **Mermaid** code. Render at mermaid.live (export PNG/SVG) or paste into draw.io (Arrange → Insert → Advanced → Mermaid), then insert into the report. Use UML-correct symbols in the final versions (reviewers check "symbols correspond to UML standards").

---

# PART A — SOFTWARE REQUIREMENT SPECIFICATION

## A1. Introduction
**Purpose:** Specify requirements of CloudSentry v1.0.
**Scope:** See `01`.
**Definitions:** Finding = one detected issue; Fingerprint = stable hash identifying a finding across scans; Incident = tracked Critical/High finding on the default branch; Gate = pass/fail status check on a PR.
**References:** IEEE 830/29148 style SRS; GitHub Apps docs; Semgrep, Trivy docs.

## A2. Overall description
- **Product perspective:** web platform integrating with GitHub; uses open-source engines; cloud hosted.
- **User classes:** Developer, Team Admin; external systems: GitHub, LLM API, SMTP/Slack.
- **Operating environment:** Backend: Linux server (AWS EC2) with Docker; DB: PostgreSQL 15+ (RDS); Redis 7; Frontend: modern browsers (Chrome/Edge/Firefox).
- **Design constraints:** open-source engines only; GitHub-only in v1; LLM token costs; scan time budget per repo (≤ 10 min target).
- **Assumptions:** user owns/has permission on repositories; repositories are < 500 MB; supported ecosystems per Semgrep/Trivy.

## A3. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| **Accounts and repos** | | |
| FR-1 | The system shall let a user sign in with GitHub OAuth. | Core |
| FR-2 | The system shall let a user install the CloudSentry GitHub App and select repositories to connect. | Core |
| FR-3 | The system shall let an admin configure per-repo settings: scanned branches, blocking severity, ignored paths. | Core |
| FR-4 | The system shall support teams with Admin/Developer roles and email invites. | Extra |
| **Scanning** | | |
| FR-5 | The system shall trigger a scan on every push to a scanned branch and on every pull request open/update. | Core |
| FR-6 | The system shall allow a user to start a scan manually ("Scan now"). | Core |
| FR-7 | The system shall run a scheduled nightly scan of default branches. | Extra |
| FR-8 | The system shall run SAST (Semgrep) on source code. | Core |
| FR-9 | The system shall run SCA (Trivy) on dependency manifests/lockfiles. | Core |
| FR-10 | The system shall detect hard-coded secrets (Gitleaks) and IaC/config issues (Trivy config). | Extra |
| FR-11 | The system shall queue scans and run them in isolated workers with CPU/memory/time limits and no outbound network access to the scanned code. | Core |
| FR-12 | The system shall record scan status (queued, running, completed, failed) and duration. | Core |
| **Normalization** | | |
| FR-13 | The system shall convert all tool outputs into one finding schema. | Core |
| FR-14 | The system shall compute a fingerprint per finding and merge duplicates within and across scans/tools. | Core |
| FR-15 | The system shall assign severity Critical/High/Medium/Low (from tool/CVSS mapping). | Core |
| FR-16 | The system shall compare each scan with the previous scan of the same branch and label findings new, existing or fixed. | Core |
| FR-17 | The system shall let users mark a finding false positive or accepted risk with a reason. | Extra |
| **AI explanation** | | |
| FR-18 | The system shall generate, for each new finding, a plain-English explanation: what, why dangerous, how to fix, with a code snippet. | Core |
| FR-19 | For dependency findings, the system shall state the fixed version and upgrade command. | Core |
| FR-20 | The system shall cache explanations by fingerprint and reuse them. | Core |
| FR-21 | The system shall redact detected secrets before sending code context to the LLM. | Core |
| FR-22 | The system shall let users rate explanations (up/down). | Extra |
| **Pull request bot** | | |
| FR-23 | The system shall post a PR summary comment listing new findings by severity. | Core |
| FR-24 | The system shall set a pass/fail status check on the PR; fail if new findings at/above the blocking severity exist. | Core |
| FR-25 | The system shall consider only findings introduced by the PR (not existing backlog) for gating. | Core |
| FR-26 | The system shall post inline comments at the affected lines. | Extra |
| **Incidents** | | |
| FR-27 | The system shall open an incident for each Critical/High finding on the default branch. | Core |
| FR-28 | The system shall support the lifecycle Open → Acknowledged → Resolved, with a timeline of events. | Core |
| FR-29 | The system shall auto-resolve an incident when a later scan no longer reports its fingerprint, and reopen it if it reappears. | Core |
| FR-30 | The system shall compute time-to-acknowledge and time-to-resolve (MTTR) per repo. | Core |
| FR-31 | The system shall send an email alert on incident creation (and Slack/Discord webhook as extra). | Core / Extra |
| FR-32 | The system shall support assignment, SLA per severity with overdue warning, and weekly digest. | Extra |
| **Dashboard** | | |
| FR-33 | The dashboard shall show severity counts, open incidents and security score per repo. | Core |
| FR-34 | The dashboard shall show a trend chart of open findings over time. | Core |
| FR-35 | The dashboard shall list scans and findings with filters (severity, tool, file, status). | Core |
| FR-36 | The dashboard shall show finding detail: code snippet, explanation, fix, history. | Core |
| FR-37 | The dashboard shall show an incident board by state. | Core |
| FR-38 | The system shall export reports to PDF/CSV and provide a README badge. | Extra |

## A4. External interface requirements
- **User interface:** responsive web UI; pages: Login, Dashboard, Repos, Repo detail, Scan detail, Finding detail, Incidents, Settings.
- **Software interfaces:** GitHub REST API/Webhooks (Apps, Checks, Pull Requests), Semgrep CLI, Trivy CLI, Gitleaks CLI, Claude API (HTTPS/JSON), SMTP, Slack/Discord webhooks.
- **Hardware interface:** none specific.
- **Communication:** HTTPS/TLS 1.2+, REST + JSON, signed webhooks.

## A5. Non-functional requirements
| ID | Category | Requirement |
|---|---|---|
| NFR-1 | Performance | Typical scan of a mid-sized repo (≤ 50k LOC) completes in ≤ 5 min; PR comment posted within 2 min of scan completion; dashboard pages load in ≤ 3 s. |
| NFR-2 | Scalability | At least 5 concurrent scans via queue/worker scaling. |
| NFR-3 | Reliability | Failed scans retried (max 2); webhook events processed at-least-once and idempotent (dedupe by delivery id). |
| NFR-4 | Security | Webhook signature verification; OAuth/JWT auth; tokens encrypted at rest (AES-256); no secrets in logs; RBAC; scanned code deleted after scan; sandboxed workers. |
| NFR-5 | Privacy | Code sent to the LLM limited to the finding's snippet and context; secrets redacted; users informed. |
| NFR-6 | Usability | A new user can connect a repo and see first results in ≤ 5 minutes. |
| NFR-7 | Maintainability | Modular services, documented APIs, ≥ 60% unit test coverage on core modules. |
| NFR-8 | Portability | Docker Compose for local setup; cloud-agnostic components. |
| NFR-9 | Cost | Explanation calls only for new fingerprints; monthly infra within student budget. |
| NFR-10 | Accuracy | Duplicate-merge rate and explanation usefulness measured and reported in evaluation. |

## A6. Hardware and software requirements
**Development hardware:** i5/Ryzen 5 or better, 16 GB RAM (8 GB minimum), 256 GB SSD.
**Server (cloud):** AWS EC2 t3.medium (2 vCPU, 4 GB) or similar for API + workers; RDS PostgreSQL db.t3.micro/small; Redis (container or ElastiCache); S3 optional for reports.
**Software:** Ubuntu 22.04, Docker, Java 17+, Spring Boot 3.x, Node.js 20+, Next.js 14/15, PostgreSQL 15+, Redis 7, Semgrep, Trivy, Gitleaks, Git; IDE: IntelliJ IDEA / VS Code; tools: Postman, draw.io, GitHub; Claude API key.

## A7. Use cases
**Actors:** Developer, Admin, GitHub (system), Scheduler (system), AI Service (system).

| UC | Name | Actor | Brief |
|---|---|---|---|
| UC-1 | Sign in with GitHub | Developer/Admin | OAuth login |
| UC-2 | Connect repository | Admin | Install App, select repos |
| UC-3 | Configure repo policy | Admin | Branches, blocking severity, ignore paths |
| UC-4 | Scan on push/PR | GitHub | Webhook triggers scan |
| UC-5 | Run manual scan | Developer | Press Scan now |
| UC-6 | View findings | Developer | List, filter, detail |
| UC-7 | View AI explanation and fix | Developer | Read, rate |
| UC-8 | Review PR result | Developer | Comment + status check |
| UC-9 | Manage incident | Developer/Admin | Acknowledge, assign, resolve |
| UC-10 | View dashboard and trends | Developer/Admin | Charts, MTTR |
| UC-11 | Receive alert | Developer | Email/Slack |
| UC-12 | Export report | Admin | PDF/CSV |

**Use-case description example — UC-4 Scan on PR**
- **Preconditions:** repo connected, webhook configured.
- **Main flow:** (1) Developer opens/updates PR. (2) GitHub sends webhook. (3) System verifies signature and creates scan record. (4) Job is queued. (5) Worker clones commit, runs Semgrep/Trivy. (6) System normalizes, dedupes, compares with base branch. (7) AI explanations generated for new fingerprints. (8) System posts PR comment and status check. (9) Findings and scan appear on the dashboard.
- **Alternate flows:** (5a) Clone fails → scan marked failed, status check "error". (6a) No new findings → status check passes, short comment.
- **Postcondition:** scan, findings, explanations stored; PR status updated.

## A8. Analysis model — SDLC
Iterative incremental (Agile/Scrum-lite): sprint 1 scan pipeline; sprint 2 normalization + DB; sprint 3 AI layer; sprint 4 PR bot; sprint 5 incidents; sprint 6 dashboard; sprint 7 deployment + evaluation. Rationale: features are independent increments that can each be demonstrated.

---

# PART B — DESIGN MODELS (Mermaid)

## B1. System architecture (block)
```mermaid
flowchart LR
  Dev[Developer] -->|push / PR| GH[GitHub]
  GH -->|webhook| API[Spring Boot API\nOrchestrator]
  API --> Q[(Redis Queue)]
  Q --> W[Docker Scan Workers]
  W -->|Semgrep SAST| N[Normalizer + Dedup]
  W -->|Trivy SCA| N
  N --> DB[(PostgreSQL)]
  N --> AI[AI Explanation Service\nClaude API]
  AI --> DB
  DB --> INC[Incident Engine]
  INC --> ALERT[Email / Slack]
  API --> BOT[PR Bot\nComment + Status]
  BOT --> GH
  DB --> API
  API <--> UI[Next.js Dashboard]
```

## B2. DFD Level 0 (context)
```mermaid
flowchart LR
  Dev((Developer)) -->|Repo settings, actions| S[CloudSentry System]
  S -->|Findings, incidents, reports| Dev
  GH((GitHub)) -->|Push/PR events, code| S
  S -->|PR comments, status checks| GH
  S -->|Finding context| LLM((AI Service))
  LLM -->|Explanation, fix| S
  S -->|Alerts| Notif((Email / Slack))
```

## B3. DFD Level 1
```mermaid
flowchart TB
  GH((GitHub)) -->|events| P1[1.0 Receive & Validate Event]
  P1 -->|scan request| D1[(Scans)]
  P1 --> P2[2.0 Queue & Run Scan]
  P2 -->|raw results| P3[3.0 Normalize & Deduplicate]
  P3 -->|findings| D2[(Findings)]
  P3 --> P4[4.0 Generate Explanations]
  P4 <-->|context / text| LLM((AI Service))
  P4 -->|explanations| D3[(Explanations)]
  D2 --> P5[5.0 Evaluate PR Gate]
  P5 -->|comment, status| GH
  D2 --> P6[6.0 Manage Incidents]
  P6 <--> D4[(Incidents)]
  P6 -->|alerts| N((Notifications))
  D2 --> P7[7.0 Dashboard & Reports]
  D4 --> P7
  D3 --> P7
  P7 --> Dev((Developer))
```

## B4. DFD Level 2 for process 3.0 (Normalize & Deduplicate)
```mermaid
flowchart TB
  R[(Raw tool output)] --> A[3.1 Parse tool JSON]
  A --> B[3.2 Map to unified schema]
  B --> C[3.3 Compute fingerprint]
  C --> D{3.4 Fingerprint exists\nin this scan?}
  D -->|yes| E[Merge sources, keep highest severity]
  D -->|no| F[Create finding]
  E --> G[3.5 Compare with previous scan]
  F --> G
  G --> H[(Findings: new / existing / fixed)]
```

## B5. ER diagram
```mermaid
erDiagram
  USER ||--o{ MEMBERSHIP : has
  ORG ||--o{ MEMBERSHIP : has
  ORG ||--o{ REPOSITORY : owns
  REPOSITORY ||--o{ SCAN : has
  SCAN ||--o{ FINDING_OCCURRENCE : produces
  FINDING ||--o{ FINDING_OCCURRENCE : "seen in"
  REPOSITORY ||--o{ FINDING : tracks
  FINDING ||--o| EXPLANATION : has
  FINDING ||--o| INCIDENT : "may open"
  INCIDENT ||--o{ INCIDENT_EVENT : logs
  USER ||--o{ INCIDENT : "assigned"
  REPOSITORY ||--o{ SETTING : configures
  EXPLANATION ||--o{ FEEDBACK : receives
```

## B6. Database schema (PostgreSQL)
```sql
users(id PK, github_id UNIQUE, login, email, avatar_url, created_at)
organizations(id PK, name, github_installation_id, created_at)
memberships(user_id FK, org_id FK, role ENUM('ADMIN','DEVELOPER'), PRIMARY KEY(user_id, org_id))
repositories(id PK, org_id FK, github_repo_id UNIQUE, full_name, default_branch,
             blocking_severity DEFAULT 'CRITICAL', scan_branches TEXT[], ignore_paths TEXT[], active BOOL)
scans(id PK, repo_id FK, commit_sha, branch, pr_number NULL, trigger ENUM('PUSH','PR','MANUAL','SCHEDULE'),
      status ENUM('QUEUED','RUNNING','COMPLETED','FAILED'), started_at, finished_at, tool_versions JSONB, error TEXT)
findings(id PK, repo_id FK, fingerprint UNIQUE(repo_id,fingerprint), tool ENUM('SEMGREP','TRIVY','GITLEAKS'),
         type ENUM('SAST','SCA','SECRET','IAC'), rule_id, cwe, cve, title, severity ENUM('CRITICAL','HIGH','MEDIUM','LOW'),
         file_path, line_start, line_end, package_name, package_version, fixed_version,
         status ENUM('OPEN','FIXED','FALSE_POSITIVE','ACCEPTED'), first_seen_scan_id, last_seen_scan_id, created_at)
finding_occurrences(id PK, finding_id FK, scan_id FK, state ENUM('NEW','EXISTING','FIXED'), raw JSONB)
explanations(id PK, finding_id FK UNIQUE, what TEXT, why TEXT, fix TEXT, snippet TEXT, model, created_at)
feedback(id PK, explanation_id FK, user_id FK, rating SMALLINT, comment TEXT, created_at)
incidents(id PK, finding_id FK UNIQUE, repo_id FK, severity, status ENUM('OPEN','ACKNOWLEDGED','RESOLVED'),
          assignee_id FK NULL, opened_at, acknowledged_at, resolved_at, sla_due_at)
incident_events(id PK, incident_id FK, type ENUM('OPENED','ACKNOWLEDGED','ASSIGNED','AUTO_RESOLVED','REOPENED','COMMENT'),
                actor, note, created_at)
alerts(id PK, incident_id FK, channel ENUM('EMAIL','SLACK'), sent_at, status)
```

## B7. Class diagram (core domain)
```mermaid
classDiagram
  class Repository { +Long id; +String fullName; +String defaultBranch; +Severity blockingSeverity; +triggerScan() }
  class Scan { +Long id; +String commitSha; +ScanStatus status; +start(); +complete(); +fail() }
  class Finding { +Long id; +String fingerprint; +Severity severity; +FindingStatus status; +markFalsePositive() }
  class Explanation { +String what; +String why; +String fix; +String snippet }
  class Incident { +Long id; +IncidentStatus status; +acknowledge(); +assign(User); +autoResolve(); +reopen() }
  class IncidentEvent { +EventType type; +String note; +Instant createdAt }
  class ScannerAdapter { <<interface>> +run(path) RawResult }
  class SemgrepAdapter
  class TrivyAdapter
  class Normalizer { +normalize(RawResult) List~Finding~ }
  class FingerprintService { +compute(Finding) String }
  class ExplanationService { +explain(Finding) Explanation }
  class PrBot { +comment(Scan); +setStatus(Scan) }
  Repository "1" --> "*" Scan
  Repository "1" --> "*" Finding
  Scan "1" --> "*" Finding : occurrences
  Finding "1" --> "0..1" Explanation
  Finding "1" --> "0..1" Incident
  Incident "1" --> "*" IncidentEvent
  ScannerAdapter <|.. SemgrepAdapter
  ScannerAdapter <|.. TrivyAdapter
  Normalizer ..> FingerprintService
  Normalizer ..> ScannerAdapter
  ExplanationService ..> Explanation
  PrBot ..> Scan
```

## B8. Sequence diagram — scan on pull request
```mermaid
sequenceDiagram
  actor Dev as Developer
  participant GH as GitHub
  participant API as Spring Boot API
  participant Q as Redis Queue
  participant W as Scan Worker
  participant DB as PostgreSQL
  participant AI as AI Service
  Dev->>GH: Open / update PR
  GH->>API: webhook (pull_request)
  API->>API: verify signature, dedupe delivery
  API->>DB: create Scan (QUEUED)
  API->>GH: status check = pending
  API->>Q: enqueue job
  Q->>W: job
  W->>GH: fetch commit (token)
  W->>W: run Semgrep + Trivy (sandbox)
  W->>API: raw results
  API->>DB: normalize, fingerprint, compare
  loop each new fingerprint
    API->>AI: finding + context (secrets redacted)
    AI-->>API: explanation + fix
    API->>DB: save explanation
  end
  API->>GH: PR comment + status (pass/fail)
  GH-->>Dev: result on PR
```

## B9. Sequence diagram — incident auto-close
```mermaid
sequenceDiagram
  participant Sch as Scan on main
  participant API as Incident Engine
  participant DB as PostgreSQL
  participant N as Notifier
  Sch->>API: scan completed (main)
  API->>DB: fetch OPEN/ACK incidents of repo
  loop each incident
    API->>DB: finding still present in scan?
    alt not present
      API->>DB: status = RESOLVED, resolved_at = now
      API->>DB: event AUTO_RESOLVED
      API->>N: notify resolved
    else present
      API->>DB: keep open
    end
  end
  API->>DB: new Critical/High findings -> create incidents
  API->>N: email alert (opened)
```

## B10. Activity diagram (overall flow)
```mermaid
flowchart TD
  A([Push / PR event]) --> B[Verify webhook]
  B --> C[Create scan + enqueue]
  C --> D[Run Semgrep and Trivy in parallel]
  D --> E[Normalize, fingerprint, deduplicate]
  E --> F{New findings?}
  F -->|No| G[Status check: pass]
  F -->|Yes| H[Generate / reuse AI explanations]
  H --> I{Severity >= blocking level?}
  I -->|Yes| J[Status check: fail + PR comment]
  I -->|No| K[Status check: pass + PR comment]
  J --> L{Default branch?}
  K --> L
  G --> L
  L -->|Yes| M[Open / update incidents, alerts]
  L -->|No| N[Store results]
  M --> O([Dashboard updated])
  N --> O
```

## B11. State diagram — incident
```mermaid
stateDiagram-v2
  [*] --> Open: Critical/High finding on main
  Open --> Acknowledged: user acknowledges
  Acknowledged --> Resolved: user resolves / scan no longer finds it
  Open --> Resolved: scan no longer finds it
  Resolved --> Open: finding reappears
  Resolved --> [*]
```

## B12. Deployment diagram
```mermaid
flowchart LR
  subgraph Client
    B[Browser]
  end
  subgraph Vercel/AWS
    FE[Next.js Dashboard]
  end
  subgraph AWS EC2
    BE[Spring Boot API]
    R[(Redis)]
    WK[Docker Scan Workers]
  end
  subgraph AWS RDS
    PG[(PostgreSQL)]
  end
  B --> FE --> BE
  BE --> R --> WK
  BE --> PG
  BE --> GHAPI[GitHub API]
  BE --> LLM[Claude API]
```

---

# PART C — ALGORITHMS AND DESIGN DETAILS

## C1. Unified finding schema (JSON)
```json
{
  "tool": "SEMGREP",
  "type": "SAST",
  "rule_id": "java.lang.security.audit.sqli",
  "cwe": "CWE-89",
  "cve": null,
  "title": "SQL injection via string concatenation",
  "severity": "HIGH",
  "file_path": "src/main/java/.../UserDao.java",
  "line_start": 42, "line_end": 44,
  "package_name": null, "package_version": null, "fixed_version": null,
  "snippet": "String q = \"SELECT * FROM users WHERE id=\" + id;",
  "fingerprint": "sha256(...)"
}
```

## C2. Fingerprint algorithm
```
fingerprint(f):
  if f.type in (SAST, SECRET, IAC):
     base = f.rule_id | normalize_path(f.file_path) | hash(normalize_whitespace(f.snippet))
  if f.type == SCA:
     base = f.cve | f.package_name | f.package_manifest_path
  return sha256(base)
```
Using the normalized snippet (not the line number) keeps the fingerprint stable when lines shift.

## C3. Severity mapping
Critical = CVSS ≥ 9.0 or tool "critical"; High = 7.0–8.9 / "high" or "error" (Semgrep ERROR with security category); Medium = 4.0–6.9 / "warning"; Low = < 4.0 / "info". Secrets default to High. Optional boost: +1 level if a fix version exists and the finding is on the default branch (extra).

## C4. Scan comparison (new / existing / fixed)
```
current = fingerprints(scan)
previous = open fingerprints of the base (branch head or merge-base)
NEW = current - previous
EXISTING = current ∩ previous
FIXED = previous - current
PR gate uses NEW only.
```

## C5. Incident engine
```
on scan_completed(scan) where scan.branch == repo.default_branch:
  for f in NEW where f.severity in (CRITICAL, HIGH): create incident(OPEN), alert
  for i in incidents(repo, OPEN|ACK):
     if i.finding.fingerprint in FIXED: i.status=RESOLVED; log AUTO_RESOLVED
  for i in incidents(repo, RESOLVED):
     if i.finding.fingerprint in current: i.status=OPEN; log REOPENED
MTTR(repo) = average(resolved_at - opened_at) over resolved incidents
```

## C6. Explanation service and cost control
```
for f in NEW findings:
   if explanation exists for f.fingerprint: reuse
   else:
      ctx = snippet (±15 lines), rule description, CWE/CVE data, language, framework hint
      ctx = redact_secrets(ctx)
      prompt = SYSTEM("You are a secure-code reviewer. Be concise and accurate.")
               + findings JSON + "Return JSON: what, why_dangerous, fix_steps, fixed_code, upgrade_command"
      response = LLM(prompt); validate JSON; store
Batch up to N findings per call; max tokens limit; retry with backoff.
```
**Prompt guardrails:** advise only on the given snippet; say "uncertain" if context is insufficient; never invent CVE numbers (CVE data is passed in, not generated).

## C7. REST API (v1)
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/webhooks/github | Receive push/PR/installation events (signature verified) |
| GET | /api/auth/github, /api/auth/callback | OAuth login |
| GET | /api/repos | List connected repos |
| POST | /api/repos/{id}/scans | Manual scan |
| GET/PUT | /api/repos/{id}/settings | Read/update policy |
| GET | /api/repos/{id}/scans | Scan history |
| GET | /api/scans/{id} | Scan detail + summary |
| GET | /api/repos/{id}/findings?severity=&tool=&status= | Filtered findings |
| GET | /api/findings/{id} | Finding detail + explanation |
| PATCH | /api/findings/{id} | Mark false positive / accepted |
| POST | /api/explanations/{id}/feedback | Rating |
| GET | /api/repos/{id}/incidents | Incident list |
| PATCH | /api/incidents/{id} | Acknowledge / assign / resolve |
| GET | /api/repos/{id}/metrics | Trend, MTTR, score |
| GET | /api/reports/{repoId}.pdf | Export |

## C8. Security score (dashboard)
`score = max(0, 100 − (25·Critical + 10·High + 3·Medium + 1·Low))` over open findings, capped; shown as A–F band. (Simple, explainable; mention as design choice.)

## C9. Module split-up
M1 Auth and repo management · M2 GitHub integration (webhooks, checks, comments) · M3 Scan orchestration and workers · M4 Normalization, fingerprinting, comparison · M5 AI explanation service · M6 Incident engine and alerts · M7 Dashboard and reports · M8 Deployment and DevOps.

---

# PART D — TEST PLAN

**Levels:** unit (normalizer, fingerprint, severity, comparison, incident rules), integration (webhook → scan → DB → PR comment), system (end-to-end on demo repo), security (signature check, sandbox), performance (scan time, concurrency), usability (first-use time), evaluation (benchmarks).
**Tools:** JUnit 5 + Mockito (backend), Testcontainers (Postgres/Redis), Jest/Playwright (frontend), Postman/Newman (API), GitHub test repo.

| TC | Module | Input / action | Expected result |
|---|---|---|---|
| TC-01 | Webhook | Valid signed PR event | Scan created, status check pending |
| TC-02 | Webhook | Invalid signature | 401, no scan created |
| TC-03 | Webhook | Duplicate delivery id | Ignored (idempotent) |
| TC-04 | Scan | Repo with known SQL injection | Semgrep finding detected with CWE-89 |
| TC-05 | Scan | package.json with lodash 4.17.15 | Trivy reports CVE, fixed version shown |
| TC-06 | Scan | Clone failure | Scan FAILED, status check error |
| TC-07 | Normalizer | Same issue from two tools/scans | One finding, sources merged |
| TC-08 | Fingerprint | Move code down 10 lines | Fingerprint unchanged |
| TC-09 | Compare | Fix an issue and re-scan | Finding labelled FIXED |
| TC-10 | AI | New finding | Explanation saved with what/why/fix |
| TC-11 | AI | Repeated fingerprint | No new LLM call (cache hit) |
| TC-12 | AI | Snippet containing API key | Key redacted in prompt |
| TC-13 | PR bot | New critical finding in PR | Comment posted, status = failure |
| TC-14 | PR bot | Only old backlog findings | Status = success |
| TC-15 | Incident | Critical on main | Incident OPEN, email sent |
| TC-16 | Incident | Fix pushed to main | Incident auto-RESOLVED, MTTR updated |
| TC-17 | Incident | Fix reverted | Incident REOPENED |
| TC-18 | API | Access repo of another org | 403 |
| TC-19 | UI | Filter findings by severity | List filtered correctly |
| TC-20 | Perf | 5 scans queued together | All complete, no failures |

## Evaluation plan (also for results and the paper)
- **Datasets:** OWASP Juice Shop (JS), WebGoat (Java), DVWA (PHP, optional), plus our own demo repo with seeded issues.
- **Metrics:** (1) findings per tool alone vs combined; (2) duplicates removed; (3) scan time; (4) LLM cost per finding with and without cache; (5) usefulness: 10-15 participants rate raw tool output vs CloudSentry explanation (1-5 Likert) and time-to-understand; (6) incident MTTR on the demo flow.
- **Reporting:** tables and bar charts; discuss false positives and limits.
