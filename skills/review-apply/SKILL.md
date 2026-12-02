---
name: review-apply
description: Fixes the action items of a fitness report from a GitHub issue or local file, then closes the issue. Use when asked to apply a fitness report, address review feedback, fix review issues, or when given a report's issue URL or number. To produce a report, use review-full.
metadata:
  version: "1.0.3"
---

# Apply Fitness Report

Pull a fitness report from a GitHub issue or a local file, fix each action item in the codebase, and close the issue when done.

## Workflow

### Step 1: Locate the Report

Determine the report source from the user's input:

| Input | Source type |
|---|---|
| Starts with `https://`, or is a number with or without `#` (`17`, `#17`) | **GitHub issue** |
| A file path (contains `/` or ends in `.md`) | **Local file** |
| No input | **Auto-discover** |

#### GitHub issue

Before the first `gh` call on an issue, read `references/github-source.md`: it pins the repository that every later call must use, and holds the Step 6 comment and close commands.

#### Local file

Read `docs/fitness-report.md` (or the path the user gave). If the file is missing, tell the user and stop.

#### Auto-discover (no input)

1. Look for the most recent open issue with the `fitness-review` label:

   ```bash
   gh issue list --label fitness-review --state open --limit 1 --json number,title,createdAt
   gh repo view --json nameWithOwner -q .nameWithOwner
   ```

   The second command prints this checkout's `<owner>/<repo>`. Keep it with the issue number: every `gh` call in Step 6 needs both.

2. Check whether `docs/fitness-report.md` exists and read its `**Date:**` line. If the report has no such line, use the file's last commit date, or its modification time when it is not committed.
3. If only one source exists, use it. If both exist, use the newer one and tell the user which you picked and why, since a local run of review-full usually supersedes an older CI issue (and vice versa). An issue picked here is a GitHub issue source from now on.
4. If neither source exists, tell the user and stop.

Record the source type; Step 6 depends on it.

#### Check the report is still current

Reports age. A local `docs/fitness-report.md` often stays in the repo after its items were applied, and line numbers drift as code changes. Before parsing, list the commits that touched the files the report cites since it was written:

```bash
git log --oneline --since="<report date> 00:00" -- <cited paths>
```

Report dates are usually a day with no time, so this includes commits from earlier that same day; treat those as "possibly before the report", not proof. Judge commits by what they changed, not by their titles: an ordinary `fix:` commit resolves items as often as one titled "apply review". If cited files changed, say up front that some items may already be fixed. The Step 3 triage confirms item by item.

### Step 2: Parse Action Items

Extract the `Top … Action Items` section (any heading that starts with `Top` and contains `Action Items`: review-full writes `Top 10 Action Items`, domain reports write `Top Action Items (...)`). Producers are not perfectly consistent, so parse tolerantly. All of these are the same item shape:

```
1. [HIGH] description - `path/file.py:60-63,123-139`, `other.yml:35`
1. [HIGH] description — path/file.py:60
1. **[HIGH]** description — path/file.py:60
```

For each item, capture:

- **Priority** — CRITICAL, HIGH, MEDIUM, or LOW (with or without bold)
- **Description** — the text between the priority and the final ` - ` or ` — ` separator
- **Locations** — every `path:lines` reference after the separator. There may be several, with ranges (`60-63`) and comma lists (`60-63,123-139`). Globs such as `skills/review-*/SKILL.md` mean "every matching file". Some items have no location at all; that is fine.

Build a work list ordered CRITICAL, HIGH, MEDIUM, LOW, keeping report order within a priority.

### Step 3: Triage Action Items

Read the current code for every item before classifying it. The report's line numbers point at the code as it was when the report was written, so find the cited code by its content (function name, config key, quoted string), not by line number.

Classify each item as one of:

- **Actionable** — A concrete code or config change can be made now (e.g., "add trigger tests for review-maintainability", "add `--max-turns` flag")
- **Already resolved** — The current code no longer has the problem. Cite the evidence: the `file:line` showing the fix and, where you can, the commit that fixed it. To find that commit, search for when the cited snippet disappeared: `git log -S'<snippet from the report>' --oneline -- <file>` (the newest hit is usually the removal; `git show <hash>` confirms it)
- **Deferred** — The item needs external decisions or new infrastructure, or is out of scope (e.g., "implement semantic versioning", "add external alerting")

Present the triage to the user:

```
## Action Items Triage

Source: issue #42 (opened YYYY-MM-DD) | docs/fitness-report.md (dated YYYY-MM-DD)

### Will Address Now
1. [HIGH] description — approach

### Already Resolved
2. [HIGH] description — evidence

### Deferred (requires discussion)
3. [MEDIUM] description — reason

When done: <comment on and close issue #42 | show summary only>
```

Ask the user to confirm before proceeding. Stating what happens in Step 6 here lets one confirmation cover the whole run, including the issue close. If the user changes which items to address, follow them.

When nothing is actionable (every item is already resolved or deferred), still present the triage and still ask; skip only Step 4. The confirmation is what authorizes any issue action, and closing an issue on which this run did no work needs the user's agreement. For a GitHub source with deferred items, the "When done" line must say what happens to them, because the issue is often their only tracker. For example:

```
When done: comment on #17 and close it. Deferred item 3 has no other tracker:
open a follow-up issue for it, list it as unresolved in the closing comment,
or keep #17 open?
```

Then go to Step 5.

### Step 4: Address Each Actionable Item

For each actionable item, in priority order, make the change, then **verify it** — run the tests closest to the change.

Follow these principles:
- Make the **minimum change** needed to address the finding
- Refactor only what an action item names; leave code the report scored 8-10 as it is
- If an action item references multiple files or a glob, address every location
- If an item turns out larger or riskier than the triage suggested, stop and check with the user
- Add a dependency only when an action item requires it
- Ask before changing CI/CD pipelines
- Delete files only when an action item calls for it
- Leave commits and pushes to the user unless they ask

If no test covers a change (common for shell scripts and config), check behavior instead: run `bash -n` or the tool's validator, and exercise the changed branch, for example by putting a stub of the failing command first on `PATH`. Say in the summary that this was a manual check, not a test.

After all items are done, run the project's full check suite once. Several small edits can interact, and a per-item test run will not catch that. Use the commands CI runs (`.github/workflows/`, `Makefile`, `package.json`, root `pyproject.toml`). If the repo has none of these at its root, run the suite of each package you touched instead, for example `uv run --with pytest pytest` in each directory with its own `pyproject.toml` (`--with` covers projects that don't declare pytest). Name the commands in the summary so the reader knows what "checks pass" covered.

### Step 5: Summarize Changes

```markdown
## Changes Applied

### Addressed
1. [HIGH] description — what was changed
   - `file:line` — edit summary

### Already Resolved
1. [HIGH] description — evidence

### Deferred
1. [MEDIUM] description — reason for deferral

### Verification
- Tests run: [commands and pass/fail]
- Files modified: [count]
```

Report failures as failures. If a check failed or an item was only partly addressed, say so in the summary.

### Step 6: Close the Report

#### GitHub issue source

Comment on the issue and handle deferred items with the commands in `references/github-source.md`, passing `-R <owner>/<repo>` from Step 1.

Close the issue only when the user agreed at the triage, every actionable item was addressed, and the checks pass. With zero actionable items, the close rests on the user's answer, not on "nothing failed".

If something failed or was left half done, leave the issue open and say why in the comment. A closed issue tells the team the work is finished, so closing on a failure hides it.

#### Local file source

Skip issue closing. Present the Step 5 summary to the user. Leave the report file as it is unless the user asks to edit or delete it.
