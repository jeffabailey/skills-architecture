# Skill-improvement loop

The recurring skill-creator pass over the user's skills.

## Scope

- Three repos: `~/Projects/skills`, `~/Projects/skills-writing`, and `~/Projects/skills-architecture`.
- Pick targets from the skills that changed since the last run:
  `git log --since=<last run> --name-only --format= -- skills/ | cut -d/ -f1-2 | sort -u` in each repo.
- Work on changed skills only, plus any skill the user names.
- Edit only the target skill's own folder. Leave the user's uncommitted work alone.

## Fan-out

- At most 6 subagents per run, and at most 2 per skill (one with the skill, one baseline).
- Before you start an agent, check that a script cannot give the answer.
- Say once which agents run. Then stay quiet until the combined result.

## Subagent brief

- Return the report as text; the harness refuses a Write call for a report file.
- Put scratch output only in the scratchpad, through a Bash heredoc.
- Run `git status --short` in each repo you touched before you report.

## Method

- Take a baseline before you edit. Compare old against new with stricter assertions.
- Keep the eval workspace in the scratchpad, not in the repo.
- If a benchmark comes out empty at +0.00, check the discovery code of `aggregate_benchmark.py` before you rename directories.
- After a change, run `scripts/test-in-vm.sh` and the `version-skills` check.
- In jeffbaileyblog drafts, keep the profanity. It is the author's voice.
