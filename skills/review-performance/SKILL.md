---
name: review-performance
description: Scores performance and scalability fitness of services, CLIs, CI, batch, and ML code. Use when asked to check performance or scalability, find bottlenecks, N+1 or slow queries, review caching, or why something slows as data grows.
metadata:
  author: "Jeff Bailey (https://jeffbailey.us/resume/)"
  version: "1.1.3"
---

# Performance and Scalability Fitness Review

## Domain Knowledge

- `references/rubric.md` is the scoring source: severity definitions, 1-10 anchors per dimension, where a finding belongs, the N/A rule, and the overall-score computation.
- `references/checklist.md` is what to look for during the analysis steps, section by section.
- `references/wisdom.md` is optional background from the articles in the report's Reference line, with no rubric (about 86 KB). For a specific question, grep it by heading (for example `percentiles` or `stampede`) and read only the matching section.

## Configuration

Use the prompt's `## Resolved Config` block when present; otherwise run the resolver below and use its output as the only source of config.

```bash
python3 "${CLAUDE_SKILL_DIR}/../../scripts/fitness-config.py" show --path <target>
```

`${CLAUDE_SKILL_DIR}` is this skill's directory; the resolver ships two levels up in the plugin's `scripts/`. If your agent does not expand the variable, substitute the directory containing this `SKILL.md`.

`<target>` is the file or directory under review; module overrides above it merge with the root config. Copy the `Config:` and `Effective weights:` lines verbatim into the report header (see Output Format) as provenance; they record which config produced the scores, so a paraphrase or a pointer to another file breaks the trail. Take the status band from the `statusThresholds` in the JSON block between `<!-- BEGIN_EFFECTIVE_CONFIG_JSON -->` and `<!-- END_EFFECTIVE_CONFIG_JSON -->`.

The resolver starts from the target's location, not your working directory, so pass an absolute path when the target lives in another repository. When the request names several targets, run the resolver once per target. If every run prints the same `Config:` and `Effective weights:` lines, copy them once. If they differ, copy each pair, prefixed with its target (`Config (scripts/): ...`), and keep all of them in the header.

## Workflow

1. **Read the rubric and checklist** — Read `references/rubric.md`, then `references/checklist.md`.

2. **Scope and resolve** — Settle the target path(s) and run the resolver for each (see Configuration). Note the repository root that contains the target; the report goes there. Its contents are in the prompt's `## Scope Inventory`; with none, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/review-context.py" <target> --inventory`.

3. **Decide applicability** — For each of the six dimensions, decide whether the target has anything for it to evaluate (any DB access? any cache or repeated expensive work? any batch or streaming job?). Mark the rest `N/A` with a reason and a cited absence, per rubric.md. Placeholder scores then stay out of the average and out of review-full.

4. **Identify hot paths** — Find where work grows with input. The kind of code decides where to look:
   - Services: request handlers, API endpoints, message consumers, background workers.
   - CLIs and scripts: the `main`/entry point and the loop over files, rows, or items it processes.
   - CI: scripts called from `.github/workflows/` or similar; anything that walks the repo or fetches per item.
   - Batch and ETL: the per-record or per-batch loop and its reads and writes.
   - ML inference: model loading, `encode`/`embed`/`predict` calls, similarity loops, and whether results are recomputed each run.

   If the user named a symptom ("slow as post count grows"), start from the code that iterates over that collection.

5. **Trace data flow** — For each hot path, trace what gets queried, fetched, computed, and cached, from entry to output.

6. **Analyze the applicable dimensions** — Work through the matching `checklist.md` sections: algorithmic complexity (1, 5), database interactions (2), caching (3), scalability (4), resource utilization (6), data pipelines (7), and CLI/CI/batch/ML paths (8). Read the line before writing a finding; grep hits are leads, not evidence.

7. **Score** — Assign severities and dimension scores from `rubric.md`, each with file:line evidence. File each finding under the one dimension rubric.md assigns it.

8. **Write, then check** — Write the report, run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/check-report.py" <report>`, fix each `FAIL` (path, line, confidence, overall) until it exits 0. Then confirm from its cited lines, without re-opening files:
   - each one shows what the finding claims (line numbers drift as you read; fix them now);
   - no secret values appear in the report (cite them by file:line only).

## Confidence and Severity

Report only findings with confidence >= 7/10. Report a finding only when you read the pattern at its cited line and normal execution reaches it; a missed theoretical issue costs less than a noisy report.

`references/rubric.md` defines the severity levels (CRITICAL, HIGH, MEDIUM, LOW) with performance examples. Severity depends on whether the input grows and whether the path is hot, so state both in the finding.

## Scoring Dimensions (1-10 each)

1. **Algorithmic Efficiency** — Big-O complexity of hot paths, data structure selection, bounded vs unbounded collections
2. **Database Design** — N+1 queries, indexing, connection pooling, result set bounding, query patterns
3. **Caching Strategy** — Cache coverage (including repeated model inference), TTL/invalidation, stampede protection, bounded growth, observability
4. **Scalability Readiness** — Stateless design, downstream resilience, database scaling, async or concurrent processing, backpressure
5. **Resource Utilization** — Memory bounds, connection pools, timeouts, payload sizing, model/client reuse, inference batching, thread/goroutine management
6. **Data Pipeline Efficiency** — Incremental processing, validation placement, error isolation, idempotency, schema handling

## Output Format

Write the report to `docs/performance-review.md` at the root of the target's repository, unless the user gives a path. For a review scoped to a subdirectory or a file set, write `docs/performance-review-<scope-slug>.md` (for example `docs/performance-review-github-scripts.md`) so a scoped run keeps the whole-repo report. Use this structure:

```markdown
# Performance and Scalability Review

**Target:** <path(s) or scope reviewed>
Config: <copied verbatim from resolver output>
Effective weights: <copied verbatim from resolver output>

## Direct Answer

(Only when the user asked a specific question, such as "why does this get slow?" Two to five sentences answering it, pointing at the findings below.)

## Summary

Overall fitness score: X.X / 10 (mean of <list the scored dimensions>; <N/A dimensions> excluded) — <status band>

| Dimension | Score | Key Finding |
|-----------|-------|-------------|
| Algorithmic Efficiency | X/10 | ... |
| Database Design | X/10 or N/A — reason | ... |
| Caching Strategy | X/10 or N/A — reason | ... |
| Scalability Readiness | X/10 or N/A — reason | ... |
| Resource Utilization | X/10 or N/A — reason | ... |
| Data Pipeline Efficiency | X/10 or N/A — reason | ... |

## Detailed Findings

### Finding 1: [Title]
- **Severity:** CRITICAL / HIGH / MEDIUM / LOW
- **Confidence:** X/10
- **Dimension:** [which scoring dimension]
- **Location:** file:line
- **Description:** What the issue is, whether the path is hot, and how the input grows.
- **Evidence:** The specific code pattern found.
- **Impact:** What gets slower or fails, and at what scale.
- **Remediation:** Concrete fix with code example or specific steps.

(repeat for each finding, ordered by severity)

### Algorithmic Efficiency (X/10)
- Evidence: file:line references
- Issues found
- Recommendations

(repeat for each scored dimension; for N/A dimensions, one line with the reason)

## Top Action Items (by impact)

Up to 5; fewer is fine.

1. [CRITICAL/HIGH/MEDIUM] Description -- file:line
2. ...

## Reference

Based on [Fundamentals of Software Performance](https://jeffbailey.us/blog/2025/12/16/fundamentals-of-software-performance/), [Fundamentals of Software Scalability](https://jeffbailey.us/blog/2025/12/22/fundamentals-of-software-scalability/), [Fundamentals of Software Caching](https://jeffbailey.us/blog/2025/12/24/fundamentals-of-software-caching/) and guidance from https://jeffbailey.us/categories/fundamentals/
```
