"""E-R11 -- THE ADOPTION PROBE. Pre-registered in docs/centrifugal/41-prereg-adoption.md.

    uv run python my_scripts/fc_adoption_probe.py

🛑🛑🛑 **SPENT INSTRUMENT. ITS LABELS NO LONGER MATCH WHAT IT COMPUTES.** 🛑🛑🛑

    *** DO NOT TAKE A NUMBER FROM THIS SCRIPT. USE my_scripts/preadoption_control.py. ***

This probe scored the adoption and the adoption PASSED -- so C1 and C2 were merged INTO
``ImpellerMixingAungier`` and ``ImpellerLeakageAungier``. **That merge silently destroyed
this script's control.** Today:

  * ``MixingExitFrame`` and ``LeakageU2`` (below) are BYTE-FOR-BYTE the physics now living
    in the base classes, so ``_swap`` swaps each class **for itself**;
  * ``_swap``/``_apply_fc`` rebuild a bare ``LossSet``, whose ``apply_head_loss_correction``
    defaults to **False** -- so every swapped variant silently turns **f_c OFF**;
  * therefore the row printed as **"FROZEN (control)" IS THE ADOPTED MODEL**, and the six
    variants collapse to **TWO distinct models wearing six names.**

It still runs. It still prints six rows. **It never errored and nothing went red** -- the
defect is that it kept answering after the question changed underneath it.

    A SCRIPT THAT OUTLIVES ITS OWN CONTROL DOES NOT FAIL. IT LIES.

Kept, unmodified, as the historical record of how the adoption was scored *at the time*
(commit af7088c). ``my_scripts/preadoption_control.py`` rebuilds the pre-adoption closures
from that commit and is guarded, cell-for-cell, against the published table.

--------------------------------------------------------------------------------------
THREE changes, measured against the FROZEN SET (the CONTROL). Primary: Aungier (1995),
ASME J. Turbomach. 117(3):360-366 -- HELD, and scored in docs/centrifugal/40-aungier-primary-result.md.

  C1  MIXING STATION.  Eq. (26) prints  W_OUT^2 = [Cm2*A2/(pi*d2*b2)]^2 + W_u^2  with a
      BARE W_u -- no station subscript at all. Every other symbol in the equation is at
      station 2 (Cm2, d2, b2, A2 = "the discharge area inside the blades", W_SEP = W2).
      Kovar et al. (2021) Eq. (45)'s "W_u1xi" is an ADDITION, NOT a transcription, and
      losses.py is byte-faithful to it. Probe: the EXIT relative tangential, U2 - Vt2.

  C2  LEAKAGE DIMENSION.  Eq. (10), OPEN impellers:
          I_DF + I_L = C_MD*rho2*U2*r2^2/(2*mdot)  +  mdot_cl*U_cl/(2*mdot*U2)
      and I == dh/U2^2, so  dh_L = mdot_cl * U_cl * U2 / (2*mdot)   [J/kg].
      losses.py ships  mdot_cl*U_cl/(2*mdot)  [m/s] -- short by EXACTLY ONE U2.
      *** THE MISSING FACTOR IS U2. IT IS NOT U_cl. ***  losses.py:1470 called "* Ucl"
      the "structurally obvious candidate". IT IS THE WRONG ONE. Both restore J/kg;
      only U2 is the physics, and on HECC they differ by ~an order of magnitude.
      PARASITIC (rule 6): it ADDS WORK, it CANNOT move pressure.

  C3  f_c, THE HEAD-LOSS CORRECTION.  Eqs. (31)-(33) -- ABSENT FROM OUR MODEL ENTIRELY.
          f_c = [2*T'_T2/(T'_T1 + T'_T2)] * [2*(P'_T1 - P1)/(rho1*W1^2)]      (32)
          mu_2T = I_B - f_c * SUM(dq)                                          (33)
      Aungier, p.363: head losses imposed at the tip are "strictly valid for
      incompressible flow, only", and their omission causes "deterioration of prediction
      accuracy with pressure ratio". THAT IS OUR EXACT FAILURE AXIS.

      *** f_c SCALES THE INTERNAL SUM ONLY. *** Eq. (33) subtracts f_c*SUM(dq) from I_B,
      the BLADE work; the parasitic terms (I_DF, I_L, I_R) are SEPARATE work inputs in
      Eq. (1). Multiplying parasitic work by f_c would violate rule 6.

>>> NOTHING HERE IS ADOPTED. ALL THREE ARE PROBES, DEFINED IN THIS FILE, NEVER IN
>>> turbodesign/centrifugal/losses.py. The frozen set is the CONTROL and is reported
>>> alongside every variant. Adoption requires the PI's sign-off, a NEW ledger blob, and
>>> a full CURRENT-NUMBERS.md regeneration (41-prereg S3, S5).

>>> AND THE ASSUMPTION, STATED WHERE IT IS MADE: Eq. (33)'s SUM(dq) is "the various loss
>>> coefficients PRESENTED IN THIS PAPER". OUR SET IS A HYBRID -- Oh + Aungier + Jansen +
>>> Coppage + Conrad -- which no published paper ever validated as a set. Applying
>>> Aungier's f_c to a loss set Aungier never wrote is AN ASSUMPTION, NOT A SANCTION.
"""

from __future__ import annotations

import math
import sys
import warnings
from dataclasses import dataclass, replace
from pathlib import Path
from typing import ClassVar, Literal

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402
from turbodesign.centrifugal.losses import (  # noqa: E402
    ImpellerLeakageAungier,
    ImpellerLossState,
    ImpellerMixingAungier,
    LossSet,
    OhLossSet,
    _camberline_length,
)

warnings.filterwarnings("ignore")

# Capture the CONVERGED loss state from the model itself. Stage.solve re-evaluates every
# internal loss at the converged Cm2 as its last act, so the final delta_h call of a solve
# carries the converged state. Probe-local instrumentation; nothing is persisted.
_CAPTURED: list = []
_orig_mix_delta_h = ImpellerMixingAungier.delta_h


def _spy(self, state):
    _CAPTURED.append(state)
    return _orig_mix_delta_h(self, state)


ImpellerMixingAungier.delta_h = _spy


# ============================================================== f_c, Aungier Eq. (32)
def f_c(state: ImpellerLossState) -> float:
    """Aungier (1995) Eq. (32), the head-loss correction factor.

        f_c = [2*T'_T2/(T'_T1 + T'_T2)] * [2*(P'_T1 - P1)/(rho1*W1^2)]

    Factor 1 is a RELATIVE-total temperature ratio; factor 2 is the ratio of the true
    (compressible) relative dynamic pressure to the incompressible dynamic head. BOTH
    exceed 1 in a compressor and BOTH grow with Mach/PR -- which is precisely why
    Aungier says omitting f_c degrades accuracy AS PRESSURE RATIO RISES.

    P'_T1 is the isentropic relative stagnation pressure at station 1:
        P'_T1 = P1 * (T'_T1/T1)^(gamma/(gamma-1))
    """
    fl = state.fluid
    W1 = math.hypot(state.Vm1, state.U1)
    cp = fl.cp_at(state.T1)

    TT1r = state.T1 + W1**2 / (2.0 * cp)  # relative total T, station 1
    TT2r = state.T2 + state.W2**2 / (2.0 * cp)  # relative total T, station 2

    P1 = state.rho1 * fl.R * state.T1  # static P, station 1
    g = fl.gamma_mean(state.T1, TT1r)
    PT1r = P1 * (TT1r / state.T1) ** (g / (g - 1.0))  # relative total P, station 1

    temp_factor = 2.0 * TT2r / (TT1r + TT2r)
    press_factor = 2.0 * (PT1r - P1) / (state.rho1 * W1**2)
    return temp_factor * press_factor


# =================================================================== C1 -- mixing station
@dataclass(frozen=True)
class MixingExitFrame:
    """C1. Aungier Eq. (26) with the tangential at the EXIT -- the only station coherent
    with the rest of the equation. Identical to fig05's reading-B probe."""

    kind: ClassVar[Literal["internal", "parasitic"]] = "internal"
    mixing_k: float = 0.5
    deq_threshold: float = 2.0

    def delta_h(self, state: ImpellerLossState) -> float:
        r2, b2, D2 = state.r2, state.b2, 2.0 * state.r2
        Z = state.Z if state.Z_exit is None else state.Z_exit
        W2 = state.W2
        W1xi = math.hypot(state.Vm1, state.U1)
        dW = 2.0 * math.pi * D2 * state.Vt2 / (Z * _camberline_length(state))
        Deq = ((W1xi + W2 + dW) / 2.0) / W2
        W_sep = W2 if Deq <= self.deq_threshold else W2 * Deq / self.deq_threshold
        A2 = 2.0 * math.pi * r2 * b2 * (1.0 - state.blockage2)
        Wu2 = state.U2 - state.Vt2  # <-- EXIT relative tangential (the correction)
        W_out = math.hypot(state.Cm2 * A2 / (math.pi * D2 * b2), Wu2)
        return max(self.mixing_k * (W_sep - W_out) ** 2, 0.0)


# ================================================================= C2 -- leakage x U2
@dataclass(frozen=True)
class LeakageU2:
    """C2. Aungier Eq. (10)/(39)-(41). IDENTICAL to ImpellerLeakageAungier except for the
    final assembly, which carries the primary-sourced factor of U2. PARASITIC."""

    kind: ClassVar[Literal["internal", "parasitic"]] = "parasitic"
    discharge_coeff: float = ImpellerLeakageAungier.discharge_coeff

    def delta_h(self, state: ImpellerLossState) -> float:
        assert state.rho2 is not None
        r1h, r1s, b2 = state.r1h, state.r1s, state.b2
        Z, Cu2, D2 = state.Z, state.Vt2, 2.0 * state.r2
        r1xi = math.sqrt(0.5 * (r1h**2 + r1s**2))
        D1xi, b1 = 2.0 * r1xi, r1s - r1h
        Lm = state.L_meridional if state.L_meridional is not None else _camberline_length(state)

        Dbar, bbar = (D1xi + D2) / 2.0, (b1 + b2) / 2.0
        dP_cl = state.mdot * (D2 * Cu2) / (Z * Dbar * bbar * Lm)  # == Aungier Eq. (40)
        Ucl = self.discharge_coeff * math.sqrt(max(2.0 * dP_cl / state.rho2, 0.0))
        mdot_cl = (state.rho1 + state.rho2) * Z * state.tip_clearance * Lm * Ucl / 2.0

        # THE FIX: * state.U2. Aungier Eq. (10): I_L = mdot_cl*U_cl/(2*mdot*U2), I = dh/U2^2.
        dh = mdot_cl * Ucl * state.U2 / (2.0 * state.mdot)
        return max(dh, 0.0)


# ==================================================================== C3 -- f_c wrapper
@dataclass(frozen=True)
class FcScaled:
    """C3. Wraps ONE INTERNAL loss model and scales it by f_c (Aungier Eq. 33).
    Applied to internal models ONLY -- see the module docstring."""

    inner: object = None
    kind: ClassVar[Literal["internal", "parasitic"]] = "internal"

    def delta_h(self, state: ImpellerLossState) -> float:
        return f_c(state) * self.inner.delta_h(state)


def _fc_wrap(model):
    """Wrap ``model`` in FcScaled UNDER THE INNER MODEL'S OWN CLASS NAME.

    *** THIS IS LOAD-BEARING, AND THE FIRST VERSION OF THIS PROBE GOT IT WRONG. ***

    ``LossSet.evaluate`` keys its result dict by ``type(model).__name__``
    (losses.py:345). A naive ``FcScaled(inner=m)`` gives EVERY wrapped model the SAME
    class name, so the dict COLLAPSES ALL INTERNAL LOSSES INTO ONE ENTRY and
    ``internal_total`` silently becomes the LAST loss alone. The model then runs with
    ~one internal loss instead of eight: PR ROSE and eta ROSE -- a LOSS-FREE-ER impeller,
    converged, no error, no warning.

    It was caught ONLY because prediction C3b ("PR falls on all three; if PR RISES
    anywhere, we have mis-implemented it") was pre-registered BEFORE the run. An
    unregistered probe would have reported "f_c raises PR" as a physics result.
    THE GATE CAUGHT A BUG THE TEST SUITE COULD NOT SEE.
    """
    return type(type(model).__name__, (FcScaled,), {})(inner=model)


# ===================================================================== the loss variants
def _swap(loss_set: LossSet, target: type, probe) -> LossSet:
    return LossSet(models=tuple(probe if isinstance(m, target) else m for m in loss_set.models))


def _apply_fc(loss_set: LossSet) -> LossSet:
    """f_c scales the INTERNAL sum only (Eq. 33 subtracts f_c*SUM(dq) from the BLADE work
    I_B; the parasitic terms are separate work inputs in Eq. 1). Scaling parasitic work by
    f_c would violate rule 6."""
    n_before = sum(1 for m in loss_set.models if m.kind == "internal")
    out = LossSet(models=tuple(_fc_wrap(m) if m.kind == "internal" else m for m in loss_set.models))
    # GUARD the collapse described in _fc_wrap: the internal models must survive as
    # DISTINCT dict keys. Scored against a count, never against a magnitude.
    n_after = len({type(m).__name__ for m in out.models if m.kind == "internal"})
    assert n_after == n_before, (
        f"f_c wrapping collapsed {n_before} internal losses into {n_after} distinct "
        "names -- LossSet.evaluate keys by class name and would silently drop losses."
    )
    return out


def variant(c1: bool, c2: bool, c3: bool) -> LossSet:
    ls: LossSet = OhLossSet()
    if c1:
        ls = _swap(ls, ImpellerMixingAungier, MixingExitFrame())
    if c2:
        ls = _swap(ls, ImpellerLeakageAungier, LeakageU2())
    if c3:
        ls = _apply_fc(ls)
    return ls


VARIANTS = {
    "FROZEN (control)": variant(False, False, False),
    "C1 mixing": variant(True, False, False),
    "C2 leakage xU2": variant(False, True, False),
    "C3 f_c": variant(False, False, True),
    "C1+C2": variant(True, True, False),
    "C1+C2+C3": variant(True, True, True),
}


# ============================================================================= solvers
def solve_hecc(loss_set):
    st = replace(hecc_stage.build(hecc_stage.BACKSWEEP), losses=loss_set)
    op = st.solve(
        mdot=hecc_stage.MDOT_DESIGN,
        rpm=hecc_stage.RPM,
        inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
    )
    return op, hecc_stage.NASA["PR_tt"], hecc_stage.MDOT_DESIGN


def solve_eckardt(loss_set):
    st = replace(
        eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV), losses=loss_set
    )
    res = eckardt_stage.solve_all(st)
    i = min(range(len(res)), key=lambda i: abs(res[i].mdot - 5.31))
    return res[i].op, res[i].pr_measured, res[i].mdot


def solve_cc3(loss_set):
    st = replace(cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV), losses=loss_set)
    res = cc3_stage.solve_all(st, cc3_stage.load_measured_pr_tt())
    i = min(range(len(res)), key=lambda i: abs(res[i].mdot_corr - cc3_stage.DECISIVE_MDOT_CORR))
    return res[i].op, res[i].pr_measured, res[i].mdot_phys


SOLVERS = {
    "Eckardt Rotor O": solve_eckardt,
    "NASA HECC": solve_hecc,
    "NASA CC3": solve_cc3,
}
HECC_BAND = 0.16  # %, the ONLY machine with a stated instrument band worth gating on


def main() -> None:
    print(__doc__.split("\n")[0])
    print("\nAll three machines, one frozen coefficient set, six variants.")
    print("PROBES ONLY -- nothing adopted.\n")

    results: dict = {}
    for tag, ls in VARIANTS.items():
        results[tag] = {}
        for m, solver in SOLVERS.items():
            op, pr_meas, _mdot = solver(ls)
            err = 100.0 * (op.stage_PR / pr_meas - 1.0)
            results[tag][m] = dict(
                pr=op.stage_PR,
                err=err,
                eta=op.impeller_eta_is,
                psi=op.psi,
                internal=op.losses.internal_total,
                parasitic=op.losses.parasitic_total,
            )

    hdr = f"{'variant':<18} " + " ".join(f"{m:>17}" for m in SOLVERS)
    print(hdr)
    print("-" * len(hdr))
    for tag in VARIANTS:
        row = f"{tag:<18} " + " ".join(f"{results[tag][m]['err']:>+16.2f}%" for m in SOLVERS)
        print(row)

    print("\n(signed stage-PR error vs the machine's own measurand)\n")

    # ---- f_c itself, per machine. C3a predicts f_c > 1, RISING with PR/Mach.
    # The converged state is captured FROM THE MODEL (a spy on the last delta_h call of a
    # solve), never re-derived here -- re-deriving it would be exactly the duplicated-
    # configuration defect this project keeps catching.
    print("f_c (Aungier Eq. 32) at each DECISIVE point  [C3a: >1, rising with PR]")
    for m, solver in SOLVERS.items():
        _CAPTURED.clear()
        _op, _pr, mdot = solver(VARIANTS["FROZEN (control)"])
        # *** THE LAST capture AT THE DECISIVE mdot -- NOT _CAPTURED[-1]. ***
        # Eckardt and CC3 solve their WHOLE MAP, so _CAPTURED[-1] is the LAST point on the
        # speedline. This print originally took it, and therefore reported f_c for the WRONG
        # OPERATING POINT on two of the three machines (Eckardt 1.2075 and CC3 1.3059 were
        # 18 000 rpm / high-flow values, not decisive-point ones). HECC is a single solve, so
        # only IT was right -- which is exactly why the error survived review.
        matches = [s for s in _CAPTURED if abs(s.mdot - mdot) < 1e-6]
        assert matches, f"{m}: spy never saw the decisive mdot={mdot}"
        print(f"   {m:<18} f_c = {f_c(matches[-1]):.4f}")

    print("\nimpeller_eta_is  (C2 is PARASITIC -- rule 6: it must move eta, NOT PR):")
    print(f"{'variant':<18} " + " ".join(f"{m:>17}" for m in SOLVERS))
    for tag in VARIANTS:
        print(f"{tag:<18} " + " ".join(f"{results[tag][m]['eta']:>17.4f}" for m in SOLVERS))

    # ================================================== SCORE THE PRE-REGISTRATION
    print("\n" + "=" * 78)
    print("SCORING docs/centrifugal/41-prereg-adoption.md")
    print("=" * 78)

    def signs(tag):
        e = {m: results[tag][m]["err"] for m in SOLVERS}
        return (
            e["Eckardt Rotor O"] < 0 < min(e["NASA HECC"], e["NASA CC3"]),
            e,
        )

    for tag in VARIANTS:
        ok, e = signs(tag)
        verdict = "SIGNS INTACT" if ok else "*** SIGN FLIP -- H_doctrine DEAD ***"
        print(f"  {tag:<18} {verdict:<36} " + ", ".join(f"{e[m]:+.2f}" for m in SOLVERS))

    # B1: C2 is parasitic -> |dPR| < 1 pp
    d_pr = {
        m: abs(results["C2 leakage xU2"][m]["err"] - results["FROZEN (control)"][m]["err"])
        for m in SOLVERS
    }
    worst = max(d_pr.values())
    print(
        f"\n  B1  C2 is PARASITIC -> |dPR| < 1 pp predicted. "
        f"worst = {worst:.3f} pp -> {'CONFIRMED' if worst < 1.0 else '*** REFUTED -- the solver is leaking parasitic work into the pressure path. THAT IS A BUG. ***'}"
    )

    # C3b/C3c/C3e are about what f_c DOES. They must be scored against the baseline f_c is
    # ADDED TO -- not against FROZEN, which confounds f_c with C1. Scored BOTH ways:
    #   f_c alone   : FROZEN   -> C3
    #   f_c on top  : C1+C2    -> C1+C2+C3
    for base, withfc in (("FROZEN (control)", "C3 f_c"), ("C1+C2", "C1+C2+C3")):
        print(f"\n  --- f_c added to '{base}' ---")
        fell = all(results[withfc][m]["err"] < results[base][m]["err"] for m in SOLVERS)
        print(
            "  C3b PR falls on ALL THREE -> "
            + ("CONFIRMED" if fell else "*** REFUTED -- MIS-IMPLEMENTED. STOP. ***")
        )
        e_b = results[base]["Eckardt Rotor O"]["err"]
        e_f = results[withfc]["Eckardt Rotor O"]["err"]
        print(
            f"  C3c Eckardt {e_b:+.2f} -> {e_f:+.2f} % -> "
            + (
                "CONFIRMED (WORSE -- f_c CANNOT explain all three)"
                if e_f < e_b
                else "*** REFUTED -- re-derive the sign ***"
            )
        )
        h = results[withfc]["NASA HECC"]["err"]
        print(
            f"  C3e HECC = {h:+.2f} % vs the +/-{10 * HECC_BAND:.1f} % gate "
            f"({abs(h) / HECC_BAND:.0f}x its instrument band) -> "
            + (
                "*** REFUTED: GAP CLOSED. THE MECHANISM IS THE MISSING COMPRESSIBILITY CORRECTION. REWRITE THE PAPER. ***"
                if abs(h) <= 10 * HECC_BAND
                else "CONFIRMED (gap stays open)"
            )
        )


if __name__ == "__main__":
    main()
