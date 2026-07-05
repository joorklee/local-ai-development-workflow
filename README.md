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

