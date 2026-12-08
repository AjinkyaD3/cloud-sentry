# Deliverable 5 — Research Paper 1 (Semester I: literature survey + design)
> Keep to the short IJSREM-style format: Title, Authors, Abstract (~150 words), Keywords, 1 Introduction, 2 Literature Survey, 3 Overview, 4 Methodology, figures, References. Ask guide which journal is UGC-CARE.


Syllabus: Semester I paper = literature survey and detailed design; at least one of the two papers in a UGC-CARE journal; check plagiarism of the paper and report. Semester II paper = methodology, results, analysis, conclusion (reuse this paper's structure and add results).

**How to publish:** Pick the venue **with the guide**. Check that the journal is in the current UGC-CARE list (or choose a college/IEEE-sponsored conference if the guide accepts it). Avoid unknown pay-to-publish journals with instant acceptance — panels and later employers notice. Typical format: IEEE two-column template, 6-8 pages, 150-250 word abstract, 4-6 keywords, IEEE references.

**Authors:** Ajinkya Dhotre, Soham Kulkarni, Vedant Gunjal, Avadhut Noola, Prof. [Guide]. Affiliation: Dept. of IT, Sinhgad College of Engineering, Pune, India.

---

## Title
**CloudSentry: A Unified Cloud-Based Framework for Vulnerability Detection, AI-Assisted Remediation Guidance and Incident Tracking in Software Repositories**

## Abstract (≈ 200 words)
Software projects increasingly rely on third-party libraries and continuous delivery, which expands exposure to vulnerabilities. Static analysis (SAST) and software composition analysis (SCA) tools are widely available, but their output is often hard to act on, split across separate tools, and not tracked to resolution, especially in small teams without security specialists. This paper surveys recent work on AI-based vulnerability detection, SAST tool evaluation, adoption barriers and AI-assisted repair, and identifies a gap between strong detection and weak remediation and follow-up. We then present the design of CloudSentry, a cloud-based platform that orchestrates open-source engines (Semgrep and Trivy) on repository events, normalizes and de-duplicates findings with stable fingerprints, generates plain-language explanations and fix suggestions using a large language model with caching and secret redaction, gates pull requests on newly introduced findings, and manages Critical and High findings as incidents with automatic closure and time-to-resolve measurement. We describe the architecture, data model and algorithms, and outline an evaluation on deliberately vulnerable applications. The design targets practical, low-cost vulnerability management for small development teams.

**Keywords:** SAST, SCA, DevSecOps, incident management, large language models, vulnerability remediation.

## I. Introduction
(3 paragraphs) 1) Dependency-heavy software and supply-chain risk, DevSecOps shift-left. 2) Tools exist but adoption barriers: output, fragmentation, no follow-up. 3) Contributions: (i) survey and gap analysis; (ii) unified multi-engine architecture with fingerprint-based deduplication; (iii) AI explanation layer with caching/redaction; (iv) incident lifecycle with auto-closure; (v) evaluation design. Paper organization.

## II. Related Work (literature survey)
A. **AI-based vulnerability detection** — Shimmi et al. [1]; Shiri Harzevili et al. [3]. Background on ML-based detection.
B. **Evaluation of SAST tools** — Li et al. [2]. Only ~12.7% of real-world vulns detected by 7 tools; implication: multi-engine + honest limits.
C. **Adoption barriers** — Wadhams et al. [4]. Usability problems and false positives (89-paper review).
D. **AI-assisted explanation and repair** — Steenhoek et al. [5]; add 2-3 LLM-repair papers [6-8].
E. **Industrial platforms** — SonarQube, Snyk, GitHub Advanced Security; table of capabilities.
F. **Incident management / MTTR in DevSecOps** — add 1-2 papers [9-10].
G. **Research gap** — summarize: detection strong; remediation + follow-up weak; fragmented; small-team need.

*(Write each subsection in your own words; one paragraph per paper: problem, method, finding, relevance. Do not copy abstracts — plagiarism checkers will flag it.)*

## III. Proposed System Design
A. **Requirements** (short list from SRS). 
B. **Architecture** — Fig. 1 (architecture) + description of the ten components.
C. **Data model** — Fig. 2 (ER) + key tables (findings, incidents, explanations).
D. **Algorithms** — fingerprinting, comparison (new/existing/fixed), severity mapping, incident auto-closure, explanation caching (pseudo-code from `03`).
E. **AI explanation layer** — prompt structure, context window, redaction, validation, caching, cost control, advisory nature.
F. **Security of the platform** — sandboxing, signed webhooks, least privilege.
G. **Implementation status** — modules completed so far, with a screenshot.

## IV. Evaluation Plan
Datasets (Juice Shop, WebGoat, DVWA, seeded demo repo); metrics (coverage per tool vs combined, duplicates removed, scan time, LLM cost with/without cache, usefulness survey, MTTR); threats to validity (benchmark apps are not real-world; LLM variability; small participant pool).

## V. Conclusion and Future Work
Summary; planned Semester II results; future work (auto-fix PRs, more languages, risk scoring).

## References
(IEEE format; use the list from `02`, add the additional papers; confirm every DOI/URL.)

---

## Paper writing checklist
- [ ] Every claim in Related Work has a citation; verify each paper is real and says what you wrote
- [ ] 2 figures minimum (architecture, workflow) + 1-2 tables (comparison, requirements)
- [ ] IEEE template; references numbered in order of appearance
- [ ] Plagiarism < threshold set by department (commonly ≤ 15-20% overall, ≤ 3-5% per source — confirm)
- [ ] Guide approval; submission acknowledgement saved for the booklet's "Paper Publication" page
- [ ] Attach certificates/acknowledgement in the booklet when received

## Division of paper work
Soham: Related Work + abstract/intro · Ajinkya: architecture, algorithms, AI layer · Vedant: figures/diagrams + data model · Avadhut: evaluation plan, security, formatting, references · Guide: review before submission

---
## Literature to use (verified)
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

