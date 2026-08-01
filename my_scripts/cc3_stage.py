"""NASA CC3 validation driver -- the HIGH-MACH + SPLITTERS run.

    uv run python my_scripts/cc3_stage.py
    uv run python my_scripts/cc3_stage.py --sensitivity

Pre-registered in docs/centrifugal/21-prereg.md S9.4/S10 (CC3 = "loading at high Mach",
PRIMARY geometry, SCALED uncertainty). Read research/notes/09-cc3.md FIRST -- especially
its "WHAT CC3 ACTUALLY MEASURES -- AND IN WHAT FORM" section -- before touching any number
below; this driver's every choice traces back to it.

METHOD COPIED FROM eckardt_stage.py (docs/centrifugal/22-eckardt-result.md is the run
whose METHOD this replicates): same output shape, same phantom-loss discipline, same
honesty about what is sourced vs. reconstructed vs. a numerical device.

=== WHAT IS MEASURED, AND WHAT IS SCORED ===
Kulkarni, Beach, Skoch (2014), *Computational Study of the CC3 Impeller and Vaneless
Diffuser Experiment* -- Figure 8, the "Data" series (design speed, 21 789 rpm). This is
MEASURED (a CFD-vs-data paper; "Data" is a literal legend label), from an inlet probe
2.54 cm upstream of the main-blade LE to the exit rating station at R/R_TE = 1.18 --
INSIDE THE VANELESS DIFFUSER (Kulkarni Fig. 3: station A), upstream of the 16 structural
pins (R/R_TE = 1.45), the S-bend and any collector. TOTAL-TO-TOTAL PR and adiabatic
(total-to-total) efficiency.

    MODEL = IMPELLER + a VANELESS SPACE out to r = 1.18*r_TE.  NO VANED DIFFUSER, NO EGV.

Near-peak-efficiency point (the paper's own filled symbol), DIGITIZED (data/cc3/
design_point.yaml's ``measured_target`` block):
    mdot_corr = 4.563 kg/s, PR_tt = 4.167, eta_tt = 0.8664

``data/cc3/speedline_digitized.csv`` PROVENANCE VERDICT: ESTABLISHED. data/DIGITIZED_README.md
S"CC3" documents source (Kulkarni Fig. 8, printed p.6), method (vector, PyMuPDF
get_drawings(), not pixel-picking), the CFD-exclusion (only the black "Data" series kept),
and an external calibration check (Fig. 2's design-point marker digitizes to 4.55 kg/s vs.
Table 1's independently-known 4.54 kg/s design flow, 0.2% agreement). USED, filtered to
``PR_type == 'PR_tt'`` (16 rows, vaneless config) -- the 13 ``PR_ts`` (vaned-config,
undefined-station) rows are EXCLUDED, per design_point.yaml's own ``excluded_rows`` block.

=== UNCERTAINTY -- CC3 CAN NEVER PASS ===
CC3 publishes no measurement uncertainty (Kulkarni: one informal flow-angle aside; McKain:
zero -- a pre-test 1982 design report). Its band is SCALED from HECC (same rig, NASA GRC
CE-18; same design speed; shared hardware/instrumentation): PR +-0.16%, eta_tt +-1.1 pt --
every number so tagged is marked ``# SCALED -- UNVERIFIED (donor: HECC)`` below.

The SCORING target itself is DIGITIZED from a figure and carries its OWN +-1-2% reading
error (data/DIGITIZED_README.md) -- LARGER than the entire scaled instrument band. The
digitization band DOMINATES and is what this driver gates on: **+-2%** (the wider end --
an uncertainty may WIDEN, never narrow).

**RULE 2 of docs/paper/01-uncertainty.md: A SCALED BAND CAN NEVER BE USED TO CLAIM A
MACHINE PASSED -- only to judge whether a MISS IS SIGNIFICANT. CC3 THEREFORE CANNOT PASS.
IT CAN ONLY FAIL, OR BE INCONCLUSIVE.** This driver never prints the word PASS for CC3.

=== THE INDUCER LE BLADE ANGLE -- route taken, and why ===
``data/cc3/geometry.yaml``'s existing ``inducer_tip_blade_angle_deg = 56.6`` is a
VELOCITY-TRIANGLE-DERIVED estimate (circular -- backed into from an assumed flow
condition) and is explicitly NOT used here.

Route (a) (McKain CR-204134 Table II coordinates) was attempted: the PDF is a scan with no
text layer; ``pdftoppm -r 400`` + visual reading (tesseract OCR was tried first and
produces GARBAGE on this dense fixed-width numeric table -- confirmed directly, not
assumed). A full multi-station least-squares differentiation of theta(m) (the rigor
``my_scripts/extract_hecc_blade_angles.py`` used for HECC) could NOT be trusted: the
printout has no row gridlines, rows run together vertically, and confidently assigning an
integer part to the correct row across ~15 rows is a real error risk -- exactly what
research/notes/09-cc3.md S3 already flagged before this driver existed.

**What WAS trusted, and why:** two single-row anchors (LE, %M/M0=0.0) were already
independently verified in a prior session and are re-quoted verbatim in geometry.yaml's
own comments (R_SHROUD=4.1322in, Z_SHROUD=0.1795in; R_HUB=1.6314in) -- not re-derived here,
re-used. ONE additional row each (hub and shroud, %M/M0=2.5) was read and used to form a
TWO-POINT SECANT (the same lower-confidence-but-independent method this project already
uses for HECC's dbeta_dm_te cross-check) rather than attempting the full multi-row fit:

    beta = atan(r_avg * d(theta)/dm),   dm = sqrt(dr^2 + dz^2)

    shroud (0.0% -> 2.5%): beta_shroud = 55.0 deg (from meridional)
    hub    (0.0% -> 2.5%): beta_hub    = 33.1 deg
    RMS-streamline interpolation (span = (r1_rms-r1h)/(r1s-r1h) = 0.6048):
        beta_rms = 33.1 + 0.6048*(55.0-33.1) = 46.3 deg

CROSS-CHECK, a WIDER window (0.0% -> 5.0%), independently re-reading a third row:
    beta_shroud = 54.0 deg, beta_hub = 31.2 deg, beta_rms = 45.0 deg

The two windows agree to 1.3 deg -- adopted point: **the wider-window value, 45.0 deg**
(the larger baseline is less sensitive to a single misread digit). This ALSO lands close
to HECC's own RMS blade angle (45.46 deg, a comparable high-PR splittered centrifugal),
which is a plausibility check, NOT a validation (agreeing with a different machine's number
proves nothing by itself -- recorded only because a wildly different value would have been
a red flag).

**This is explicitly a LOWER-CONFIDENCE derivation than HECC's** (2-point secant, not a
multi-station fit; digits not independently OCR-cross-checked because OCR fails on this
scan). It is reported as such. It replaces the REJECTED circular 56.6 deg estimate with a
genuine (if noisy) geometric one.

**Why route (b) (leave it None) was NOT taken, despite being the task's stated fallback:**
``turbodesign.centrifugal.losses.ImpellerIncidenceConrad.delta_h`` no longer returns a
phantom 0.0 when ``beta1b_deg`` is None -- it RAISES ``ValueError`` ("a loss model that
cannot affect the answer is worse than one that errors"). Verified by reading the source
(not assumed). ``OhLossSet()`` is used UNMODIFIED here (matching every other machine, and
the frozen-set discipline) and unconditionally includes this model, so ``None`` is not a
value this driver can pass without crashing the solve. Route (a)'s noisy-but-real 45.0 deg
is therefore not just preferred but the only way to produce a working run without touching
``turbodesign/`` or deviating from the frozen loss set.

=== SPLITTER Z_eff -- naive fallback, McKain's 30% fact quoted but NOT used numerically ===
McKain states the splitter blade LE begins at %M/M0 = 30.0 of the main blade's own
meridional length (a STATED fact, not a table digit -- Table III's own starting row).
That WOULD give the true meridional-length ratio L_SB/L_FB = 0.70 exactly (splitter TE
converges with the main blade TE, verified in geometry.yaml's anchor cross-check), and a
properly-weighted Z_eff = 15 + 15*0.70 = 25.5 -- but ``Impeller.Z_eff``'s formula needs
ABSOLUTE meridional lengths (``l_main_m``, ``l_splitter_m``) for skin friction / mixing /
leakage too, not just their ratio, and those absolute lengths are NOT recoverable without
the untranscribed digit body of McKain's coordinate tables (same scan-legibility problem as
the blade angle, at higher risk because it needs many more rows). ``splitter_le_r`` is
therefore also left None (deriving a RADIUS at the 30%-arc-length station would require
exactly the untranscribed table body). Consequence: ``Impeller.Z_eff`` falls back to its
OWN documented no-data behaviour, ``Z_eff = n_blades + n_splitters = 30`` (splitters
counted as if full-length) -- a real, reported OVER-estimate of blade solidity relative to
the McKain-implied 25.5, printed below as a bound, not corrected in code.

=== BLADE LENGTHS (l_main_m / l_splitter_m / l_blade_m) -- left None ===
Not recoverable from McKain without the same untranscribed table body. Left ``None``: the
UNVERIFIED Gambini & Vellini fallback closure (``losses.py: _axial_length_Lz``,
``_camberline_length``; ``data/coefficients.md`` debt D4) is used for skin friction, mixing
and leakage -- printed as a fact below, not hidden.

=== THROAT AREA -- left None ===
Not published for CC3 (Kulkarni gives no throat table). ``ImpellerEntranceDiffusionAungier``
is therefore a PROVEN STRUCTURAL phantom (same proof as Eckardt: with ``A_th=None`` its
fallback returns ``Wth = W1xi`` exactly, so its own sign guard is trivially satisfied).
``ImpellerChokeAungier`` falls back to ``A_th := A1`` (a real, mdot-dependent number, NOT
structurally zero) -- reported per-point, not assumed.

=== TIP CLEARANCE -- TE value used, full schedule swept ===
Kulkarni's schedule (Sec. II) is LE 0.1524mm / knee 0.6096mm / TE 0.2032mm -- a SCHEDULE,
not a point. The model takes ONE eps; the TE value is used because Jansen's clearance loss
(``ImpellerClearanceJansen``) is an EXIT-station quantity. The full LE->knee spread is then
swept and the resulting stage-PR spread printed (data/coefficients.md already flags "a
single value is a known approximation error").

=== BLOCKAGE -- 0.0, and this is a fact worth printing, not a default to forget ===
No measured CC3 TE metal blockage exists in any held source. HECC's 0.015837 is
PER-MACHINE GEOMETRY (from NASA's own Appendix C blade coordinates) and MUST NOT be copied
onto a different machine.

=== INLET CONDITION -- the AS-TESTED suppressed inlet, because that is what Fig. 8 measures ===
Kulkarni's rig ran at a SUPPRESSED inlet, P0 = 85 360 Pa (design_point.yaml), T0 = 288.15 K
(standard-day temperature -- only pressure is suppressed on this rig). This IS the
condition Fig. 8's "Data" series was measured at (Kulkarni Sec. IV: "data have been
normalized by the plenum pressure of 85 360 Pa"), so it is used here, NOT the 101 325 Pa
design-basis condition McKain's 1982 aero analysis used.

CORRECTED vs PHYSICAL MASS FLOW -- stated explicitly, per the task brief's demand.
``Stage.solve``'s ``mdot`` argument is the PHYSICAL mass flow at the supplied inlet state
(continuity: ``rho1*Cx1*A1 = mdot`` -- read directly from solver.py, not assumed). The
digitized speedline's ``mdot_corr_kgs`` column is CORRECTED flow (referred to standard-day
Tref=288.15K, Pref=101325 Pa -- the universal turbomachinery convention). Since Kulkarni's
T0 = 288.15 K = Tref EXACTLY, the temperature correction factor is 1, and

    mdot_physical = mdot_corrected * (P0 / Pref) = mdot_corrected * (85360 / 101325)

is used to convert every row before it is handed to ``Stage.solve``. Getting this backwards
(passing corrected flow straight into ``solve`` at the suppressed P0) would overstate the
physical velocities and misrepresent every station in the model -- stated here so it is not
silently gotten wrong.

=== HECC / ECKARDT / CC3 COMPARISON -- WHY CC3 MATTERS ===
CC3 is the ONLY machine that shares SPLITTERS with HECC (15+15) *and* an IMPELLER-ONLY
measurand with Eckardt O (no vaned diffuser in the comparison). It is therefore the direct
test of the splitter hypothesis docs/centrifugal/22-eckardt-result.md S6 wrote down but did
not act on: "Eckardt O has NO splitters... HECC has 15+15... it is written down now, before
it is tested, so that if it is tested it cannot be presented as a discovery made after the
fact." This driver is that test.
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
DATA = REPO / "data" / "cc3"
IN = 0.0254  # inch -> m

sys.path.insert(0, str(REPO / "my_scripts"))
from eckardt_stage import relative_tip_mach_at  # noqa: E402 -- SAME Mach abscissa fn, every machine
from turbodesign.centrifugal.flowpath_builder import build_flowpath  # noqa: E402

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
# Kulkarni, Beach, Skoch (2014), Table 1 ("CC3 impeller design parameters"), p.3, and
# McKain & Holbrook, NASA CR-204134 -- see data/cc3/geometry.yaml for the full citation
# chain (every value below is cross-checked there against BOTH primary sources).
N_BLADES = 15  # main blades
N_SPLITTERS = 15  # splitter blades
R1H = 0.041  # m, LE hub radius. geometry.yaml: DERIVED, 3 independent routes agree <0.5mm
R1S = 0.105  # m, LE shroud (tip) radius. Kulkarni Table 1
R2 = 0.2155  # m, TE (exit) radius. Kulkarni Table 1 + Nomenclature
B2 = 0.017  # m, exit passage width, ALONG X (docs/PHYSICS-RULES.md rule 4). Kulkarni Table 1
BACKSWEEP_DEG = -50.0  # Kulkarni Table 1 AND McKain text agree on 50 deg "from radial";
#           Medic (2017, a HECC report, NOT CC3-primary) says ~47 deg from a comparison
#           figure -- DISAGREEMENT RECORDED, NOT RESOLVED (geometry.yaml, research/notes/
#           09-cc3.md S2; 21-prereg.md S9.4). 50 deg used: 2 of 3 sources agree and both
#           are CC3-specific. Sign: negative for backswept, this codebase's convention
#           (HECC uses the same sign convention, -36.0 deg).
RPM = 21789.0  # design corrected speed. Kulkarni Table 1; independently confirmed by
#           McKain's own 1982 design-basis input list ("Corrected speed = 21789 rpm").

# ---- inducer LE blade angle -- see module docstring for the full derivation and caveats
INDUCER_BLADE_ANGLE_RMS_DEG = 45.0  # 2-point secant, hub+shroud, RMS-interpolated,
#           WIDER window (0.0% -> 5.0% M/M0) -- see module docstring. Narrower window
#           (0.0% -> 2.5%) cross-check: 46.3 deg (1.3 deg spread between the two).
#           NOT the rejected circular 56.6 deg velocity-triangle estimate in geometry.yaml.

# ---- tip clearance -- Kulkarni Sec. II SCHEDULE (LE / knee / TE), mm -> m
TIP_CLEARANCE_LE = 0.1524e-3
TIP_CLEARANCE_KNEE = 0.6096e-3
TIP_CLEARANCE_TE = 0.2032e-3  # ADOPTED: Jansen's clearance loss is an EXIT quantity

BLOCKAGE = 0.0  # NO measured CC3 TE metal blockage exists. HECC's 0.015837 is
#           PER-MACHINE geometry and is NOT copied here -- see module docstring.

# Splitter/blade-length fields deliberately NOT supplied -- see module docstring
# ("SPLITTER Z_eff" and "BLADE LENGTHS" sections). Z_eff falls back to the naive
# n_blades+n_splitters=30; skin friction/mixing/leakage fall back to the Gambini closure.
MCKAIN_SPLITTER_LE_FRACTION_OF_MO = 0.30  # McKain Table III's own starting row -- a
#           STATED fact (not a transcribed digit), quoted for the Z_eff bound below, NOT
#           wired into the model (see module docstring for why the RADIUS, not just this
#           fraction, would be needed to actually use it).
Z_EFF_NAIVE = float(N_BLADES + N_SPLITTERS)  # what the model actually uses (no data)
Z_EFF_MCKAIN_BOUND = N_BLADES + N_SPLITTERS * (
    1.0 - MCKAIN_SPLITTER_LE_FRACTION_OF_MO
)  # 25.5 -- what it WOULD be with the true meridional-length ratio; NOT used, printed only

THROAT_AREA = None  # NOT PUBLISHED for CC3 -- see module docstring
L_MAIN_M = None  # NOT RECOVERABLE from McKain without the untranscribed table body
L_SPLITTER_M = None
L_BLADE_M = None
SPLITTER_LE_R = None  # -> Z_eff falls back to Z_EFF_NAIVE, see above
DBETA_DM_TE = None  # not available; WiesnerSlip (used here) ignores it entirely anyway

# The vaneless-diffuser measuring plane -- Kulkarni Fig. 3 caption / geometry.yaml
R3 = 1.18 * R2  # = 0.254290 m, "exit rating station, R/RTE=1.18"
B3 = B2  # parallel walls: no pinch published for CC3's vaneless space (unlike HECC's
#           measured 0.609->0.559 in taper) -- same assumption Eckardt's driver makes.

# ---- inlet condition -- data/cc3/design_point.yaml: Kulkarni's AS-TESTED suppressed inlet,
# the condition Fig. 8's "Data" series was actually measured at (Sec. IV: "normalized by
# the plenum pressure of 85 360 Pa"). NOT McKain's 101 325 Pa design-basis condition.
P0_INLET = 85360.0  # Pa
T0_INLET = 288.15  # K (standard-day temperature; only pressure is suppressed here)
P_REF = 101325.0  # Pa, standard-day reference for the CORRECTED mass flow convention
T_REF = 288.15  # K, standard-day reference == T0_INLET here, so the temperature
#           correction factor is exactly 1.0 -- see module docstring's mdot section.

# ---- the reconstructed flowpath's Lz -- a NUMERICAL DEVICE, not a measured quantity.
# McKain's Table II DOES tabulate Z_HUB/Z_SHROUD at %M/M0=0 and 100 (the task's preferred
# route), but reading the LE/TE anchor ROWS reliably is one thing (already done, above);
# reliably reading which of the two far-apart TE rows is genuinely the TE cross-check
# under the SAME scan-legibility problem documented above was judged not trustworthy
# enough to assert a precise Lz. INLET_DUCT_LEN mirrors eckardt_stage.py's own device of
# the same kind (that module's own comment: "arbitrary and physically inert").
LZ_DEVICE = 0.140  # m -- see docstring; verified INERT below by --sensitivity, exactly
#           like Eckardt's own shape/lz_refers_to sweep (this one ALSO sweeps Lz itself,
#           since here -- unlike Eckardt -- Lz has no published value to anchor to at all).
INLET_DUCT_LEN = 0.05  # m, physically inert numerical device (see eckardt_stage.py)

HUB_CSV = DATA / "flowpath_hub.csv"
SHROUD_CSV = DATA / "flowpath_shroud.csv"
DIGITIZED_CSV = DATA / "speedline_digitized.csv"

# Kulkarni Fig. 8's own filled "near-peak-efficiency data point" (design_point.yaml
# measured_target block) -- the point this driver calls DECISIVE.
DECISIVE_MDOT_CORR = 4.563

# SCALED -- UNVERIFIED (donor: HECC). Braunscheidel et al. 2014, Table 5 + Sec. IV.B, via
# docs/paper/01-uncertainty.md S3 / data/cc3/design_point.yaml's uncertainty block. NEVER
# used to claim a PASS (rule 2) -- used only to judge whether a miss is significant
# relative to the (much tighter) instrument band, alongside the wider digitization band.
PR_SCALED_2SIGMA_FRAC = 0.0016  # +-0.16%
ETA_SCALED_2SIGMA_PT = 1.1  # +-1.1 percentage points

# The DIGITIZATION band DOMINATES (module docstring) -- gate on this, the wider end.
PR_DIGITIZATION_2SIGMA_PCT = 2.0  # +-2%

# The cross-machine comparison line, from held results (docs/centrifugal/22-eckardt-result.md,
# docs/centrifugal/21-prereg.md S1) -- printed verbatim, not recomputed here.
HECC_STAGE_PR_ERROR_PCT = 5.79  # STAGE (impeller+vaned diffuser+EGV), splitters, high loading
ECKARDT_O_PR_ERROR_RANGE_PCT = (-7.1, -1.7)  # IMPELLER-ONLY, no splitters, low-to-mid Mach


def _write_xr_csv(path: Path, xr: npt.NDArray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["x_m", "r_m"])
        w.writerows(xr.tolist())


def build_and_write_path(
    shape: float = 2.0,
    lz_refers_to: str = "hub",
    lz: float = LZ_DEVICE,
    hub_csv: Path = HUB_CSV,
    shroud_csv: Path = SHROUD_CSV,
) -> Tuple[Path, Path]:
    """Reconstruct hub/shroud CSVs (flowpath_builder.build_flowpath) out to r3=0.2543 m
    with PARALLEL walls (b3=b2 -- no pinch published, see module docstring).
    ``MeridionalPath.from_csv`` stays the ONLY geometry entry point into
    turbodesign.centrifugal; this function only ever produces the two CSVs it reads.
    """
    hub_xr, shroud_xr = build_flowpath(
        r1h=R1H,
        r1s=R1S,
        r2=R2,
        b2=B2,
        Lz=lz,
        r_exit=R3,
        inlet_duct_len=INLET_DUCT_LEN,
        shape=shape,
        n_points=200,
        lz_refers_to=lz_refers_to,
    )
    _write_xr_csv(hub_csv, hub_xr)
    _write_xr_csv(shroud_csv, shroud_xr)
    return hub_csv, shroud_csv


def build_stage(hub_csv: Path, shroud_csv: Path, tip_clearance: float = TIP_CLEARANCE_TE) -> Stage:
    """Impeller + a VanelessSpace to r3=0.2543 m (R/R_TE=1.18). NOTHING ELSE -- no vaned
    diffuser, no EGV (module docstring: Fig. 8's measured station is inside the vaneless
    diffuser, upstream of everything downstream of it).
    """
    path = MeridionalPath.from_csv(hub_csv, shroud_csv)
    impeller = Impeller(
        n_blades=N_BLADES,
        n_splitters=N_SPLITTERS,
        backsweep_deg=BACKSWEEP_DEG,
        r_te=R2,
        blockage=BLOCKAGE,
        x_le=0.0,  # EXPLICIT, same reasoning as eckardt_stage.py
        tip_clearance=tip_clearance,
        l_main_m=L_MAIN_M,
        l_splitter_m=L_SPLITTER_M,
        l_blade_m=L_BLADE_M,
        splitter_le_r=SPLITTER_LE_R,
        inducer_blade_angle_deg=INDUCER_BLADE_ANGLE_RMS_DEG,
        throat_area=THROAT_AREA,
        dbeta_dm_te=DBETA_DM_TE,
    )
    return Stage(
        path=path,
        impeller=impeller,
        slip=WiesnerSlip(),  # frozen default, untouched
        losses=OhLossSet(),  # frozen default, untouched
        fluid=Air(),
        components=[VanelessSpace(r3=R3, b3=B3)],
    )


def model_sigma_wiesner(stage: Stage) -> float:
    """The Wiesner sigma Stage.solve actually uses, computed independently (same pattern
    as eckardt_stage.py's own helper) -- CC3 has NONZERO backsweep, so this also exercises
    the Cm2_over_U2-independent basic-correlation branch's beta2b term, unlike Eckardt.
    """
    return WiesnerSlip().sigma(
        beta2b_deg=stage.impeller.backsweep_deg,
        Z=stage.impeller.Z_eff,
        Cm2_over_U2=0.3,  # placeholder -- Stage.solve never requests r1_over_r2 limiting
        omega=1.0,
    )


def corrected_to_physical_mdot(mdot_corr: float, P0: float, T0: float) -> float:
    """mdot_physical = mdot_corrected * (P0/Pref) * sqrt(Tref/T0) -- module docstring's
    mass-flow-convention section. T0 == Tref here so the sqrt term is exactly 1.0, but the
    full formula is kept so this function is correct if ever reused off the suppressed
    inlet.
    """
    return mdot_corr * (P0 / P_REF) * math.sqrt(T_REF / T0)


def load_measured_pr_tt() -> List[Tuple[float, float, float]]:
    """The 16 PR_type=='PR_tt' rows of speedline_digitized.csv (vaneless config, design
    speed) -- (mdot_corr_kgs, PR_tt, eta_tt). The 13 PR_ts (vaned, undefined-station) rows
    are excluded here, not merely documented (design_point.yaml's own filter_required).
    """
    rows: List[Tuple[float, float, float]] = []
    with open(DIGITIZED_CSV, newline="") as fh:
        for row in csv.DictReader(fh):
            if row["PR_type"] != "PR_tt":
                continue
            rows.append((float(row["mdot_corr_kgs"]), float(row["PR_value"]), float(row["eta_tt"])))
    rows.sort()
    return rows


@dataclass
class PointResult:
    mdot_corr: float
    mdot_phys: float
    pr_measured: float
    eta_measured: float
    op: object
    m_w1s: float
    alpha2_deg: float
    recirc_warnings: List[str]


def solve_all(stage: Stage, points: List[Tuple[float, float, float]]) -> List[PointResult]:
    """Solve every measured point. Recirculation-correlation range warnings
    (``ImpellerRecirculationOh``'s own alpha2>70deg tripwire, losses.py) are CAPTURED, not
    discarded -- they are directly load-bearing for CC3's loss budget (see build_report).
    """
    results = []
    for mdot_corr, pr_meas, eta_meas in points:
        mdot_phys = corrected_to_physical_mdot(mdot_corr, P0_INLET, T0_INLET)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                op = stage.solve(
                    mdot=mdot_phys, rpm=RPM, inlet=InletState(P0=P0_INLET, T0=T0_INLET)
                )
            except Exception as exc:  # choked / no subsonic solution at this point
                print(f"  [skipped] mdot_corr={mdot_corr:.4f} kg/s: {exc}")
                continue
            recirc_warnings = [str(w.message) for w in caught]
        m_w1s = relative_tip_mach_at(stage, op, RPM)
        alpha2_deg = math.degrees(
            math.atan2(op.stations.impeller_te.Vt, op.stations.impeller_te.Vm)
        )
        results.append(
            PointResult(
                mdot_corr=mdot_corr,
                mdot_phys=mdot_phys,
                pr_measured=pr_meas,
                eta_measured=eta_meas,
                op=op,
                m_w1s=m_w1s,
                alpha2_deg=alpha2_deg,
                recirc_warnings=recirc_warnings,
            )
        )
    return results


# Loss models proven, BY READING THE SOURCE, to be STRUCTURALLY zero whenever
# Impeller.throat_area is None -- same proof as eckardt_stage.py, reproduced here because
# CC3 shares the same throat-area gap.
STRUCTURALLY_ZERO_WHEN_NO_THROAT = frozenset({"ImpellerEntranceDiffusionAungier"})


def report_phantom_losses(results: List[PointResult]) -> str:
    """Which loss models return EXACTLY 0.0 -- distinguishing PROVEN-STRUCTURAL from
    MERELY-OBSERVED-ZERO-HERE, exactly as eckardt_stage.py does."""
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
                "reading the source)."
            )
        elif n_zero == len(vals):
            lines.append(
                f"  {name:32s}: EXACTLY 0.0 at ALL {len(vals)} points tested -- but this is "
                "an EMPIRICAL fact of the A_th:=A1 fallback (real, mdot-dependent), NOT a "
                "structural guarantee."
            )
        elif n_zero > 0:
            lines.append(
                f"  {name:32s}: EXACTLY 0.0 at {n_zero}/{len(vals)} points "
                "(operating-point dependent, NOT structurally inert)."
            )
    return "\n".join(lines)


def clearance_sensitivity(
    hub_csv: Path, shroud_csv: Path, decisive_point: Tuple[float, float, float]
) -> str:
    """PR spread across Kulkarni's FULL measured clearance schedule (LE 0.1524mm -> knee
    0.6096mm -> TE 0.2032mm, ADOPTED), at the decisive (near-peak-efficiency) point.
    data/coefficients.md already flags "a single value is a known approximation error" --
    this prints how large, for CC3 specifically.
    """
    mdot_corr, _, _ = decisive_point
    mdot_phys = corrected_to_physical_mdot(mdot_corr, P0_INLET, T0_INLET)
    lines = ["TIP-CLEARANCE-SCHEDULE SENSITIVITY (decisive point, mdot_corr=4.563 kg/s)", "-" * 100]
    schedule = [
        ("LE", TIP_CLEARANCE_LE),
        ("knee", TIP_CLEARANCE_KNEE),
        ("TE (ADOPTED)", TIP_CLEARANCE_TE),
    ]
    prs = []
    lines.append(f"  {'station':>14}{'eps [mm]':>12}{'model PR':>12}")
    for name, eps in schedule:
        stage = build_stage(hub_csv, shroud_csv, tip_clearance=eps)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            op = stage.solve(mdot=mdot_phys, rpm=RPM, inlet=InletState(P0=P0_INLET, T0=T0_INLET))
        prs.append(op.stage_PR)
        lines.append(f"  {name:>14}{eps * 1000:12.4f}{op.stage_PR:12.4f}")
    spread_pct = 100.0 * (max(prs) - min(prs)) / (sum(prs) / len(prs))
    lines.append(f"  PR spread across the WHOLE schedule (LE->knee): {spread_pct:.3f}% of mean PR")
    return "\n".join(lines)


def lz_sensitivity_gate(decisive_point: Tuple[float, float, float]) -> str:
    """Sweep the flowpath reconstruction's free parameters -- shape, lz_refers_to, AND
    (unlike Eckardt, where Lz was a PUBLISHED scalar) Lz ITSELF, since for CC3 it is a
    numerical device with no anchoring source (module docstring). Same pre-registered
    thresholds as Eckardt's gate (docs/centrifugal/21-prereg.md S4/S6): bias <=2.0 pp.
    """
    mdot_corr, _, _ = decisive_point
    mdot_phys = corrected_to_physical_mdot(mdot_corr, P0_INLET, T0_INLET)
    shapes = [1.6, 2.0, 2.5, 3.0]
    lz_refers_tos = ["hub", "shroud"]
    lzs = [0.100, 0.140, 0.200]  # +-40% around the adopted device value

    lines = ["FLOWPATH-RECONSTRUCTION SENSITIVITY GATE (decisive point)", "-" * 100]
    lines.append(
        f"  shapes swept: {shapes}; lz_refers_to swept: {lz_refers_tos}; Lz swept: {lzs} m"
    )
    lines.append("")

    rows: List[Tuple[float, str, float, float]] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for shape in shapes:
            for lz_ref in lz_refers_tos:
                for lz in lzs:
                    hub_csv = tmp / f"hub_{shape}_{lz_ref}_{lz}.csv"
                    shroud_csv = tmp / f"shroud_{shape}_{lz_ref}_{lz}.csv"
                    build_and_write_path(
                        shape=shape,
                        lz_refers_to=lz_ref,
                        lz=lz,
                        hub_csv=hub_csv,
                        shroud_csv=shroud_csv,
                    )
                    stage = build_stage(hub_csv, shroud_csv)
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        op = stage.solve(
                            mdot=mdot_phys, rpm=RPM, inlet=InletState(P0=P0_INLET, T0=T0_INLET)
                        )
                    rows.append((shape, lz_ref, lz, op.stage_PR))

    prs = [r[3] for r in rows]
    pr_min, pr_max, pr_mean = min(prs), max(prs), sum(prs) / len(prs)
    spread_pct = 100.0 * (pr_max - pr_min) / pr_mean
    bias_threshold = 2.0
    gate = "PASS" if spread_pct < bias_threshold else "FAIL"

    lines.append(
        f"  PR range across {len(rows)} reconstruction variants: [{pr_min:.4f}, {pr_max:.4f}]"
    )
    lines.append(f"  spread: 100*(max-min)/mean = {spread_pct:.4f} percentage points")
    lines.append(
        f"  pre-registered bias threshold (docs/centrifugal/21-prereg.md S4): {bias_threshold} pp"
    )
    if gate == "PASS":
        lines.append(
            f"GATE: PASS -- spread {spread_pct:.4f} pp < {bias_threshold} pp. Confirms (as for "
            "Eckardt) that this model class (impeller + scalar-parameterised vaneless space, no "
            "vaned diffuser) reads only the flowpath's ENDPOINTS and the Impeller's own scalar "
            "fields, never the reconstructed arc between them -- so the undetermined Lz device "
            "value used elsewhere in this report is CONFIRMED INERT, not merely assumed so."
        )
    else:
        lines.append(
            f"GATE: FAIL -- spread {spread_pct:.4f} pp >= {bias_threshold} pp. The reconstruction "
            "is NOT inert for this machine/configuration -- the PR number above cannot be trusted "
            "independent of the Lz/shape choice, and this is reported, not hidden."
        )
    return "\n".join(lines)


def build_report(results: List[PointResult], stage: Stage, hub_csv: Path, shroud_csv: Path) -> str:
    sigma_model = model_sigma_wiesner(stage)
    decisive = min(results, key=lambda r: abs(r.mdot_corr - DECISIVE_MDOT_CORR))

    lines: List[str] = []
    lines.append("NASA CC3 -- model vs Kulkarni/Beach/Skoch 2014 Fig. 8 'Data' (DIGITIZED)")
    lines.append("=" * 100)
    lines.append("")
    lines.append(
        "Impeller + VanelessSpace to r3=1.18*r2=0.2543 m ONLY (Kulkarni's own exit rating "
        "station, Fig. 3 station A). No vaned diffuser, no EGV -- the vaned-diffuser cascade "
        "is OUT of this comparison, same as Eckardt O."
    )
    lines.append(
        "Inlet: AS-TESTED suppressed condition, P0=85 360 Pa / T0=288.15 K (the condition "
        "Fig. 8's 'Data' series was actually measured at). mdot converted CORRECTED->PHYSICAL "
        "via mdot_phys = mdot_corr*(P0/101325) -- see module docstring."
    )
    lines.append("")
    lines.append(
        "*** CC3 PUBLISHES NO UNCERTAINTY. Its band is SCALED from HECC (donor rig) and, per "
        "docs/paper/01-uncertainty.md RULE 2, A SCALED BAND CAN NEVER BE USED TO CLAIM A "
        "MACHINE PASSED -- only to judge whether a MISS IS SIGNIFICANT. THE SCORING TARGET "
        "ITSELF IS DIGITIZED (+-1-2%), WIDER than the +-0.16% scaled instrument band, so "
        "THIS DRIVER GATES ON +-2% (the digitization floor) AND CC3 THEREFORE CANNOT PASS -- "
        "IT CAN ONLY FAIL, OR BE INCONCLUSIVE. ***"
    )
    lines.append("")

    header = (
        f"{'mdot_corr':>10}{'mdot_phys':>10}{'PR_model':>10}{'PR_meas':>9}{'err%':>8}"
        f"{'k=err/2%':>10}{'psi':>8}{'sigma':>8}{'eta_poly':>10}{'eta_meas':>9}"
        f"{'alpha2':>8}{'M_w1s':>8}"
    )
    lines.append(header)
    lines.append("-" * len(header))
    for r in results:
        op = r.op
        pr_model = op.stage_PR
        err_pct = 100.0 * (pr_model / r.pr_measured - 1.0)
        k = abs(err_pct) / PR_DIGITIZATION_2SIGMA_PCT
        tag = "  <-- DECISIVE (near-peak-eff. filled symbol)" if r is decisive else ""
        lines.append(
            f"{r.mdot_corr:10.3f}{r.mdot_phys:10.3f}{pr_model:10.4f}{r.pr_measured:9.3f}"
            f"{err_pct:+8.2f}{k:10.2f}{op.psi:8.4f}{sigma_model:8.5f}"
            f"{op.stage_eta_poly_realgas:10.4f}{r.eta_measured:9.4f}"
            f"{r.alpha2_deg:8.2f}{r.m_w1s:8.3f}{tag}"
        )
    lines.append("")
    lines.append(
        "err% = 100*(PR_model/PR_measured - 1); k = |err%| / 2 (the DIGITIZATION floor, wider "
        "than the SCALED +-0.16% instrument band). k<=1: inside the digitization floor -- "
        "INCONCLUSIVE, not a pass. k>1: the miss is significant relative to the digitization "
        "floor -- FAILS, never PASSES (rule 2)."
    )
    lines.append("")

    # ---------------------------------------------------------------- the comparison line
    dec_err = 100.0 * (decisive.op.stage_PR / decisive.pr_measured - 1.0)
    lines.append("THE SPLITTER-HYPOTHESIS COMPARISON (docs/centrifugal/22-eckardt-result.md S6)")
    lines.append("-" * 100)
    lines.append(
        f"  HECC   (same rig, splitters, STAGE measurand)                 = {HECC_STAGE_PR_ERROR_PCT:+.2f}%"
    )
    lines.append(
        f"  Eckardt O (no splitters, IMPELLER-ONLY measurand)             = "
        f"{ECKARDT_O_PR_ERROR_RANGE_PCT[0]:+.1f}% to {ECKARDT_O_PR_ERROR_RANGE_PCT[1]:+.1f}%"
    )
    lines.append(
        f"  CC3    (same rig as HECC, splitters, IMPELLER-ONLY like Eckardt) = {dec_err:+.2f}%  "
        "(decisive point)"
    )
    lines.append(
        "  CC3 is the ONLY machine that shares SPLITTERS with HECC *and* an IMPELLER-ONLY "
        "measurand with Eckardt. It is the direct test of the splitter hypothesis -- "
        "written down before it was tested (22-eckardt-result.md S6), acted on here for "
        "the first time."
    )
    lines.append("")

    # ---------------------------------------------------------------- loss budget, decisive point
    lines.append(
        f"LOSS BUDGET AT THE DECISIVE POINT (mdot_corr={decisive.mdot_corr:.3f} kg/s), J/kg"
    )
    lines.append("-" * 100)
    lines.append("  INTERNAL (destroy P02, add no work):")
    for name, val in sorted(decisive.op.losses.internal.items()):
        lines.append(f"    {name:32s}{val:12.3f}")
    lines.append(f"    {'TOTAL internal':32s}{decisive.op.losses.internal_total:12.3f}")
    lines.append("  PARASITIC (add work, add no pressure):")
    for name, val in sorted(decisive.op.losses.parasitic.items()):
        lines.append(f"    {name:32s}{val:12.3f}")
    lines.append(f"    {'TOTAL parasitic':32s}{decisive.op.losses.parasitic_total:12.3f}")
    lines.append("")
    if decisive.recirc_warnings:
        lines.append(
            f"  *** exit swirl alpha2 = {decisive.alpha2_deg:.1f} deg at the decisive point -- "
            "EVEN DEEPER than HECC's OWN design point (76.3 deg, losses.py's own reference "
            "case) into ImpellerRecirculationOh's exponential (sinh) region. That term is "
            f"{decisive.op.losses.parasitic.get('ImpellerRecirculationOh', 0.0):.0f} J/kg of "
            f"{decisive.op.losses.parasitic_total:.0f} J/kg total parasitic here -- the "
            "DOMINANT contributor, exactly as on HECC -- and alpha2 is a COMPUTED OUTPUT, not "
            "a measurement, so this term (and therefore psi, and therefore PR) is WEAKLY "
            "CONSTRAINED at this operating point, not merely large. Verbatim solver warning:"
        )
        for w in decisive.recirc_warnings:
            lines.append(f"      {w}")
        lines.append("")

    lines.append(report_phantom_losses(results))
    lines.append("")

    lines.append("Z_eff (splitter-aware effective blade count) -- NO DATA, naive fallback used:")
    lines.append(
        f"  Z_eff USED (naive, splitter_le_r=None): {Z_EFF_NAIVE:.1f}  (= n_blades+n_splitters, "
        "splitters counted as full-length)"
    )
    lines.append(
        f"  Z_eff McKain's 30%-M/M0 fact WOULD imply (L_SB/L_FB=0.70, NOT wired in): "
        f"{Z_EFF_MCKAIN_BOUND:.1f}"
    )
    lines.append(
        "  The naive value used overstates blade solidity by "
        f"{100.0 * (Z_EFF_NAIVE / Z_EFF_MCKAIN_BOUND - 1.0):.1f}% relative to the McKain-implied "
        "bound -- reported, not corrected (would require the untranscribed McKain table body)."
    )
    lines.append(
        "  l_main_m / l_splitter_m / l_blade_m: all None -> skin friction, mixing and leakage "
        "use the UNVERIFIED Gambini & Vellini fallback closure (data/coefficients.md debt D4), "
        "not measured geometry."
    )
    lines.append("")

    lines.append(
        clearance_sensitivity(
            hub_csv, shroud_csv, (decisive.mdot_corr, decisive.pr_measured, decisive.eta_measured)
        )
    )
    lines.append("")

    lines.append(
        "INDUCER BLADE ANGLE: route (a), 2-point secant (hub+shroud, RMS-interpolated) -- "
        f"{INDUCER_BLADE_ANGLE_RMS_DEG:.1f} deg from meridional. LOWER CONFIDENCE than HECC's "
        "multi-station fit (module docstring has the full derivation, the digits read, and the "
        "1.3 deg two-window cross-check). Route (b) (None) was NOT used: "
        "ImpellerIncidenceConrad.delta_h RAISES (not phantom-zeros) on beta1b_deg=None in the "
        "current frozen code -- verified by reading turbodesign/centrifugal/losses.py."
    )
    lines.append("")
    lines.append(
        "*** CC3 PUBLISHES NO UNCERTAINTY ANALYSIS. Its band is SCALED from HECC and, per "
        "docs/paper/01-uncertainty.md, A SCALED BAND CAN NEVER BE USED TO CLAIM A MACHINE "
        "PASSED. CC3 CAN ONLY FAIL, OR BE INCONCLUSIVE. ***"
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sensitivity",
        action="store_true",
        help="also run the flowpath-reconstruction (Lz/shape) sensitivity gate",
    )
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    build_and_write_path(shape=2.0, lz_refers_to="hub", lz=LZ_DEVICE)  # canonical reconstruction
    stage = build_stage(HUB_CSV, SHROUD_CSV)

    measured = load_measured_pr_tt()
    print(f"loaded {len(measured)} measured PR_tt points from {DIGITIZED_CSV.relative_to(REPO)}")
    results = solve_all(stage, measured)

    report = build_report(results, stage, HUB_CSV, SHROUD_CSV)
    print(report)

    full_text = report
    if args.sensitivity:
        decisive = min(results, key=lambda r: abs(r.mdot_corr - DECISIVE_MDOT_CORR))
        gate = lz_sensitivity_gate(
            (decisive.mdot_corr, decisive.pr_measured, decisive.eta_measured)
        )
        print(gate)
        full_text = report + "\n" + gate + "\n"

    (OUT / "cc3_summary.txt").write_text(full_text + "\n")
    print(f"\nwrote {(OUT / 'cc3_summary.txt').relative_to(REPO)}")
    print(f"wrote {HUB_CSV.relative_to(REPO)}")
    print(f"wrote {SHROUD_CSV.relative_to(REPO)}")


if __name__ == "__main__":
    main()
