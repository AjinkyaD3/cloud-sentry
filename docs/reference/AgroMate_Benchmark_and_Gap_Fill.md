# 11 — AgroMate Benchmark (previous batch) and Gap-Fill for CloudSentry

> Source: the three files Samruddhi forwarded on 8 Dec 2026 — the IJSREM paper (Oct 2025), the 25-slide final PPT, and the 46-page final report. Used only as a **format and depth benchmark**. Do not copy wording.

## 1. What each AgroMate file actually is
| File | What it is | Size/shape |
|---|---|---|
| Paper | IJSREM Vol 9 Issue 10, Oct 2025 (SJIF 8.586). Title, abstract, 11 keywords, Introduction, Literature Survey (4 papers), Overview, Methodology (sections A–M), block diagram + design-flow figure. Design only, no results. | ~3,200 words, 4 pages |
| PPT | 25 slides, department-branded: Title+roll numbers → Motivation → Problem Statement → Aim/Objectives → Introduction → Literature table → Scope (in / not in / limits) → FR → NFR → Technology → Module design → Architecture → Block diagram → DFD 0/1/2 → Class, Sequence, Use Case, Activity → Algorithm comparison (2 slides) → Improvements + Future scope → References → Conclusion | 25 slides |
| Report | Final (Stage II) report, 46 pages: title page, certificate, acknowledgement, list of figures, contents, abstract, Ch.1 Intro, Ch.2 Lit review (4-row table), Ch.3 Aim/Objectives, Ch.4 Methodology (problem statement, 3-tier architecture, tech stack, Agile), Ch.5 Requirements (software + hardware), Ch.6 Design (DFD 0–2, use case, activity, sequence, class), Ch.7 Results and Evaluation, Ch.8 Conclusion, References (12), publication certificates as appendix | ~6,200 words + 11 diagrams + screenshots |

**Key takeaway:** their *Stage I* material is exactly the PPT + paper (design only). The 46-page report is the *Stage II* final. Our Stage I report needs Ch.1–6 + conclusion + references, and **no Results chapter yet**. This matches Samruddhi's message: everything except project output.

## 2. Side-by-side: do we have everything?
| AgroMate has | CloudSentry pack | Status |
|---|---|---|
| Title page, certificate, acknowledgement | 02 front matter | ✅ (fill names, roll nos, guide) |
| List of figures | 02 + 03 (11 diagrams) | ✅ add page numbers in Word |
| Abstract | 01 | ✅ |
| Intro, background, relevance, aim/goal | 02 Ch.1 | ✅ |
| Literature review table (Seed idea / Drawbacks) | 02 + 10 (14 papers) | ✅ stronger (they have 4) |
| Aim and objectives | 01, 02 | ✅ |
| Problem statement | 01 | ✅ |
| Scope: includes / does not include / limits | 01 Scope | ✅ use their 3-box layout on the slide |
| Functional / non-functional requirements | 03 (38 FR, 10 NFR) | ✅ show 8 FR + 5 NFR on the slide |
| Technology stack | 08 + 03 | ✅ (see 3.2 below) |
| Software + hardware requirements | 03 | ✅ |
| Methodology (Agile) | 02 Ch.4 + 08 | ✅ |
| DFD 0/1/2 | 03 | ✅ |
| Use case, activity, sequence, class | 03 | ✅ plus ER, state, deployment |
| Algorithm comparison tables | 02 tool comparison | ⚠ make it a slide (see 3.1) |
| Improvements + future scope slide | 04 slide 25 (brief) | ⚠ expand (see 3.3) |
| Paper (IJSREM-style) | 06 | ⚠ shorten to their format (see 4) |
| Publication certificates (appendix) | — | ⏳ after paper is published |
| Results chapter | — | ⏳ Stage II (not needed now) |
| Plagiarism report | checklist | ⏳ run before submission |
| Log book, booklet content | 05, 09 | ✅ |

## 3. Gap-fill content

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

## 4. Paper: match their format
Their paper is short (≈4 pages, IJSREM template) with: Title → Authors/affiliation → Abstract → Keywords → 1 Introduction → 2 Literature Survey → 3 Overview → 4 Methodology (lettered sub-sections) → figures. Our `06_Paper_Draft.md` outline already covers this; trim to the same sections and add: block diagram, design-flow figure, and a literature table. IJSREM style: abstract ~150 words, 8–11 keywords, references in IEEE order. **Check with your guide which journal is UGC-CARE** before submitting; IJSREM is the one the AgroMate team used, and its indexing status should be confirmed, not assumed.

## 5. Warnings from reading their files (avoid these in ours)
1. **Inconsistency between documents.** Their abstract lists "optimized irrigation suggestions and a digital mandi" while the paper/PPT list "market price analysis and digital logbook". The PPT says the system has *no cloud services*, while the report lists *Azure Container Apps*. The PPT names Prof. A. S. Shinde as guide; the report names Prof. M. S. Bhosale. → Keep one module list, one tech list and one guide name across PPT, report, paper and booklet.
2. **Suspicious references.** Their report's references [1]–[12] have generic titles, volumes and page ranges that look unverifiable (e.g., an agriculture "IEEE Transactions" volume 53). Examiners may check. → Every one of our references must have a DOI or arXiv ID that you opened yourself. File 10 already lists IDs for the verified ones.
3. **Thin literature.** Their 4 papers are all IoT-farming surveys unrelated to their ML claims. Ours (14) directly support the design.
4. **Overclaiming.** Their paper says "pilot tests show improved accuracy" with no data. → Say "planned evaluation" until we have measurements.
5. **Scope contradiction:** PPT says "no mobile app or cloud-based services" but the future scope says "move to cloud-based backend". → Our scope already states AWS + Vercel in-scope.

## 6. Final Stage I readiness checklist (what to have by review/submission)
**Documents**
- [x] Abstract, problem statement, objectives, scope — file 01
- [x] Report Ch.1–7 text, SRS, design, diagrams, test cases — files 02, 03, 10
- [x] PPT content (26 slides) + the 3 extra slides above — files 04, 11
- [x] Log book + booklet text — files 05, 09
- [x] Viva Q&A — file 07
- [x] Paper draft — file 06 (trim per section 4)
- [ ] Fill real values: names, roll numbers, group number (after 11 Dec 9:00 am), guide, HOD, dates
- [ ] Render the Mermaid diagrams to images and number them (Fig. 1…11)
- [ ] Build the PPT file from file 04 (and put in the department template)
- [ ] Build the Word report from files 02/03/10 using the department report format
- [ ] Run plagiarism check on report and paper
- [ ] Open and verify every reference DOI
**Engineering (so the Review II demo is not empty)**
- [ ] Demo repo with seeded vulnerabilities
- [ ] Working webhook → scan → normalized findings → stored (3–4 modules for Review II)
- [ ] Screenshots for the report/PPT
