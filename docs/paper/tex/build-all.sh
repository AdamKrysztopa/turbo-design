#!/usr/bin/env bash
# =====================================================================
#  Build the paper and its three companions under names that still mean
#  something once they leave this directory.
#
#  latexmk -jobname=<name> makes the artefact DIRECTLY: no main.pdf is
#  ever produced, so there is nothing to copy and nothing to go stale.
#  (Relative inputs -- ../shared/preamble, ../../generated/numbers,
#  ../../refs.bib -- still resolve against the source dir; -jobname only
#  renames the OUTPUT.)
#
#  This script is also the GATE. A clean latexmk exit does NOT mean a
#  clean document:
#    * "Float too large for page" silently SHEARS TABLE ROWS off the page
#      -- \adjustbox{max width=...} constrains width, never height. This
#      bit us: four rows of C3's comparison table were missing from the
#      PDF while the prose argued from them.
#    * an unresolved \ref renders as "??" in the text.
#    * a page-limit breach is a spec breach.
#  Any of those fails the build.
#
#  Usage:  cd docs/paper/tex && ./build-all.sh [--clean]
#  Output: docs/paper/tex/dist/*.pdf
# =====================================================================
set -uo pipefail

cd "$(dirname "$0")"
DIST="dist"
AUTHOR="Krysztopa"
FAIL=0

if [ "${1:-}" = "--clean" ]; then
  echo "Cleaning build artefacts..."
  for d in . companions/C1-equations companions/C2-experiments companions/C3-limitations; do
    ( cd "$d" && latexmk -C >/dev/null 2>&1 )
  done
  rm -rf "$DIST"
fi

mkdir -p "$DIST"

# build <source-dir> <deliverable-name-without-.pdf> <page-limit>
build() {
  local dir="$1" job="$2" limit="$3"

  printf '\n=== %s.pdf ===\n' "$job"

  ( cd "$dir" && latexmk -pdf -jobname="$job" -interaction=nonstopmode main.tex ) >/dev/null 2>&1
  local rc=$?

  local pdf="$dir/$job.pdf" log="$dir/$job.log"
  if [ "$rc" -ne 0 ] || [ ! -f "$pdf" ]; then
    echo "  BUILD FAILED (latexmk exit $rc) -- see $log"
    FAIL=1
    return
  fi

  local pages floats undef qq
  pages=$(pdfinfo "$pdf" | awk '/^Pages/{print $2}')
  floats=$(grep -c "Float too large" "$log" || true)
  undef=$(grep -cE "Reference .* undefined|Citation .* undefined" "$log" || true)
  qq=$(pdftotext "$pdf" - | grep -c '??' || true)

  printf '  pages=%s (limit %s)  clipped-floats=%s  undefined=%s  ??=%s\n' \
         "$pages" "$limit" "$floats" "$undef" "$qq"

  [ "$pages"  -le "$limit" ] || { echo "  FAIL: over the page limit";                              FAIL=1; }
  [ "$floats" -eq 0 ]        || { echo "  FAIL: clipped float -- rows are being sheared off";       FAIL=1; }
  [ "$undef"  -eq 0 ]        || { echo "  FAIL: undefined reference or citation in the final pass"; FAIL=1; }
  [ "$qq"     -eq 0 ]        || { echo "  FAIL: '??' in the rendered text";                         FAIL=1; }

  mv -f "$pdf" "$DIST/$job.pdf"
  echo "  -> $DIST/$job.pdf"
}

build "."                         "turbo-design-${AUTHOR}"                 999
build "companions/C1-equations"   "turbo-design-C1-equations-${AUTHOR}"     10
build "companions/C2-experiments" "turbo-design-C2-experiments-${AUTHOR}"   10

# C3's limit is 14, not 10, and that is a DECISION -- not a slip.
# The original 10 was not 10 pages of content: a clipped float was shearing four
# rows off the comparison table while the prose argued "the literature is split
# 4-4" from rows the reader could not see. Restoring them costs a landscape page.
# The rest went on content a referee would otherwise use to dismiss the paper --
# the hybrid-set admission, the PR<=3.5 validity-range rebuttal, the second defect
# table, and the E-R12 slip result. Cutting back to 10 means cutting that.
build "companions/C3-limitations" "turbo-design-C3-limitations-${AUTHOR}"   14

printf '\n'
if [ "$FAIL" -ne 0 ]; then
  echo "ONE OR MORE DOCUMENTS FAILED THEIR CHECKS. Nothing here is shippable."
  exit 1
fi
echo "All four documents built and verified."
ls -la "$DIST"/*.pdf
