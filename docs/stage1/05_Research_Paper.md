# Deliverable 5 — Research Paper 1 (Semester I: literature survey + design)

> **Status:** full draft text, ready to paste into the venue's template (IEEE two-column or the journal's format). Figures are in `../images/`. Reference numbers match the report (`06_Project_Report.md`); renumber in order of appearance if the template requires it. Items marked **[verify]** must be checked against the source before submission. The paper reports **no experimental results** — it is the Semester I (survey + design) paper; results go into the Semester II paper.

**Venue:** choose with the guide; at least one of the two papers must be in a UGC-CARE journal. Avoid pay-to-publish journals with instant acceptance. Run the plagiarism check on the paper and the report (department threshold — confirm).

**Authors:** Ajinkya Dhotre, Soham Kulkarni, Vedant Gunjal, Avadhut Noola, Prof. [Guide]
**Affiliation:** Department of Information Technology, Sinhgad College of Engineering, Pune, India
**Corresponding e-mail:** [ ]

---

# CloudSentry: A Unified Cloud-Based Framework for Vulnerability Detection, AI-Assisted Remediation Guidance and Incident Tracking in Software Repositories

## Abstract
Modern software depends on open-source libraries and continuous delivery, which widens exposure to vulnerabilities. Static application security testing (SAST) and software composition analysis (SCA) tools are widely available, yet their output is hard to act on, split across separate tools, and rarely tracked until a fix is confirmed — especially in small teams without security specialists. This paper surveys recent work on SAST tool effectiveness, adoption barriers, AI-assisted detection and repair, and incident management, and identifies a gap between strong detection and weak remediation follow-up. We then present the design of CloudSentry, a cloud-based platform that runs open-source engines (Semgrep and Trivy) on repository events, normalizes and de-duplicates findings with stable fingerprints, generates plain-language explanations and fix suggestions with a large language model (with caching and secret redaction), gates pull requests only on newly introduced findings, and manages Critical and High findings as incidents with automatic closure and time-to-resolve measurement. We describe the architecture, data model and algorithms, report the status of an early prototype, and outline an evaluation on deliberately vulnerable applications. The design targets practical, low-cost vulnerability management for small development teams.

**Keywords:** SAST, software composition analysis, DevSecOps, vulnerability management, incident management, large language models, CI/CD, software supply chain security, GitHub App.

---

## I. INTRODUCTION
Applications are now assembled from many third-party components, so the security of a project depends on code its authors did not write. An industry audit of 965 codebases reported that 86% contained open-source vulnerabilities and 81% contained high- or critical-risk ones [11]. At the same time, continuous integration and delivery (CI/CD) pipelines ship changes within hours, which has led to the DevSecOps practice of moving security checks earlier in the pipeline [6], [7].

Automated tools support this practice. SAST tools inspect source code for insecure patterns, and SCA tools match dependencies against known vulnerabilities (CVEs). However, adoption in small teams and student projects remains low. Reviews of the literature report usability problems and false positives as recurring barriers [4], and tool-related challenges as the most frequent obstacle to DevSecOps adoption [6]. From our own experience we add three practical problems: reports are written for specialists rather than developers, code and dependency findings live in different tools, and detection stops at reporting — nobody tracks whether a serious issue was actually fixed.

This paper makes the following contributions: (i) a survey and gap analysis of detection, adoption, AI-assisted remediation and incident management; (ii) a unified multi-engine architecture with fingerprint-based de-duplication and new/existing/fixed comparison between scans; (iii) an AI explanation layer with caching, redaction and guardrails; (iv) an incident lifecycle for security findings with automatic closure and MTTR measurement; and (v) an evaluation design on benchmark applications. The rest of the paper is organized as follows: Section II reviews related work, Section III presents the system design, Section IV describes the early prototype, Section V gives the evaluation plan, and Section VI concludes.

## II. LITERATURE SURVEY

**A. Effectiveness of SAST tools.** Li et al. evaluated seven widely used SAST tools on a benchmark of 161 Java projects and found that, even combined, the tools missed most real vulnerabilities (about 12.7% detected and about 70.9% undetected), with large differences between tools [2]. The study indicates that no single scanner is sufficient and that any platform built on scanners must state its limits.

**B. Adoption barriers.** Wadhams et al. reviewed 89 papers on why developers do not use SAST tools and found that usability problems and false positives recur [4]. A systematic review of 52 studies on DevSecOps adoption likewise reports tool-related challenges as most frequent [6]. These findings motivate short, prioritized output and minimal set-up.

**C. AI for detection, explanation and repair.** Surveys of AI-based vulnerability detection document growing use of machine learning [1], [3]. In a study with 17 developers, Steenhoek et al. evaluated an IDE tool that detects, explains and repairs vulnerabilities; developers found it promising but not yet practical, citing false positives and fixes that did not apply [5]. This supports offering explanations while keeping every suggestion advisory.

**D. LLMs for false-positive reduction.** Recent studies apply LLMs as a second opinion on static-analysis alerts. An industrial study at Tencent reports that hybrid LLM and static-analysis approaches can remove most false alarms while keeping high recall [8] **[verify numbers]**; a comparison of three LLM-agent frameworks reports up to 93.3% false-positive identification on CodeQL alerts in one dataset, with results varying by agent design, model and vulnerability type [9]; and ZeroFalse gives the LLM structured analyzer output enriched with traces and CWE knowledge [10]. We take two design lessons: give the LLM structured context rather than raw code, and control cost and model choice.

**E. CI/CD security.** Saleh et al. review the security of CI/CD for cloud computing and report challenges such as unauthorized access and weak authentication [7]; a platform that has repository access must therefore secure its own pipeline.

**F. Incident management.** Empirical work on cloud incidents studies large sets of high-severity incidents and postmortems in production services [12], and a troubleshooting-guide study reports a mean time to mitigate of about 19 hours without a linked guide and about 13 hours with one [13]. These studies concern operational outages, not security findings; we use them only as motivation for a defined lifecycle and attached guidance, and we will test the idea ourselves.

**G. Industrial tools.** Table I compares the design goals of representative platforms. *(Vendor capabilities change; verify each cell on current documentation before submission.)*

**TABLE I — Qualitative comparison of design goals**

| Capability | SonarQube | Snyk | GitHub Adv. Security | CloudSentry (proposed) |
|---|---|---|---|---|
| Code scanning (SAST) | Yes | Yes | Yes | Yes (Semgrep) |
| Dependency scanning (SCA) | Edition dependent | Yes | Yes | Yes (Trivy) |
| AI fix explanation | Limited | Paid tiers | Paid | Built-in, cached |
| Free / self-hostable for small teams | Partly | Limited | Public repos | Design goal |
| Unified findings model across tools | No | Partly | Partly | Yes |
| Incident lifecycle with auto-closure and MTTR | No | No | No | Yes |
| PR gating on new findings only | Yes | Yes | Yes | Yes |

**H. Research gap.** The literature evaluates scanners, explains why they are not adopted, and explores AI for detection, triage and repair; incident-management research concentrates on operational outages. We did not find a lightweight, open design that combines multi-engine scanning, AI explanation, pull-request feedback and incident-style lifecycle tracking for small teams. CloudSentry targets this combination.

## III. PROPOSED SYSTEM DESIGN

**A. Requirements.** The platform shall (1) connect to GitHub repositories as a GitHub App; (2) trigger a scan on push, pull request, manual request and nightly schedule; (3) run SAST and SCA in sandboxed workers; (4) normalize, de-duplicate and rank findings; (5) generate an explanation and fix suggestion for each new finding; (6) comment on pull requests and set a status check that fails only for newly introduced findings at or above a configured severity; (7) open incidents for Critical and High findings on the default branch and close them automatically when they disappear; and (8) present findings, incidents and trends on a dashboard. Non-functional targets include a typical scan under five minutes, signed webhooks, encrypted tokens and secret redaction before any LLM call.

**B. Architecture.** Fig. 1 shows the ten-layer pipeline. GitHub sends signed webhooks to a Spring Boot orchestrator, which verifies the signature, records a scan and pushes a job to a Redis queue. Docker workers clone the commit and run Semgrep and Trivy (Gitleaks optionally). The normalizer converts the outputs into one schema, computes fingerprints and compares with the previous scan. Results are stored in PostgreSQL. New findings are passed to the explanation service, the PR bot posts the comment and status check, the incident engine manages incidents, and a Next.js dashboard reads the data through a REST API.

![Fig. 1 System architecture](../images/fig01_b1_system_architecture_block.png)
*Fig. 1. Proposed system architecture.*

**C. Data model.** Findings are keyed by a fingerprint unique within a repository, so the same issue seen in many scans is one finding with many occurrences. A finding has at most one explanation (cached) and at most one incident. Fig. 2 shows the entities and relations.

![Fig. 2 ER diagram](../images/fig05_b5_er_diagram.png)
*Fig. 2. Entity–relationship diagram.*

**D. Fingerprinting and comparison.** For code, secret and IaC findings the fingerprint is SHA-256 over the rule identifier, the normalized file path and a hash of the whitespace-normalized snippet; for dependency findings it is SHA-256 over the CVE, package name and manifest path. Using the snippet instead of the line number keeps the fingerprint stable when code moves. For each scan, `NEW = current − previous`, `EXISTING = current ∩ previous` and `FIXED = previous − current`; the pull-request gate uses NEW only (Fig. 3).

![Fig. 3 Fingerprint and comparison](../images/fig15_fingerprint_comparison.png)
*Fig. 3. Fingerprint stability and scan comparison.*

**E. Severity and score.** Tool severities are mapped to four levels (for example Semgrep ERROR → High, WARNING → Medium, INFO → Low; CVSS ≥ 9.0 → Critical). A repository security score is `max(0, 100 − (25·Critical + 10·High + 3·Medium + 1·Low))` over open findings; it is an explainable design choice, not a standard metric.

**F. AI explanation layer.** For each new fingerprint without a cached explanation, the service builds a context from the snippet (±15 lines), the rule description and CWE/CVE data, redacts secrets, and asks the LLM for a JSON object with *what*, *why dangerous*, *fix steps*, *fixed code* and *upgrade command*. The output is validated and stored by fingerprint, so repeated findings cost no further calls. Guardrails: advise only on the given snippet, answer "uncertain" when context is insufficient, never generate CVE numbers (they are supplied), and label every suggestion advisory. Given reported variability of LLM triage [9], we never apply fixes automatically.

**G. Incident engine.** After a scan of the default branch, each new Critical or High finding opens an incident; incidents whose fingerprint appears in FIXED are resolved automatically and an event is logged; a resolved incident whose fingerprint returns is reopened. The mean time to resolve is the average of `resolved_at − opened_at` (Fig. 4 shows the lifecycle).

![Fig. 4 Incident state diagram](../images/fig10_b11_state_diagram_incident.png)
*Fig. 4. Incident lifecycle.*

**H. Workflow.** Fig. 5 shows the scan-on-pull-request sequence: webhook, verification, queueing, scan, normalization, comparison, explanation, and PR feedback.

![Fig. 5 Sequence diagram](../images/fig07_b8_sequence_diagram_scan_on_pull_request.png)
*Fig. 5. Sequence diagram: scan on pull request.*

**I. Security of the platform.** Webhooks are verified with HMAC-SHA256; the GitHub App uses least-privilege permissions; tokens are encrypted at rest; workers run as non-root containers with CPU, memory and time limits and without outbound network access; cloned code is deleted after the scan; and secrets are redacted before any code leaves the platform.

**J. Deployment.** The dashboard runs on Vercel; the API, Redis and workers run on AWS EC2; PostgreSQL runs on AWS RDS (Fig. 6).

![Fig. 6 Deployment](../images/fig11_b12_deployment_diagram.png)
*Fig. 6. Deployment diagram.*

## IV. EARLY PROTOTYPE
To check feasibility we built a small prototype in Python (https://github.com/AjinkyaD3/cloud-sentry). It runs locally with a few Semgrep rules, a bundled advisory file in place of live Trivy data, SQLite storage and template explanations (the LLM call is optional). It implements the normalization, fingerprinting, new/existing/fixed comparison, incident lifecycle with auto-resolution, security score and PR-comment generation described above. On a three-commit demo repository the prototype detected 9 findings in the first commit, opened incidents only for Critical/High findings, resolved incidents automatically as later commits fixed the code, and ended with a security score of 24. These figures describe the demo repository only and are not accuracy results. Six unit tests cover fingerprint stability, comparison, scoring and the incident lifecycle.

![Fig. 7 Prototype dashboard](../images/ui01_dashboard_prototype.png)
*Fig. 7. Prototype dashboard.*

## V. EVALUATION PLAN
**Datasets:** OWASP Juice Shop (JavaScript), WebGoat (Java), optionally DVWA (PHP), and our demo repository with seeded issues. **Metrics:** (1) findings per engine alone versus combined; (2) duplicates removed by fingerprinting; (3) scan time; (4) LLM cost per finding with and without cache; (5) usefulness, rated on a 1–5 scale by 10–15 participants comparing raw tool output with CloudSentry explanations, plus time to understand; (6) incident MTTR in the demo flow. **Threats to validity:** benchmark applications are intentionally vulnerable and unlike real projects; LLM output varies between runs and models; the participant pool is small; and detection quality is bounded by the underlying engines [2].

## VI. CONCLUSION AND FUTURE WORK
We presented CloudSentry, a design for turning scanner output into actionable, tracked work for small teams: unified scanning, fingerprint-based comparison, cached AI explanations, new-issue-only pull-request gating and an incident lifecycle with automatic closure. The design is supported by the literature on tool limits, adoption barriers and AI-assisted remediation, and an early prototype demonstrates the core logic. In the next phase we will build the full platform and evaluate it as planned. Future work includes GitLab support, IDE plug-ins, LLM-assisted false-positive triage and human-approved fix pull requests.

## ACKNOWLEDGMENT
The authors thank Prof. [Guide] and the Department of Information Technology, Sinhgad College of Engineering, Pune, for their guidance and support.

## REFERENCES
[1] Shimmi et al., "AI-based software vulnerability detection: a systematic literature review," arXiv:2506.10280, 2025. **[verify]**
[2] Z. Li et al., "Comparison and evaluation on static application security testing (SAST) tools for Java," in *Proc. ESEC/FSE*, 2023, doi:10.1145/3611643.3616262.
[3] Shiri Harzevili et al., "[exact title — verify]," *ACM Comput. Surv.*, vol. 57, no. 3, 2025, doi:10.1145/3699711.
[4] Wadhams, Izurieta and Reinhold, "Barriers to using static application security testing (SAST) tools: a literature review," in *Proc. ASEW*, 2024, doi:10.1145/3691621.3694947.
[5] B. Steenhoek et al., "Closing the gap: a user study on the real-world usefulness of AI-powered vulnerability detection and repair in the IDE," in *Proc. ICSE*, 2025, arXiv:2412.14306.
[6] R. U. Rajapakse, M. Zahedi, M. A. Babar and H. Shen, "Challenges and solutions when adopting DevSecOps: a systematic review," arXiv:2103.08266.
[7] Saleh, Madhavji and Steinbacher, "A systematic literature review on CI/CD for secure cloud computing," arXiv:2506.08055, 2025.
[8] Du et al., "Reducing false positives in static bug detection with LLMs: an empirical study in industry," arXiv:2601.18844. **[verify]**
[9] Xiong and Zhang, "Sifting the noise: a comparative study of LLM agents in vulnerability false positive filtering," arXiv:2601.22952, 2026.
[10] "ZeroFalse: improving precision in static analysis with LLMs," arXiv:2510.02534, 2025. **[verify authors]**
[11] Black Duck, "Open Source Security and Risk Analysis (OSSRA) Report 2025."
[12] "How to fight production incidents? An empirical study on a large-scale cloud service," in *Proc. ACM SoCC*, 2022.
[13] "AutoTSG: learning and synthesis for incident troubleshooting," arXiv:2205.13457, 2022.

---

## Paper checklist
- [ ] Open every reference; confirm authors, title, venue, year, DOI
- [ ] Rewrite any sentence that is too close to a source (plagiarism)
- [ ] Convert figures to the template's column width; keep ≥ 300 dpi
- [ ] Verify Table I cells on vendor documentation
- [ ] Guide approval; keep submission acknowledgement for the booklet's "Paper Publication" page
- [ ] Plagiarism report attached to both paper and report

## Division of paper work
Soham: Sections I–II · Ajinkya: Section III (architecture, algorithms, AI layer) · Vedant: figures, data model, Section IV · Avadhut: Section V, security, formatting, references · Guide: review before submission.
