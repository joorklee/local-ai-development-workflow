---
name: best-practice-loop
description: >
  Iteratively drive the uncommitted work in the current git repo toward zero
  language best-practice violations. Discovers every untracked/uncommitted change
  under the folder containing .git, detects the source language, and REQUIRES the
  matching `effective-<language>` best-practice skill (e.g. effective-go,
  effective-python) — halting with an error if it is not installed. Splits the
  changes into 5 logical groups, fans out 5 fresh-context reviewer subagents that
  each apply the `effective-<language>` skill to hunt for best-practice
  violations, applies fixes, then loops from scratch until all 5 reviewers find
  zero violations. Use when the user says "check best practices", "run the
  best-practice loop", "make my changes idiomatic", or asks to review uncommitted
  work against language conventions with subagents.
---

# Best Practice Loop

Parent-orchestrated loop that drives uncommitted changes toward zero
best-practice violations, judged against the language's `effective-<language>`
skill. The **parent session owns the whole loop**; subagents only review their
assigned slice (each applying the language best-practice skill) and report
violations. The parent applies all fixes (single writer).

## Preconditions

- Must run from inside a git repository. The folder containing `.git` is the
  **top-level directory** for everything below.
- `pi-subagents` must be available (reviewer fanout).
- The `effective-<language>` skill for the changed code MUST be installed. If it
  is not, this skill **halts with an error** (step 0) — it does NOT proceed with
  a generic review.

## Step 0 — Resolve the language best-practice skill (HARD GATE)

Detect the dominant language of the changes and confirm its best-practice skill
exists:

```bash
bash scripts/discover-changes.sh | python3 scripts/resolve-lang-skill.py
echo "exit=$?"
```

Exit codes:
- **0** — skill found. JSON gives `language`, `skill` (`effective-<lang>`),
  `skill_path`. Proceed to step 1.
- **3** — no classifiable source files. Nothing to do; skip to step 6 and report.
- **4** — language detected but `effective-<language>` is NOT installed. **HALT
  immediately.** Print the error to the user verbatim, e.g.:

  > Halting: required best-practice skill `effective-python` for language
  > `python` is not installed. Install it before running the best-practice loop.

  Do NOT fall back to a generic best-practice review. Do NOT continue.

If the changeset spans multiple languages, the dominant one gates the run. You
MAY re-run `resolve-lang-skill.py` per group (feeding it a single-group JSON) to
pick the right `effective-<lang>` skill for each reviewer; if any group's
language skill is missing, halt the same way.

## The Loop (steps 1–5, repeat until step 5 stop condition)

Keep a running tally in a report buffer for step 6.

### Step 1 — Discover changes

```bash
bash scripts/discover-changes.sh | tee /tmp/bpl-changes.json
```

JSON: `{ root, changes[], count, deleted_omitted, artifacts_skipped }`. Binaries
and artifacts already excluded. If `count == 0`, skip to step 6.

### Step 2 — Split into 5 logical groups

```bash
bash scripts/discover-changes.sh | python3 scripts/group-changes.py 5
```

JSON: `{ root, groups[], count }`, up to 5 balanced groups. Spawn one reviewer
per non-empty group only.

### Step 3 — Fan out 5 fresh-context reviewers (each applies the skill)

Launch one `reviewer` subagent per group with **`context: "fresh"`** and the
**`skill`** set to the resolved `effective-<language>` skill so the reviewer
loads and applies those conventions. Reviewers are **review-only** — no edits.

```typescript
subagent({
  context: "fresh",
  concurrency: 5,
  tasks: [
    { agent: "reviewer", skill: "effective-<language>", task: "<PROMPT group 1>", output: "bpl/violations-1.md", outputMode: "file-only" },
    { agent: "reviewer", skill: "effective-<language>", task: "<PROMPT group 2>", output: "bpl/violations-2.md", outputMode: "file-only" },
    { agent: "reviewer", skill: "effective-<language>", task: "<PROMPT group 3>", output: "bpl/violations-3.md", outputMode: "file-only" },
    { agent: "reviewer", skill: "effective-<language>", task: "<PROMPT group 4>", output: "bpl/violations-4.md", outputMode: "file-only" },
    { agent: "reviewer", skill: "effective-<language>", task: "<PROMPT group 5>", output: "bpl/violations-5.md", outputMode: "file-only" }
  ]
})
```

Each reviewer prompt is a compact contract:

> **Goal:** Identify best-practice / idiomatic violations in these changed files,
> judged against the `effective-<language>` skill you have been given.
> **Root:** `<root>`  **Assigned files:** `<group file list>`
> **Do:** Load and internalize the `effective-<language>` skill first. Read each
> assigned file. Flag every deviation from the skill's guidance — naming,
> formatting, control flow, error handling, idioms, concurrency, data
> structures, and any other convention the skill covers.
> **Report:** A concrete list of violations, each citing file + line/function and
> the specific best-practice rule it breaks, plus the idiomatic fix. If you find
> NO violations, state exactly: `NO VIOLATIONS FOUND`.
> **Constraints:** Review only. Do NOT modify project/source files. Do NOT run
> subagents. Returning findings via your output artifact is allowed.

### Step 4 — Apply fixes (parent = single writer)

Collect all reviewer reports (`bpl/violations-*.md`). For every real violation,
apply the idiomatic fix, **one function at a time** per AGENTS.md, keeping diffs
reviewable. After fixes, run the project's build/lint/format and test commands to
confirm nothing regressed (detect them; ask the user if ambiguous — never guess).
Do not proceed while build/tests are red.

Record in the report buffer: iteration number, violations per reviewer, fixes
applied, files touched, verification result.

### Step 5 — Loop or stop

Clear working state except the original user prompt and this skill's context
(discard the previous iteration's reviewer reports and scratch), then **restart
at step 1**. Re-discovering matters because the fixes you just applied are new
uncommitted changes that also deserve review.

**Stop condition:** an iteration completes where **all 5 reviewers together
report `NO VIOLATIONS FOUND`**. Only then exit the loop.

Guardrails:
- If an iteration surfaces only subjective nitpicks not backed by the
  `effective-<language>` skill, treat it as clean and stop.
- Hard cap at 5 iterations unless the user asked for more. If the cap is hit with
  violations still open, stop and report the remaining ones honestly.

### Step 6 — Write the report

Write a markdown report (suggested: `bpl/best-practice-report.md`) covering:
- Repo root, detected language, and the `effective-<language>` skill used.
- The build/lint/test commands used for verification.
- Per iteration: files reviewed, the 5 groups, violations each reviewer found,
  fixes applied, files touched, and the verification result.
- Final state: total fixes applied, final `NO VIOLATIONS` confirmation (or the
  remaining violations if the iteration cap was hit).

## Notes

- The parent is the only writer; reviewers never edit.
- The `effective-<language>` gate is mandatory: a missing skill halts the run
  (step 0, exit 4) rather than degrading to a generic review.
- Deleted files are omitted from review; `discover-changes.sh` reports the count.
