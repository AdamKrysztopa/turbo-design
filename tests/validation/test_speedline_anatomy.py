"""Guard for ``my_scripts/speedline_anatomy.py`` -- the W3a per-mechanism ledger.

Plan: docs/new-nasa-data/plans/_executed/27-w3a-diffuser-and-choke.md, Task A0.1 Step 1.

THE INSTRUMENT CONTRACT (plan [2a]). The driver RECORDS. It carries no threshold, no
band and no verdict; every decision is made in the pre-registration's outcome tables,
against numbers the driver printed. ``test_ledger_carries_no_verdict`` is that contract
made executable: a driver that decides is a driver that can be tuned until it decides
correctly.

The five things this file was written to guard (plan A0.1 Step 1 (a)-(e)):

(a) every row is ``DFLAG = 1``                       -- test_every_row_is_dflag_one
(b) rows CAMPAIGN-SEGMENTED, and ``UFLAG`` is the    -- test_no_row_is_dropped_by_uflag
    campaign label, NEVER a settling flag               test_campaign_segmentation_partitions
    (CLAUDE.md rule 7b)
(c) per-mechanism reconstruction reconciles to the   -- test_ledger_reconciles_to_solver
    solver to 1e-9 relative                             test_closure_is_not_vacuous
(d) internal/parasitic split preserved, never summed -- test_internal_and_parasitic_never_lumped
(e) rows labelled by CONFIG FAMILY (plan [2b])       -- test_every_row_is_labelled_by_family

ON (c), STATED PRECISELY, BECAUSE THE PLAN'S WORDING AND THE SOLVER'S NUMERICS DISAGREE.
The plan asks that the per-mechanism dh "reconcile to the solver's total to 1e-9
relative". The cascade rows (``VanedDiffuser``, ``ExitGuideVanes``) converge P0 with an
UNDER-RELAXED fixed point whose break test is ``|dP0| < 1e-8 * P0``
(``diffusion.py:798``, ``:922``), so the exponential relation
``P0_out = P0_in*exp(-(dh/T)/R)`` holds at the returned state only to ~1e-8 in P0,
i.e. ~1e-7 in an inverted dh. **1e-9 on an inverted dh is unreachable, and reaching for
it would mean reporting the ledger's OWN fixed point instead of the solver's -- which is
re-deriving, exactly what the plan forbids.**

So closure is asserted on the quantity the solver actually returns, P0, which is
STRICTER and is what "the ledger reproduces the solver" means: the driver rebuilds each
component's exit state from its own per-mechanism parts and must land on the solver's
P0. The inverted-dh residual is RECORDED beside it (``rel_error_dh``) rather than
asserted -- it measures the solver's under-relaxation, not the ledger.

NO ``pytest.mark.validation``: unmarked = always runs (see tests/conftest.py -- a guard
that does not run is not a guard).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

import speedline_anatomy as sa  # noqa: E402

# The diagnosis line of the whole wave (plan Sec 3.5: "HECC 70 % is the diagnosis line").
SPEED_FRAC = 0.70
CONFIG = "vaned"

# Closure tolerance on P0 -- see the module docstring for why this is on P0 and not on an
# inverted dh.
CLOSURE_REL = 1e-9


@pytest.fixture(scope="module")
def rows():
    return sa.ledger(SPEED_FRAC, CONFIG)


def test_ledger_is_not_empty(rows):
    assert rows, f"no settled rows at {SPEED_FRAC:.0%} Nc on config {CONFIG!r}"


# ------------------------------------------------------------------ (a) DFLAG = 1


def test_every_row_is_dflag_one(rows):
    """DFLAG=1 is the archive's own settled-point whitelist; it is applied explicitly,
    never assumed (findings/24 Sec 1)."""
    assert [r.dflag for r in rows] == ["1"] * len(rows)


# ---------------------------------------------- (b) campaign segmentation, not settling


def test_no_row_is_dropped_by_uflag(rows):
    """CLAUDE.md rule 7b: ``UFLAG`` tracks the CAMPAIGN, not settling. Using it as a
    steady flag would silently delete a whole test campaign. The ledger must return
    every DFLAG=1 row at this speed, whatever its UFLAG."""
    raw = sa.raw_rows_for(SPEED_FRAC, CONFIG)
    assert len(rows) == len(raw)
    assert {r.rdg for r in rows} == {d["RDG"] for d in raw}


def test_campaign_segmentation_partitions_exactly(rows):
    """Segmenting by campaign loses no row and duplicates none -- the precondition for
    plan A0.1 Step 6, 'quote both, segmented'."""
    segments = sa.segment_by_campaign(rows)
    assert segments, "segmentation produced no campaigns"
    flat = [r for seg in segments.values() for r in seg]
    assert len(flat) == len(rows)
    assert {id(r) for r in flat} == {id(r) for r in rows}


def test_every_row_carries_a_campaign_label(rows):
    assert all(r.campaign not in (None, "") for r in rows)


# ------------------------------------------------------------------- (c) ledger closure


def test_ledger_reconciles_to_solver(rows):
    """The per-mechanism reconstruction must land on the solver's own exit state.

    A ledger that does not close is re-deriving, not reporting (plan A0.1 Step 1c)."""
    for row in rows:
        assert row.closure, f"row {row.rdg} carries no closure record"
        for c in row.closure:
            assert abs(c.rel_error) <= CLOSURE_REL, (
                f"row {row.rdg}, {c.component}.{c.quantity}: ledger "
                f"{c.value_ledger!r} vs solver {c.value_solver!r} "
                f"(rel {c.rel_error:.3e} > {CLOSURE_REL:.0e})"
            )


def test_closure_is_not_vacuous(rows):
    """At least the two CASCADE rows must be closed by INDEPENDENT recomputation of
    their mechanisms. A closure record over components whose dh is merely the inverted
    P0 drop asserts nothing -- it cannot fail."""
    recomputed = {
        c.component for row in rows for c in row.closure if c.basis == sa.BASIS_RECOMPUTED
    }
    assert {"VanedDiffuser", "ExitGuideVanes"} <= recomputed, (
        f"closure is vacuous: no independently-recomputed component among {recomputed}"
    )


def test_every_solved_component_has_a_closure_record(rows):
    for row in rows:
        assert {m.component for m in row.mechanisms} == {c.component for c in row.closure}


# --------------------------------------------- (d) internal / parasitic split preserved


def test_internal_and_parasitic_never_lumped(rows):
    """CLAUDE.md rule 6. Internal losses destroy P0 without changing work; parasitic
    losses add work without a pressure signature. A single summed 'total' erases exactly
    the distinction the efficiency split needs, and makes the rollover unreproducible at
    any coefficient value."""
    for row in rows:
        kinds = {m.kind for m in row.mechanisms}
        assert kinds <= {sa.KIND_INTERNAL, sa.KIND_PARASITIC}, f"row {row.rdg}: {kinds}"
        assert sa.KIND_INTERNAL in kinds
        assert sa.KIND_PARASITIC in kinds


def test_impeller_split_matches_the_solvers_own_split(rows):
    for row in rows:
        for kind, solver_total in (
            (sa.KIND_INTERNAL, row.impeller_internal_total),
            (sa.KIND_PARASITIC, row.impeller_parasitic_total),
        ):
            led = sum(
                m.dh_j_per_kg
                for m in row.mechanisms
                if m.component == "Impeller" and m.kind == kind
            )
            assert led == pytest.approx(solver_total, rel=CLOSURE_REL, abs=0.0), (
                f"row {row.rdg}: impeller {kind} ledger {led} vs solver {solver_total}"
            )


def test_parasitic_work_identity_holds(rows):
    """``work_actual == work_euler + parasitic_total`` EXACTLY (solver.py:718) --
    parasitic in the denominator of eta, never in the pressure channel."""
    for row in rows:
        assert row.work_actual == pytest.approx(
            row.work_euler + row.impeller_parasitic_total, rel=CLOSURE_REL, abs=0.0
        )


# ---------------------------------------------------------------- (e) config family


def test_every_row_is_labelled_by_family(rows):
    """Plan [2b]: VANED and VANELESS are not the same machine and their residuals are
    never pooled. The label is per ROW, so no table can lose it."""
    assert all(r.family in (sa.FAMILY_VANED, sa.FAMILY_VANELESS) for r in rows)
    assert {r.family for r in rows} == {sa.FAMILY_VANED}


# ------------------------------------------------------------- the instrument contract


def test_ledger_carries_no_verdict(rows):
    """Plan [2a]: the driver emits a ledger and nothing else -- no threshold, no band,
    no pass/fail. A driver that decides is a driver that can be tuned until it decides
    correctly."""
    banned = ("verdict", "pass", "fail", "ok", "within_band", "band", "threshold", "flag_bad")
    for holder in (sa.RowLedger, sa.MechanismEntry, sa.ClosureEntry, sa.StationEntry):
        names = set(holder.__dataclass_fields__)
        assert not (names & set(banned)), f"{holder.__name__} carries a verdict field: {names}"


def test_stations_record_both_mach_numbers(rows):
    """CLAUDE.md rule 5: choke is on the MERIDIONAL Mach number. The ABSOLUTE Mach
    routinely exceeds 1 at a centrifugal impeller exit WITHOUT choking, so a ledger that
    recorded only one of them would invite exactly that bug downstream."""
    for row in rows:
        assert row.stations
        for st in row.stations:
            assert st.mach_meridional > 0.0
            assert st.mach_absolute > 0.0


def test_diagnostics_expose_the_quantities_the_mechanisms_are_claims_about(rows):
    """M3 is a claim about the choke-onset variable ``x``; M4 about the diffuser LE
    incidence ANGLE; M5 about ``Df``. None is recoverable from a dh alone, so the ledger
    records them -- otherwise A0.2 would have to confirm or refute them from the very
    untracked scratchpad this task exists to replace."""
    required = {
        ("VanedDiffuser", "diffusion_factor"),
        ("VanedDiffuser", "incidence_deg"),
        ("VanedDiffuser", "choke_onset_x"),
        ("VanedDiffuser", "A_th_over_A_star"),
        ("VanedDiffuser", "choke_linear_term"),
        ("VanedDiffuser", "choke_power_term"),
        ("ExitGuideVanes", "diffusion_factor"),
    }
    for row in rows:
        have = {(d.component, d.name) for d in row.diagnostics}
        assert required <= have, f"row {row.rdg} missing {required - have}"


def test_choke_onset_term_reconstructs_from_its_diagnostics(rows):
    """The recorded ``x`` must be the one that produced the recorded choke dh:
    ``dh = V_in**2 * (k_low*x + x**p) / 2`` (diffusion.py:738). A diagnostic that does
    not reproduce its own mechanism is decoration."""
    for row in rows:
        d = {n.name: n.value for n in row.diagnostics if n.component == "VanedDiffuser"}
        dh = next(
            m.dh_j_per_kg
            for m in row.mechanisms
            if m.component == "VanedDiffuser" and m.mechanism == "choke_onset"
        )
        rebuilt = (
            d["diffuser_inlet_V"] ** 2 * (d["choke_linear_term"] + d["choke_power_term"]) / 2.0
        )
        assert rebuilt == pytest.approx(dh, rel=CLOSURE_REL, abs=0.0)


def test_choke_margins_are_recorded_per_element(rows):
    """Plan A0.1 interface: ``mdot / mdot_choke`` per CANDIDATE choking element -- the
    identity of the limiting element is the question A4 will ask, so the ledger records
    every candidate rather than pre-selecting one."""
    for row in rows:
        assert len(row.choke_margins) >= 2
        assert all(m.mdot_choke_kg_s > 0.0 for m in row.choke_margins)
        assert all(
            m.ratio == pytest.approx(m.mdot_kg_s / m.mdot_choke_kg_s) for m in row.choke_margins
        )
