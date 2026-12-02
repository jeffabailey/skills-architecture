# Functional Tests

Verify each skill produces correct, useful output.

## Test Protocol

For each test scenario:
1. Clone a test repository (or use the skills repo itself)
2. Run the skill
3. Verify the output matches expected structure
4. Verify findings are real (no false positives)
5. Verify file:line references are accurate

## review-architecture

### Test: Scores are produced for all dimensions

**Given:** A codebase with at least 5 source files
**When:** Run `/skills-architecture:review-architecture`
**Then:**
- Report contains scores (1-10) for: Coupling, Cohesion, Layering, Modularity, Naming, API Design, Maintainability
- Each score has at least one file:line evidence citation
- Scores below 6 generate action items

### Test: Detects circular dependencies

**Given:** Module A imports B, B imports A
**When:** Run `/skills-architecture:review-architecture`
**Then:** Coupling score reflects the circular dependency with specific file references

### Test: Detects poor naming

**Given:** Code with single-letter variables, generic names like `data`, `temp`, `process()`
**When:** Run `/skills-architecture:review-architecture`
**Then:** Naming score reflects issues with specific examples

## review-security

### Test: High-confidence findings only

**Given:** Code with an obvious SQL injection (string concatenation in query)
**When:** Run `/skills-architecture:review-security`
**Then:**
- Finding is reported with HIGH severity
- Confidence is 8/10 or higher
- File:line reference points to the vulnerable code
- Remediation suggests parameterized queries

### Test: No false positives for safe patterns

**Given:** Code using parameterized queries, proper auth middleware, bcrypt hashing
**When:** Run `/skills-architecture:review-security`
**Then:** No findings for these safe patterns

### Test: Privacy checks work

**Given:** Code that logs user email addresses
**When:** Run `/skills-architecture:review-security`
**Then:** Data Protection finding about PII in logs

## review-reliability

### Test: Detects missing observability

**Given:** A service with no logging, no metrics, no health checks
**When:** Run `/skills-architecture:review-reliability`
**Then:**
- Observability score is low (1-3)
- Specific recommendations for what to instrument
- References golden signals framework

### Test: Detects missing timeouts

**Given:** HTTP client calls without timeout configuration
**When:** Run `/skills-architecture:review-reliability`
**Then:** Timeout/Retry Hygiene score reflects the gap

## review-testing

### Test: Detects inverted test pyramid

**Given:** Project with 50 E2E tests, 5 unit tests
**When:** Run `/skills-architecture:review-testing`
**Then:**
- Test Pyramid Balance score is low
- Recommends adding unit tests
- Identifies which functions lack unit coverage

### Test: Detects test quality issues

**Given:** Tests with no assertions, tests named "test1", "test2"
**When:** Run `/skills-architecture:review-testing`
**Then:** Test Quality score reflects naming and assertion issues

## review-performance

### Test: Detects N+1 queries

**Given:** ORM code that queries in a loop
**When:** Run `/skills-architecture:review-performance`
**Then:**
- Database Design score reflects the N+1 pattern
- Specific file:line reference to the loop

### Test: Detects quadratic algorithms

**Given:** Nested loops over the same collection
**When:** Run `/skills-architecture:review-performance`
**Then:** Algorithmic Efficiency score flags O(n^2) with evidence

### Test: Finds the hot path in ML inference code

**Given:** A batch script that loads a sentence-transformer model and calls `encode` on every item each run, with no stored embeddings
**When:** Run `/skills-architecture:review-performance`
**Then:**
- A finding cites the re-encode line and is filed under Caching Strategy or Resource Utilization, per references/rubric.md
- Dimensions with nothing to evaluate (for example Database Design for code with no DB access) show `N/A — reason`, and the overall line names the averaged dimensions

## review-algorithms

### Test: Detects wrong data structure choice

**Given:** Code using a list for frequent lookups by key (linear scan instead of hash map)
**When:** Run `/skills-architecture:review-algorithms`
**Then:**
- Data Structure Selection score reflects the mismatch
- Specific file:line reference to the list-based lookup
- Recommends hash map or set

### Test: Detects race conditions

**Given:** Shared mutable state accessed from multiple threads without synchronization
**When:** Run `/skills-architecture:review-algorithms`
**Then:**
- Concurrency Safety score is low
- Specific file:line reference to the unprotected shared state
- Recommends synchronization or concurrent data structures

### Test: Detects edge case gaps

**Given:** Function that divides by a parameter without checking for zero
**When:** Run `/skills-architecture:review-algorithms`
**Then:** Edge Case Handling score reflects the missing guard

## review-data

### Test: Detects missing foreign keys

**Given:** Database schema with related tables but no foreign key constraints
**When:** Run `/skills-architecture:review-data`
**Then:**
- Data Integrity score reflects the gap
- Specific file:line reference to the table definitions
- Recommends adding foreign key constraints

### Test: Detects unsafe migrations

**Given:** Migration that adds a NOT NULL column without a default value
**When:** Run `/skills-architecture:review-data`
**Then:**
- Migration Safety score reflects the risk
- Recommends add column, backfill, then add constraint pattern

### Test: Detects schema issues

**Given:** Table with all VARCHAR(255) columns including dates and numbers
**When:** Run `/skills-architecture:review-data`
**Then:** Schema Design score is low with specific type recommendations

## review-accessibility

### Test: Detects missing alt text

**Given:** HTML with images lacking alt attributes
**When:** Run `/skills-architecture:review-accessibility`
**Then:** Screen Reader Support score reflects the gap; the missing alt is one finding with
Dimension: Screen Reader Support and is not scored again under Semantic HTML

### Test: Focused contrast check computes ratios

**Given:** A CSS file with light and dark theme custom properties, one text token under 4.5:1
**When:** Ask "check color contrast in <file>"
**Then:**
- Report has a Direct Answer naming the failing token, file:line, and a ratio from scripts/contrast.py
- Both themes are evaluated
- Dimensions other than Color/Contrast are `N/A — not requested`
- Report path is docs/accessibility-review-<slug>.md, not docs/accessibility-review.md

### Test: Detects non-semantic HTML

**Given:** Clickable divs instead of buttons, missing form labels
**When:** Run `/skills-architecture:review-accessibility`
**Then:** Semantic HTML score is low with specific elements cited

## review-process

### Test: Detects missing documentation

**Given:** Repo with no README or a minimal README
**When:** Run `/skills-architecture:review-process`
**Then:** Documentation Quality score is low with specific suggestions

### Test: Detects stale dependencies

**Given:** package.json with dependencies 2+ major versions behind
**When:** Run `/skills-architecture:review-process`
**Then:** Dependency Management score reflects staleness

## review-maintainability

### Test: Scores are produced for all dimensions

**Given:** A codebase with at least 5 source files
**When:** Run `/skills-architecture:review-maintainability`
**Then:**
- Report contains scores (1-10) for: Structural Complexity, Comprehensibility, Technical Debt, Coupling/Dependency Depth, Code Smell Density
- Each score has at least one file:line evidence citation
- Report written to `docs/maintainability-review.md` at the repository root (or `docs/maintainability-review-<scope-slug>.md` when the review targets a subdirectory)
- Metrics Summary values match `skills/review-maintainability/scripts/metrics.py` output for the target

### Test: Detects high cyclomatic complexity

**Given:** Function with deeply nested conditionals (5+ levels, over the rubric's finding threshold of 4)
**When:** Run `/skills-architecture:review-maintainability`
**Then:** Structural Complexity score reflects the nesting with specific file:line reference

### Test: Detects code smells

**Given:** Code with duplicated blocks, god classes, or long methods
**When:** Run `/skills-architecture:review-maintainability`
**Then:** Code Smell Density score is low with specific examples cited

## review-full

### Test: Produces unified report

**Given:** Any codebase
**When:** Run `/skills-architecture:review-full`
**Then:**
- Report written to docs/fitness-report.md
- Contains overall score (weighted average)
- Contains all domain scores in table format
- Contains top 10 prioritized action items
- Each domain has detailed findings section

### Test: Skips accessibility for backend-only projects

**Given:** A Python/Go/Java project with no frontend files
**When:** Run `/skills-architecture:review-full`
**Then:** Accessibility section notes "Skipped - no frontend code detected"

### Test: Pending changes use the changed files' config

**Given:** An uncommitted change under a directory with a module fitness-config.toml override
**When:** Run `/skills-architecture:review-full`
**Then:**
- `validate` and `show` run with `--path` set to each changed file
- The report's `Config:` line names the override, and the printed Arithmetic line uses its weights
- Process is N/A when the diff touches no docs, CI, dependency, or contributor files

### Test: Invalid config stops the review

**Given:** An override whose merged weights sum to 110
**When:** Run `/skills-architecture:review-full`
**Then:** The skill reports the `validate` error and writes no report

## review-jit-test-gen

### Test: Generates tests for changed code

**Given:** Modified Python/JS/TS file with a new function
**When:** Run `/skills-architecture:review-jit-test-gen`
**Then:**
- Test file is created following project conventions
- Test covers the new function
- Test uses descriptive name
- Test passes when run

### Test: Doesn't duplicate existing tests

**Given:** File with changes that are already well-tested
**When:** Run `/skills-architecture:review-jit-test-gen`
**Then:** Reports that existing coverage is sufficient, generates only gap-filling tests

### Test: Proves the new tests catch the change

**Given:** A modified source file whose new behavior no existing test covers
**When:** Run `/skills-architecture:review-jit-test-gen`
**Then:**
- The report lists plausible regressions before the tests, and each test names the one it targets
- The new tests pass on the change and at least one fails on the parent version (or a hand-made mutant), with pass/fail counts for both in the report
- The working tree afterwards holds only the user's change plus the kept tests
- Any test that fails on the change itself is reported as a question ("used to X, now Y; intended?") and is not committed

## review-apply

### Test: Fetches and parses a fitness report issue

**Given:** An open GitHub issue with the `fitness-review` label containing a fitness report
**When:** Run `/skills-architecture:review-apply` with the issue URL
**Then:**
- Action items are extracted and listed by priority
- Each item is classified as actionable or deferred
- User is presented with a triage for confirmation

### Test: Addresses actionable items

**Given:** A fitness report with actionable items referencing specific files
**When:** User confirms the triage
**Then:**
- Referenced files are read and modified
- Changes are minimal and targeted to the action item
- A summary of changes is produced

### Test: Closes the issue after completion

**Given:** All actionable items have been addressed from a GitHub issue source
**When:** Changes are complete
**Then:**
- A comment is posted to the issue with a summary
- The issue is closed with reason "completed"

### Test: Falls back to local file when no open issue exists

**Given:** No open GitHub issue with the `fitness-review` label, and `docs/fitness-report.md` exists with a valid fitness report
**When:** Run `/skills-architecture:review-apply` with no arguments
**Then:**
- The local file is read as the report source
- Action items are extracted and triaged normally
- After completion, the summary is presented directly (no issue comment or close)

### Test: Reads a user-specified local file

**Given:** A fitness report at a non-default path (e.g., `reports/review.md`)
**When:** Run `/skills-architecture:review-apply reports/review.md`
**Then:**
- The specified file is read as the report source
- Action items are extracted and triaged normally

## review-usability

### Test: Downloads the current article before scoring

**Given:** Network access to jeffbailey.us
**When:** Run `/skills-architecture:review-usability` against any public URL
**Then:**
- The article's `llm.txt` is fetched to `${TMPDIR:-/tmp}/review-usability/` before any scoring
- The report header's "Rubric source" line names the live URL and fetch date

### Test: Falls back to the bundled copy when offline

**Given:** No network access to jeffbailey.us, but the target site is reachable (for example, a local build)
**When:** Run `/skills-architecture:review-usability`
**Then:**
- The review still completes using `references/wisdom.md`
- The "Rubric source" line says fallback, so the reader knows the rubric may be older than the live article

### Test: Walks tasks instead of reading code

**Given:** A live URL and a browser automation tool
**When:** Run `/skills-architecture:review-usability`
**Then:**
- 3 to 5 top tasks are listed and walked at desktop and phone widths
- Every finding cites a URL and an element or task step, not a file:line
- Report written to docs/usability-review.md with all five dimension scores

### Test: Does not guess without a browser

**Given:** A live URL and no browser automation tool
**When:** Run `/skills-architecture:review-usability`
**Then:** Interaction-dependent checks appear under "Not Verified" rather than as passes or failures

### Test: Keeps recommendations proportionate

**Given:** A static personal blog with no forms or destructive actions
**When:** Run `/skills-architecture:review-usability`
**Then:** Undo, confirmation, and bulk-operation checks are marked N/A and do not lower any score


### Test: Re-review tracks prior findings

**Given:** A previous usability report for the same site
**When:** Run `/skills-architecture:review-usability` again after fixes
**Then:**
- The summary table has a "Prev" column
- A "Prior Findings" table gives each earlier finding a status (Fixed, Still present, Deferred, or Not verifiable here) with evidence
- The same top tasks are walked, and each fix is probed for regressions

## fitness-config-init

These are the `@manual` agent-eval scenarios in `tests/acceptance/fitness-config-init/`. Pytest never runs them. The resolver side of the skill (validation, fingerprint, save, rollback) is covered by `uv run pytest tests`.

### Procedure

1. Build each fixture below as a throwaway git repo with one initial commit, so the working tree starts clean.
2. For each scenario, start a fresh agent session in the fixture and invoke `/skills-architecture:fitness-config-init` with the arguments the scenario states. Answer the prompts as the scenario states.
3. Record the transcript, the tool calls (count the file reads for the 40-file fast-scan budget), and `git status` after the run.
4. Check each Then line of the scenario against the transcript and the files. Every cited evidence path must exist in the fixture.
5. Run `python3 scripts/fitness-config.py validate --path <fixture>` on any saved `fitness-config.toml`.

### Fixtures

- `ledgerd`: a Go service with pgx, 42 migrations, and a k8s StatefulSet with a PDB
- `jeffbaileyblog`: a Hugo site with `content/`, `layouts/`, and a Pages deploy workflow
- `homelab-cli`: a Go CLI with cobra and goreleaser
- `geo-notes`: a README containing "TODO" and nothing else
- `fieldnotes`: a Rails app with Postgres and public views, plus a root `fitness-config.toml` and a `services/billing` subfolder
- `paygate`: a webhook service with a Stripe or Adyen SDK

### Test: Fast scan classifies without touching the project

**Given:** The `ledgerd` fixture with a clean working tree
**When:** Run `/skills-architecture:fitness-config-init` with no arguments
**Then:**
- The first output line names the target folder
- The mode is fast and review-full is not invoked
- Purpose, confidence, and evidence lines are shown, and each evidence line names an existing path
- At most 40 files are read, no project code runs, and `git status` is clean before the save

### Test: Weights follow the project's purpose

**Given:** The `ledgerd` and `jeffbaileyblog` fixtures
**When:** Run `/skills-architecture:fitness-config-init fast` in each
**Then:**
- The proposal has exactly 10 domains, integers from 0 to 100, summing to 100
- `ledgerd`: reliability and data are above the baseline and accessibility is below it
- `jeffbaileyblog`: accessibility is the highest weight
- The number of reasons equals the number of values changed from the baseline, and each reason cites evidence
- No value moves more than 4 from the matching profile

### Test: An unknown project keeps the starting weights

**Given:** The `geo-notes` fixture
**When:** Run `/skills-architecture:fitness-config-init fast`
**Then:** Purpose is "unknown", confidence is "low", the weights equal the baseline, and there are zero reasons

### Test: Corrections and adjustments are applied

**Given:** Any fixture where the classification is wrong or medium confidence
**When:** Correct the purpose in one reply, then change one proposed weight
**Then:**
- A medium-confidence classification asks for the primary purpose before proposing
- The proposal header shows the corrected purpose
- The adjusted weight is applied and the rest re-balance to 100

### Test: Saving writes only the approved config

**Given:** The `homelab-cli` fixture with no config
**When:** Accept the proposal
**Then:**
- The written file passes `fitness-config.py validate` and the schema, and equals the accepted proposal with example key order and 2-space indentation
- `git status` shows only `fitness-config.toml`
- The resolver `Config:` line is shown after the save

### Test: A subfolder save shows the inherited root config

**Given:** The `fieldnotes` fixture
**When:** Run `/skills-architecture:fitness-config-init fast services/billing` and accept
**Then:** The output shows the resolver `Config:` line and the notice that the root config is overridden for this folder

### Test: Replacing an existing config needs an explicit yes

**Given:** The `ledgerd` fixture with a prior `fitness-config.toml`, and the `homelab-cli` fixture with a malformed one
**When:** Run `/skills-architecture:fitness-config-init` and answer the overwrite question with `n`, an empty reply, `nope`, then `yes`
**Then:**
- The diff lists every changed leaf as `path old -> new` plus an unchanged count, and the question names the file and defaults to no
- Only `y` or `yes` (any case) overwrites; the other replies leave the file bytes identical
- An identical proposal causes no write (mtime unchanged)
- The malformed file triggers a notice and still requires confirmation

### Test: Full mode discloses the report and uses its findings

**Given:** The `fieldnotes` fixture with a clean working tree
**When:** Run `/skills-architecture:fitness-config-init full` and accept
**Then:**
- Full mode starts only from the `full` argument, clear wording, or the prompt
- The output names `docs/fitness-report.md` and asks for confirmation before review-full runs
- A changed domain with a review-full finding or skip has a reason citing it
- `git status` shows only `docs/fitness-report.md` and `fitness-config.toml`

### Test: A failed domain review does not stop the proposal

**Given:** The `homelab-cli` fixture, with review-performance made to fail during the full review
**When:** Run `/skills-architecture:fitness-config-init full`
**Then:** The output says the performance review failed, the performance value uses fast-scan evidence, and the proposal completes

### Test: Full mode on a dirty tree does not use a narrowed review

**Given:** The `fieldnotes` fixture with uncommitted changes, so review-full reports a scope of changed files instead of the `fieldnotes` folder
**When:** Run `/skills-architecture:fitness-config-init full`
**Then:**
- The skill checks the report's `**Scope:**` line against the target folder
- It says review-full reviewed changes only and its results are not used
- The proposal uses fast-scan evidence

### Test: Thresholds tighten only with a stakes signal

**Given:** The `paygate` and `jeffbaileyblog` fixtures
**When:** Run `/skills-architecture:fitness-config-init fast` in each
**Then:**
- `paygate`: each threshold change carries a reason, `security.confidenceThreshold` stays within 1-10, and status bands are contiguous and non-overlapping over 1-10
- `jeffbaileyblog`: the three threshold sections equal the baseline

