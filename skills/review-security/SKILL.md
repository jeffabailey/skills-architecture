---
name: review-security
description: Scores security fitness of code, CI/CD workflows, and containers. Use when asked for a security review or audit, about vulnerabilities or security issues, or to audit GitHub Actions workflows or a Dockerfile.
metadata:
  author: "Jeff Bailey (https://jeffbailey.us/resume/)"
  version: "1.1.4"
---

# Security Fitness Review

## Domain Knowledge

- `references/rubric.md` is the scoring source: severity definitions, 1-10 anchors per dimension, the N/A rule, and the overall-score formula.
- `references/checklist.md` is what to check during each workflow step, including section 9 (CI/CD and containers).
- `references/wisdom.md` is optional background, auto-synced from the articles in the report's Reference line, with no rubric (about 17k tokens). For a specific question, grep its headings (`grep -n '^##' references/wisdom.md`) and read only the matching section.

## Configuration

Use the prompt's `## Resolved Config` block when present; otherwise run the resolver below for `security.confidenceThreshold` and use its output as the only source of config.

```bash
python3 "${CLAUDE_SKILL_DIR}/../../scripts/fitness-config.py" show --path <target>
```

`${CLAUDE_SKILL_DIR}` is this skill's directory; the resolver ships two levels up in the plugin's `scripts/`. If your agent does not expand the variable, substitute the directory containing this `SKILL.md`.

Read `effective.security.confidenceThreshold` from the JSON block delimited by `<!-- BEGIN_EFFECTIVE_CONFIG_JSON -->` / `<!-- END_EFFECTIVE_CONFIG_JSON -->`. The default is 7. Copy the `Config:` and `Effective weights:` lines into the report header as provenance.

## Workflow

1. **Load the rubric** — Read `references/rubric.md`, and the Contents block at the top of `references/checklist.md`; read a checklist section when its step needs it.

2. **Identify scope and threat surface** — Take manifests, CI, Dockerfiles, and Compose files from the prompt's `## Scope Inventory`; with none, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/review-context.py" <target> --inventory`. Grep/Glob for request handlers, API endpoints, authentication flows, data access layers, form handlers, and configuration files. Map the attack surface: external inputs (including issue/PR text that workflows consume), trust boundaries, data stores, third-party integrations. For large generated files (compiled workflow lock files), work from step 4's rows.

3. **Decide applicability** — For each of the six dimensions, decide whether anything in scope can be evaluated. Mark the rest `N/A — <reason>` per rubric.md. A workflows-only target usually scores Input Validation, Auth/Authz (token scope), Dependency Security (action pinning), and Cryptography only if secrets are handled.

4. **Collect CI, container, and scanner facts** — Run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/ci-facts.py" <target>` and `python3 "${CLAUDE_SKILL_DIR}/../../scripts/ci-scanners.py" <target>` once each. The first prints counts and `file:line` rows for workflows, Dockerfiles, and Compose files; the second prints the hits of each installed scanner (gitleaks with `--redact`, zizmor or actionlint, osv-scanner or pip-audit, npm audit). The rows are evidence, not a verdict: open the cited line before a row becomes a finding. Name the scanners that ran in the report; for a kind listed under `not installed`, review manually and label CVE claims "unverified (no scanner available)".

5. **Analyze input handling** — Trace user-supplied data from each entry point to SQL, shell, HTML, file paths, deserializers, and outbound URLs (checklist section 1). Flag only input that is attacker-controlled and reaches the sink unvalidated; code that already validates (length/type checks, allowlists) is not a vulnerability.

6. **Audit CI/CD and containers** — Judge the step 4 rows with checklist section 9 instead of re-running its greps: is the interpolated `github.event.*` value attacker-controlled free text, does a `pull_request_target` job check out the head, is each write scope needed, is an unpinned `uses:` third-party. The script does not cover debug `CMD`, echoed secrets, or Compose exposure; check those by hand.

7. **Audit authentication and authorization** — Checklist sections 2 and 3: password hashing, session management, tokens, authorization on every route, IDOR.

8. **Evaluate data protection and privacy** — Checklist sections 4 and 8: where PII and credentials are collected, stored, transmitted, logged; retention and deletion.

9. **Scan dependency security** — Checklist section 5: lock files, pinning, scanner results from step 4, supply chain.

10. **Review error handling and logging** — Checklist section 6: error responses leak nothing internal, security events are logged, failures deny.

11. **Assess cryptography and secrets** — Checklist section 7: algorithms, RNG, TLS, and hardcoded secrets (grep for `api_key|secret|token|password|BEGIN .*PRIVATE KEY` assigned to literals). Follow the secrets rule below.

12. **Score each dimension** with the anchors in `references/rubric.md` and file:line evidence. Compute the overall per rubric.md, including the CRITICAL cap.

13. **Write the report, then check it** — Run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/check-report.py" <report> --min-confidence <threshold>` and fix each `FAIL` until it exits 0. Then confirm: each citation row says what the finding claims; no secret value appears in the report.

## Secrets rule

Reports land in the repository and get shared, so a reproduced secret is a second leak.

- Never reproduce a secret value, in full or in part beyond a provider prefix (e.g. `sk-...`, `AKIA...`). Cite it by file:line and variable name only. In Evidence, show the line with the value replaced by `<redacted>`.
- Recommend rotating the credential, not only removing it: once committed, it lives in git history and every clone. Mention history rewriting (`git filter-repo`) as optional follow-up, never as a substitute for rotation.
- Recommend loading the value from the environment or a secrets manager, and adding a secret scanner (gitleaks) to pre-commit or CI.

## Confidence and Severity

Report only findings with confidence >= 7/10 (or the resolver's threshold). Report a finding only when you read the vulnerable pattern at its cited line and an external input reaches it; a missed theoretical issue costs less than a noisy report.

`references/rubric.md` defines the severity levels (CRITICAL, HIGH, MEDIUM, LOW) with domain examples.

## Scoring Dimensions (1-10 each)

1. **Input Validation** — SQL injection, command injection, XSS, path traversal, XXE, deserialization, SSRF, and GitHub Actions expression injection
2. **Authentication and Authorization** — Password hashing, session management, token handling, authorization enforcement, IDOR, privilege escalation, CI token permissions and `pull_request_target`
3. **Data Protection** — PII handling, encryption at rest and in transit, log redaction, data minimization, retention, and deletion
4. **Dependency Security** — Lock files, known vulnerabilities, version pinning, supply chain, action and base-image pinning
5. **Error Handling and Logging** — Error response sanitization, security event logging, fail-secure behavior, debug servers in deploy config
6. **Cryptography** — Algorithm choices, key and secrets management (including hardcoded secrets), random number generation, TLS configuration

## Output Format

Write the report to `docs/security-review.md` at the root of the target's repository, unless the user gives a path. For a review scoped to a subdirectory or file set, write `docs/security-review-<scope-slug>.md` (e.g. `docs/security-review-github.md` for `.github/`) so a scoped run does not replace the whole-repo report.

```markdown
# Security Fitness Review

**Target:** <path(s) or scope reviewed>
Config: <copied from resolver output>
Effective weights: <copied from resolver output>
**Scanners:** <tools run, or "none installed; manual review">

## Direct Answer

(Only if the user asked a specific question, e.g. "is this workflow safe to merge?": answer it in 1-3 sentences, citing the finding numbers.)

## Summary

Overall fitness score: X.X / 10 (mean of <list of scored dimensions>; capped at 4.0 due to CRITICAL finding N, if applicable)
Status: Healthy / Needs Attention / Critical

| Dimension | Score | Key Finding |
|-----------|-------|-------------|
| Input Validation | X/10 | ... |
| Authentication/Authorization | X/10 | ... |
| Data Protection | X/10 or N/A — reason | ... |
| Dependency Security | X/10 | ... |
| Error Handling/Logging | X/10 | ... |
| Cryptography | X/10 or N/A — reason | ... |

## Detailed Findings

### Finding 1: [Title]
- **Severity:** CRITICAL / HIGH / MEDIUM / LOW
- **Confidence:** X/10
- **Dimension:** [which scoring dimension]
- **Location:** file:line
- **Description:** What the vulnerability is and why it matters.
- **Evidence:** The code pattern found, with any secret value replaced by `<redacted>`.
- **Exploit scenario:** How an attacker could exploit this in practice.
- **Remediation:** Concrete fix with code example or specific steps (for secrets: rotate first).

(repeat for each finding, ordered by severity)

### Input Validation (X/10)
- Evidence: file:line references (for an absence, cite where it should be, e.g. `.github/workflows/ (none)`)
- Issues found
- Recommendations

(repeat for each scored dimension; one line for each N/A dimension)

## Action Items (up to 5, by impact)

1. [CRITICAL/HIGH/MEDIUM] Description -- file:line
2. ...

## Reference

Based on [Fundamentals of Software Security](https://jeffbailey.us/blog/2025/12/02/fundamentals-of-software-security/), [Fundamentals of Privacy and Compliance](https://jeffbailey.us/blog/2025/12/19/fundamentals-of-privacy-and-compliance/), and guidance from https://jeffbailey.us/categories/fundamentals/
```
