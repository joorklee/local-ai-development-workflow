#!/usr/bin/env bash
# discover-changes.sh
# Finds the git top-level directory (folder containing .git) starting from CWD,
# then lists every untracked or uncommitted source change under it.
#
# Output: JSON on stdout:
#   { "root": "<abs>", "changes": [ {path,rel,status,kind}, ... ],
#     "count": <n>, "deleted_omitted": <n>, "artifacts_skipped": <n> }
#
# Exit codes: 0 success (may be zero changes); 1 not a git repo.
set -euo pipefail

start_dir="${1:-$PWD}"
root="$(git -C "$start_dir" rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "$root" ]]; then
  echo '{"error":"not a git repository","root":null,"changes":[],"count":0}' >&2
  exit 1
fi

mapfile -d '' -t entries < <(git -C "$root" status --porcelain=v1 -z --untracked-files=all)

python3 - "$root" "${entries[@]}" <<'PY'
import json, os, sys

root = sys.argv[1]
raw = sys.argv[2:]

def kind_for(xy):
    if xy == "??": return "untracked"
    if "D" in xy: return "deleted"
    if "R" in xy: return "renamed"
    if "A" in xy: return "added"
    if "M" in xy or "T" in xy: return "modified"
    return "changed"

IGNORE_EXT = {
    ".pyc", ".pyo", ".o", ".a", ".so", ".dll", ".exe", ".class", ".coverage",
    ".lock", ".log", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".gz",
}
IGNORE_PART = {"__pycache__", ".git", "node_modules", "vendor", "dist", "build"}

def is_source(rel, abs_path):
    base = os.path.basename(rel)
    _n, ext = os.path.splitext(base)
    if ext.lower() in IGNORE_EXT: return False
    if base == ".coverage": return False
    if any(part in IGNORE_PART for part in rel.split(os.sep)): return False
    if ext == "" and os.path.isfile(abs_path):
        try:
            with open(abs_path, "rb") as fh:
                if b"\x00" in fh.read(4096): return False
        except OSError:
            pass
    return True

changes, skipped = [], 0
for entry in raw:
    if not entry: continue
    xy, path = entry[:2], entry[3:]
    abs_path = os.path.join(root, path)
    if kind_for(xy) != "deleted" and not is_source(path, abs_path):
        skipped += 1
        continue
    changes.append({"path": abs_path, "rel": path, "status": xy, "kind": kind_for(xy)})

review = [c for c in changes if c["kind"] != "deleted"]
print(json.dumps({
    "root": root, "changes": review, "count": len(review),
    "deleted_omitted": len(changes) - len(review), "artifacts_skipped": skipped,
}, indent=2))
PY
