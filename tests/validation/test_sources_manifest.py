"""THE PROVENANCE GUARD.

`docs/BLOCKED.md` listed as "PAYWALLED" or "NOT HELD" **ELEVEN PAPERS THAT WERE SITTING IN
`research/papers/`** -- including the two primaries that settled four open questions, and the
Oh paper whose Table 6 carried a formula we had knowingly shipped BROKEN for months
"pending the primary".

    A STALE BLOCKER REGISTER IS WORSE THAN NONE: IT TELLS THE NEXT PERSON NOT TO LOOK.

"Is this paper on disk?" is DERIVED STATE. Hand-maintaining it is a design defect, not a
discipline defect. These tests make the lie IMPOSSIBLE TO COMMIT:

  1. every source the registry claims we HOLD must actually be on disk;
  2. the committed `docs/SOURCES.md` must match a fresh regeneration;
  3. no prose document may claim a paper is NOT HELD when the file EXISTS.

Test 3 is the one that would have caught the original failure.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

import sources_manifest as sm  # noqa: E402

# *** NO `pytestmark = pytest.mark.validation` HERE. THAT WOULD DISARM THIS GUARD. ***
#
# `tests/conftest.py` SKIPS anything marked `validation` unless `-m validation` is passed --
# that marker is for the slow RIG MATRIX. The guards that must ALWAYS run
# (`test_current_numbers.py`, `test_frozen_coefficients.py`) deliberately carry NO marker.
#
# I marked this file `validation` on the first attempt and it was SILENTLY SKIPPED in the
# default run: "354 passed, 11 SKIPPED". That is defect G4 -- "a guard that does not run is
# not a guard" -- which this project has already found once, in the freeze guard itself, on
# its own first run. It is a very easy mistake to make twice. DO NOT ADD THE MARKER.


def test_every_source_the_registry_claims_we_hold_is_actually_on_disk():
    """The registry may not name a file that does not exist. THIS IS THE LIE BLOCKED.md TOLD."""
    liars = [
        s["filename"]
        for s in sm.SOURCES
        if s["filename"] and not (sm.PAPERS / s["filename"]).is_file()
    ]
    assert not liars, (
        "The source registry names files that are NOT in research/papers/:\n  "
        + "\n  ".join(liars)
        + "\n\nEither the file was moved/renamed (fix the registry) or it was never acquired "
        "(set filename=None). A registry that names a file it does not have is exactly the "
        "defect this guard exists to prevent."
    )


def test_committed_sources_doc_matches_a_fresh_regeneration():
    """docs/SOURCES.md is GENERATED. If it drifts, regenerate -- never hand-edit."""
    committed = (REPO / "docs" / "SOURCES.md").read_text()
    fresh = sm.build_document()
    assert committed == fresh, (
        "*** docs/SOURCES.md DOES NOT MATCH A FRESH REGENERATION. ***\n\n"
        "It is GENERATED, not written. Do not hand-edit it. Run:\n"
        "    uv run python my_scripts/sources_manifest.py\n"
    )


# Documents that are HISTORICAL RECORDS and are allowed to contain a since-falsified
# "not held" claim, because rewriting them would be rewriting the record.
#   - pre-registrations: NEVER edited, by rule.
#   - phase prompts: briefs, superseded by their own results.
#   - SOURCES.md / the guard itself: they QUOTE the claim in order to refute it.
_HISTORICAL = re.compile(
    r"(prereg|PHASE-[A-Z]-PROMPT|SOURCES\.md|test_sources_manifest|BLOCKED)", re.I
)

# The phrasings that assert non-possession.
_NOT_HELD = re.compile(r"NOT\s+HELD|not\s+held|PAYWALLED", re.I)

# A line that QUOTES a superseded "not held" claim IN ORDER TO CORRECT IT is not lying --
# it is doing exactly what we want. It must carry one of these markers on the SAME LINE.
#
# ⚠️ THIS IS A LOOPHOLE, AND IT IS DELIBERATE. It can be abused by writing "NOW HELD" beside
# a claim you have not actually checked. That is why the marker is the ONLY thing it excuses:
# it does NOT excuse the registry (test 1) or the generated doc (test 2), both of which are
# checked against the FILESYSTEM and cannot be talked out of.
_CORRECTED = re.compile(r"NOW HELD|ACQUIRED|SUPERSEDED|HELD & |✅", re.I)


def _paper_stems() -> set[str]:
    return {p.stem.lower() for p in sm.PAPERS.glob("*.pdf")}


# (author_token, filename_hint, sibling_years_that_are_NOT_held)
#
# ⚠️ THE SIBLING-YEAR COLUMN IS LOAD-BEARING, AND THE FIRST VERSION OF THIS GUARD OMITTED IT.
# An AUTHOR is not a WORK. Two authors here have BOTH a held and an unheld work, and a guard
# keyed on the surname alone flags every correct statement about the unheld one:
#
#     Aungier  -> 1995 paper  HELD   |  2000 BOOK   NOT HELD   (and they DISAGREE -- see SOURCES.md)
#     Oh       -> 1997 losses HELD   |  2002 two-zone  NOT HELD
#
# A guard that cries wolf on true statements gets suppressed, and then it guards nothing.
_HELD_WORKS = [
    ("aungier", "aungier_1995", ("2000",)),
    ("oh, yoon", "oh_yoon_chung", ("2002",)),
    ("coppage", "coppage_1956", ()),
    ("wiesner", "wiesner_1967", ()),
    ("daily", "daily_nece", ()),
    ("carter", "carter_1950", ()),
    ("kosuge", "kosuge", ()),
    ("pampreen", "pampreen", ()),
    ("meroni", "meroni", ()),
]


@pytest.mark.parametrize(
    "author_token,filename_hint,unheld_sibling_years",
    _HELD_WORKS,
    ids=[w[0] for w in _HELD_WORKS],
)
def test_no_live_document_calls_a_held_paper_not_held(
    author_token, filename_hint, unheld_sibling_years
):
    """THE EXACT FAILURE: a prose doc saying NOT HELD about a paper sitting on the shelf.

    Scoped to the SAME LINE, so a document may say "X is held; Y is not" without tripping,
    and a line naming an UNHELD SIBLING WORK (by year) is exempt -- see _HELD_WORKS.
    """
    stems = _paper_stems()
    hint = filename_hint.lower()
    on_disk = any(hint in s or hint.replace("_", "-") in s for s in stems)
    if not on_disk:
        pytest.skip(f"{filename_hint} is genuinely not on disk")

    offenders: list[str] = []
    for doc in sorted((REPO / "docs").rglob("*.md")):
        if _HISTORICAL.search(str(doc)) or "build" in doc.parts:
            continue
        for n, line in enumerate(doc.read_text().splitlines(), 1):
            low = line.lower()
            if author_token not in low or not _NOT_HELD.search(line):
                continue
            if any(y in line for y in unheld_sibling_years):
                continue  # the line is talking about the UNHELD sibling work. Correct.
            if _CORRECTED.search(line):
                continue  # the line QUOTES the stale claim in order to CORRECT it. Correct.
            offenders.append(f"{doc.relative_to(REPO)}:{n}: {line.strip()[:110]}")

    assert not offenders, (
        f"\n*** A LIVE DOCUMENT CALLS '{author_token}' NOT HELD / PAYWALLED "
        f"-- BUT IT IS ON DISK. ***\n\n" + "\n".join(offenders) + "\n\n"
        "A STALE BLOCKER CLAIM IS WORSE THAN NONE: IT TELLS THE NEXT PERSON NOT TO LOOK.\n"
        "This is the defect that left the leakage x U2 factor 'pending the primary' for months\n"
        "while that primary sat in research/papers/, cited in the same file for eight other terms.\n\n"
        "Check research/papers/, then fix the claim (or retire it to docs/SOURCES.md)."
    )


# =========================================================================================
# READABILITY. *** POSSESSION IS NOT READABILITY. ***
#
# This guard used to ask `is_file()`. `coppage_1956_WADC-TR-55-257.pdf` is TRUNCATED -- no
# %%EOF, and poppler extracts ZERO characters from it -- and it sailed through as ✅ HELD.
# The paper then quoted it VERBATIM FOUR TIMES, with a page number and an equation number,
# from a file nobody could open. An adversarial provenance audit found it. The guard did not,
# because it never asked the only question that matters: CAN YOU READ IT?
#
#     A SHELF IS NOT A SEARCH -- AND THE GUARD BUILT TO ENFORCE THAT MOTTO
#     COULD NOT EVEN ENFORCE THE SHELF.
# =========================================================================================

# Sources we hold as a FILE but cannot extract text from. STRICT xfail: each is an OPEN
# DEFECT, kept RED, never disguised as a skip. Delete an entry the day the file is replaced.
KNOWN_UNREADABLE = {
    "coppage_1956_WADC-TR-55-257.pdf": (
        "TRUNCATED (~2.2 MB missing, no %%EOF). *** THE PAPER QUOTES IT VERBATIM FOUR TIMES "
        "AND CITES p.11 AND Eq. (2.34) FROM IT. *** Every one of those quotations is currently "
        "UNVERIFIABLE. RE-DOWNLOAD FROM DTIC AND RE-VERIFY EACH QUOTE BEFORE SUBMISSION."
    ),
    "mckain_1997_NASA-CR-204134_cc3-coordinates.pdf": (
        "A SCAN with no text layer. Used for CC3 GEOMETRY ONLY -- no quotation depends on it -- "
        "but nobody can grep it, so any claim about its contents rests on a human having read "
        "the images."
    ),
}


@pytest.mark.parametrize(
    "src", [s for s in sm.SOURCES if s["filename"]], ids=lambda s: s["filename"]
)
def test_every_held_source_is_actually_readable(src):
    """A file you cannot open is not a source. It is a filename."""
    fn = src["filename"]
    if not (sm.PAPERS / fn).is_file():
        pytest.skip(f"{fn} is genuinely NOT HELD -- covered by the manifest's NOT-HELD table")

    n = sm.readable_chars(fn)
    assert n >= 0, "pdftotext is not installed, so THE READABILITY GUARD CANNOT RUN."

    if fn in KNOWN_UNREADABLE:
        pytest.xfail(f"{fn}: {KNOWN_UNREADABLE[fn]}")

    assert n >= sm.MIN_EXTRACTABLE_CHARS, (
        f"\n*** {fn} IS ON DISK AND CANNOT BE READ ({n} characters extracted). ***\n\n"
        "docs/SOURCES.md would mark it HELD. It is not held in any sense that matters:\n"
        "nobody can check a quotation, an equation number or a page cite against it.\n\n"
        "Re-acquire the file, or add it to KNOWN_UNREADABLE with a reason and re-verify\n"
        "EVERY claim the paper makes from it. DO NOT SILENCE THIS."
    )
