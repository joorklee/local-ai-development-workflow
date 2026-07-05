#!/usr/bin/env python3
"""
spec-forge panel orchestrator.

Runs the panel of critics defined in the constitution:
  - Qwen 3.6 (local, OpenAI-compatible)  -> spec-conformance lens
  - Gemini (API)                         -> correctness + security lens
  - Opus (Anthropic API)                 -> architecture + ADR lens
Then an Opus coordinator (fresh context) aggregates the structured findings into one
verdict, applying the gating rules from section 7 of the constitution.

Design notes (see constitution 7.x):
  * Each critic returns STRICT JSON: a list of findings with
    {file, line_range, severity, title, evidence, recommendation, confidence}.
  * Findings without diff `evidence` are dropped (confidence forced low).
  * Qwen authored the code, so its findings are advisory and never tie-break.
  * Verdict = approve | approve_with_comments | escalate | block.
  * Advisory by default: exits 0 unless REVIEW_BLOCKING=true and a critical survives.

This file talks to endpoints over plain HTTP (requests) so it has no heavy SDK deps.
Configure via environment (see scripts/review/config.example.env).
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPTS = os.path.join(HERE, "prompts")


def load_env(path: str) -> None:
    """Load KEY=VALUE lines from config.env without overriding the real environment."""
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key, val = key.strip(), val.strip().strip('"').strip("'")
            os.environ.setdefault(key, val)


load_env(os.path.join(HERE, "config.env"))

# ---- Critic registry: lens prompt + how to call the model -------------------
CRITICS = {
    "qwen": {
        "prompt": "qwen_spec.md",
        "provider": "openai",
        "url_env": "QWEN_LOCAL_URL",     # e.g. http://127.0.0.1:8000/v1
        "key_env": "QWEN_LOCAL_KEY",
        "model_env": "QWEN_LOCAL_MODEL", # e.g. Qwen3.6-27B
        "authored_code": True,           # -> discounted, never tie-breaks
    },
    "gemini": {
        "prompt": "gemini_correctness.md",
        "provider": "openai",            # use Gemini's OpenAI-compatible endpoint
        "url_env": "GEMINI_URL",         # e.g. https://generativelanguage.googleapis.com/v1beta/openai
        "key_env": "GEMINI_API_KEY",
        "model_env": "GEMINI_MODEL",     # e.g. gemini-2.5-pro
        "authored_code": False,
    },
    "opus": {
        "prompt": "opus_architecture.md",
        "provider": "anthropic",
        "url_env": "ANTHROPIC_URL",      # default https://api.anthropic.com
        "key_env": "ANTHROPIC_API_KEY",
        "model_env": "OPUS_MODEL",       # e.g. claude-opus-4-8
        "authored_code": False,
    },
}
SEVERITY_RANK = {"suggestion": 0, "warning": 1, "critical": 2}
MAX_FINDINGS = 8
# HTTP read timeout in seconds. Local models (Qwen TP=4) can generate for a while,
# so this defaults high and is overridable via REVIEW_TIMEOUT (e.g. keep it short in
# the pre-push hook, long in CI). Read lazily so load_env() values apply.
def _timeout() -> int:
    return int(os.environ.get("REVIEW_TIMEOUT", "900"))


def sh(cmd: list[str]) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, check=False).stdout


def read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def gather_context(paths: list[str]) -> str:
    chunks = []
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for fn in files:
                    if fn.endswith((".md",)):
                        fp = os.path.join(root, fn)
                        chunks.append(f"### {fp}\n{read(fp)}")
        elif os.path.isfile(p):
            chunks.append(f"### {p}\n{read(p)}")
    return "\n\n".join(chunks)[:60000]  # keep the plan/ADRs in context, bounded


# ---- Model transport --------------------------------------------------------
def _post(url: str, headers: dict, payload: dict) -> dict:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=_timeout()) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        print(f"  ! HTTP {e.code} from {url}: {e.read().decode()[:300]}", file=sys.stderr)
        raise


def call_model(cfg: dict, system: str, user: str) -> str:
    key = os.environ.get(cfg["key_env"], "")
    model = os.environ.get(cfg["model_env"], "")
    if cfg["provider"] == "anthropic":
        base = os.environ.get(cfg["url_env"], "https://api.anthropic.com")
        out = _post(
            f"{base}/v1/messages",
            {"x-api-key": key, "anthropic-version": "2023-06-01",
             "content-type": "application/json"},
            {"model": model, "max_tokens": 4000, "system": system,
             "messages": [{"role": "user", "content": user}]},
        )
        return "".join(b.get("text", "") for b in out.get("content", []))
    # openai-compatible (Qwen local + Gemini)
    base = os.environ.get(cfg["url_env"], "").rstrip("/")
    out = _post(
        f"{base}/chat/completions",
        {"Authorization": f"Bearer {key}", "content-type": "application/json"},
        {"model": model, "temperature": 0.1,
         "messages": [{"role": "system", "content": system},
                      {"role": "user", "content": user}]},
    )
    return out["choices"][0]["message"]["content"]


def parse_findings(raw: str) -> list[dict]:
    """Critics are told to emit only a JSON array. Be forgiving about fences."""
    s = raw.strip()
    if "```" in s:
        s = s.split("```")[1].removeprefix("json").strip() if s.count("```") >= 2 else s
    try:
        data = json.loads(s)
    except json.JSONDecodeError:
        start, end = s.find("["), s.rfind("]")
        if start == -1 or end == -1:
            return []
        try:
            data = json.loads(s[start:end + 1])
        except json.JSONDecodeError:
            return []
    return data if isinstance(data, list) else []


def run_critic(name: str, diff: str, context: str) -> list[dict]:
    cfg = CRITICS[name]
    system = read(os.path.join(PROMPTS, cfg["prompt"]))
    user = f"## Project context (plan, ADRs, constitution)\n{context}\n\n## Diff to review\n```diff\n{diff}\n```"
    print(f"  - {name} reviewing ...")
    findings = parse_findings(call_model(cfg, system, user))
    for f in findings:
        f["_critic"] = name
        f["_authored"] = cfg["authored_code"]
        # Drop unevidenced findings by forcing low confidence (constitution 7.3).
        if not f.get("evidence"):
            f["confidence"] = "low"
    return [f for f in findings if f.get("confidence") != "low"]


# ---- Aggregation ------------------------------------------------------------
def coordinate(findings: list[dict], context: str) -> dict:
    """Fresh Opus context: sees only structured findings, decides one verdict."""
    system = read(os.path.join(PROMPTS, "coordinator.md"))
    user = ("## Findings from the three critics (JSON)\n"
            + json.dumps(findings, indent=2)
            + "\n\n## Project context\n" + context[:20000]
            + "\n\nReturn ONLY the JSON verdict object described in your instructions.")
    try:
        raw = call_model(CRITICS["opus"], system, user)
    except Exception as e:            # coordinator down -> heuristic fallback
        print(f"  ! coordinator unavailable: {e}", file=sys.stderr)
        return fallback_verdict(findings)
    s = raw.strip()
    if "```" in s and s.count("```") >= 2:
        s = s.split("```")[1].removeprefix("json").strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        # Fallback: derive a conservative verdict without the coordinator.
        return fallback_verdict(findings)


def fallback_verdict(findings: list[dict]) -> dict:
    # Weight non-authoring critics; Qwen (authored) never tie-breaks.
    strong = [f for f in findings if not f.get("_authored", True)]
    crit = [f for f in strong if f.get("severity") == "critical"]
    top = sorted(strong or findings,
                 key=lambda f: SEVERITY_RANK.get(f.get("severity", "suggestion"), 0),
                 reverse=True)[:MAX_FINDINGS]
    if crit:
        verdict = "escalate"
    elif len({f.get("_critic", "") for f in strong if f.get("severity") == "warning"}) >= 2:
        verdict = "escalate"       # independent critics agree on a real risk
    elif strong:
        verdict = "approve_with_comments"
    else:
        verdict = "approve"
    return {"verdict": verdict, "summary": "Coordinator fallback (heuristic aggregation).",
            "findings": top}


# ---- Output -----------------------------------------------------------------
def render(verdict: dict) -> str:
    lines = [f"## spec-forge panel — **{verdict['verdict']}**", "",
             verdict.get("summary", ""), ""]
    for f in verdict.get("findings", [])[:MAX_FINDINGS]:
        loc = f.get("file", "?")
        lr = f.get("line_range", "")
        lines.append(f"- **[{f.get('severity','?')}]** `{loc}:{lr}` — {f.get('title','')}"
                     f"  \n  _{f.get('recommendation','')}_ "
                     f"(from {f.get('_critic','?')}, confidence {f.get('confidence','?')})")
    if verdict["verdict"] == "escalate":
        lines += ["", "> Critics split or a critical finding survived — **human review requested.**"]
    return "\n".join(lines)


def post_gitlab(body: str) -> None:
    tok = os.environ.get("GITLAB_TOKEN")
    proj = os.environ.get("CI_PROJECT_ID")
    mr = os.environ.get("CI_MERGE_REQUEST_IID")
    api = os.environ.get("CI_API_V4_URL")
    if not all([tok, proj, mr, api]):
        print("  (no GitLab MR context — printing review instead)\n")
        print(body)
        return
    _post(f"{api}/projects/{proj}/merge_requests/{mr}/notes",
          {"PRIVATE-TOKEN": tok, "content-type": "application/json"},
          {"body": body})
    print("  posted review to MR.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--diff-range", required=True, help="git range, e.g. main...HEAD")
    ap.add_argument("--context", nargs="*", default=["specs/", "docs/adr/",
                    ".specify/memory/constitution.md"])
    ap.add_argument("--only", choices=list(CRITICS), help="run a single critic (local pass)")
    ap.add_argument("--advisory", action="store_true", help="never exit non-zero")
    ap.add_argument("--post-gitlab", action="store_true")
    args = ap.parse_args()

    diff = sh(["git", "diff", args.diff_range])
    if not diff.strip():
        print("spec-forge: empty diff, nothing to review.")
        return 0
    context = gather_context(args.context)

    critics = [args.only] if args.only else list(CRITICS)
    print(f"spec-forge: running critics {critics} on {args.diff_range}")
    findings: list[dict] = []
    for name in critics:
        try:
            findings += run_critic(name, diff, context)
        except Exception as e:            # a down critic must not fail the pipeline
            print(f"  ! {name} unavailable: {e}", file=sys.stderr)

    if args.only:                          # single-critic local pass: just print
        print(render(fallback_verdict(findings)))
        return 0

    verdict = coordinate(findings, context)
    body = render(verdict)
    if args.post_gitlab:
        post_gitlab(body)
    else:
        print(body)

    blocking = os.environ.get("REVIEW_BLOCKING", "false").lower() == "true"
    has_critical = any(f.get("severity") == "critical" for f in verdict.get("findings", []))
    if args.advisory or not blocking:
        return 0
    return 1 if (has_critical or verdict.get("verdict") == "block") else 0


if __name__ == "__main__":
    sys.exit(main())
