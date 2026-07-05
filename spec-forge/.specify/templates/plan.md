# Plan — <feature>

> Produced by `plan` after the spec is READY TO PLAN. Stops at the implementation handoff.

## Architecture (C4)

### Level 1 — Context
```mermaid
C4Context
  title System context for <feature>
  Person(user, "User")
  System(sys, "<system>", "<what it does>")
  System_Ext(ext, "<external system>", "")
  Rel(user, sys, "uses")
  Rel(sys, ext, "calls")
```

### Level 2 — Container
```mermaid
flowchart TB
  subgraph sys[<system>]
    api[API service]
    worker[Worker]
    db[(Datastore)]
  end
  api --> db
  worker --> db
```

### Level 3 — Component
```mermaid
flowchart LR
  handler --> service --> repo --> db[(store)]
```

## Selected services & components
| Concern | Choice | ADR |
| --- | --- | --- |
| Datastore | <> | ADR-0001 |
| Runtime | <> | ADR-000x |

## Function contracts (the implementer builds to these, one at a time)
- `pkg.Thing.Do(ctx, in) (out, error)` — <contract: inputs, outputs, edge cases, the test it must pass>

## Delivery
- Install/packaging: <>
- License: <>
- Docs hosting: <>

## Handoff
Implementation proceeds per-function via Pi + Qwen with human review. Do not batch.
