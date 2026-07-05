# AGENTS.md

Machine-facing enforcement excerpt of `.specify/memory/constitution.md`. Pi loads this
automatically from the repo root on every session; Claude Code reads it as `CLAUDE.md`
if you symlink it. Keep it short and imperative. When the constitution changes, change
this in the same commit.

## Ground rules

- Implement **one function at a time**. Do not generate whole files or multiple
  functions in a single unattended step. Stop and let the human review each diff.
- Never invent a missing decision. If a spec/plan is silent on something you need,
  say so and ask — do not pick a plausible default.
- Read `specs/<feature>/plan.md` and the relevant `docs/adr/*.md` before writing code.
  The plan is the contract; ADRs are the constraints.

## Standards (enforced at review)

- Language: [LANGUAGE]. Manager: [MANAGER].
- Every new function ships with tests ([TEST ENGINE]) covering its contract + one edge
  case. Changed-line coverage ≥ [N]%.
- Zero linter warnings on changed files ([LINTER]). Formatter: [FORMATTER].
- No secrets in code. No SAST criticals ([SAST]).
- Commit convention: [e.g. Conventional Commits].

## Definition of done for a function

1. Matches the signature/contract in `plan.md`.
2. Handles the edge cases named in the spec.
3. Tests pass; linter clean; coverage met.
4. No new SAST/secret findings.
5. Diff is small enough to review in one sitting.

## Review

Merge review runs a jury (Qwen spec-conformance, Gemini correctness/security, Opus
architecture) aggregated by an Opus coordinator. It is advisory by default. Do not try
to satisfy the critics by suppressing findings — fix the code or update the ADR.
