# Deliverable 3 — Review PPT content (build in the department template)

> **Decks from one file:** Review I (scope) = slides 1–12 plus "Plan" and "Thank you". Review II / exam deck = all slides. Images are in `../images/` — insert them as full-slide pictures. Every slide has *On slide* (what is shown) and *Say* (speaker notes, ~30–45 s). Style: dark title/closing slides, light content slides, one idea per slide, ≤ 6 bullets, diagrams over text. Do not add numbers we have not measured. Verify vendor-comparison cells before presenting.

---

## Slide 1 — Title
**On slide:** Project Stage I — [Review I / Review II / Term-Work Presentation] · **CloudSentry** · Cloud-Based Incident and Issue Detectors Platform · *AI-assisted detection of code and dependency vulnerabilities, with incident tracking* · Team: Ajinkya Dhotre, Soham Kulkarni, Vedant Gunjal, Avadhut Noola — Group [ ] · Guide: Prof. [ ] · Dept. of IT, Sinhgad College of Engineering, Pune · 2026-27
**Say:** "Good morning. We are team Builders and our project is CloudSentry, registered as the Cloud-Based Incident and Issue Detectors Platform."

## Slide 2 — Introduction
**On slide:** CloudSentry scans code and dependencies on every push/PR · explains each issue in plain English with a suggested fix · blocks risky pull requests · turns Critical/High issues into incidents tracked until fixed. Three pillars: **Detect · Explain · Resolve**.
**Say:** "The 'issue' in our title is a vulnerability, leaked secret or misconfiguration. The 'incident' is a serious issue we track with an owner, a state and a time-to-resolve. We catch problems before they become production incidents."

## Slide 3 — Relevance in IT
**On slide:** Apps are mostly third-party code → supply-chain risk · DevSecOps: security inside CI/CD · AI-assisted security is an active research area · *86% of 965 audited codebases contained open-source vulnerabilities; 81% high/critical — Black Duck OSSRA 2025.*
**Say:** "Small teams rarely have a security engineer. The statistic is from an industry report, so we quote it as motivation only."

## Slide 4 — Motivation and need
**On slide:** 1 Output is expert-only (CWE codes, stack traces) · 2 Detection stops at "here is the issue" · 3 Code and dependency scanning are separate tools · 4 Nobody tracks whether serious issues were fixed · 5 Small teams: no security staff, little budget.
**Say:** "These five gaps came from our own projects and are supported by studies of adoption barriers."

## Slide 5 — Problem statement
**On slide:** "A cloud platform that detects code and dependency vulnerabilities, explains fixes using AI, and tracks critical issues as incidents until fixed." Users: small teams, student/open-source projects, solo developers.
**Say:** "This is the 19-word form required by the booklet; the full statement is in the report."

## Slide 6 — Existing solutions
**On slide:**

| | SonarQube | Snyk | GitHub Adv. Security | **CloudSentry** |
|---|---|---|---|---|
| SAST | ✓ | ✓ | ✓ | ✓ |
| SCA | Edition-dependent | ✓ | ✓ | ✓ |
| AI fix explanation | Limited | Paid tiers | Paid | ✓ built-in |
| Free/self-hostable for small teams | Partly | Limited | Public repos | ✓ goal |
| One model for code + deps | ✗ | Partly | Partly | ✓ |
| Incident lifecycle + MTTR | ✗ | ✗ | ✗ | ✓ |

**Say:** "Our differentiator is not better detection. It is making detection actionable and tracked for teams without security staff. We never claim to out-detect these tools."

## Slide 7 — Aim and objectives
**On slide:** Aim: detect, explain and track security issues in code and dependencies. 1 Study literature · 2 Unified SAST+SCA pipeline · 3 Normalize, de-duplicate, rank · 4 LLM explanations · 5 PR gating · 6 Incident lifecycle with auto-closure · 7 Cloud dashboard and trends · 8 Evaluate on vulnerable benchmark apps.

## Slide 8 — Scope and constraints
**On slide:** *In:* GitHub repos; Java/JS/Python; push/PR/manual/nightly scans; PR bot; incidents; dashboard; AWS deploy. *Out:* own detection engines; auto-merge; runtime monitoring; GitLab/Bitbucket. *Constraints:* engine coverage; AI fixes advisory; LLM cost.

## Slide 9 — Proposed architecture
**On slide:** `../images/fig01_b1_system_architecture_block.png`
**Say:** "GitHub sends a signed webhook to our Spring Boot API, which queues a job in Redis. Docker workers run Semgrep and Trivy. We normalize and fingerprint the results, store them in PostgreSQL, ask the LLM to explain new findings, comment on the PR and manage incidents. The dashboard reads the same data. We reuse proven engines; our contribution is orchestration, normalization, explanation and incident management."

## Slide 10 — Key features
**On slide:** Unified scanning · Severity ranking · AI fix suggestions · PR gating on new issues only · Incident lifecycle + MTTR · Dashboard with trends · (extra) multi-repo view, Slack alerts.

## Slide 11 — Literature review (1/2)
**On slide:** Li et al. 2023 — 7 SAST tools, 161 Java projects: only ~12.7% of real vulnerabilities detected → no single tool is enough · Wadhams et al. 2024 — 89 papers: usability and false positives hinder adoption · Rajapakse et al. 2022 — 52 studies: tooling friction is the main DevSecOps obstacle.

## Slide 12 — Literature review (2/2) and research gap
**On slide:** Steenhoek et al. 2025 — 17 developers: AI detect+explain+repair is promising but held back by false positives and fixes that do not apply · LLM false-positive filtering studies (2025–26) support an LLM second-opinion layer with guardrails · Microsoft incident study 2022 — incidents need a defined lifecycle. **Gap:** strong detection, weak remediation; SAST and SCA separate; no incident follow-up → CloudSentry.

*(Review I deck ends here — add slide 22 "Plan" and "Thank you / Questions".)*

---

## Slide 13 — Methodology / workflow
**On slide:** `../images/fig09_b10_activity_diagram_overall_flow.png`
**Say:** "Nine steps: event, queue, scan with Semgrep and Trivy in parallel, normalize and fingerprint, compare with the base, explain new findings from cache or LLM, gate the PR, open or close incidents, show on the dashboard."

## Slide 14 — Modules
**On slide:** `../images/fig14_module_decomposition.png` — M1 Auth/Repos · M2 GitHub integration · M3 Scan workers · M4 Normalization · M5 AI explanation · M6 Incidents/alerts · M7 Dashboard · M8 Deployment.

## Slide 15 — Requirements
**On slide:** *Functional:* connect repos, scan on events, normalize, explain, PR comment/status, incidents, dashboard (38 requirements, Core vs Extra). *Non-functional (targets):* typical scan ≤ 5 min, sandboxed workers, signed webhooks, encrypted tokens, secrets redacted before LLM, ≥ 5 concurrent scans.

## Slide 16 — Use case diagram
**On slide:** `../images/fig12_use_case_diagram.png`

## Slide 17 — Data flow
**On slide:** `../images/fig02_b2_dfd_level_0_context.png` and `../images/fig03_b3_dfd_level_1.png` (two pictures side by side; Level 2 in the report).

## Slide 18 — Data model
**On slide:** `../images/fig05_b5_er_diagram.png`. Findings keyed by fingerprint; incidents 1:1 with finding; explanations cached per fingerprint.

## Slide 19 — Sequence and lifecycle
**On slide:** `../images/fig07_b8_sequence_diagram_scan_on_pull_request.png` and `../images/fig10_b11_state_diagram_incident.png`.

## Slide 20 — Key algorithms
**On slide:** `../images/fig15_fingerprint_comparison.png` + bullets: fingerprint (rule + path + normalized snippet; CVE + package for SCA) · NEW/EXISTING/FIXED = set differences · severity mapping · incident auto-close/reopen · explanation caching and redaction.
**Say:** "The fingerprint ignores line numbers, so moving code does not create a 'new' finding."

## Slide 21 — Tools, technologies and implementation status
**On slide:** Stack: Spring Boot, PostgreSQL, Redis, Docker, Semgrep, Trivy, Claude API, Next.js, AWS, GitHub App. Status — **working in the early prototype (Python):** Semgrep scan, normalization, fingerprinting, comparison, incident lifecycle, score, PR comment. **Planned:** GitHub App, Spring Boot, Redis, Docker workers, Trivy/Gitleaks, PostgreSQL, live LLM, dashboard. Show `../images/ui01_dashboard_prototype.png` and `../images/ui02_pr_comment_commit2.png`.
**Say:** "The prototype runs on our own demo repository. The numbers there are not accuracy results."

## Slide 22 — Project plan and team
**On slide:** `../images/fig13_project_gantt.png`. Roles: Ajinkya — GitHub integration, scan pipeline, deployment; Soham — normalization, AI layer, paper; Vedant — incidents, backend API; Avadhut — dashboard, auth, survey.

## Slide 23 — Expected outcomes and evaluation plan
**On slide:** Working platform · evaluation on Juice Shop / WebGoat / DVWA · tool-alone vs combined detections · duplicates removed · LLM cost with/without cache · usefulness survey (1–5, 10–15 participants) · MTTR in the demo · research paper.

## Slide 24 — Demo flow
**On slide:** 1 Dashboard of demo repo → 2 PR with SQL injection and vulnerable library → 3 Bot comments, check fails → 4 Incident with explanation → 5 Push fix → 6 Auto-resolve, score and trend update. Screenshots: `ui02`, `ui03`.

## Slide 25 — Risks
**On slide:** false positives → gate on new only · wrong AI advice → advisory, user rating · LLM cost → cache · untrusted code → sandbox · team delays → weekly review.

## Slide 26 — Conclusion and future work
**On slide:** Detection is covered by good engines; actionable explanation and follow-up are the gap CloudSentry fills. Future: GitLab/Bitbucket, IDE plug-in, auto-fix PRs (human-approved), SBOM export.

## Slide 27 — References and Thank you / Questions
**On slide:** top 6 references in IEEE style; "Thank you. Questions?"

---

## Extra slides (insert where useful)
### E1 — Comparison and selection of tools
| Component | Options considered | Chosen | Why |
|---|---|---|---|
| SAST | Semgrep, SonarQube CE, CodeQL | Semgrep | Open source, many languages, JSON output, no build step |
| SCA / IaC / secrets | Trivy, OWASP Dependency-Check, Grype | Trivy | One tool for dependencies, IaC and secrets |
| Secrets (optional) | Gitleaks, TruffleHog | Gitleaks | Lightweight |
| Queue | Redis, RabbitMQ, SQS | Redis | Simple, in our stack |
| Database | PostgreSQL, MySQL, MongoDB | PostgreSQL | Relational + JSONB |
| Backend | Spring Boot, Express, FastAPI | Spring Boot | Team strength |
| Frontend | Next.js, React SPA | Next.js + Tailwind | Fast dashboard build |
| AI | Claude API, local LLM | Claude API (cached) | Quality; cost controlled |
*Qualitative comparison only.*

### E2 — Preferred technology
Frontend Next.js + Tailwind · Backend Spring Boot · Queue Redis · Workers Docker (Semgrep, Trivy, Gitleaks) · DB PostgreSQL · Integration GitHub App (webhooks, Checks API, PR comments) · AI Claude API · Deploy AWS EC2/RDS + Vercel · Tools Git, Postman, Docker, VS Code.

### E3 — Improvements, new features, future scope
- *Improvements:* incremental scans (changed files only), smarter dedup across renamed files, configurable severity rules, learning from false-positive marks.
- *New features:* GitLab/Bitbucket, Slack/Teams alerts, auto-fix PRs, SBOM export, compliance PDF, IDE plug-in.
- *Future scope:* runtime/cloud-posture scanning, organization roles and SSO, exploit-data-based prioritization, multi-tenant SaaS.

### E4 — Motivation (inspiration, motivation, uniqueness)
Inspiration: student and small-team projects push code with no security review. Motivation: one leaked key or old library can undo months of work; existing tools are noisy and hard to set up. Uniqueness: installs as a GitHub App with no pipeline edits; comments only on NEW issues; plain-language fixes; tracks serious issues until fixed.

### E5 — Deployment
`../images/fig11_b12_deployment_diagram.png`

---

## Speaker split (≈ 12–15 min)
- **Ajinkya:** 1–5, 9, 21 (title, intro, relevance, motivation, problem, architecture, status)
- **Soham:** 6, 11, 12, 20, 23 (comparison, literature, gap, algorithms, evaluation)
- **Vedant:** 7, 8, 10, 14, 16–19 (objectives, scope, features, modules, UML, DFD, ER, sequence)
- **Avadhut:** 13, 15, 22, 24–27 (methodology, requirements, plan, demo, risks, conclusion)
Everyone must be able to answer on any slide — rehearse one full walk-through together.

## Presenting tips
- Say "we reuse proven engines; our work is the integration, explanation and incident layer."
- Never claim to out-detect SonarQube or Snyk; never quote accuracy numbers we have not measured.
- If asked "the title says incident": slide 2 and the incident state diagram.
- If asked "is it built?": slide 21 — early prototype works; full platform is Semester II.
