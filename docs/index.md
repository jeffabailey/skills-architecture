# Project Fitness Review Skills

Claude Code skills that review software project fitness across architecture, security, reliability, testing, performance, algorithms, data, accessibility, process, and maintainability. Based on the [Fundamentals series](https://jeffbailey.us/categories/fundamentals/).

## Skills Overview

| Skill | What It Reviews |
|-------|-----------------|
| `review-architecture` | Coupling, cohesion, layering, modularity, naming, API design, maintainability |
| `review-security` | Input validation, auth, data protection, dependencies, error handling, crypto |
| `review-reliability` | Observability, availability, timeouts, CI/CD, incident readiness, capacity |
| `review-testing` | Pyramid balance, test quality, coverage, perf testing, debugging, CI integration |
| `review-performance` | Algorithmic efficiency, database design, caching, scalability, resources |
| `review-algorithms` | Algorithm choice, data structure selection, complexity, concurrency safety, correctness |
| `review-data` | Schema design, migration safety, data integrity, query correctness, data modeling |
| `review-accessibility` | Semantic HTML, keyboard nav, screen reader, color/contrast, responsive design |
| `review-process` | Documentation, workflow, code review, dependencies, organization, portability |
| `review-maintainability` | Structural complexity, understandability, technical debt, coupling depth, code smells |
| `review-full` | All of the above with weighted scoring |
| `review-usability` | Learnability, efficiency, memorability, error prevention, satisfaction on a live URL (not part of `review-full`) |
| `review-jit-test-gen` | Generates tests for changed code and proves each one catches a regression (no scores) |
| `review-apply` | Applies fitness report findings from GitHub issues or local files (no scores) |
| `fitness-config-init` | Creates a project's `fitness-config.toml` for its purpose |

Each domain skill produces scores (1–10) with `file:line` evidence and prioritized action items.

## How It Works

The skills install into Claude Code as the `skills-architecture` plugin (see the [README](../README.md)). They trigger on slash commands (`/skills-architecture:review-architecture`) or natural language ("review the architecture of this project"). Each skill identifies the scope, walks its domain checklist gathering evidence, scores each dimension 1–10 with `file:line` citations, and writes a markdown report to `docs/`.

The `review-full` orchestrator runs all domain skills in parallel and combines their results into one fitness report with a weighted overall score.

## Reports

Domain skills write reports to `docs/<domain>-review.md`; the full review writes `docs/fitness-report.md`. The built-in default weights below apply when a repository has no `fitness-config.toml`; a tracked `fitness-config.toml` overrides them (see the [README](../README.md)):

| Domain | Weight |
|--------|--------|
| Architecture | 14% |
| Security | 14% |
| Reliability | 10% |
| Testing | 10% |
| Performance | 10% |
| Algorithms | 10% |
| Data | 10% (skipped if no database code) |
| Accessibility | 8% (skipped for backend-only projects) |
| Process | 8% |
| Maintainability | 6% |

A skipped domain's weight redistributes proportionally across the remaining domains.

## Further Reading

- [Fundamental Skills](https://jeffbailey.us/blog/2026/02/21/fundamental-skills) — design article on the trade-offs
- [Architecture Decision Records](adrs/ADR-000-skill-based-review-architecture.md) — key design decisions
