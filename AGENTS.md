# Agent Instructions

## Skill versioning

Any change inside a skill's directory under `skills/`, `references/` and `scripts/` included, raises that skill's version. Before committing, run `jbb-skills:version-skills`; done means its `check` exits 0. If that skill is unavailable, pick the level from the table in `skills/version-skills/SKILL.md` and run `python3 skills/version-skills/scripts/skill_version.py bump <patch|minor|major> <skill>…` and then `… check`. The script also raises `plugin.json` and `.claude-plugin/plugin.json`, which Claude Code needs to deliver the update.

Skills in `.agents/` are vendored and pinned by hash in `skills-lock.json`. Leave them unversioned.

## Tests

Run `scripts/test-in-vm.sh` (pytest, ruff, structure tests in the `local-dev` VM). Extra arguments go to pytest.

## Pointers

- Before adding, removing, or renaming a skill, read `CONTRIBUTING.md` § Conventions and § Adding or removing a skill.
- When the recurring skill-creator loop runs, follow `docs/skill-improvement-loop.md`.
