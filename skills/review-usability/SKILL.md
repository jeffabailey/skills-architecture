---
name: review-usability
description: Walks a live website's top tasks in a browser and scores its usability. Use when asked to review or improve a site's usability, walk its top tasks, or why visitors can't find or finish things. For WCAG checks of templates, use review-accessibility.
metadata:
  version: "1.0.2"
---

# Website Usability Review

Evaluate how well people can use a **running website**: learn it on a first visit, finish tasks quickly, find their way back, avoid mistakes, and leave satisfied. Judge rendered pages and real interactions, not source code.

Scope against `review-accessibility`: completing a top task **by keyboard** is in scope here, because the article treats keyboard access as efficiency (Mistake 4). Screen-reader behavior, ARIA, color contrast, and WCAG conformance are not; note them in one line and point to `review-accessibility`.

## Domain Knowledge

The rubric is the article, fetched on every run so the review tracks its current version.

Download it before doing anything else:

```bash
ARTICLE_URL="https://jeffbailey.us/blog/2026/01/01/fundamentals-of-software-usability/llm.txt"
CACHE_DIR="${TMPDIR:-/tmp}/review-usability"
ARTICLE="$CACHE_DIR/fundamentals-of-software-usability.txt"
mkdir -p "$CACHE_DIR"
if curl -fsSL --max-time 20 -A "skills-review-usability/1.0" "$ARTICLE_URL" -o "$ARTICLE.tmp" \
   && grep -q "Learnability" "$ARTICLE.tmp"; then
  mv "$ARTICLE.tmp" "$ARTICLE"
  echo "SOURCE: live $ARTICLE_URL (fetched $(date '+%Y-%m-%d %H:%M %Z'))"
else
  rm -f "$ARTICLE.tmp"
  echo "SOURCE: fallback references/wisdom.md (live fetch failed)"
fi
```

Then extract only the sections the review uses, about a quarter of the article (roughly 11 KB of 41 KB). The rest (introductions, misconceptions, future trends) never changes a score:

```bash
SRC="$ARTICLE"; [ -f "$SRC" ] || SRC="${CLAUDE_SKILL_DIR:-skills/review-usability}/references/wisdom.md"
awk '/^## /{k2=($0 ~ /^## Section (6|7|9):/); k3=0}
     /^### /{k3=($0 ~ /^### (When .* Fails|Quick Check:)/)}
     k2||k3' "$SRC" > "$CACHE_DIR/rubric-sections.md"
grep -c '^#' "$CACHE_DIR/rubric-sections.md"   # expect about 24 headings
```

Read `rubric-sections.md`. If it has fewer than about 15 headings, the article was restructured: read the whole source instead. When the live fetch failed, the source is `references/wisdom.md`, the same article synced weekly by `.github/workflows/sync-wisdom.yml`; its `Last updated:` line dates the snapshot.

What each extracted section is for:

- **When … Fails** and **Quick Check** for each of the five dimensions: the questions each dimension is scored against. Open a dimension's **Design Patterns** subsection only when a remediation needs it.
- **Common Usability Mistakes** (Section 7). Treat each one as a named finding type.
- **Usability Testing** (Section 6). It shapes the "Validate with real users" section of the report.
- **When NOT to Focus on Usability** (Section 9). Use it to keep recommendations proportionate to the site.

`references/browser-recipes.md` holds the browser scripts for the walkthrough (viewport size, content offset, keyboard reach, shortcut probes, render-error scan, Back-button probe). Run these instead of writing page scripts.

If the article contradicts this file, the article wins; this file only describes the procedure.

## Workflow

1. **Load the rubric.** Run the fetch and extraction above and read the extracted sections.

2. **Profile the site.** Take the target URL from the user; if there is none, ask for one. Identify the kind of site (blog or docs, marketing, e-commerce, web app, or a single static or placeholder page) and its primary visitors. If the user has analytics or Search Console data, use it to find the pages and entry points real visitors use. Otherwise, infer them from the navigation, the sitemap (`/sitemap.xml`), and the home page.

   - **Local target:** a local build or preview server is fine for checking fixes before they deploy. Some things only the real host shows: HTTP caching headers, the custom 404 page (a static server substitutes its own), compression, and speed. Check those against the live URL, and label each finding with the host it came from.
   - **Re-review:** when a previous usability report exists, read `references/re-review.md` first.

3. **Define 1 to 5 top tasks, as many as the site supports.** A top task is something a visitor came to do. For a content site that usually means: land on an article from search and get the answer; find related content; search the site; browse a topic or category; copy a code sample; subscribe or follow. A single static page may support only one or two (read it, follow its link); don't pad the list with tasks the site has no reason to offer.

   Confirm the task list with the user when they are available, because the wrong tasks make the whole review wrong (the article's "When Usability Testing Fails"). When nobody can confirm (a non-interactive run, or the user said "just do it"), infer the tasks from the navigation, sitemap, and home page, proceed, and mark each one **Unconfirmed (inferred from <source>)** in the Top Tasks table so the reader knows to check them.

   **Budget.** A full checklist pass on every task at two viewports does not fit one session, so set the scope before walking: at most about 12 distinct pages, every task at desktop, the one or two most important tasks also at phone width and by keyboard, and the high-yield checks first (answer placement, search, related content, Back, 404, phone layout). Anything the budget leaves out goes under **Not Verified** by name, so silence is never read as a pass.

4. **Walk each task.** Use a browser automation tool if one is available (Playwright, Chrome DevTools, or a similar MCP server), at a desktop viewport (about 1280px) and, for the tasks the budget names, a phone viewport (about 390px) and keyboard alone. For each step, record the URL, what was clicked or typed, what happened, and a screenshot path when you can capture one. With no browser tool, fetch HTML with `curl` and mark every interaction-dependent check (search results, menus, focus behavior, animations) **not verified**.

   - **Viewports:** record each viewport's actual width x inner height (viewport recipe); if the tool cannot resize, use the popup recipe.
   - **Cache:** start from a fresh profile or reload with the cache bypassed, so you judge what a new visitor gets.
   - **Timing:** after an action that triggers a CSS transition, wait past it before reading computed styles, or you will read the starting value.

5. **Run the checklist.** Evaluate the walked pages against `references/checklist.md`. Every finding needs a URL plus the element or step where it occurred.

6. **Translate before judging.** The article's patterns describe applications in general. Map each one to this site before scoring it, for example: "undo" on a content site is a working back button and reversible filters; "bulk operations" rarely apply. Mark a check **N/A** when the site has no matching interaction, and never lower a score for a pattern the site has no reason to offer. When a page is slow only in the browser session and fast with `curl`, list it under Not Verified.

7. **Score each dimension** on a 1-10 scale against its quick-check questions. A score needs evidence from the walkthrough. When a dimension has fewer than two checks the site gives you anything to observe (on a single static page, Error Prevention may have only a 404), write **N/A — <reason>** instead of a number, or give the score with "(thin evidence: <what was observed>)". The Overall score is the mean of the numeric dimensions, one decimal, and the report says which were averaged.

8. **Find patterns.** An issue repeated across a page template (every article, every category page) outranks a one-off, because fixing the template fixes every page.

9. **Self-check, then write the report** (format below), including a short plan for testing the top tasks with real users. Before writing, confirm:
   - every Detailed Finding's **Location** has a full `https://` URL (or the local URL plus host label) **and** the element or task step; a finding that only names a template ("article template at 390px") gets the URL of the page where it was seen;
   - the header records both viewports as width x height and the browser tool;
   - each top task is marked confirmed or Unconfirmed, and there are 1 to 5 of them;
   - the Overall equals the mean of the numeric scores.

## Confidence and Severity

Only report findings with confidence >= 7/10. For each finding, check:

- Did you observe it on the live site, rather than infer it from how sites usually work?
- Can you name the URL and the element or step?
- Would a typical visitor on a top task run into it?

If any answer is no, leave it out. An expert walkthrough predicts problems; only real users confirm them. Say so in the report instead of inflating confidence.

Severity:

- **CRITICAL** — a top task cannot be completed (a broken search, a dead primary navigation link, content hidden on mobile).
- **HIGH** — a top task completes, but most visitors will struggle or give up (the answer sits below several screens of preamble; there is no route from an article to related content).
- **MEDIUM** — friction that slows visitors or makes them hesitate (inconsistent labels across templates, weak link affordance, no search shortcut).
- **LOW** — polish (micro-interactions, minor visual inconsistency).

## Scoring Dimensions (1-10 each)

Score each dimension against the article's matching **Quick Check** questions and **When … Fails** signs:

1. **Learnability** — Can a first-time visitor complete the top tasks without help? Familiar layout and icon conventions, discoverable features, clear link and button affordances.
2. **Efficiency** — How many steps and how much scrolling does a top task take? Answer placement, search quality and speed, keyboard access, navigation depth, page speed as the visitor feels it.
3. **Memorability** — Would a returning visitor find their way again? Consistent navigation, terminology, and visual layout across page templates; stable, predictable URLs.
4. **Error Prevention and Recovery** — Are dead ends and mistakes prevented, and easy to recover from? Helpful 404 pages, empty-search results, form validation, a back button that works, reversible filters.
5. **Satisfaction** — Does the site feel polished, respectful, and responsive? No layout shift or intrusive interruptions, readable typography, responsive interactions.

## Output Format

Write the report to the path the user gives. Otherwise, write it to `docs/usability-review.md` in the current working directory, unless that directory is the reviewed site's own repository and the user hasn't asked for the report to live there. In that case, ask for a path or use a scratch or temporary directory, so the review doesn't leave an untracked file in their site. Keep screenshots next to the report.

```markdown
# Usability Review: <site>

Rubric source: <the fetch step's SOURCE line, without its "SOURCE:" prefix>
Reviewed: <date> · Viewports: desktop <w>x<h>px, phone <w>x<h>px · Browser tool: <name, or "none (HTML only)"> · Target: <live URL or local build>

## Summary

| Dimension | Score | Key Finding |
|-----------|-------|-------------|
| Learnability | X/10 | ... |
| Efficiency | X/10 | ... |
| Memorability | X/10 | ... |
| Error Prevention and Recovery | X/10 | ... |
| Satisfaction | X/10 | ... |
| **Overall** | **X/10** | Mean of <dimensions averaged> |

A dimension may read `N/A — reason`. On a re-review, add a "Prev" column after Score.

## Prior Findings (re-review only)

| # | Finding | Status | Evidence |
|---|---------|--------|----------|

## Top Tasks Walked

| Task | Confirmed? | Completed? | Steps | Where it got hard |
|------|-----------|-----------|-------|-------------------|

## Detailed Findings

### Finding 1: [Title]
- **Severity:** CRITICAL / HIGH / MEDIUM / LOW
- **Confidence:** X/10
- **Dimension:** [scoring dimension]
- **Article mistake:** [one of Section 7's mistakes, or "none"]
- **Location:** full URL (https://...), plus the element or task step
- **Evidence:** What you did and what happened, with a screenshot path if captured.
- **Impact:** Which visitors are affected, and on which task.
- **Remediation:** A concrete change, naming the template or component to edit when it can be identified.

(repeat, ordered by severity; template-wide issues first)

## Top Action Items (up to 5, by impact)

1. [SEVERITY] Description -- URL or template

## Not Verified

Checks skipped for lack of a browser tool, access, or budget, so nobody reads silence as a pass.

## Validate with Real Users

A five-person, task-based test plan for the top tasks: the task prompts, what to observe, and what result would confirm or refute each HIGH or CRITICAL finding.

## Reference

Based on [Fundamentals of Software Usability](https://jeffbailey.us/blog/2026/01/01/fundamentals-of-software-usability/) and guidance from https://jeffbailey.us/categories/fundamentals/
```

Rank action items by how many visitors a fix helps on the top tasks, then by severity, then by effort.
