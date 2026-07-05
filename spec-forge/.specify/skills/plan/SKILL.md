---
name: plan
description: >
  Design the architecture and record the decisions once the spec is clarified. Use after
  `clarify` reports READY TO PLAN, or on "design the architecture", "how should we build
  this", "what are the components". Produces plan.md (C4 + Mermaid), ADRs, and the
  services/standards choices. This is the LAST planning phase — it stops before any code.
---

# Plan

Turns a clarified spec into an architecture the human-in-the-loop implementation loop can
consume. Produces the C4 views as Mermaid, an ADR per architecturally significant choice,
and the concrete tech/service selections — then stops at the handoff (constitution §4).

## Inputs
- `specs/<feature>/spec.md` (clarified), `problem.md`
- `.specify/memory/constitution.md` (§4 architecture, §5 standards, §6 delivery)

## Procedure
1. Write `specs/<feature>/plan.md` from `templates/plan.md`: C4 Context, Container, and
   Component views as Mermaid; the function-level contracts the implementer will build to;
   the selected services/components and how they're installed.
2. For each architecturally significant choice (§4 definition), write
   `docs/adr/NNNN-<slug>.md` from `templates/adr.md`.
3. Note where Excalidraw exports are wanted; generate them by importing the Mermaid, not
   by emitting Excalidraw JSON.
4. STOP. Do not generate `tasks` or implementation code — the per-function loop (Pi +
   Qwen, human-directed) takes over from here.

## Output format
Write plan.md + ADRs, then end with:
`Plan result — <feature>: plan.md + <n> ADR(s). Function contracts ready: <n>. Handoff to implementation.`

## What this skill must not do
- Do not cross the seam into code generation or task breakdown.
- Do not make an architecturally significant choice without an ADR recording the why.
