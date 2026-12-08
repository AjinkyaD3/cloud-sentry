# 01 — Project Core (single source of truth)

Everything else (abstract, report, PPT, paper) is derived from this file. Change here first.

## Title
**Registered topic:** Cloud-Based Incident and Issue Detectors Platform
**Suggested full title (for report/PPT/abstract):**
> **CloudSentry: A Cloud-Based Platform for Detecting Security Issues in Source Code and Dependencies and Managing Them as Incidents, with AI-Generated Explanations**

Short form: **CloudSentry — Cloud-Based Incident and Issue Detection Platform**

## Project area / domain / platform
- **Area:** Cloud Computing, DevSecOps, Software Security, Applied AI
- **Domain:** Application security (SAST + SCA) and incident management
- **Platform:** Web application, cloud deployed (AWS), GitHub integration
- **Tech stack:** Spring Boot (API/orchestration), PostgreSQL, Redis (job queue), Docker (scan workers), Semgrep (SAST), Trivy (SCA/IaC), Gitleaks (secrets, optional), Claude API (explanations), Next.js + Tailwind (dashboard), GitHub App + webhooks, AWS (EC2, RDS)

## One-line description
CloudSentry scans every push and pull request for security vulnerabilities in code and dependencies, explains each issue in plain English with a suggested fix, blocks risky pull requests, and tracks serious issues as incidents until they are fixed.

## Problem statement (formal)
Small development teams and student projects increasingly depend on open-source libraries and fast release cycles, but lack a dedicated security engineer. Existing scanners (SAST and SCA tools) report dense, expert-level output, run as separate tools with separate dashboards, and stop at detection — they do not tell a developer what to fix or track whether a serious issue was actually resolved. As a result, vulnerabilities stay unnoticed or unfixed. There is a need for a unified, cloud-based platform that detects issues in code and dependencies, explains them in actionable language, and manages critical findings as incidents through to resolution.

### Problem statement — short form (booklet asks for 10-20 words)
> "A cloud platform that detects code and dependency vulnerabilities, explains fixes using AI, and tracks critical issues as incidents until fixed." (19 words)

## Motivation
1. Supply-chain attacks and vulnerable dependencies are a leading enterprise risk; most modern code is largely third-party libraries.
2. Security tools exist but are built for specialists; students, startups and small teams ignore the output.
3. Detection without remediation guidance and follow-up leaves issues open; teams need a loop: detect → explain → fix → verify.
4. Recent LLMs can turn raw scanner findings into readable explanations and fixes, which research shows developers value.

## Objectives
1. To study existing literature and tools on SAST, SCA, AI-assisted vulnerability detection/repair, and incident management.
2. To design a unified pipeline that runs code scanning (SAST) and dependency scanning (SCA) on every push/pull request.
3. To normalize results from different tools into one schema, remove duplicates, and rank findings by severity.
4. To use a large language model to generate plain-English explanations and fix suggestions for each finding.
5. To implement CI/CD integration (pull request comments and a failing status check) that can gate a merge on critical findings.
6. To convert critical/high findings into trackable incidents with a lifecycle (open → acknowledged → resolved), auto-closure on re-scan, and time-to-fix metrics.
7. To provide a cloud-hosted dashboard showing findings, incidents and security trends over time.
8. To evaluate the platform on deliberately vulnerable applications and measure detection coverage, duplicate reduction, and usefulness of the AI explanations.

## Scope
**In scope (Semester I design + partial build; Semester II full build):**
- GitHub repositories (public and private through a GitHub App)
- Languages/ecosystems supported by Semgrep and Trivy: Java, JavaScript/TypeScript, Python (primary demo); npm, Maven, pip dependencies
- Scan on push, pull request, manual trigger, optional nightly schedule
- Findings normalization, deduplication (fingerprints), severity ranking
- AI explanations (Claude API) with caching
- PR comment + status check (build gating)
- Incident lifecycle, email alerts, MTTR metric
- Web dashboard with trends

**Out of scope:** writing our own detection engines; automatic merging of fixes; runtime/production monitoring of live servers (APM, logs); GitLab/Bitbucket; scanning of compiled binaries.

## Why the name "Incident" fits (clarification for the panel)
The registered topic says "Incident and Issue Detectors". CloudSentry detects **issues** (vulnerabilities, secrets, misconfigurations, code-quality problems) and converts the serious ones into **incidents** (tracked, assigned, time-measured, auto-closed). It catches problems *before* they become production incidents — proactive rather than reactive.

## Novelty / contribution (what we say is ours)
We do not claim new detection algorithms. The contribution is the integration layer:
1. One pipeline and one data model for code (SAST) and dependency (SCA) findings, with cross-tool deduplication.
2. An AI explanation layer that converts raw findings into context-aware explanations and fix suggestions, cached by finding fingerprint to control cost.
3. A closed-loop **incident lifecycle** tied to re-scans (auto-resolve when the finding disappears), producing time-to-fix metrics.
4. PR-level gating that flags only issues *introduced by the change*, not the repository's old backlog.
5. A small-team-friendly, self-hostable, low-cost design.

## Feature list (core = must work for demo, extra = Stage II polish)
### 1. Accounts and projects
- GitHub sign-in (core); GitHub App install and repo connect (core); per-repo settings: branches, blocking severity, ignored paths (core)
- Organizations, invites, roles Admin/Developer (extra)

### 2. Scanning engine
- Auto-scan on push and PR via webhook (core); "Scan now" (core); nightly scan (extra)
- SAST with Semgrep (core); SCA with Trivy (core); secrets with Gitleaks (extra); IaC/config scan with Trivy (extra)
- Docker-isolated workers via Redis queue (core); scan status and duration (core)

### 3. Normalization and ranking
- Unified finding schema (core); fingerprint-based deduplication (core); severity Critical/High/Medium/Low (core)
- New vs fixed vs open compared with previous scan (core)
- Risk-based sorting using fix availability and branch (extra); false-positive / accepted-risk marking (extra)

### 4. AI explanation layer
- Explanation: what, why dangerous, how to fix, code snippet (core)
- Library upgrade command with safe version (core); caching by fingerprint (core)
- Thumbs up/down feedback (extra; also research data); auto fix PR (extra)

### 5. Pull request bot
- PR summary comment (core); failing status check on new critical (core); only new findings (core); inline line comments (extra)

### 6. Incident management
- Auto-create incident for Critical/High on default branch (core); lifecycle Open → Acknowledged → Resolved (core)
- Auto-resolve on re-scan (core); timeline (core); MTTR per repo (core); email alert (core)
- Assign owner, SLA with overdue warning, Slack/Discord webhook, weekly digest (extra)

### 7. Dashboard
- Overview with severity counts, open incidents, security score (core); trend chart (core)
- Repo page with scan history and filters (core); finding detail with AI explanation (core); incidents board (core)
- Multi-repo view, PDF/CSV export, README badge (extra)

### 8. Cloud and deployment
- Backend on AWS EC2, PostgreSQL on RDS, Redis, frontend on Vercel/AWS, Docker Compose for local (core)
- CI pipeline deploying and self-scanning CloudSentry (extra)

## Keywords
Cloud computing; DevSecOps; static application security testing (SAST); software composition analysis (SCA); vulnerability management; incident management; large language models; CI/CD; GitHub; software supply chain security.

---

## ABSTRACT (ready to paste — ~290 words, Times New Roman 12, 1.5 spacing)

**Background.** Modern software depends heavily on open-source libraries and rapid release cycles, which increases exposure to security vulnerabilities and code-quality defects. Small teams and student projects usually lack a dedicated security engineer, so the output of existing scanners — dense identifiers and stack traces reported by separate tools — is often ignored, and serious issues remain unresolved.

**Aim.** This project presents CloudSentry, a cloud-based platform that detects security issues in source code and project dependencies, explains each issue in plain language with a suggested fix, and manages serious findings as incidents until they are resolved.

**Method.** A GitHub App triggers a scan on every push and pull request. A Spring Boot backend queues the job and runs Semgrep for static code analysis and Trivy for dependency analysis inside isolated Docker workers. Results are normalized into a single schema, de-duplicated using fingerprints, and ranked by severity. A large language model (Claude API) generates an explanation and a fix suggestion for every finding, cached to reduce cost. The platform comments on pull requests and fails the status check when a new critical issue is introduced. Critical and high findings on the main branch create incidents with a lifecycle of open, acknowledged and resolved; incidents close automatically when a later scan no longer reports the issue, enabling time-to-fix measurement. A Next.js dashboard presents findings, incidents and trends. The system is deployed on AWS.

**Expected results.** The platform will be evaluated on deliberately vulnerable applications (OWASP Juice Shop, WebGoat, DVWA) by comparing detections of each tool alone and combined, the number of duplicates removed, and developer-rated usefulness of AI explanations against raw scanner output.

**Conclusion.** By combining detection, explanation and incident follow-up in one inexpensive cloud platform, CloudSentry aims to make vulnerability management practical for teams without security specialists.

**Keywords:** Cloud computing, DevSecOps, SAST, SCA, incident management, large language models, CI/CD.

### Abstract objectives list (for the college Abstract format)
1. To study existing literature on SAST, SCA and AI-assisted vulnerability detection.
2. To collect vulnerable benchmark applications and datasets for evaluation.
3. To develop a unified scanning, normalization and incident pipeline.
4. To compare detection results of individual tools and the combined pipeline.
5. To suggest an effective workflow for small teams.
