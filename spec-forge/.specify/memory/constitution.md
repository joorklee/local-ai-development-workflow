# Project constitution

> This is the governing document for the project. It is written **once per project**
> (cloned from your reusable template) and read automatically by every planning skill
> and every critic. Human-facing governance lives here; the machine-enforceable subset
> is mirrored into `/AGENTS.md` so the agents load it on every session.
>
> Anything in **ALL-CAPS BRACKETS** is a decision point you set per project. Everything
> else is a sane default you inherit and only change when you have a reason.

Version: 1.0.0 · Ratified: [DATE] · Last amended: [DATE]

---

## 1. Purpose and non-negotiables

The purpose of this constitution is to make the *architecturally significant* and
*product significant* decisions explicit **before** any code is written, and to keep
them enforceable through review. It exists so that an AI agent generating a document,
or a critic reviewing a diff, is never guessing at intent it could have read here.

Non-negotiables (these do not change per project):

1. **Decisions precede documents.** No spec, plan, or ADR is generated from an
   unresolved assumption. If a required decision is missing, the `clarify` step
   surfaces it and asks — it does not invent a default.
2. **Human owns, AI drafts.** Every artifact and every merge has a human owner.
   "The model said so" is never a justification.
3. **Small, reviewable increments.** Implementation happens one function at a time,
   with a human directing and reviewing each step. AI does not generate whole files
   or multi-function batches unattended.
4. **Deterministic gates before probabilistic ones.** Linters, tests, and SAST run
   and must pass before any model spends a token reviewing a change.

## 2. Problem framing

Before scope, state the problem. Every project begins with a problem statement that
answers, in the project's own words:

- Who has the problem, and what does it cost them today?
- What is the observable, testable definition of "solved"?
- What is explicitly **out** of scope for this solution?

The `specify` skill produces `specs/<feature>/problem.md` from this section's rubric.

## 3. Product scope: MVP and beyond

The MVP is the **smallest** thing that delivers the core value in the problem
statement — not the first version you'd be proud of. Scope is split into three tiers
and kept split for the life of the project:

- **MVP** — required to deliver core value. If it can be cut and the core value still
  lands, it is not MVP.
- **Post-MVP** — valuable, deferred, explicitly listed (not "maybe later").
- **Non-goals** — things a reader might assume are in scope but are deliberately not.

The `specify` skill produces `specs/<feature>/spec.md` with these three tiers as
first-class sections.

## 4. Architecture standards

Architecture is documented with the **C4 model** at three levels — Context, Container,
Component — and no deeper. Each level answers "what talks to what" at its scale; the
code is the fourth level and is not diagrammed.

- Diagrams are authored as **Mermaid** (source of truth, version-controlled, renders in
  Obsidian and GitLab). Excalidraw, when wanted, is produced by importing the Mermaid —
  never by generating Excalidraw JSON directly.
- Every architecturally significant choice gets an **ADR** (see `templates/adr.md`):
  Context (the forces), Decision, Status, Consequences. The C4 diagram shows the
  *what*; the ADR records the *why*.
- A choice is "architecturally significant" if reversing it later would be expensive:
  datastore, language runtime, sync vs async boundaries, auth model, deployment target,
  public API shape.

The `plan` skill produces `specs/<feature>/plan.md` plus `docs/adr/NNNN-*.md`.

## 5. Engineering standards (the enforceable core)

> This section is mirrored verbatim-in-spirit into `/AGENTS.md`. Critics treat
> violations here as findings.

- **Primary language:** [LANGUAGE, e.g. Go 1.23]
- **Package/dependency manager:** [e.g. go mod]
- **Test engine:** [e.g. `go test` + testify] — every new function ships with tests
  that cover its stated contract and at least one edge case.
- **Minimum coverage on changed lines:** [e.g. 80%] (measured on the diff, not the repo)
- **Linter / formatter:** [e.g. golangci-lint + gofmt] — zero warnings on changed files.
- **SAST:** [e.g. Semgrep default + gosec] — OWASP-class findings block.
- **Secrets:** never committed; [e.g. gitleaks] runs pre-push and in CI.
- **Style:** follow the idioms of the language's standard style guide. Naming is
  intention-revealing; no abbreviations that aren't domain-standard.
- **Ansible (if used):** follow the Red Hat CoP "Good Practices for Ansible" (GPA)
  conventions — FQCN module names, `name:` on every task, no bare variables.

## 6. Delivery standards

- **Install / packaging:** [e.g. single static binary + container image; `make install`]
- **License:** [e.g. Apache-2.0] — `LICENSE` present at root before first release.
- **Docs hosting:** [e.g. MkDocs Material on GitLab Pages]
- **CONTRIBUTING.md** must contain, at minimum: how to set up the dev environment, how
  to run the test suite and linter locally, the branch/commit convention, the PR
  checklist, and the AI-involvement disclosure block (see §7).
- **Commit convention:** [e.g. Conventional Commits].

## 7. Review policy (the panel of critics)

Merge review is a **jury**, not three independent bots. Three cross-family critics each
produce structured findings; one coordinator aggregates them into a single verdict.
The panel runs *in addition to* the human, and its main job is to decide what the human
must look at.

### 7.1 Roster and lenses

Each critic gets a **lens**, not the generic question "is this good?". Lensing raises
signal and blunts self-preference bias (a model over-rating its own family's output).

| Critic | Family | Lens | Runs on |
| --- | --- | --- | --- |
| Qwen 3.6 (local) | author of the code | Spec conformance: does the diff match the function contract in `plan.md`; obvious edge/null bugs; tests present | pre-push + MR |
| Gemini | independent (no authorship) | Correctness + security: logic errors, boundary conditions, injection, authz, secrets | MR |
| Opus | independent of the code | Architecture + ADR conformance; cross-layer/invariant reasoning | MR |

Because Qwen **authored** the implementation, its verdict on its own code is advisory
only and is **discounted** in the final tally; it is never the tie-breaker.

### 7.2 Coordinator

Opus acts as coordinator in a **fresh context** that sees only the three sets of
structured findings — not the fact that it authored one of them. The coordinator
deduplicates, drops findings that cannot cite diff evidence, ranks by severity, and
emits one verdict. (If you want harder separation, set the coordinator to Gemini; Opus
is the stronger reasoner for the job.)

### 7.3 Severity and gating

Findings use exactly three severities:

- **critical** — will cause an outage or is exploitable.
- **warning** — a measurable regression or concrete risk.
- **suggestion** — an improvement worth considering.

Gating (default is deliberately conservative):

- The panel is **advisory by default** (`REVIEW_BLOCKING=false`). It comments; it does
  not block. Flip to blocking only after ~25–50 MRs of calibrating the false-positive
  rate, and even then block only on `critical`.
- **Escalate to the human** when the critics disagree (split verdict) or on any
  `critical`. Agreement at low severity → auto approve-with-comments.
- Every finding must carry `file`, `line_range`, `severity`, `evidence` (a quote from
  the diff), `recommendation`, and `confidence`. No evidence → confidence `low` →
  dropped by the coordinator.
- Cap the posted review at **8 findings**. One prioritized summary comment, never a
  swarm of inline notes.

### 7.4 What NOT to flag

Signal over recall. Critics must **not** raise: style nits the linter already owns;
speculative issues without diff evidence; findings that contradict a documented ADR;
anything already covered by the deterministic gates. A single warning in an otherwise
clean MR is `approve_with_comments`, not a block.

### 7.5 Break-glass

A human comment containing `break glass` forces approval regardless of the panel, for
hotfixes and provider outages. The override is logged.

## 8. AI-involvement disclosure

Every PR/MR description states: what the AI drafted, what context/prompts were given,
and what the human changed or verified beyond the AI output. This is the new commit
message — it lets reviewers (human and machine) understand intent.

## 9. Amending this constitution

Amendments are a normal MR against this file, reviewed by the panel like any other
change. Bump the version (semver: MAJOR for a removed/redefined non-negotiable, MINOR
for a new principle or section, PATCH for wording). Update `/AGENTS.md` in the same MR
so governance and enforcement never drift.
