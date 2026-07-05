---
name: analyze
description: >
  Cross-check the planning artifacts for consistency before implementation begins. Use
  after `plan`, or on "check the plan", "are these consistent", "review before we build".
  Read-only: it reports gaps and contradictions across problem/spec/plan/ADRs; it does
  not write code.
---

# Analyze

A consistency gate over the artifact set. Catches the drift that causes expensive rework:
scope in the spec that the plan never addresses, ADRs that contradict the constitution,
function contracts with no corresponding requirement.

## Inputs
- `specs/<feature>/{problem,spec,plan}.md`, `docs/adr/*.md`,
  `.specify/memory/constitution.md`

## Procedure
1. Traceability: every MVP item in spec.md maps to something in plan.md, and vice-versa
   (no orphan components, no unbuilt requirements).
2. Consistency: no ADR contradicts another ADR or the constitution. Terminology is used
   one way across all files.
3. Testability: every acceptance signal in the spec is checkable by the planned design.
4. Report findings by severity. Do not fix — report, so the human decides.

## Output format
End with:
`Analyze result — <feature>: <n> issue(s). Blocking: <n>. Proceed to implementation: YES | FIX FIRST`

## What this skill must not do
- Do not edit the artifacts or write code. Report only.
