---
name: clarify
description: >
  Resolve ambiguity in a feature spec BEFORE any plan or code is written. Use this
  whenever a spec.md exists but has open questions, unstated assumptions, or missing
  decisions — and always run it after `specify` and before `plan`. Trigger on
  "clarify the spec", "what's unresolved", "is this ready to plan", or any moment where
  the planning model would otherwise have to guess at intent. Do NOT let the model
  invent defaults; this skill's whole job is to make it ask instead.
---

# Clarify

Ambiguity resolved on paper is cheap; ambiguity discovered in code is expensive. This
skill runs a structured scan over the feature spec, finds the decisions that are missing
or under-specified, and interviews the human one question at a time — writing every
answer back into the spec so nothing is lost. It is the gate between `specify` and
`plan`. Nothing downstream is allowed to fill these gaps by guessing (constitution §1).

## Inputs

- `specs/<feature>/spec.md` (required — produced by `specify`)
- `specs/<feature>/problem.md`
- `.specify/memory/constitution.md` (for the standards that constrain answers)

## Procedure

### 1. Scan across the taxonomy

Read the spec and score each category below as **clear**, **thin**, or **missing**.
Do not skip a category just because the spec didn't mention it — silence is usually a
gap, not a decision.

1. Functional scope — exactly what is in the MVP vs deferred vs a non-goal.
2. Domain model — the core entities, their relationships, and lifecycle/states.
3. Actors & flows — who uses this, the primary happy path, key alternate paths.
4. Non-functional requirements — the *measurable* ones: latency, throughput,
   availability, data volume, concurrency. Vague ("fast") counts as thin.
5. Integrations & boundaries — external systems, APIs, sync vs async, ownership of data.
6. Edge cases & failure modes — empty/malformed input, partial failure, retries.
7. Constraints — deployment target, runtime, compliance, budget, hard deadlines.
8. Terminology — any term used two ways, or a domain term never defined.
9. Completion signals — how you'll know the MVP is done and correct (acceptance).
10. Placeholders — any TODO/TBD/"we'll decide later" left in the spec.

### 2. Ask, one question at a time

From the thin/missing categories, select the **highest-leverage** unknowns — the ones
that would most change the plan or architecture — and ask up to **5** questions, one at
a time. After each answer, integrate it before asking the next (the answer may resolve
or reshape later questions).

Rules for good questions:
- Ask the single most decision-changing thing first. An answer that only affects wording
  is not worth a question.
- Prefer concrete options over open prompts when the space is bounded
  ("Postgres, SQLite, or in-memory for the MVP store?") — it's faster to answer and
  pins the decision precisely.
- Never ask something the constitution already answers. Read it first.
- If an answer implies an architecturally significant choice, note that it will need an
  ADR at `plan` time.

### 3. Write back

After each accepted answer, update `spec.md` in place: replace the ambiguous text,
resolve the placeholder, or add the missing subsection. The spec is the durable record —
do not keep answers only in the conversation. Mark each resolved item so a later reader
sees it was decided deliberately, e.g. `> Resolved (clarify): store = Postgres — see ADR at plan time.`

### 4. Report readiness

When you've either resolved the top unknowns or hit 5 questions, stop and summarize:
- What was resolved and where it was written.
- What remains thin but is acceptable to carry into `plan` (with a reason).
- Any items flagged as needing an ADR.

Then state plainly whether the spec is **ready to plan** or needs another clarify pass.

## Output format

ALWAYS end with this block:

```
## Clarify result — <feature>
Resolved: <n> item(s)  ·  Questions asked: <n>/5
- <category>: <what was decided> -> written to spec.md §<section>
Carried forward (thin, acceptable): <list or "none">
Needs an ADR at plan time: <list or "none">
Readiness: READY TO PLAN | NEEDS ANOTHER PASS
```

## What this skill must not do

- Do not propose an architecture or pick technologies unless the human asks — that's
  `plan`. Here you only surface and record the decision; you don't make it for them.
- Do not batch five questions into one message. One at a time; integrate between.
- Do not invent an answer to close a gap. A recorded "undecided, will decide at plan
  time, here's the tradeoff" is a valid outcome; a fabricated default is not.
