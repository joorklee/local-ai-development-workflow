#!/usr/bin/env python3
"""group-changes.py

Read the JSON emitted by discover-changes.sh on stdin and partition the changed
files into N (default 5) balanced, logically-cohesive groups.

Grouping heuristic (in priority order):
  1. Keep files in the same directory together.
  2. Keep files sharing a base name stem together (e.g. auth.go / auth_test.go).
  3. Balance total group sizes by file count so no reviewer is starved/overloaded.

Output: JSON { "groups": [ { "id": 1, "files": [rel...] }, ... ], "root": "..." }

If there are fewer changed files than requested groups, empty trailing groups are
omitted (never spawn a reviewer with nothing to review).
"""
import json
import os
import sys
from collections import defaultdict


def stem(path: str) -> str:
    base = os.path.basename(path)
    # strip a trailing _test / .test / .spec marker and extension for clustering
    name, _ext = os.path.splitext(base)
    for suffix in ("_test", ".test", ".spec", "_spec"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    return name


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    data = json.load(sys.stdin)
    root = data.get("root")
    files = [c["rel"] for c in data.get("changes", [])]

    if not files:
        print(json.dumps({"root": root, "groups": [], "count": 0}, indent=2))
        return 0

    # Cluster by (dir, stem) so a source file and its test land together.
    clusters = defaultdict(list)
    for f in files:
        key = (os.path.dirname(f), stem(f))
        clusters[key].append(f)

    # Greedy bin-packing: assign biggest clusters first to the lightest group.
    ordered = sorted(clusters.values(), key=len, reverse=True)
    groups = [[] for _ in range(n)]
    for cluster in ordered:
        target = min(range(n), key=lambda i: len(groups[i]))
        groups[target].extend(cluster)

    out = []
    gid = 1
    for g in groups:
        if not g:
            continue
        out.append({"id": gid, "files": sorted(g)})
        gid += 1

    print(json.dumps({"root": root, "groups": out, "count": len(files)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
