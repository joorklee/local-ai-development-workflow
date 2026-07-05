---
name: specify
description: >
  Turn a rough idea into a problem statement and a scoped MVP spec BEFORE architecture
  or code. Use at the very start of a feature, or on "let's spec this out", "what's the
  MVP", "write the problem statement". Produces problem.md and spec.md. Always run this
  before `clarify` and `plan`.
---

# Specify

Produces the two foundational artifacts: the problem statement and the scoped spec
(MVP / post-MVP / non-goals). Reads the constitution for the framing rubric.

## Inputs
- `.specify/memory/constitution.md` (§2 problem framing, §3 scope tiers)
- Whatever the human has said about the idea so far.

## Procedure
1. Draft `specs/<feature>/problem.md` answering §2: who has the problem, cost today,
   testable definition of "solved", explicit out-of-scope.
2. Draft `specs/<feature>/spec.md` from `templates/spec.md`, splitting scope into the
   three tiers (MVP = smallest thing delivering core value; post-MVP = deferred-but-listed;
   non-goals). Include the core domain entities and the primary user flow.
3. Do NOT resolve every ambiguity here — leave open questions marked `> TBD (clarify)`.
   The `clarify` skill exists to resolve them next.

## Output format
Write problem.md and spec.md, then end with:
`Specify result — <feature>: problem.md + spec.md drafted. Open questions: <n>. Next: clarify.`

## What this skill must not do
- Do not choose technologies or design architecture (that's `plan`).
- Do not pad the MVP. If it can be cut and core value still lands, it is not MVP.
