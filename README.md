 How My Spec-Driven Implementation Workflow Works

 My workflow started as a modified version of Google Spec Kit, but it now goes further than the version published in my local-ai-development-workflow repository
 (https://github.com/joorklee/local-ai-development-workflow). That repository still describes an earlier process where implementation, coverage review, and best-practice
 review were started manually in separate Pi sessions.

 My current process keeps the same planning foundation but adds a coordinated implementation phase through /skill:implement. Current behavior comes from skills installed
 under ~/.pi/agent/skills/, not the older copies in the repository.

 Planning stops before code

 The planning sequence is:

 ```text
   specify → clarify → plan → analyze → implement
 ```

 This differs from workflows that treat planning as a way to produce a broad task list and then let an agent work through it. My planning phase produces explicit function
 contracts, then stops. Implementation is handled separately, one contract at a time.

 ### Specify

 /skill:specify turns the initial idea into two documents:

 - specs/<feature>/problem.md
 - specs/<feature>/spec.md

 The problem statement identifies who has the problem, what it costs them, how success can be observed, and what is outside the project’s scope.

 The specification divides scope into MVP, post-MVP, and non-goals. It also records core entities and primary user flows. Unknowns are left visible instead of being filled
 with plausible defaults.

 ### Clarify

 /skill:clarify examines the specification for missing or weak decisions. It checks scope, domain models, actors, failure behavior, integrations, constraints, terminology,
 measurable requirements, and completion criteria.

 Questions are asked one at a time, with the highest-impact uncertainty handled first. Each answer is written back into spec.md. Decisions do not remain trapped in chat
 history.

 This phase exists to prevent implementation agents from making product or architectural decisions on their own. If an answer implies a significant architectural choice,
 it is flagged for an ADR during planning.

 ### Plan

 /skill:plan turns the clarified specification into an implementation contract.

 It produces:

 - C4 Context, Container, and Component diagrams in Mermaid
 - ADRs for architecturally significant decisions
 - Service and component selections
 - Installation and dependency requirements
 - Numbered function-level contracts

 Function contracts are the key handoff artifact. Each contract defines a narrow unit of behavior that can be implemented, tested, reviewed, and merged independently.

 The planning skill does not generate application code or a generic task backlog. Once function contracts exist, it stops.

 ### Analyze

 /skill:analyze is a read-only consistency check.

 It verifies that:

 - Every MVP requirement maps to something in the plan
 - Every planned component has a reason to exist
 - ADRs agree with each other and with the project constitution
 - Terminology remains consistent
 - Acceptance criteria can be tested through the planned design
 - Function contracts correspond to actual requirements

 Implementation begins only when this check reports that there are no blocking inconsistencies.

 Implementation is an orchestration process

 /skill:implement takes over after planning. It is not a code-generation prompt. It is an orchestration loop that assigns narrow jobs to different models and keeps the
 parent agent focused on sequencing, decisions, and quality gates.

 The parent agent does not edit source code or tests. It selects contracts, starts subagents, receives reports, resolves questions, and tracks completion.

 Current role split:

 ┌────────────────────────────────┬───────────────────────────┬──────────────────────────────────────────────────────────────────────────────────────────┐
 │ Role                           │ Model                     │ Responsibility                                                                           │
 ├────────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────┤
 │ Orchestrator                   │ Frontier model running Pi │ Select contracts, dispatch work, resolve questions, consolidate findings, track progress │
 ├────────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────┤
 │ Implementer                    │ DeepSeek V4 Pro           │ Implement one backend function contract and its tests                                    │
 ├────────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────┤
 │ Expert reviewer                │ Kimi K3                   │ Correctness and specification conformance                                                │
 ├────────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────┤
 │ Expert reviewer                │ GPT-5.6 Sol               │ Security and architecture                                                                │
 ├────────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────┤
 │ Expert reviewer                │ DeepSeek V4 Pro           │ Code quality and edge cases                                                              │
 ├────────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────┤
 │ Hardening reviewers and fixers │ Local Qwen 3.6 27B        │ Coverage analysis, best-practice analysis, and fixes                                     │
 └────────────────────────────────┴───────────────────────────┴──────────────────────────────────────────────────────────────────────────────────────────┘

 This separates code authorship from review and avoids asking one model to write code, judge its own work, and declare it finished.

 One function contract at a time

 The implementation loop selects the lowest-dependency unimplemented backend contract. Foundational contracts come first, followed by repositories, domain services,
 orchestration, and API layers that depend on them.

 Only one numbered contract is given to each implementer. Minimal prerequisite types or helpers may be added when required, but unrelated functions are excluded.

 This keeps each change small enough to understand and review. It also limits the damage caused by a bad assumption. If something goes wrong, the affected branch contains
 one narrow unit of work rather than a large generated subsystem.

 Frontend JavaScript contracts are intentionally excluded from this skill. They belong to a separate frontend implementation process.

 Implementation branch and initial verification

 For each contract, the DeepSeek implementer creates a fresh branch and reads only the relevant material:

 - AGENTS.md
 - Relevant function contract in plan.md
 - Referenced ADRs
 - Applicable rows in docs/testing/flow-matrix.md
 - Existing code required to understand dependencies

 The implementer writes the function and tests covering its contract plus at least one named edge case. Tests must carry the required @pytest.mark.flow("<ID>") markers so
 coverage can be traced back to the flow matrix.

 Before returning, the implementer must pass deterministic checks:

 ```text
   ruff check
   ruff format --check
   mypy --strict
   pytest
 ```

 Tests have a 60-second timeout. A test that exceeds that limit is treated as broken rather than being given more time.

 If implementation requires a decision that is missing from the plan or ADRs, the implementer must ask. It cannot select a reasonable default. The orchestrator answers
 from the planning artifacts when possible. If those artifacts are genuinely silent on an important decision, work pauses and the question returns to the human owner.

 Expert panel review

 Once initial implementation is green, three expert reviewers inspect it in parallel.

 Each reviewer has a different lens:

 1. Kimi checks contract behavior, state transitions, boundary conditions, and agreement with the specification.
 2. GPT checks security, dependency direction, architectural boundaries, and ADR compliance.
 3. DeepSeek checks maintainability, error handling, concurrency risks, resource handling, and missing edge cases.

 Reviewers do not edit source code. Each writes a report containing concrete findings with file references, severity, evidence, and a recommended fix.

 Their reports are consolidated and deduplicated before hardening begins. This gives the next stage one prioritized input instead of three overlapping conversations.

 Three hardening passes

 Each contract goes through exactly three hardening passes. Every pass contains two review-and-fix cycles.

 ### Test coverage review

 Uncommitted changes are discovered and split into as many as five logical groups. Source files remain grouped with related tests where possible.

 Fresh Qwen reviewer agents inspect groups in parallel. They look for:

 - Missing flow-matrix coverage
 - Untested contract edges
 - Missing error-path tests
 - Weak or meaningless assertions
 - Untested custom exceptions
 - Changed-line coverage below 80 percent
 - Edge cases raised by the expert panel

 The flow matrix is the coverage contract. Each required row must have a test carrying both its flow marker and required test-tier marker. Rows marked PENDING-SPEC are
 excluded because their behavior has not yet been formally planned.

 Reviewers only report gaps. Separate Qwen worker agents apply fixes and return the suite to green. This preserves a single-writer model while still allowing parallel
 review.

 ### Best-practice review

 The same changes are regrouped for language-specific review.

 Before this review can run, the matching effective-<language> skill must exist. Python work requires effective-python. If that skill is missing, the process stops instead
 of falling back to generic style advice.

 Up to five fresh Qwen reviewers inspect the changes against that skill. For Python, the current source is the local PEP 8-based material under:

 ```text
   ~/.pi/agent/skills/effective-python/
 ```

 Reviewers identify concrete violations involving naming, imports, control flow, error handling, annotations, public interfaces, and other language conventions. Separate
 workers apply accepted fixes, then rerun linting, formatting, type checking, and tests.

 Both hardening cycles are repeated three times. Repetition matters because test additions and style fixes create new changes that can expose fresh gaps.

 The standalone coverage and best-practice skills normally loop toward a clean review result. Inside /skill:implement, they run in review-only mode under a fixed
 three-pass budget. Writing remains delegated to worker agents, while the orchestrator controls the number of passes.

 Final gate and merge

 After hardening, a final worker checks:

 - ruff check
 - ruff format --check
 - mypy --strict
 - Full pytest result
 - At least 80 percent changed-line coverage through diff-cover

 The contract branch is merged only when these checks pass. Scratch review directories are then removed, and the next dependency-ready contract is selected.

 A single /skill:implement run stops after ten completed contracts. It reports what was merged, any remaining findings, and which contract would be selected next. This
 limit prevents one unattended run from expanding into an open-ended implementation session.

 Why the orchestrator stays small

 Subagents run asynchronously in separate Herdr tabs. Results are sent back to the parent when each job finishes.

 Detailed source analysis stays inside workers and reviewers. Reports are written to files, and the orchestrator primarily handles file paths, contract identifiers,
 decisions, and completion state.

 This is deliberate context management. The orchestrator does not fill its context window with every source file, diff, test log, and review transcript. Keeping it small
 helps it retain the overall process and reduces the chance that implementation details crowd out project constraints.

 It also creates clear responsibility boundaries:

 - Implementers write code
 - Reviewers report findings
 - Fixers apply consolidated changes
 - Orchestrator controls sequence and gates
 - Human owner resolves missing decisions and approves project direction

 How this differs from the published repository

 The public repository describes an earlier version of this workflow.

 That version used the same modified Spec Kit planning sequence, followed by a manual implementation prompt for each function. Coverage and best-practice loops were then
 started separately, often in fresh Pi sessions. Human review happened before pushing a branch and opening a merge request, where a panel of critics reviewed the diff.

 Current local skills turn those separate activities into one structured implementation phase.

 The main changes are:

 - Function implementation is delegated to a dedicated model
 - One orchestrator owns the full contract lifecycle
 - Expert review happens immediately after each implementation
 - Coverage and best-practice loops run inside implementation
 - Hardening uses local Qwen workers to control cost
 - Reports move through files instead of filling parent context
 - Missing decisions use an explicit question-and-resume protocol
 - Each run has a ten-contract stopping point
 - Frontend implementation is separated from backend work

 The repository still explains the origin and overall philosophy, but ~/.pi/agent/skills/ is the current source of truth for how the workflow operates.

 Running the workflow

 Planning runs first:

 ```text
   /skill:specify
   /skill:clarify
   /skill:plan
   /skill:analyze
 ```

 Planning artifacts should be reviewed and committed once analyze reports that implementation can proceed.

 Implementation requires Pi to run inside Herdr so subagents can work in asynchronous tabs:

 ```bash
   herdr
   pi
 ```

 Then start:

 ```text
   /skill:implement
 ```

 The skill checks repository state, Python project structure, test collection, required skills, subagent availability, and model availability before selecting a contract.

 From that point, work advances contract by contract:

 ```text
   select → implement → verify → expert review → harden three times → final gate → merge
 ```

 This keeps planning explicit, implementation narrow, review independent, and quality checks repeatable. Human ownership remains at the decision points instead of being
 replaced by model autonomy.


## How To Use This Local AI Development Workflow

1. setup the modified spec-kit files
```
PROJECT_HOME="absolute path to project root directory"

mkdir -p "$PROJECT_HOME"
cd "$PROJECT_HOME"
git init
git branch -M main

git clone https://github.com/joorklee/local-ai-development-workflow /tmp/local-ai-development-workflow

mkdir "$PROJECT_HOME"

cp -r /tmp/local-ai-development-workflow/spec-forge/.specify "$PROJECT_HOME/"
cp -r /tmp/local-ai-development-workflow/spec-forge/spec-forge/.pi "$PROJECT_HOME/"
cp -r /tmp/local-ai-development-workflow/spec-forge/spec-forge/.githooks "$PROJECT_HOME/"
cp -r /tmp/local-ai-development-workflow/spec-forge/spec-forge/scripts "$PROJECT_HOME/"
cp /tmp/local-ai-development-workflow/spec-forge/spec-forge/{AGENTS.md,.gitlab-ci.yml,README.md} "$PROJECT_HOME/"
mkdir -p "$PROJECT_HOME/specs" "$PROJECT_HOME/docs/adr"

$EDITOR .specify/memory/constitution.md # Replace every [BRACKETED] value: language, package manager, test engine, coverage %, linter/formatter, SAST, license, docs hosting, commit convention. Then mirror the enforceable subset (§5) into AGENTS.md's Standards block. Keep a pristine copy of the finished constitution somewhere central — that copy is your reusable template for the next project.

```
2. setup pi (or another harness
configure your `$PROJECT_HOME/.pi/agent/models.json` and `$PROJECT_HOME/.pi/agent/settings.json` to include the local model you will be using. I will be using local model3.6-27B that I have running locally on 4x 5060 ti's (64GB VRAM)

3. setup pi with either API key or authenticated access to a frontier model. I used Claude-Opus-4.8 for this.

4. start `pi` and config the following skills are shown and the following models are available:

skills you should see when starting pi: `/skills        # should list: specify, clarify, plan, analyze```

models you should have functioning in pi: <frontier model you chose> + <local model you chose>

5. exit pi, setup pre-push local AI critic:
```
cp "$PROJECT_HOME/scripts/review/config.example.env" "$PROJECT_HOME/scripts/review/config.env"
echo "scripts/review/config.env" >> .gitignore
$EDITOR "$PROJECT_HOME/scripts/review/config.env"          # fill local model URL/model + API keys
git config core.hooksPath .githooks
chmod +x "$PROJECT_HOME/.githooks/pre-push" "$PROJECT_HOME/scripts/review/panel.py"
```

6. test the panel of critics functionality: `python3 scripts/review/panel.py --diff-range HEAD~1..HEAD --advisory`

It should reach your local model and print a verdict (or "empty diff" on a fresh repo). A connection error here means the local model endpoint/config is wrong — fix before moving on.

7. Turn on the MR jury in GitLab
Push the repo to GitLab, then in Settings → CI/CD → Variables add (masked): ANTHROPIC_API_KEY, GEMINI_API_KEY, and — only if the runner can reach your box — QWEN_LOCAL_URL / QWEN_LOCAL_MODEL. If the runner can't reach local model, leave those out; the panel runs Gemini + Opus in CI and keeps local model to the pre-push hook (the orchestrator tolerates a missing critic). Replace the echo placeholders in the gates stage of .gitlab-ci.yml with your real lint/test/SAST commands. Leave REVIEW_BLOCKING: "false".

Checkpoint: open a throwaway MR; the ai_review job runs after gates, posts one comment, and never blocks.

8. Run the planning pipeline (this produces your documents) 

NOTE: (IMPORTANT): you can omit the `<feature>` to plan the entire project and have the frontier model help you identify the features required.
In Pi, in the repo:

/model claude-opus-4x           # planning runs on Opus (or whichever frontier model you wish to use
/skill:specify   <describe the feature / idea in a sentence or two>
That writes specs/<feature>/problem.md and spec.md (MVP / post-MVP / non-goals). Then:

/skill:clarify   <feature>
Answer its questions one at a time — it writes each answer back into spec.md and tells you when it's READY TO PLAN. Then:

/skill:plan      <feature>      # C4 Mermaid + ADRs + service choices + function contracts
/skill:analyze   <feature>      # consistency check across the artifacts
Checkpoint: you now have specs/<feature>/{problem,spec,plan}.md and docs/adr/NNNN-*.md, and analyze reports Proceed to implementation: YES. Commit these.


9. Commit and push the progress so far to gitlab
`git commit -m "project planning finished"`
`git push`

10. Switch to a new branch for the first feature implementation.
`git switch -c <feature-branch-name>`
`pi`
`/new`
`@specs/<feature>/plan.md 1. review the relevant planning documentation and existing code related to this function contract. 2. Ask me questions to clarify the specifics relating to how it should be implemented that isn't clear from the documentation. 3. Present me with a plan for implementation of the function contract without writing any code. 4. If I provide feedback, regenerate that plan with the feedback encorperated and repeat this step 3 and 4 until I have no further changes for you to make and I give my explicit permission to proceed with implementing the plan. 5. Now that you have approval, implement the plan.`

11. ensure test coverage
`pi`
`/new`
`/skill:test-coverage-loop`
This skill will spawn 5 sub agents each tasked with reviewing a different section of the uncommitted/untracked code and identifying any gaps in test coverage. it will auto fix what the sub agents return for gaps. It will keep looping this until it is unable to find any gaps.
Note: Once it says it found no more gaps, I typically spawn a new session with `/new` and using the `/skill:test-coverage-loop` again until upon spawning a new section it actually find no test coverage gaps.

Next, I do a similar approach, but for whichever language I'm developing in, I find the official best practice documentation and convert it to markdown and turn it into a skill with a SKILL.md that pi harness can use. Then I use the `/skill:best-practice-loop` which does the same type of looping with 5 sub agents, but when it calls the sub agents it has each of them use the `skill:effective-<language>` so if I'm programming in go, I need to have my best practice skill be named `effective-go` so its callable by the `/skill:best-practices-loop` when using `/skill:effective-go`. this ensures my code follows best practices for a particular programming lanuage.

12. Then I do a manual review of the untracked/uncommitted changes to ensure I don't see any issues with it. Then I commit it and push the branch to the gitlab origin and then open a merge request.
Upon opening the merge request the panel of critics that we configured will review the diff in the merge and raise any issues.

