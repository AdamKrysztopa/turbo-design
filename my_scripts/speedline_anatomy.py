"""W3a A0.1 -- the tracked per-mechanism speedline ledger.

    uv run python my_scripts/speedline_anatomy.py                 # tables
    uv run python my_scripts/speedline_anatomy.py --speed 0.70    # one speedline
    uv run python my_scripts/speedline_anatomy.py --json out.json # machine-readable

Plan: ``docs/new-nasa-data/plans/_executed/27-w3a-diffuser-and-choke.md``, Task A0.1.
Guard: ``tests/validation/test_speedline_anatomy.py``.

WHY THIS FILE EXISTS. The mechanisms M1-M5 that motivate W3a came from an UNTRACKED
scratchpad run. Under this project's rules that is not evidence: a diagnosis that cannot
be regenerated cannot be checked, and cannot be shown to have stopped being true. This
driver promotes that run into a tracked, reproducible instrument.

    🛑 THE INSTRUMENT CONTRACT (plan [2a]). THIS DRIVER RECORDS. IT DOES NOT DECIDE.
    It contains no threshold, no acceptance band, no pass/fail and no verdict. Every
    decision is made in the pre-registration's outcome tables, against numbers printed
    here. A driver that decides is a driver that can be tuned until it decides correctly.

    🛑 IT ADDS NO PHYSICS. Read-only with respect to ``turbodesign/``: no coefficient is
    created, changed or fitted (plan, box above Sec 0.1). Every mechanism value below is
    either taken straight off the solver's own result or recomputed by calling the
    component's own published methods.

    🛑 VANED AND VANELESS ARE NOT THE SAME MACHINE (plan [2b]). Every row carries its
    config family. Residuals are never pooled across families, at any level.

    🛑 ``UFLAG`` IS THE CAMPAIGN LABEL, NEVER A SETTLING FLAG (CLAUDE.md rule 7b). The
    settled-point gate is the archive's own ``DFLAG=1`` whitelist. ``UFLAG`` is carried
    so results can be SEGMENTED -- the vaned map is two campaigns 18 months apart, and a
    residual quoted across an 18-month rebuild is not a residual.

HOW THE LEDGER CLOSES, AND WHAT THAT IS WORTH.

Per-component mechanism decomposition has two different provenances here, and they are
labelled, because one of them is evidence and the other is bookkeeping:

``BASIS_RECOMPUTED``  -- the CASCADE rows (``VanedDiffuser``, ``ExitGuideVanes``). Their
    mechanisms (incidence / friction / blade loading / choke onset) are recomputed by
    calling ``_Cascade.incidence_loss``, ``.friction_loss``, ``.loading_loss`` and
    ``VanedDiffuser._choke_loss`` on the solver's own inlet state, and the component's
    fixed-point loop is mirrored so the ledger lands on the solver's exit ``P0``. If any
    one mechanism were wrong, that ``P0`` would not close. THIS IS THE LOAD-BEARING
    CHECK, and ``test_closure_is_not_vacuous`` exists to keep it that way.

``BASIS_DEFINITIONAL`` -- the MARCHING passages (``VanelessSpace``, ``RadialToAxialBend``).
    These carry exactly ONE mechanism (wall friction), so there is nothing to separate:
    the ledger's dh is the inversion of the solver's own P0 drop,
    ``dh = -R*T_out*ln(P0_out/P0_in)``, and its closure is an IDENTITY, not a test. Said
    plainly so nobody reads that row as corroboration.

``BASIS_SOLVER``      -- the IMPELLER. Its per-model dh values are already resolved and
    split by ``EvaluatedLosses``; they are copied, never re-derived.

Closure is asserted on ``P0`` (and on the impeller's work identity), NOT on an inverted
dh. The cascade rows converge P0 with an under-relaxed fixed point whose break test is
``|dP0| < 1e-8*P0`` (``diffusion.py:798``, ``:922``), so an inverted dh can only ever
agree to ~1e-7 -- and chasing 1e-9 there would mean quoting the LEDGER's fixed point in
place of the solver's, which is re-deriving, not reporting. The inverted-dh residual is
recorded anyway, as ``ClosureEntry.rel_error_dh``: it measures the solver's convergence,
and it is a number, so it is printed rather than hidden.

WHAT IS NOT HERE, AND IS NOT AN OVERSIGHT.

The choke margins below cover every element whose capacity the solver's own barriers
already bracket, plus the vaned diffuser's GEOMETRIC throat (1-D sonic, ``Cd = 1``, no
fitted blockage -- ``docs/DO-NOT-FIT.md`` Sec 1a). **The INDUCER THROAT capacity is
deliberately absent.** Its capacity is a relative-frame quantity (CLAUDE.md rule 2) and
building it correctly, with tests against analytic limits and a frame-swap tripwire, is
Task A4.3's job. Inventing it inside a recording driver is how a plausible wrong number
gets into a ledger.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import warnings
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import hecc_campaign as hc  # noqa: E402
from hecc_cases import read_map_rows  # noqa: E402

from turbodesign.centrifugal.diffusion import (  # noqa: E402
    ExitGuideVanes,
    FlowState,
    VanedDiffuser,
    _vm_at_angle,
    state_from_totals,
)

ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"

# ---- vocabulary. Strings, so the JSON dump is self-describing and the guard can name them.
KIND_INTERNAL = "internal"
KIND_PARASITIC = "parasitic"

BASIS_SOLVER = "solver"
BASIS_RECOMPUTED = "recomputed"
BASIS_DEFINITIONAL = "definitional"

FAMILY_VANED = "VANED"
FAMILY_VANELESS = "VANELESS"

_FAMILY_OF = {"vaned": FAMILY_VANED, "vaneless": FAMILY_VANELESS}


# --------------------------------------------------------------------------- the record


@dataclass(frozen=True)
class MechanismEntry:
    """One loss mechanism, in one component, on one row. J/kg.

    ``kind`` is the rule-6 split and is never collapsed: internal losses destroy P0
    without changing work; parasitic losses add work without a pressure signature.
    """

    component: str
    mechanism: str
    dh_j_per_kg: float
    kind: str
    basis: str


@dataclass(frozen=True)
class ClosureEntry:
    """Does the per-mechanism reconstruction land on the solver's own answer?"""

    component: str
    quantity: str
    value_ledger: float
    value_solver: float
    rel_error: float
    basis: str
    # The same comparison expressed on an INVERTED dh instead of on P0. Recorded, never
    # asserted: it measures the component's under-relaxed convergence, not the ledger.
    rel_error_dh: Optional[float] = None


@dataclass(frozen=True)
class StationEntry:
    """One plane's state. BOTH Mach numbers, always (CLAUDE.md rule 5): choke is on the
    MERIDIONAL Mach number, and the ABSOLUTE Mach routinely exceeds 1 at a centrifugal
    impeller exit without choking."""

    name: str
    radius_m: float
    P0: float
    P: float
    T0: float
    T: float
    Vm: float
    Vt: float
    mach_absolute: float
    mach_meridional: float
    alpha_flow_deg: float  # absolute flow angle FROM MERIDIONAL
    metal_angle_deg: Optional[float]  # the blade metal angle at this plane, if any
    mach_relative: Optional[float] = None  # rotor planes only


@dataclass(frozen=True)
class Diagnostic:
    """A named scalar a mechanism is a FUNCTION of, recorded because the mechanism's dh
    alone cannot be inverted back to it.

    ``Df`` and the choke-onset ``x`` are the inputs to two of the mechanisms above; the
    incidence ANGLE is the input to a third. Recording only the dh would make every
    claim about them uncheckable from the tracked ledger.
    """

    component: str
    name: str
    value: float
    units: str


@dataclass(frozen=True)
class ChokeMargin:
    """``mdot / mdot_choke`` for one CANDIDATE limiting element.

    Every candidate is recorded, never pre-selected: WHICH element limits, and whether
    its identity changes with speed, is the question A4 asks.
    """

    element: str
    criterion: str
    mdot_kg_s: float
    mdot_choke_kg_s: float
    ratio: float


@dataclass(frozen=True)
class RowLedger:
    """One settled archive row: what was measured, what the model did, and why."""

    # identity
    rdg: str
    source_file: str
    row_index: int
    config_key: str
    family: str
    campaign: str  # UFLAG -- the campaign label, NEVER a settling flag
    dflag: str
    nc_pct: float
    speed_frac: float
    # map coordinates
    mdot_c_kg_s: float
    phi: float  # mdot_c / max(mdot_c) on this speedline -- a coordinate, not a criterion
    # measured (recorded; scored nowhere in this file)
    tpr30_measured: Optional[float]
    tpr70_measured: Optional[float]
    # model
    status: str
    tpr30_model: Optional[float]
    tpr70_model: Optional[float]
    slip_factor: Optional[float]
    work_euler: Optional[float]
    work_actual: Optional[float]
    impeller_internal_total: Optional[float]
    impeller_parasitic_total: Optional[float]
    # anatomy
    mechanisms: tuple = ()
    closure: tuple = ()
    stations: tuple = ()
    choke_margins: tuple = ()
    diagnostics: tuple = ()
    notes: tuple = field(default=())


# ------------------------------------------------------------------------ row selection


def _decoder():
    return hc._decoder()


def raw_rows_for(speed_frac: float, config: str) -> list:
    """The archive rows for one (speed, config): ``DFLAG=1``, whatever the ``UFLAG``.

    The settled gate is ``DFLAG`` and only ``DFLAG``. ``UFLAG`` is not consulted here --
    filtering on it would silently delete a whole test campaign (CLAUDE.md rule 7b).
    """
    decoder = _decoder()
    nc_target = round(speed_frac * 100.0)
    out = []
    for row in read_map_rows(ARCHIVE, decoder):
        if decoder.config_of(row["source_file"]).key != config:
            continue
        if row.get("DFLAG") != "1":
            continue
        if round(float(row["NC"])) != nc_target:
            continue
        out.append(row)
    out.sort(key=lambda r: float(r["MDOTC"]))
    return out


# How close two corrected flows must be to count as "the same operating point" for the
# cross-campaign comparison. A STATED SELECTION KNOB, in the sense of findings/24 Sec 1's
# metric knobs -- not fitted, and it decides nothing: it only chooses which rows are
# printed side by side, and both rows are always printed in full.
MATCH_REL_TOL = 1e-3


def matched_cross_campaign_pairs(rows: list, tol: float = MATCH_REL_TOL) -> list:
    """Pairs of rows at effectively the same corrected flow but in DIFFERENT campaigns.

    Plan A0.1 Step 6. The vaned map is two campaigns 18 months apart; where they overlap,
    the SPREAD BETWEEN THEM bounds what any residual at that flow can mean. Both rows are
    returned, never averaged.
    """
    out = []
    for i, a in enumerate(rows):
        for b in rows[i + 1 :]:
            if a.campaign == b.campaign:
                continue
            if a.tpr70_measured is None or b.tpr70_measured is None:
                continue
            denom = max(a.mdot_c_kg_s, b.mdot_c_kg_s)
            if denom and abs(a.mdot_c_kg_s - b.mdot_c_kg_s) / denom <= tol:
                out.append((a, b))
    return out


def segment_by_campaign(rows: list) -> dict:
    """Group rows by campaign (``UFLAG``). Partition: nothing lost, nothing duplicated.

    Plan A0.1 Step 6: where two rows share a corrected flow across the 2013/2014
    rebuild, both are quoted, segmented -- never averaged into one 'residual'.
    """
    out: dict = defaultdict(list)
    for r in rows:
        out[r.campaign].append(r)
    return dict(out)


# ------------------------------------------------------------------ capacity primitives
#
# Both are the ANALYTIC flux peak of the same passage the solver's own continuity
# bracket stops at -- reported, not invented. cp = gamma*R/(gamma-1) throughout, so the
# recurring factor gamma*R/(2*cp) is exactly (gamma-1)/2.


def _mdot_at_meridional_sonic(P0, T0, Vt, area, fluid) -> float:
    """Capacity of a passage at FIXED SWIRL: the flux peak is at MERIDIONAL Mach 1
    (``solve_vm_from_continuity``'s bracket -- the vaneless case)."""
    g, R, cp = fluid.gamma, fluid.R, fluid.cp
    num = g * R * (T0 - Vt * Vt / (2.0 * cp))
    Vm = math.sqrt(max(num, 0.0) / (1.0 + g * R / (2.0 * cp)))
    T = T0 - (Vm * Vm + Vt * Vt) / (2.0 * cp)
    P = P0 * (T / T0) ** (g / (g - 1.0))
    return (P / (R * T)) * Vm * area


def _mdot_at_absolute_sonic(P0, T0, alpha, area, fluid) -> float:
    """Capacity of a BLADED row at FIXED ANGLE: the flux peak is at ABSOLUTE Mach 1,
    ``Vm = a*cos(alpha)`` (``_vm_at_angle``'s bracket) -- NOT at meridional Mach 1,
    which is already past the peak."""
    g, R, cp = fluid.gamma, fluid.R, fluid.cp
    Vm = math.cos(alpha) * math.sqrt(g * R * T0 / (1.0 + g * R / (2.0 * cp)))
    V2 = Vm * Vm / (math.cos(alpha) ** 2)
    T = T0 - V2 / (2.0 * cp)
    P = P0 * (T / T0) ** (g / (g - 1.0))
    return (P / (R * T)) * Vm * area


def _mdot_one_d_sonic_throat(P0, T0, A_throat, fluid) -> float:
    """The standard 1-D critical capacity of a geometric throat at a given stagnation
    state, ``Cd = 1``: no discharge coefficient and no blockage is applied.

    HECC's inducer throat blockage DOES NOT EXIST in any source (``docs/DO-NOT-FIT.md``
    Sec 1a): a Cd of 0.9066 would close the choke gap exactly, and is NOT adopted. The
    same discipline is applied here.
    """
    g, R = fluid.gamma, fluid.R
    return (
        A_throat
        * P0
        / math.sqrt(T0)
        * math.sqrt(g / R)
        * (2.0 / (g + 1.0)) ** ((g + 1.0) / (2.0 * (g - 1.0)))
    )


# ------------------------------------------------------- per-component mechanism ledger


def _dh_from_p0_drop(P0_in, P0_out, T_out, fluid) -> float:
    """Invert the components' own P0 relation ``P0_out = P0_in*exp(-(dh/T_out)/R)``."""
    return -fluid.R * T_out * math.log(P0_out / P0_in)


def _cascade_pieces(cas, cas_load, inlet, V_out, Vt_out, r_mean, d_h):
    """The three cascade mechanisms at a given exit velocity. The Df range warning is
    suppressed here exactly as the components suppress it inside their own loops -- it
    fires once, on the converged state, from the solver's own call."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return {
            "incidence": cas.incidence_loss(inlet),
            "friction": cas.friction_loss(inlet, V_out, d_h),
            "blade_loading": cas_load.loading_loss(inlet, V_out, Vt_out, r_mean),
        }


def _mirror_vaned_diffuser(vd: VanedDiffuser, inlet: FlowState, mdot: float, fluid):
    """Mirror ``VanedDiffuser.solve`` (diffusion.py:740-811) to expose its mechanisms.

    The loop, the under-relaxation and the break test are reproduced EXACTLY so the
    ledger lands on the solver's own P0; the guard asserts that landing. Mirroring is
    the same discipline ``hecc_campaign._slip_factor`` / ``._te_residual`` already use:
    recompute from public state, never patch upstream. ``turbodesign/`` stays untouched.
    """
    cas, cas_load = vd._cascade, vd._cascade_loading
    r_mean = 0.5 * (vd.r3 + vd.r4)
    T0 = inlet.T0
    alpha4 = math.radians(cas.exit_flow_angle_deg(r_mean))
    area4 = 2.0 * math.pi * vd.r4 * vd.b * (1.0 - vd.blockage)
    d_h = (
        2.0
        * vd.b
        * (2.0 * math.pi * r_mean / cas_load.n_vanes)
        / (vd.b + 2.0 * math.pi * r_mean / cas_load.n_vanes)
    )
    dh_choke = vd._choke_loss(inlet, mdot, fluid)

    P0 = inlet.P0
    for _ in range(200):
        Vm4 = _vm_at_angle(P0, T0, alpha4, area4, mdot, fluid)
        V4 = Vm4 / math.cos(alpha4)
        parts = _cascade_pieces(cas, cas_load, inlet, V4, Vm4 * math.tan(alpha4), r_mean, d_h)
        dh_total = sum(parts.values()) + dh_choke
        T4 = T0 - V4 * V4 / (2.0 * fluid.cp)
        P0_new = inlet.P0 * math.exp(-(dh_total / T4) / fluid.R)
        P0_new = P0 + 0.5 * (P0_new - P0)
        if abs(P0_new - P0) < 1e-8 * P0:
            P0 = P0_new
            break
        P0 = P0_new

    # Quote the mechanisms on the CONVERGED state -- the state the ledger reports.
    Vm4 = _vm_at_angle(P0, T0, alpha4, area4, mdot, fluid)
    V4 = Vm4 / math.cos(alpha4)
    T4 = T0 - V4 * V4 / (2.0 * fluid.cp)
    Vt4 = Vm4 * math.tan(alpha4)
    parts = _cascade_pieces(cas, cas_load, inlet, V4, Vt4, r_mean, d_h)
    parts["choke_onset"] = dh_choke

    # The INPUTS the mechanisms are functions of. Df keys the blade-loading loss (M5),
    # x keys the choke-onset loss (M3), the incidence ANGLE keys the incidence loss (M4).
    g = fluid.gamma
    rho0 = inlet.P0 / (fluid.R * inlet.T0)
    a0 = fluid.speed_of_sound(inlet.T0)
    A_star = (mdot / (rho0 * a0)) * ((g + 1.0) / 2.0) ** ((g + 1.0) / (2.0 * (g - 1.0)))
    ratio = (vd.throat_area / A_star) if vd.throat_area is not None else float("nan")
    x = vd.choke_onset_scale * (vd.choke_onset_threshold - ratio)
    fired = x > 0.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        Df = cas_load.diffusion_factor(inlet, V4, Vt4, r_mean)
    diags = {
        "diffusion_factor": (Df, "-"),
        "incidence_deg": (math.degrees(inlet.alpha) - vd.beta_le_deg, "deg"),
        "diffuser_inlet_V": (inlet.V, "m/s"),
        "diffuser_exit_V": (V4, "m/s"),
        "A_th_over_A_star": (ratio, "-"),
        "choke_onset_x": (x, "-"),
        "choke_linear_term": (vd.choke_k_low * x if fired else 0.0, "-"),
        "choke_power_term": (x**vd.choke_high_power if fired else 0.0, "-"),
        # x at which the linear and high-power terms are equal -- the entry to the
        # regime diffusion.py:713 says "turns a flat speedline into the observed
        # collapse". Recorded, never compared to anything here.
        "choke_x_parity": (vd.choke_k_low ** (1.0 / (vd.choke_high_power - 1.0)), "-"),
        "solidity_loading": (cas_load.solidity(r_mean), "-"),
    }
    return P0, T4, parts, {"alpha_exit_deg": math.degrees(alpha4), "area_exit_m2": area4}, diags


def _mirror_egv(egv: ExitGuideVanes, inlet: FlowState, mdot: float, fluid):
    """Mirror ``ExitGuideVanes.solve`` (diffusion.py:893-930). Same contract as above."""
    from turbodesign.centrifugal.diffusion import _Cascade

    cas = _Cascade(
        beta_le_deg=egv.beta_le_deg,
        beta_te_deg=egv.beta_te_deg,
        n_vanes=egv.n_vanes,
        chord=egv.chord,
        Cf=egv.Cf,
        f_inc=egv.f_inc,
    )
    T0 = inlet.T0
    alpha_out = math.radians(cas.exit_flow_angle_deg(egv.r_mean))
    area = 2.0 * math.pi * egv.r_mean * egv.b * (1.0 - egv.blockage)
    pitch = 2.0 * math.pi * egv.r_mean / egv.n_vanes
    d_h = 2.0 * egv.b * pitch / (egv.b + pitch)

    P0 = inlet.P0
    for _ in range(200):
        Vm = _vm_at_angle(P0, T0, alpha_out, area, mdot, fluid)
        V = Vm / math.cos(alpha_out)
        parts = _cascade_pieces(cas, cas, inlet, V, Vm * math.tan(alpha_out), egv.r_mean, d_h)
        dh_total = sum(parts.values())
        T = T0 - V * V / (2.0 * fluid.cp)
        P0_new = inlet.P0 * math.exp(-(dh_total / T) / fluid.R)
        P0_new = P0 + 0.5 * (P0_new - P0)
        if abs(P0_new - P0) < 1e-8 * P0:
            P0 = P0_new
            break
        P0 = P0_new

    Vm = _vm_at_angle(P0, T0, alpha_out, area, mdot, fluid)
    V = Vm / math.cos(alpha_out)
    T = T0 - V * V / (2.0 * fluid.cp)
    Vt_out = Vm * math.tan(alpha_out)
    parts = _cascade_pieces(cas, cas, inlet, V, Vt_out, egv.r_mean, d_h)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        Df = cas.diffusion_factor(inlet, V, Vt_out, egv.r_mean)
    diags = {
        "diffusion_factor": (Df, "-"),
        "incidence_deg": (math.degrees(inlet.alpha) - egv.beta_le_deg, "deg"),
        "egv_inlet_V": (inlet.V, "m/s"),
    }
    return P0, T, parts, {"alpha_exit_deg": math.degrees(alpha_out), "area_exit_m2": area}, diags


# ------------------------------------------------------------------------- the assembly


def _rel(a: float, b: float) -> float:
    return 0.0 if b == 0.0 else (a - b) / b


def _station_from_flowstate(name, st: FlowState, fluid, metal_deg) -> StationEntry:
    return StationEntry(
        name=name,
        radius_m=st.r,
        P0=st.P0,
        P=st.P,
        T0=st.T0,
        T=st.T,
        Vm=st.Vm,
        Vt=st.Vt,
        mach_absolute=st.mach(fluid),
        mach_meridional=st.mach_meridional(fluid),
        alpha_flow_deg=st.alpha_deg,
        metal_angle_deg=metal_deg,
    )


def _station_from_thermo(name, d: dict, fluid, metal_deg) -> StationEntry:
    """A ROTOR plane. Carries the relative Mach too -- losses live in the relative frame
    (CLAUDE.md rule 2), so a rotor station that reported only absolute quantities would
    invite exactly the frame error that rule exists to prevent."""
    a = fluid.speed_of_sound(d["T"])
    V = math.hypot(d["Vm"], d["Vt"])
    return StationEntry(
        name=name,
        radius_m=float("nan"),
        P0=d["P0"],
        P=d["P"],
        T0=d["T0"],
        T=d["T"],
        Vm=d["Vm"],
        Vt=d["Vt"],
        mach_absolute=V / a,
        mach_meridional=d["Vm"] / a,
        alpha_flow_deg=math.degrees(math.atan2(d["Vt"], d["Vm"])),
        metal_angle_deg=metal_deg,
        mach_relative=d["W"] / a,
    )


def _anatomy(record: dict, stage, mdot: float):
    """Mechanisms, closure, stations and choke margins for one converged record."""
    fluid = stage.fluid
    model = record["model"]
    mechanisms: list = []
    closure: list = []
    stations: list = []
    margins: list = []
    diagnostics: list = []
    notes: list = []

    # ---- impeller: copied from EvaluatedLosses, never re-derived (BASIS_SOLVER)
    internal = model["losses"]["internal"]
    parasitic = model["losses"]["parasitic"]
    for name, dh in internal.items():
        mechanisms.append(MechanismEntry("Impeller", name, dh, KIND_INTERNAL, BASIS_SOLVER))
    for name, dh in parasitic.items():
        mechanisms.append(MechanismEntry("Impeller", name, dh, KIND_PARASITIC, BASIS_SOLVER))

    internal_total = sum(internal.values())
    parasitic_total = sum(parasitic.values())
    closure.append(
        ClosureEntry(
            "Impeller",
            "internal_total",
            internal_total,
            model["work_euler"] - model["work_actual"] * model["impeller_eta_is"],
            _rel(
                internal_total,
                model["work_euler"] - model["work_actual"] * model["impeller_eta_is"],
            ),
            BASIS_SOLVER,
        )
    )
    closure.append(
        ClosureEntry(
            "Impeller",
            "work_actual",
            model["work_euler"] + parasitic_total,
            model["work_actual"],
            _rel(model["work_euler"] + parasitic_total, model["work_actual"]),
            BASIS_SOLVER,
        )
    )

    te = model["stations"]["impeller_te"]
    stations.append(
        _station_from_thermo(
            "impeller_le",
            model["stations"]["impeller_le"],
            fluid,
            stage.impeller.inducer_blade_angle_deg,
        )
    )
    stations.append(_station_from_thermo("impeller_te", te, fluid, stage.impeller.backsweep_deg))

    # ---- the stationary path
    te_geom = stage.path.station_at_radius(stage.impeller.r_te).with_blockage(
        stage.impeller.blockage
    )
    cur = state_from_totals(
        P0=te["P0"],
        T0=te["T0"],
        Vm=te["Vm"],
        Vt=te["Vt"],
        r=stage.impeller.r_te,
        b=te_geom.b,
        fluid=fluid,
        s=te["s"],
    )

    solved = [FlowState(**d) for d in model["stage_states"]]
    for comp, out in zip(stage.components, solved):
        name = type(comp).__name__
        if isinstance(comp, VanedDiffuser):
            P0_led, T_out, parts, geo, diags = _mirror_vaned_diffuser(comp, cur, mdot, fluid)
            basis = BASIS_RECOMPUTED
            diagnostics += [Diagnostic(name, k, v, u) for k, (v, u) in diags.items()]
            margins.append(
                ChokeMargin(
                    f"{name} exit annulus",
                    "absolute M = 1 at fixed vane angle (_vm_at_angle bracket)",
                    mdot,
                    _mdot_at_absolute_sonic(
                        cur.P0,
                        cur.T0,
                        math.radians(geo["alpha_exit_deg"]),
                        geo["area_exit_m2"],
                        fluid,
                    ),
                    0.0,
                )
            )
            if comp.throat_area is not None:
                margins.append(
                    ChokeMargin(
                        f"{name} geometric throat",
                        "1-D sonic capacity at the row-inlet stagnation state, Cd = 1",
                        mdot,
                        _mdot_one_d_sonic_throat(cur.P0, cur.T0, comp.throat_area, fluid),
                        0.0,
                    )
                )
        elif isinstance(comp, ExitGuideVanes):
            P0_led, T_out, parts, geo, diags = _mirror_egv(comp, cur, mdot, fluid)
            basis = BASIS_RECOMPUTED
            diagnostics += [Diagnostic(name, k, v, u) for k, (v, u) in diags.items()]
            margins.append(
                ChokeMargin(
                    f"{name} annulus",
                    "absolute M = 1 at fixed vane angle (_vm_at_angle bracket)",
                    mdot,
                    _mdot_at_absolute_sonic(
                        cur.P0,
                        cur.T0,
                        math.radians(geo["alpha_exit_deg"]),
                        geo["area_exit_m2"],
                        fluid,
                    ),
                    0.0,
                )
            )
        else:
            # A marching passage: ONE mechanism, so there is nothing to separate. The dh
            # is the inversion of the solver's own P0 drop and its closure is an
            # IDENTITY -- see the module docstring.
            P0_led = out.P0
            parts = {"wall_friction": _dh_from_p0_drop(cur.P0, out.P0, out.T, fluid)}
            basis = BASIS_DEFINITIONAL
            area = 2.0 * math.pi * out.r * out.b * (1.0 - getattr(comp, "blockage", 0.0))
            margins.append(
                ChokeMargin(
                    f"{name} exit annulus (r = {out.r:.4f} m)",
                    "meridional Ma_m = 1 at fixed swirl (solve_vm_from_continuity bracket)",
                    mdot,
                    _mdot_at_meridional_sonic(cur.P0, cur.T0, out.Vt, area, fluid),
                    0.0,
                )
            )

        for mech, dh in parts.items():
            mechanisms.append(MechanismEntry(name, mech, dh, KIND_INTERNAL, basis))

        dh_ledger = sum(parts.values())
        dh_solver = _dh_from_p0_drop(cur.P0, out.P0, out.T, fluid)
        closure.append(
            ClosureEntry(
                name,
                "P0_exit",
                P0_led,
                out.P0,
                _rel(P0_led, out.P0),
                basis,
                rel_error_dh=_rel(dh_ledger, dh_solver),
            )
        )
        stations.append(_station_from_flowstate(f"{name}_exit", out, fluid, _metal_te_deg(comp)))
        cur = out

    margins = [
        ChokeMargin(
            m.element, m.criterion, m.mdot_kg_s, m.mdot_choke_kg_s, m.mdot_kg_s / m.mdot_choke_kg_s
        )
        for m in margins
    ]
    notes.append(
        "inducer-throat capacity is NOT recorded here: it is a relative-frame quantity "
        "(CLAUDE.md rule 2) and belongs to Task A4.3, with its own frame-swap test."
    )
    return mechanisms, closure, stations, margins, diagnostics, notes


def _metal_te_deg(comp) -> Optional[float]:
    return getattr(comp, "beta_te_deg", None)


def ledger(speed_frac: float, config: str = "vaned") -> list:
    """The per-mechanism ledger for one speedline of one config. RECORDS ONLY."""
    raw = raw_rows_for(speed_frac, config)
    if not raw:
        return []
    decoder = _decoder()
    cfg = decoder.config_of(raw[0]["source_file"])
    stage_template = hc._stage_for_config(cfg)
    mdot_max = max(float(r["MDOTC"]) for r in raw)

    out = []
    for row in raw:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            record = hc.solve_case(row)
        mdot = record["mdot_kg_s"]

        mechanisms = closure = stations = margins = diagnostics = ()
        notes: tuple = ()
        model = record["model"]
        if model is not None:
            import dataclasses

            impeller = dataclasses.replace(
                stage_template.impeller,
                tip_clearance=hc.bcs_of(row).clearance_mean_m,
            )
            stage = dataclasses.replace(stage_template, impeller=impeller)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                m, c, s, g, dg, n = _anatomy(record, stage, mdot)
            mechanisms, closure, stations, margins, diagnostics, notes = (
                tuple(m),
                tuple(c),
                tuple(s),
                tuple(g),
                tuple(dg),
                tuple(n),
            )

        out.append(
            RowLedger(
                rdg=row["RDG"],
                source_file=row["source_file"],
                row_index=row["row_index"],
                config_key=cfg.key,
                family=_FAMILY_OF[cfg.diffuser],
                campaign=row["UFLAG"],
                dflag=row["DFLAG"],
                nc_pct=float(row["NC"]),
                speed_frac=speed_frac,
                mdot_c_kg_s=mdot,
                phi=float(row["MDOTC"]) / mdot_max,
                tpr30_measured=_maybe_float(row.get("TPR30")),
                tpr70_measured=_maybe_float(row.get("TPR70")),
                status=record["status"],
                tpr30_model=_model_tpr30(model),
                tpr70_model=(model or {}).get("stage_PR"),
                slip_factor=(model or {}).get("slip_factor"),
                work_euler=(model or {}).get("work_euler"),
                work_actual=(model or {}).get("work_actual"),
                impeller_internal_total=(
                    sum(model["losses"]["internal"].values()) if model else None
                ),
                impeller_parasitic_total=(
                    sum(model["losses"]["parasitic"].values()) if model else None
                ),
                mechanisms=mechanisms,
                closure=closure,
                stations=stations,
                choke_margins=margins,
                diagnostics=diagnostics,
                notes=notes,
            )
        )
    return out


def _maybe_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _model_tpr30(model):
    if not model or not model.get("stage_states"):
        return None
    return model["stage_states"][0]["P0"] / model["stations"]["impeller_le"]["P0"]


# --------------------------------------------------------------------------------- CLI


def _print_tables(rows: list) -> None:
    if not rows:
        print("no settled rows")
        return
    fam = {r.family for r in rows}
    print(f"\nconfig family: {'/'.join(sorted(fam))}   (never pooled -- plan [2b])")
    print(f"rows: {len(rows)}   DFLAG values: {sorted({r.dflag for r in rows})}")

    segs = segment_by_campaign(rows)
    print(
        f"campaigns (UFLAG -- the CAMPAIGN label, not a settling flag): "
        f"{ {k: len(v) for k, v in sorted(segs.items())} }"
    )

    print("\n-- A. per-row map coordinates and stage channels " + "-" * 30)
    print(
        f"{'RDG':>6} {'UFLAG':>5} {'mdot_c':>8} {'phi':>6} {'TPR30m':>8} {'TPR30M':>8} "
        f"{'TPR70m':>8} {'TPR70M':>8} {'sigma':>7}"
    )
    for r in rows:
        print(
            f"{r.rdg:>6} {r.campaign:>5} {r.mdot_c_kg_s:8.4f} {r.phi:6.3f} "
            f"{_f(r.tpr30_measured):>8} {_f(r.tpr30_model):>8} "
            f"{_f(r.tpr70_measured):>8} {_f(r.tpr70_model):>8} {_f(r.slip_factor, 4):>7}"
        )

    comps = _ordered_components(rows)
    print("\n-- B. per-component internal dh [J/kg], across the flow sweep " + "-" * 12)
    print(f"{'RDG':>6} {'phi':>6} " + " ".join(f"{c[:14]:>14}" for c in comps))
    for r in rows:
        tot = defaultdict(float)
        for m in r.mechanisms:
            if m.kind == KIND_INTERNAL:
                tot[m.component] += m.dh_j_per_kg
        print(f"{r.rdg:>6} {r.phi:6.3f} " + " ".join(f"{tot[c]:14.1f}" for c in comps))

    print("\n-- B'. how each mechanism MOVES across the sweep " + "-" * 25)
    print("   lo/hi = value at the lowest/highest corrected flow; min at phi = where the")
    print("   term bottoms out. A term whose lo > hi runs BACKWARDS against flow.")
    print(
        f"{'component':>18} {'mechanism':>14} {'lo':>10} {'hi':>10} {'hi-lo':>10} "
        f"{'min':>10} {'min@phi':>8} {'hi/min-1 %':>11}"
    )
    for comp, mech in [(m.component, m.mechanism) for m in rows[0].mechanisms]:
        vals = [
            next(m.dh_j_per_kg for m in r.mechanisms if m.component == comp and m.mechanism == mech)
            for r in rows
        ]
        lo, hi = vals[0], vals[-1]
        vmin = min(vals)
        phi_min = rows[vals.index(vmin)].phi
        growth = (hi / vmin - 1.0) * 100.0 if vmin > 0 else float("nan")
        print(
            f"{comp[:18]:>18} {mech[:14]:>14} {lo:10.1f} {hi:10.1f} {hi - lo:10.1f} "
            f"{vmin:10.1f} {phi_min:8.3f} {growth:11.2f}"
        )
    for comp in _ordered_components(rows):
        vals = [
            sum(
                m.dh_j_per_kg
                for m in r.mechanisms
                if m.component == comp and m.kind == KIND_INTERNAL
            )
            for r in rows
        ]
        lo, hi, vmin = vals[0], vals[-1], min(vals)
        phi_min = rows[vals.index(vmin)].phi
        print(
            f"{comp[:18]:>18} {'= INTERNAL SUM':>14} {lo:10.1f} {hi:10.1f} {hi - lo:10.1f} "
            f"{vmin:10.1f} {phi_min:8.3f} {(hi / vmin - 1.0) * 100.0:11.2f}"
        )

    print("\n-- C. VanedDiffuser mechanism split [J/kg] " + "-" * 30)
    mechs = _ordered_mechs(rows, "VanedDiffuser")
    if mechs:
        print(f"{'RDG':>6} {'phi':>6} " + " ".join(f"{m[:13]:>13}" for m in mechs))
        for r in rows:
            d = {m.mechanism: m.dh_j_per_kg for m in r.mechanisms if m.component == "VanedDiffuser"}
            print(f"{r.rdg:>6} {r.phi:6.3f} " + " ".join(f"{d.get(m, 0.0):13.1f}" for m in mechs))

    print("\n-- D. exit FLOW angle vs TE METAL angle [deg] " + "-" * 28)
    names = [s.name for s in rows[0].stations]
    print(f"{'RDG':>6} {'phi':>6} " + " ".join(f"{n[:18]:>18}" for n in names))
    for r in rows:
        print(
            f"{r.rdg:>6} {r.phi:6.3f} "
            + " ".join(f"{s.alpha_flow_deg:9.3f}/{_f(s.metal_angle_deg, 2):>8}" for s in r.stations)
        )

    print("\n-- E'. mechanism INPUTS (Df, incidence angle, choke onset x) " + "-" * 13)
    keys = [(d.component, d.name) for d in rows[0].diagnostics]
    print(f"{'RDG':>6} {'phi':>6} " + " ".join(f"{n[:13]:>13}" for _, n in keys))
    for r in rows:
        d = {(x.component, x.name): x.value for x in r.diagnostics}
        print(f"{r.rdg:>6} {r.phi:6.3f} " + " ".join(f"{d[k]:13.4f}" for k in keys))

    print("\n-- E. choke margin mdot/mdot_choke, per candidate element " + "-" * 16)
    els = [m.element for m in rows[0].choke_margins]
    print(f"{'RDG':>6} {'phi':>6} " + " ".join(f"{e[:22]:>22}" for e in els))
    for r in rows:
        d = {m.element: m.ratio for m in r.choke_margins}
        print(
            f"{r.rdg:>6} {r.phi:6.3f} " + " ".join(f"{d.get(e, float('nan')):22.4f}" for e in els)
        )

    print("\n-- F. ledger closure (P0), and the inverted-dh residual beside it " + "-" * 8)
    print(f"{'component':>20} {'basis':>14} {'max |rel P0|':>14} {'max |rel dh|':>14}")
    for c in _ordered_components(rows, closure=True):
        ents = [e for r in rows for e in r.closure if e.component == c]
        print(
            f"{c:>20} {ents[0].basis:>14} "
            f"{max(abs(e.rel_error) for e in ents):14.3e} "
            f"{max(abs(e.rel_error_dh) for e in ents if e.rel_error_dh is not None):14.3e}"
            if any(e.rel_error_dh is not None for e in ents)
            else f"{c:>20} {ents[0].basis:>14} "
            f"{max(abs(e.rel_error) for e in ents):14.3e} {'-':>14}"
        )

    print("\n-- G. CROSS-CAMPAIGN matched pairs (plan A0.1 Step 6) " + "-" * 20)
    print(f"   rows within {MATCH_REL_TOL:.0e} relative corrected flow of each other but in")
    print("   DIFFERENT campaigns. BOTH are quoted, segmented. A residual quoted across")
    print("   an 18-month rebuild is not a residual. (The match tolerance is a stated")
    print("   selection knob, not a fitted one, and it decides nothing.)")
    pairs = matched_cross_campaign_pairs(rows)
    if not pairs:
        print("   none on this speedline.")
    else:
        print(
            f"\n{'RDG':>6} {'UFLAG':>5} {'mdot_c':>8} {'TPR70 meas':>11} {'TPR70 model':>12} "
            f"{'TPR30 meas':>11} {'TPR30 model':>12}"
        )
        for a, b in pairs:
            for r in (a, b):
                print(
                    f"{r.rdg:>6} {r.campaign:>5} {r.mdot_c_kg_s:8.4f} "
                    f"{_f(r.tpr70_measured):>11} {_f(r.tpr70_model):>12} "
                    f"{_f(r.tpr30_measured):>11} {_f(r.tpr30_model):>12}"
                )
            for ch, x, y in (
                ("TPR70 measured", a.tpr70_measured, b.tpr70_measured),
                ("TPR30 measured", a.tpr30_measured, b.tpr30_measured),
            ):
                print(
                    f"       campaign spread, {ch}: "
                    f"{abs(x - y):.4f} absolute = {100.0 * abs(x - y) / max(x, y):.2f} %"
                )
            print()

    print("\nNOTES")
    for n in rows[0].notes:
        print(f"  - {n}")
    print("\nThis driver RECORDS. It contains no threshold and no verdict (plan [2a]).")


def _f(v, nd=4):
    return "-" if v is None else f"{v:.{nd}f}"


def _ordered_components(rows, closure=False):
    seen = []
    src = rows[0].closure if closure else rows[0].mechanisms
    for e in src:
        if e.component not in seen:
            seen.append(e.component)
    return seen


def _ordered_mechs(rows, component):
    return [m.mechanism for m in rows[0].mechanisms if m.component == component]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--speed", type=float, default=0.70, help="speed fraction, e.g. 0.70")
    ap.add_argument("--config", default="vaned", help="decoder config key")
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()

    rows = ledger(args.speed, args.config)
    _print_tables(rows)
    if args.json:
        args.json.write_text(json.dumps([asdict(r) for r in rows], indent=1))
        print(f"\nwrote {args.json}")


if __name__ == "__main__":
    main()
