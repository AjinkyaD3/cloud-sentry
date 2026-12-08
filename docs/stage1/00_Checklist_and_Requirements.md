# CloudSentry — Stage I Content Pack (BE IT, SCOE Pune, 2026-27)

Keep-ready content for every Stage I deliverable. Copy any section into the college Word format (booklet, abstract, report, log book, PPT) when needed.

**Project (registered topic):** Cloud-Based Incident and Issue Detectors Platform
**Product name:** CloudSentry
**Team ("Builders"):** Ajinkya Dhotre, Soham Kulkarni, Vedant Gunjal, Avadhut Noola
**Department / College:** Information Technology, Sinhgad College of Engineering, Pune (SPPU, B.E. 2019 Course)
**Course:** 414460 / 414448 Project Phase I (Semester VII) — Term Work 50 marks

---

## Files in this pack

| # | File | What it is | Used for |
|---|------|-----------|----------|
| 00 | `00_README_and_Checklist.md` | This index, submission checklist, open items | Planning |
| 01 | `01_Project_Core.md` | Title, one-line statement, problem statement, abstract, objectives, scope, keywords, novelty, feature list | Abstract page, Review I, report ch.1/3, paper |
| 02 | `02_Report_Chapters.md` | Full draft text of the preliminary report | Preliminary project report |
| 03 | `03_SRS_and_Design.md` | Requirements, use cases, DB schema, APIs, DFDs, UML (Mermaid code), algorithms, test plan | Report ch.4-5, Review II |
| 04 | `04_PPT_Slides.md` | Slide-by-slide content (corrected), speaker split | Review PPT / exam PPT |
| 05 | `05_Log_Book.md` | Weekly log entries (past from real events, future planned) + cover details | Project Log Book |
| 06 | `06_Paper_Draft.md` | Semester I paper (literature survey + design) skeleton with text | Journal / conference paper |
| 07 | `07_Viva_QA.md` | Likely questions with answers | Review / oral exam prep |
| 08 | `08_Plan_and_Build_Spec.md` | Gantt/plan, task split, build order, spec for Claude Code/Codex | Project plan, coding |
| 09 | `09_Booklet_Fill_Content.md` | Ready text for Booklet pages (group, abstract, planning sheets, review deliverables, competition/paper pages) | Project Booklet |
| 10 | `10_Extended_Detail.md` | Verified extended literature survey, sample Semgrep/Trivy JSON + mapping, GitHub checks details, AI prompt/guardrails, PR/email templates, UI wireframes, extra test cases, metrics, effort estimate | Report Ch. 2/4/6, Review II |
| 11 | `11_AgroMate_Benchmark_and_Gap_Fill.md` | What the previous batch's paper/PPT/report contain, side-by-side readiness check, extra slides, warnings, final checklist | Reviews, submission |

---

## What the syllabus + college booklet require (Stage I)

**Syllabus (SPPU 2019 course, Project Stage I, 2 credits, TW 50):**
- Two reviews in Semester I by a review committee (guide is a default member); 10-15 min presentation + discussion each.
- Review 1 (Synopsis): precise problem statement from literature survey + feasibility; motivation, objectives, scope; hardware/software/tools; cost and effort; system overview and expected outcomes; initial architecture and DFD.
- Review 2 (Requirement and Design Specification): user and system requirements; functional and non-functional; SRS; UML/ER; detailed architecture/algorithms/design models; detailed DFDs; at least 30-40% coding documentation with 3-4 working modules; planned tests; project plan.
- Projects should have at least 4-5 major functionalities.
- Two papers (one per semester), at least one UGC-CARE; Semester I paper = literature survey + detailed design. Plagiarism check of both papers and the report.
- Marks (50): originality 5, problem understanding 5, literature survey with gaps 5, design and analysis 20, results 5, presentation 5, report + paper 5.

**College booklet (SCOE IT):**
- Review I (week 6, 25 marks): scope; deliverables = problem statement/title, purpose-scope-objectives, abstract, introduction (architecture + high-level design), literature survey, references, Project Plan 1.0.
- Review II (week 10, 25 marks): design; deliverables = problem statement, abstract, introduction, literature survey (comparison with existing), methodology, design/algorithms, module split-up, proposed system, software tools, proposed outcomes, partial report, Project Plan 2.0.
- Week 11: guide verifies log book. Week 12: submit Final Preliminary Project Report. Then external term-work evaluation (after theory exams).
- External exam sheet (50): originality+objectives 5, analysis+design 20, presentation 5, answers to questions 10, content quality of partial report 10.
- Soft copies (Abstract, Report, Publications) in PDF; two hard copies of the report; booklet and log book brought to every review and exam.

> Where the syllabus and booklet differ, meet the stricter one (syllabus), and use the booklet for formats. Confirm on 11 Dec with the coordinator.

---

## Submission checklist

### A. Paperwork (quick)
- [ ] Project Booklet: Undertaking signed by all 4 (`09`)
- [ ] Booklet: Group Details (roll no., mobile, email, TE result) (`09`)
- [ ] Booklet: Abstract page (`01` has the text, `09` has the layout)
- [ ] Booklet: Monthly Planning Sheet Sem I (`09`)
- [ ] Log Book: cover page filled (group no., guide, 4 names/roll nos.) (`05`)
- [ ] Log Book: weekly sheets from Week 1 to present, each signed by guide (`05`)
- [ ] Project Topic Approval Letter / Abstract form — likely done at topic selection; confirm and keep a copy

### B. Reviews
- [ ] Review I presentation (scope) — PPT slides 1-11 in `04`
- [ ] Review II presentation (design) — add slides 12-20 in `04`
- [ ] Remarks of committee recorded in the project diary/log book

### C. Main deliverables
- [ ] Preliminary Project Report (draft in `02`, diagrams in `03`) — printed x2 + PDF
- [ ] Plagiarism report for the report (open-source tool, e.g. Plagiarism Checker X / Quetext free / Duplichecker — confirm the one the department accepts)
- [ ] PPT final
- [ ] Working demo: 3-4 modules (spec in `08`)
- [ ] Paper 1 (draft in `06`) submitted; keep the submission acknowledgement

### D. Things to ask on 11 Dec (9:00 am, IT Seminar Hall)
1. Group number and guide allotment — who is our guide?
2. Are Review I and Review II still happening, and when? Exam date?
3. Is the Semester I paper compulsory, and which journals/conferences count?
4. Which plagiarism tool and what similarity limit?
5. Is the Topic Approval Letter / Abstract already on file for our group?
6. Report format: LaTeX or Word, font and margins, number of hard copies.

---

## Open items / things to verify before submitting (do not skip)

1. **Literature review citations** (Shimmi 2025, Li 2023, Shiri Harzevili 2024, Wadhams 2024, Steenhoek 2025): open each paper, confirm title, venue, year and what it actually claims. Fix the summaries if they differ. A panel can ask about any of them.
2. **Statistics:** The old "84%" figure was from an older OSSRA edition and is **replaced**: use "86% of audited codebases contained open-source vulnerabilities, 81% had high- or critical-risk ones" — Black Duck OSSRA 2025 (965 codebases). Always write the edition year next to it. "91% of recent studies use AI" is from the Shimmi review. The earlier "3-4 weeks unpatched in small teams" claim has no source: **remove it**.
3. **Comparison table:** GitHub (Copilot Autofix), Snyk (DeepCode AI Fix) and SonarQube (AI CodeFix) now have AI fix features, so do not mark them "no". The honest differentiators are in `02` and `04`.
4. **Title:** use the registered title with CloudSentry as the product name.
5. **Names, roll numbers, guide name, group number** are placeholders `[...]` everywhere — fill on 11 Dec.
6. **Log book:** only past entries that really happened are pre-filled (taken from the group chat). Do not backfill weeks where nothing happened; write what was actually done.
