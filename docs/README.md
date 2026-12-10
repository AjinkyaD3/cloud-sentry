# Documentation index

## `stage1/`: college deliverables (content only; paste into the official format when due)
| File | Goes into | When |
|---|---|---|
| `00_Checklist_and_Requirements.md` | Syllabus + booklet requirements, submission checklist, questions for guide | Read first |
| `01_Approval_Letter.md` | Project Approval Letter (.docx from college) | Now (group no. after 11 Dec) |
| `02_Abstract_Page.md` | Project Abstract (.docx) + booklet abstract page | After guide confirmed |
| `03_PPT_Content.md` | Review PPT in the department template | Review I wk 6 / Review II wk 10 |
| `CloudSentry_Stage1_Log_Book.docx/.pdf` | **Project Log Book (cover, 19 weekly sheets, review remarks diary)**, first draft by Vedant; fill group no., guide, roll numbers; get guide signatures weekly | Weekly; guide verifies wk 11 |
| `CloudSentry_Stage1_Approval_Letter.docx/.pdf` | Filled project approval letter on the college template (HoD Dr. S. R. Ganorkar); fill group no., get guide signature | Submit to coordinator |
| `CloudSentry_Stage1_Abstract.docx/.pdf` | Project abstract on the college template (clean, one page); fill group no. and guide | After guide confirmed |
| `CloudSentry_Stage1_Project_Booklet.docx/.pdf` | **College project booklet filled in** (title, undertaking, group details, abstract, review headers); reviewers fill the check lists and evaluation sheets | Bring to every review |
| `CloudSentry_Stage1_Project_Diary.docx/.pdf` | Project diary, one page per guide meeting, discussion topics pre-filled from the log book; guide adds remark and signature | Every guide meeting |
| `CloudSentry_Stage1_Report_Cover_Certificate_Ack.docx/.pdf` | Cover, certificate and acknowledgement on the college sample layout, group 3; guide name highlighted in yellow until confirmed | Fill guide, then merge into report |
| `CloudSentry_Stage1_Survey_Paper.pdf` | Survey research paper, IEEE style, 12 references (Vedant); fix reference [12] (Dependabot paper is MSR 2021, pp. 254-265) | Semester I |
| `04_Log_Book.md` | Project Log Book (.docx) + cover | Weekly; guide verifies wk 11 |
| `05_Research_Paper.md` | Paper 1 (journal template) | Semester I |
| `CloudSentry_Stage1_Project_Report.docx/.pdf` | **Final formatted Stage I report (SCOE format, SPPU Stage I chapter order, 59 pages, page border)**, fill guide name, seat numbers; confirm HOD and Principal names | Week 12 |
| `CloudSentry_Stage1_Review.pptx` | **Review PPT (28 slides + 5 extra slides, speaker notes included)** | Review I / II |
| `06_Project_Report.md` | Preliminary report (department format), Ch. 1–7, SRS, design, diagrams | Week 12 |
| `07_Booklet_Content.md` | Project Booklet pages | As pages come due |
| `08_Viva_QA.md` | Revision for reviews and external exam | Before reviews |

Rule: copy the content into the right file and format, change only names/dates. **Never invent log entries or results.** Items marked `[verify]` or `[year]` must be checked first.

## `design/`: engineering
`PROJECT_CORE.md` (title, problem, objectives, scope, features, abstract) · `SRS_AND_DESIGN.md` (SRS, Mermaid diagrams, schema, algorithms, API, test cases) · `BUILD_SPEC.md` (team split, plan, task order, Claude Code/Codex prompts).

## `reference/`
`AgroMate_Benchmark_and_Gap_Fill.md` (what the previous batch submitted, our gap-fill) · `Extended_Literature_and_Samples.md` (verified papers, Semgrep/Trivy samples, prompts, templates, wireframes, extra test cases).

## `diagrams/` and `images/`
`diagrams/` holds the diagram sources (Mermaid `.mmd`, Graphviz `.dot`); `images/` holds the rendered PNGs used by the report, paper and PPT (figures `fig01`–`fig16`, prototype screenshots `ui01`–`ui03`).
Re-render: `mmdc -i docs/diagrams/<name>.mmd -o docs/images/<name>.png -s 2` (Mermaid CLI) and `dot -Tpng docs/diagrams/fig12_use_case_diagram.dot -o docs/images/fig12_use_case_diagram.png` (Graphviz).
