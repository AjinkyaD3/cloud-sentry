# CloudSentry — Preliminary Project Report (Stage I)

> **How to use this file:** this is the complete report text with figures embedded (images are in `../images/`). When the report is due, paste each chapter into the college Word format, insert the figure images in order, and fill the `[ ]` placeholders (names, roll numbers, guide, dates). Format: Times New Roman 12, 1.5 line spacing, headings 14 bold, figure captions below figures, table captions above tables. Items marked **[verify]** must be checked against the original source before printing. Nothing in this report claims measured results — the project is at design stage plus a working early prototype.

---

## TITLE PAGE

A PROJECT REPORT ON

**CLOUDSENTRY: A CLOUD-BASED PLATFORM FOR DETECTING SECURITY ISSUES IN SOURCE CODE AND DEPENDENCIES AND MANAGING THEM AS INCIDENTS, WITH AI-GENERATED EXPLANATIONS**

SUBMITTED TO THE SAVITRIBAI PHULE PUNE UNIVERSITY, PUNE
IN PARTIAL FULFILMENT OF THE REQUIREMENT FOR THE AWARD OF THE DEGREE OF
BACHELOR OF ENGINEERING IN INFORMATION TECHNOLOGY

BY

| Name | Roll No. | Exam Seat No. |
|---|---|---|
| Ajinkya Kishan Dhotre | [ ] | [ ] |
| Soham Kulkarni | [ ] | [ ] |
| Vedant Gunjal | [ ] | [ ] |
| Avadhut Noola | [ ] | [ ] |

UNDER THE GUIDANCE OF **Prof. [ ]**

DEPARTMENT OF INFORMATION TECHNOLOGY
SINHGAD COLLEGE OF ENGINEERING, PUNE – 411041
ACADEMIC YEAR 2026–27

---

## CERTIFICATE

This is to certify that the project report entitled **"CloudSentry: A Cloud-Based Platform for Detecting Security Issues in Source Code and Dependencies and Managing Them as Incidents, with AI-Generated Explanations"** submitted by

Ajinkya Kishan Dhotre [Roll No. ], Soham Kulkarni [Roll No. ], Vedant Gunjal [Roll No. ], Avadhut Noola [Roll No. ]

is a bonafide work carried out by them under the supervision of Prof. [ ] and it is approved for the partial fulfilment of the requirements of Savitribai Phule Pune University for the award of the Degree of Bachelor of Engineering (Information Technology). This project report has not been earlier submitted to any other Institute or University for the award of any degree or diploma.

| Prof. [ ] <br> Internal Guide | Dr. S. R. Ganorkar <br> Head of Department, IT |
|---|---|
| **External Examiner** | **Principal** <br> Sinhgad College of Engineering, Pune |

Place: Pune  Date: [ ]

---

## ACKNOWLEDGEMENT

We take this opportunity to express our sincere gratitude to our project guide, Prof. [ ], for his/her valuable guidance, patience and constant encouragement throughout the course of this work. His/her suggestions at each review helped us to refine the scope and the design of the project.

We are thankful to Dr. S. R. Ganorkar, Head of the Department of Information Technology, and to the Principal of Sinhgad College of Engineering, Pune, for providing the facilities and an encouraging environment. We also thank the project coordinator and the members of the review committee for their feedback.

Finally, we thank our families and friends for their support and motivation.

Ajinkya Dhotre · Soham Kulkarni · Vedant Gunjal · Avadhut Noola

---

## ABSTRACT

**Background.** Modern software depends heavily on open-source libraries and rapid release cycles, which increases exposure to security vulnerabilities and code-quality defects. Small teams and student projects usually lack a dedicated security engineer, so the output of existing scanners — dense identifiers and stack traces reported by separate tools — is often ignored, and serious issues remain unresolved.

**Aim.** This project presents CloudSentry, a cloud-based platform that detects security issues in source code and project dependencies, explains each issue in plain language with a suggested fix, and manages serious findings as incidents until they are resolved.

**Method.** A GitHub App triggers a scan on every push and pull request. A Spring Boot backend queues the job and runs Semgrep for static code analysis and Trivy for dependency analysis inside isolated Docker workers. Results are normalized into a single schema, de-duplicated using fingerprints, and ranked by severity. A large language model generates an explanation and a fix suggestion for each finding, cached to reduce cost. The platform comments on pull requests and fails the status check when a new critical issue is introduced. Critical and high findings on the main branch create incidents that move through Open, Acknowledged and Resolved states and close automatically when a later scan no longer reports the finding.

**Status and expected results.** The architecture, requirements and design are complete, and an early prototype demonstrates the scanning, fingerprinting, comparison and incident logic on a demo repository. In Semester II the platform will be evaluated on deliberately vulnerable applications (OWASP Juice Shop, WebGoat, DVWA) by comparing detections of each tool alone and combined, the duplicates removed, and developer-rated usefulness of the explanations.

**Conclusion.** By combining detection, explanation and incident follow-up in one inexpensive cloud platform, CloudSentry aims to make vulnerability management practical for teams without security specialists.

**Keywords:** Cloud computing, DevSecOps, SAST, SCA, incident management, large language models, CI/CD, software supply chain security.

---

## LIST OF ABBREVIATIONS

| Abbreviation | Expansion | Abbreviation | Expansion |
|---|---|---|---|
| AI | Artificial Intelligence | JWT | JSON Web Token |
| API | Application Programming Interface | LLM | Large Language Model |
| AWS | Amazon Web Services | MTTR | Mean Time To Resolve |
| CI/CD | Continuous Integration / Delivery | NVD | National Vulnerability Database |
| CVE | Common Vulnerabilities and Exposures | OSSRA | Open Source Security and Risk Analysis |
| CVSS | Common Vulnerability Scoring System | PR | Pull Request |
| CWE | Common Weakness Enumeration | REST | Representational State Transfer |
| DFD | Data Flow Diagram | SAST | Static Application Security Testing |
| ER | Entity–Relationship | SCA | Software Composition Analysis |
| IaC | Infrastructure as Code | SRS | Software Requirement Specification |
| IDE | Integrated Development Environment | UML | Unified Modeling Language |

## LIST OF FIGURES

| Fig. | Title | Chapter |
|---|---|---|
| 1 | Proposed system architecture (block diagram) | 5 |
| 2 | Use case diagram | 4 |
| 3 | Data Flow Diagram — Level 0 (context) | 5 |
| 4 | Data Flow Diagram — Level 1 | 5 |
| 5 | Data Flow Diagram — Level 2 (Normalize and Deduplicate) | 5 |
| 6 | Entity–Relationship diagram | 5 |
| 7 | Class diagram (core domain) | 5 |
| 8 | Sequence diagram — scan on pull request | 5 |
| 9 | Sequence diagram — incident auto-close | 5 |
| 10 | Activity diagram — overall flow | 5 |
| 11 | State diagram — incident lifecycle | 5 |
| 12 | Deployment diagram | 5 |
| 13 | Module decomposition | 5 |
| 14 | Fingerprint and comparison logic | 5 |
| 15 | Project schedule (Gantt chart) | 6 |
| 16 | Prototype dashboard (early version) | 7 |
| 17 | Prototype pull-request comment — commit 2 | 7 |
| 18 | Prototype pull-request comment — commit 3 | 7 |

**List of graphs:** Not applicable at this stage (no experimental results yet).

---

# CHAPTER 1 — INTRODUCTION

## 1.1 Background
Software today is assembled more than it is written. A typical application contains a small amount of original code and a large number of third-party libraries, and each library may contain known vulnerabilities. At the same time, teams release changes continuously through CI/CD pipelines, so a vulnerable change can reach production within hours. Software supply-chain incidents — in which a vulnerable or compromised dependency is used to reach downstream applications — have made dependency risk a board-level concern. Industry audits report that most codebases contain open-source components with known vulnerabilities: in the Black Duck OSSRA 2025 report, 86% of the 965 audited codebases contained open-source vulnerabilities and 81% contained high- or critical-risk ones [11].

Two families of automated tools address this problem. **Static Application Security Testing (SAST)** analyses source code for insecure patterns such as SQL injection, command injection, unsafe deserialization and hard-coded secrets. **Software Composition Analysis (SCA)** compares the libraries a project depends on with databases of known vulnerabilities (CVEs). Both are available as open-source and commercial tools. Recent research also applies machine learning and large language models (LLMs) to vulnerability detection, triage and repair [1], [5].

## 1.2 Motivation
Although scanners are plentiful, their adoption among small teams and student projects remains low. Reviews of the literature on SAST adoption report usability problems and false positives as recurring barriers [4]. In our own experience as students and freelance developers we observed four practical problems:

1. Scanner reports are written for security specialists — rule identifiers, CWE numbers and stack traces — rather than for a developer who needs to know *what to change*.
2. Code scanning and dependency scanning are usually separate tools with separate outputs and dashboards, so nobody sees the whole picture.
3. Every run repeats old findings, so developers stop reading the output ("alert fatigue").
4. Detection tools stop at reporting. Nobody tracks whether a serious issue was actually fixed, who owns it, or how long it stayed open.

A platform that closes this loop — detect, explain, fix, verify — would make vulnerability management practical for teams that have no security engineer.

## 1.3 Aim
To design and develop a cloud-based platform that automatically detects security vulnerabilities in source code and dependencies, presents each finding with an actionable AI-generated explanation, and manages serious findings as incidents until they are resolved.

## 1.4 Objectives
1. To study existing literature and tools on SAST, SCA, AI-assisted vulnerability detection and repair, and incident management.
2. To design a unified pipeline that runs code scanning (SAST) and dependency scanning (SCA) on every push and pull request.
3. To normalize results from different tools into one schema, remove duplicates, and rank findings by severity.
4. To use a large language model to generate plain-English explanations and fix suggestions for each finding.
5. To integrate with CI/CD through pull-request comments and a failing status check that can gate a merge on new critical findings.
6. To convert critical and high findings into trackable incidents with a lifecycle (Open → Acknowledged → Resolved), auto-closure on re-scan, and time-to-fix metrics.
7. To provide a cloud-hosted dashboard showing findings, incidents and security trends over time.
8. To evaluate the platform on deliberately vulnerable applications and measure detection coverage, duplicate reduction, and the usefulness of the explanations.

## 1.5 Scope and limitations
**In scope.** GitHub repositories (public and private, through a GitHub App); Java, JavaScript/TypeScript and Python as primary languages; npm, Maven and pip dependencies; scans triggered by push, pull request, manual request and optional nightly schedule; normalization, fingerprint-based de-duplication and severity ranking; AI explanations with caching; PR comment and status check; incident lifecycle with email alerts and MTTR; and a web dashboard with trends.

**Out of scope.** Writing new detection engines; automatically merging fixes; runtime monitoring of live servers (APM or log analytics); GitLab and Bitbucket; scanning compiled binaries.

**Limitations.** CloudSentry relies on the detection quality of its underlying engines and cannot find vulnerabilities these engines do not cover. Independent evaluation of SAST tools shows that tools together can still miss most real-world vulnerabilities [2], so CloudSentry is a risk-reduction aid, not a guarantee of security. AI-generated fixes are advisory and may be wrong [5]; a developer must review them.

## 1.6 Why "incident" detection
The registered topic is "Cloud-Based Incident and Issue Detectors Platform". CloudSentry detects **issues** — vulnerabilities, leaked secrets, misconfigurations — and turns the serious ones into **incidents**: tracked items with an owner, a timeline, a state and a measured time-to-resolve. It catches problems before they become production incidents, which is proactive rather than reactive.

## 1.7 Organization of the report
Chapter 2 surveys the literature and existing tools. Chapter 3 states the problem. Chapter 4 specifies requirements. Chapter 5 presents the architecture and design models. Chapter 6 gives the project plan, effort and risks. Chapter 7 describes the testing and evaluation plan and the early prototype. Chapter 8 concludes.

---

# CHAPTER 2 — LITERATURE SURVEY

> Every paper below was located and its key finding checked against the source page while preparing this report. Before printing, open each paper once more and confirm authors, venue and year. Items marked **[verify]** could not be fully confirmed.

## 2.1 Review of existing work

**A. Effectiveness of SAST tools**

**[2] Li et al., ESEC/FSE 2023.** Seven well-known SAST tools were evaluated on a benchmark of 161 Java projects. Together the tools detected only a small fraction of real-world vulnerabilities (about 12.7% detected; about 70.9% undetected even when the tools were combined), and performance differed widely between tools. *Relevance:* a single scanner is not enough, so CloudSentry combines engines, normalizes their output and states its limits openly.

**B. Why SAST is not adopted**

**[4] Wadhams, Izurieta and Reinhold, ASEW 2024.** A literature review of 89 papers on barriers to using SAST tools; usability problems and false positives recur. *Relevance:* CloudSentry comments only on new findings, keeps output short, and lets the developer mark false positives.

**[6] Rajapakse, Zahedi, Babar and Shen, 2022 (arXiv:2103.08266).** A systematic review of 52 peer-reviewed studies on adopting DevSecOps; tool-related challenges and solutions were the most frequently reported. *Relevance:* tooling friction is the main obstacle, so CloudSentry installs as a GitHub App without pipeline changes.

**C. AI for detection, explanation and repair**

**[1] Shimmi et al., 2025 (arXiv:2506.10280).** A systematic literature review of AI-based software vulnerability detection **[verify the statistics before quoting]**. *Relevance:* confirms that AI is increasingly used for vulnerability detection.

**[3] Shiri Harzevili et al., ACM Computing Surveys 57(3), 2025, doi:10.1145/3699711.** A survey of machine-learning-based automated vulnerability detection **[verify exact title]**. Used as background only.

**[5] Steenhoek et al., ICSE 2025 (arXiv:2412.14306).** A study of 17 Microsoft developers using DeepVulGuard, an IDE tool that detects, explains and repairs vulnerabilities with AI. Developers found it promising, but it was not yet practical because of false positives and fixes that did not apply. *Relevance:* explanations are valuable but must be labelled advisory; CloudSentry never auto-applies fixes.

**D. LLMs to reduce false positives in static analysis**

**[8] Du et al., Fudan University and Tencent (arXiv:2601.18844).** An industrial empirical study of LLM-based false-alarm reduction for static analysis; hybrid approaches combining LLMs with static analysis are reported to remove most false positives while keeping high recall **[verify exact numbers and venue]**.

**[9] Xiong and Zhang, 2026 (arXiv:2601.22952).** A comparative study of three LLM-agent frameworks for filtering SAST false positives; the best configuration reached up to 93.3% false-positive identification on CodeQL alerts in a real-world dataset, while results varied by agent design, model and vulnerability category.

**[10] ZeroFalse, 2025 (arXiv:2510.02534).** Treats analyzer output as structured input, enriches it with traces and CWE knowledge, and lets an LLM adjudicate. *Relevance for D:* supports using an LLM as a second-opinion layer on scanner output and giving it structured context rather than raw code; it also shows cost and model choice matter, so CloudSentry caches and limits LLM calls.

**E. CI/CD security and incident management**

**[7] Saleh, Madhavji and Steinbacher, 2025 (arXiv:2506.08055).** A systematic review of CI/CD security for cloud computing that reports challenges such as unauthorized access and weak authentication and notes research gaps. *Relevance:* we secure our own pipeline (least-privilege GitHub App, secret redaction, sandboxed workers).

**[12] Microsoft Research, "How to Fight Production Incidents? An Empirical Study on a Large-scale Cloud Service," ACM SoCC 2022.** Studies hundreds of high-severity incidents and their postmortems in a large cloud service. *Relevance:* motivates a defined incident lifecycle and structured incident data.

**[13] AutoTSG (arXiv:2205.13457).** In its data, the mean time to mitigate incidents was about 19 hours without a linked troubleshooting guide and about 13 hours with one. *Relevance:* an analogy only (operational incidents, not security findings) — suggests that attaching a guide to each incident may shorten resolution; we will test this idea ourselves rather than assume it.

**F. Industry data**

**[11] Black Duck OSSRA 2025.** 965 audited codebases; 86% contained open-source vulnerabilities; 81% contained high- or critical-risk ones. An industry report, not peer reviewed; quoted as motivation only.

## 2.2 Review of existing tools

| Tool | Detection | Strength | Gap relative to our target users |
|---|---|---|---|
| SonarQube | Code quality and SAST (SCA in higher editions) | Mature quality gates, many languages | Self-hosted setup effort; advanced security features depend on edition; separate from dependency view |
| Snyk | SCA, SAST, container, IaC | Strong dependency database and developer experience | Commercial with free-tier limits; focused on vulnerability lists, not incident follow-up |
| GitHub Advanced Security | Code scanning (CodeQL), secret scanning, Dependabot | Native to GitHub | Paid for private repositories; GitHub-only; no incident lifecycle |
| Semgrep and Trivy (open source) | SAST; SCA, IaC, secrets | Free, fast, extensible | Command-line tools; separate outputs; no explanation, tracking or dashboard |

*(Vendor features and prices change often — **[verify]** each row on the vendor's current documentation before the review.)*

## 2.3 Comparison with the proposed system

| Capability | SonarQube | Snyk | GitHub Adv. Security | CloudSentry (proposed) |
|---|---|---|---|---|
| Code scanning (SAST) | Yes | Yes | Yes | Yes (Semgrep) |
| Dependency scanning (SCA) | Edition dependent | Yes | Yes | Yes (Trivy) |
| AI fix explanation | Limited | Paid tiers | Paid | Yes, built-in, cached |
| Free and self-hostable for small teams | Partly | Limited | Public repos | Yes (design goal) |
| Unified findings model across tools | No | Partly | Partly | Yes |
| Incident lifecycle with auto-closure and MTTR | No | No | No | Yes |
| PR gating on new findings only | Yes | Yes | Yes | Yes |

This is a qualitative comparison of design goals. We make no claim of better detection accuracy.

## 2.4 Research gap
The literature shows (a) detection tools that are individually incomplete [2], (b) usability problems and false positives as adoption barriers [4], [6], (c) growing evidence that LLMs can help triage and explain findings but need guardrails [5], [8]–[10], and (d) incident-management research that concentrates on operational outages [12], [13]. We did not find a lightweight, open design that combines multi-engine scanning, AI explanation, pull-request feedback and incident-style lifecycle tracking for small teams. CloudSentry targets that combination. (We phrase this as "we did not find", not as "no such system exists".)

---

# CHAPTER 3 — PROBLEM STATEMENT

## 3.1 Problem statement
Small development teams and student projects increasingly depend on open-source libraries and fast release cycles, but lack a dedicated security engineer. Existing scanners (SAST and SCA tools) report dense, expert-level output, run as separate tools with separate dashboards, and stop at detection — they do not tell a developer what to fix or track whether a serious issue was actually resolved. As a result, vulnerabilities stay unnoticed or unfixed. There is a need for a unified, cloud-based platform that detects issues in code and dependencies, explains them in actionable language, and manages serious findings as incidents until they are resolved.

**Short form (10–20 words, as required by the booklet):** *A cloud platform that detects code and dependency vulnerabilities, explains fixes using AI, and tracks critical issues as incidents until fixed.* (19 words)

## 3.2 Sub-problems
1. Code and dependency findings come from different tools in different formats.
2. Duplicate and low-value findings overwhelm developers.
3. Raw findings do not say how to fix the issue.
4. New risk introduced by a pull request is hard to separate from the old backlog.
5. There is no tracking of whether a serious issue was resolved or how long it took.

## 3.3 Stakeholders and actors
Developer (views findings, fixes issues) · Team admin / project owner (configures repositories and policies) · GitHub (event source and PR/status API) · AI service (explanations) · Scheduler (nightly scans).

## 3.4 Feasibility study
- **Technical.** Semgrep, Trivy, the GitHub Apps API, Spring Boot, PostgreSQL, Redis, Docker, Next.js and an LLM API are mature and documented. The team has prior experience with Spring Boot, PostgreSQL, Redis, Next.js and AWS. A working prototype of the core logic already exists (Chapter 7).
- **Economic.** Open-source engines and low-cost AWS instances; the only variable cost is LLM usage, controlled by caching explanations by fingerprint.
- **Operational.** Runs as a GitHub App with a web dashboard; the developer workflow changes only by reading PR comments.
- **Schedule.** Design and core pipeline in Semester I; full platform, evaluation and paper in Semester II (Chapter 6).
- **Legal and ethical.** Only repositories the user authorizes are scanned; code is processed in isolated containers and deleted afterwards; evaluation uses deliberately vulnerable open-source applications.

---

# CHAPTER 4 — SOFTWARE REQUIREMENT SPECIFICATION

## 4.1 Introduction
**Purpose.** This chapter specifies the requirements of CloudSentry v1.0 in the style of IEEE 830 / 29148.
**Definitions.** *Finding* — one detected issue. *Fingerprint* — a stable hash that identifies a finding across scans. *Incident* — a tracked Critical/High finding on the default branch. *Gate* — the pass/fail status check on a pull request.

## 4.2 Overall description
- **Product perspective.** A web platform integrated with GitHub, using open-source scanning engines, hosted in the cloud.
- **User classes.** Developer (views and fixes findings); Team Admin (connects repositories, sets policy). External systems: GitHub, LLM API, SMTP/Slack.
- **Operating environment.** Linux server (AWS EC2) with Docker; PostgreSQL 15+; Redis 7; modern browsers.
- **Design constraints.** Open-source engines only; GitHub only in v1; LLM token cost; scan-time budget of about 10 minutes per repository.
- **Assumptions.** The user has permission on the repositories; repositories are below 500 MB; ecosystems are those supported by Semgrep and Trivy.

## 4.3 Use cases
**Actors:** Developer, Admin, GitHub (system), Scheduler (system), AI Service (system).

![Fig. 2 Use case diagram](../images/fig12_use_case_diagram.png)

*Fig. 2 — Use case diagram of CloudSentry.* The diagram shows the two human actors and the three system actors. The Admin connects repositories and configures policy; the Developer views findings and explanations, reviews pull-request results and manages incidents. GitHub and the Scheduler trigger scans automatically; the AI Service supplies explanations. Use cases UC-4 (scan) and UC-9 (manage incident) are the core of the system.

| UC | Name | Actor | Brief |
|---|---|---|---|
| UC-1 | Sign in with GitHub | Developer/Admin | OAuth login |
| UC-2 | Connect repository | Admin | Install the App, select repositories |
| UC-3 | Configure repo policy | Admin | Branches, blocking severity, ignored paths |
| UC-4 | Scan on push/PR | GitHub | Webhook triggers a scan |
| UC-5 | Run manual scan | Developer | "Scan now" |
| UC-6 | View findings | Developer | List, filter, detail |
| UC-7 | View AI explanation and fix | Developer | Read and rate |
| UC-8 | Review PR result | Developer | Comment and status check |
| UC-9 | Manage incident | Developer/Admin | Acknowledge, assign, resolve |
| UC-10 | View dashboard and trends | Developer/Admin | Charts, MTTR |
| UC-11 | Receive alert | Developer | Email / Slack |
| UC-12 | Export report | Admin | PDF / CSV |

**Detailed use case — UC-4 Scan on pull request**
- *Preconditions:* repository connected; webhook configured.
- *Main flow:* (1) Developer opens or updates a PR. (2) GitHub sends a webhook. (3) The system verifies the signature and creates a scan record. (4) The job is queued. (5) A worker clones the commit and runs Semgrep and Trivy. (6) The system normalizes, de-duplicates and compares with the base branch. (7) AI explanations are generated for new fingerprints. (8) The system posts a PR comment and a status check. (9) Findings and the scan appear on the dashboard.
- *Alternate flows:* (5a) clone fails → scan marked FAILED, status check "error"; (6a) no new findings → status check passes with a short comment.
- *Postcondition:* scan, findings and explanations stored; PR status updated.

## 4.4 Functional requirements
| ID | Requirement | Priority |
|---|---|---|
| **Accounts and repositories** | | |
| FR-1 | Sign in with GitHub OAuth. | Core |
| FR-2 | Install the CloudSentry GitHub App and select repositories. | Core |
| FR-3 | Per-repo settings: scanned branches, blocking severity, ignored paths. | Core |
| FR-4 | Teams with Admin/Developer roles and email invites. | Extra |
| **Scanning** | | |
| FR-5 | Trigger a scan on every push to a scanned branch and on every PR open/update. | Core |
| FR-6 | Manual "Scan now". | Core |
| FR-7 | Scheduled nightly scan of default branches. | Extra |
| FR-8 | Run SAST (Semgrep) on source code. | Core |
| FR-9 | Run SCA (Trivy) on dependency manifests and lockfiles. | Core |
| FR-10 | Detect hard-coded secrets (Gitleaks) and IaC/config issues (Trivy config). | Extra |
| FR-11 | Queue scans and run them in isolated workers with CPU/memory/time limits and no outbound network access for the scanned code. | Core |
| FR-12 | Record scan status (queued, running, completed, failed) and duration. | Core |
| **Normalization** | | |
| FR-13 | Convert all tool outputs into one finding schema. | Core |
| FR-14 | Compute a fingerprint per finding and merge duplicates within and across scans/tools. | Core |
| FR-15 | Assign severity Critical/High/Medium/Low from the tool/CVSS mapping. | Core |
| FR-16 | Compare each scan with the previous scan of the same branch and label findings new, existing or fixed. | Core |
| FR-17 | Mark a finding false positive or accepted risk, with a reason. | Extra |
| **AI explanation** | | |
| FR-18 | For each new finding, generate a plain-English explanation: what, why dangerous, how to fix, with a code snippet. | Core |
| FR-19 | For dependency findings, state the fixed version and upgrade command. | Core |
| FR-20 | Cache explanations by fingerprint and reuse them. | Core |
| FR-21 | Redact detected secrets before sending code context to the LLM. | Core |
| FR-22 | Let users rate explanations. | Extra |
| **Pull-request bot** | | |
| FR-23 | Post a PR summary comment listing new findings by severity. | Core |
| FR-24 | Set a pass/fail status check; fail if new findings at/above the blocking severity exist. | Core |
| FR-25 | Gate only on findings introduced by the PR, not on the existing backlog. | Core |
| FR-26 | Post inline comments at the affected lines. | Extra |
| **Incidents** | | |
| FR-27 | Open an incident for each Critical/High finding on the default branch. | Core |
| FR-28 | Lifecycle Open → Acknowledged → Resolved with a timeline of events. | Core |
| FR-29 | Auto-resolve an incident when a later scan no longer reports its fingerprint; reopen if it reappears. | Core |
| FR-30 | Compute time-to-acknowledge and time-to-resolve (MTTR) per repository. | Core |
| FR-31 | Email alert on incident creation; Slack/Discord webhook as extra. | Core / Extra |
| FR-32 | Assignment, SLA per severity with overdue warning, weekly digest. | Extra |
| **Dashboard** | | |
| FR-33 | Show severity counts, open incidents and security score per repository. | Core |
| FR-34 | Show a trend chart of open findings over time. | Core |
| FR-35 | List scans and findings with filters (severity, tool, file, status). | Core |
| FR-36 | Show finding detail: snippet, explanation, fix, history. | Core |
| FR-37 | Show an incident board by state. | Core |
| FR-38 | Export reports to PDF/CSV; README badge. | Extra |

## 4.5 External interface requirements
- **User interface.** Responsive web UI with pages: Login, Dashboard, Repositories, Repository detail, Scan detail, Finding detail, Incidents, Settings.
- **Software interfaces.** GitHub REST API and webhooks (Apps, Checks, Pull Requests); Semgrep, Trivy and Gitleaks CLIs; Claude API (HTTPS/JSON); SMTP; Slack/Discord webhooks.
- **Hardware interface.** None specific.
- **Communication.** HTTPS/TLS 1.2+, REST with JSON, signed webhooks.

## 4.6 Non-functional requirements
| ID | Category | Requirement |
|---|---|---|
| NFR-1 | Performance | Typical scan of a repository up to 50k LOC completes in ≤ 5 min; PR comment within 2 min of scan completion; dashboard pages load in ≤ 3 s. (Targets to be measured in Semester II.) |
| NFR-2 | Scalability | At least 5 concurrent scans through queue and worker scaling. |
| NFR-3 | Reliability | Failed scans retried (max 2); webhook events processed at-least-once and idempotently (de-duplicated by delivery id). |
| NFR-4 | Security | Webhook signature verification; OAuth/JWT; tokens encrypted at rest (AES-256); no secrets in logs; RBAC; scanned code deleted after scan; sandboxed workers. |
| NFR-5 | Privacy | Code sent to the LLM limited to the finding's snippet and context; secrets redacted. |
| NFR-6 | Usability | A new user can connect a repository and see first results in ≤ 5 minutes. |
| NFR-7 | Maintainability | Modular services, documented APIs, ≥ 60% unit-test coverage on core modules. |
| NFR-8 | Portability | Docker Compose for local setup; cloud-agnostic components. |
| NFR-9 | Cost | Explanation calls only for new fingerprints; monthly infrastructure within a student budget. |
| NFR-10 | Accuracy | Duplicate-merge rate and explanation usefulness measured and reported. |

## 4.7 Hardware and software requirements
**Development hardware:** i5/Ryzen 5 or better, 16 GB RAM (8 GB minimum), 256 GB SSD.
**Cloud:** AWS EC2 t3.medium (2 vCPU, 4 GB) for API and workers; RDS PostgreSQL db.t3.micro/small; Redis (container or ElastiCache); S3 optional for reports.
**Software:** Ubuntu 22.04, Docker, Java 17+, Spring Boot 3.x, Node.js 20+, Next.js 14/15, PostgreSQL 15+, Redis 7, Semgrep, Trivy, Gitleaks, Git; IntelliJ IDEA / VS Code; Postman, draw.io, GitHub; Claude API key.

## 4.8 Analysis model — process model
An iterative-incremental (Agile/Scrum-lite) model is used. Each sprint delivers a demonstrable increment: sprint 1 scan pipeline; sprint 2 normalization and database; sprint 3 AI layer; sprint 4 PR bot; sprint 5 incidents; sprint 6 dashboard; sprint 7 deployment and evaluation. The features are independent increments, which suits a four-member team with weekly reviews.

---

# CHAPTER 5 — SYSTEM DESIGN

## 5.1 Architecture
CloudSentry follows a pipeline architecture in ten layers: GitHub integration → API/orchestrator → job queue → scan workers → normalizer → database → AI explanation service → PR bot → incident engine → dashboard.

![Fig. 1 System architecture](../images/fig01_b1_system_architecture_block.png)

*Fig. 1 — Proposed system architecture.* GitHub sends signed webhook events to the Spring Boot orchestrator, which verifies them and pushes a scan job to the Redis queue. Docker workers pick up jobs, clone the commit and run Semgrep and Trivy (Gitleaks optional). The normalizer merges their outputs into one schema, computes fingerprints and compares with the previous scan. Results are stored in PostgreSQL. New findings are sent to the explanation service, which calls the Claude API (with caching). The PR bot posts the comment and status check back to GitHub, the incident engine opens and closes incidents, and the Next.js dashboard reads everything through the REST API.

### Module decomposition
![Fig. 13 Module decomposition](../images/fig14_module_decomposition.png)

*Fig. 13 — Module decomposition.* The system is divided into eight modules: M1 Auth and repository management; M2 GitHub integration; M3 Scan orchestration and workers; M4 Normalization, fingerprinting and comparison; M5 AI explanation service; M6 Incident engine and alerts; M7 Dashboard and reports; M8 Deployment and DevOps. The modules communicate only through the database, the queue and the REST API, so the four team members can work on them in parallel.

### Technology choices
| Layer | Choice | Reason |
|---|---|---|
| Backend | Java 17, Spring Boot 3 | Team experience; strong webhook, security and scheduling support |
| Queue | Redis | Simple, fast job queue; also used for idempotency keys |
| Database | PostgreSQL | Relational model with JSONB for raw tool output |
| Engines | Semgrep (SAST), Trivy (SCA/IaC), Gitleaks (secrets) | Open source, fast, JSON output, active rule sets |
| AI | Claude API | Good at structured explanations; JSON output; cost controlled by caching |
| Frontend | Next.js, Tailwind CSS | Team experience; fast dashboard development |
| Hosting | AWS (EC2, RDS) and Vercel | Free credits / student tiers; simple deployment |
| Packaging | Docker, Docker Compose | Isolation of scan workers; reproducible setup |

### Platform security
Webhook HMAC-SHA256 signature check; least-privilege GitHub App permissions (read code, write checks and pull-request comments); tokens encrypted at rest; workers run as non-root with CPU/memory/time limits and no outbound network; cloned code deleted after the scan; secrets redacted before any LLM call; no secrets in logs.

## 5.2 Data flow diagrams

![Fig. 3 DFD Level 0](../images/fig02_b2_dfd_level_0_context.png)

*Fig. 3 — DFD Level 0 (context).* CloudSentry is shown as a single process exchanging data with four external entities: the Developer/Admin (settings in, dashboards and alerts out), GitHub (events in, comments and status checks out), the AI service (finding context out, explanations in) and the notification channels (alerts out).

![Fig. 4 DFD Level 1](../images/fig03_b3_dfd_level_1.png)

*Fig. 4 — DFD Level 1.* The single process is decomposed into receive event, scan, normalize and deduplicate, explain, notify PR, and manage incidents, with data stores for repositories, scans, findings, explanations and incidents.

![Fig. 5 DFD Level 2](../images/fig04_b4_dfd_level_2_for_process_3_0_normalize.png)

*Fig. 5 — DFD Level 2 for process 3.0 (Normalize and Deduplicate).* Raw tool output is parsed, mapped to the unified schema, given a severity, fingerprinted, and compared with the findings of the previous scan to label each as new, existing or fixed.

## 5.3 Data model

![Fig. 6 ER diagram](../images/fig05_b5_er_diagram.png)

*Fig. 6 — Entity–Relationship diagram.* Users belong to organizations through memberships; organizations own repositories; repositories have scans and findings; a finding has occurrences (one per scan), at most one explanation and at most one incident; incidents have events and alerts. The unique key (repository, fingerprint) on findings is what makes de-duplication across scans possible.

**Database schema (PostgreSQL)**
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

## 5.4 UML models

![Fig. 7 Class diagram](../images/fig06_b7_class_diagram_core_domain.png)

*Fig. 7 — Class diagram (core domain).* The main classes are Repository, Scan, Finding, Explanation, Incident and the services that operate on them: ScanOrchestrator, Normalizer, FingerprintService, ExplanationService, PrBot and IncidentEngine. Each service has one responsibility, which keeps unit testing simple.

![Fig. 8 Sequence diagram scan on PR](../images/fig07_b8_sequence_diagram_scan_on_pull_request.png)

*Fig. 8 — Sequence diagram: scan on pull request.* The developer opens a PR; GitHub calls the webhook; the orchestrator verifies the signature, saves the scan and queues the job; the worker scans and returns raw results; the normalizer stores findings and computes new/existing/fixed; the explainer is called for new fingerprints; finally the PR bot posts the comment and sets the status check.

![Fig. 9 Sequence diagram incident auto-close](../images/fig08_b9_sequence_diagram_incident_auto_close.png)

*Fig. 9 — Sequence diagram: incident auto-close.* After a fix is merged to the default branch, the next scan no longer reports the fingerprint. The comparison labels it FIXED, the incident engine sets the incident to RESOLVED, logs AUTO_RESOLVED, computes the time to resolve and updates the dashboard.

![Fig. 10 Activity diagram](../images/fig09_b10_activity_diagram_overall_flow.png)

*Fig. 10 — Activity diagram: overall flow.* From webhook receipt to scan, normalization, explanation, PR feedback and incident handling, with decision points for "scan failed", "new findings present" and "default branch".

![Fig. 11 State diagram](../images/fig10_b11_state_diagram_incident.png)

*Fig. 11 — State diagram: incident lifecycle.* An incident starts Open, can be Acknowledged by a user, and becomes Resolved either manually or automatically when the fingerprint disappears. A Resolved incident returns to Open if the fingerprint reappears.

## 5.5 Deployment

![Fig. 12 Deployment diagram](../images/fig11_b12_deployment_diagram.png)

*Fig. 12 — Deployment diagram.* The Next.js dashboard is hosted on Vercel. The Spring Boot API, Redis and the Docker scan workers run on an AWS EC2 instance; PostgreSQL runs on AWS RDS. GitHub and the Claude API are external services reached over HTTPS.

## 5.6 Algorithms

### 5.6.1 Unified finding schema
```json
{
  "tool": "SEMGREP", "type": "SAST",
  "rule_id": "java.lang.security.audit.sqli", "cwe": "CWE-89", "cve": null,
  "title": "SQL injection via string concatenation", "severity": "HIGH",
  "file_path": "src/main/java/.../UserDao.java", "line_start": 42, "line_end": 44,
  "package_name": null, "package_version": null, "fixed_version": null,
  "snippet": "String q = \"SELECT * FROM users WHERE id=\" + id;",
  "fingerprint": "sha256(...)"
}
```

### 5.6.2 Fingerprint algorithm
```
fingerprint(f):
  if f.type in (SAST, SECRET, IAC):
     base = f.rule_id | normalize_path(f.file_path) | hash(normalize_whitespace(f.snippet))
  if f.type == SCA:
     base = f.cve | f.package_name | f.package_manifest_path
  return sha256(base)
```
Using the normalized snippet instead of the line number keeps the fingerprint stable when code moves.

![Fig. 14 Fingerprint and comparison](../images/fig15_fingerprint_comparison.png)

*Fig. 14 — Fingerprint stability and comparison.* The same finding keeps the same fingerprint when lines shift (left), and the set difference between two scans gives NEW, EXISTING and FIXED (right).

### 5.6.3 Severity mapping
Critical = CVSS ≥ 9.0 or tool "critical". High = 7.0–8.9, tool "high", or Semgrep ERROR in a security category. Medium = 4.0–6.9 or "warning". Low = below 4.0 or "info". Secrets default to High. Optional boost (extra): +1 level if a fixed version exists and the finding is on the default branch.

### 5.6.4 Scan comparison
```
current  = fingerprints(scan)
previous = open fingerprints of the base (branch head or merge-base)
NEW      = current − previous
EXISTING = current ∩ previous
FIXED    = previous − current
PR gate uses NEW only.
```

### 5.6.5 Incident engine
```
on scan_completed(scan) where scan.branch == repo.default_branch:
  for f in NEW where f.severity in (CRITICAL, HIGH): create incident(OPEN); send alert
  for i in incidents(repo, OPEN|ACK):
      if i.finding.fingerprint in FIXED: i.status = RESOLVED; log AUTO_RESOLVED
  for i in incidents(repo, RESOLVED):
      if i.finding.fingerprint in current: i.status = OPEN; log REOPENED
MTTR(repo) = average(resolved_at − opened_at) over resolved incidents
```

### 5.6.6 Explanation service and cost control
```
for f in NEW findings:
   if explanation exists for f.fingerprint: reuse
   else:
      ctx = snippet (±15 lines) + rule description + CWE/CVE data + language
      ctx = redact_secrets(ctx)
      prompt = SYSTEM("You are a secure-code reviewer. Be concise and accurate.")
               + findings JSON + "Return JSON: what, why_dangerous, fix_steps, fixed_code, upgrade_command"
      response = LLM(prompt); validate JSON; store
Batch up to N findings per call; limit max tokens; retry with backoff.
```
*Guardrails:* advise only on the given snippet; answer "uncertain" if context is insufficient; never invent CVE numbers (CVE data is passed in, not generated); fixes are advisory.

### 5.6.7 Security score
`score = max(0, 100 − (25·Critical + 10·High + 3·Medium + 1·Low))` over open findings, shown with an A–F band. It is a simple, explainable design choice, not a standard metric.

## 5.7 REST API (v1)
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/webhooks/github | Receive push/PR/installation events (signature verified) |
| GET | /api/auth/github, /api/auth/callback | OAuth login |
| GET | /api/repos | List connected repositories |
| POST | /api/repos/{id}/scans | Manual scan |
| GET/PUT | /api/repos/{id}/settings | Read/update policy |
| GET | /api/repos/{id}/scans | Scan history |
| GET | /api/scans/{id} | Scan detail and summary |
| GET | /api/repos/{id}/findings?severity=&tool=&status= | Filtered findings |
| GET | /api/findings/{id} | Finding detail and explanation |
| PATCH | /api/findings/{id} | Mark false positive / accepted |
| POST | /api/explanations/{id}/feedback | Rating |
| GET | /api/repos/{id}/incidents | Incident list |
| PATCH | /api/incidents/{id} | Acknowledge / assign / resolve |
| GET | /api/repos/{id}/metrics | Trend, MTTR, score |
| GET | /api/reports/{repoId}.pdf | Export |

---

# CHAPTER 6 — PROJECT PLAN

## 6.1 Team and responsibilities
| Member | Primary modules |
|---|---|
| Ajinkya Dhotre | M2 GitHub integration, M3 scan orchestration, M8 deployment (lead) |
| Soham Kulkarni | M4 normalization and fingerprinting, M5 AI explanation service |
| Vedant Gunjal | M6 incident engine and alerts, backend API |
| Avadhut Noola | M7 dashboard and reports (frontend), M1 auth |

*(Adjust to the final agreement of the team.)* Documentation, testing and the research paper are shared.

## 6.2 Schedule

![Fig. 15 Gantt chart](../images/fig13_project_gantt.png)

*Fig. 15 — Project schedule.* Semester I covers literature survey, requirements, design and the core pipeline (scan, normalize, store). Semester II covers the AI layer, PR bot, incident engine, dashboard, deployment, evaluation and the final report.

## 6.3 Stage I review milestones
| Week | Milestone |
|---|---|
| 6 | Review I — scope: title, problem statement, objectives, literature survey |
| 10 | Review II — design, SRS, diagrams and three to four working modules (the early prototype) |
| 11 | Log book verification by guide |
| 12 | Preliminary report and research paper submission |

## 6.4 Effort estimate
The effort is estimated bottom-up from the modules (person-days, four members): M1 6, M2 8, M3 10, M4 8, M5 8, M6 8, M7 14, M8 6, testing 10, evaluation 8, documentation 12 — a total of about 98 person-days, i.e. roughly 25 working days per member, spread over two semesters with study load. *(Estimates are planning figures, to be compared with actuals at the end of Semester II.)*

## 6.5 Risk analysis
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Scanner false positives annoy users | High | Medium | Gate on new findings only; allow false-positive marking; tune rule sets |
| LLM gives a wrong explanation or fix | Medium | High | Advisory label; pass CVE data instead of generating it; user rating; never auto-apply |
| LLM cost grows | Medium | Medium | Cache by fingerprint; explain only new findings; batch calls |
| Scan of untrusted code compromises the host | Low | High | Sandboxed non-root containers, no network, resource limits |
| GitHub API rate limits or app-permission issues | Medium | Medium | Back-off and retry; minimal API calls; cache installation tokens |
| Team members delay work | High | High | Weekly review, module ownership, task board, AI-assisted coding with review |
| Scope creep | Medium | Medium | Core vs Extra labels in the SRS; extras only after core is demonstrated |

---

# CHAPTER 7 — TESTING, EVALUATION PLAN AND PROTOTYPE STATUS

## 7.1 Test plan
**Levels:** unit (normalizer, fingerprint, severity, comparison, incident rules); integration (webhook → scan → database → PR comment); system (end to end on a demo repository); security (signature check, sandbox); performance (scan time, concurrency); usability (time to first result).
**Tools:** JUnit 5 and Mockito, Testcontainers (PostgreSQL/Redis), Jest/Playwright, Postman/Newman, a GitHub test repository.

| TC | Module | Input / action | Expected result |
|---|---|---|---|
| TC-01 | Webhook | Valid signed PR event | Scan created, status check pending |
| TC-02 | Webhook | Invalid signature | 401, no scan created |
| TC-03 | Webhook | Duplicate delivery id | Ignored (idempotent) |
| TC-04 | Scan | Repository with a known SQL injection | Semgrep finding with CWE-89 |
| TC-05 | Scan | package.json with lodash 4.17.15 | Trivy reports CVE, fixed version shown |
| TC-06 | Scan | Clone failure | Scan FAILED, status check error |
| TC-07 | Normalizer | Same issue from two tools/scans | One finding, sources merged |
| TC-08 | Fingerprint | Move code down 10 lines | Fingerprint unchanged |
| TC-09 | Compare | Fix an issue and re-scan | Finding labelled FIXED |
| TC-10 | AI | New finding | Explanation saved with what/why/fix |
| TC-11 | AI | Repeated fingerprint | No new LLM call (cache hit) |
| TC-12 | AI | Snippet containing an API key | Key redacted in the prompt |
| TC-13 | PR bot | New critical finding in a PR | Comment posted, status = failure |
| TC-14 | PR bot | Only old backlog findings | Status = success |
| TC-15 | Incident | Critical finding on main | Incident OPEN, email sent |
| TC-16 | Incident | Fix pushed to main | Incident auto-RESOLVED, MTTR updated |
| TC-17 | Incident | Fix reverted | Incident REOPENED |
| TC-18 | API | Access repository of another organization | 403 |
| TC-19 | UI | Filter findings by severity | List filtered correctly |
| TC-20 | Performance | 5 scans queued together | All complete, no failures |

## 7.2 Evaluation plan (Semester II)
- **Datasets:** OWASP Juice Shop (JavaScript), WebGoat (Java), DVWA (PHP, optional), and our own demo repository with seeded issues.
- **Metrics:** (1) findings per tool alone versus combined; (2) duplicates removed; (3) scan time; (4) LLM cost per finding with and without cache; (5) usefulness — 10–15 participants rate raw tool output versus CloudSentry explanations on a 1–5 scale and time-to-understand; (6) incident MTTR in the demo flow.
- **Reporting:** tables and bar charts, with false positives and limits discussed openly. No numbers are reported in this preliminary report because no evaluation has been run yet.

## 7.3 Early prototype
To check that the central ideas are feasible, we built a small working prototype in Python (repository `AjinkyaD3/cloud-sentry`). It is **not** the final system: it runs locally, uses a few local Semgrep rules, a bundled advisory file instead of live Trivy data, SQLite instead of PostgreSQL, and template explanations (the Claude call is optional). What is real is the logic that matters most: Semgrep scanning, normalization, fingerprinting, new/existing/fixed comparison, the incident lifecycle with auto-resolution, the security score, and PR comment generation.

**Demo.** A script builds a three-commit repository ("shop-api") and scans each commit:
- Commit 1 — 9 findings detected; 7 incidents opened (Critical/High only).
- Commit 2 — a new change introduces 2 findings; 2 earlier findings are fixed (auto-resolved) and 2 new incidents open.
- Commit 3 — 3 further findings fixed and their incidents auto-resolved; the final security score is 24.
These figures describe the demo repository only; they are **not** accuracy results for the tool.

**Unit tests.** Six tests pass: fingerprint stability under line shifts, comparison labels, security score, incident lifecycle, and that Medium findings never open incidents.

![Fig. 16 Prototype dashboard](../images/ui01_dashboard_prototype.png)

*Fig. 16 — Prototype dashboard (early version).* Security score, severity counts, open incidents and the findings list generated from the demo scan.

![Fig. 17 PR comment commit 2](../images/ui02_pr_comment_commit2.png)

*Fig. 17 — Prototype pull-request comment for commit 2.* Lists the new findings with explanations and marks the check as failed because of new High/Critical findings.

![Fig. 18 PR comment commit 3](../images/ui03_pr_comment_commit3.png)

*Fig. 18 — Prototype pull-request comment for commit 3.* Shows the fixed findings and a passing check.

## 7.4 Work remaining for Semester II
Replace the prototype's stubs with the real components: GitHub App and webhooks, Spring Boot orchestrator, Redis queue, Docker workers with Trivy and Gitleaks, PostgreSQL, live Claude explanations, the Next.js dashboard, deployment on AWS and Vercel, and the evaluation described in 7.2.

---

# CHAPTER 8 — CONCLUSION AND FUTURE SCOPE

## 8.1 Conclusion
This report presented CloudSentry, a cloud-based platform that unifies code and dependency scanning, explains findings with AI, gates pull requests on newly introduced issues and manages serious findings as incidents with automatic closure. The literature survey shows that individual scanners are incomplete [2], that usability and false positives hinder adoption [4], [6], and that LLMs can help but need guardrails [5], [8]–[10]. The requirements, architecture and design models are complete, and an early prototype demonstrates that the fingerprinting, comparison and incident logic works on a demo repository. Evaluation on benchmark applications is planned for Semester II.

## 8.2 Future scope
GitLab and Bitbucket support; IDE plug-in; more languages and IaC rules; LLM-assisted false-positive triage; auto-generated fix pull requests (human-approved); Jira/Slack ticket integration; compliance reports (for example OWASP Top 10 mapping).

---

# REFERENCES

> Open each link once and confirm authors, venue and year before printing. IEEE style.

[1] Shimmi et al., "AI-based software vulnerability detection: a systematic literature review," arXiv:2506.10280, 2025. **[verify]**
[2] Z. Li et al., "Comparison and Evaluation on Static Application Security Testing (SAST) Tools for Java," in *Proc. ESEC/FSE*, 2023, doi:10.1145/3611643.3616262.
[3] Shiri Harzevili et al., "Automatic static vulnerability detection for machine learning libraries / ML-based vulnerability detection survey," *ACM Computing Surveys*, vol. 57, no. 3, 2025, doi:10.1145/3699711. **[verify title]**
[4] Wadhams, Izurieta and Reinhold, "Barriers to using static application security testing (SAST) tools: a literature review," in *Proc. ASEW (ASE Workshops)*, 2024, doi:10.1145/3691621.3694947.
[5] B. Steenhoek et al., "Closing the Gap: A User Study on the Real-world Usefulness of AI-powered Vulnerability Detection and Repair in the IDE," in *Proc. ICSE*, 2025, arXiv:2412.14306.
[6] R. U. Rajapakse, M. Zahedi, M. A. Babar and H. Shen, "Challenges and solutions when adopting DevSecOps: a systematic review," arXiv:2103.08266.
[7] Saleh, Madhavji and Steinbacher, "A systematic literature review on the security of CI/CD for cloud computing," arXiv:2506.08055, 2025.
[8] Du et al., "An industrial empirical study of LLM-based false-alarm reduction for static analysis (Tencent)," arXiv:2601.18844, 2026. **[verify title and numbers]**
[9] Xiong and Zhang, "Comparative study of LLM-agent frameworks for filtering SAST false positives," arXiv:2601.22952, 2026. **[verify title]**
[10] "ZeroFalse: LLM adjudication of static-analysis alerts," arXiv:2510.02534, 2025. **[verify title and authors]**
[11] Black Duck, "Open Source Security and Risk Analysis (OSSRA) Report 2025."
[12] "How to Fight Production Incidents? An Empirical Study on a Large-scale Cloud Service," in *Proc. ACM SoCC*, 2022.
[13] "AutoTSG: Learning and synthesis for incident troubleshooting," arXiv:2205.13457, 2022.
[14] Semgrep documentation, https://semgrep.dev/docs/
[15] Trivy documentation, https://trivy.dev/
[16] GitHub Docs: "Creating a GitHub App" and "REST API endpoints for check runs," https://docs.github.com/
[17] OWASP Top 10, https://owasp.org/www-project-top-ten/
[18] OWASP Juice Shop, https://owasp.org/www-project-juice-shop/

---

# APPENDICES

## Appendix A — Plagiarism report
[Attach the plagiarism-check report of this report — required by the department.]

## Appendix B — Paper acceptance / publication proof
[Attach the paper submission or acceptance proof once available.]

## Appendix C — Log book summary
See `04_Log_Book.md`; weekly entries signed by the guide.

## Appendix D — Prototype source
Repository: https://github.com/AjinkyaD3/cloud-sentry (README explains how to run the demo and tests).
