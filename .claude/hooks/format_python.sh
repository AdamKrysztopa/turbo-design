#!/usr/bin/env bash
# Format + lint a Python file after Claude edits it.
#
# SCOPE: our own code only -- turbodesign/centrifugal/, tests/, my_scripts/, .claude/.
#
# Deliberately does NOT touch the upstream NASA library (turbodesign/*.py, loss/, deviation/,
# ...). Reformatting upstream files would produce large unrelated diffs and make the planned
# upstream bug-report PR (docs/centrifugal/02-tdd-plan.md, Slice 12) unmergeable.
# Upstream files get surgical, minimal edits only.
#
# Hygiene only: ruff would not have caught a single one of the physics bugs in
# docs/centrifugal/00-root-cause-analysis.md. That is what the physics-reviewer agent is for.
set -uo pipefail

payload="$(cat)"
file="$(printf '%s' "$payload" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))' 2>/dev/null || true)"

[ -z "$file" ] && exit 0
[ "${file##*.}" != "py" ] && exit 0
[ -f "$file" ] || exit 0

# Path must be inside one of our own trees.
case "$file" in
  */turbodesign/centrifugal/*|*/tests/*|*/my_scripts/*|*/.claude/*) ;;
  *) exit 0 ;;   # upstream or unknown -> leave it alone
esac

command -v uv >/dev/null 2>&1 || exit 0

uv run --quiet ruff format "$file"      >/dev/null 2>&1 || true
uv run --quiet ruff check --fix "$file" >/dev/null 2>&1 || true

exit 0
