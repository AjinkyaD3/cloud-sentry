# Deliverable 3 — Review PPT content (build in the department template)
> Review I = slides 1–12 (scope). Review II = all slides. Use file 11 section 3 extra slides (tools comparison, technology, improvements/future scope, motivation).


Two decks from one file:
- **Review I deck (scope):** slides 1-12 (≈ 10-12 min)
- **Review II / Exam deck (design):** slides 1-22 (≈ 15 min; trim literature if short on time)

Style: dark title/closing slides, light content slides, one idea per slide, ≤ 6 bullets, diagrams over text. 4 speakers (split at the end).

---

## Slide 1 — Title
**Project Stage I — [Review I / Review II / Term Work Presentation]**
**CloudSentry**
Cloud-Based Incident and Issue Detection Platform
*(AI-assisted detection of code and dependency vulnerabilities, with incident tracking)*
Team: Ajinkya Dhotre · Soham Kulkarni · Vedant Gunjal · Avadhut Noola — Group [__]
Guide: Prof. [______] · Department of Information Technology, Sinhgad College of Engineering, Pune · 2026-27
> *Fix from old deck: registered title now on the slide; guide name filled.*

## Slide 2 — Introduction
- CloudSentry scans source code and dependencies on every push/PR
- Explains each issue in plain English with a suggested fix
- Blocks risky pull requests
- Turns Critical/High issues into **incidents** tracked until fixed
- Proactive: catches problems *before* they become production incidents
Three pillars: **Detect · Explain · Resolve**

## Slide 3 — Relevance in IT
- Modern apps are mostly third-party code → supply-chain risk
- DevSecOps: security inside CI/CD, not after release
- AI-assisted security is an active research and industry area (2023-2026)
- Stats (only with a source on the slide): [86% of audited codebases contain open-source vulnerabilities; 81% high/critical — Black Duck OSSRA 2025, 965 codebases]; [most recent vulnerability-detection studies use AI methods — Shimmi et al., 2025]
> *Removed: the unsourced "3-4 weeks unpatched in small teams" claim.*

## Slide 4 — Motivation and Need for the Study (gaps)
1. Output is expert-only (CWE codes, stack traces)
2. Detection stops at "here is the issue" — no fix guidance
3. Code scanning and dependency scanning are separate tools/dashboards
4. Nobody tracks whether serious issues were actually fixed
5. Small teams have no security engineer and little budget

## Slide 5 — Problem statement
> "A cloud platform that detects code and dependency vulnerabilities, explains fixes using AI, and tracks critical issues as incidents until fixed." (19 words)
Who it's for: small dev teams, student/open-source projects, solo developers

## Slide 6 — Existing solutions and comparison (corrected)
| | SonarQube | Snyk | GitHub Adv. Security | **CloudSentry** |
|---|---|---|---|---|
| Code scan (SAST) | ✓ | ✓ | ✓ | ✓ |
| Dependency scan (SCA) | Edition-dependent | ✓ | ✓ | ✓ |
| AI fix explanation | Paid/limited | Paid tiers | Paid | ✓ built-in |
| Free & self-hostable for small teams | Partly | Limited | Public repos only | ✓ |
| One unified model for code + deps | ✗ | Partly | Partly | ✓ |
| Incident lifecycle + MTTR | ✗ | ✗ | ✗ | ✓ |
Footer: *Our differentiator is not detection — it is making detection actionable and tracked, for teams without security staff.*
> *Fix: no longer claims others have no AI fixes. Verify the cells against vendor docs before presenting.*

## Slide 7 — Aim and objectives
Aim: a cloud platform that detects, explains and tracks security issues in code and dependencies.
1. Unify SAST + SCA in one pipeline  2. Normalize, de-duplicate, rank  3. LLM explanations and fixes  4. PR gating via CI/CD  5. Incident lifecycle with auto-closure  6. Dashboard and trends  7. Evaluate on vulnerable benchmark apps  8. Study literature

## Slide 8 — Scope and constraints
In: GitHub repos; Java/JS/Python; push/PR/manual/nightly scans; PR bot; incidents; dashboard; AWS deploy
Out: our own detection engines; auto-merging; runtime monitoring; GitLab/Bitbucket
Constraints: depends on Semgrep/Trivy coverage; AI fixes are advisory; LLM cost

## Slide 9 — Proposed system architecture (diagram)
GitHub → Webhook → Spring Boot API → Redis queue → Docker workers (Semgrep + Trivy) → Normalizer/Dedup → PostgreSQL → AI service → Incident engine → PR bot / Dashboard
(Insert diagram B1 from `03`.)
Takeaway: *Proven engines; our contribution is orchestration, normalization, explanation and incident management.*

## Slide 10 — Key features (6 + 2)
Unified scanning · Severity ranking · AI fix suggestions · PR gating (new issues only) · Incident lifecycle + MTTR · Security dashboard with trends · (extra) multi-repo view · Slack alerts

## Slide 11 — Literature review (1/2)
- **Shimmi et al. 2025** — SLR of AI vulnerability detection; weak generalization to real code
- **Li et al. 2023** — 7 SAST tools on 161 Java projects: only ~12.7% of real-world vulns detected → no single tool is enough
- **Shiri Harzevili et al. 2025** — survey of ML-based vulnerability detection (background)

## Slide 12 — Literature review (2/2) and research gap
- **Wadhams et al. 2024** — review of 89 papers: usability problems and false positives hinder SAST adoption
- **Steenhoek et al. 2025** — 17-developer study: AI detect+explain+repair is promising but held back by false positives and inapplicable fixes
- **Gap:** strong detection, weak remediation; SAST and SCA treated separately; no incident follow-up → CloudSentry

*(End of Review I deck here — add "Project Plan 1.0" slide (see slide 22) and "Thank you / Questions".)*

---

## Slide 13 — Methodology (workflow)
1 Event (push/PR) → 2 Queue → 3 Scan (Semgrep ∥ Trivy) → 4 Normalize + fingerprint → 5 Compare with base (new/fixed) → 6 Explain (cached) → 7 Gate PR → 8 Incidents → 9 Dashboard
(Insert activity diagram B10.)

## Slide 14 — Modules split-up
M1 Auth/Repos · M2 GitHub integration · M3 Scan orchestration/workers · M4 Normalization/Dedup · M5 AI explanation · M6 Incident engine/alerts · M7 Dashboard · M8 Deployment

## Slide 15 — Requirements (functional + non-functional highlights)
Functional: connect repos, scan on events, normalize, explain, PR comment/status, incidents, dashboard
Non-functional: scan ≤ 5 min typical, sandboxed workers, signed webhooks, encrypted tokens, secrets redacted before LLM, ≥ 5 concurrent scans

## Slide 16 — Use case diagram
(Insert UC diagram: Developer, Admin, GitHub, Scheduler, AI Service — UC-1 … UC-12.)

## Slide 17 — Data flow (DFD 0 and 1)
(Insert B2 and B3.)

## Slide 18 — Data model (ER) and key tables
(Insert B5.) Findings keyed by fingerprint; incidents 1:1 with finding; explanations cached per fingerprint.

## Slide 19 — Sequence: scan on PR, and incident lifecycle
(Insert B8 and B11.)

## Slide 20 — Key algorithms
Fingerprint (rule + path + normalized snippet; CVE + package for SCA) · New/Existing/Fixed comparison · Severity mapping · Incident auto-close/reopen · Explanation caching and secret redaction

## Slide 21 — Tools and technologies + implementation status
Stack: Spring Boot, PostgreSQL, Redis, Docker, Semgrep, Trivy, Claude API, Next.js, AWS, GitHub App
Status: [✓ webhook receiver] [✓ scan worker Semgrep+Trivy] [✓ normalizer + DB] [… AI explanation] [… dashboard list] *(tick only what really works; show a screenshot)*

## Slide 22 — Project plan (Gantt) and team
(Insert Gantt from `08`.) Roles: Ajinkya — scan pipeline + GitHub integration; Soham — AI layer + paper; Vedant — dashboard + diagrams; Avadhut — PR bot, incidents, AWS + survey.

## Slide 23 — Expected outcomes and evaluation plan
Outcomes: working platform; evaluation on Juice Shop / WebGoat / DVWA; coverage and duplicate-reduction numbers; usefulness survey (1-5); MTTR demonstration; paper.

## Slide 24 — Demo (if working) / Demo flow
1 Dashboard with demo repo → 2 Open PR with SQL injection + vulnerable library → 3 Bot comments, check fails → 4 Incident appears with AI explanation → 5 Push fix → 6 Auto-resolve, trend chart updates.

## Slide 25 — Conclusion and future work
Conclusion: detection is solved by good engines; actionable explanation and follow-up are the gap CloudSentry fills.
Future: more languages/Git hosts, auto-fix PRs, runtime incident sources, SBOM export.

## Slide 26 — References + Thank you / Questions

---

## Speaker split (4 people, ≈ 12-15 min total)
- **Speaker 1 (Ajinkya):** slides 1-5 (title, intro, relevance, motivation, problem) + slide 9 architecture overview
- **Speaker 2 (Soham):** slides 6, 11, 12 (comparison, literature, gap), 23 (evaluation)
- **Speaker 3 (Vedant):** slides 7, 8, 10, 14, 16-18 (objectives, scope, features, modules, UML, DFD, ER)
- **Speaker 4 (Avadhut):** slides 13, 15, 19-22, 24-26 (methodology, requirements, sequences, algorithms, status, plan, demo, conclusion)
Each person must be able to answer questions on **any** slide — do one full walk-through together before the review.

## Presenting tips
- Say "we reuse proven engines (Semgrep, Trivy); our work is the integration, explanation and incident layer" — it is honest and defensible.
- Never claim to out-detect SonarQube/Snyk.
- If a panelist says "the title says incident" → slide 2 + the incident lifecycle (state diagram).

---
## Extra slides from AgroMate benchmark
### 3.1 Slide: "Comparison and Selection of Tools" (matches their slides 21–22)
| Component | Options considered | Chosen | Why |
|---|---|---|---|
| SAST engine | Semgrep, SonarQube CE, CodeQL | Semgrep | Open source, many languages, JSON output, no build step |
| SCA / IaC / secrets | Trivy, OWASP Dependency-Check, Grype | Trivy | One tool for dependencies, IaC and secrets; fast |
| Secret scanning (optional) | Gitleaks, TruffleHog | Gitleaks | Lightweight, simple rules |
| Queue | Redis, RabbitMQ, SQS | Redis | Simple, already in our stack |
| Database | PostgreSQL, MySQL, MongoDB | PostgreSQL | Relational model fits findings/incidents; JSONB for raw data |
| Backend | Spring Boot, Node/Express, FastAPI | Spring Boot | Team strength; strong typing for webhooks |
| Frontend | Next.js, React SPA | Next.js + Tailwind | Fast to build dashboard |
| AI layer | Claude API, open-source local LLM | Claude API (optional, cached) | Quality explanations; cost controlled by caching |
> Qualitative comparison only. Do not add accuracy numbers we have not measured.

### 3.2 Slide: "Preferred Technology" (their slide 10 format)
Frontend: Next.js + Tailwind CSS · Backend: Spring Boot (Java) · Queue: Redis · Workers: Docker containers running Semgrep, Trivy, Gitleaks · Database: PostgreSQL · Integration: GitHub App (webhooks, Checks API, PR comments) · AI: Claude API · Deployment: AWS (EC2, RDS) + Vercel · Tools: Git/GitHub, Postman, Docker, VS Code.

### 3.3 Slide: "Improvements, New Features, Future Scope"
- **Improvements:** faster incremental scans (changed files only), smarter dedup across renamed files, configurable severity rules, better false-positive learning from user marks.
- **New features:** GitLab/Bitbucket support, Slack/Teams alerts, auto-fix pull requests (human-approved), SBOM export, compliance report PDF, IDE plugin.
- **Future scope:** runtime/cloud-posture scanning, team and organisation roles, SSO, fix-priority scoring using exploit data, multi-tenant SaaS.

### 3.4 Slide: "Motivation" (their slide 2 pattern: inspiration, motivation, uniqueness)
- Inspiration: student projects and small teams push code to GitHub with no security review.
- Motivation: one leaked key or old vulnerable library can undo months of work; existing tools are noisy and hard to set up.
- Uniqueness: installs as a GitHub App with no pipeline edits; comments only on NEW issues; explains the fix in plain language; tracks serious issues as incidents until fixed.

