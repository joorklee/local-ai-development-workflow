# Implementation runbook

This is the foundation of your spec-driven planning pipeline plus the panel-of-critics
review system, built as a Spec Kit fork that stops before code generation so your
per-function Pi + Qwen loop takes over. Everything below is ordered — do it top to bottom.

## What's in here

```
spec-forge/
├── AGENTS.md                      # enforcement mirror, auto-loaded by Pi every session
├── .pi/models.json                # Opus (planner) + local Qwen (implementer) endpoints
├── .githooks/pre-push             # fast local Qwen-only spec-conformance pass
├── .gitlab-ci.yml                 # deterministic gates, then the advisory jury on MRs
├── .specify/
│   ├── memory/constitution.md     # THE reusable core (incl. the review policy, §7)
│   ├── templates/                 # spec.md, plan.md, adr.md deliverable templates
│   └── skills/                    # phase skills: specify, clarify (full), plan, analyze
└── scripts/review/
    ├── panel.py                   # the critic orchestrator + coordinator + gating
    ├── config.example.env         # endpoints, model ids, thresholds, blocking flag
    └── prompts/                   # one lens prompt per critic + coordinator
```

## Prerequisites (already true for you)

- Pi installed; sidekick.nvim driving it as a CLI tool; Copilot NES working.
- Local Qwen 3.6-27B served on an OpenAI-compatible endpoint (your vLLM, TP=4).
- API keys for Anthropic (Opus) and Google (Gemini).

## Step 1 — Fork Spec Kit, then drop this over it

```bash
# start from the upstream fork so you inherit its script plumbing, then customize
git clone https://github.com/github/spec-kit my-planner && cd my-planner
# copy this skeleton in (constitution, skills, templates, review system)
cp -r /path/to/spec-forge/.specify/* .specify/
cp -r /path/to/spec-forge/scripts .
cp /path/to/spec-forge/{AGENTS.md,.gitlab-ci.yml} .
cp -r /path/to/spec-forge/.pi .
cp -r /path/to/spec-forge/.githooks .
```

You are deliberately NOT using Spec Kit's `/tasks` and `/implement` commands — the plan
+ ADRs are the handoff to your own loop.

## Step 2 — Fill in the constitution (once per project, then reuse)

Open `.specify/memory/constitution.md` and replace every `[BRACKETED]` decision:
language, test engine, linter, SAST, coverage %, license, docs hosting, commit
convention. This is your reusable template — keep a pristine copy to clone into future
projects. Then mirror the enforceable subset into `AGENTS.md` (§5 → the "Standards"
block). Governance and enforcement must never drift; change both in one commit.

## Step 3 — Register the models and point Pi at the skills

`.pi/models.json` registers your local Qwen as an OpenAI-compatible provider (Anthropic
is built into Pi — you only need `ANTHROPIC_API_KEY`). `.pi/settings.json` sets Qwen as
the project default, enables Opus for `/model` switching, and tells Pi where the phase
skills live (path is relative to `.pi/`, and the `_TEMPLATE` is excluded).

- Point the Qwen `baseUrl` at your vLLM endpoint and confirm the model id.
- First `pi` run in the repo: **trust the project** when prompted, so it loads
  `.pi/settings.json` and the project skills. Confirm with `/skills` that specify,
  clarify, plan, and analyze are listed.
- Planning: run `/model claude-opus-4-x` (Opus does the reasoning), drive
  `specify -> clarify -> plan -> analyze`. Answer clarify's questions; artifacts land in
  `specs/` and `docs/adr/`.
- Implementation: `/new` for a fresh session on the Qwen default (keeps the planning
  transcript out of Qwen's window); it reads `AGENTS.md` + the relevant `plan.md` and
  builds one function at a time; you review each diff via NES.

## Step 4 — Turn on the local pre-push critic

```bash
cp scripts/review/config.example.env scripts/review/config.env   # fill in + gitignore
git config core.hooksPath .githooks
chmod +x .githooks/pre-push
```

Now every `git push` runs the local Qwen spec-conformance pass first (free, offline,
advisory). `git push --no-verify` bypasses it.

## Step 5 — Turn on the MR jury in CI

The `ai_review` job in `.gitlab-ci.yml` runs only on merge requests, only after the
deterministic gates pass, and is advisory (`REVIEW_BLOCKING: "false"`). Set these CI/CD
variables in GitLab (Settings → CI/CD → Variables, masked): `ANTHROPIC_API_KEY`,
`GEMINI_API_KEY`, and — if your Qwen endpoint is reachable from the runner —
`QWEN_LOCAL_URL`/`QWEN_LOCAL_MODEL` (otherwise let CI run Gemini+Opus and keep Qwen to
the pre-push hook). Replace the `echo` placeholders in the `gates` stage with your real
lint/test/SAST commands.

## Step 6 — Calibrate, then (maybe) gate

Run advisory for ~25–50 MRs. Track the false-positive rate per severity. Only when a
category is consistently trustworthy, flip `REVIEW_BLOCKING` to `true` — and even then it
blocks solely on surviving `critical` findings. Tune the "what NOT to flag" rules in the
prompts as you learn what's noisy. High-FP hard gates get routed around; resist the urge.

## The seam (why this stays clean)

Planning (Opus, gated, human-in-the-loop) produces repo artifacts. Implementation (Qwen,
per-function, human-directed) consumes them. Review (the jury + coordinator) enforces the
same constitution at merge time and escalates only what you actually need to look at.
`spec-forge` owns everything up to the artifact handoff and everything at review; the
per-function codegen loop in the middle is yours to drive.

## Next

The `clarify` skill is written in full as the reference pattern. `specify`, `plan`, and
`analyze` are written as working scaffolds — solid enough to run, but I can flesh each out
to the same depth as `clarify` (full taxonomies, worked examples, edge-case handling)
whenever you want. Say the word and I'll expand them.
