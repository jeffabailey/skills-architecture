---
name: review-reliability
description: Scores production reliability fitness of app code, Compose or IaC stacks, and CI. Use when asked for a reliability review, about observability or monitoring, production or operational readiness, or CI/CD pipeline quality.
metadata:
  author: "Jeff Bailey (https://jeffbailey.us/resume/)"
  version: "1.1.3"
---

# Reliability Fitness Review

## Domain Knowledge

- `references/rubric.md` is the scoring source: severity definitions, which dimensions apply to which target type, per-dimension score anchors, and the overall-score rule.
- `references/checklist.md` is what to check during the workflow steps, including CI job hygiene and Docker Compose checks.
- `references/wisdom.md` is optional background from the articles in the report's Reference line (about 45k tokens). When a specific question needs depth, grep its headings (`grep -n '^##' references/wisdom.md`) and read only the matching section.

## Configuration

Use the prompt's `## Resolved Config` block when present; otherwise run the resolver below and use its output as the only source of config.

```bash
python3 "${CLAUDE_SKILL_DIR}/../../scripts/fitness-config.py" show --path <target>
```

`${CLAUDE_SKILL_DIR}` is this skill's directory; the resolver ships two levels up in the plugin's `scripts/`. If your agent does not expand the variable, substitute the directory containing this `SKILL.md`.

`<target>` is the file or directory under review; module overrides above it merge with the root config. Copy the `Config:` and `Effective weights:` lines into the report header as provenance.

The resolver walks up from the target, so a target outside the tree that holds `fitness-config.jsonc` (a copied checkout, a sandbox, a sibling repo) resolves to `Config: built-in defaults (no fitness-config.jsonc found)`. Copy that line as reported; never copy or create a config file to change the answer. If you expected a project config, add one sentence under the provenance lines saying the target is outside its tree. Use `effective.statusThresholds` for the status band; the cross-skill weights are provenance only for this single-domain report.

## Workflow

1. **Load the rubric** -- Read `references/rubric.md`, then the Contents block at the top of `references/checklist.md`; read a checklist section when its step needs it.

2. **Scope and classify the target** -- Decide what is under review (whole repo, a subdirectory such as `.github`, or files) and its type: application code, deploy config (Docker Compose, Kubernetes, Helm, Terraform), CI-only (workflows and CI scripts), or a mix. Read the type from the `languages`, `containers`, `iac`, and `ci` rows of the `## Scope Inventory` in the prompt; with none, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/review-context.py" <target> --inventory`. Resolve the config (see Configuration).

3. **Decide applicability** -- Use the target-type table in rubric.md to mark each dimension scored or N/A, with a one-line reason for each N/A. A missing thing that should exist (no CI for shipped code, no healthchecks in a production compose file) is a finding, not N/A.

4. **Map failure boundaries** -- App code: HTTP clients, gRPC stubs, DB/cache/queue connectors, external APIs. Compose/IaC: services, their images, volumes, ports, and `depends_on` edges. CI: jobs, the actions and images they use, and network calls in scripts. Reliability patterns must exist at these boundaries.

5. **Check each applicable dimension** -- Work through the checklist section for each applicable dimension (the Contents block names them). Run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/ci-facts.py" <target> --no-scanners`. Its `file:line` rows settle job `timeout-minutes` (default 360), pinning, `concurrency`, `USER`, and Compose healthcheck, restart, and limits. Trust them; judge which gaps matter.

6. **Score** each applicable dimension against the rubric.md anchors with file:line evidence. Compute the overall as rubric.md defines it.

7. **Write the report, then check it** (see Output Format). Run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/check-report.py" <report>` and fix each `FAIL` (path, line, confidence, overall) until it exits 0. Then check:
   - Each citation row it prints says what the finding claims; every claimed absence was confirmed by searching all relevant files.
   - The averaged dimensions are named.
   - No secret or password values are reproduced; refer to them by file:line only.

## Confidence and Severity

Report only findings with confidence >= 7/10. Report a finding only when you read the pattern in the code or config at its cited line (or, for an absence, the file or directory where it should be) and normal execution reaches it; a missed theoretical issue costs less than a noisy report. `references/rubric.md` defines the severity levels (CRITICAL, HIGH, MEDIUM, LOW) with reliability examples.

## Scoring Dimensions (1-10 each)

1. **Observability** -- Structured logging, metrics emission covering golden signals, distributed tracing, dashboards, and alerting
2. **Availability Design** -- Health checks, graceful shutdown, redundancy, load balancing, graceful degradation, and SLO definitions
3. **Timeout/Retry Hygiene** -- Explicit timeouts on all outbound calls and CI jobs, exponential backoff with jitter, circuit breakers, timeout layering, and idempotency
4. **CI/CD Maturity** -- Pipeline automation, test coverage in CI, pinned actions, concurrency control, deployment strategies, rollback mechanisms, artifact versioning, and feature flags
5. **Incident Readiness** -- Alert definitions, runbooks, backup/restore, on-call rotation, postmortem process, synthetic monitoring, and status page integration
6. **Capacity Planning** -- Resource limits, auto-scaling, connection pool sizing, rate limiting, load testing, and headroom planning
7. **Container/Deploy Hygiene** -- Pinned images, minimal base images, multi-stage builds, non-root users, signal handling, image scanning, pod disruption budgets, and secrets management

## Output Format

Write the report to `docs/reliability-review.md` at the root of the repository that contains the target (`git -C <target> rev-parse --show-toplevel`; if the target is not in a git repo, the project directory you were pointed at, or the parent of a file or dot-directory target such as `.github`), unless the user gives a path. For a review scoped to a subdirectory or file set, write `docs/reliability-review-<scope-slug>.md` (for example `docs/reliability-review-github.md` for `.github`) so a scoped run keeps the whole-repo report. Use this structure:

```markdown
# Reliability Fitness Review

**Target:** <path(s) or scope reviewed> (<target type>)
Config: <copied from resolver output>
Effective weights: <copied from resolver output>

## Direct Answer

(Only when the user asked a specific question, such as "is it production ready?": a short, direct answer with the two or three findings that decide it.)

## Summary

Overall fitness score: X.X / 10 -- <status> (mean of <scored dimensions>; <CRITICAL cap applied, if any>)

| Dimension | Score | Key Finding |
|-----------|-------|-------------|
| Observability | X/10 or N/A -- reason | ... |
| Availability Design | X/10 or N/A -- reason | ... |
| Timeout/Retry Hygiene | X/10 or N/A -- reason | ... |
| CI/CD Maturity | X/10 or N/A -- reason | ... |
| Incident Readiness | X/10 or N/A -- reason | ... |
| Capacity Planning | X/10 or N/A -- reason | ... |
| Container/Deploy Hygiene | X/10 or N/A -- reason | ... |

## Detailed Findings

### Finding 1: [Title]
- **Severity:** CRITICAL / HIGH / MEDIUM / LOW
- **Confidence:** X/10
- **Dimension:** [which scoring dimension]
- **Location:** file:line
- **Description:** What the issue is and why it matters.
- **Evidence:** The specific code or config pattern found.
- **Impact:** What could go wrong in production.
- **Remediation:** Concrete fix with a code example or specific steps (for generated files, the source file to edit).

(repeat for each finding, ordered by severity)

### Observability (X/10)
- Evidence: file:line references
- Issues found
- Recommendations

(repeat for each scored dimension)

## Action Items (up to 5, by impact)

1. [CRITICAL/HIGH/MEDIUM] Description -- file:line
2. ...

## Reference

Based on [Fundamentals of Reliability Engineering](https://jeffbailey.us/blog/2025/11/17/fundamentals-of-reliability-engineering/), [Fundamentals of Monitoring and Observability](https://jeffbailey.us/blog/2025/11/16/fundamentals-of-monitoring-and-observability/), [Fundamentals of Software Availability](https://jeffbailey.us/blog/2025/12/23/fundamentals-of-software-availability/), [Fundamentals of Timeouts](https://jeffbailey.us/blog/2026/02/01/fundamentals-of-timeouts/) and guidance from https://jeffbailey.us/categories/fundamentals/
```
