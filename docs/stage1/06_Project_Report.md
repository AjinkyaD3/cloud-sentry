# Deliverable 6 — Preliminary Project Report (Stage I, due ~week 12)
> Chapters 1–6 + conclusion + references. No results chapter yet. Build in the department report format.


Structure follows the SPPU syllabus + SCOE booklet. Figures/tables referenced here are defined in `03_SRS_and_Design.md`. Replace `[...]` placeholders. Format: Times New Roman 12, 1.5 spacing, headings 14 bold; figures captioned below, tables captioned above.

**Front matter (build in Word):** Title page · Certificate · Acknowledgement · Abstract (from `01`) · Contents · List of Abbreviations · List of Figures · List of Graphs (none at this stage — write "Not applicable") · List of Tables.

---

## Title page text

A PROJECT REPORT ON
**CloudSentry: A Cloud-Based Platform for Detecting Security Issues in Source Code and Dependencies and Managing Them as Incidents**
SUBMITTED TO SAVITRIBAI PHULE PUNE UNIVERSITY, PUNE
IN PARTIAL FULFILMENT FOR THE AWARD OF THE DEGREE OF
BACHELOR OF ENGINEERING IN INFORMATION TECHNOLOGY
BY
[Ajinkya Dhotre — Roll No.] · [Soham Kulkarni — Roll No.] · [Vedant Gunjal — Roll No.] · [Avadhut Noola — Roll No.]
UNDER THE GUIDANCE OF [Prof. ______]
DEPARTMENT OF INFORMATION TECHNOLOGY
SINHGAD COLLEGE OF ENGINEERING, PUNE — 411041
2026-27

## Certificate text
This is to certify that the project report entitled **"CloudSentry: …"** submitted by [names, roll nos.] is a bonafide work carried out by them under the supervision of Prof. [guide] and it is approved for the fulfilment of the requirement of Savitribai Phule Pune University for the award of the Degree of Bachelor of Engineering (Information Technology). This report has not been earlier submitted to any other Institute or University for the award of any degree or diploma.
Signatures: Internal Guide · Head of Department (Dr. S. R. Ganorkar) · External Examiner · Principal. Place / Date.

## Acknowledgement text
We express our sincere gratitude to our guide Prof. [___] for guidance and encouragement throughout this work. We thank Dr. S. R. Ganorkar, Head of the Department of Information Technology, and the Principal, Sinhgad College of Engineering, Pune, for providing facilities and support. We also thank the project review committee for their suggestions, and our families and friends for their constant support. — [4 names]

## List of Abbreviations
API – Application Programming Interface · AI – Artificial Intelligence · AWS – Amazon Web Services · CI/CD – Continuous Integration / Continuous Delivery · CVE – Common Vulnerabilities and Exposures · CWE – Common Weakness Enumeration · CVSS – Common Vulnerability Scoring System · DFD – Data Flow Diagram · IaC – Infrastructure as Code · JWT – JSON Web Token · LLM – Large Language Model · MTTR – Mean Time To Resolve · OWASP – Open Worldwide Application Security Project · PR – Pull Request · RDS – Relational Database Service · SAST – Static Application Security Testing · SBOM – Software Bill of Materials · SCA – Software Composition Analysis · SRS – Software Requirement Specification · UML – Unified Modeling Language

---

# CHAPTER 1 — INTRODUCTION

## 1.1 Background
Software today is assembled more than it is written. A typical application contains a small amount of original code and a large number of third-party libraries, each of which may contain known vulnerabilities. At the same time, teams release changes continuously through CI/CD pipelines. Software supply-chain attacks, in which a compromised or vulnerable dependency is used to reach downstream applications, have become a major concern for organizations of every size, and security practices are moving from a late-stage audit to an early, automated part of development, commonly called DevSecOps.

Two families of automated tools address this. **Static Application Security Testing (SAST)** analyses source code for insecure patterns such as SQL injection or hard-coded secrets. **Software Composition Analysis (SCA)** matches the libraries a project depends on against databases of known vulnerabilities (CVEs). Both are widely available as open-source or commercial products. Recent work also applies machine learning and large language models to detect and repair vulnerabilities.

## 1.2 Motivation
Although scanners are plentiful, their adoption among small teams and student projects remains poor. Their reports are written for security specialists, listing identifiers and stack traces rather than actions; code scanning and dependency scanning are usually separate tools with separate dashboards; and detection tools stop at reporting an issue — nobody tracks whether it was fixed. Research on adoption barriers points to unclear remediation guidance and usability, not detection accuracy, as a main reason developers do not act on findings. Large language models can now turn raw findings into readable explanations and concrete fixes, which presents an opportunity to close this gap. This project is motivated by the need for an inexpensive platform that detects issues, explains how to fix them, and follows serious issues through to resolution.

## 1.3 Aim
To design and develop a cloud-based platform that automatically detects security vulnerabilities and code-quality issues in source code and dependencies, presents each finding with an AI-generated actionable explanation, and manages serious findings as incidents until they are resolved.

## 1.4 Objectives
(see `01_Project_Core.md` — copy the 8 objectives.)

## 1.5 Scope and limitations
**Scope:** (copy "In scope" list from `01`.)
**Limitations:** CloudSentry relies on the detection quality of the underlying engines (Semgrep, Trivy); it cannot detect vulnerabilities these engines do not cover. AI-generated fixes are advisory and may be incorrect, so a developer must review them. It analyses repositories and does not monitor live production systems. Initial support is GitHub-only.

## 1.6 Organization of the report
Chapter 2 reviews literature. Chapter 3 states the problem. Chapter 4 specifies requirements. Chapter 5 describes the proposed architecture and high-level design. Chapter 6 gives the project plan. Chapter 7 concludes.

---

# CHAPTER 2 — LITERATURE SURVEY

> **Before submitting:** open every paper, confirm authors, title, venue, year and the claim summarized below; correct anything that differs. Add 3-5 more papers on incident management / DevSecOps / LLM-based repair for a stronger survey (suggested searches at the end).

## 2.1 Review of existing work
**[1] Shimmi et al. (2025)** — *AI-Based Software Vulnerability Detection: A Systematic Literature Review* (arXiv:2506.10280). A systematic review of AI/deep-learning approaches to vulnerability detection. Reports that a large majority of recent studies use AI-based methods, with graph-based models most prevalent, and identifies weak generalization to real-world code as an open problem. *Relevance:* confirms the field's direction and the generalization gap, supporting use of established engines plus an AI explanation layer rather than a new detector.

**[2] Li et al. (2023)** — *Comparison and Evaluation of Static Application Security Testing (SAST) Tools for Java* (ESEC/FSE 2023). Evaluates seven well-known SAST tools on a Java benchmark of 161 projects and finds that the tools together detect only a small share of real-world vulnerabilities — about 12.7% of the real-world vulnerabilities were detected, and roughly 70.9% went undetected even when all tools were combined — while performance differs widely between tools. *Relevance:* motivates a multi-engine pipeline with normalization and deduplication instead of reliance on one scanner.

**[3] Shiri Harzevili et al. (2024)** — *A Systematic Literature Review on Automated Software Vulnerability Detection Using Machine Learning* (ACM Computing Surveys, 57(3)). Surveys machine-learning-based automated vulnerability detection (title and DOI to be confirmed before final printing). Used here only as background on detection research; the gap we claim (explanation and tracking after detection) is our own observation, not a claim of this survey. *Relevance:* supports the explanation/fix layer.

**[4] Wadhams et al. (2024)** — *Barriers to Using SAST Tools: A Literature Review* (ASE Workshops 2024). A literature review of 89 papers on why developers struggle to adopt SAST tools; it reports usability problems and false positives as recurring barriers. *Relevance:* directly motivates actionable output for small teams.

**[5] Steenhoek et al. (2025)** — *Closing the Gap: A User Study on the Real-World Usefulness of AI-Powered Vulnerability Detection & Repair in the IDE* (ICSE 2025). A user study of 17 Microsoft developers using DeepVulGuard, an IDE tool that detects, explains and repairs vulnerabilities with AI. It finds the approach promising but not yet practical, because of false positives and fixes that do not apply. *Relevance:* supports the explanation layer and our planned usefulness evaluation.

**[6-10] (Add)** Suggested additions: one paper on LLM-based vulnerability repair; one on DevSecOps pipeline practice; one on incident management / MTTR; one on software supply-chain attacks (e.g., SolarWinds/Log4Shell analyses); one on false-positive reduction in static analysis.

## 2.2 Review of existing tools
| Tool | Detection | Strength | Gap relative to our target users |
|---|---|---|---|
| SonarQube | SAST/code quality (SCA in higher editions) | Mature quality gates, many languages | Heavy self-hosted setup; advanced security features in paid editions; output aimed at engineers; separate from dependency view |
| Snyk | SCA, SAST, container, IaC | Strong dependency database, developer UX, AI fix suggestions | Commercial; free tier limits; findings centred on vulnerabilities, not incident follow-up |
| GitHub Advanced Security | Code scanning (CodeQL), secret scanning, Dependabot | Native to GitHub, Copilot Autofix | Paid for private repositories; GitHub-only; no incident lifecycle or unified small-team dashboard |
| Semgrep / Trivy (open source) | SAST / SCA + IaC | Free, fast, extensible | Command-line tools; separate outputs; no explanation, incident tracking or dashboard |

*(Verify feature claims on each vendor's current documentation before the review; vendors change plans often.)*

## 2.3 Comparison with the proposed system
| Capability | SonarQube | Snyk | GitHub Adv. Security | CloudSentry (proposed) |
|---|---|---|---|---|
| Code scanning (SAST) | Yes | Yes | Yes (CodeQL) | Yes (Semgrep) |
| Dependency scanning (SCA) | Edition dependent | Yes | Yes (Dependabot) | Yes (Trivy) |
| AI fix explanation | Paid / limited | Yes (paid tiers) | Yes (paid) | Yes, built-in, cached |
| Free and self-hostable for small teams | Partly | Limited free tier | Free for public repos only | Yes (design goal) |
| One unified findings model across tools | No | Partly | Partly | Yes |
| Incident lifecycle with auto-closure and MTTR | No | No | No | Yes |
| PR gating on new issues only | Yes | Yes | Yes | Yes |

## 2.4 Research gap
Literature shows (a) strong and improving detection capability, (b) weak remediation support and unclear output as the main barrier to adoption, (c) variation between tools that argues for combining engines, and (d) developer preference for AI explanations. Existing platforms treat vulnerabilities as a list to review, not as incidents to be tracked to closure, and are priced or configured for organizations with security staff. CloudSentry targets the combination: unified multi-engine detection, AI explanation, and incident lifecycle for small teams.

---

# CHAPTER 3 — PROBLEM STATEMENT

## 3.1 Problem statement
(Formal paragraph from `01`.)  **Short form:** "A cloud platform that detects code and dependency vulnerabilities, explains fixes using AI, and tracks critical issues as incidents until fixed."

## 3.2 Sub-problems
1. Code and dependency findings come from different tools in different formats.
2. Duplicate and low-value findings overwhelm developers.
3. Raw findings do not say how to fix the issue.
4. New risk introduced by a pull request is hard to separate from old backlog.
5. There is no tracking of whether a critical issue was resolved or how long it took.

## 3.3 Stakeholders and actors
Developer (views findings, fixes issues) · Team Admin / Project owner (configures repos and policies) · GitHub (event source, PR/status API) · AI service (explanations) · System scheduler (nightly scans).

## 3.4 Feasibility study
- **Technical:** Semgrep, Trivy, GitHub Apps API, Spring Boot, PostgreSQL, Redis, Docker, Next.js and the Claude API are mature and documented; the team has prior experience with Spring Boot, PostgreSQL, Redis, Next.js and AWS.
- **Economic:** Open-source engines and AWS free tier/low-cost instances; the only variable cost is LLM usage, controlled by caching explanations by fingerprint.
- **Operational:** Runs as a GitHub App with a web dashboard; no change to the developer workflow beyond reading PR comments.
- **Schedule:** Design and core pipeline in Semester I; full platform, evaluation and paper in Semester II.
- **Legal/ethical:** Only scan repositories the user authorizes; source code is processed in isolated containers and deleted after scanning; evaluation uses deliberately vulnerable open-source apps.

---

# CHAPTER 4 — PROJECT REQUIREMENTS

(Full SRS content in `03_SRS_and_Design.md`, sections 1-3. Include in the report:)
4.1 Introduction (purpose, scope, definitions) · 4.2 Overall description (product perspective, user classes, operating environment, constraints, assumptions) · 4.3 Functional requirements (FR-1 … FR-30) · 4.4 External interface requirements · 4.5 Non-functional requirements · 4.6 Hardware and software requirements · 4.7 Requirement models (use case diagram, use-case descriptions) · 4.8 Analysis model (SDLC: Agile/Scrum-lite iterative; justify: requirements stable at feature level, iterative delivery of scan → AI → incident → dashboard).

---

# CHAPTER 5 — SYSTEM ANALYSIS AND PROPOSED ARCHITECTURE

(Diagrams in `03_SRS_and_Design.md`: architecture, DFD 0/1/2, ER, class, sequence, activity, state, deployment.)

## 5.1 Proposed architecture (high-level)
CloudSentry is a layered, event-driven system:
1. **Ingestion layer** — GitHub App webhooks (push, pull_request) and manual/scheduled triggers create a scan request.
2. **Orchestration layer (Spring Boot)** — validates events, stores a scan record, and enqueues a job in Redis.
3. **Scan workers (Docker)** — fetch the commit, run Semgrep and Trivy in parallel in isolated containers, return raw JSON.
4. **Normalization and deduplication** — maps tool-specific output to one finding schema and assigns a fingerprint (hash of rule/CVE, file path, normalized snippet/package).
5. **Severity and comparison engine** — assigns severity, compares with the previous scan on the same branch (new / existing / fixed), and computes the PR delta.
6. **AI explanation service** — for each new fingerprint, calls the LLM with the finding, code context and rule metadata; stores the explanation; reuses cached text for repeated fingerprints.
7. **Incident engine** — opens an incident for Critical/High findings on the default branch, updates its timeline, auto-resolves when a later scan no longer reports the fingerprint, and sends alerts.
8. **PR bot** — posts a summary comment and sets a pass/fail status check.
9. **Dashboard (Next.js)** — displays findings, incidents, trends and settings through REST APIs.
10. **Data layer** — PostgreSQL (findings, scans, incidents, users), Redis (queue, short-lived cache).

## 5.2 Design models
DFD level 0/1/2, ER diagram, class diagram, sequence diagrams (scan on PR; incident auto-close), activity diagram, state diagram for incident, deployment diagram → see `03`.

## 5.3 Algorithms
Fingerprinting, severity ranking, scan comparison (new/fixed), incident auto-closure, explanation caching → pseudo-code in `03`.

## 5.4 Technology justification
Spring Boot: robust orchestration, scheduling, team familiarity. PostgreSQL: relational model suits scans-findings-incidents; JSONB for raw tool output. Redis: lightweight queue and cache. Docker: isolation of untrusted code during scanning. Semgrep and Trivy: open-source, fast, widely used engines for SAST and SCA. Claude API: strong reasoning for explanations and fixes. Next.js: dashboard with server rendering and TypeScript. AWS: standard cloud hosting.

## 5.5 Security considerations of the platform itself
Scanned code is untrusted: run workers with no network, CPU/memory/time limits, read-only mounts and delete after scan; verify GitHub webhook signatures; store tokens encrypted; least-privilege GitHub App permissions; never send secrets to the LLM (redact detected secrets before the API call); HTTPS everywhere; role-based access.

## 5.6 Implementation status (Stage I)
(Fill in honestly: modules completed — see `08`; target for Review II: GitHub webhook receiver, scan worker with Semgrep+Trivy, normalizer and DB, AI explanation, minimal dashboard list page.)

---

# CHAPTER 6 — PROJECT PLAN

6.1 Process model: iterative/incremental (Agile, 2-week sprints).
6.2 Work breakdown and schedule: see Gantt in `08_Plan_and_Build_Spec.md` (insert as figure).
6.3 Team structure and responsibilities (table in `08`).
6.4 Risk management (table): 
| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| LLM cost/latency | Medium | Medium | Cache by fingerprint; batch; limit to new findings; fallback to rule description |
| LLM wrong fix | High | Medium | Advisory only; show confidence/disclaimer; developer review; collect feedback |
| High false positives | Medium | High | Dedup; suppression/false-positive marking; severity thresholds |
| Untrusted code execution in workers | High | Low | Container isolation, no network, resource limits |
| GitHub API rate limits | Medium | Medium | Queue, backoff, caching, conditional requests |
| Team availability / coordination | High | Medium | Weekly sync, task ownership per module, shared repo and spec file |
| Cloud cost overrun | Low | Medium | Free tier, auto-stop, budget alerts |
6.5 Cost and effort estimate: development effort ≈ [__ person-weeks] (estimate in `08`); infrastructure ≈ [₹__/month] (EC2 small instance + RDS free-tier/small + domain), LLM ≈ [₹__ for evaluation].

---

# CHAPTER 7 — CONCLUSION
This report presented the motivation, literature background, requirements and design of CloudSentry, a cloud-based platform that unifies code and dependency scanning, explains findings with AI, gates pull requests, and manages serious findings as incidents. The literature indicates that detection is no longer the main bottleneck; actionable guidance and follow-up are. The proposed architecture reuses proven engines and concentrates the project's contribution on orchestration, normalization, explanation and incident management. Stage I produced the problem definition, requirements, design models, plan and [initial modules]. Stage II will complete the implementation, evaluate it on vulnerable benchmark applications, and report results.

## Future work
Support for more languages and Git hosts, automatic fix pull requests, runtime/log-based incident sources, risk scoring using exploit data, SBOM export, and larger user studies.

# REFERENCES (IEEE format — verify each, add DOI/URL)
[1] M. Shimmi et al., "AI-Based Software Vulnerability Detection: A Systematic Literature Review," arXiv:2506.10280, 2025.
[2] K. Li, S. Chen, L. Fan, R. Feng, H. Liu, C. Liu, Y. Liu and Y. Chen, "Comparison and Evaluation on Static Application Security Testing (SAST) Tools for Java," in Proc. ACM ESEC/FSE, 2023, pp. 921–933, doi: 10.1145/3611643.3616262.
[3] N. Shiri Harzevili et al., ACM Computing Surveys, vol. 57, no. 3, 2025, doi: 10.1145/3699711. *(Verify exact title on the ACM page before printing.)*
[4] Wadhams, Izurieta and Reinhold, "Barriers to Using Static Application Security Testing (SAST) Tools: A Literature Review," in Proc. ASEW 2024, doi: 10.1145/3691621.3694947.
[5] B. Steenhoek et al., "Closing the Gap: A User Study on the Real-World Usefulness of AI-Powered Vulnerability Detection & Repair in the IDE," in Proc. ICSE 2025, arXiv:2412.14306.
[6] Semgrep documentation, https://semgrep.dev/docs/ (accessed [date]).
[7] Aqua Security, Trivy documentation, https://trivy.dev/ (accessed [date]).
[8] GitHub Docs, "GitHub Apps," "Webhooks," "Checks API," (accessed [date]).
[9] OWASP, "OWASP Top Ten," "Juice Shop," "WebGoat," (accessed [date]).
[10] MITRE, "Common Weakness Enumeration (CWE)," https://cwe.mitre.org/; NIST NVD, https://nvd.nist.gov/ (accessed [date]).
[11] Black Duck, "Open Source Security and Risk Analysis (OSSRA) Report," 2025 (965 codebases audited).

# APPENDICES
A. Base paper(s): attach the main base paper(s) (e.g., [5] Steenhoek 2025 and [4] Wadhams 2024).
B. Plagiarism report of the project report (and of Paper 1).
C. Tools and hardware/software specifications (from `03`).
D. Sample scan output and sample AI explanation (screenshots once available).

---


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

---


> Add-on to files 01–09. Items marked **[verify]** must be checked against the original paper before printing in the report. Everything else was checked against the source page while preparing this pack.

---

## A. Extended Literature Survey (replaces/extends the 5-paper survey in file 02)

### A.1 Grouping used in the report
| Theme | Papers | What it gives CloudSentry |
|---|---|---|
| Effectiveness of SAST tools | Li et al. 2023 | Proof that one tool is not enough |
| Why SAST is not adopted | Wadhams et al. 2024; Rajapakse et al. 2022 | Usability, false positives, tooling friction |
| AI for detection and repair | Shiri Harzevili et al. 2025; Steenhoek et al. 2025 | AI helps but must be kept honest |
| LLMs to cut SAST false positives | Du et al. (Tencent); Xiong & Zhang 2026; ZeroFalse 2025 | Justifies an LLM triage/explanation layer with guardrails |
| DevSecOps / CI-CD security | Rajapakse et al. 2022; Saleh, Madhavji, Steinbacher 2025 | Shift-left, pipeline integration |
| Incident management in the cloud | Microsoft SoCC 2022 incident study; incident-triage study of 20 online services; AutoTSG | Why incident lifecycle, severity and guides matter |
| Industry data | Black Duck OSSRA 2025 | Scale of open-source risk |

### A.2 Paper notes (one paragraph each, ready for the report)

**[2] Li et al., ESEC/FSE 2023.** Seven SAST tools were evaluated on a benchmark of 161 Java projects. Together the tools detected only a small fraction of real-world vulnerabilities (about 12.7% detected; about 70.9% undetected even when combined). *So what for us:* we combine SAST, SCA and IaC engines, normalise results, and state plainly in the report that CloudSentry is a risk-reduction tool, not a guarantee.

**[4] Wadhams, Izurieta, Reinhold, ASEW 2024.** Literature review of 89 papers on barriers to using SAST tools; usability issues and false positives recur. *So what:* our PR bot only comments on NEW findings, keeps output short, and lets the developer mark a finding as false positive.

**[5] Steenhoek et al., ICSE 2025 (arXiv 2412.14306).** A study of 17 Microsoft developers using DeepVulGuard (IDE tool: detect, explain, repair). Promising but not yet practical due to false positives and fixes that do not apply. *So what:* our AI layer explains and suggests, never auto-applies, and every suggestion is labelled "AI-generated, review before use".

**[6] Rajapakse, Zahedi, Babar, Shen — "Challenges and solutions when adopting DevSecOps: a systematic review" (2022; arXiv 2103.08266).** SLR of 52 peer-reviewed studies; tool-related challenges and solutions were the most frequently reported. *So what:* tooling friction is the main obstacle, so CloudSentry installs as a GitHub App with no pipeline edits.

**[7] Saleh, Madhavji, Steinbacher — "A Systematic Literature Review on CI/CD for Secure Cloud Computing" (arXiv 2506.08055, 2025).** Reviews tools and challenges of securing CI/CD in the cloud (e.g., unauthorised access, weak authentication, image manipulation) and notes research gaps in how tools address them. *So what:* we protect our own pipeline: GitHub App least-privilege permissions, secret redaction, sandboxed workers.

**[8] Du et al. — "Reducing False Positives in Static Bug Detection with LLMs: An Empirical Study in Industry" (Fudan University & Tencent, arXiv 2601.18844).** First broad empirical study of LLM-based false-alarm reduction in an industrial setting; hybrid LLM + static analysis approaches reportedly eliminate 94–98% of false positives with high recall, with limitations noted. **[verify exact wording and venue].** *So what:* supports using an LLM as a second-opinion layer on scanner output.

**[9] Xiong & Zhang — "Sifting the Noise: A Comparative Study of LLM Agents in Vulnerability False Positive Filtering" (arXiv 2601.22952, 2026).** Compares three LLM-agent frameworks for filtering SAST false positives; reports up to 93.3% FP identification on CodeQL alerts in a real-world dataset and concludes agents are powerful but non-uniform, with cost and model choice mattering. *So what:* keep LLM use optional, cached by fingerprint, and cost-limited.

**[10] ZeroFalse — "Improving Precision in Static Analysis with LLMs" (arXiv 2510.02534, 2025).** Treats analyzer output as structured input, enriches it with traces and CWE knowledge, then lets an LLM adjudicate. *So what:* matches our design of giving the LLM the normalised finding + code context + CWE, not raw code dumps.

**[11] Microsoft Research — "How to Fight Production Incidents? An Empirical Study on a Large-scale Cloud Service" (ACM SoCC 2022).** Studies hundreds of high-severity incidents and postmortems in a large cloud service. *So what:* grounds the idea that incidents need a defined lifecycle and postmortem-style data.

**[12] Incident-triage study (Microsoft Research, camera-ready 2019).** Empirical study of incident triage in 20 large-scale online services; wrong first assignment slows resolution. **[verify authors/venue].** *So what:* our incident engine auto-assigns owner = last committer/CODEOWNERS and shows who must act.

**[13] AutoTSG (arXiv 2205.13457).** Finds mean time-to-mitigate ≈19 h without a troubleshooting guide versus ≈13 h with one linked. *So what:* analogous to attaching an AI remediation guide to every incident. (Different domain — operational incidents — so we cite it as an analogy, not as proof for security findings.)

**[14] Black Duck OSSRA 2025.** 965 audited codebases; 86% contained open-source vulnerabilities; 81% contained high- or critical-risk ones. Industry report, cite edition year.

### A.3 Gap statement (use verbatim in Ch. 2 and the paper)
> Existing work either evaluates scanners (Li et al.), studies why developers avoid them (Wadhams et al.; Rajapakse et al.), or proposes AI to detect, explain or repair (Steenhoek et al.; LLM false-positive filtering studies). Incident-management research addresses operational outages. We found no lightweight, open tooling that combines multi-engine scanning, AI explanation, PR-time feedback and incident-style lifecycle tracking for small teams. CloudSentry targets that combination. *(Phrase as "we did not find" — do not claim "no such system exists".)*

---

## B. Sample Scanner Output and Mapping (for the Normalizer)

### B.1 Semgrep JSON (fields confirmed in Semgrep docs: `check_id`, `path`, `start`/`end` with line, col, offset; `extra.message`, `extra.severity` (INFO/WARNING/ERROR), `extra.metadata.cwe`)
```json
{
  "results": [
    {
      "check_id": "javascript.express.security.audit.xss.direct-response-write",
      "path": "src/routes/user.js",
      "start": {"line": 42, "col": 5, "offset": 1180},
      "end":   {"line": 42, "col": 38, "offset": 1213},
      "extra": {
        "message": "User input flows into res.send without escaping.",
        "severity": "ERROR",
        "metadata": {"cwe": ["CWE-79: Improper Neutralization of Input During Web Page Generation"]}
      }
    }
  ]
}
```
> Illustrative sample shaped like Semgrep output; real runs contain more fields. Always parse defensively (fields may be missing; `cwe` may be a string or list).

### B.2 Trivy JSON (fields confirmed: `Results[].Target`, `Vulnerabilities[].VulnerabilityID`, `PkgName`, `InstalledVersion`, `FixedVersion`, `Severity`; Trivy notes ID/PkgName/InstalledVersion/Severity are always filled, others may be empty; `Vulnerabilities` can be null)
```json
{
  "Results": [
    {
      "Target": "package-lock.json",
      "Vulnerabilities": [
        {
          "VulnerabilityID": "CVE-2018-16487",
          "PkgName": "lodash",
          "InstalledVersion": "4.17.4",
          "FixedVersion": ">=4.17.11",
          "Severity": "HIGH",
          "Title": "lodash: Prototype pollution in utilities function"
        }
      ]
    }
  ]
}
```
Command used by the worker: `trivy fs --format json --output trivy.json <repo_path>`; Semgrep: `semgrep --config p/default --json --json-output=semgrep.json <repo_path>`.

### B.3 Mapping table
| Unified field | Semgrep | Trivy |
|---|---|---|
| tool | "semgrep" | "trivy" |
| category | SAST | SCA (or IaC/secret by Class) |
| rule_id | `check_id` | `VulnerabilityID` |
| file_path | `path` | `Target` |
| line_start / line_end | `start.line` / `end.line` | — (manifest-level) |
| package, version, fixed_version | — | `PkgName`, `InstalledVersion`, `FixedVersion` |
| cwe | `extra.metadata.cwe` | from CVE data if present |
| raw_severity | `extra.severity` | `Severity` |
| severity (unified) | ERROR→High, WARNING→Medium, INFO→Low; raise to Critical only if CWE in critical list or rule metadata says so | direct (CRITICAL/HIGH/MEDIUM/LOW) |
| message | `extra.message` | `Title` |

Edge cases to handle: null `Vulnerabilities`; empty `FixedVersion` ("no fix available" → show as such); multiple CWEs; same CVE in two manifests (separate fingerprints because manifest path differs).

---

## C. GitHub Integration Details (confirmed against GitHub docs)
- Creating check runs requires a **GitHub App** with **Checks: write**; OAuth apps and plain tokens can read but not create checks.
- A single request can carry at most **50 annotations**; more need extra "update check run" calls (annotations are appended).
- Check-run conclusions include: `success`, `failure`, `neutral`, `cancelled`, `skipped`, `timed_out`, `action_required`.
- Our rule: conclusion = `failure` if any NEW finding with severity ≥ configured threshold, else `success`; if scanner crashed → `neutral` with message "scan could not complete".
- Required App permissions: Contents (read), Pull requests (write), Checks (write), Metadata (read); events: `push`, `pull_request`, `installation`.
- Webhook handling: verify `X-Hub-Signature-256` HMAC; respond 200 quickly, queue the job; idempotency key = delivery id.

---

## D. AI Explanation Layer

### D.1 Prompt template (system + user)
**System:** "You are a secure-code reviewer helping a student developer. Answer ONLY from the finding provided. If the information is not enough, say so. Never invent CVE numbers, versions or file contents. Output JSON only."

**User (filled by the platform):**
```
Finding:
- tool: {tool}   category: {category}
- rule: {rule_id}   cwe: {cwe}   severity: {severity}
- file: {file_path} lines {line_start}-{line_end}
- package: {package} {version} -> fixed in {fixed_version or "unknown"}
Code (secrets redacted):
{snippet_max_30_lines}

Return JSON: {"what_is_wrong": "...(≤60 words)", "why_it_matters": "...(≤50 words)",
"how_to_fix": "...(≤80 words)", "fixed_code": "...or null", "confidence": "low|medium|high"}
```

### D.2 Guardrails
1. Redact secrets/tokens/keys from the snippet before sending (regex + entropy check).
2. Cache by fingerprint → same finding never billed twice.
3. Validate JSON; if invalid or empty → fall back to a static template using the rule's own message.
4. Label every output "AI-generated suggestion — review before applying".
5. Per-repo daily call cap (e.g., 200) and timeout (15 s).
6. Never auto-commit fixes.
7. Log prompt hash, model name, latency, tokens (for the cost table in the evaluation).

### D.3 Sample response (illustrative)
```json
{"what_is_wrong":"User input is written directly into the HTTP response, allowing script injection.",
 "why_it_matters":"An attacker could run JavaScript in a victim's browser and steal session data.",
 "how_to_fix":"Escape or sanitise the value, or send JSON/text with the correct content type instead of HTML.",
 "fixed_code":"res.type('text').send(String(req.query.name));","confidence":"medium"}
```

---

## E. Message Templates

### E.1 PR comment
```
🛡️ CloudSentry scan — commit abc1234
Result: ❌ 2 new findings (1 High, 1 Medium) · 5 existing · 3 fixed

| Severity | Where | Issue |
|---|---|---|
| High | src/routes/user.js:42 | Reflected XSS (CWE-79) |
| Medium | package-lock.json | lodash 4.17.4 → upgrade to ≥4.17.11 |

▶ Why & how to fix (AI-generated, review before use): …
Mark as false positive · View in dashboard
```
### E.2 Incident email
Subject: `[CloudSentry] HIGH incident opened — <repo> (default branch)`
Body: repo, branch, finding title, file/line, first seen, owner, link to incident, one-line fix hint, "reply not monitored".
### E.3 Auto-resolve note
"Finding no longer present in commit <sha>. Incident auto-resolved. MTTR: 2 d 4 h."

---

## F. UI Wireframes (text)
1. **Login / Connect** — "Sign in with GitHub", list of installable repos.
2. **Overview** — cards: Security score, Open incidents, New this week, MTTR; line chart of open findings over time; repo table (score, critical, high).
3. **Repo page** — tabs: Findings | Incidents | Scans | Settings. Filter bar: severity, category, status, branch.
4. **Finding detail** — header (severity, rule, CWE), code snippet with highlighted lines, AI explanation panel, status buttons (Acknowledge / False positive / Resolved), history timeline.
5. **Incident board** — three columns Open → Acknowledged → Resolved with age badges.
6. **Scan history** — table: commit, trigger, duration, new/existing/fixed counts, status.
7. **Settings** — severity threshold for failing checks, email recipients, AI on/off, ignore paths.
Accessibility notes: colour + icon for severity (not colour alone); keyboard navigation; responsive down to tablet.

---

## G. Additional Test Cases (extends TC-01…TC-20)
| ID | Scenario | Expected |
|---|---|---|
| TC-21 | Webhook with bad signature | 401, nothing queued |
| TC-22 | Duplicate webhook delivery id | Processed once |
| TC-23 | Repo with no supported languages | Scan completes "nothing to scan", check = neutral/success |
| TC-24 | Semgrep crashes mid-scan | Job marked failed, Trivy results still stored, check = neutral |
| TC-25 | Trivy JSON with `Vulnerabilities: null` | No crash, zero findings from that target |
| TC-26 | Finding line moves after unrelated edit | Same fingerprint, not reported as new |
| TC-27 | >50 findings on a PR | Annotations batched; comment shows top 10 + dashboard link |
| TC-28 | LLM API timeout | Static fallback explanation shown |
| TC-29 | Snippet contains an API key | Key redacted before the LLM call (assert in test) |
| TC-30 | Default-branch Critical fixed in next push | Incident auto-resolves, MTTR computed |
| TC-31 | Same finding reappears after resolve | Incident reopened, history kept |
| TC-32 | User A opens User B's repo URL | 403 |
| TC-33 | Large repo (>200 MB) | Scan skipped with clear message / size limit |
| TC-34 | Email service down | Alert retried, dashboard still updates |

## H. Evaluation Metrics (define before running, report honestly)
- **Detection on known-vulnerable apps** (OWASP Juice Shop, WebGoat, DVWA): count of findings per category, manual check of a sample of 50 for precision. Do not claim recall unless a ground-truth list is used.
- **Dedup effect:** raw findings vs unique after fingerprinting.
- **Scan time:** median/95th percentile per repo size.
- **PR noise:** comments per PR with vs without "new-only" logic.
- **AI usefulness:** 1–5 rating survey from ≥10 students/developers; report n and mean.
- **MTTR** on the demo repo with seeded issues.
- **Cost:** LLM tokens/₹ per 100 findings, cache hit rate.
- Threats to validity: small sample, seeded vulnerabilities, rules chosen by us.

## I. Effort Estimate (for Review II)
| Module | Person-days | Owner |
|---|---|---|
| GitHub App + webhook + queue | 6 | Ajinkya |
| Scan workers (Semgrep, Trivy) + normalizer | 8 | Ajinkya |
| DB schema + REST API | 5 | Ajinkya/Vedant |
| AI explanation layer | 5 | Soham |
| PR bot + checks | 5 | Avadhut |
| Incident engine + email | 5 | Avadhut |
| Dashboard (Next.js) | 10 | Vedant |
| Tests + evaluation | 6 | all |
| Report, paper, PPT | 10 | all |
| **Total** | **60** | |
