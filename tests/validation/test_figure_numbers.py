"""GUARD: THE FIGURES. Because a stale number inside a PDF is invisible to every other guard.

    THE LEDGER GUARDS THE INPUTS.
    CURRENT-NUMBERS GUARDS THE OUTPUTS.
    numbers.tex GUARDS THE PAPER'S PROSE.
    SOURCES.md GUARDS THE PROVENANCE.
    *** AND NOTHING AT ALL GUARDED THE FIGURES. ***

It showed. On 2026-07-12 the seven figures were generated at 13:10. The E-R11 adoption
(78afef4) landed at 16:27. For the rest of that day every committed figure plotted the
PRE-ADOPTION CONTROL -- Eckardt -4.51 %, HECC +5.30 %, CC3 +19.24 % -- while every macro in
the paper said -2.02 / +5.50 / +19.09. The figures were three hours of physics out of date,
they were about to be placed in the body of the paper, and

    A NUMBER RENDERED INTO A PICTURE IS A NUMBER NO TEXT GUARD CAN READ.

This test reads the numbers BACK OUT of the rendered PDFs (pdftotext) and scores them
against the canonical macros. It guards the ARTEFACT THAT SHIPS, not the script that made it.

NO `pytest.mark.validation`: that marker is skipped by default, and a guard that does not
run is not a guard (defect G4).
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

FIG_DIR = REPO / "docs" / "paper" / "figures"
NUMBERS_TEX = REPO / "docs" / "paper" / "tex" / "generated" / "numbers.tex"

# The PRE-ADOPTION CONTROL errors. NO figure in this paper plots the control -- so if one of
# these strings appears in a rendered figure, that figure was made before E-R11 and is STALE.
# (They are literals ON PURPOSE: they are the thing we are forbidding, not a value we assert.)
STALE_CONTROL = ("-4.51", "+5.30", "+19.24")

SIGNED_PCT = re.compile(r"[-+]\d+\.\d+\s*%")


def _macro(name: str) -> str:
    """The canonical value of a macro, as the string the figures should be printing."""
    doc = NUMBERS_TEX.read_text()
    line = next(ln for ln in doc.splitlines() if f"newcommand{{\\{name}}}" in ln)
    return line.split("{")[-1].rstrip("}").replace("\\%", "").strip()


def _text(pdf: Path) -> str:
    if not shutil.which("pdftotext"):
        pytest.fail(
            "pdftotext is not installed, so THE FIGURE GUARD CANNOT RUN.\n"
            "A guard that does not run is not a guard. Install poppler (`brew install poppler`)."
        )
    out = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, check=True)
    return out.stdout.decode("utf8", "ignore")


FIGURES = sorted(FIG_DIR.glob("fig*.pdf"))


def test_the_figures_exist():
    assert FIGURES, f"no figures found in {FIG_DIR} -- the paper's body \\includegraphics them."


# ---------------------------------------------------------------------------------------
# THE ONE LEGITIMATE EXEMPTION -- AND IT MUST PROVE ITSELF.
#
# fig05 is the mixing counterfactual: its "reading A" IS the as-shipped closure (Kovar's
# Eq. 45 typo, recovered via PreAdoptionMixing), so the pre-adoption errors are exactly what
# it is *supposed* to print. It is the only figure in the paper for which that is true.
#
# An exemption that is merely asserted is a hole. So this one is CONDITIONAL: the figure
# must SAY it is showing the shipped closure. If somebody ever regenerates fig05 from the
# adopted set (as this figure's "reading A" silently was, until E-R11 was caught), the
# "AS SHIPPED" panel label is what keeps the exemption honest.
# ---------------------------------------------------------------------------------------
EXEMPT = {"fig05_mixing_lead": "AS SHIPPED"}


@pytest.mark.parametrize("pdf", FIGURES, ids=lambda p: p.stem)
def test_no_figure_still_plots_the_pre_adoption_control(pdf: Path):
    """THE STALENESS TRIPWIRE. No figure in this paper plots the control -- except one."""
    text = _text(pdf)

    if pdf.stem in EXEMPT:
        marker = EXEMPT[pdf.stem]
        assert marker in text, (
            f"{pdf.name} is EXEMPT from the staleness tripwire because it deliberately plots\n"
            f"the AS-SHIPPED closure -- but it no longer says so: the marker {marker!r} is gone\n"
            "from the rendered figure.\n\n"
            "*** THE EXEMPTION IS NOW UNJUSTIFIED AND THE FIGURE IS UNGUARDED. ***\n"
            "Either restore the label, or delete the exemption and let the tripwire run."
        )
        return

    found = [v for v in STALE_CONTROL if v in text]
    assert not found, (
        f"*** {pdf.name} IS STALE. *** It still prints the PRE-ADOPTION CONTROL {found}.\n"
        "It was rendered before the E-R11 corrections were adopted, and the numbers baked\n"
        "into it CONTRADICT the paper's macros.\n\n"
        "    uv run python my_scripts/figures/" + pdf.stem + ".py\n\n"
        "If a figure is MEANT to show the control, it must say so in its caption -- and this\n"
        "guard must be taught about it explicitly. Do not silence it."
    )


def test_the_map_figure_prints_the_canonical_errors():
    """fig02 is THE MAP -- the three signed errors. They must BE the paper's three errors."""
    pdf = FIG_DIR / "fig02_the_map.pdf"
    if not pdf.exists():
        pytest.skip("fig02 not present")  # pragma: no cover
    printed = {m.replace(" ", "") for m in SIGNED_PCT.findall(_text(pdf))}
    for macro in ("PREck", "PRHecc", "PRCthree"):
        want = _macro(macro) + "%"
        assert want in printed, (
            f"fig02_the_map does not print \\{macro} = {want}.\n"
            f"It printed: {sorted(printed)}\n"
            "THE FIGURE AND THE PROSE ARE REPORTING DIFFERENT MODELS. Regenerate the figure."
        )


# =========================================================================================
# ⭐ THE FIGURES MUST NOT ASSERT WHAT THE PAPER WITHDREW.
#
# This guard checked the figures' NUMBERS and never their SENTENCES. So three figures went
# on asserting, IN TYPE, claims the paper spent four sections retracting:
#
#   fig07: "That is a SECOND, INDEPENDENT disagreement"  -- while its own LaTeX caption, on
#          the SAME PAGE, said the choke error is NOT a second falsification.
#   fig03: "NO MONOTONE FUNCTION OF M_w1s PASSES THROUGH THESE THREE. A compressibility
#          correction ... cannot be the cause."  -- the matched-Mach refutation was WITHDRAWN
#          (it could not have failed), and we ADOPTED a compressibility correction (f_c).
#   fig02: "measurement band (2σ)" on ALL THREE machines -- erasing the paper's own single
#          point of failure, which is that ECKARDT'S COVERAGE FACTOR IS NOT STATED, and that
#          CC3's band is a digitisation floor we invented.
#
#     A RETRACTION THAT DOES NOT REACH THE FIGURES IS NOT A RETRACTION.
#     THE REFEREE READS THE FIGURES.
#
# A provenance audit found all three. The guard did not, because it was pointed at the
# digits. It is now pointed at the claims.
# =========================================================================================

# Phrases no figure may contain, and why. Substring match on the extracted text.
FORBIDDEN = {
    "SECOND, INDEPENDENT": (
        "the choke error is NOT a second, independent falsification. mdot_choke scales with "
        "the delivered P0, so it INHERITS the pressure error. ONE DEFECT, TWO SIGNATURES."
    ),
    "cannot be the cause": (
        "the matched-Mach test was WITHDRAWN as a refutation (all three machines are subsonic, "
        "so it could not have failed) -- AND we ADOPTED a compressibility correction (f_c)."
    ),
    "NO MONOTONE FUNCTION": (
        "same: this is the withdrawn matched-Mach refutation, asserted inside a picture."
    ),
    "band (2": (
        "the three measurement bands are NOT the same kind of object. HECC's is a stated 95% "
        "CI; ECKARDT'S COVERAGE FACTOR IS NOT STATED BY THE SOURCE (the paper's single point "
        "of failure); CC3's is a digitisation floor WE invented. A figure that labels all "
        "three '2-sigma' erases the paper's most important caveat."
    ),
}


@pytest.mark.parametrize("pdf", FIGURES, ids=lambda p: p.stem)
def test_no_figure_asserts_a_claim_the_paper_withdrew(pdf: Path):
    text = _text(pdf)
    hits = [(phrase, why) for phrase, why in FORBIDDEN.items() if phrase in text]
    assert not hits, (
        f"\n*** {pdf.name} ASSERTS A CLAIM THE PAPER HAS WITHDRAWN. ***\n\n"
        + "\n\n".join(f"  FOUND: {p!r}\n  WHY IT IS WRONG: {w}" for p, w in hits)
        + "\n\nThe referee reads the figures. A retraction that does not reach them is not a\n"
        "retraction. Fix the FIGURE SCRIPT in my_scripts/figures/, regenerate, and re-run."
    )
