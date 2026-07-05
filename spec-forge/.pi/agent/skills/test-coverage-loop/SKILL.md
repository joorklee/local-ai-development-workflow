---
name: test-coverage-loop
description: >
  Iteratively harden test coverage for the uncommitted work in the current git
  repo. Discovers every untracked/uncommitted change under the folder containing
  .git, splits it into 5 logical groups, fans out 5 fresh-context reviewer
  subagents to hunt for test-coverage gaps, applies fixes/adds tests, then loops
  from scratch until all 5 reviewers together find zero gaps. Use when the user
  says "harden test coverage", "close coverage gaps on my changes", "run the
  coverage loop", or asks to test-review uncommitted work with subagents.
---

# Test Coverage Loop

Parent-orchestrated loop that drives uncommitted changes toward zero
reviewer-detectable test-coverage gaps. The **parent session owns the whole
loop**; subagents only review their assigned slice and report gaps. The parent
applies all fixes (single writer).

## Preconditions

- Must be run from inside a git repository. The folder containing `.git` is the
  **top-level directory** for everything below.
- `pi-subagents` must be available (used for the reviewer fanout).
- A working test command for the project. Detect it (Go: `go test ./...`,
  Node: `npm test`, Python: `pytest`, etc.). If ambiguous, ASK the user — never
  guess the test command.

## The Loop

Run steps 1–5 as one iteration. Repeat iterations until the stop condition in
step 5 is met. Keep a running tally in a report buffer for step 6.

### Step 1 — Discover changes

Find the git root and list every untracked/uncommitted source change under it:

```bash
bash scripts/discover-changes.sh | tee /tmp/tcl-changes.json
```

Output JSON: `{ root, changes[], count, deleted_omitted, artifacts_skipped }`.
`changes[]` already excludes binaries, compiled artifacts, `.pyc`, `.coverage`,
`__pycache__`, `node_modules`, etc. Treat `root` as the top-level directory.

If `count == 0`, there is nothing to review — skip to step 6 and report.

### Step 2 — Split into 5 logical groups

```bash
bash scripts/discover-changes.sh | python3 scripts/group-changes.py 5
```

Output JSON: `{ root, groups[], count }`, up to 5 groups. Grouping keeps a
source file with its test and same-directory siblings together, then balances by
file count. If fewer than 5 files exist, fewer groups come back — spawn one
reviewer per non-empty group only (never spawn a reviewer with no files).

### Step 3 — Fan out 5 fresh-context reviewers

Launch one `reviewer` subagent per group with **`context: "fresh"`** (completely
cleared context — no parent history). Each reviewer is **review-only** and must
NOT edit files. Give each the group's file list and the repo root.

```typescript
subagent({
  context: "fresh",
  concurrency: 5,
  tasks: [
    { agent: "reviewer", task: "<REVIEWER PROMPT for group 1>", output: "tcl/gaps-1.md", outputMode: "file-only" },
    { agent: "reviewer", task: "<REVIEWER PROMPT for group 2>", output: "tcl/gaps-2.md", outputMode: "file-only" },
    { agent: "reviewer", task: "<REVIEWER PROMPT for group 3>", output: "tcl/gaps-3.md", outputMode: "file-only" },
    { agent: "reviewer", task: "<REVIEWER PROMPT for group 4>", output: "tcl/gaps-4.md", outputMode: "file-only" },
    { agent: "reviewer", task: "<REVIEWER PROMPT for group 5>", output: "tcl/gaps-5.md", outputMode: "file-only" }
  ]
})
```

Each reviewer prompt is a compact contract:

> **Goal:** Identify gaps or issues in the test coverage for these changed files
> and the tests that exercise them.
> **Root:** `<root>`  **Assigned files:** `<group file list>`
> **Do:** Read each assigned file. Familiarize yourself with the code's behavior,
> branches, and error paths. Find every test in the repo that exercises this code
> (search sibling `*_test.*`, `test_*`, spec files, and callers). Assess whether
> the tests actually cover the contract, edge cases, error paths, and each new/
> changed line.
> **Report:** A concrete list of gaps — untested branches, missing edge/error
> cases, weak assertions, tests that don't test what they claim, missing tests
> for new functions. Cite file + line/function for each. If you find NO gaps,
> state exactly: `NO GAPS FOUND`.
> **Constraints:** Review only. Do NOT modify project/source files. Do NOT run
> subagents. Returning findings via your output artifact is allowed.

### Step 4 — Apply fixes (parent = single writer)

Collect all 5 reports (`tcl/gaps-*.md`). For every real gap:
- Add or modify tests to cover the identified branch/edge/error case.
- Fix tests that assert the wrong thing.
- Implement **one function/test at a time** per AGENTS.md; keep diffs reviewable.

Then run the project test command. Iterate on fixes until **all tests pass with
zero failures**. Do not proceed while tests are red.

Record in the report buffer: iteration number, gaps found per reviewer, fixes
applied, tests added/modified, final test result.

### Step 5 — Loop or stop

Clear working state except the original user prompt and this skill's context
(discard the previous iteration's reviewer reports and scratch), then **restart
at step 1**. Re-discovering changes matters because the fixes you just applied
created new uncommitted changes that also deserve review.

**Stop condition:** the iteration completes where **all 5 reviewers together
report `NO GAPS FOUND`** (zero actionable gaps across every group). Only then
exit the loop.

Guardrails to avoid an infinite loop:
- If an iteration surfaces only non-actionable/nitpick suggestions (no real
  coverage gap), treat it as clean and stop.
- Hard cap at 5 iterations unless the user asked for more. If the cap is hit
  with gaps still open, stop and report the remaining gaps honestly rather than
  churning.

### Step 6 — Write the report

Write a markdown report summarizing the whole run. Suggested path:
`tcl/coverage-report.md`. Include:
- Repo root and the test command used.
- Per iteration: files reviewed, the 5 groups, gaps each reviewer found, fixes
  applied, tests added/modified, and the test-run result.
- Final state: total tests added/modified, final `NO GAPS` confirmation (or the
  remaining gaps if the iteration cap was hit), and the passing test summary.

## Notes

- The parent is the only writer. Reviewers never edit — this keeps the worktree
  safe during the fanout.
- Deleted files are omitted from review (no code to test); `discover-changes.sh`
  reports the omitted count.
- If the repo uses multiple languages, detect and run each relevant test suite in
  step 4; a gap is only closed when its language's suite is green.
