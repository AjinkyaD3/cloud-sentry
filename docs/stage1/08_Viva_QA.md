# Deliverable 8 — Viva / Q&A prep


## A. About the project (basics)
**Q1. What is CloudSentry in 30 seconds?**
When a developer pushes code or opens a pull request on GitHub, our backend runs Semgrep (finds security bugs in our own code) and Trivy (finds known vulnerabilities in the libraries we use), merges the results into one format, removes duplicates, ranks by severity, asks an AI to explain each issue and suggest a fix, blocks the PR if something critical is new, and turns serious issues into incidents that are tracked until they are fixed. Everything is shown on a dashboard.

**Q2. Your topic is "Incident and Issue Detectors". Where is the incident part?**
Issues = vulnerabilities, secrets, misconfigurations found by scans. Critical and High issues on the main branch become incidents with owner, lifecycle (open → acknowledged → resolved), alerts, auto-closure when a later scan no longer finds them, and time-to-resolve metrics. We catch problems before they become production incidents.

**Q3. Why is it called "cloud-based"?**
It runs as a hosted service on AWS (EC2 for API and workers, RDS for PostgreSQL), scans run in containers in the cloud, users access it via browser, and it integrates with GitHub as a cloud service.

**Q4. Who is the user?**
Small development teams, startups, student/open-source projects and solo developers who have no dedicated security engineer.

**Q5. What problem does it solve that SonarQube/Snyk/GitHub don't?**
Those tools detect well; some now have AI fixes, but usually in paid tiers, with separate views for code and dependencies and no incident lifecycle. We provide one unified model, built-in explanations, a free/self-hostable design, and incident tracking with MTTR for small teams. We do **not** claim better detection.

**Q6. Isn't this just a wrapper around existing tools?**
The detection engines are existing — that's deliberate (they're proven). The contribution is the orchestration, normalization/fingerprint-based deduplication, new-vs-existing comparison for PR gating, AI explanation with caching/redaction, incident engine and dashboard, plus an evaluation of how well it works.

**Q7. What is novel / original?**
Unified multi-engine pipeline with stable fingerprints; AI explanations tied to fingerprints (cost control); incident lifecycle with auto-closure tied to re-scans; PR gating only on newly introduced issues; combination targeted at small teams; evaluation of explanation usefulness.

## B. Technical
**Q8. What is SAST? SCA?**
SAST analyses source code without running it for insecure patterns (SQL injection, XSS, hard-coded secrets). SCA inspects the libraries/dependencies and matches versions against known vulnerability databases (CVEs).

**Q9. How does Semgrep work?**
Pattern-based static analysis: rules describe code patterns (with dataflow/taint rules in some cases); Semgrep parses code into an AST and matches rules; output is JSON with rule id, file, line, severity, CWE metadata.

**Q10. How does Trivy work?**
Reads manifests/lockfiles (package-lock.json, pom.xml, requirements.txt), builds the dependency list, and matches against vulnerability databases (NVD, GitHub advisories, distro data); also scans containers and IaC. Reports CVE, installed version, fixed version, severity.

**Q11. What is a CVE / CWE / CVSS?**
CVE = a specific known vulnerability in a product/version. CWE = a category of weakness (e.g., CWE-89 SQL injection). CVSS = 0-10 severity score.

**Q12. How do you remove duplicates?**
Each finding gets a fingerprint — SHA-256 of rule id + normalized file path + normalized code snippet for code findings, or CVE + package + manifest for dependencies. Same fingerprint = same finding. Using the snippet instead of the line number keeps it stable when code moves.

**Q13. How do you decide a finding is "new" in a PR?**
Compare the fingerprints in the PR scan with those on the base branch: new = in PR not in base; fixed = in base not in PR. The gate considers only new findings.

**Q14. How does the incident auto-close work?**
After each scan of the default branch we check open/acknowledged incidents: if the incident's fingerprint is no longer reported, we mark it resolved (event AUTO_RESOLVED) and compute time to resolve; if it appears again we reopen it.

**Q15. Why Spring Boot, PostgreSQL, Redis, Docker?**
Spring Boot — robust orchestration/scheduling/security and team experience; PostgreSQL — relational model of repos-scans-findings-incidents, JSONB for raw output; Redis — queue for scan jobs and caching; Docker — isolation of untrusted code being scanned.

**Q16. How do you run untrusted code safely?**
We never execute the scanned code; scanners only read files. Still, workers run in containers with CPU/memory/time limits, no extra network, read-only mounts, non-root user, and the checkout is deleted afterward.

**Q17. How do you handle GitHub integration securely?**
GitHub App with least-privilege permissions; webhook signatures (HMAC SHA-256) verified; installation tokens short-lived; tokens encrypted at rest.

**Q18. How is the LLM used? What if it is wrong?**
It gets the finding, rule info and a small code context and returns what/why/fix. Output is advisory: developers review it like a code review comment; we show a disclaimer, ask for thumbs up/down, never auto-apply, and say "uncertain" if context is insufficient. CVE and version data come from the scanner, not from the model.

**Q19. How do you control LLM cost and privacy?**
Only new fingerprints trigger calls; results are cached; batch requests; code context limited to ±15 lines; secrets are redacted before sending.

**Q20. What are false positives and how do you handle them?**
Findings that aren't real issues. We reduce noise with deduplication and severity thresholds, and let users mark findings as false positive/accepted risk with a reason (suppressed in future scans).

**Q21. What is MTTR and why measure it?**
Mean Time To Resolve — average time from incident open to resolved. It shows whether security debt is shrinking.

**Q22. How does PR gating work technically?**
We create a GitHub Check/commit status "pending" when the scan starts, then set success/failure based on the new findings vs the repo's blocking severity. Branch protection rules make a failing check block merging.

**Q23. How will you scale?**
Stateless API, Redis queue, horizontally scalable workers; DB indexes on repo/fingerprint; caching of explanations.

**Q24. What are the limitations?**
Depends on Semgrep/Trivy coverage; GitHub-only; AI suggestions may be wrong; can't see runtime issues; benchmark evaluation is not equal to real-world.

## C. Process / academic
**Q25. Which SDLC model and why?**
Iterative/incremental (Agile): features are independent increments (scan → normalize → AI → PR bot → incidents → dashboard) that can be demonstrated each sprint.

**Q26. What is your literature gap?**
Strong detection, weak remediation, fragmented SAST/SCA, no incident tracking, small-team need — [papers 1-5].

**Q27. How will you evaluate?**
Run on Juice Shop, WebGoat, DVWA and our seeded repo: compare tool-alone vs combined detections, duplicates removed, scan time, LLM cost with/without cache, a 10-15 person survey (raw output vs our explanation, 1-5), and MTTR on the demo flow.

**Q28. What did each member do?**
Ajinkya — scan pipeline and GitHub integration; Soham — AI layer and literature/paper; Vedant — dashboard and diagrams; Avadhut — PR bot, incidents, deployment and survey. (Everyone also contributed to requirements, testing and documentation.)

**Q29. What is the status now?**
[Fill honestly: modules done, % complete, what is next, demo available?]

**Q30. What would you do differently / future work?**
Auto-fix PRs, more languages, GitLab/Bitbucket, runtime incident sources, SBOM, risk scoring with exploit data.

## D. Tricky questions
- **"Why not just use GitHub Advanced Security?"** — Paid for private repos; GitHub-only; no incident lifecycle or MTTR; we study how far an open, small-team design can go.
- **"Won't the LLM leak our code?"** — We send only small snippets, redact secrets, and can swap to a self-hosted model; users are told what's sent.
- **"Your detection is not yours — what did you build?"** — The integration, data model, comparison/deduplication, explanation layer, incident engine, dashboard and the evaluation.
- **"Show me a real result."** — Demo flow: PR with SQL injection + old library → check fails → incident → fix → auto-resolve. If not ready: show Semgrep/Trivy raw output and our normalized output side by side.
- **"Where does your vulnerability statistic come from?"** — Black Duck OSSRA 2025 (965 audited codebases): 86% contained open-source vulnerabilities and 81% contained high- or critical-risk ones. It is an industry report, not a peer-reviewed paper, so we quote it only as motivation and cite the edition.
