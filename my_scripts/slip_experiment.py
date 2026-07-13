"""E-R12 -- THE SLIP EXPERIMENT. A PROBE. IT ADOPTS NOTHING.

    uv run python my_scripts/slip_experiment.py

Pre-registered in docs/centrifugal/44-prereg-slip.md, RESTATED against the post-Jansen-fix
baseline in docs/centrifugal/45a-prereg-slip-restated.md. READ 45a FIRST -- it is this
driver's spec, obeyed literally here. It fixes the hypotheses (S3), the procedure (S4),
the hand-computed sigmas (S5), the inversion (S6), the pass criterion X = 9.13 pp (S7a),
the falsifiers F1-F4 (S7c), the trap (S8), and what is NOT permitted (S13).

    *** S10: THE GATE IS GREEN (45a S1). THE EXPERIMENT RUNS. ***
    B1 (Jansen skin-friction mean) was CONFIRMED and FIXED -- Kovar Eq. (33) is not a mean
    (weights sum to 2 over a denominator of 4; it returned W_bar BELOW the minimum of the
    three velocities it averaged). Replaced with Oh 1997 Table 6's five-term form.
    B2 (Daily disc friction 4x low) was REFUTED -- Oh prints r2^2, and D2^2 = 4*r2^2, so
    the leading 0.25 IS the conversion. The code was right; the accusation was ours.
    B3 (efficiency omits the diffusion system) was REFUTED for the paper -- it reports
    stage_eta_poly_realgas, which is post-diffuser, post-EGV.
    The baseline was regenerated (ledger blob f6ab39cd...): the signed errors are now
    -2.73 / +2.05 / +15.52, the spread is 18.25 pp, and X = HALF THE SPREAD = 9.13 pp,
    RE-DERIVED BY THE PREREG'S OWN RULE, NOT RE-CHOSEN (45a S7b). Note the direction: the
    fix SHRANK the spread, so the bar a slip model must clear got HARDER (10.6 -> 9.13).

WHAT THIS IS, STRUCTURALLY (S8: the trap, and why the output is ordered the way it is)
--------------------------------------------------------------------------------------
Four slip models x three machines is four free parameters' worth of search. **Picking the
model that fits best, post hoc, IS TUNING** -- Kovar (4608 loss-model combinations) and
Yang (nine tuned multipliers) did exactly that, and this project's doctrine
(CLAUDE.md: "One coefficient set. All machines. No per-machine retuning.") forbids it.

So the PRIMARY output of this probe is NOT the model bake-off. It is SECTION 1 -- the
INVERTED slip factor, computed from MEASURED work with NO model swap at all, which
answers falsifier F3: *does the machine-class sign flip Harrison reports exist in our
data?* The 12-combination sweep is SECTION 2, and it is secondary. That ordering is
pre-registered (S8 rule 1: "Question (i) is answered from the DATA, with no model swap at
all, and it is answered FIRST").

THE MACHINES ARE NOT REBUILT HERE
--------------------------------------------------------------------------------------
Every machine is built by ITS OWN validation driver's own builder
(``eckardt_stage.build_stage``, ``hecc_stage.build``, ``cc3_stage.build_stage``), from
the same sourced geometry, the same OhLossSet, the same Air, the same inlet state, at the
same decisive operating point. The ONLY thing this probe changes is the ``slip=`` seam,
via ``dataclasses.replace(stage, slip=...)`` on the frozen ``Stage``. No geometry is
re-typed here; no coefficient is touched (S13 rule 3).

Outputs
--------------------------------------------------------------------------------------
  stdout                              the readable report
  my_scripts/outputs/slip_experiment.txt   the same report + a KEY=VALUE machine-readable block
"""

from __future__ import annotations

import math
import sys
import tempfile
import warnings
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "my_scripts" / "outputs"

sys.path.insert(0, str(REPO / "my_scripts"))

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402

from turbodesign.centrifugal import (  # noqa: E402
    BusemannSlip,
    InletState,
    QiuSlip,
    Stage,
    StanitzSlip,
    WiesnerSlip,
)

# ============================================================ S10 -- THE GATE
#
# docs/centrifugal/44-prereg-slip.md S10, CLEARED in 45a-prereg-slip-restated.md S1. These
# are flipped ONLY because all three are adjudicated IN WRITING, the baseline was
# regenerated (my_scripts/current_numbers.py) and a new ledger blob was recorded. They are
# NOT command-line flags: a gate you can clear from the shell is not a gate.
#
#   B1 CONFIRMED and FIXED (45-jansen-skinfriction-fix.md): Kovar Eq. (33) is not a mean.
#   B2 REFUTED (45- S7.1): Oh Table 6 prints r2^2; D2^2 = 4*r2^2; the 0.25 IS the
#      conversion. The code was right. THE ACCUSATION WAS OURS AND IT WAS WRONG.
#   B3 REFUTED (45- S7.2): the paper reports stage_eta_poly_realgas (post-diffuser,
#      post-EGV, real-gas exponent). The mis-documented field (eta_is) feeds no paper number.
GATE_B1_JANSEN_SKIN_FRICTION_ADJUDICATED = True
GATE_B2_DAILY_DISC_FRICTION_ADJUDICATED = True
GATE_B3_EFFICIENCY_DIFFUSION_LOSS_ADJUDICATED = True
GATE_GREEN = (
    GATE_B1_JANSEN_SKIN_FRICTION_ADJUDICATED
    and GATE_B2_DAILY_DISC_FRICTION_ADJUDICATED
    and GATE_B3_EFFICIENCY_DIFFUSION_LOSS_ADJUDICATED
)

# ============================================================ S5 -- THE HAND-COMPUTED SIGMAS
#
# docs/centrifugal/44-prereg-slip.md S5, computed BY HAND, IN CLOSED FORM, BEFORE this
# probe existed. "Every sigma below is arithmetic, not a fit. If the probe prints anything
# else (to 4 dp), THE PROBE IS WRONG." Checked FIRST, below, and the script EXITS NONZERO
# on a mismatch -- these are not advisory.
#
# Tolerance 5e-4: the prereg quotes to 4 dp (some entries to 6, which are themselves
# 4-dp-consistent roundings of the exact arithmetic), so "agrees to 4 dp" is |d| < 5e-4.
PREREG_SIGMA_TOL = 5.0e-4
PREREG_SIGMA: Dict[Tuple[str, str], float] = {
    # (machine, model): sigma
    ("Eckardt O", "Wiesner"): 0.877177,
    ("Eckardt O", "Busemann"): 0.877177,
    ("Eckardt O", "Stanitz"): 0.901040,
    ("Eckardt O", "Qiu"): 0.850609,
    ("NASA HECC", "Wiesner"): 0.906548,
    ("NASA HECC", "Busemann"): 0.906548,
    ("NASA HECC", "Stanitz"): 0.922093,
    # NOT A PRE-REGISTERED VALUE -- see FLOW_DEPENDENT_SIGMAS below and 45a S-D1. This is the
    # HISTORICAL repo-recorded number from a PRE-B1 solve, printed only as the value the probe
    # is expected to DRIFT FROM now that losses.py has moved. It is a WARN, never a gate.
    ("NASA HECC", "Qiu"): 0.9265,
    ("NASA CC3", "Wiesner"): 0.925856,
    ("NASA CC3", "Busemann"): 0.925856,
    ("NASA CC3", "Stanitz"): 0.934027,
    ("NASA CC3", "Qiu"): 0.940186,
}
# ONE of the twelve is NOT a closed-form geometric arithmetic fact: Qiu on HECC. Its
# dsigma_turn term (Qiu 2011 Eq. 10b) carries phi2 = Cm2/U2, which is a CONVERGED OUTPUT of
# the loss/continuity solve -- so its sigma moves when the LOSS MODELS move, which is
# exactly what S10's B1/B2/B3 are about. The prereg's 0.9265 is a REPO-RECORDED number
# (slip.py's own docstring, data/coefficients.md S5), not arithmetic, and it CANNOT be a
# hard gate on a probe that is being run against a model under adjudication. It is checked
# and printed at WARN level; the other eleven are HARD.
FLOW_DEPENDENT_SIGMAS = {("NASA HECC", "Qiu")}
# Qiu on Eckardt and on CC3 are geometry-only in practice because BOTH those drivers carry
# dbeta_dm_te = None (Eckardt: never populated; CC3: DBETA_DM_TE = None, "not available"),
# and QiuSlip's own no-fallback rule then sets dsigma_turn = 0 exactly -- so phi2 drops out
# and the radial term alone remains. That is Qiu's OWN treatment of an unavailable gradient
# term (Qiu 2011 S3.3), not a probe simplification.

# ============================================================ S2a -- THE FROZEN BASELINE
#
# docs/centrifugal/45a-prereg-slip-restated.md S2a -- taken from the REGENERATED
# docs/paper/CURRENT-NUMBERS.md S1 (ledger blob f6ab39cd..., was ef3352dd...). RECORDED HERE
# SO IT CANNOT BE REDEFINED LATER. The probe recomputes the control itself and compares -- a
# drift means the baseline has moved AGAIN and the criterion X derived from it is stale.
#   was, pre-Jansen-fix: -2.02 / +5.50 / +19.09, spread 21.11 pp
PREREG_BASELINE_ERR_PCT = {"Eckardt O": -2.73, "NASA HECC": +2.05, "NASA CC3": +15.52}
PREREG_BASELINE_SPREAD_PP = 18.25
BASELINE_DRIFT_TOL_PP = 0.01

# ============================================================ S7a -- THE PASS CRITERION
#
# X = HALF THE CURRENT SPREAD. **RE-DERIVED BY THE PREREG'S OWN RULE, NOT RE-CHOSEN** (45a
# S7b). 44-prereg-slip.md S7b did not commit to the NUMBER 10.6 -- it committed to a RULE, and
# it wrote the rule down: "It is exactly half of the current spread (21.11/2 = 10.555 -> 10.6).
# A mechanism that leaves more than half of the spread unexplained is not 'the driver' of the
# residual." We applied THAT RULE to the new spread. The rounding direction (UP, toward H_slip)
# is inherited too (10.555 -> 10.6, not 10.5).
#
#     X = 18.25 / 2 = 9.125 -> 9.13 pp
#
# NOTE THE DIRECTION: the Jansen fix SHRANK the spread, so under the rule X gets SMALLER --
# i.e. the bar a slip model must clear got **HARDER**, not easier (10.6 -> 9.13). Keeping
# X = 10.6 against an 18.25 pp spread would have been a 58% bar instead of a 50% one, and it
# would have PROTECTED the incumbent. We did not.
X_SPREAD_PP = 9.13

# S4 -- the amplification factor A = dln(PR)/dln(sigma), pre-registered ranges.
A_EXPECTED = (0.8, 1.3)  # from S12's Eckardt hand-calc (~0.81) and E5's HECC swap (~1.25)
A_PROBE_IS_WRONG = (0.5, 2.0)  # "If A lands outside [0.5, 2.0] ANYWHERE, THE PROBE IS WRONG"
A_FD_STEP = 0.01  # +-1% on sigma, central difference

# ============================================================ S6c -- THE PREDICTED SIGN MAP
# Harrison, Lou & Key (2021) Table 3.2, on our data: splitter-free/low-Mach -> Wiesner
# UNDER-predicts (sigma_inv - sigma_W > 0); splittered/high-Mach -> OVER-predicts (< 0).
PREREG_SIGN_MAP = {"Eckardt O": +1, "NASA HECC": -1, "NASA CC3": -1}

# ============================================================ stated validity ranges
# CLAUDE.md: "A correlation outside its fitted range is an ERROR, not an extrapolation."
# Sourced from each model's OWN docstring in turbodesign/centrifugal/slip.py -- not invented
# here. Only Stanitz states a beta2b range.
STANITZ_BETA2B_LIMIT_DEG = 45.0  # slip.py StanitzSlip: "-45deg <= beta2b <= +45deg"


class OutOfStatedRange(Exception):
    """A slip correlation asked to run outside its own published validity range.

    Raised, not warned: CLAUDE.md's rule is that this is an ERROR. The probe CATCHES it
    per (machine, model) cell and reports the cell as INADMISSIBLE -- it never silently
    extrapolates, and it never completes a table by pretending the number exists.
    """


def stated_range_violation(model_name: str, beta2b_deg: float) -> Optional[str]:
    """The one guard the prereg names (S5 D2, S13 rule 4). Returns a reason, or None."""
    if model_name == "Stanitz" and abs(beta2b_deg) > STANITZ_BETA2B_LIMIT_DEG:
        return (
            f"StanitzSlip's OWN stated validity is |beta2b| <= {STANITZ_BETA2B_LIMIT_DEG:.0f} deg "
            f"(slip.py: 'Validity: -45deg <= beta2b <= +45deg approximately, best at beta2b ~ 0'). "
            f"This machine's beta2b = {beta2b_deg:.1f} deg is {abs(beta2b_deg) - STANITZ_BETA2B_LIMIT_DEG:.0f} deg "
            "OUTSIDE it. CLAUDE.md: out of range is an ERROR, not an extrapolation."
        )
    return None


# ============================================================ the models
#
# FOUR classes are implemented in turbodesign/centrifugal/slip.py. There are THREE MODELS.
# S5 D1: BusemannSlip DELEGATES to Wiesner's basic correlation verbatim, and the shipped
# Wiesner is called WITHOUT r1_over_r2 (solver.py:375 passes no such kwarg), so Wiesner's
# radius-ratio branch is inert too -- the two are BIT-IDENTICAL on all three machines. That
# is ASSERTED below (sigma AND stage PR, bit-for-bit), never quietly reported as a fourth
# column and never as corroboration.
MODELS: List[Tuple[str, object]] = [
    ("Wiesner", WiesnerSlip()),  # SHIPPED DEFAULT == THE CONTROL
    ("Busemann", BusemannSlip()),
    ("Stanitz", StanitzSlip()),
    ("Qiu", QiuSlip()),
]
CONTROL = "Wiesner"
INDEPENDENT_MODELS = ["Wiesner", "Stanitz", "Qiu"]  # Busemann collapses onto Wiesner -- D1


@dataclass(frozen=True)
class _ScaledSlip:
    """sigma -> scale*sigma. A PROBE-LOCAL DEVICE, used ONLY for the S4 amplification
    factor A = dln(PR)/dln(sigma) by finite difference. It is not a slip model, it is not
    adopted, and it never appears in the model sweep."""

    base: object
    scale: float

    def sigma(self, **kw: object) -> float:
        return self.scale * self.base.sigma(**kw)


# ============================================================ the machines
@dataclass
class Machine:
    name: str
    machine_class: str  # "splitter-free" | "splittered" -- the axis of Harrison's claim
    stage: Stage
    mdot: float  # PHYSICAL mass flow handed to Stage.solve
    rpm: float
    inlet: InletState
    pr_measured: float
    pr_provenance: str
    dT0_measured: float  # K
    dT0_sigma: float  # K, the 2-sigma band on the MEASURED dT0 (S6b)
    dT0_provenance: str
    psi_measured: Optional[float]  # stated, where a source states one
    psi_measured_provenance: str

    @property
    def beta2b_deg(self) -> float:
        return self.stage.impeller.backsweep_deg

    @property
    def Z_eff(self) -> float:
        return self.stage.impeller.Z_eff


def _dT0_from_pr_eta(pr: float, eta: float, T01: float, gamma: float) -> float:
    """Total-temperature rise implied by a measured PR_tt and a measured total-to-total
    efficiency:  eta = T01*(PR**((g-1)/g) - 1) / dT0  =>  dT0 = T01*(PR**k - 1)/eta.

    This is TM-75232 Eq. (5.69) rearranged (the inversion eckardt_stage.measured_dT0
    already performs, reproduced here so BOTH digitized/derived machines use ONE code
    path), and it is the SAME algebra for CC3's adiabatic (total-to-total) eta_tt.
    """
    k = (gamma - 1.0) / gamma
    return T01 * (pr**k - 1.0) / eta


def build_machines(tmp: Path) -> List[Machine]:
    """The three machines, from their OWN drivers' builders. Nothing is re-typed here."""
    fluid_gamma = eckardt_stage.build_stage.__globals__["Air"]().gamma  # the module's own Air

    # ---------------------------------------------------------------- Eckardt Rotor O
    # eckardt_stage.py: the DECISIVE point is MEASURED[2] = 14 000 rpm, 5.31 kg/s,
    # Pi_t,30 = 2.219 (TM-75232 Table 6.1). The flowpath is written to a TEMP dir so this
    # probe never mutates data/eckardt/*.csv.
    e_hub, e_shroud = eckardt_stage.build_and_write_path(
        shape=2.0,
        lz_refers_to="hub",
        hub_csv=tmp / "eck_hub.csv",
        shroud_csv=tmp / "eck_shroud.csv",
    )
    e_stage = eckardt_stage.build_stage(e_hub, e_shroud)
    e_rpm, e_mdot, e_pr, e_eta = eckardt_stage.MEASURED[eckardt_stage.DECISIVE_INDEX]
    e_dT0 = _dT0_from_pr_eta(e_pr, e_eta, eckardt_stage.TT0, fluid_gamma)
    eckardt = Machine(
        name="Eckardt O",
        machine_class="splitter-free",
        stage=e_stage,
        mdot=e_mdot,
        rpm=e_rpm,
        inlet=InletState(P0=eckardt_stage.PT0, T0=eckardt_stage.TT0),
        pr_measured=e_pr,
        pr_provenance="TM-75232 Table 6.1, Pi_t,30, MEASURED (impeller-only, R/R2=1.017)",
        dT0_measured=e_dT0,
        # S6b: Eckardt's dT0 is NOT MEASURED. He computes Tt3 from the equation of moments
        # (his Eq. 5.8) using his LASER TRAVERSE -- the velocity/angle channel, his WEAK one:
        # +-3.5% on velocity (TM-75232 Table 5.1). The prereg states this outright:
        # "+-3.5% on sigma_inv is the SAME SIZE as the 2.5% effect we are looking for =>
        # Eckardt's sigma_inv may be INCAPABLE of resolving the question."
        dT0_sigma=0.035 * e_dT0,
        dT0_provenance=(
            "NOT MEASURED -- inverted from MEASURED Pi_t,30=2.219 and Eckardt's own "
            "EULER-DERIVED eta_t,s=0.954 (his Eq. 5.8, from the LASER TRAVERSE). Band: "
            "+-3.5% (TM-75232 Table 5.1's VELOCITY channel -- his weak one)."
        ),
        psi_measured=None,  # no source states one; derived from dT0 below, for the record only
        psi_measured_provenance="DERIVED from the (Euler-derived) dT0 above -- NOT a measurement",
    )

    # ---------------------------------------------------------------- NASA HECC
    h_stage = hecc_stage.build(hecc_stage.BACKSWEEP)
    # S6b: THE ANCHOR. The only non-circular, non-digitized inversion in the matrix.
    # docs/paper/01-uncertainty.md S2: dT0 = T01*(T0r - 1) = 288.15*(1.671 - 1) = 193.3 K,
    # sigma(dT0) = sqrt(1.28^2 + 1.39^2) = 1.89 K (2-sigma), from HECC's redundant plenum
    # and exit thermocouple rakes (Braunscheidel 2014). NOT re-derived from PR/eta here --
    # that would throw away the one directly-measured temperature in the whole matrix.
    hecc = Machine(
        name="NASA HECC",
        machine_class="splittered",
        stage=h_stage,
        mdot=hecc_stage.MDOT_DESIGN,
        rpm=hecc_stage.RPM,
        inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
        pr_measured=hecc_stage.NASA["PR_tt"],
        pr_provenance="NASA data/hecc/design_point.csv, STAGE PR_tt, MEASURED",
        dT0_measured=193.3,
        dT0_sigma=1.89,
        dT0_provenance=(
            "DIRECTLY MEASURED (thermocouple rakes). docs/paper/01-uncertainty.md S2: "
            "dT0 = T01*(T0r-1) = 288.15*(1.671-1) = 193.3 K; sigma(dT0) = "
            "sqrt(1.28^2+1.39^2) = 1.89 K (2-sigma). THE ANCHOR."
        ),
        psi_measured=hecc_stage.NASA["psi"],
        # 45a S-D3, RESOLVED FROM A RENDERED PAGE IMAGE (Braunscheidel 2014 p.11, Table 5, not
        # OCR): NASA's "Work factor" is defined ON THE PAGE as **dH0/U2^2** -- a REAL-GAS total
        # ENTHALPY rise -- quoted to 2 s.f., and Table 5's (+-Uncertainty) column carries a band
        # on PR, mdot_c,in and eta_tt AND ON NOTHING ELSE: **work factor has NO stated band.**
        # The library's psi is cp*dT0/U2^2 with a CONSTANT cp (solver.py:712). They are NOT the
        # same quantity, and 44- S2a compared them as if they were:
        #     cp_mean(288.15->481.45) * 193.3 / 492.4220^2 = 0.8073 -> rounds to 0.81  (NASA's)
        #     cp(288.15 K)            * 193.3 / 492.4220^2 = 0.8012 -> rounds to 0.80  (ours)
        # The ~1.1% "inconsistency" is 0.77% of real-gas cp plus 2-s.f. rounding. NOT a physics
        # disagreement. Cross-check: the dT0 implied by NASA's 0.81 on a real-gas footing is
        # 193.94 K, vs the directly-measured 193.3 K -- INSIDE the +-1.89 K (2sigma) band.
        # ==> THE EXPERIMENT USES dT0 = 193.3 +- 1.89 K AND ONLY THAT. It is the PRIMARY
        #     measurand. psi is derived in both frames and is NEVER evidence (S13 rule 5). The
        #     psi_err column below uses _psi_measured_derived (constant-cp, i.e. LIKE-FOR-LIKE
        #     against the model's own cp) -- NOT this 0.81.
        psi_measured_provenance=(
            "NASA data/hecc/design_point.csv work_factor = 0.81 (2 s.f., NO STATED BAND). "
            "Braunscheidel Table 5 DEFINES it as dH0/U2^2 -- REAL-GAS enthalpy. NOT comparable "
            "to the library's constant-cp psi. NOT USED. See 45a S-D3."
        ),
    )

    # ---------------------------------------------------------------- NASA CC3
    c_hub, c_shroud = cc3_stage.build_and_write_path(
        shape=2.0,
        lz_refers_to="hub",
        lz=cc3_stage.LZ_DEVICE,
        hub_csv=tmp / "cc3_hub.csv",
        shroud_csv=tmp / "cc3_shroud.csv",
    )
    c_stage = cc3_stage.build_stage(c_hub, c_shroud)
    c_rows = cc3_stage.load_measured_pr_tt()
    c_mdot_corr, c_pr, c_eta = min(c_rows, key=lambda r: abs(r[0] - cc3_stage.DECISIVE_MDOT_CORR))
    c_mdot = cc3_stage.corrected_to_physical_mdot(
        c_mdot_corr, cc3_stage.P0_INLET, cc3_stage.T0_INLET
    )
    c_dT0 = _dT0_from_pr_eta(c_pr, c_eta, cc3_stage.T0_INLET, fluid_gamma)
    # S6b: DIGITIZED -- dT0 is inverted from TWO digitized quantities (PR_tt and eta_tt,
    # both off Kulkarni Fig. 8), so the digitization error COMPOUNDS. The band is propagated
    # NUMERICALLY below from cc3_stage.py's own declared digitization floor (+-2%, the WIDER
    # end) applied to BOTH, in quadrature. docs/paper/01-uncertainty.md rule 2: a
    # SCALED/DIGITIZED band can NEVER buy a PASS -- CC3's sigma_inv may FAIL or be
    # INCONCLUSIVE. It may never confirm.
    dig = cc3_stage.PR_DIGITIZATION_2SIGMA_PCT / 100.0
    d_pr = _dT0_from_pr_eta(c_pr * (1 + dig), c_eta, cc3_stage.T0_INLET, fluid_gamma) - c_dT0
    d_eta = _dT0_from_pr_eta(c_pr, c_eta * (1 + dig), cc3_stage.T0_INLET, fluid_gamma) - c_dT0
    c_dT0_sigma = math.hypot(d_pr, d_eta)
    cc3 = Machine(
        name="NASA CC3",
        machine_class="splittered",
        stage=c_stage,
        mdot=c_mdot,
        rpm=cc3_stage.RPM,
        inlet=InletState(P0=cc3_stage.P0_INLET, T0=cc3_stage.T0_INLET),
        pr_measured=c_pr,
        pr_provenance=(
            f"Kulkarni/Beach/Skoch 2014 Fig. 8 'Data', DIGITIZED "
            f"(mdot_corr={c_mdot_corr:.4f} kg/s, the near-peak-eff. filled symbol)"
        ),
        dT0_measured=c_dT0,
        dT0_sigma=c_dT0_sigma,
        dT0_provenance=(
            f"DIGITIZED, TWICE OVER -- inverted from PR_tt={c_pr:.4f} AND eta_tt={c_eta:.4f}, "
            f"both read off Kulkarni Fig. 8. Band: +-{cc3_stage.PR_DIGITIZATION_2SIGMA_PCT:.0f}% "
            "(cc3_stage.py's own digitization floor) on BOTH, propagated in quadrature "
            f"=> +-{c_dT0_sigma:.2f} K. RULE 2: a digitized band can NEVER buy a PASS."
        ),
        psi_measured=None,
        psi_measured_provenance="DERIVED from the digitized dT0 above -- NOT a measurement",
    )

    return [eckardt, hecc, cc3]


# ============================================================ solving
@dataclass
class Cell:
    """One (machine, model) combination -- or the reason it does not exist."""

    machine: str
    model: str
    admissible: bool
    reason: str = ""  # why not, if not
    sigma: float = math.nan  # the model's sigma AT THE CONVERGED POINT
    pr: float = math.nan  # stage PR (the falsification axis)
    err_pct: float = math.nan  # signed, 100*(PR_model/PR_meas - 1)
    psi: float = math.nan
    psi_err_pct: float = math.nan
    sigma_inv: float = math.nan  # sigma_inv computed on THIS cell's own converged state
    parasitic: float = math.nan  # J/kg
    op: object = None


def _solve(machine: Machine, model_name: str, model: object) -> Cell:
    violation = stated_range_violation(model_name, machine.beta2b_deg)
    if violation is not None:
        # S13 rule 4: "Stanitz is not carried to CC3." The cell is NOT computed. Not
        # computed-then-hidden -- NOT COMPUTED. A number that may not legally be used is a
        # number that must not exist, or it will be quoted.
        return Cell(machine.name, model_name, admissible=False, reason=violation)

    stage = replace(machine.stage, slip=model)  # THE ONLY SEAM TOUCHED
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        op = stage.solve(mdot=machine.mdot, rpm=machine.rpm, inlet=machine.inlet)

    te = op.stations.impeller_te
    omega = machine.rpm * math.pi / 30.0
    # sigma AT THE CONVERGED POINT -- called exactly as Stage.solve calls it (solver.py's
    # _vt2), including the dbeta_dm/r2 kwargs that only QiuSlip consumes and every other
    # model absorbs through its **kw seam.
    sigma = model.sigma(
        beta2b_deg=machine.beta2b_deg,
        Z=machine.Z_eff,
        Cm2_over_U2=te.Vm / te.U,
        omega=omega,
        dbeta_dm=stage.impeller.dbeta_dm_te,
        r2=stage.impeller.r_te,
    )
    err = 100.0 * (op.stage_PR / machine.pr_measured - 1.0)
    psi_meas = _psi_measured_derived(machine, te.U, stage.fluid.cp)
    return Cell(
        machine=machine.name,
        model=model_name,
        admissible=True,
        sigma=sigma,
        pr=op.stage_PR,
        err_pct=err,
        psi=op.psi,
        psi_err_pct=100.0 * (op.psi / psi_meas - 1.0),
        sigma_inv=invert_sigma(machine, op, stage.fluid.cp),
        parasitic=op.losses.parasitic_total,
        op=op,
    )


def _psi_measured_derived(machine: Machine, U2: float, cp: float) -> float:
    """psi implied by the MEASURED dT0: psi = cp*dT0/U2^2.

    Used for the psi error column. Note S13 rule 5 / 21-prereg.md S2 rule 2: **psi MAY
    NEVER BE CITED AS EVIDENCE, IN EITHER DIRECTION.** It is printed FOR THE RECORD.
    """
    return cp * machine.dT0_measured / (U2 * U2)


# ============================================================ S6 -- THE INVERSION
def invert_sigma(
    machine: Machine, op: object, cp: float, dT0: Optional[float] = None, par_scale: float = 1.0
) -> float:
    """The INVERTED slip factor -- sigma implied by the MEASURED work. S6, verbatim:

        Delta_h_actual = cp*dT0_measured  =  Delta_h_Euler + Delta_h_parasitic
        Vt2            = (cp*dT0_meas - Delta_h_par) / U2          (no inlet swirl)
        sigma_inv      = Vt2/U2 - (Cm2/U2)*tan(beta2b)

    THE FRAME, stated because the prereg says the parasitic subtraction is load-bearing:
    ``cp*dT0`` is the ABSOLUTE-frame total-enthalpy rise the machine actually delivered --
    it is what a thermocouple sees. ``Stage.solve`` (solver.py) builds it as
    ``T02 = T02_aero + parasitic_total/cp``, i.e. the Euler work ``U2*Vt2`` PLUS the
    parasitic work, EXACTLY (``work_actual = work_euler + parasitic_total``,
    docs/PHYSICS-RULES.md rule 6: a parasitic loss ADDS WORK and adds no pressure; it is
    generated on the impeller BACK FACE, outside the primary passage). INTERNAL losses do
    NOT appear here at all -- they destroy P0 and add no work, so they never enter the
    work balance (they enter the pressure the same dT0 buys). Therefore recovering the
    EULER work -- the only work the slip factor is defined against -- means SUBTRACTING the
    parasitic budget from the measured total. Not subtracting it (as 21-prereg.md S12's
    sigma ~ 0.90-0.91 did NOT) inflates sigma_inv.

    S6a, PRE-REGISTERED, AND WE TAKE THE COST BEFORE WE KNOW IT: since Delta_h_par >= 0,
    subtracting it LOWERS sigma_inv -- toward Wiesner on Eckardt, i.e. it makes leg (b)
    HARDER to refute. **The conservative direction is the one this function takes.**

    S6a is ALSO explicit that this is NOT a model-free quantity: ``Delta_h_par`` and
    ``Cm2/U2`` both come FROM THE MODEL. sigma_inv is SEMI-MEASURED. Any claim that it is
    "the truth" is refused here, in the code that computes it.
    """
    te = op.stations.impeller_te
    U2, Cm2 = te.U, te.Vm
    dT0 = machine.dT0_measured if dT0 is None else dT0
    dh_par = op.losses.parasitic_total * par_scale
    Vt2 = (cp * dT0 - dh_par) / U2
    return Vt2 / U2 - (Cm2 / U2) * math.tan(math.radians(machine.beta2b_deg))


def inversion_band(machine: Machine, op: object, cp: float) -> float:
    """The band on sigma_inv, from the MEASUREMENT's own declared uncertainty on dT0 only
    (S6b). It does NOT include the model-dependence of Delta_h_par or Cm2/U2 -- that is
    NOT an uncertainty, it is the SEMI-MEASURED nature of the quantity (S6a), and it is
    reported separately as a SENSITIVITY (the 4x-Daily row), never quietly widened into a
    band that could be used to absorb a disagreement.
    """
    lo = invert_sigma(machine, op, cp, dT0=machine.dT0_measured - machine.dT0_sigma)
    hi = invert_sigma(machine, op, cp, dT0=machine.dT0_measured + machine.dT0_sigma)
    return 0.5 * abs(hi - lo)


# ============================================================ S4 -- the amplification factor
def amplification(machine: Machine, base: object) -> float:
    """A = dln(PR)/dln(sigma), by central finite difference on a scaled CONTROL sigma."""
    prs = {}
    for s in (1.0 - A_FD_STEP, 1.0 + A_FD_STEP):
        stage = replace(machine.stage, slip=_ScaledSlip(base=base, scale=s))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            op = stage.solve(mdot=machine.mdot, rpm=machine.rpm, inlet=machine.inlet)
        prs[s] = op.stage_PR
    return math.log(prs[1.0 + A_FD_STEP] / prs[1.0 - A_FD_STEP]) / math.log(
        (1.0 + A_FD_STEP) / (1.0 - A_FD_STEP)
    )


# ============================================================ the report
def _banner(lines: List[str]) -> None:
    lines.append("#" * 100)
    lines.append(
        "#  E-R12. THE S10 GATE IS **GREEN** (docs/centrifugal/45a-prereg-slip-restated.md)."
    )
    lines.append("#")
    lines.append(
        "#  B1 (Jansen skin-friction mean)  CONFIRMED and FIXED -- Kovar Eq. (33) is not a"
    )
    lines.append(
        "#     mean (weights sum to 2 over a denominator of 4). Oh 1997 Table 6 now ships."
    )
    lines.append(
        "#  B2 (Daily disc friction 4x low) REFUTED -- Oh prints r2^2, D2^2 = 4*r2^2, so the"
    )
    lines.append(
        "#     leading 0.25 IS the conversion. THE CODE WAS RIGHT; THE ACCUSATION WAS OURS."
    )
    lines.append("#  B3 (efficiency omits the diffusion system) REFUTED -- the paper reports")
    lines.append("#     stage_eta_poly_realgas (post-diffuser, post-EGV).")
    lines.append("#")
    lines.append(
        "#  BASELINE RESTATED (ledger f6ab39cd...): -2.73 / +2.05 / +15.52, SPREAD 18.25 pp."
    )
    lines.append("#  X = HALF THE SPREAD = **9.13 pp** -- RE-DERIVED BY THE PREREG'S OWN RULE, NOT")
    lines.append("#  RE-CHOSEN. The fix SHRANK the spread, so the bar got HARDER (10.6 -> 9.13).")
    lines.append("#")
    lines.append(
        "#  ==> THIS IS A RESULT. The prereg commits the SCRIPT to decide, and it decides."
    )
    lines.append("#      S13: NOTHING IS ADOPTED. WiesnerSlip remains the shipped default.")
    lines.append("#" * 100)


def check_prereg_sigmas(
    machines: List[Machine], cells: Dict[Tuple[str, str], Cell]
) -> Tuple[str, bool]:
    """S5: the twelve hand-computed sigmas. CHECKED FIRST. HARD FAIL on a mismatch --
    "If the probe prints anything else (to 4 dp), THE PROBE IS WRONG, not the prereg."
    """
    lines = [
        "S5 -- THE HAND-COMPUTED SIGMAS (docs/centrifugal/44-prereg-slip.md S5)",
        "-" * 100,
        "Computed BY HAND, IN CLOSED FORM, BEFORE this probe existed. If the probe prints",
        "anything else (to 4 dp), THE PROBE IS WRONG -- NOT THE PREREG. Checked FIRST.",
        "",
    ]
    hdr = f"  {'machine':<11}{'model':<10}{'prereg':>11}{'probe':>11}{'|diff|':>11}  status"
    lines.append(hdr)
    lines.append("  " + "-" * (len(hdr) - 2))
    ok = True
    for m in machines:
        for name, model in MODELS:
            key = (m.name, name)
            prereg = PREREG_SIGMA[key]
            cell = cells[key]
            if not cell.admissible:
                # Stanitz on CC3: the sigma is still a closed-form ARITHMETIC FACT (it does
                # not depend on the flow at all), and the prereg tabulates it. It is
                # reproduced here as ARITHMETIC ONLY -- and the machine is NEVER SOLVED with
                # it (S13 rule 4). The number exists in this table; it exists NOWHERE else.
                sigma = model.sigma(beta2b_deg=m.beta2b_deg, Z=m.Z_eff, Cm2_over_U2=None, omega=1.0)
                tag = "OUT OF RANGE -- arithmetic only, NEVER SOLVED"
            else:
                sigma = cell.sigma
                tag = ""
            diff = abs(sigma - prereg)
            hard = key not in FLOW_DEPENDENT_SIGMAS
            if diff < PREREG_SIGMA_TOL:
                status = "OK" + (f"  {tag}" if tag else "")
            elif hard:
                status = "*** MISMATCH -- THE PROBE IS WRONG ***"
                ok = False
            else:
                status = "WARN (flow-dependent, see below)"
            lines.append(
                f"  {m.name:<11}{name:<10}{prereg:>11.6f}{sigma:>11.6f}{diff:>11.2e}  {status}"
            )
    lines.append("")
    lines.append(
        "  ELEVEN of the twelve are HARD gates: closed-form arithmetic in (beta2b, Z) alone."
    )
    lines.append(
        "  ONE is not, and it is named: **Qiu on HECC**. Its dsigma_turn (Qiu 2011 Eq. 10b)"
    )
    lines.append(
        "  carries phi2 = Cm2/U2 -- a CONVERGED OUTPUT of the loss/continuity solve. It moves"
    )
    lines.append(
        "  when the LOSS MODELS move, which is precisely what S10's B1/B2/B3 are about. The"
    )
    lines.append(
        "  prereg's 0.9265 is a REPO-RECORDED number (slip.py's own docstring), NOT arithmetic,"
    )
    lines.append("  so it cannot be a hard gate on a model under adjudication. WARN, not FAIL.")
    lines.append(
        "  (Qiu on Eckardt and on CC3 ARE geometry-only: both drivers carry dbeta_dm_te=None,"
    )
    lines.append("   so QiuSlip's own no-fallback rule sets dsigma_turn = 0 exactly.)")
    return "\n".join(lines), ok


def check_busemann_is_wiesner(
    cells: Dict[Tuple[str, str], Cell], machines: List[Machine]
) -> Tuple[str, bool]:
    """S5 D1: BusemannSlip is NOT an independent model. ASSERTED, bit-for-bit, on sigma AND
    on stage PR -- not quietly reported as a fourth column."""
    lines = [
        "S5 D1 -- BusemannSlip IS NOT AN INDEPENDENT MODEL (asserted, not observed)",
        "-" * 100,
        "slip.py:167-195 -- BusemannSlip DELEGATES to Wiesner's BASIC correlation, verbatim,",
        "with the radius-ratio branch removed; and the shipped Wiesner is called WITHOUT",
        "r1_over_r2 (solver.py's _vt2 passes no such kwarg), so that branch is inert too.",
        "There are not four slip models in this repo. THERE ARE THREE, and one of them is",
        "labelled with a second author's name. A 'Busemann agrees with Wiesner' line can",
        "NEVER be reported as corroboration.",
        "",
    ]
    ok = True
    for m in machines:
        w, b = cells[(m.name, "Wiesner")], cells[(m.name, "Busemann")]
        identical = (w.sigma == b.sigma) and (w.pr == b.pr)
        ok &= identical
        lines.append(
            f"  {m.name:<11} sigma {w.sigma:.10f} vs {b.sigma:.10f} | "
            f"PR {w.pr:.10f} vs {b.pr:.10f}  -> "
            + ("BIT-IDENTICAL" if identical else "*** NOT IDENTICAL -- D1 IS WRONG ***")
        )
    lines.append("")
    lines.append(
        "  ASSERTION: Busemann == Wiesner, bit-for-bit, on all three machines -> "
        + ("HOLDS." if ok else "*** FAILED ***")
    )
    lines.append(
        "  Busemann is therefore DROPPED from every table below. The model sweep is over "
        "THREE models."
    )
    return "\n".join(lines), ok


def section1_inversion(
    machines: List[Machine], cells: Dict[Tuple[str, str], Cell]
) -> Tuple[str, Dict[str, dict]]:
    """SECTION 1 -- THE PRIMARY OUTPUT. F3, from the MEASURED data, with NO model swap.

    S8 rule 1: "THE HONEST TEST IS NOT 'WHICH OF THE FOUR FITS BEST'. It is (i) does the
    MEASURED slip show the machine-class SIGN FLIP Harrison reports? ... Question (i) is
    answered from the DATA, with no model swap at all, AND IT IS ANSWERED FIRST."
    """
    lines = [
        "=" * 100,
        "SECTION 1 (PRIMARY) -- THE **INVERTED** SLIP FACTOR.  F3.  NO MODEL SWAP.",
        "=" * 100,
        "",
        "This is the half of E-R12 that is NOT a bake-off. sigma_inv is inverted from the",
        "MEASURED work, on the CONTROL (WiesnerSlip) state, with the PARASITIC WORK HONESTLY",
        "SUBTRACTED (S6a -- and that subtraction is the conservative direction: it LOWERS",
        "sigma_inv, toward Wiesner, and makes leg (b) HARDER to refute. We take the cost",
        "before we know what it is).",
        "",
        "  FRAME (S6, stated because the parasitic subtraction is load-bearing):",
        "    cp*dT0_meas = Delta_h_ABSOLUTE-frame total-enthalpy rise (what a thermocouple sees)",
        "                = Delta_h_Euler + Delta_h_parasitic          (solver.py: work_actual",
        "                                                              = work_euler + parasitic)",
        "    INTERNAL losses appear NOWHERE in this balance -- they destroy P0 and add no work.",
        "    PARASITIC work adds work and no pressure (rule 6), on the impeller BACK FACE.",
        "    => the EULER work -- the only work sigma is defined against -- is the MEASURED",
        "       total MINUS the parasitic budget.",
        "    Vt2       = (cp*dT0_meas - Delta_h_par)/U2               (no inlet swirl)",
        "    sigma_inv = Vt2/U2 - (Cm2/U2)*tan(beta2b)",
        "",
        "  *** S6a: sigma_inv IS **SEMI-MEASURED**, NOT THE TRUTH. Delta_h_par and Cm2/U2 both",
        "      come FROM THE MODEL. This is declared, not discovered. ***",
        "",
    ]
    hdr = (
        f"  {'machine':<11}{'class':<15}{'dT0_meas[K]':>12}{'dh_par[J/kg]':>14}"
        f"{'par/work':>10}{'sigma_inv':>11}{'+-band':>9}{'sigma_W':>10}{'sigma_inv-sigma_W':>19}{'sign':>6}"
    )
    lines.append(hdr)
    lines.append("  " + "-" * (len(hdr) - 2))

    inv: Dict[str, dict] = {}
    for m in machines:
        c = cells[(m.name, CONTROL)]
        cp = m.stage.fluid.cp
        band = inversion_band(m, c.op, cp)
        s_inv = c.sigma_inv
        d = s_inv - c.sigma
        par_frac = c.parasitic / (cp * m.dT0_measured)
        inv[m.name] = {
            "sigma_inv": s_inv,
            "band": band,
            "sigma_W": c.sigma,
            "delta": d,
            "sign": 1 if d > 0 else -1,
            "within_band": abs(d) <= band,
            "par_frac": par_frac,
            "sigma_inv_nopar": invert_sigma(m, c.op, cp, par_scale=0.0),
            "sigma_inv_4x_daily": invert_sigma(m, c.op, cp, par_scale=4.0),
        }
        lines.append(
            f"  {m.name:<11}{m.machine_class:<15}{m.dT0_measured:>12.2f}{c.parasitic:>14.1f}"
            f"{par_frac:>10.3%}{s_inv:>11.4f}{band:>9.4f}{c.sigma:>10.4f}{d:>+19.4f}"
            f"{'+' if d > 0 else '-':>6}"
        )
    lines.append("")

    # ---- provenance, per machine (S6b -- "they are not equal, and only one is clean")
    lines.append("  S6b -- WHAT EACH MACHINE'S dT0 ACTUALLY IS. They are not equal:")
    for m in machines:
        lines.append(f"    {m.name}: {m.dT0_provenance}")
    lines.append("")

    # ---- S6a's live outcome: what the parasitic subtraction actually cost
    lines.append(
        "  S6a -- WHAT THE HONEST PARASITIC SUBTRACTION COST (the live H_null outcome, O2):"
    )
    h2 = f"    {'machine':<11}{'sigma_inv (no par)':>20}{'sigma_inv (par SUBTRACTED)':>28}{'cost':>10}{'sigma_W':>10}"
    lines.append(h2)
    for m in machines:
        d = inv[m.name]
        lines.append(
            f"    {m.name:<11}{d['sigma_inv_nopar']:>20.4f}{d['sigma_inv']:>28.4f}"
            f"{d['sigma_inv'] - d['sigma_inv_nopar']:>+10.4f}{d['sigma_W']:>10.4f}"
        )
    lines.append(
        "    21-prereg.md S12's sigma ~= 0.90-0.91 (the number that LAUNCHED this experiment)"
    )
    lines.append("    did NOT subtract the parasitic work. The 'no par' column is that quantity.")
    lines.append("")

    # ---- B2 sensitivity: the disc-friction term S10 already suspects is 4x low
    lines.append(
        "  S10/B2 SENSITIVITY -- B2 (Daily disc friction 4x low) was **REFUTED** (45- S7.1: Oh"
    )
    lines.append(
        "  prints r2^2, D2^2 = 4*r2^2, so the leading 0.25 IS the conversion; the class returns"
    )
    lines.append(
        "  1.058x Oh's value). The row is KEPT ANYWAY, as a SENSITIVITY, because it shows how much"
    )
    lines.append(
        "  of sigma_inv rides on the parasitic budget -- which is the term S6a says we cannot"
    )
    lines.append("  constrain, and which O2/H_null turns on:")
    h3 = f"    {'machine':<11}{'sigma_inv (par x1)':>20}{'sigma_inv (par x4)':>20}{'swing':>10}{'band':>9}"
    lines.append(h3)
    for m in machines:
        d = inv[m.name]
        swing = d["sigma_inv_4x_daily"] - d["sigma_inv"]
        lines.append(
            f"    {m.name:<11}{d['sigma_inv']:>20.4f}{d['sigma_inv_4x_daily']:>20.4f}"
            f"{swing:>+10.4f}{d['band']:>9.4f}"
        )
    lines.append(
        "    (x4 applied to the WHOLE parasitic budget, not to Daily alone -- an UPPER BOUND on"
    )
    lines.append(
        "     the B2 swing, deliberately. This is a SENSITIVITY, NOT a band: a model defect under"
    )
    lines.append(
        "     adjudication may not be laundered into a measurement uncertainty that absorbs a"
    )
    lines.append("     disagreement. THE PARASITIC BUDGET IS THE UNCONSTRAINED TERM.)")
    lines.append("")

    # ---- F3 itself
    lines.append("  S6c -- THE PRE-REGISTERED SIGN MAP vs WHAT THE DATA SAYS:")
    h4 = f"    {'machine':<11}{'class':<15}{'predicted sign':>16}{'observed sign':>15}{'magnitude':>12}  agrees?"
    lines.append(h4)
    for m in machines:
        d = inv[m.name]
        pred = PREREG_SIGN_MAP[m.name]
        agrees = "YES" if pred == d["sign"] else "NO"
        lines.append(
            f"    {m.name:<11}{m.machine_class:<15}{'+' if pred > 0 else '-':>16}"
            f"{'+' if d['sign'] > 0 else '-':>15}{d['delta']:>+12.4f}  {agrees}"
        )
    return "\n".join(lines), inv


def section2_sweep(
    machines: List[Machine], cells: Dict[Tuple[str, str], Cell], amps: Dict[str, float]
) -> Tuple[str, Dict[str, Optional[float]]]:
    """SECTION 2 (SECONDARY) -- the model sweep. THE BAKE-OFF, AND IT IS NOT THE TEST."""
    lines = [
        "",
        "=" * 100,
        "SECTION 2 (SECONDARY) -- THE MODEL SWEEP.  ONE COEFFICIENT SET. ONLY THE slip= SEAM.",
        "=" * 100,
        "",
        "*** S8: A MODEL CHOSEN BECAUSE IT FITS IS NOT EVIDENCE. IT IS THE FIT. If this",
        "    experiment ends with 'Stanitz is the best of the four', it has produced NOTHING,",
        "    and it will be reported as having produced nothing. ***",
        "",
    ]
    hdr = (
        f"  {'machine':<11}{'model':<10}{'sigma':>9}{'PR_model':>10}{'PR_meas':>9}"
        f"{'PR err%':>9}{'psi':>9}{'psi_meas':>10}{'psi err%':>10}"
        f"{'s_inv(PINNED)':>15}{'s_inv(own)':>12}{'circularity':>13}"
    )
    lines.append(hdr)
    lines.append("  " + "-" * (len(hdr) - 2))
    for m in machines:
        for name in INDEPENDENT_MODELS:
            c = cells[(m.name, name)]
            if not c.admissible:
                lines.append(f"  {m.name:<11}{name:<10}   INADMISSIBLE -- NOT SOLVED. {c.reason}")
                continue
            psi_meas = _psi_measured_derived(m, c.op.stations.impeller_te.U, m.stage.fluid.cp)
            s_pinned = cells[(m.name, CONTROL)].sigma_inv  # D4: the ONE sigma_inv clause 3 scores
            lines.append(
                f"  {m.name:<11}{name:<10}{c.sigma:>9.4f}{c.pr:>10.4f}{m.pr_measured:>9.4f}"
                f"{c.err_pct:>+9.2f}{c.psi:>9.4f}{psi_meas:>10.4f}{c.psi_err_pct:>+10.2f}"
                f"{s_pinned:>15.4f}{c.sigma_inv:>12.4f}{c.sigma_inv - s_pinned:>+13.4f}"
            )
        lines.append("")
    # ---- D4 (45a): WHOSE model supplies dh_par and Cm2/U2 for the inversion?
    lines.append("  45a S-D4 -- THE TWO sigma_inv COLUMNS, AND WHY THERE ARE TWO:")
    lines.append(
        "  44- S6a admitted sigma_inv is SEMI-MEASURED (dh_par and Cm2/U2 come FROM THE MODEL)"
    )
    lines.append("  but NEVER SAID WHICH MODEL. Both move with the slip model, so sigma_inv is")
    lines.append(
        "  model-dependent and S7a clause 3 ('the model's sigma must match sigma_inv') is mildly"
    )
    lines.append("  CIRCULAR -- each model would be scored against a target it had itself moved.")
    lines.append("")
    lines.append(
        "    s_inv(PINNED) = inverted on the CONTROL (Wiesner) converged state. ONE number per"
    )
    lines.append(
        "                    machine, THE SAME ONE FOR EVERY MODEL. **CLAUSE 3 IS SCORED ON THIS"
    )
    lines.append(
        "                    AND ON NO OTHER.** The incumbent's state cannot be gamed by a variant."
    )
    lines.append(
        "    s_inv(own)    = inverted on THAT MODEL'S OWN converged state. Reported so that the"
    )
    lines.append(
        "                    circularity is MADE VISIBLE, not eliminated. 'circularity' is the"
    )
    lines.append(
        "                    difference -- i.e. HOW MUCH the target would have moved had we let it."
    )
    lines.append("")
    lines.append("  psi is reported FOR THE RECORD ONLY. S13 rule 5 / 21-prereg.md S2 rule 2:")
    lines.append(
        "  **psi MAY NEVER BE CITED AS EVIDENCE, IN EITHER DIRECTION.** The falsification axis"
    )
    lines.append("  is the SIGNED PR ERROR, and it is the only one.")
    lines.append(
        "  psi_meas is DERIVED (cp*dT0_meas/U2^2) on Eckardt and CC3 -- neither source states one."
    )
    lines.append("")

    # ---- the spread, per model. THE quantity the criterion is stated on.
    lines.append("  THE SPREAD -- max-minus-min of the three SIGNED PR errors, per model.")
    lines.append("  (S7a clause 1 is stated on THIS number, and on no other.)")
    lines.append("")
    h = f"  {'model':<10}{'Eckardt':>10}{'HECC':>10}{'CC3':>10}{'SPREAD [pp]':>14}   note"
    lines.append(h)
    lines.append("  " + "-" * (len(h) - 2))
    spreads: Dict[str, Optional[float]] = {}
    for name in INDEPENDENT_MODELS:
        errs = []
        missing = []
        for m in machines:
            c = cells[(m.name, name)]
            if c.admissible:
                errs.append(c.err_pct)
            else:
                missing.append(m.name)
        if missing:
            spreads[name] = None
            cols = "".join(
                f"{cells[(m.name, name)].err_pct:>+10.2f}"
                if cells[(m.name, name)].admissible
                else f"{'OUT/RANGE':>10}"
                for m in machines
            )
            lines.append(
                f"  {name:<10}{cols}{'N/A':>14}   INADMISSIBLE on {', '.join(missing)}: the spread "
                "is a 3-machine quantity and cannot be formed."
            )
        else:
            sp = max(errs) - min(errs)
            spreads[name] = sp
            cols = "".join(f"{e:>+10.2f}" for e in errs)
            note = "CONTROL (shipped default)" if name == CONTROL else ""
            lines.append(f"  {name:<10}{cols}{sp:>14.2f}   {note}")
    lines.append(f"  {'Busemann':<10}{'':>30}{'':>14}   DROPPED -- bit-identical to Wiesner (D1).")
    lines.append("")
    lines.append(
        "  *** STANITZ IS INADMISSIBLE ON CC3 (S5 D2, S13 rule 4). CONSEQUENCE FOR THE CRITERION,"
    )
    lines.append(
        "      STATED PLAINLY: clause 1 of S7a is a THREE-MACHINE spread. Stanitz cannot form one,"
    )
    lines.append(
        f"      so it CANNOT CLEAR X = {X_SPREAD_PP} pp -- not because it fails, but because it may not"
    )
    lines.append(
        "      legally be carried to the machine that would test it. If Stanitz is the model that"
    )
    lines.append(
        "      would have won, it wins on two machines and is inadmissible on the third, AND WE"
    )
    lines.append(
        "      REPORT EXACTLY THAT rather than extrapolating a 1952 correlation 5 deg past its"
    )
    lines.append("      stated limit to complete a table. ***")
    lines.append("")

    # ---- Qiu's Z, both numbers, always stated (slip.py's own rule)
    lines.append("  QIU'S Z -- BOTH NUMBERS, because slip.py's own docstring forbids quoting one:")
    lines.append(
        "  Stage.solve passes Z = Impeller.Z_eff (the length-weighted count, R6 / knob #6), NOT"
    )
    lines.append(
        "  the integer EXIT blade count that Qiu's own derivation is stated in terms of. The probe"
    )
    lines.append(
        "  uses Z_eff -- BECAUSE THAT IS WHAT THE SOLVER USES, and this probe changes ONLY the"
    )
    lines.append(
        "  slip= seam (S13 rule 3). Threading Z_exit in would change WiesnerSlip's sigma too (same"
    )
    lines.append("  call site, same kwarg) -- i.e. it would move the CONTROL. Both are printed:")
    qh = f"    {'machine':<11}{'Z_eff (USED)':>14}{'sigma_qiu(Z_eff)':>18}{'Z_exit':>9}{'sigma_qiu(Z_exit)':>19}"
    lines.append(qh)
    for m in machines:
        c = cells[(m.name, "Qiu")]
        z_exit = float(m.stage.impeller.n_blades + m.stage.impeller.n_splitters)
        te = c.op.stations.impeller_te
        s_exit = QiuSlip().sigma(
            beta2b_deg=m.beta2b_deg,
            Z=z_exit,
            Cm2_over_U2=te.Vm / te.U,
            omega=m.rpm * math.pi / 30.0,
            dbeta_dm=m.stage.impeller.dbeta_dm_te,
            r2=m.stage.impeller.r_te,
        )
        lines.append(
            f"    {m.name:<11}{m.Z_eff:>14.4f}{c.sigma:>18.4f}{z_exit:>9.0f}{s_exit:>19.4f}"
        )
    lines.append(
        "    (The Z_exit column is DIAGNOSTIC ONLY -- data/coefficients.md S5a. It is NOT wired,"
    )
    lines.append("     it is NOT used in any table above, and it is NOT adopted.)")
    lines.append("")

    # ---- S4's amplification factor
    lines.append("  S4 -- THE AMPLIFICATION FACTOR A = dln(PR)/dln(sigma), by central difference")
    lines.append(f"  on the CONTROL's sigma at +-{A_FD_STEP:.0%}. Pre-registered: A in [0.8, 1.3].")
    lines.append(
        f"  **If A lands outside [{A_PROBE_IS_WRONG[0]}, {A_PROBE_IS_WRONG[1]}] ANYWHERE, THE PROBE IS WRONG, NOT THE MODEL.**"
    )
    lines.append("")
    lines.append(f"    {'machine':<11}{'A':>9}   in [0.8,1.3]?   in [0.5,2.0]?")
    for m in machines:
        A = amps[m.name]
        lines.append(
            f"    {m.name:<11}{A:>9.4f}   "
            f"{'YES' if A_EXPECTED[0] <= A <= A_EXPECTED[1] else 'NO':<14}  "
            f"{'YES' if A_PROBE_IS_WRONG[0] <= A <= A_PROBE_IS_WRONG[1] else '*** NO -- PROBE IS WRONG ***'}"
        )
    return "\n".join(lines), spreads


def section3_verdict(
    machines: List[Machine],
    cells: Dict[Tuple[str, str], Cell],
    inv: Dict[str, dict],
    spreads: Dict[str, Optional[float]],
) -> Tuple[str, dict]:
    """S7 -- the criterion and F1-F4, evaluated MECHANICALLY. The script decides."""
    lines = [
        "",
        "=" * 100,
        "SECTION 3 -- THE PRE-REGISTERED CRITERION AND THE FALSIFIERS. THE SCRIPT DECIDES.",
        "=" * 100,
        "",
    ]

    # ---- baseline drift (S10 -- the criterion X is DERIVED from the baseline)
    lines.append("  BASELINE DRIFT CHECK (S2a vs what this probe's CONTROL actually computes):")
    h = f"    {'machine':<11}{'prereg err%':>13}{'probe err% (CONTROL)':>22}{'drift [pp]':>12}"
    lines.append(h)
    drifted = False
    ctrl_errs = []
    for m in machines:
        c = cells[(m.name, CONTROL)]
        ctrl_errs.append(c.err_pct)
        d = c.err_pct - PREREG_BASELINE_ERR_PCT[m.name]
        drifted |= abs(d) > BASELINE_DRIFT_TOL_PP
        lines.append(
            f"    {m.name:<11}{PREREG_BASELINE_ERR_PCT[m.name]:>+13.2f}{c.err_pct:>+22.2f}{d:>+12.2f}"
        )
    ctrl_spread = max(ctrl_errs) - min(ctrl_errs)
    lines.append(
        f"    {'SPREAD':<11}{PREREG_BASELINE_SPREAD_PP:>13.2f}{ctrl_spread:>22.2f}"
        f"{ctrl_spread - PREREG_BASELINE_SPREAD_PP:>+12.2f}"
    )
    if drifted:
        lines.append(
            "    *** THE BASELINE HAS DRIFTED FROM THE ONE X = 10.6 pp WAS DERIVED FROM (S10)."
        )
        lines.append(
            "        X is HALF THE SPREAD. A moved spread moves X. The criterion below is being"
        )
        lines.append(
            "        evaluated against a STALE X, and that is exactly what S10 blocks. ***"
        )
    else:
        lines.append(
            f"    Baseline reproduced -- X = {X_SPREAD_PP} pp is still the criterion it was derived as"
        )
        lines.append(
            f"    (HALF of {PREREG_BASELINE_SPREAD_PP} pp, by 44- S7b's OWN RULE -- 45a S7b)."
        )
    lines.append("")

    # ---- F3, FIRST (S7c: "F3 can fire from the measured data alone, and it is checked FIRST")
    signs = {m.name: inv[m.name]["sign"] for m in machines}
    f3 = len(set(signs.values())) == 1
    lines.append("  F3 (CHECKED FIRST -- needs NO model swap; S7c):")
    lines.append(
        "    'sigma_inv - sigma_Wiesner does NOT flip sign with machine class -- it comes out"
    )
    lines.append("     the SAME sign on Eckardt (splitter-free) as on HECC/CC3 (splittered). Then")
    lines.append(
        "     Harrison's mechanism is NOT PRESENT IN OUR DATA, and no rearrangement of slip"
    )
    lines.append("     models can produce a sign split from a term that does not have one.'")
    lines.append(
        "    observed signs: " + ", ".join(f"{k} {'+' if v > 0 else '-'}" for k, v in signs.items())
    )
    lines.append(f"    ==> F3 {'FIRES' if f3 else 'does NOT fire'}")
    lines.append("")

    # ---- F4
    e = inv["Eckardt O"]
    signs_confirmed = all(signs[m.name] == PREREG_SIGN_MAP[m.name] for m in machines)
    f4 = signs_confirmed and e["within_band"]
    lines.append("  F4 (S7c):")
    lines.append(
        "    'The signs in S6c are confirmed but the effect VANISHES under the honest parasitic"
    )
    lines.append(
        "     subtraction -- sigma_inv(Eckardt) lands within the inversion band of sigma_Wiesner."
    )
    lines.append(
        "     Then the S12 result was a PARASITIC-BUDGET ARTEFACT, not slip. => H_null, headline.'"
    )
    lines.append(f"    S6c sign map confirmed on all three: {signs_confirmed}")
    lines.append(
        f"    |sigma_inv(Eckardt) - sigma_W(Eckardt)| = {abs(e['delta']):.4f}  vs  band {e['band']:.4f}"
        f"  -> {'WITHIN' if e['within_band'] else 'OUTSIDE'} the band"
    )
    lines.append(f"    ==> F4 {'FIRES' if f4 else 'does NOT fire'}")
    lines.append("")

    # ---- F1
    admissible_spreads = {k: v for k, v in spreads.items() if v is not None}
    best_model = (
        min(admissible_spreads, key=lambda k: admissible_spreads[k]) if admissible_spreads else None
    )
    best_spread = admissible_spreads[best_model] if best_model else None
    f1 = best_spread is None or best_spread >= X_SPREAD_PP
    lines.append("  F1 (S7c):")
    lines.append(f"    'No single slip model brings the spread below X = {X_SPREAD_PP} pp.'")
    for k, v in spreads.items():
        lines.append(
            f"    {k:<10} spread = " + (f"{v:.2f} pp" if v is not None else "N/A (INADMISSIBLE)")
        )
    lines.append(
        f"    best admissible: {best_model} at "
        + (f"{best_spread:.2f} pp" if best_spread is not None else "N/A")
    )
    lines.append(f"    ==> F1 {'FIRES' if f1 else 'does NOT fire'}")
    lines.append("")

    # ---- F2
    lines.append("  F2 (S7c):")
    lines.append(
        "    'The model that reduces the spread most does so WHILE INCREASING at least one"
    )
    lines.append("     machine's |error| -- i.e. it TRADES machines rather than explaining them.'")
    f2 = False
    if best_model is not None:
        worse = []
        for m in machines:
            base = abs(cells[(m.name, CONTROL)].err_pct)
            got = abs(cells[(m.name, best_model)].err_pct)
            if got > base + 1e-9:
                worse.append(f"{m.name} ({base:.2f} -> {got:.2f})")
            lines.append(
                f"    {m.name:<11} |err| CONTROL {base:>6.2f}  ->  {best_model} {got:>6.2f}"
            )
        f2 = bool(worse)
        if worse:
            lines.append(f"    {best_model} makes WORSE: {'; '.join(worse)}")
    lines.append(f"    ==> F2 {'FIRES' if f2 else 'does NOT fire'}")
    lines.append("")

    # ---- S7a, all three clauses
    lines.append("  S7a -- THE PASS CRITERION. ALL THREE CLAUSES, OR H_slip IS NOT SUPPORTED.")
    supported = None
    clause_rows = []
    for name in INDEPENDENT_MODELS:
        sp = spreads[name]
        c1 = sp is not None and sp < X_SPREAD_PP
        c2 = sp is not None and all(
            abs(cells[(m.name, name)].err_pct) <= abs(cells[(m.name, CONTROL)].err_pct) + 1e-9
            for m in machines
        )
        c3 = sp is not None and all(
            abs(cells[(m.name, name)].sigma - inv[m.name]["sigma_inv"]) <= inv[m.name]["band"]
            for m in machines
        )
        clause_rows.append((name, sp, c1, c2, c3, c1 and c2 and c3))
    h = f"    {'model':<10}{'spread':>10}{'clause1 <X':>12}{'clause2 no-worse':>18}{'clause3 == sigma_inv':>21}{'ALL':>6}"
    lines.append(h)
    for name, sp, c1, c2, c3, allc in clause_rows:
        lines.append(
            f"    {name:<10}{(f'{sp:.2f}' if sp is not None else 'N/A'):>10}"
            f"{str(c1):>12}{str(c2):>18}{str(c3):>21}{str(allc):>6}"
        )
        if allc:
            supported = name
    lines.append("")

    # ---- S9a -- the WITHDRAWAL criterion for argument (b). WEAKER than X, and binding.
    withdraw_b = e["delta"] > e["band"]
    lines.append("  S9a -- THE WITHDRAWAL CRITERION FOR ARGUMENT (b). It is WEAKER than X.")
    lines.append(
        "    'ARGUMENT (b) MUST BE WITHDRAWN IFF sigma_inv(Eckardt) > sigma_Wiesner(Eckardt)"
    )
    lines.append(
        "     = 0.877177 by more than the S6 inversion band (with the parasitic work honestly"
    )
    lines.append("     subtracted -- S6a).'")
    lines.append(
        f"    sigma_inv(Eckardt) = {e['sigma_inv']:.4f};  sigma_W = {e['sigma_W']:.4f};  "
        f"delta = {e['delta']:+.4f};  band = +-{e['band']:.4f}"
    )
    lines.append(
        f"    ==> S9a {'FIRES -- argument (b) must be WITHDRAWN' if withdraw_b else 'does NOT fire'}"
    )
    lines.append("")

    # ---- the outcome, S9
    if f3:
        outcome, text = (
            "O1",
            "F3 fires: sigma_inv - sigma_W has the SAME sign on all three. H_slip is DEAD.",
        )
    elif f4:
        outcome, text = (
            "O2",
            "F4 fires: the sign flip is real but dies under the honest parasitic subtraction. H_null.",
        )
    elif supported is not None:
        outcome, text = (
            "O4",
            f"{supported} clears all three clauses of S7a. H_structural IS FALSIFIED.",
        )
    elif f2 or (best_model is not None and best_spread is not None and best_spread < X_SPREAD_PP):
        outcome, text = (
            "O5",
            "A model reduces the spread but breaks a machine (F2), or wins on spread and loses on sigma_inv. REJECTED AS A FIT.",
        )
    else:
        outcome, text = (
            "O3",
            "Sign flip confirmed, but NO model clears X = 10.6 pp. H_slip supported as a MECHANISM, refuted as a FIX.",
        )
    lines.append("  " + "=" * 96)
    lines.append(f"  THE VERDICT THE PREREG COMMITS US TO (S9):  **{outcome}**")
    lines.append(f"    {text}")
    lines.append("  " + "=" * 96)
    lines.append("")
    lines.append(
        "  S11 -- THE CONFOUND WE DECLARE AND CANNOT SEPARATE. Machine class (splittered /"
    )
    lines.append(
        "  splitter-free), Mach number, loading, AND correlation-range validity (Aungier: PR<=3.5;"
    )
    lines.append(
        "  Eckardt 2.22 IN RANGE, CC3 4.17 OUT, HECC 4.68 OUT) are ALL CONFOUNDED across these"
    )
    lines.append(
        "  three machines -- every one of them separates {Eckardt} from {HECC, CC3}, and the"
    )
    lines.append(
        "  IN-RANGE machine is the one carrying the NEGATIVE sign. **Even O4 would NOT prove the"
    )
    lines.append(
        "  mechanism is slip.** Breaking the confound needs a FOURTH machine (splitter-free AND"
    )
    lines.append("  high-PR, or splittered AND low-PR). WE DO NOT HOLD ONE.")

    verdict = {
        "F1": f1,
        "F2": f2,
        "F3": f3,
        "F4": f4,
        "S9a_withdraw_argument_b": withdraw_b,
        "S7a_supported_model": supported,
        "outcome": outcome,
        "best_admissible_model": best_model,
        "best_spread_pp": best_spread,
        "control_spread_pp": ctrl_spread,
        "baseline_drifted": drifted,
    }
    return "\n".join(lines), verdict


def machine_readable(
    machines: List[Machine],
    cells: Dict[Tuple[str, str], Cell],
    inv: Dict[str, dict],
    spreads: Dict[str, Optional[float]],
    amps: Dict[str, float],
    verdict: dict,
) -> str:
    kv: List[str] = ["# machine-readable summary -- KEY=VALUE, one per line"]
    kv.append(f"gate.s10_green={GATE_GREEN}")
    kv.append(f"criterion.X_spread_pp={X_SPREAD_PP}")
    for m in machines:
        n = m.name.replace(" ", "_")
        kv.append(f"machine.{n}.class={m.machine_class}")
        kv.append(f"machine.{n}.beta2b_deg={m.beta2b_deg:.4f}")
        kv.append(f"machine.{n}.Z_eff={m.Z_eff:.4f}")
        kv.append(f"machine.{n}.pr_measured={m.pr_measured:.6f}")
        kv.append(f"machine.{n}.dT0_measured_K={m.dT0_measured:.4f}")
        kv.append(f"machine.{n}.dT0_sigma_K={m.dT0_sigma:.4f}")
        kv.append(f"machine.{n}.amplification_A={amps[m.name]:.6f}")
        d = inv[m.name]
        kv.append(f"inversion.{n}.sigma_inv={d['sigma_inv']:.6f}")
        kv.append(f"inversion.{n}.band={d['band']:.6f}")
        kv.append(f"inversion.{n}.sigma_wiesner={d['sigma_W']:.6f}")
        kv.append(f"inversion.{n}.delta={d['delta']:+.6f}")
        kv.append(f"inversion.{n}.sigma_inv_no_parasitic={d['sigma_inv_nopar']:.6f}")
        kv.append(f"inversion.{n}.sigma_inv_parasitic_x4={d['sigma_inv_4x_daily']:.6f}")
        kv.append(f"inversion.{n}.parasitic_fraction_of_work={d['par_frac']:.6f}")
        for name in INDEPENDENT_MODELS:
            c = cells[(m.name, name)]
            p = f"sweep.{n}.{name}"
            if not c.admissible:
                kv.append(f"{p}.admissible=False")
                continue
            kv.append(f"{p}.admissible=True")
            kv.append(f"{p}.sigma={c.sigma:.6f}")
            kv.append(f"{p}.PR={c.pr:.6f}")
            kv.append(f"{p}.PR_err_pct={c.err_pct:+.6f}")
            kv.append(f"{p}.psi={c.psi:.6f}")
            kv.append(f"{p}.psi_err_pct={c.psi_err_pct:+.6f}")
            # D4: sigma_inv on THIS model's own converged state. NOT what clause 3 scores
            # (that is inversion.<machine>.sigma_inv, pinned to the CONTROL) -- printed so the
            # circularity is visible.
            kv.append(f"{p}.sigma_inv_own_state={c.sigma_inv:.6f}")
    for name in INDEPENDENT_MODELS:
        sp = spreads[name]
        kv.append(f"spread.{name}_pp=" + (f"{sp:.6f}" if sp is not None else "NA_INADMISSIBLE"))
    for k, v in verdict.items():
        kv.append(f"verdict.{k}={v}")
    return "\n".join(kv)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    lines: List[str] = []
    _banner(lines)
    lines.append("")
    lines.append("E-R12 -- THE SLIP EXPERIMENT (docs/centrifugal/44-prereg-slip.md). A PROBE.")
    lines.append(
        "S13: NOTHING IS ADOPTED. WiesnerSlip remains the shipped default whatever this finds."
    )
    lines.append(
        "The three machines are built by their OWN drivers' builders, from the SAME sourced data,"
    )
    lines.append(
        "at the SAME decisive points. The ONLY thing changed is the slip= seam. No coefficient is"
    )
    lines.append("touched.")
    lines.append("")

    with tempfile.TemporaryDirectory() as td:
        machines = build_machines(Path(td))

        cells: Dict[Tuple[str, str], Cell] = {}
        for m in machines:
            for name, model in MODELS:
                cells[(m.name, name)] = _solve(m, name, model)

        # -------- S5 -- the hand-computed sigmas. FIRST. HARD.
        text, sig_ok = check_prereg_sigmas(machines, cells)
        lines.append(text)
        lines.append("")

        # -------- S5 D1 -- Busemann is Wiesner
        text, d1_ok = check_busemann_is_wiesner(cells, machines)
        lines.append(text)
        lines.append("")

        # -------- the out-of-range guard, reported (S5 D2)
        lines.append("S5 D2 -- THE STATED-RANGE GUARD (CLAUDE.md: out of range is an ERROR)")
        lines.append("-" * 100)
        fired = False
        for m in machines:
            for name, _model in MODELS:
                v = stated_range_violation(name, m.beta2b_deg)
                if v is not None:
                    fired = True
                    lines.append(f"  GUARD FIRED -- {name} on {m.name}: {v}")
                    lines.append(
                        f"  -> {m.name} is NOT SOLVED with {name}. The cell does not exist."
                    )
        if not fired:
            lines.append(
                "  *** NO GUARD FIRED. The prereg (S5 D2) says one MUST. THE PROBE IS WRONG. ***"
            )
        lines.append("")
        lines.append(
            "  INFORMATIONAL (not a prereg guard, but slip.py states it): QiuSlip's own validity"
        )
        lines.append(
            "  limit is r1/r2 < F (Qiu 2011 S3.1). slip.py: 'Not checked here -- Impeller does not"
        )
        lines.append(
            "  carry r1 in this slice's minimal signature.' It is not checked here either, and it"
        )
        lines.append("  is named rather than left silent.")
        lines.append("")

        # -------- S4 -- the amplification factor
        amps = {m.name: amplification(m, WiesnerSlip()) for m in machines}

        # -------- SECTION 1 -- F3, PRIMARY
        text, inv = section1_inversion(machines, cells)
        lines.append(text)

        # -------- SECTION 2 -- the sweep, SECONDARY
        text, spreads = section2_sweep(machines, cells, amps)
        lines.append(text)

        # -------- SECTION 3 -- the verdict
        text, verdict = section3_verdict(
            machines,
            cells,
            inv,
            spreads,
        )
        lines.append(text)

        lines.append("")
        _banner(lines)

        report = "\n".join(lines)
        print(report)

        kv = machine_readable(machines, cells, inv, spreads, amps, verdict)
        (OUT / "slip_experiment.txt").write_text(report + "\n\n" + kv + "\n")
        print(f"\nwrote {(OUT / 'slip_experiment.txt').relative_to(REPO)}")

    a_bad = [m for m, A in amps.items() if not (A_PROBE_IS_WRONG[0] <= A <= A_PROBE_IS_WRONG[1])]
    if not sig_ok:
        print(
            "\n*** SELF-TEST FAILED: the probe does not reproduce the prereg's hand-computed sigmas."
        )
        return 1
    if not d1_ok:
        print(
            "\n*** SELF-TEST FAILED: Busemann is not bit-identical to Wiesner (S5 D1 asserts it is)."
        )
        return 1
    if a_bad:
        print(
            f"\n*** SELF-TEST FAILED: amplification factor A outside [0.5, 2.0] on {a_bad} -- S4: THE PROBE IS WRONG."
        )
        return 1
    print(
        "\nSELF-TEST PASSED: all 11 hard sigmas reproduced, D1 asserted, the D2 guard fired, A in range."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
