# fitness-config-init: overview

The `fitness-config-init` skill proposes review weights that fit a project's purpose, and the resolver CLI validates and writes them. It shipped on 2026-09-29; see [the evolution page](../evolution/2026-09-29-fitness-config-init.md).

Decisions: [ADR-007](../adrs/ADR-007-purpose-profiles-with-bounded-judgment.md) (purpose profiles), [ADR-008](../adrs/ADR-008-strict-stdlib-validator.md) (strict validator), [ADR-009](../adrs/ADR-009-baseline-and-anchor-selection.md) (baseline and anchor), [ADR-010](../adrs/ADR-010-deterministic-write-gate.md) (write gate), [ADR-011](../adrs/ADR-011-rationale-printed-not-persisted.md) (rationale), [ADR-012](../adrs/ADR-012-resolver-package-split.md) (resolver package).

The resolver's output contract is beside the code: [`scripts/fitness_config/docs/`](../../scripts/fitness_config/docs/fitness-config-init-data-models.md).

## Who does what

| Concern | Owner | Why |
|---|---|---|
| Evidence gathering, purpose classification, weight judgment, rationale, conversation (mode, correction, confirm) | Agent, following SKILL.md and references | Needs reading and judgment; cannot be computed |
| Baseline, validation, canonical bytes, existing-vs-proposed diff, identical detection, overwrite refusal, atomic write, post-write verification | Resolver CLI (`fitness-config.py`) | Must be deterministic, testable in pytest, identical across agents |

The agent never writes, reads, or parses `fitness-config.toml` directly (US-08 rule, audited). It hands a JSON proposal to the resolver on stdin and relays the result.

## System context

```mermaid
C4Context
  title System Context: fitness-config-init
  Person(maint, "Maintainer", "Adopts fitness reviews for a project")
  System(skill, "fitness-config-init", "Agent Skill plus resolver CLI that proposes and writes a purpose-tuned fitness-config.toml")
  System_Ext(host, "Agent host", "Claude Code plugin or Agent Plugin runtime; executes SKILL.md, provides file-read and shell tools")
  System_Ext(project, "Target project", "Folder being configured: source, manifests, CI, existing fitness-config.toml chain")
  System_Ext(git, "git CLI", "Reports repository top-level; optional")
  System_Ext(reviewfull, "review-full skill", "Existing 10-domain fitness review; writes docs/fitness-report.md")
  Rel(maint, host, "Invokes /skills-architecture:fitness-config-init and answers prompts through")
  Rel(host, skill, "Loads and executes")
  Rel(skill, project, "Reads purpose evidence from and writes fitness-config.toml to")
  Rel(skill, git, "Asks for the anchor root via")
  Rel(skill, reviewfull, "Runs, in full mode only, for applicability evidence")
  Rel(reviewfull, project, "Writes docs/fitness-report.md into")
```

## Containers

```mermaid
C4Container
  title Container: fitness-config-init
  Person(maint, "Maintainer")
  System_Boundary(bundle, "skills bundle (plugin root)") {
    Container(skillmd, "SKILL.md workflow", "Markdown instructions", "Steps 0-8: probe, mode, scan, classify, propose, check, confirm, write, summarize")
    Container(signals, "purpose-signals.md", "Markdown reference", "Evidence signals per archetype and the confidence rubric")
    Container(profiles, "purpose-profiles.md", "Markdown table", "Six archetype weight profiles, floor 1, sum 100")
    Container(resolver, "fitness-config.py", "Python 3 stdlib CLI", "Baseline, strict validation, canonical render, diff, fingerprint, gated atomic write, show")
    ContainerDb(example, "fitness-config.example.toml", "TOML", "Mirror of built-in defaults; degraded-mode baseline")
    Container(rf, "review-full", "Existing skill", "10-domain review, unchanged")
  }
  System_Ext(project, "Target project files")
  System_Ext(git, "git CLI")
  Rel(maint, skillmd, "Chooses mode, corrects purpose, confirms overwrite via")
  Rel(skillmd, signals, "Classifies purpose using")
  Rel(skillmd, profiles, "Starts the proposal from")
  Rel(skillmd, git, "Resolves the anchor root with")
  Rel(skillmd, resolver, "Pipes the proposal on stdin to; reads baseline, diff and status from")
  Rel(skillmd, example, "Reads the baseline from, only when the resolver probe fails")
  Rel(skillmd, rf, "Invokes in full mode, scoped to the target folder")
  Rel(skillmd, project, "Reads at most 40 evidence files from")
  Rel(resolver, project, "Reads the ancestor chain from and atomically writes fitness-config.toml to")
  Rel(rf, project, "Writes docs/fitness-report.md to")
```
