"""Guards on the Galvas 1973 `Cp**` transcription (NASA TN D-7487, listing p. 26).

These tests protect a TRANSCRIPTION, so they are shaped differently from a physics test: the
thing that can go wrong is not "the formula is wrong" but "someone tidied a digit". Three
classes of tidying are guarded explicitly, each because it nearly happened:

  1. **The G11 digit.** 0.652 pinned by value, with the reason in the failure message.
  2. **The card-split literal.** 0.752 pinned by value -- reading the listing as plain text
     yields 0.75 and a stray 2.
  3. **Axis orientation.** `DATA((PREC(I,J),I=1,4),J=1,6)` has I varying fastest. Transposing
     I and J produces a table that is plausible everywhere and correct nowhere, so the shape
     AND a known asymmetry are both asserted.

Plus the range behaviour, which must RAISE and never clamp.
"""

from __future__ import annotations

import pytest

from turbodesign.centrifugal.galvas_tables import (
    AMT,
    AREA_RATIOS,
    BARR,
    PREC,
    GalvasRangeError,
    cp_star_star,
)


def test_the_table_has_exactly_the_published_shape():
    """4 Mach x 6 blockage x 5 area ratio = 120 values. A missing card is a silent hole."""
    assert len(AMT) == 4 and len(BARR) == 6 and len(AREA_RATIOS) == 5
    assert set(PREC) == set(AREA_RATIOS)
    total = 0
    for ar in AREA_RATIOS:
        rows = PREC[ar]
        assert len(rows) == len(BARR), f"AR={ar}: {len(rows)} blockage rows, expected {len(BARR)}"
        for row in rows:
            assert len(row) == len(AMT), f"AR={ar}: row has {len(row)} Mach entries"
            total += len(row)
    assert total == 120, f"{total} values transcribed, Galvas prints 120"


def test_every_value_is_a_physical_recovery_coefficient():
    """`Cp**` is a static-pressure recovery coefficient: 0 < Cp** < 1. A transposed digit
    (0.82 -> 8.2) or a dropped decimal point shows up here and nowhere else."""
    for ar in AREA_RATIOS:
        for j, row in enumerate(PREC[ar]):
            for i, v in enumerate(row):
                assert 0.0 < v < 1.0, (
                    f"PREC(AR={ar})[blockage={BARR[j]}][M={AMT[i]}] = {v} is not a recovery "
                    f"coefficient. Check for a dropped decimal point."
                )


def test_the_G11_digit_is_the_published_652_not_the_monotone_642():
    """GATE G11, closed 2026-07-22 by re-reading the scan at 300 dpi.

    `plans/29` §3 hypothesised 0.642 because it is 'the monotone-consistent value'. The scan
    reads **0.652**, and the monotonicity premise is false anyway -- see the companion test
    below. This test exists so that a future reader who notices the non-monotone row cannot
    'fix' it without deliberately deleting a guard that explains why not.
    """
    row = PREC[3.0][BARR.index(0.10)]
    assert row[AMT.index(0.2)] == 0.652, (
        "PREC3 at blockage 0.10, Mach 0.2 must be 0.652 AS PRINTED (NASA TN D-7487 p.26). "
        "0.642 is the value that makes the row monotone -- it is NOT the value on the page. "
        "Correcting a primary source to match an expectation is fitting."
    )


def test_the_monotonicity_premise_behind_642_is_itself_false():
    """The argument for 0.642 was 'Cp** rises monotonically with Mach'. It does not: at high
    area ratio it FALLS. If this test ever fails, the premise has changed and G11 must be
    re-argued from the scan -- not from the table."""
    assert PREC[4.0][0] == (0.842, 0.838, 0.833, 0.828), "PREC4 row 1 should DECREASE with Mach"
    assert PREC[5.0][0] == (0.878, 0.865, 0.852, 0.838), "PREC5 row 1 should DECREASE with Mach"
    lo_ar_rises = PREC[1.2][0][-1] > PREC[1.2][0][0]
    hi_ar_falls = PREC[5.0][0][-1] < PREC[5.0][0][0]
    assert lo_ar_rises and hi_ar_falls, (
        "Cp** rises with Mach at low area ratio and falls at high area ratio; AR=3.0 sits in "
        "the transition, which is why a non-monotone row there is unremarkable."
    )


def test_the_card_split_literal_is_0752_not_075():
    """FORTRAN fixed-form continuation splits literals across cards. PREC4's card ends
    '...,.8,.8,.75' and the next begins with the column-6 marker '1' then '2,.756,...'. The
    value is 0.752. Read as plain text it becomes 0.75, which is wrong by 0.002 and looks
    entirely reasonable."""
    assert PREC[4.0][BARR.index(0.06)][AMT.index(0.2)] == 0.752, (
        "PREC4 at blockage 0.06, Mach 0.2 is 0.752 -- a literal split across two cards. "
        "0.75 means the continuation rule was not applied."
    )


def test_axis_orientation_is_mach_fastest():
    """`DATA((PREC(I,J),I=1,4),J=1,6)`: I (Mach) varies fastest, so each stored tuple is ONE
    blockage row spanning the four Mach values. If I and J were swapped the arrays would still
    have 24 entries and still look plausible -- so assert a known ASYMMETRY, not just a shape.

    At AR=2.0, blockage rows fall steeply (0.644 -> 0.510 at Mach 0.2) while Mach columns rise
    modestly (0.644 -> 0.722 at blockage 0.02). Those two spans differ in sign, so a transpose
    cannot pass.
    """
    prec2 = PREC[2.0]
    across_mach = prec2[0][-1] - prec2[0][0]  # +0.078
    across_blockage = prec2[-1][0] - prec2[0][0]  # -0.134
    assert across_mach > 0 > across_blockage, (
        f"orientation wrong: along a stored tuple Cp** moves {across_mach:+.3f} (should RISE "
        f"with Mach at AR=2.0) and across tuples {across_blockage:+.3f} (should FALL with "
        f"blockage). A transposed table swaps these."
    )


# ------------------------------------------------------------------ interpolation and range


def test_interpolation_reproduces_the_table_at_its_own_nodes():
    """At a published node the interpolator must return the published value exactly. This is
    the analytic limit that makes the interpolation testable at all."""
    for ar in AREA_RATIOS:
        for j, b in enumerate(BARR):
            for i, m in enumerate(AMT):
                assert cp_star_star(m, b, ar) == pytest.approx(PREC[ar][j][i], rel=1e-12)


def test_out_of_range_RAISES_and_never_clamps():
    """`docs/DO-NOT-FIT.md` rule 7. Clamping to the table edge converts 'no data here' into a
    confident number -- the exact failure this project calls an error, not an extrapolation.

    Declared in advance (plans/29 §4.3): HECC's throat Mach RISES with speed and WILL cross
    0.8 on the 85-105 % held-out lines. That must surface as this exception.
    """
    with pytest.raises(GalvasRangeError, match="throat Mach"):
        cp_star_star(0.85, 0.06, 3.0)  # above AMT[-1] = 0.8
    with pytest.raises(GalvasRangeError, match="blockage"):
        cp_star_star(0.5, 0.20, 3.0)  # above BARR[-1] = 0.12
    with pytest.raises(GalvasRangeError, match="area ratio"):
        cp_star_star(0.5, 0.06, 6.0)  # above AREA_RATIOS[-1] = 5.0


def test_the_HECC_selection_line_is_inside_the_published_range():
    """findings/30 §1.5: HECC 70 % Nc runs M_th 0.4622 -> 0.7660 at AR 4.112. Galvas is the
    only candidate whose stated range contains our selection line, and that claim is load
    bearing for the bake-off -- so it is asserted, not left in prose."""
    for m in (0.4622, 0.7660):
        v = cp_star_star(m, 0.06, 4.112)
        assert 0.0 < v < 1.0
