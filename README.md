# skills-architecture

Project fitness review skills, with the `fitness-config.toml` resolver they read.

Author: [Jeff Bailey](https://jeffbailey.us/resume/)

## Install

As a Claude Code plugin:

```bash
claude plugin marketplace add jeffabailey/skills-architecture
claude plugin install skills-architecture@skills-architecture
```

## Skills

| Skill | Scores |
|-------|--------|
| `review-architecture` | Coupling, cohesion, layering, modularity, naming, API design |
| `review-security` | Security fitness of code, CI/CD workflows, containers |
| `review-reliability` | Production reliability, observability, CI/CD quality |
| `review-testing` | Test pyramid, test quality, coverage |
| `review-performance` | Performance and scalability |
| `review-algorithms` | Algorithm and data-structure fitness |
| `review-data` | Data model and storage fitness |
| `review-accessibility` | Accessibility fitness |
| `review-process` | Development process and repo health |
| `review-maintainability` | Complexity, understandability, code smells |
| `review-full` | Runs all ten reviews and combines them into one weighted report |
| `review-usability` | Learnability, efficiency, memorability, error prevention, satisfaction. Walks a **live URL**, not source code, so it is not part of `review-full` |
| `review-jit-test-gen` | Generates tests for pending changes and proves each one catches a regression (no scores) |
| `review-apply` | Applies a fitness report's action items from a GitHub issue or local file (no scores) |
| `fitness-config-init` | Creates a project's `fitness-config.toml` for its purpose |

## fitness-config.toml

The config sets review weights, status thresholds, and scoring ranges. It is TOML, so `#`
comments are allowed. The resolver walks up from the target to find it. Proposals passed on
stdin are JSON; the file the gate writes is canonical TOML.

The write gate never rewrites a file that has comments, because a rewrite would delete
them. Edit a commented config by hand.

Resolver: `python3 scripts/fitness-config.py --help`. Tests: `scripts/test-in-vm.sh`.

## Versions

Each skill's `metadata.version` changes with its behavior. See `AGENTS.md`.
