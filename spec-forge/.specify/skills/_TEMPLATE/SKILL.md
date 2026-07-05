---
name: <phase>
description: >
  <One-paragraph, slightly pushy trigger description. State what the phase does AND the
  contexts/phrases that should trigger it. All "when to use" info goes here.>
---

# <Phase>

<Why this phase exists and what artifact it produces. One or two sentences.>

## Inputs
- <files this phase reads, e.g. constitution.md, upstream artifacts>

## Procedure
1. <imperative steps>

## Output format
ALWAYS write to `<path>` using `.specify/templates/<template>.md`, and end with a short
readiness line stating whether the next phase can proceed.

## What this skill must not do
- <guardrails: e.g. do not cross the planning/implementation seam; do not invent
  missing decisions; stop for human review.>
