# 10 — Extended Detail (verified literature, sample data, prompts, templates, wireframes, tests)

> Add-on to files 01–09. Items marked **[verify]** must be checked against the original paper before printing in the report. Everything else was checked against the source page while preparing this pack.

---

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

## B. Sample Scanner Output and Mapping (for the Normalizer)

### B.1 Semgrep JSON (fields confirmed in Semgrep docs: `check_id`, `path`, `start`/`end` with line, col, offset; `extra.message`, `extra.severity` (INFO/WARNING/ERROR), `extra.metadata.cwe`)
```json
{
  "results": [
    {
      "check_id": "javascript.express.security.audit.xss.direct-response-write",
      "path": "src/routes/user.js",
      "start": {"line": 42, "col": 5, "offset": 1180},
      "end":   {"line": 42, "col": 38, "offset": 1213},
      "extra": {
        "message": "User input flows into res.send without escaping.",
        "severity": "ERROR",
        "metadata": {"cwe": ["CWE-79: Improper Neutralization of Input During Web Page Generation"]}
      }
    }
  ]
}
```
> Illustrative sample shaped like Semgrep output; real runs contain more fields. Always parse defensively (fields may be missing; `cwe` may be a string or list).

### B.2 Trivy JSON (fields confirmed: `Results[].Target`, `Vulnerabilities[].VulnerabilityID`, `PkgName`, `InstalledVersion`, `FixedVersion`, `Severity`; Trivy notes ID/PkgName/InstalledVersion/Severity are always filled, others may be empty; `Vulnerabilities` can be null)
```json
{
  "Results": [
    {
      "Target": "package-lock.json",
      "Vulnerabilities": [
        {
          "VulnerabilityID": "CVE-2018-16487",
          "PkgName": "lodash",
          "InstalledVersion": "4.17.4",
          "FixedVersion": ">=4.17.11",
          "Severity": "HIGH",
          "Title": "lodash: Prototype pollution in utilities function"
        }
      ]
    }
  ]
}
```
Command used by the worker: `trivy fs --format json --output trivy.json <repo_path>`; Semgrep: `semgrep --config p/default --json --json-output=semgrep.json <repo_path>`.

### B.3 Mapping table
| Unified field | Semgrep | Trivy |
|---|---|---|
| tool | "semgrep" | "trivy" |
| category | SAST | SCA (or IaC/secret by Class) |
| rule_id | `check_id` | `VulnerabilityID` |
| file_path | `path` | `Target` |
| line_start / line_end | `start.line` / `end.line` | — (manifest-level) |
| package, version, fixed_version | — | `PkgName`, `InstalledVersion`, `FixedVersion` |
| cwe | `extra.metadata.cwe` | from CVE data if present |
| raw_severity | `extra.severity` | `Severity` |
| severity (unified) | ERROR→High, WARNING→Medium, INFO→Low; raise to Critical only if CWE in critical list or rule metadata says so | direct (CRITICAL/HIGH/MEDIUM/LOW) |
| message | `extra.message` | `Title` |

Edge cases to handle: null `Vulnerabilities`; empty `FixedVersion` ("no fix available" → show as such); multiple CWEs; same CVE in two manifests (separate fingerprints because manifest path differs).

---

## C. GitHub Integration Details (confirmed against GitHub docs)
- Creating check runs requires a **GitHub App** with **Checks: write**; OAuth apps and plain tokens can read but not create checks.
- A single request can carry at most **50 annotations**; more need extra "update check run" calls (annotations are appended).
- Check-run conclusions include: `success`, `failure`, `neutral`, `cancelled`, `skipped`, `timed_out`, `action_required`.
- Our rule: conclusion = `failure` if any NEW finding with severity ≥ configured threshold, else `success`; if scanner crashed → `neutral` with message "scan could not complete".
- Required App permissions: Contents (read), Pull requests (write), Checks (write), Metadata (read); events: `push`, `pull_request`, `installation`.
- Webhook handling: verify `X-Hub-Signature-256` HMAC; respond 200 quickly, queue the job; idempotency key = delivery id.

---

## D. AI Explanation Layer

### D.1 Prompt template (system + user)
**System:** "You are a secure-code reviewer helping a student developer. Answer ONLY from the finding provided. If the information is not enough, say so. Never invent CVE numbers, versions or file contents. Output JSON only."

**User (filled by the platform):**
```
Finding:
- tool: {tool}   category: {category}
- rule: {rule_id}   cwe: {cwe}   severity: {severity}
- file: {file_path} lines {line_start}-{line_end}
- package: {package} {version} -> fixed in {fixed_version or "unknown"}
Code (secrets redacted):
{snippet_max_30_lines}

Return JSON: {"what_is_wrong": "...(≤60 words)", "why_it_matters": "...(≤50 words)",
"how_to_fix": "...(≤80 words)", "fixed_code": "...or null", "confidence": "low|medium|high"}
```

### D.2 Guardrails
1. Redact secrets/tokens/keys from the snippet before sending (regex + entropy check).
2. Cache by fingerprint → same finding never billed twice.
3. Validate JSON; if invalid or empty → fall back to a static template using the rule's own message.
4. Label every output "AI-generated suggestion — review before applying".
5. Per-repo daily call cap (e.g., 200) and timeout (15 s).
6. Never auto-commit fixes.
7. Log prompt hash, model name, latency, tokens (for the cost table in the evaluation).

### D.3 Sample response (illustrative)
```json
{"what_is_wrong":"User input is written directly into the HTTP response, allowing script injection.",
 "why_it_matters":"An attacker could run JavaScript in a victim's browser and steal session data.",
 "how_to_fix":"Escape or sanitise the value, or send JSON/text with the correct content type instead of HTML.",
 "fixed_code":"res.type('text').send(String(req.query.name));","confidence":"medium"}
```

---

## E. Message Templates

### E.1 PR comment
```
🛡️ CloudSentry scan — commit abc1234
Result: ❌ 2 new findings (1 High, 1 Medium) · 5 existing · 3 fixed

| Severity | Where | Issue |
|---|---|---|
| High | src/routes/user.js:42 | Reflected XSS (CWE-79) |
| Medium | package-lock.json | lodash 4.17.4 → upgrade to ≥4.17.11 |

▶ Why & how to fix (AI-generated, review before use): …
Mark as false positive · View in dashboard
```
### E.2 Incident email
Subject: `[CloudSentry] HIGH incident opened — <repo> (default branch)`
Body: repo, branch, finding title, file/line, first seen, owner, link to incident, one-line fix hint, "reply not monitored".
### E.3 Auto-resolve note
"Finding no longer present in commit <sha>. Incident auto-resolved. MTTR: 2 d 4 h."

---

## F. UI Wireframes (text)
1. **Login / Connect** — "Sign in with GitHub", list of installable repos.
2. **Overview** — cards: Security score, Open incidents, New this week, MTTR; line chart of open findings over time; repo table (score, critical, high).
3. **Repo page** — tabs: Findings | Incidents | Scans | Settings. Filter bar: severity, category, status, branch.
4. **Finding detail** — header (severity, rule, CWE), code snippet with highlighted lines, AI explanation panel, status buttons (Acknowledge / False positive / Resolved), history timeline.
5. **Incident board** — three columns Open → Acknowledged → Resolved with age badges.
6. **Scan history** — table: commit, trigger, duration, new/existing/fixed counts, status.
7. **Settings** — severity threshold for failing checks, email recipients, AI on/off, ignore paths.
Accessibility notes: colour + icon for severity (not colour alone); keyboard navigation; responsive down to tablet.

---

## G. Additional Test Cases (extends TC-01…TC-20)
| ID | Scenario | Expected |
|---|---|---|
| TC-21 | Webhook with bad signature | 401, nothing queued |
| TC-22 | Duplicate webhook delivery id | Processed once |
| TC-23 | Repo with no supported languages | Scan completes "nothing to scan", check = neutral/success |
| TC-24 | Semgrep crashes mid-scan | Job marked failed, Trivy results still stored, check = neutral |
| TC-25 | Trivy JSON with `Vulnerabilities: null` | No crash, zero findings from that target |
| TC-26 | Finding line moves after unrelated edit | Same fingerprint, not reported as new |
| TC-27 | >50 findings on a PR | Annotations batched; comment shows top 10 + dashboard link |
| TC-28 | LLM API timeout | Static fallback explanation shown |
| TC-29 | Snippet contains an API key | Key redacted before the LLM call (assert in test) |
| TC-30 | Default-branch Critical fixed in next push | Incident auto-resolves, MTTR computed |
| TC-31 | Same finding reappears after resolve | Incident reopened, history kept |
| TC-32 | User A opens User B's repo URL | 403 |
| TC-33 | Large repo (>200 MB) | Scan skipped with clear message / size limit |
| TC-34 | Email service down | Alert retried, dashboard still updates |

## H. Evaluation Metrics (define before running, report honestly)
- **Detection on known-vulnerable apps** (OWASP Juice Shop, WebGoat, DVWA): count of findings per category, manual check of a sample of 50 for precision. Do not claim recall unless a ground-truth list is used.
- **Dedup effect:** raw findings vs unique after fingerprinting.
- **Scan time:** median/95th percentile per repo size.
- **PR noise:** comments per PR with vs without "new-only" logic.
- **AI usefulness:** 1–5 rating survey from ≥10 students/developers; report n and mean.
- **MTTR** on the demo repo with seeded issues.
- **Cost:** LLM tokens/₹ per 100 findings, cache hit rate.
- Threats to validity: small sample, seeded vulnerabilities, rules chosen by us.

## I. Effort Estimate (for Review II)
| Module | Person-days | Owner |
|---|---|---|
| GitHub App + webhook + queue | 6 | Ajinkya |
| Scan workers (Semgrep, Trivy) + normalizer | 8 | Ajinkya |
| DB schema + REST API | 5 | Ajinkya/Vedant |
| AI explanation layer | 5 | Soham |
| PR bot + checks | 5 | Avadhut |
| Incident engine + email | 5 | Avadhut |
| Dashboard (Next.js) | 10 | Vedant |
| Tests + evaluation | 6 | all |
| Report, paper, PPT | 10 | all |
| **Total** | **60** | |
