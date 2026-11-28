---
name: review-maintainability
description: Scores maintainability fitness (complexity, understandability, technical debt, coupling, code smells) from measured metrics. Use when asked how maintainable code is, about cyclomatic or cognitive complexity, understandability, or code smells.
metadata:
  author: "Jeff Bailey (https://jeffbailey.us/resume/)"
  version: "1.1.3"
---

# Maintainability & Understandability Fitness Review

## Domain Knowledge

- `references/rubric.md` is the scoring source: the single threshold table, severity definitions, 1-10 anchors per dimension, the N/A rule, and the overall-score formula.
- `references/checklist.md` lists what to inspect in the workflow steps.
- `references/wisdom.md` is optional background from the article in the report's Reference line, with no rubric. To answer one specific question, grep it by heading (e.g. `Mistake 3: Copy-Paste`) and read only the matching section.

## Configuration

Use the prompt's `## Resolved Config` block when present; otherwise run the resolver below and use its output as the only source of config.

```bash
python3 "${CLAUDE_SKILL_DIR}/../../scripts/fitness-config.py" show --path <target>
```

`${CLAUDE_SKILL_DIR}` is this skill's directory; the resolver ships two levels up in the plugin's `scripts/`. If your agent does not expand the variable, substitute the directory containing this `SKILL.md`.

`<target>` is the file or directory under review; module overrides above it merge with the root config. Copy the `Config:` and `Effective weights:` lines into the report header as provenance. Take the status band from the `statusThresholds` in the JSON block between `<!-- BEGIN_EFFECTIVE_CONFIG_JSON -->` and `<!-- END_EFFECTIVE_CONFIG_JSON -->`.

## Workflow

1. **Read the rubric** — Read `references/rubric.md`, then skim `references/checklist.md`.

2. **Identify scope** — Take the source files and primary language(s) from the prompt's `## Scope Inventory`; with none, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/review-context.py" <target> --inventory`. Name what you excluded in the report's Target line.
   - **Vendored code: decide by ownership, not size.** Does the team maintain this copy? Review it as owned code when it has local edits or local commits (`git log -- <path>`), or when it is what runs (the project imports the copy, not an installed package). Say so in the Target line ("includes vendored fork of X"). Exclude it when it is an unmodified copy of a published version (compare against the version named in the manifest or lockfile when you can fetch it read-only) or when nothing in scope loads it; then name it under excluded, and report the dead copy itself under Technical Debt. If you cannot tell, treat it as owned and say why.

3. **Decide applicability** — For each of the five dimensions, decide whether anything in scope can be evaluated. Mark the rest `N/A — <reason>` per the rubric's N/A rule.

4. **Measure** — Run the metrics helper on the target (add `--include-vendored` if step 2 decided vendored code is the project; add `--exclude <glob>` to drop an excluded copy outside `vendor/` or `third_party/`):
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/metrics.py" <target> --top 15
   ```

5. **Assess structural complexity** — Start from the metrics output; read the worst functions to confirm and to judge cognitive complexity.

6. **Evaluate understandability** — Naming, control-flow readability, "why" comments on non-obvious logic, consistency between modules.

7. **Count technical debt indicators** — Use step 4's untracked markers (no issue reference) and suppressions as printed. Read for duplicated blocks, magic values, and hardcoded configuration.

8. **Assess coupling and dependency depth** — Run `python3 "${CLAUDE_SKILL_DIR}/../review-architecture/scripts/import_graph.py" <target>` for fan-in and cycles; if that sibling skill is not installed, trace imports by reading. Judge skip-layer imports and inheritance depth.

9. **Tally code smells** — Start from step 4's `Measured smells` and per-1,000 lines. Add what only reading shows: god closures, feature envy, shotgun surgery, dead code.

10. **Score** each applicable dimension against the rubric anchors, with file:line evidence.

11. **Write the report, then check it** (see Output Format). Run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/check-report.py" <report>` and fix each `FAIL` (path, line, confidence, overall) until it exits 0. Then confirm:
    - each citation row it prints shows what the finding claims;
    - every finding has all eight template fields (Severity through Remediation);
    - Metrics Summary values match the metrics output;
    - no secret value appears anywhere in the report (see Secrets below).

## Confidence and Severity

Only report findings with confidence >= 7/10. Report a finding only when you read the pattern at its cited line and normal execution reaches it; a missed theoretical issue costs less than a noisy report.

Severity levels (CRITICAL, HIGH, MEDIUM, LOW) are defined with maintainability examples in `references/rubric.md`.

### Secrets

Never reproduce a secret value (hardcoded credential, token, session cookie) in Evidence, code excerpts, or remediation examples: cite the file:line and write `<redacted>` in place of the value. Here, hardcoded credentials count only as configuration-in-code debt (Technical Debt). Leave exposure, rotation, and severity to `review-security`, and add one line to the report recommending it ("Hardcoded credentials at file:line; run review-security").

## Scoring Dimensions (1-10 each)

1. **Structural Complexity** — Cyclomatic complexity, nesting depth, LOC per function/class, parameter count
2. **Understandability / Comprehensibility** — Naming clarity, control-flow readability, documentation of non-obvious logic, consistency
3. **Technical Debt Indicators** — TODO/FIXME counts, duplication, magic numbers, lint suppressions, stale comments
4. **Coupling and Dependency Depth** — Afferent/efferent coupling, inheritance depth, dependency tree depth, boundary respect
5. **Code Smell Density** — God classes, long methods, feature envy, shotgun surgery, dead code

## Output Format

Write the report at the root of the repository that contains the target (the nearest ancestor with `.git`; the target directory itself if there is none), unless the user names a path:

- Whole repository: `docs/maintainability-review.md`
- A subdirectory or file set: `docs/maintainability-review-<scope-slug>.md` (e.g. `docs/maintainability-review-scripts-fitness-config.md`), so a scoped review does not overwrite the whole-repo report.

Use this structure:

```markdown
# Maintainability & Understandability Fitness Review

**Target:** <path(s) reviewed; languages; N source files, N non-blank LOC; excluded: ...>
Config: <copied from resolver output>
Effective weights: <copied from resolver output>

## Direct Answer
(Only when the user asked a specific question, e.g. "is cli.py getting too big?" Answer it in 2-4 sentences with the numbers.)

## Summary

Overall fitness score: X.X / 10 (mean of <list of scored dimensions>) — <Healthy / Needs Attention / Critical>

| Dimension | Score | Key Finding |
|-----------|-------|-------------|
| Structural Complexity | X/10 | ... |
| Understandability | X/10 | ... |
| Technical Debt Indicators | X/10 | ... |
| Coupling and Dependency Depth | X/10 or N/A — reason | ... |
| Code Smell Density | X/10 | ... |

## Detailed Findings

### Finding 1: [Title]
- **Severity:** CRITICAL / HIGH / MEDIUM / LOW
- **Confidence:** X/10
- **Dimension:** [which scoring dimension]
- **Location:** file:line
- **Description:** What the issue is and why it matters.
- **Evidence:** The specific code pattern or metric found (secrets as `<redacted>`).
- **Impact:** What could go wrong during maintenance or refactoring.
- **Remediation:** Concrete fix with code example or specific steps.

(repeat for each finding, ordered by severity)

### Structural Complexity (X/10)
- Evidence: file:line references
- Issues found
- Recommendations

(repeat for each dimension)

## Action Items (up to 5, by impact)

1. [CRITICAL/HIGH/MEDIUM] Description -- file:line

(Fewer than 5 is fine; do not pad with low-value items.)

## Metrics Summary

Measured with scripts/metrics.py (<ast | brace (approximate)>); values marked (read) were measured by reading the code. Targets from the rubric's threshold table.

| Metric | Observed | Target / Finding | Status |
|--------|----------|------------------|--------|
| Max LOC per function | X (file:line) | <= 30 / > 50 | ... |
| Max cyclomatic complexity | X (file:line) | <= 10 / > 15 | ... |
| Max nesting depth | X (file:line) | <= 3 / > 4 | ... |
| Max parameters | X (file:line) | <= 4 / > 5 | ... |
| Largest class (or closure/stateful module used instead) | X (file:line) | <= 300 / > 500 | ... |
| Largest file (non-blank LOC) | X (file) | <= 500 / > 1000 | ... |
| Untracked TODO/FIXME/HACK | X | < 5 / >= 5 | ... |
| Lint/type suppressions | X | justified / blanket or >= 5 unjustified | ... |

## Reference

Based on [Fundamentals of Maintainability](https://jeffbailey.us/blog/2026/02/22/fundamentals-of-maintainability/) and guidance from https://jeffbailey.us/categories/fundamentals/
```
