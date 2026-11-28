---
name: review-architecture
description: Scores software architecture fitness (coupling, cohesion, layering, modularity, naming, API design, maintainability). Use when asked for an architecture or design review, how code is structured, or to check coupling and cohesion, naming conventions, or API design.
metadata:
  author: "Jeff Bailey (https://jeffbailey.us/resume/)"
  version: "1.1.4"
---

# Software Architecture Fitness Review

Analyze the codebase (or specified files/modules) for software architecture fitness, using evidence from the code.

## Domain Knowledge

- `references/rubric.md` is the scoring source: severity definitions, score anchors for each dimension, the N/A rule, and how to compute the overall.
- `references/checklist.md` is what to inspect during the analysis steps.
- `references/wisdom.md` is optional background, auto-generated from the articles in the report's Reference line. For a specific question, grep it by heading (`grep -n '^#' references/wisdom.md`) and read only the matching section.

## Configuration

Use the prompt's `## Resolved Config` block when present; otherwise run the resolver below and use its output as the only source of config.

```bash
python3 "${CLAUDE_SKILL_DIR}/../../scripts/fitness-config.py" show --path <target>
```

`${CLAUDE_SKILL_DIR}` is this skill's directory; the resolver ships two levels up in the plugin's `scripts/`. If your agent does not expand the variable, substitute the directory containing this `SKILL.md`.

`<target>` is the file or directory under review; module overrides above it merge with the root config. Copy the `Config:` and `Effective weights:` lines into the report header. The weights are for the review-full aggregate; this report uses only `statusThresholds` from the JSON block (between `<!-- BEGIN_EFFECTIVE_CONFIG_JSON -->` and `<!-- END_EFFECTIVE_CONFIG_JSON -->`).

## Workflow

1. **Load the rubric** — Read `references/rubric.md` and the Contents block at the top of `references/checklist.md`; read a checklist section when its step needs it.

2. **Scope the review** — Note the target (path or file set) and whether the user asked a specific question (for example "is `claude_client.py` too tangled?"). Take languages, manifests, and test directories (they may sit outside the target) from the prompt's `## Scope Inventory`; with none, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/review-context.py" <target> --inventory`. Find entry points and packages with Glob/Grep. Decide what kind of system it is (script, library, CLI, layered app, services).

3. **Decide applicability** — For each of the 7 dimensions, decide whether anything in scope can be evaluated. Mark the rest N/A with a one-line reason (rubric.md, "N/A and evidence of absence"). A focused question narrows the emphasis, not the coverage: score every applicable dimension, and go deepest on the ones asked about.

4. **Map the dependency graph** — Run the bundled script on the target (or its package root):

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/import_graph.py" <target-dir>
   ```

   It covers Python and JS/TS; for other languages, trace imports with Grep. Cite its numbers as the evidence for Coupling and Modularity.

5. **Inspect each dimension** — Walk the matching section of `checklist.md` for Coupling, Cohesion, Layering, Modularity, Naming, API Design and Maintainability. Read the code behind every candidate finding.

6. **Verify each finding** — Before keeping a candidate:
   - Confirm the cited file:line says what the finding claims.
   - Check the Impact by reading the code path end to end or running it (a CLI call, a tiny import, an existing test). If you could not verify it, say "unverified" in the Impact and lower confidence by at least 2; report it only if it still reaches 7. A correct citation with a wrong consequence is still a wrong finding.
   - Drop anything below confidence 7 and count it.

7. **Score** — Score with the rubric.md anchors, compute the overall per rubric.md, and apply status bands.

8. **Write, then check** — Write the report, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/check-report.py" <report>`, and fix each `FAIL` (path, line, confidence, overall) until it exits 0. Then confirm: each citation row says what the finding claims; every dimension below 6 has an action item; no secret values are reproduced (cite them by file:line only).

## Confidence and Severity

Report only findings with confidence >= 7/10: patterns the code shows at a cited line, reachable in normal execution, with the Impact verified per step 6.

`references/rubric.md` defines the severity levels (CRITICAL, HIGH, MEDIUM, LOW) with architecture examples.

## Scoring Dimensions (1-10 each)

1. **Coupling** — Cross-boundary import count, concrete vs abstract dependencies, shared mutable state, circular dependencies, temporal coupling
2. **Cohesion** — Single responsibility, functional cohesion, concern separation, change-reason analysis
3. **Layering** — Layer separation, dependency direction, skip-layer violations, infrastructure leakage
4. **Modularity** — Boundary clarity, public interfaces, information hiding, independent testability
5. **Naming** — Clarity, consistency, context-appropriateness, convention compliance, discoverability, truthfulness
6. **API Design** — Contract explicitness, error consistency, backward compatibility, semantic clarity, idempotency
7. **Maintainability** — Code smells, duplication, magic numbers, test coverage, documentation, dependency health

## Output Format

Write the report to `docs/architecture-review.md` at the root of the repository that contains the target (`git -C <target> rev-parse --show-toplevel`; if the target is not in a git repo, the target directory), unless the user gives a path. For a review scoped to a subdirectory or file set, write `docs/architecture-review-<scope-slug>.md` (for example `docs/architecture-review-scripts-fitness-config.md`) so a scoped run keeps the whole-repo report. Overwrite an existing file only when it is an earlier report from this skill (its first line is `# Software Architecture Fitness Review`); otherwise pick a new name and say so.

```markdown
# Software Architecture Fitness Review

**Target:** <path(s) or scope reviewed>
Config: <copied from resolver output>
Effective weights: <copied from resolver output>

## Direct Answer

(Only when the user asked a specific question. Answer it in 2-5 sentences with file:line evidence, e.g. fan-in/fan-out numbers from import_graph.py.)

## Summary

Overall fitness score: X.X / 10 — <status band> (mean of <list of scored dimensions>; <CRITICAL cap applied / not applied>)

| Dimension | Score | Status | Key Finding |
|-----------|-------|--------|-------------|
| Coupling | X/10 | Healthy / Needs Attention / Critical | ... |
| Cohesion | X/10 | ... | ... |
| Layering | N/A — reason | — | ... |
| Modularity | X/10 | ... | ... |
| Naming | X/10 | ... | ... |
| API Design | X/10 | ... | ... |
| Maintainability | X/10 | ... | ... |

Dependency graph: <N modules, cycles, hubs, max fan-in/fan-out from import_graph.py>.
Candidates dropped below confidence 7: <count> (<one-line gist each, or "none">).

## Detailed Findings

### Finding 1: [Title]
- **Severity:** CRITICAL / HIGH / MEDIUM / LOW
- **Confidence:** X/10
- **Dimension:** [which scoring dimension]
- **Location:** file:line
- **Description:** What the issue is and why it matters.
- **Evidence:** The specific code pattern found.
- **Impact:** What could go wrong as the codebase evolves, and how you verified it (read path X -> Y, or ran Z).
- **Remediation:** Concrete fix with code example or specific steps.

(repeat for each finding, ordered by severity)

### Coupling (X/10)
- Evidence: file:line references (or the place something is missing)
- Issues found
- Recommendations

(repeat for each dimension; N/A dimensions get one line with the reason)

## Top Action Items (by impact)

Up to 5, fewer is fine. Every dimension scored below 6 needs at least one item; add items beyond 5 only for that.

1. [CRITICAL/HIGH/MEDIUM] Description -- file:line (Dimension)
2. ...

## Reference

Based on [Fundamentals of Software Architecture](https://jeffbailey.us/blog/2025/10/19/fundamentals-of-software-architecture/), [Fundamentals of Software Design](https://jeffbailey.us/blog/2025/11/05/fundamentals-of-software-design/), [Fundamentals of API Design and Contracts](https://jeffbailey.us/blog/2026/01/16/fundamentals-of-api-design-and-contracts/), and guidance from https://jeffbailey.us/categories/fundamentals/
```
