---
name: review-testing
description: Scores testing fitness (pyramid, test quality, coverage, CI integration). Use when asked to review test quality or coverage, testing strategy, test pyramid balance, or QA practices. To generate tests, use review-jit-test-gen.
metadata:
  author: "Jeff Bailey (https://jeffbailey.us/resume/)"
  version: "1.1.4"
---

# Software Testing Fitness Review

## Domain Knowledge

- `references/rubric.md` is the scoring source: severity table, 1-10 anchors per dimension, N/A rules, how to cite an absence, and the overall-score formula. Scores repeat only when every run uses the same anchors.
- `references/checklist.md` lists what to check in the workflow steps. Its section 6 (QA Process) has no dimension of its own: its feedback-loop checks score under CI Integration and its regression and definition-of-done checks under Coverage Strategy.
- `references/wisdom.md` is optional background, generated from the two Fundamentals articles, with no rubrics. For a specific question, grep it by heading (for example `grep -n '^### ' references/wisdom.md`) and read only the matching section.

## Configuration

Use the prompt's `## Resolved Config` block when present; otherwise run the resolver below and use its output as the only source of config.

```bash
python3 "${CLAUDE_SKILL_DIR}/../../scripts/fitness-config.py" show --path <target>
```

`${CLAUDE_SKILL_DIR}` is this skill's directory; the resolver ships two levels up in the plugin's `scripts/`. If your agent does not expand the variable, substitute the directory containing this `SKILL.md`.

`<target>` is the file or directory under review; module overrides above it merge with the root config. Copy the `Config:` and `Effective weights:` lines into the report header as provenance. Take the status band from the `statusThresholds` in the JSON block between `<!-- BEGIN_EFFECTIVE_CONFIG_JSON -->` and `<!-- END_EFFECTIVE_CONFIG_JSON -->`.

## Workflow

1. **Load the rubric** — Read `references/rubric.md`, then the Contents block at the top of `references/checklist.md`; read a checklist section when its step needs it.

2. **Scope and inventory** — Decide the target and the project type (service, library, CLI, script collection, polyglot). Use the `## Scope Inventory` from the prompt; with none, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/review-context.py" <target> --inventory`. It lists test files per runner, test config, CI files, and files and lines per language, with build and vendor directories left out. From it, pick the source under test: the main modules each test file should cover.

   Skip generated code and large data or output files (anything over ~1 MB, `*.txt` dumps, fixtures you do not need to read). They are not tests even when "test" appears in the path, and reading them wastes the budget.

3. **Decide applicability** — Using the inventory and the N/A rules in `rubric.md`, decide which of the six dimensions apply. Mark the rest `N/A — <reason>` now so later steps do not invent evidence for them.

4. **Map the test pyramid** — Count the tests in one call:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/count-tests.py" <target>
   ```
   It prints tests per runner, per level, and per directory. `collector` rows come from `pytest --collect-only` or `go test -list`, which see parametrized cases; `pattern` rows count test declarations (other runners, or a missing or failing toolchain) and give the reason, so repeat that label in the evidence. Cite these counts as printed. The level is a guess from path names: classify the `unlabelled` directories into unit, integration, and E2E/acceptance by reading a sample, and record the suite's run time if you ran it.

5. **Evaluate test quality** — Read a representative sample at each level against checklist section 2.

6. **Assess coverage against the code** — Read the source under test, not only the tests. List the core functions and which have tests. When you read untested code, note concrete defects or risky branches you can see (an empty result when a regex has no capture group, an unchecked error return, an off-by-one). Remediations must name these functions and behaviors, so the user gets "add a test for `parseArgs` rejecting a missing path" rather than "add more tests". Check git history for bug-fix commits without regression tests when `.git` is available.

7. **Review performance testing** — If applicable, search for load and benchmark tooling (k6, JMeter, Gatling, Locust, Artillery, `go test -bench`, `pytest-benchmark`, BenchmarkDotNet, Benchee) and stated performance requirements.

8. **Inspect debugging support** — Use the service or CLI/library criteria in `rubric.md` that fit the project type.

9. **Audit CI test integration** — Read CI files to confirm tests run on pull requests, with timeouts, and that every test suite found in step 2 is wired in. Apply checklist sections 6 and 7.

10. **Score** — Score each applicable dimension against the `rubric.md` anchors with file:line evidence (or an absence citation in the rubric's format). Compute the overall per the rubric.

11. **Write the report, then check it** — Run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/check-report.py" <report>` and fix each `FAIL` (path, line, confidence, overall) until it exits 0. Then confirm:
    - each citation row it prints says what the finding claims;
    - no secret values are reproduced; refer to secrets by file:line only.

## Confidence and Severity

Only report findings with confidence >= 7/10. Report a finding only when you read the pattern at its cited line and normal execution reaches it; a missed theoretical issue costs less than a noisy report.

Severity levels (CRITICAL, HIGH, MEDIUM, LOW) and their testing examples are defined in `references/rubric.md`.

## Scoring Dimensions (1-10 each)

1. **Test Pyramid Balance** — Ratio of unit to integration to E2E tests, pyramid shape, execution time distribution
2. **Test Quality** — Naming conventions, assertion quality, test independence, determinism, behavior vs. implementation verification
3. **Coverage Strategy** — Coverage tooling and thresholds, critical path coverage, boundary value testing, regression tests, definition of done
4. **Performance Testing** — Load testing tools, performance requirements, benchmarks, regression detection (often N/A for small CLIs and libraries)
5. **Debugging Support** — Error context, test failure output, reproduction helpers; structured logging and correlation IDs for services
6. **CI Integration** — Automated test execution on PRs, required checks, stage separation, timeouts, flaky test handling, local feedback loops

## Empty or near-empty suites

When a project has no tests or only a scaffold, keep the report short and specific:
- Say which languages or modules have zero tests and how you checked (collector output or the absence citation).
- Score from the low anchors.
- Spend the effort on step 6: make the action items a starter plan naming the first functions to test, the cases each needs, and the one command that will run them, ordered by where a bug would hurt most.

## Output Format

Write the report to `docs/testing-review.md` at the root of the repository that contains the target, unless the user gives a path. For a review scoped to a subdirectory or file set, write `docs/testing-review-<scope-slug>.md` (for example `docs/testing-review-scripts.md`) so a scoped run does not replace the whole-repo report.

```markdown
# Software Testing Fitness Report

**Target:** <path(s) or scope reviewed; project type>
Config: <copied from resolver output>
Effective weights: <copied from resolver output>

## Direct Answer

(Only when the user asked a specific question. Answer it in 2-4 sentences before the scores.)

## Summary

Overall fitness score: X.X / 10 — <status band> (mean of <list of scored dimensions>; <CRITICAL cap applied / not applied>)

| Dimension | Score | Key Finding |
|-----------|-------|-------------|
| Test Pyramid Balance | X/10 | ... |
| Test Quality | X/10 | ... |
| Coverage Strategy | X/10 | ... |
| Performance Testing | X/10 or N/A — reason | ... |
| Debugging Support | X/10 | ... |
| CI Integration | X/10 | ... |

Test inventory: <counts per level and per language, and the command used for each>

## Detailed Findings

### Finding 1: [Title]
- **Severity:** CRITICAL / HIGH / MEDIUM / LOW
- **Confidence:** X/10
- **Dimension:** [which scoring dimension]
- **Location:** file:line (or absence citation per rubric.md)
- **Description:** What the issue is and why it matters.
- **Evidence:** The specific code pattern found.
- **Impact:** What could go wrong in production.
- **Remediation:** Concrete fix naming the function or behavior to test and the cases to cover.

(repeat for each finding, ordered by severity)

### Test Pyramid Balance (X/10)
**Evidence:** [collector output, counts per level, execution time]
**Strengths:** ...
**Gaps:** ...

(repeat for each dimension; for N/A dimensions, one line giving the reason)

## Action Items (up to 5, by impact)

1. [SEVERITY] Description naming the function/file to change -- file:line
2. ...

## Reference

Checks from `review-testing/references/checklist.md`; scores from `review-testing/references/rubric.md`. Based on [Fundamentals of Software Testing](https://jeffbailey.us/blog/2025/11/30/fundamentals-of-software-testing/) and [Fundamentals of Software Quality Assurance](https://jeffbailey.us/blog/2025/12/16/fundamentals-of-software-quality-assurance/).
```
