"""THE PRE-ADOPTION CONTROL, RE-IMPLEMENTED FROM A VERSIONED SOURCE (git af7088c).

    uv run python my_scripts/preadoption_control.py

WHY THIS FILE EXISTS
----------------------------------------------------------------------------------------
The paper's §6 makes a load-bearing claim:

    "Three primary-sourced corrections were adopted (E-R11). ZERO free parameters were
     added. TWO OF THE THREE MAKE THE MODEL WORSE. They were adopted anyway."

*** THAT CLAIM WAS NOT RE-SOLVABLE. *** And the reason is a defect worth stating plainly.

E-R11 adopted three corrections:
    C1  mixing: the EXIT relative tangential velocity (Aungier Eq. 26), Wu2 = U2 - Cu2,
        where the code had Wu1xi = U1.
    C2  leakage: the missing * U2 factor (the closure was dimensionally m/s, not J/kg).
    C3  Aungier's head-loss correction f_c (Eq. 32), behind a flag.

**C1 and C2 were merged INTO THE BASE CLASSES.** `ImpellerMixingAungier` and
`ImpellerLeakageAungier` now *are* the corrected models. So:

  * `OhLossSet(apply_head_loss_correction=False)` does NOT reproduce the control. It
    reproduces C1+C2. `LossSet`'s docstring PROMISED otherwise -- that promise was false
    and has been corrected in this commit.

  * `my_scripts/fc_adoption_probe.py` -- the script that SCORED the adoption -- now swaps
    each corrected class for a probe class that is BYTE-FOR-BYTE THE SAME PHYSICS. Its six
    variants collapse to TWO distinct models, and the row labelled `FROZEN (control)` IS
    THE ADOPTED MODEL. *** A LABEL THAT NO LONGER MATCHES WHAT IT COMPUTES. ***

        THE PROBE DID NOT BREAK WHEN THE CORRECTIONS LANDED.
        IT KEPT PRINTING SIX ROWS, TWO OF WHICH WERE THE ANSWER, AND ONE OF WHICH
        WAS LABELLED "control". IT NEVER ERRORED. NOTHING WENT RED.

This module restores the counterfactual. The two pre-adoption closures below are RECOVERED
FROM GIT (`af7088c:turbodesign/centrifugal/losses.py`), not re-derived and not guessed: each
overrides exactly ONE line of its modern parent, and the line it overrides is quoted.

`tests/validation/test_preadoption_control.py` asserts that this re-implementation
reproduces the CONTROL ERRORS PUBLISHED IN `docs/centrifugal/42-r11-result.md` §1. Those
literals are a REGRESSION BASELINE against a versioned historical result -- the one place a
transcribed number is legitimate, because its entire job is to prove the re-implementation
is faithful. If this file ever stops reproducing them, the adoption story has changed and
the paper is wrong.

*** NOTHING HERE IS ADOPTED. `turbodesign/` IS NOT MODIFIED BY THIS FILE. ***
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from typing import ClassVar, Literal

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "my_scripts"))

import warnings  # noqa: E402

warnings.simplefilter("ignore")

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402
from turbodesign.centrifugal.losses import (  # noqa: E402
    ImpellerBladeLoadingCoppage,
    ImpellerChokeAungier,
    ImpellerClearanceJansen,
    ImpellerDiscFrictionDaily,
    ImpellerEntranceDiffusionAungier,
    ImpellerIncidenceConrad,
    ImpellerLeakageAungier,
    ImpellerLossState,
    ImpellerMixingAungier,
    ImpellerRecirculationOh,
    ImpellerSkinFrictionJansen,
    LossSet,
    OhLossSet,
    _camberline_length,
)


@dataclass(frozen=True)
class PreAdoptionMixing(ImpellerMixingAungier):
    """The mixing loss AS IT WAS BEFORE C1. Recovered from af7088c:losses.py:898.

    The ONLY difference from the modern parent is the relative tangential velocity fed to
    the mixed-out state:

        PRE-ADOPTION (here):   Wu1xi = state.U1          <- the INLET blade speed
        ADOPTED  (C1, today):  Wu2   = state.U2 - Cu2    <- Aungier (1995) Eq. (26), the EXIT

    Aungier's Eq. (26) is unambiguous that this is an EXIT quantity. The old line is not a
    different modelling choice; it is a station error. Adopting C1 made HECC and CC3 WORSE.
    """

    kind: ClassVar[Literal["internal", "parasitic"]] = "internal"

    def delta_h(self, state: ImpellerLossState) -> float:
        r2, b2 = state.r2, state.b2
        Z = state.Z if state.Z_exit is None else state.Z_exit
        D2 = 2.0 * r2
        Cu2 = state.Vt2
        W2 = state.W2
        W1xi = math.hypot(state.Vm1, state.U1)
        L_tilde = _camberline_length(state)

        dW = 2.0 * math.pi * D2 * Cu2 / (Z * L_tilde)
        W_max = (W1xi + W2 + dW) / 2.0
        Deq = W_max / W2
        W_sep = W2 if Deq <= self.deq_threshold else W2 * Deq / self.deq_threshold

        A2 = 2.0 * math.pi * r2 * b2 * (1.0 - state.blockage2)
        Wu1xi = state.U1  # *** THE PRE-ADOPTION LINE. C1 replaced this with U2 - Cu2. ***
        W_out = math.hypot(state.Cm2 * A2 / (math.pi * D2 * b2), Wu1xi)

        dh = self.mixing_k * (W_sep - W_out) ** 2
        return max(dh, 0.0)


@dataclass(frozen=True)
class PreAdoptionLeakage(ImpellerLeakageAungier):
    """The leakage loss AS IT WAS BEFORE C2. Recovered from af7088c:losses.py:1543.

        PRE-ADOPTION (here):  dh = mdot_cl * Ucl / (2*mdot)        <- m/s. NOT AN ENERGY.
        ADOPTED  (C2, today): dh = mdot_cl * Ucl * state.U2 / (2*mdot)   <- J/kg.

    The pre-adoption form is DIMENSIONALLY BROKEN: (kg/s * m/s)/(kg/s) = m/s, one power of
    velocity short of J/kg. It was left in place for months, knowingly, "pending the
    primary" -- and it is PARASITIC, so per rule 6 it could never have moved pressure
    anyway. C2 changed the three machines' pressure errors by ~0.01 pp. It is here for
    completeness of the counterfactual, not because it matters.
    """

    kind: ClassVar[Literal["internal", "parasitic"]] = "parasitic"

    def delta_h(self, state: ImpellerLossState) -> float:
        assert state.rho2 is not None
        r1h, r1s, r2, b2 = state.r1h, state.r1s, state.r2, state.b2
        Z = state.Z
        Cu2 = state.Vt2
        D2 = 2.0 * r2
        r1xi = math.sqrt(0.5 * (r1h**2 + r1s**2))
        D1xi = 2.0 * r1xi
        b1 = r1s - r1h
        Lm = state.L_meridional if state.L_meridional is not None else _camberline_length(state)

        Dbar = (D1xi + D2) / 2.0
        bbar = (b1 + b2) / 2.0
        dP_cl = state.mdot * (D2 * Cu2) / (Z * Dbar * bbar * Lm)

        Ucl = self.discharge_coeff * math.sqrt(max(2.0 * dP_cl / state.rho2, 0.0))
        mdot_cl = (state.rho1 + state.rho2) * Z * state.tip_clearance * Lm * Ucl / 2.0

        dh = mdot_cl * Ucl / (2.0 * state.mdot)  # *** PRE-ADOPTION. C2 added `* state.U2`. ***
        return max(dh, 0.0)


def _models(mixing, leakage):
    """The Oh set's membership, with the two swappable closures injected.

    The membership is NOT re-typed from OhLossSet -- it is asserted against it below, so a
    term added to the canonical set can never silently go missing from the control.
    """
    return (
        ImpellerIncidenceConrad(),
        ImpellerBladeLoadingCoppage(),
        ImpellerSkinFrictionJansen(),
        ImpellerClearanceJansen(),
        mixing,
        ImpellerChokeAungier(),
        ImpellerEntranceDiffusionAungier(),
        ImpellerDiscFrictionDaily(),
        ImpellerRecirculationOh(),
        leakage,
    )


def _assert_membership_matches_canon() -> None:
    """The control must differ from the adopted set ONLY in the two swapped closures.

    If someone adds an eleventh term to OhLossSet, the control silently would NOT have it,
    and every adoption delta in the paper would be measuring that term instead. RED HERE.
    """
    canon = [type(m).__name__ for m in OhLossSet().models]
    ours = [type(m).__name__ for m in _models(PreAdoptionMixing(), PreAdoptionLeakage())]
    ours = [
        "ImpellerMixingAungier"
        if n == "PreAdoptionMixing"
        else "ImpellerLeakageAungier"
        if n == "PreAdoptionLeakage"
        else n
        for n in ours
    ]
    assert canon == ours, (
        f"THE CONTROL'S MEMBERSHIP HAS DRIFTED FROM OhLossSet.\n  canon: {canon}\n  ours:  {ours}\n"
        "The adoption deltas would be measuring a term that is not the adoption."
    )


def variants() -> dict[str, LossSet]:
    """The SIX variants of E-R11, each genuinely distinct. C3 is the f_c flag.

    🛑 `fc_adoption_probe.py` built these by swapping the CURRENT classes for probe classes
       that are now identical to them, and by dropping the f_c flag inside its own helper.
       Its six labels collapse to TWO models. THESE SIX ARE SIX.
    """
    _assert_membership_matches_canon()
    pre_mix, pre_leak = PreAdoptionMixing(), PreAdoptionLeakage()
    new_mix, new_leak = ImpellerMixingAungier(), ImpellerLeakageAungier()

    def ls(mixing, leakage, fc: bool) -> LossSet:
        return LossSet(models=_models(mixing, leakage), apply_head_loss_correction=fc)

    return {
        "FROZEN (control)": ls(pre_mix, pre_leak, False),
        "C1 mixing": ls(new_mix, pre_leak, False),
        "C2 leakage xU2": ls(pre_mix, new_leak, False),
        "C3 f_c": ls(pre_mix, pre_leak, True),
        "C1+C2": ls(new_mix, new_leak, False),
        "C1+C2+C3 (ADOPTED)": ls(new_mix, new_leak, True),
    }


# ---- the three machines, at their decisive points. The drivers own the geometry.
def solve_eckardt(ls):
    st = replace(
        eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV), losses=ls
    )
    res = eckardt_stage.solve_all(st)
    i = min(range(len(res)), key=lambda i: abs(res[i].mdot - 5.31))
    return res[i].op.stage_PR, res[i].pr_measured


def solve_hecc(ls):
    st = replace(hecc_stage.build(hecc_stage.BACKSWEEP), losses=ls)
    op = st.solve(
        mdot=hecc_stage.MDOT_DESIGN,
        rpm=hecc_stage.RPM,
        inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
    )
    return op.stage_PR, hecc_stage.NASA["PR_tt"]


class DecisivePointChoked(Exception):
    """CC3's DECISIVE operating point has no solution under this loss variant.

    Raised instead of silently scoring a DIFFERENT flow. See :func:`solve_cc3`.
    """


def _cc3_decisive_mdot_corr() -> float:
    """The DECISIVE row's own mdot_corr, resolved against the FULL measured list.

    ``cc3_stage.DECISIVE_MDOT_CORR`` (4.563) is a ROUNDED LABEL; the digitized row it names
    is 4.5633. Snapping to the nearest MEASURED flow -- never to the nearest SOLVED one --
    is what makes the identity of the decisive point independent of which points happen to
    converge under a given loss variant. That independence is the whole guard.
    """
    measured = [m for m, _pr, _eta in cc3_stage.load_measured_pr_tt()]
    return min(measured, key=lambda m: abs(m - cc3_stage.DECISIVE_MDOT_CORR))


def solve_cc3(ls):
    st = replace(cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV), losses=ls)
    res = cc3_stage.solve_all(st, cc3_stage.load_measured_pr_tt())
    decisive = _cc3_decisive_mdot_corr()

    # 🛑 THIS USED TO BE A BARE `min(..., key=lambda i: abs(mdot_corr - DECISIVE))`, AND THAT
    #    IS A SILENT MEASURAND SUBSTITUTION -- THE EXACT BUG CLASS THIS WHOLE MODULE EXISTS TO
    #    CATCH. `min` always returns SOMETHING. When the decisive point itself fails to solve,
    #    `solve_all` simply omits it, and `min` then hands back the NEAREST SURVIVING flow --
    #    a different operating point, reported under the decisive point's name, with no error
    #    and no warning. (And when NO point solves, `min` raises "empty iterable", which is at
    #    least loud but says nothing useful.)
    #
    #    It was latent until the skin-friction (W-bar) fix
    #    (docs/centrifugal/45-jansen-skinfriction-fix.md), which raises the internal loss sum,
    #    lowers rho2, raises Cm2, and walks CC3's impeller EXIT toward Mm = 1. Under the
    #    `C3 f_c` variant the decisive point (mdot_corr = 4.5633 kg/s) NOW CHOKES OUTRIGHT --
    #    so the old code would have quietly scored a neighbouring flow and published it as the
    #    decisive one.
    hits = [r for r in res if r.mdot_corr == decisive]
    if not hits:
        raise DecisivePointChoked(
            f"CC3's decisive point (mdot_corr = {decisive} kg/s) has no solution under this "
            f"loss variant -- the impeller exit is choked there. {len(res)} of the "
            f"{len(cc3_stage.load_measured_pr_tt())} measured points solved. REFUSING to score "
            f"a neighbouring flow under the decisive point's name."
        )
    r = hits[0]
    return r.op.stage_PR, r.pr_measured


SOLVERS = {"Eckardt Rotor O": solve_eckardt, "NASA HECC": solve_hecc, "NASA CC3": solve_cc3}


def adoption_table() -> dict[str, dict[str, float | None]]:
    """{variant: {machine: signed stage-PR error %}}. RE-SOLVED. The paper imports THIS.

    A cell is ``None`` when the machine's DECISIVE point does not exist under that loss
    variant (CC3 under `C3 f_c`, post-W-bar-fix: the impeller exit chokes there). ``None``
    is the honest answer -- the counterfactual has no value at that point, and inventing one
    from a neighbouring flow is what :func:`solve_cc3` now refuses to do.
    """
    out: dict[str, dict[str, float | None]] = {}
    for label, ls in variants().items():
        out[label] = {}
        for machine, solver in SOLVERS.items():
            try:
                pr_model, pr_meas = solver(ls)
            except DecisivePointChoked:
                out[label][machine] = None
                continue
            out[label][machine] = 100.0 * (pr_model / pr_meas - 1.0)
    return out


def main() -> None:
    tbl = adoption_table()
    machines = list(SOLVERS)
    print("\nE-R11 THE ADOPTION, RE-SOLVED FROM A LIVE PRE-ADOPTION CONTROL")
    print(
        "(fc_adoption_probe.py's 'control' is the ADOPTED model -- see this module's docstring)\n"
    )
    hdr = f"{'variant':<22}" + "".join(f"{m:>18}" for m in machines)
    print(hdr)
    print("-" * len(hdr))
    for label, row in tbl.items():
        # A None cell is a DECISIVE POINT THAT CHOKES under this variant -- printed as such,
        # never silently filled from a neighbouring flow (see solve_cc3).
        print(
            f"{label:<22}"
            + "".join(
                f"{row[m]:>17.2f}%" if row[m] is not None else f"{'CHOKED':>18}" for m in machines
            )
        )
    if any(v is None for row in tbl.values() for v in row.values()):
        print(
            "\n  CHOKED = the machine's DECISIVE operating point has NO SOLUTION under that\n"
            "  loss variant (the impeller exit is choked there). Post-skin-friction-fix this\n"
            "  is CC3 under `C3 f_c`, which published +16.24% at af7088c. The cell is empty\n"
            "  rather than scored at a neighbouring flow -- docs/centrifugal/45-jansen-skinfriction-fix.md."
        )

    ctrl = tbl["FROZEN (control)"]

    # *** EACH CORRECTION, ALONE, AGAINST THE CONTROL. ***
    # The claim is about the CORRECTIONS, so it must be measured on the CORRECTIONS -- not
    # on the adopted stack, which is what a per-machine delta would show. Scored on HECC:
    # the anchor, the only machine whose scored quantity carries a band STATED by its source.
    print("\nEACH CORRECTION ALONE vs the control, on HECC (|error|, percentage points):")
    worse = 0
    for label in ("C1 mixing", "C2 leakage xU2", "C3 f_c"):
        d = abs(tbl[label]["NASA HECC"]) - abs(ctrl["NASA HECC"])
        verdict = "WORSE" if d > 0 else "better"
        worse += d > 0
        print(f"  {label:<16} {d:+.2f} pp   -> {verdict}")
    print(
        f"\n  ==> {worse} OF THE 3 CORRECTIONS MAKE THE MODEL WORSE. THEY WERE ADOPTED ANYWAY.\n"
        "      Each is primary-sourced; NOT ONE adds a free parameter. That is the point --\n"
        "      and it is now RE-SOLVABLE instead of transcribed from a document."
    )

    print("\nADOPTION DELTA (the whole stack: adopted - control), per machine:")
    for m in machines:
        d = abs(tbl["C1+C2+C3 (ADOPTED)"][m]) - abs(ctrl[m])
        print(f"  {m:<18} {d:+.2f} pp   -> {'WORSE' if d > 0 else 'better'}")


if __name__ == "__main__":
    main()
