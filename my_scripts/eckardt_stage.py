"""Eckardt rotor O validation driver -- the DECISIVE machine.

    uv run python my_scripts/eckardt_stage.py
    uv run python my_scripts/eckardt_stage.py --sensitivity

Pre-registered in docs/centrifugal/21-prereg.md sections 9.2 and 11-12 (READ THOSE
FIRST -- they are this driver's spec, obeyed literally here) as the machine that
arbitrates H_ours: Kovář et al. (2021) *FITTED the OhLossSet to exactly this point*
(14 000 rpm, 5.31 kg/s), so a miss here cannot be blamed on Mach or loading -- it is
either this project's own wiring, or the doctrine itself.

Geometry: Kovář, P.; Tater, A.; Mačák, P.; Vampola, T. (2021), *Energies* 14(24), 8545, Table 1
("Algorithm input parameters"), p.13/22 -- cross-checked against TM-75232 (Eckardt, D. (1978),
"Investigation of the Jet-Wake Flow of a Highly-Loaded Centrifugal Compressor
Impeller," NASA TM-75232, the English translation of his 1977 RWTH Aachen
dissertation) in research/notes/07-eckardt-operating-point.md Section 5.

r1_rms == Kovář et al.'s r1_xi (the "mean" streamline) -- SAY THIS, DO NOT JUST USE IT.
------------------------------------------------------------------------------------
    r1_rms = sqrt(0.5*(r1h**2 + r1s**2)) = sqrt(0.5*(0.045**2 + 0.140**2)) = 0.10398 m

Kovář et al.'s Table 1 publishes a THIRD inducer radius, ``D1xi = 208 mm`` (r1_xi = 0.104 m),
their own "mean" streamline, at which they ALSO tabulate a blade angle (beta_e1,xi =
55.0 deg). 0.10398 m reproduces 0.104 m to four significant figures -- this is not a
coincidence to be used silently: ``turbodesign.centrifugal.solver.Stage.solve``
ALWAYS evaluates the whole inlet relative-frame closure (U1, W1, the incidence loss,
the choke loss) on ONE streamline, the RMS radius ("Streamline-consistent: the whole
relative-frame closure is evaluated on ONE streamline, the RMS radius (area-
representative for an annulus)" -- solver.py). Because Eckardt/Kovář et al.'s published
"mean" streamline coincides with this codebase's RMS streamline for this machine,
Kovář et al.'s TABULATED mean-streamline blade angle (55.0 deg) is directly the correct
``Impeller.inducer_blade_angle_deg`` -- not an interpolation, not a proxy, the
source's own number, landing on the station this code needs by construction.

Station discipline -- THE highest-risk error in this whole driver
------------------------------------------------------------------------------------
TM-75232's measured Pi_t,30 (Table 6.1) is an IMPELLER-ONLY, total-to-total pressure
ratio, station 0 -> 3, where station 3 sits at R/R2 = 1.017 -- 3.4 mm past the blade
trailing edge (TM-75232 Sec 5.5, "the most important mean flow values at the impeller
inlet and outlet (R/R2 = 1.017) were listed in Table 6.1"; research notes 07 S8.3).
Kovář et al.'s own D3 = 676 mm (r3 = 0.338 m) is Eckardt's STATION FOUR -- a fully different,
much larger radius, reached only after the whole vaneless diffuser. Scoring an
impeller-only PR against a station-4 number would be wrong by the entire diffuser
loss (Eckardt states this is roughly 2/3 of the stage's total loss). This driver
therefore builds ONLY an Impeller + a 3.4 mm VanelessSpace out to
r3 = 1.017*r2 = 0.2034 m, and stops there. No vaned diffuser, no EGV -- which is also
why Eckardt is the SHARPER experiment than HECC: the whole vaned-diffuser cascade
(Carter's m, the Cf knobs, the Df ~ 1.1 out-of-range loading loss) is OUT of the
comparison entirely.

What is scored, and what is not
------------------------------------------------------------------------------------
GATE ON PRESSURE (Pi_t,30) ONLY. TM-75232 Table 5.1 states pressures carry +-0.5-1.5%
uncertainty; velocities/angles carry +-3.5% / up to +-8 deg -- an order of magnitude
worse, and NEVER gated on here. Eckardt's tabulated eta_t,s (Table 6.1) is reported
for the record but is NOT SCORED: its Tt3 is computed from the Euler equation of
moments (Eq. 5.8), not measured (TM-75232 lines 4717-4719) -- gating a loss model on
it partly gates on an assumed work input. Table 4.1's Pi_t,05 = 2.683 at 18 000 rpm is
a 1969 Daimler-Benz DESIGN-CODE OUTPUT (research notes 07 S8.1), printed once, labelled
DESIGN INTENT, and never scored.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
import tempfile
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import numpy.typing as npt

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "my_scripts" / "outputs"
DATA = REPO / "data" / "eckardt"

sys.path.insert(0, str(REPO / "my_scripts"))
from turbodesign.centrifugal.flowpath_builder import build_flowpath, eckardt_rotor_o_lm_check  # noqa: E402

from turbodesign.centrifugal import (  # noqa: E402
    Air,
    Impeller,
    InletState,
    MeridionalPath,
    OhLossSet,
    Stage,
    WiesnerSlip,
)
from turbodesign.centrifugal.diffusion import VanelessSpace  # noqa: E402

# ============================================================ THE MACHINE (sourced)
#
# Kovář et al. (2021), Energies 14(24) 8545, Table 1 ("Algorithm input parameters"),
# p.13/22, Rotor O column -- diameters converted to radii (r = D/2).
R1H = 0.045  # D1h = 90 mm
R1S = 0.140  # D1s = 280 mm
R2 = 0.200  # D2 = 400 mm. Cross-check: TM-75232 Table 4.1, U2 = 377.0 m/s @ 18 000 rpm
#           => r2 = U2/omega = 377.0/(18000*pi/30) = 0.20000 m, exact agreement.
B2 = 0.026  # exit passage width, along x (docs/PHYSICS-RULES.md rule 4). TM-75232 Fig 4.2's
#           caption gives 26.7 mm (2.6% higher) -- an unresolved, unexplored definition
#           gap (research notes 07 S5); Kovář et al.'s value is used, unmodified.
LZ = 0.130  # impeller axial length, Kovář et al. Table 1
LM_PUBLISHED = 0.1739  # meridional CHANNEL length, LE->TE, Kovář et al. Table 1
LE_BLADE_LENGTH = 0.2048  # blade CAMBERLINE length, LE->TE, Kovář et al. Table 1
Z_BLADES = 20  # full blades, NO splitters -- TM-75232: "20 radially ending blades"
BACKSWEEP_DEG = 0.0  # RADIAL blades: TM-75232 beta_s2 = 90 deg from TANGENTIAL ==
#           0 deg from MERIDIONAL, this module's convention (Kovář et al.: beta_e2 = 0 deg)
T1_LE_THICKNESS = 0.0027  # inlet blade thickness, Kovář et al. Table 1 (t1 = 2.7 mm)
TIP_CLEARANCE = 0.0005  # Kovář et al. Table 1 (e = 0.5 mm)
INDUCER_BLADE_ANGLE_HUB_DEG = 31.7  # Kovář et al. Table 1, beta_e1,h (reported, not used)
INDUCER_BLADE_ANGLE_SHROUD_DEG = 62.6  # Kovář et al. Table 1, beta_e1,s (reported, not used)
INDUCER_BLADE_ANGLE_RMS_DEG = 55.0  # Kovář et al. Table 1, beta_e1,xi -- SEE MODULE DOCSTRING:
#           this is the RMS-streamline value because r1_rms == Kovář et al.'s r1_xi for this
#           machine, and Stage.solve's inlet closure is evaluated on r1_rms exactly.

R1_RMS = math.sqrt(0.5 * (R1H**2 + R1S**2))  # this codebase's own inlet streamline
assert abs(R1_RMS - 0.104) < 0.001, (
    f"r1_rms={R1_RMS:.5f} m should reproduce Kovář et al.'s published r1_xi=0.104 m to within "
    "1 mm -- see module docstring for why this identity is the reason "
    "INDUCER_BLADE_ANGLE_RMS_DEG=55.0 (Kovář et al.'s OWN mean-streamline number) is correct "
    "here without interpolation."
)

# TM-75232 Sec 5.5/6.1, Table 5.1 & 6.1 captions: "R/R2 = 1.017" -- 3.4 mm past the
# impeller TE. THIS, not Kovář et al.'s D3 = 676 mm (Eckardt's station 4), is Table 6.1's
# measured-Pi_t,30 station. See module docstring.
R3 = 1.017 * R2  # = 0.2034 m

# TM-75232 Table 4.1 footnote / Sec 4.4: the standard reference inlet state every speed
# in the family (including all 5 points below) is corrected/reported against.
PT0 = 101330.0  # Pa (1.0133 bar)
TT0 = 288.1  # K

HUB_CSV = DATA / "flowpath_hub_O.csv"
SHROUD_CSV = DATA / "flowpath_shroud_O.csv"

# A nominal straight upstream duct, purely a NUMERICAL device: MeridionalPath.inducer_eye
# (the argmin-hub-radius heuristic) and Impeller(x_le=...)'s own station_at_x lookup both
# need the LE to be an INTERIOR point of the sampled curve, not its exact first sample --
# HECC's real Appendix-C geometry has a genuine hub CONTRACTION into the eye, which gives
# it an interior minimum for free; this reconstruction has none (build_flowpath starts
# the turn exactly AT r1h/r1s). Physically inert: the duct holds r1h/r1s (hence the
# annulus area, Vm1, U1) constant, so its length changes nothing about the solved state --
# only x_le=0.0 (passed explicitly to Impeller below, per its own docstring's
# recommendation: "Prefer supplying it explicitly once it is known") is used.
INLET_DUCT_LEN = 0.05  # m, arbitrary and physically inert -- see comment above

# ============================================================ WHAT IS MEASURED
#
# TM-75232 Table 6.1, "CHARACTERISTIC MEAN FLOW VALUES ... FOR 5 NONSTEADY OPERATING
# POINTS MEASURED" -- full transcription, research notes 07 S8.2. Pi_t,30 (row, Eq.
# 5.41) is the scored quantity; eta_t,s (row, Eq. 5.69) is reported, NOT scored (see
# module docstring).
#
#            n [rpm]   mdot [kg/s]   Pi_t,30 (MEASURED)   eta_t,s (NOT SCORED)
MEASURED: List[Tuple[float, float, float, float]] = [
    (10000.0, 3.81, 1.529, 0.944),
    (14000.0, 6.07, 2.218, 0.962),
    (14000.0, 5.31, 2.219, 0.954),  # <-- THE DECISIVE POINT (Kovář et al. fitted OhLossSet here)
    (14000.0, 4.53, 2.209, 0.936),
    (18000.0, 7.40, 3.449, 0.949),
]
DECISIVE_INDEX = 2

# TM-75232 Table 4.1: 18 000 rpm, mdot = 7.16 kg/s -- a 1969 Daimler-Benz DESIGN-CODE
# output (ref. [4.1] therein), not a measurement (research notes 07 S8.1). Printed
# once, below, labelled -- never scored, never in the table above.
DESIGN_INTENT_PR_18K = 2.683
DESIGN_INTENT_MDOT_18K = 7.16

# Eckardt's own uncertainty statement, TM-75232 Table 5.1: pressures +-0.5-1.5%. This
# driver uses the WIDER end (1.5%) as the 2-sigma band throughout -- an uncertainty may
# WIDEN, never narrow (docs/paper/01-uncertainty.md rule; a scaled/optimistic band can
# never buy a PASS).
PRESSURE_2SIGMA_PCT = 1.5

# The pre-registered prediction, docs/centrifugal/21-prereg.md section 12 -- computed
# BY HAND, before this driver existed. Printed for direct comparison against what the
# driver actually computes; if they disagree, the DRIVER is wrong, not the prediction.
PREREG_SIGMA_WIESNER = 1.0 - math.sqrt(math.cos(0.0)) / 20.0**0.7  # = 0.87718, arithmetic fact
PREREG_SIGMA_PRIMARY_LOW = 0.90
PREREG_SIGMA_PRIMARY_HIGH = 0.91
PREREG_EULER_SHORTFALL = {10000.0: -2.74, 14000.0: -2.84, 18000.0: -3.72}  # percent


def _write_xr_csv(path: Path, xr: npt.NDArray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["x_m", "r_m"])
        w.writerows(xr.tolist())


def build_and_write_path(
    shape: float = 2.0,
    lz_refers_to: str = "hub",
    hub_csv: Path = HUB_CSV,
    shroud_csv: Path = SHROUD_CSV,
) -> Tuple[Path, Path]:
    """Reconstruct the hub/shroud flow path (flowpath_builder.build_flowpath -- Kovář et al.'s
    scalar table only tabulates D1h/D1s/D2/b2/Lz/Lm, no coordinate tables) and write it
    to the two CSVs, carried out to r3 = 0.2034 m with PARALLEL walls (b constant from
    the impeller TE to the vaneless-space measuring plane -- no pinch is published for
    Eckardt, unlike HECC's measured 0.609->0.559 in taper).

    ``MeridionalPath.from_csv`` remains the ONLY geometry entry point into
    turbodesign.centrifugal -- this function only ever produces the two CSVs it reads.
    """
    hub_xr, shroud_xr = build_flowpath(
        r1h=R1H,
        r1s=R1S,
        r2=R2,
        b2=B2,
        Lz=LZ,
        r_exit=R3,
        inlet_duct_len=INLET_DUCT_LEN,
        shape=shape,
        n_points=200,
        lz_refers_to=lz_refers_to,
    )
    _write_xr_csv(hub_csv, hub_xr)
    _write_xr_csv(shroud_csv, shroud_xr)
    return hub_csv, shroud_csv


def build_stage(hub_csv: Path, shroud_csv: Path) -> Stage:
    """Impeller + a 3.4 mm VanelessSpace out to r3 = 0.2034 m. NOTHING ELSE (module
    docstring: no vaned diffuser, no EGV -- Eckardt's measured Pi_t,30 is impeller-only).

    blockage=0.0: NO MEASURED EXIT METAL BLOCKAGE EXISTS FOR THIS MACHINE. HECC's
    0.015837 is per-machine geometry (NASA Appendix C blade-surface coordinates) and
    MUST NOT be copied here -- there is no equivalent tabulated surface for Eckardt.

    throat_area=None: NOT PUBLISHED for Eckardt. Not invented -- see
    ``report_phantom_losses`` for what this does to the choke and entrance-diffusion
    loss models.

    slip=WiesnerSlip() (frozen default), losses=OhLossSet() (frozen set), fluid=Air().
    Neither is touched, per the freeze (docs/centrifugal/21-prereg.md section 0).
    """
    path = MeridionalPath.from_csv(hub_csv, shroud_csv)
    impeller = Impeller(
        n_blades=Z_BLADES,
        n_splitters=0,
        backsweep_deg=BACKSWEEP_DEG,
        r_te=R2,
        blockage=0.0,  # see docstring -- NOT HECC's 0.015837
        x_le=0.0,  # EXPLICIT (Impeller's own docstring recommendation) -- see the
        # INLET_DUCT_LEN comment above for why the argmin-hub-radius inducer_eye()
        # heuristic is not used for this reconstructed (no genuine contraction) geometry
        tip_clearance=TIP_CLEARANCE,
        le_blade_thickness=T1_LE_THICKNESS,
        l_main_m=LM_PUBLISHED,
        l_blade_m=LE_BLADE_LENGTH,
        inducer_blade_angle_deg=INDUCER_BLADE_ANGLE_RMS_DEG,
        throat_area=None,  # NOT PUBLISHED for Eckardt -- see docstring
    )
    return Stage(
        path=path,
        impeller=impeller,
        slip=WiesnerSlip(),
        losses=OhLossSet(),
        fluid=Air(),
        components=[VanelessSpace(r3=R3, b3=B2)],  # parallel walls: b3 == b2, no pinch published
    )


def model_sigma_wiesner(stage: Stage) -> float:
    """The Wiesner sigma Stage.solve actually uses, computed independently here.

    beta2b = 0 and Z_eff = n_blades = 20 exactly (no splitters -- Impeller.Z_eff's own
    n_splitters<=0 branch), and WiesnerSlip.sigma's basic correlation depends on
    beta2b/Z ONLY (Cm2_over_U2/omega only matter for the optional r1_over_r2 limiting
    correction, which Stage.solve never requests -- it never passes r1_over_r2). So
    this is a SINGLE closed-form number, identical at every operating point --
    docs/centrifugal/21-prereg.md section 12's arithmetic fact, verified here by
    computing it exactly as the solver does, not by re-typing the prereg's number.
    """
    return WiesnerSlip().sigma(
        beta2b_deg=stage.impeller.backsweep_deg,
        Z=stage.impeller.Z_eff,
        Cm2_over_U2=0.3,  # irrelevant, see docstring -- any nonzero placeholder does
        omega=1.0,  # must be nonzero (PhysicsError guard); value is irrelevant, see docstring
    )


@dataclass
class PointResult:
    n_rpm: float
    mdot: float
    pr_measured: float
    eta_ts_measured: float
    op: object
    m_w1s: float
    measured_dT0: float
    implied_sigma_measured: float
    euler_dT0_model: float
    total_dT0_model: float


def relative_tip_mach_at(stage: Stage, op, rpm: float) -> float:
    """M_w1s -- the prereg's Mach abscissa (docs/centrifugal/21-prereg.md section 4).

    Recomputes the inducer-eye station (the same lookup Stage.solve makes internally,
    since Impeller.x_le is None here) to get the SHROUD radius, and combines it with
    the already-solved LE meridional velocity/static temperature.
    """
    le_geom = (
        stage.path.station_at_x(stage.impeller.x_le)
        if stage.impeller.x_le is not None
        else stage.path.inducer_eye()
    )
    omega = rpm * math.pi / 30.0
    U1s = omega * le_geom.r_shroud
    Vm1 = op.stations.impeller_le.Vm
    T1 = op.stations.impeller_le.T
    W1s = math.hypot(Vm1, U1s)
    a1 = stage.fluid.speed_of_sound(T1)
    return W1s / a1


def measured_dT0(pr_t30: float, eta_ts: float, fluid: Air) -> float:
    """TM-75232 Eq. (5.69) rearranged for the total-temperature rise implied by the
    MEASURED Pi_t,30 and the (Euler-derived-Tt3, NOT SCORED) eta_t,s:

        eta_t,s = Tt0*(Pi_t,30**((kappa-1)/kappa) - 1) / (Tt3 - Tt0)
        =>  dT0  = Tt0*(Pi_t,30**((kappa-1)/kappa) - 1) / eta_t,s

    research/notes/07-eckardt-operating-point.md S8.2 performs this same inversion by
    hand at all 3 speeds and finds it implies sigma ~= 0.90-0.91 -- reproduced here
    programmatically, using this module's own Air.gamma (0.39972/1.39972, not TM-75232's
    rounded kappa=1.4; the difference is negligible and unflagged further).
    """
    gamma = fluid.gamma
    return TT0 * (pr_t30 ** ((gamma - 1.0) / gamma) - 1.0) / eta_ts


def solve_all(stage: Stage) -> List[PointResult]:
    results = []
    fluid = stage.fluid
    for n_rpm, mdot, pr_meas, eta_meas in MEASURED:
        with warnings.catch_warnings(record=True):
            warnings.simplefilter("always")
            op = stage.solve(mdot=mdot, rpm=n_rpm, inlet=InletState(P0=PT0, T0=TT0))
        m_w1s = relative_tip_mach_at(stage, op, n_rpm)
        dT0_meas = measured_dT0(pr_meas, eta_meas, fluid)
        sigma_implied = fluid.cp * dT0_meas / op.stations.impeller_te.U**2
        # beta2b = 0 exactly => Vt2 = sigma*U2 exactly (no Cm2*tan term) => the EULER
        # (no-parasitic) work factor IS sigma, exactly, and the Euler dT0 is sigma*U2^2/cp.
        U2 = op.stations.impeller_te.U
        euler_dT0 = model_sigma_wiesner(stage) * U2 * U2 / fluid.cp
        total_dT0 = op.psi * U2 * U2 / fluid.cp  # op.psi already includes the parasitic bump
        results.append(
            PointResult(
                n_rpm=n_rpm,
                mdot=mdot,
                pr_measured=pr_meas,
                eta_ts_measured=eta_meas,
                op=op,
                m_w1s=m_w1s,
                measured_dT0=dT0_meas,
                implied_sigma_measured=sigma_implied,
                euler_dT0_model=euler_dT0,
                total_dT0_model=total_dT0,
            )
        )
    return results


# Loss models proven, BY READING THE SOURCE (turbodesign/centrifugal/losses.py), to be
# STRUCTURALLY zero whenever Impeller.throat_area is None -- not merely zero at the
# operating points this driver happens to test:
#
#   ImpellerEntranceDiffusionAungier.delta_h calls throat_relative_velocity(state),
#   whose OWN docstring states its "FALLBACK: when state.A_th is None, returns W1xi".
#   delta_h then does `if W1xi <= Wth: return 0.0` -- with Wth := W1xi exactly, that
#   guard is trivially true FOR EVERY OPERATING POINT, by construction. Provably a
#   phantom, not merely observed to be one.
STRUCTURALLY_ZERO_WHEN_NO_THROAT = frozenset({"ImpellerEntranceDiffusionAungier"})
# ImpellerChokeAungier is DIFFERENT: with A_th=None it falls back to A_th := A1, the
# LE annulus area RECOVERED FROM CONTINUITY (state.mdot/(state.rho1*state.Vm1)) -- a
# real, operating-point-dependent number, not a fixed stand-in. Its onset variable `x`
# genuinely depends on mdot/rpm through A1, T01, etc., so whether it is zero is an
# EMPIRICAL fact at each point tested, not a structural guarantee -- it could turn
# positive (fire) at a high enough mass flow. Reported as such below, not conflated
# with the entrance-diffusion case.


def report_phantom_losses(results: List[PointResult]) -> str:
    """Which loss models return EXACTLY 0.0 with throat_area=None -- distinguishing
    PROVEN-STRUCTURAL (see STRUCTURALLY_ZERO_WHEN_NO_THROAT above, established by
    reading turbodesign/centrifugal/losses.py, not by observing these 5 points) from
    MERELY-OBSERVED-ZERO-HERE (computed genuinely from A1, could fire elsewhere).

    A loss that cannot fire is a PHANTOM (this project has shipped eight of them) --
    reported loudly here, not left to pass silently.
    """
    all_names: set = set()
    per_point: List[Dict[str, float]] = []
    for r in results:
        d = dict(r.op.losses.internal)
        d.update(r.op.losses.parasitic)
        per_point.append(d)
        all_names |= set(d)

    lines = [
        "LOSS MODELS RETURNING EXACTLY 0.0 (throat_area=None -- not invented here):",
        "",
    ]
    for name in sorted(all_names):
        vals = [d.get(name) for d in per_point]
        n_zero = sum(1 for v in vals if v == 0.0)
        if n_zero == len(vals) and name in STRUCTURALLY_ZERO_WHEN_NO_THROAT:
            lines.append(
                f"  {name:32s}: EXACTLY 0.0 at ALL {len(vals)} points -- PROVEN STRUCTURAL "
                "PHANTOM (throat_area=None forces this to 0.0 by construction, verified by "
                "reading the source, not merely observed at these 5 points)"
            )
        elif n_zero == len(vals):
            lines.append(
                f"  {name:32s}: EXACTLY 0.0 at ALL {len(vals)} points tested -- but this is "
                "an EMPIRICAL fact of the A_th:=A1 fallback (a real, mdot-dependent number), "
                "NOT a structural guarantee. It could fire at a mass flow closer to the "
                "inducer's own choke."
            )
        elif n_zero > 0:
            lines.append(
                f"  {name:32s}: EXACTLY 0.0 at {n_zero}/{len(vals)} points "
                "(operating-point dependent, NOT structurally inert)"
            )
    return "\n".join(lines)


def build_report(results: List[PointResult], stage: Stage) -> str:
    sigma_model = model_sigma_wiesner(stage)
    lines: List[str] = []
    lines.append("ECKARDT ROTOR O -- model vs TM-75232 Table 6.1 MEASURED Pi_t,30")
    lines.append("=" * 100)
    lines.append("")
    lines.append(
        "Impeller + 3.4 mm VanelessSpace to r3 = 1.017*r2 = 0.2034 m ONLY (TM-75232's own "
        "station 3). No vaned diffuser, no EGV."
    )
    lines.append(
        "GATE ON PRESSURE (TM-75232 Table 5.1: +-0.5-1.5%, WIDER end used as the 2-sigma "
        "band -- an uncertainty may WIDEN, never narrow). eta_t,s is reported, NOT scored "
        "(its Tt3 is Euler-derived, not measured)."
    )
    lines.append(
        f"DESIGN INTENT (Daimler-Benz 1969) -- NOT A VALIDATION TARGET: TM-75232 Table 4.1, "
        f"18 000 rpm, mdot={DESIGN_INTENT_MDOT_18K} kg/s, Pi_t,05={DESIGN_INTENT_PR_18K} "
        "(stage, 0->5, a 1969 design-code output, 8 years before the machine was measured)."
    )
    lines.append("")

    header = (
        f"{'n[rpm]':>8}{'mdot':>7}{'PR_model':>10}{'PR_meas':>9}{'err%':>8}{'k=err/2sig':>11}"
        f"{'psi':>8}{'sigma':>8}{'eta_poly':>10}{'eta_ts(meas)':>13}{'M_w1s':>8}"
    )
    lines.append(header)
    lines.append("-" * len(header))
    for r in results:
        op = r.op
        pr_model = op.stage_PR
        err_pct = 100.0 * (pr_model / r.pr_measured - 1.0)
        k = abs(err_pct) / PRESSURE_2SIGMA_PCT
        decisive = "  <-- DECISIVE" if (r.n_rpm, r.mdot) == (14000.0, 5.31) else ""
        lines.append(
            f"{r.n_rpm:8.0f}{r.mdot:7.2f}{pr_model:10.4f}{r.pr_measured:9.3f}{err_pct:+8.2f}"
            f"{k:11.2f}{op.psi:8.4f}{sigma_model:8.5f}{op.stage_eta_poly_realgas:10.4f}"
            f"{r.eta_ts_measured:13.3f}{r.m_w1s:8.3f}{decisive}"
        )
    lines.append("")
    lines.append(
        "err% = 100*(PR_model/PR_measured - 1); k = |err%| / 1.5 (the WIDER pressure band). "
        "k<=1: inside the instrument. k>1: falsified at that k (docs/centrifugal/21-prereg.md "
        "section 4)."
    )
    lines.append("")

    # ------------------------------------------------------------ the pre-registered prediction
    lines.append("PRE-REGISTERED PREDICTION (docs/centrifugal/21-prereg.md section 12)")
    lines.append("-" * 100)
    lines.append(
        f"  sigma_Wiesner(Z=20, beta2b=0) = 1 - sqrt(cos 0)/20^0.7 = {PREREG_SIGMA_WIESNER:.5f} "
        "-- an ARITHMETIC FACT, not a fit."
    )
    lines.append(f"  model sigma (computed here, independently)    = {sigma_model:.5f}")
    agree = "AGREE" if abs(sigma_model - PREREG_SIGMA_WIESNER) < 1e-4 else "DISAGREE -- DRIVER BUG"
    lines.append(f"  -> {agree}")
    lines.append(
        f"  primary-source sigma (derived from Table 6.1, research notes 07 S8.2) ~= "
        f"{PREREG_SIGMA_PRIMARY_LOW:.2f}-{PREREG_SIGMA_PRIMARY_HIGH:.2f} "
        f"=> Wiesner UNDER-predicts by ~2.5%."
    )
    lines.append("")
    lines.append("  Euler dT0 shortfall (Euler-only model dT0 vs measured-implied dT0), by speed:")
    dT0header = (
        f"    {'n[rpm]':>8}{'mdot':>7}{'measured dT0[K]':>17}{'model Euler dT0[K]':>20}"
        f"{'shortfall%':>12}{'prereg shortfall%':>19}"
    )
    lines.append(dT0header)
    for r in results:
        shortfall = 100.0 * (r.euler_dT0_model / r.measured_dT0 - 1.0)
        prereg_val = PREREG_EULER_SHORTFALL.get(r.n_rpm)
        prereg_str = f"{prereg_val:+.2f}" if prereg_val is not None else "n/a"
        lines.append(
            f"    {r.n_rpm:8.0f}{r.mdot:7.2f}{r.measured_dT0:17.2f}{r.euler_dT0_model:20.2f}"
            f"{shortfall:+12.2f}{prereg_str:>19}"
        )
    lines.append("")
    lines.append(
        "  implied primary-source sigma per point (measured_dT0*cp/U2^2, since beta2b=0 "
        "makes psi==sigma exactly):"
    )
    for r in results:
        lines.append(
            f"    n={r.n_rpm:.0f} rpm, mdot={r.mdot:.2f} kg/s: sigma_implied = "
            f"{r.implied_sigma_measured:.4f}"
        )
    lines.append("")

    lines.append("  Does the PARASITIC budget make up the Euler shortfall?")
    hdr2 = (
        f"    {'n[rpm]':>8}{'mdot':>7}{'Euler dT0[K]':>13}{'parasitic dT0[K]':>18}"
        f"{'model total dT0[K]':>20}{'measured dT0[K]':>17}{'residual%':>11}"
    )
    lines.append(hdr2)
    for r in results:
        parasitic_dT0 = r.total_dT0_model - r.euler_dT0_model
        residual = 100.0 * (r.total_dT0_model / r.measured_dT0 - 1.0)
        lines.append(
            f"    {r.n_rpm:8.0f}{r.mdot:7.2f}{r.euler_dT0_model:13.2f}{parasitic_dT0:18.2f}"
            f"{r.total_dT0_model:20.2f}{r.measured_dT0:17.2f}{residual:+11.2f}"
        )
    psi_low = all(r.total_dT0_model < r.measured_dT0 for r in results)
    lines.append(
        f"  -> model psi lands {'LOW' if psi_low else 'NOT uniformly low'} relative to the "
        "measured-implied dT0 at every point tested."
        if psi_low
        else "  -> model psi does NOT land low at every point -- see the residual% column above."
    )
    lines.append("")

    # ------------------------------------------------------------ direction check (H_bias vs H_doctrine)
    signs = [1 if (r.op.stage_PR / r.pr_measured - 1.0) > 0 else -1 for r in results]
    same_sign = len(set(signs)) == 1
    pct_errs = [100.0 * (r.op.stage_PR / r.pr_measured - 1.0) for r in results]
    spread = max(pct_errs) - min(pct_errs)
    lines.append("DIRECTION CHECK (docs/centrifugal/21-prereg.md section 12, point 3)")
    lines.append("-" * 100)
    lines.append(f"  signed PR errors [%]: {['%+.2f' % p for p in pct_errs]}")
    lines.append(f"  all same sign: {same_sign};  spread (max-min): {spread:.2f} percentage points")
    lines.append(
        "  HECC's error is +5.79% (model HIGH). If Eckardt comes out LOW here, the errors do "
        "NOT share a sign across machines -- H_doctrine (docs/centrifugal/21-prereg.md section "
        "4). If Eckardt also comes out comparably HIGH, H_bias survives and H_Mach is damaged."
    )
    lines.append("")

    # ------------------------------------------------------------ loss budget, decisive point
    dec = results[DECISIVE_INDEX]
    lines.append(
        f"LOSS BUDGET AT THE DECISIVE POINT (n={dec.n_rpm:.0f} rpm, mdot={dec.mdot:.2f} kg/s), J/kg"
    )
    lines.append("-" * 100)
    lines.append("  INTERNAL (destroy P02, add no work):")
    for name, val in sorted(dec.op.losses.internal.items()):
        lines.append(f"    {name:32s}{val:12.3f}")
    lines.append(f"    {'TOTAL internal':32s}{dec.op.losses.internal_total:12.3f}")
    lines.append("  PARASITIC (add work, add no pressure):")
    for name, val in sorted(dec.op.losses.parasitic.items()):
        lines.append(f"    {name:32s}{val:12.3f}")
    lines.append(f"    {'TOTAL parasitic':32s}{dec.op.losses.parasitic_total:12.3f}")
    lines.append("")
    alpha2_deg = math.degrees(
        math.atan2(dec.op.stations.impeller_te.Vt, dec.op.stations.impeller_te.Vm)
    )
    lines.append(
        f"  exit absolute flow angle alpha2 (impeller TE, station 2) = {alpha2_deg:.2f} deg"
    )
    lines.append("")

    lines.append(report_phantom_losses(results))
    lines.append("")

    return "\n".join(lines)


def sensitivity_gate() -> str:
    """The MANDATORY sensitivity gate (docs/centrifugal/21-prereg.md section 6): perturb
    the flowpath reconstruction's degrees of freedom at the DECISIVE point and check
    whether the reconstruction alone moves model Pi_t,30 by an amount comparable to the
    pre-registered decision thresholds (bias: 2.0 percentage points; slope: 3.0
    percentage points, section 4). THIS GATE CAN FAIL, and failing it is a valid,
    reportable outcome -- not a bug to be tuned away.
    """
    lm_check = eckardt_rotor_o_lm_check(shape=2.0)
    shape_matching_lm = lm_check["shape_matching_published_Lm"]

    shapes = sorted({1.6, round(shape_matching_lm, 4), 2.0, 2.5, 3.0})
    lz_refers_tos = ["hub", "shroud"]
    n_rpm, mdot, pr_meas, _eta_meas = MEASURED[DECISIVE_INDEX]

    lines = ["SENSITIVITY GATE (decisive point: 14 000 rpm, 5.31 kg/s)", "-" * 100]
    lines.append(
        f"  shape matching Kovář et al.'s published Lm=0.1739m (flowpath_builder."
        f"eckardt_rotor_o_lm_check): {shape_matching_lm:.4f}"
    )
    lines.append(f"  shapes swept: {shapes}")
    lines.append(f"  lz_refers_to swept: {lz_refers_tos}")
    lines.append("")

    rows: List[Tuple[float, str, float]] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for shape in shapes:
            for lz_ref in lz_refers_tos:
                hub_csv = tmp / f"hub_{shape}_{lz_ref}.csv"
                shroud_csv = tmp / f"shroud_{shape}_{lz_ref}.csv"
                build_and_write_path(
                    shape=shape, lz_refers_to=lz_ref, hub_csv=hub_csv, shroud_csv=shroud_csv
                )
                stage = build_stage(hub_csv, shroud_csv)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    op = stage.solve(mdot=mdot, rpm=n_rpm, inlet=InletState(P0=PT0, T0=TT0))
                rows.append((shape, lz_ref, op.stage_PR))

    hdr = f"    {'shape':>10}{'lz_refers_to':>15}{'model PR':>12}"
    lines.append(hdr)
    for shape, lz_ref, pr in rows:
        lines.append(f"    {shape:10.4f}{lz_ref:>15}{pr:12.4f}")

    prs = [r[2] for r in rows]
    pr_min, pr_max, pr_mean = min(prs), max(prs), sum(prs) / len(prs)
    spread_pct = 100.0 * (pr_max - pr_min) / pr_mean
    bias_threshold = 2.0
    slope_threshold = 3.0
    gate = "PASS" if spread_pct < bias_threshold else "FAIL"

    lines.append("")
    lines.append(f"  PR range across reconstruction DOF: [{pr_min:.4f}, {pr_max:.4f}]")
    lines.append(
        f"  spread as a PERCENTAGE OF THE RATIO: 100*(max-min)/mean = {spread_pct:.3f} "
        "percentage points"
    )
    lines.append(
        f"  pre-registered thresholds (section 4): BIAS spread <= {bias_threshold:.1f} pp, "
        f"SLOPE >= {slope_threshold:.1f} pp"
    )
    if gate == "FAIL":
        lines.append(
            f"SENSITIVITY GATE: FAIL -- measured spread {spread_pct:.3f} pp >= threshold "
            f"{bias_threshold:.1f} pp. THE RECONSTRUCTION ALONE MOVES Pi_t,30 BY A COMPARABLE "
            "AMOUNT TO THE DECISION THRESHOLD, SO THE GEOMETRY CANNOT SUPPORT THE CONCLUSION."
        )
    else:
        lines.append(
            f"SENSITIVITY GATE: PASS -- measured spread {spread_pct:.3f} pp < threshold "
            f"{bias_threshold:.1f} pp. The reconstruction's free parameters do not move "
            "Pi_t,30 by an amount comparable to the decision threshold."
        )
    if spread_pct == 0.0:
        lines.append(
            "  WHY EXACTLY ZERO, not just small -- checked, not assumed: Stage.solve never "
            "reads the reconstructed CURVE'S shape for anything this model's PR depends on. "
            "The LE station (x_le=0.0) always lands EXACTLY on (r1h, r1s) -- the superellipse "
            "turn's t=0 endpoint is (x_le, r_LE) for any shape, by the closed form's own "
            "derivation (flowpath_builder module docstring). The TE station's b comes from "
            "hypot(x_te_hub - x_te_shroud, r2 - r2) = |x_te_hub - x_te_shroud|, which by "
            "build_flowpath's sign convention is EXACTLY b2 regardless of shape or "
            "lz_refers_to. And VanelessSpace(r3=..., b3=...) takes its own r3/b3 as explicit "
            "scalars, never consulting the curve at all. The loss models' camberline lengths "
            "are ALSO explicit Impeller fields (l_main_m, l_blade_m), not integrated from the "
            "curve. So for THIS model (impeller + a scalar-parameterised vaneless space, no "
            "vaned diffuser reading intermediate geometry), the reconstruction's free "
            "parameters are, correctly, inert -- not evidence the gate wasn't run hard enough."
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sensitivity",
        action="store_true",
        help="also run the mandatory sensitivity gate at the decisive point",
    )
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    build_and_write_path(shape=2.0, lz_refers_to="hub")  # the canonical, default reconstruction
    stage = build_stage(HUB_CSV, SHROUD_CSV)
    results = solve_all(stage)

    report = build_report(results, stage)
    print(report)

    full_text = report
    if args.sensitivity:
        sens = sensitivity_gate()
        print(sens)
        full_text = report + "\n" + sens + "\n"

    (OUT / "eckardt_O_summary.txt").write_text(full_text + "\n")
    print(f"\nwrote {(OUT / 'eckardt_O_summary.txt').relative_to(REPO)}")
    print(f"wrote {HUB_CSV.relative_to(REPO)}")
    print(f"wrote {SHROUD_CSV.relative_to(REPO)}")


if __name__ == "__main__":
    main()
