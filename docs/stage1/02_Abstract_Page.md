# Deliverable 2 — Project Abstract page (paste into "1. Project Abstract.docx")
> Times New Roman 12, 1.5 spacing. Fill the header table: title, group no., guide, roll nos., names, domain (Cloud Computing / Cyber Security), platform (Web + Cloud: Spring Boot, Next.js, AWS). No tables/figures in the body.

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
