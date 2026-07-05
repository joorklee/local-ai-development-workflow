#!/usr/bin/env python3
"""resolve-lang-skill.py

Detect the dominant source language of the changed files (JSON from
discover-changes.sh on stdin), map it to the expected best-practice skill name
`effective-<language>`, and verify that skill exists in any pi skill location.

HALT CONTRACT:
  - exit 0  -> skill found. stdout JSON:
      { "language": "go", "skill": "effective-go",
        "skill_path": "<abs SKILL.md or .md>", "counts": {".go": 12, ...} }
  - exit 3  -> no source files to classify (empty changeset).
  - exit 4  -> language detected but its `effective-<lang>` skill is NOT
               installed. stdout JSON has "error" + "language" + "skill" +
               "searched" (dirs checked). The caller MUST halt and surface this.

The caller (SKILL.md) treats exit 4 as a hard stop — do NOT proceed without the
language skill.
"""
import glob
import json
import os
import sys
from collections import Counter

# extension -> (language token used in effective-<language>)
EXT_LANG = {
    ".go": "go",
    ".py": "python",
    ".rs": "rust",
    ".ts": "typescript", ".tsx": "typescript",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".rb": "ruby",
    ".java": "java",
    ".kt": "kotlin", ".kts": "kotlin",
    ".c": "c", ".h": "c",
    ".cc": "cpp", ".cpp": "cpp", ".cxx": "cpp", ".hpp": "cpp",
    ".cs": "csharp",
    ".php": "php",
    ".swift": "swift",
    ".scala": "scala",
    ".ex": "elixir", ".exs": "elixir",
    ".sh": "bash", ".bash": "bash",
    ".pl": "perl",
    ".r": "r",
    ".dart": "dart",
}


def skill_dirs():
    home = os.path.expanduser("~")
    cwd = os.getcwd()
    dirs = [
        os.path.join(home, ".pi", "agent", "skills"),
        os.path.join(home, ".agents", "skills"),
        os.path.join(cwd, ".pi", "skills"),
        os.path.join(cwd, ".agents", "skills"),
    ]
    return [d for d in dirs if os.path.isdir(d)]


def find_skill(name, dirs):
    """Return path to a skill whose directory or frontmatter name == `name`."""
    for d in dirs:
        # directory named exactly <name> containing SKILL.md
        cand = os.path.join(d, name, "SKILL.md")
        if os.path.isfile(cand):
            return cand
        # nested SKILL.md whose frontmatter name matches
        for skill_md in glob.glob(os.path.join(d, "**", "SKILL.md"), recursive=True):
            if _frontmatter_name(skill_md) == name:
                return skill_md
        # root-level <name>.md (pi .pi/skills and ~/.pi/agent/skills allow this)
        cand_md = os.path.join(d, name + ".md")
        if os.path.isfile(cand_md):
            return cand_md
    return None


def _frontmatter_name(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            in_fm = False
            for i, line in enumerate(fh):
                s = line.strip()
                if i == 0 and s == "---":
                    in_fm = True
                    continue
                if in_fm:
                    if s == "---":
                        break
                    if s.lower().startswith("name:"):
                        return s.split(":", 1)[1].strip().strip('"\'')
    except OSError:
        pass
    return None


def main():
    data = json.load(sys.stdin)
    counts = Counter()
    for c in data.get("changes", []):
        _n, ext = os.path.splitext(os.path.basename(c["rel"]))
        lang = EXT_LANG.get(ext.lower())
        if lang:
            counts[lang] += 1

    if not counts:
        print(json.dumps({"error": "no classifiable source files", "language": None}))
        return 3

    language = counts.most_common(1)[0][0]
    skill = f"effective-{language}"
    dirs = skill_dirs()
    path = find_skill(skill, dirs)

    if not path:
        print(json.dumps({
            "error": f"required best-practice skill '{skill}' not found",
            "language": language,
            "skill": skill,
            "searched": dirs,
            "lang_counts": dict(counts),
        }, indent=2))
        return 4

    print(json.dumps({
        "language": language,
        "skill": skill,
        "skill_path": path,
        "lang_counts": dict(counts),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
