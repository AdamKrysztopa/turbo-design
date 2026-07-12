"""THE OUTPUT GUARD. The coefficient ledger's missing twin.

    uv run pytest tests/validation/test_current_numbers.py -q

WHAT THIS GUARDS, AND WHY THE LEDGER GUARD IS NOT ENOUGH
----------------------------------------------------------------------------------------
`tests/validation/test_frozen_coefficients.py` enforces `data/coefficients.md == code`
across 57 NAMED coefficients, both directions, 120 assertions. It is a real control and it
works.

**It stayed 120/120 GREEN through both E-R3 defects.**

Neither defect was a named coefficient. Both were STRUCTURAL LITERALS -- a `2.0 *` inside
an expression, a `/ 2.0` in an ODE -- and between them they moved HECC's stage PR by
**1.0 percentage point**. The ledger has no view of them at all.

    A COEFFICIENT LEDGER GUARDS THE NUMBERS YOU THOUGHT TO NAME.
    Both defects were factors of two hiding in the ALGEBRA, not in the ledger.

So the ledger guards the model's INPUTS. Nothing guarded its OUTPUTS -- every derived
number in this project lived HAND-TYPED IN PROSE, where it could not be re-derived and so
went stale silently the moment the model moved. E-R3 moved all of them at once, and the
staleness was then found in, among other places, THE BLOCKING GEOMETRY GATE ITSELF, which
re-solved every machine and then scored its verdict against three constants transcribed
from a document.

This test closes that. `docs/paper/CURRENT-NUMBERS.md` is GENERATED from a full re-solve of
all three machines plus the geometry gate. This test re-solves again and asserts the
committed document matches, byte for byte.

    A STALE HEADLINE NUMBER IS NOW A RED TEST,
    NOT A DOCUMENT NOBODY RE-CHECKS.

If this goes red, the model moved. That is not a licence to regenerate and move on: find
out WHY it moved, pre-register the change if it is a physics change, and only then
regenerate. The guard exists to make the movement IMPOSSIBLE TO MISS, not to be silenced.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

DOC = REPO / "docs" / "paper" / "CURRENT-NUMBERS.md"


@pytest.fixture(scope="module")
def freshly_solved() -> str:
    import current_numbers

    return current_numbers.build_document()


def test_document_exists() -> None:
    assert DOC.exists(), (
        "docs/paper/CURRENT-NUMBERS.md is missing. "
        "Regenerate: uv run python my_scripts/current_numbers.py"
    )


def test_committed_document_matches_a_fresh_resolve(freshly_solved: str) -> None:
    """The whole point. If the model moved, this document is stale, and so is the paper."""
    committed = DOC.read_text()
    if committed == freshly_solved:
        return

    committed_lines = committed.splitlines()
    fresh_lines = freshly_solved.splitlines()
    diffs = [
        f"    line {i + 1}:\n      committed: {c}\n      re-solved: {f}"
        for i, (c, f) in enumerate(zip(committed_lines, fresh_lines))
        if c != f
    ]
    if len(committed_lines) != len(fresh_lines):
        diffs.append(
            f"    line COUNT differs: committed {len(committed_lines)}, "
            f"re-solved {len(fresh_lines)}"
        )

    pytest.fail(
        "*** docs/paper/CURRENT-NUMBERS.md DOES NOT MATCH A FRESH RE-SOLVE. ***\n\n"
        "The model's published numbers have MOVED. Do NOT simply regenerate and move on:\n"
        "  1. Find out WHY they moved (a coefficient? a structural literal in the algebra?\n"
        "     the ledger guard cannot see the second kind -- that is what E-R3 proved).\n"
        "  2. If it is a physics change, PRE-REGISTER it before adopting it.\n"
        "  3. Only then: uv run python my_scripts/current_numbers.py\n\n"
        f"{len(diffs)} differing line(s):\n" + "\n".join(diffs[:25])
    )


def test_the_falsification_still_holds(freshly_solved: str) -> None:
    """The three signs are the paper. If they ever agree, H_doctrine is DEAD and the paper
    is rewritten around THAT -- so this must fail loudly rather than drift quietly."""
    import current_numbers  # noqa: F401  (kept: makes the dependency explicit)

    assert "The errors do not share a sign" in freshly_solved
    assert "SIGN-FLIP-CAPABLE: NO." in freshly_solved, (
        "A machine's PR-error sign can now be flipped inside its own geometric band. "
        "H_doctrine would be DEAD, and that is the headline -- not a test to fix."
    )
