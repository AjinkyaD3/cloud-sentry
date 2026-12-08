# AGENTS.md — instructions for Claude Code / Codex

**Project:** CloudSentry (final-year project). Read `README.md`, then `docs/design/PROJECT_CORE.md`, `docs/design/SRS_AND_DESIGN.md`, `docs/design/BUILD_SPEC.md`.

## Rules
- The current Python prototype is the reference for behaviour (fingerprint, comparison, incident rules, scoring). Keep its tests passing (`python -m pytest -q tests`).
- Target architecture (see docs): GitHub App webhooks → Spring Boot orchestrator → Redis queue → Docker scan workers (Semgrep, Trivy, Gitleaks) → normalizer → PostgreSQL → AI explanations → PR bot → incident engine → Next.js dashboard. Port logic from `cloudsentry/` rather than redesigning it.
- Incident rule: only CRITICAL/HIGH on the default branch open incidents; auto-resolve when the fingerprint disappears; reopen if it returns. PR comments show **new** findings only.
- Fingerprint: SAST/secret/IaC = sha256(rule_id | normalized path | hash(normalized snippet)); SCA = sha256(cve | package | manifest path).
- Security: never log secrets; redact before any LLM call; verify webhook HMAC (`X-Hub-Signature-256`); least-privilege GitHub App permissions.
- Do not invent results/benchmarks. Report only what is measured.
- Git: author `ajinkyad3 <ajinkyadhotre201@gmail.com>`; small commits; one task from `docs/design/BUILD_SPEC.md` at a time.

## Suggested first tasks
1. Replace SCA/secret stand-ins with Trivy and Gitleaks JSON parsers (`cloudsentry/engines.py`, mapping table in `docs/design/SRS_AND_DESIGN.md`).
2. Swap SQLite for PostgreSQL and expose a REST API.
3. Add GitHub App webhook receiver + check-run/PR-comment posting.
