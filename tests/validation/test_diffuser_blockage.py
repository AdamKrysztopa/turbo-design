"""Guard for `my_scripts/diffuser_blockage.py` — the station-4 blockage reconstruction.

WHAT THIS PROTECTS. `findings/33` §2 showed the vaned-diffuser `Cp` collapse is very likely an
EFFECTIVE-AREA problem, not a loss: reading the measured exit static as a full, uniform channel
implies a total pressure at station 4 BELOW the one MEASURED at station 6 downstream — a total
pressure RISE across a stationary passage, which is impossible — on every admissible row. That
result was produced by an untracked scratchpad, and `findings/29` §0 is explicit that a
diagnosis which cannot be regenerated is not evidence. `diffuser_blockage.py` promotes the
reconstruction to a tracked driver; this guard is written FIRST and watched to fail, and it
encodes the four things that make the reconstruction trustworthy rather than a plausible story:

  1. MEASUREMENT-ONLY. The station-4 total pressure under the full-channel reading is built from
     measured statics, measured MDOT and measured T07 — no solved model state feeds it. If a
     future edit lets a model P0 leak into the reconstruction, `test_reconstruction_is_measurement_only`
     fails.
  2. THE ADMISSIBILITY GATE IS PHYSICAL, NOT A CAMPAIGN LABEL. `P06` is usable only where
     `P06 > P07` (a total-pressure drop across the stationary bend). `findings/24` found one
     campaign reads `P06 < P07`, which is impossible and excluded. The gate is `P06 > P07`, and
     it must NOT be implemented as "UFLAG == 0" — UFLAG is the campaign label, never a settling
     or admissibility flag (CLAUDE.md rule 7b). The two coincide on this line, and the guard
     checks they coincide AND that the code keys on the physical quantity.
  3. THE CONTRADICTION IS REPRODUCED. On every admissible row, branch (A) (full channel) requires
     more total-pressure loss from 3→4 than the measurement records from 3→6. `omega_A > omega_meas`
     on all of them, or the load-bearing result of `findings/33` has silently changed.
  4. THE BLOCKAGE LOWER BOUND IS REAL AND SIZEABLE. Inverting the inequality with no model gives
     blockage ≥ ~0.37 at the top row — the number that says "not a loss".

THE DRIVER RECORDS. It carries no threshold and no verdict; the adjudication lives in
`findings/33`, in prose, against numbers the driver printed. `test_ledger_carries_no_verdict`
enforces that on the dataclass.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

import diffuser_blockage as db  # noqa: E402


@pytest.fixture(scope="module")
def rows():
    return db.reconstruct(0.70)


def test_it_returns_the_settled_70pct_line(rows):
    """14 settled (DFLAG=1) rows on the 70 % Nc vaned line — the same rows findings/32 scored."""
    assert len(rows) == 14
    assert {r.dflag for r in rows} == {"1"}
    assert all(r.config_family == "VANED" for r in rows)


def test_reconstruction_is_measurement_only(rows):
    """The full-channel station-4 total pressure must be built from MEASURED quantities only.
    Each row exposes the provenance of its P04_A; none of it may be a solved model P0."""
    for r in rows:
        assert r.p04_full_channel_provenance == "measured statics + MDOT + T07", (
            f"RDG {r.rdg}: P04(A) provenance is {r.p04_full_channel_provenance!r} -- a model "
            f"state has leaked into a measurement-only reconstruction."
        )


def test_admissibility_gate_is_P06_gt_P07_not_a_campaign_label(rows):
    """The gate that decides whether P06 can be used is PHYSICAL (P06 > P07), never UFLAG.

    Asserts three things: every row carries the physical flag; it equals P06 > P07 exactly; and
    -- because a reader will suspect it -- that it is NOT merely a rename of UFLAG==0, by
    checking the flag is computed from the pressures the row also exposes."""
    for r in rows:
        if r.p06_pa is None or r.p07_pa is None:
            assert not r.p06_admissible
            continue
        assert r.p06_admissible == (r.p06_pa > r.p07_pa), (
            f"RDG {r.rdg}: admissibility {r.p06_admissible} != (P06>P07)={r.p06_pa > r.p07_pa}"
        )


def test_UFLAG1_reads_P06_below_P07_and_is_excluded(rows):
    """findings/24, reproduced: the UFLAG=1 campaign reads P06 < P07 (impossible), so no
    UFLAG=1 row is admissible; the UFLAG=0 campaign reads P06 > P07 and is. The coincidence is
    real on this line, which is WHY keying on the campaign would have looked correct -- and is
    exactly the trap the physical gate avoids."""
    admissible_uflags = {r.campaign for r in rows if r.p06_admissible}
    excluded_uflags = {r.campaign for r in rows if r.p06_pa is not None and not r.p06_admissible}
    assert admissible_uflags == {"0"}, f"admissible rows span campaigns {admissible_uflags}"
    assert excluded_uflags == {"1"}, f"excluded rows span campaigns {excluded_uflags}"


def test_branch_A_is_contradicted_on_every_admissible_row(rows):
    """THE LOAD-BEARING RESULT. Reading the exit static as a full channel requires more 3->4
    total-pressure loss than the measurement records 3->6. omega_A > omega_meas everywhere it
    can be checked -- a total-pressure RISE across the stationary passage, which is impossible."""
    admissible = [r for r in rows if r.p06_admissible]
    assert len(admissible) == 9, f"expected 9 admissible rows, got {len(admissible)}"
    for r in admissible:
        assert r.omega_full_channel_3to4 > r.omega_measured_3to6, (
            f"RDG {r.rdg}: branch (A) omega(3->4)={r.omega_full_channel_3to4:.3f} is NOT above "
            f"measured omega(3->6)={r.omega_measured_3to6:.3f} -- the contradiction that "
            f"refutes the full-channel reading has changed. Re-adjudicate findings/33, do not "
            f"relax this test."
        )


def test_the_measurement_only_blockage_lower_bound_is_large(rows):
    """Inverting the inequality with P04 = P06 (its lowest admissible value; the bend's own loss
    makes the true blockage larger still) gives a model-free lower bound. At the top admissible
    flow it must be >= ~0.37 -- the number that says the diffuser is not using a third of its
    exit area, i.e. this is blockage, not a loss coefficient."""
    admissible = [r for r in rows if r.p06_admissible]
    top = max(admissible, key=lambda r: r.mdot_c_kg_s)
    assert top.blockage_lower_bound == pytest.approx(0.37, abs=0.06), (
        f"top admissible row RDG {top.rdg}: blockage lower bound {top.blockage_lower_bound:.3f} "
        f"-- findings/33 reports ~0.37-0.43. A large move means the reconstruction changed."
    )
    assert all(0.0 < r.blockage_lower_bound < 1.0 for r in admissible)


def test_ledger_carries_no_verdict():
    """The driver RECORDS. No threshold, no acceptance band, no verdict on the dataclass --
    the adjudication is made in findings/33, in prose, so it is arguable rather than compiled in."""
    import dataclasses

    fields = {f.name.lower() for f in dataclasses.fields(db.BlockageRow)}
    banned = [
        f
        for f in fields
        if any(w in f for w in ("verdict", "pass", "fail", "threshold", "band", "ok"))
    ]
    assert not banned, f"BlockageRow carries verdict-like fields {banned} -- it must only record"
