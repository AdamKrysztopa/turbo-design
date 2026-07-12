"""F5 -- THE MIXING LEAD. The one surviving candidate for the unidentified mechanism.

    uv run python my_scripts/figures/fig05_mixing_lead.py

READ docs/centrifugal/28-prereg-aungier.md BEFORE TOUCHING THIS FILE.

WHAT IS BEING SHOWN, AND WHAT IS EMPHATICALLY NOT BEING CLAIMED
--------------------------------------------------------------------------------------
`ImpellerMixingAungier` (turbodesign/centrifugal/losses.py) computes

    dh_mix = 0.5 * (W_sep - W_out)^2
    W_out  = hypot( Cm2*A2/(pi*D2*b2),  W_u1xi )      with   W_u1xi = U1

i.e. it puts an INLET-station tangential velocity into an EXIT mixed-out state.

*** THE CODE IS BYTE-FAITHFUL TO Kovar et al. (2021) Eq. (45), WHICH LITERALLY PRINTS
    W^2_u1xi. THIS IS NOT OUR BUG. *** It is a property of the published transcription,
and it matters because mixing is Eckardt's LARGEST internal loss -- and Eckardt is the
machine carrying the NEGATIVE sign, i.e. the one that makes the three-machine result a
falsification rather than a calibratable bias.

Two Phase-B auditors, running different models, found this independently and from
different directions (docs/paper/03-phase-b-findings.md S5). That convergence is why it
is the last open lead.

THE THREE READINGS -- AND ONLY TWO OF THEM CAN BE COMPUTED
--------------------------------------------------------------------------------------
  A  W_u1xi = U1              AS PUBLISHED, AS SHIPPED.  This is the frozen model, and
                              the ONLY reading that is a RESULT.
  B  W_u2 = U2 - Vt2          the exit-frame reading.  UNTESTED HYPOTHESIS.
  C  meridional-only          Aungier's own book form, reportedly with no tangential
                              term at all.  *** NOT COMPUTABLE. ***

*** READING C CANNOT BE PLOTTED, AND THIS SCRIPT DOES NOT PLOT IT. ***
Aungier (2000), ASME Press, ISBN 0-7918-0093-8 is NOT HELD (`ls research/papers/`).
Its exact form is UNKNOWN -- 28-prereg-aungier.md S2 records it as "unknown -- and this
is what the acquisition is for". Drawing a bar for C would mean inventing the number
this project has pre-registered an experiment to go and MEASURE. It is drawn as an
explicit gap, labelled NOT HELD.

Reading B is a DIAGNOSTIC PROBE, defined in THIS FILE, never in turbodesign/. Nothing
under turbodesign/ is touched; the frozen coefficient set is untouched; nothing is
adopted. 28-prereg-aungier.md S5 is binding:

    "Report all three, report the counterfactuals, report that the primary is NOT HELD,
     and leave the mechanism UNIDENTIFIED."

*** DO NOT ADOPT READING B BECAUSE IT AGREES BETTER. *** It moves Eckardt into the noise
band, which is exactly what makes it dangerous. A station changed to rescue a case has
hidden something, not fixed it.
"""

from __future__ import annotations

import math
import sys
import warnings
from dataclasses import dataclass, replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter("ignore")

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402
from turbodesign.centrifugal.losses import (  # noqa: E402
    ImpellerLossState,
    ImpellerMixingAungier,
    LossSet,
    OhLossSet,
    _camberline_length,
)


# ===================================================================== READING B -- A PROBE
@dataclass(frozen=True)
class _MixingExitFrameProbe(ImpellerMixingAungier):
    """READING B. ⚠️ UNVERIFIED -- THIS PROJECT'S OWN DIAGNOSTIC PROBE, NOT A PUBLISHED
    CORRELATION AND NOT A MODEL. It exists ONLY to price a counterfactual for F5 and for
    docs/centrifugal/28-prereg-aungier.md. It is NEVER adopted, NEVER validated, and
    NEVER cited as a result.

    Identical to ``ImpellerMixingAungier`` in every respect except the ONE line under
    audit: the tangential velocity in the exit mixed-out state is taken in the EXIT
    frame (``W_u2 = U2 - Vt2``) instead of the inlet frame (``W_u1xi = U1``).

    Note what this does, and why 28-prereg-aungier.md calls it pathological: at zero exit
    blockage ``A2 = pi*D2*b2`` EXACTLY, so ``W_out == W2 == W_sep`` and the term becomes
    IDENTICALLY ZERO -- a NINTH "term that cannot fire". Eckardt and CC3 both run at
    blockage = 0.0.
    """

    def delta_h(self, state: ImpellerLossState) -> float:
        r2, b2 = state.r2, state.b2
        Z = state.Z if state.Z_exit is None else state.Z_exit
        D2 = 2.0 * r2
        W2 = state.W2
        W1xi = math.hypot(state.Vm1, state.U1)
        L_tilde = _camberline_length(state)

        dW = 2.0 * math.pi * D2 * state.Vt2 / (Z * L_tilde)
        W_max = (W1xi + W2 + dW) / 2.0
        Deq = W_max / W2
        W_sep = W2 if Deq <= self.deq_threshold else W2 * Deq / self.deq_threshold

        A2 = 2.0 * math.pi * r2 * b2 * (1.0 - state.blockage2)
        Wu2 = state.U2 - state.Vt2  # <-- THE ONE LINE UNDER AUDIT (reading B)
        W_out = math.hypot(state.Cm2 * A2 / (math.pi * D2 * b2), Wu2)

        return max(self.mixing_k * (W_sep - W_out) ** 2, 0.0)


def _swap_mixing(loss_set: LossSet, probe) -> LossSet:
    """Return a LossSet with ImpellerMixingAungier replaced. Touches nothing frozen."""
    return LossSet(
        models=tuple(probe if isinstance(m, ImpellerMixingAungier) else m for m in loss_set.models)
    )


# The mixing model's CONVERGED loss state, captured from the model itself rather than
# re-derived. `Stage.solve` re-evaluates every internal loss at the converged Cm2 as its
# LAST act, so the final delta_h call of a single solve() carries the converged state.
# Re-deriving W_sep/W_out/D_eq by hand in a figure would be exactly the duplicated-
# configuration defect that produced the self-intersecting HECC passage.
_CAPTURED: list = []
_orig_delta_h = ImpellerMixingAungier.delta_h


def _spy(self, state):
    _CAPTURED.append(state)
    return _orig_delta_h(self, state)


ImpellerMixingAungier.delta_h = _spy  # figure-local instrumentation; nothing persisted


def _mixing_internals(state) -> dict:
    """W_sep, W_out (both readings) and D_eq, computed with the model's OWN algebra from
    the model's OWN converged state."""
    r2, b2 = state.r2, state.b2
    Z = state.Z if state.Z_exit is None else state.Z_exit
    D2 = 2.0 * r2
    W2 = state.W2
    W1xi = math.hypot(state.Vm1, state.U1)
    dW = 2.0 * math.pi * D2 * state.Vt2 / (Z * _camberline_length(state))
    Deq = ((W1xi + W2 + dW) / 2.0) / W2
    thr = ImpellerMixingAungier().deq_threshold
    W_sep = W2 if Deq <= thr else W2 * Deq / thr
    A2 = 2.0 * math.pi * r2 * b2 * (1.0 - state.blockage2)
    Cm_eff = state.Cm2 * A2 / (math.pi * D2 * b2)
    return dict(
        W2=W2,
        W_sep=W_sep,
        W_out_A=math.hypot(Cm_eff, state.U1),  # reading A: INLET-frame tangential
        W_out_B=math.hypot(Cm_eff, state.U2 - state.Vt2),  # reading B: EXIT-frame
        Deq=Deq,
        stalled=Deq > thr,
        blockage2=state.blockage2,
    )


# ===================================================================== RE-SOLVE
print("re-solving all three machines, reading A (as shipped) and reading B (probe) ...\n")


def solve_hecc(loss_set):
    st = replace(hecc_stage.build(hecc_stage.BACKSWEEP), losses=loss_set)
    return (
        st.solve(
            mdot=hecc_stage.MDOT_DESIGN,
            rpm=hecc_stage.RPM,
            inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
        ),
        hecc_stage.NASA["PR_tt"],
        st,
    )


def solve_eckardt(loss_set):
    base = eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV)
    st = replace(base, losses=loss_set)
    res = eckardt_stage.solve_all(st)
    i = min(range(len(res)), key=lambda i: abs(res[i].mdot - 5.31))
    return res[i].op, res[i].pr_measured, st


def solve_cc3(loss_set):
    base = cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV)
    st = replace(base, losses=loss_set)
    res = cc3_stage.solve_all(st, cc3_stage.load_measured_pr_tt())
    i = min(range(len(res)), key=lambda i: abs(res[i].mdot_corr - cc3_stage.DECISIVE_MDOT_CORR))
    return res[i].op, res[i].pr_measured, st


READINGS = {
    "A": OhLossSet(),
    "B": _swap_mixing(OhLossSet(), _MixingExitFrameProbe()),
}
MACH = ["Eckardt Rotor O", "NASA HECC", "NASA CC3"]
SOLVERS = {"Eckardt Rotor O": solve_eckardt, "NASA HECC": solve_hecc, "NASA CC3": solve_cc3}

data = {}
for tag, ls in READINGS.items():
    data[tag] = {}
    for m in MACH:
        _CAPTURED.clear()
        op, pr_meas, st = SOLVERS[m](ls)
        # For Eckardt/CC3 the driver solves a whole speedline; the DECISIVE point is the
        # one re-solved below, so capture it in isolation rather than trusting the last
        # element of a multi-point sweep (a bug the first draft of this script had).
        data[tag][m] = (op, 100.0 * (op.stage_PR / pr_meas - 1.0), st)

# Re-solve each machine's decisive point ALONE, so the captured state is unambiguously its own.
wsw = {}
for m in MACH:
    _CAPTURED.clear()
    SOLVERS[m](READINGS["A"])
    # a single .solve() per machine would give one converged state; the Eckardt/CC3 drivers
    # sweep, so pick the capture belonging to the decisive operating point by matching W2.
    te = data["A"][m][0].stations.impeller_te
    st_conv = min(_CAPTURED, key=lambda s: abs(s.W2 - te.W))
    wsw[m] = _mixing_internals(st_conv)


def _mixing_of(op) -> float:
    """The mixing term, whichever class supplied it (losses are keyed by CLASS NAME, so
    the reading-B probe registers under its own name, not ImpellerMixingAungier's)."""
    (key,) = [k for k in op.losses.internal if "Mixing" in k]
    return op.losses.internal[key]


for tag in ("A", "B"):
    lab = "AS PUBLISHED (shipped)" if tag == "A" else "exit-frame PROBE (untested)"
    print(f"  READING {tag} -- {lab}")
    for m in MACH:
        op, err, _ = data[tag][m]
        mix = _mixing_of(op)
        print(
            f"    {m:18} dh_mix = {mix:8.1f} J/kg    PR error = {err:+7.2f} %"
            f"{'   <-- IDENTICALLY ZERO (a NINTH term that cannot fire)' if mix == 0.0 else ''}"
        )
    print()

# Mixing's share of the INTERNAL budget -- computed, never typed. It is why this term,
# and not another, is the lead.
mix_share = {}
for m in MACH:
    op, _, _ = data["A"][m]
    U2 = op.stations.impeller_te.U
    mix = _mixing_of(op)
    mix_share[m] = (100.0 * mix / U2**2, 100.0 * mix / op.losses.internal_total)
    print(
        f"  {m:18} mixing = {mix_share[m][0]:.2f} % of U2^2"
        f"   = {mix_share[m][1]:.0f} % of the INTERNAL budget"
    )
print()

# W_sep vs W_out -- the "charged a loss for an ACCELERATION" pathology, and D_eq, which
# is reading B's physical on-switch (28-prereg-aungier.md S2).
print("  W_sep vs W_out, and the D_eq stall branch (reading A, converged):")
for m in MACH:
    d = wsw[m]
    print(
        f"    {m:18} blockage={d['blockage2']:.6f}  D_eq={d['Deq']:.4f} "
        f"{'STALLED' if d['stalled'] else 'UNSTALLED':9}  W_sep={d['W_sep']:6.1f}"
        f"   W_out(A)={d['W_out_A']:6.1f}   W_out(B)={d['W_out_B']:6.1f} m/s"
        f"{'   <-- W_out > W_sep: an ACCELERATION, charged as a mixing loss' if d['W_out_A'] > d['W_sep'] else ''}"
    )
print()

# ===================================================================== the figure
A_C, B_C, C_C = "#0072B2", "#E69F00", "#bbbbbb"
fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.4, 6.3), gridspec_kw={"width_ratios": [1.0, 1.15]})

# ---------------- LEFT: the velocities. W_out(A) > W_sep on every machine.
x = np.arange(len(MACH))
w = 0.26
axL.bar(
    x - w,
    [wsw[m]["W_sep"] for m in MACH],
    w,
    color="#444",
    label="$W_{sep}$   (the separation velocity the model actually used)",
    zorder=3,
)
axL.bar(
    x,
    [wsw[m]["W_out_A"] for m in MACH],
    w,
    color=A_C,
    label="$W_{out}$  reading A  —  $W_{u1\\xi}=U_1$   AS PUBLISHED",
    zorder=3,
)
axL.bar(
    x + w,
    [wsw[m]["W_out_B"] for m in MACH],
    w,
    color=B_C,
    hatch="///",
    ec="white",
    label="$W_{out}$  reading B  —  $W_{u2}=U_2-V_{t2}$   PROBE",
    zorder=3,
)
for i, m in enumerate(MACH):
    d = wsw[m]
    for xx, v in ((i - w, d["W_sep"]), (i, d["W_out_A"]), (i + w, d["W_out_B"])):
        axL.text(xx, v + 5, f"{v:.0f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    # the pathology: W_out(A) exceeds W_sep -> the flow ACCELERATES, yet a loss is charged
    if d["W_out_A"] > d["W_sep"]:
        axL.annotate(
            "",
            xy=(i, d["W_out_A"]),
            xytext=(i - w, d["W_sep"]),
            arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.7),
            zorder=5,
        )
    # D_eq, MEASURED -- reading B's on-switch. Eckardt sits essentially ON the threshold.
    axL.text(
        i,
        -34,
        f"$D_{{eq}}$ = {d['Deq']:.4f}\n{'STALLED' if d['stalled'] else 'unstalled'}",
        ha="center",
        va="center",
        fontsize=8.0,
        color="#c0392b" if d["stalled"] else "#666",
        fontweight="bold" if d["stalled"] else "normal",
        linespacing=1.4,
    )

axL.text(
    0.5,
    0.965,
    "READING A CHARGES A MIXING LOSS\nWHERE ITS OWN KINEMATICS SAY THE FLOW ACCELERATES\n"
    "($W_{out} > W_{sep}$ on all three machines)",
    transform=axL.transAxes,
    ha="center",
    va="top",
    fontsize=9.2,
    fontweight="bold",
    color="#c0392b",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.42", fc="#fff5f5", ec="#c0392b", lw=1.1),
)
axL.set_xticks(x)
axL.set_xticklabels(MACH, fontsize=10, fontweight="bold")
axL.set_ylabel("relative velocity at the impeller exit   [m s$^{-1}$]", fontsize=10.5)
axL.set_ylim(0, 430)
axL.set_xlim(-0.55, 2.55)
axL.legend(loc="upper left", fontsize=8.0, frameon=False, bbox_to_anchor=(0.0, 0.72))
axL.grid(axis="y", color="#eee", lw=0.8, zorder=0)
axL.set_axisbelow(True)
for s in ("top", "right"):
    axL.spines[s].set_visible(False)
axL.set_title("the mixed-out velocity, three ways", fontsize=10.5, pad=8)

# ---------------- RIGHT: the resulting PR error. And the hole where C should be.
w2 = 0.24
errs_A = [data["A"][m][1] for m in MACH]
errs_B = [data["B"][m][1] for m in MACH]
assert all(isinstance(e, float) for e in errs_A + errs_B)

axR.axhline(0, color="#111", lw=1.5, zorder=4)
axR.bar(
    x - w2,
    errs_A,
    w2,
    color=A_C,
    zorder=3,
    label="reading A — $W_{u1\\xi}=U_1$   AS PUBLISHED (the frozen model; a RESULT)",
)
axR.bar(
    x,
    errs_B,
    w2,
    color=B_C,
    hatch="///",
    ec="white",
    zorder=3,
    label="reading B — exit frame   UNTESTED HYPOTHESIS (a probe; NOT a result)",
)
# Reading C: NOT COMPUTABLE. Draw the hole, do not fill it.
axR.bar(
    x + w2,
    [0] * len(MACH),
    w2,
    color="none",
    ec=C_C,
    lw=1.6,
    ls=(0, (3, 2)),
    zorder=3,
    label="reading C — Aungier's book form   NOT COMPUTABLE: Aungier (2000) NOT HELD",
)
for i in range(len(MACH)):
    axR.add_patch(
        plt.Rectangle(
            (i + w2 / 2, -3.2), w2, 6.4, fc="none", ec=C_C, lw=1.5, ls=(0, (3, 2)), zorder=3
        )
    )
    axR.text(
        i + w2,
        0.0,
        "?",
        ha="center",
        va="center",
        fontsize=17,
        fontweight="bold",
        color="#888",
        zorder=5,
    )

for i, (a, b) in enumerate(zip(errs_A, errs_B)):
    axR.text(
        i - w2,
        a + (0.7 if a > 0 else -0.7),
        f"{a:+.2f}",
        ha="center",
        va="bottom" if a > 0 else "top",
        fontsize=9,
        fontweight="bold",
        color=A_C,
    )
    axR.text(
        i,
        b + (0.7 if b > 0 else -0.7),
        f"{b:+.2f}",
        ha="center",
        va="bottom" if b > 0 else "top",
        fontsize=9,
        fontweight="bold",
        color="#9a6b00",
    )

axR.text(
    0.5,
    0.965,
    "THE SIGN SPLIT SURVIVES EVEN READING B.\nEckardt stays NEGATIVE; HECC and CC3 stay POSITIVE.",
    transform=axR.transAxes,
    ha="center",
    va="top",
    fontsize=9.6,
    fontweight="bold",
    color="#111",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.45", fc="#fffbe6", ec="#111", lw=1.2),
)
axR.set_xticks(x)
axR.set_xticklabels(MACH, fontsize=10, fontweight="bold")
axR.set_ylabel("signed stage total-pressure-ratio error   [%]", fontsize=10.5)
axR.set_ylim(-11.0, 40.0)
axR.legend(loc="upper left", fontsize=7.9, frameon=False, bbox_to_anchor=(0.0, 0.775))
axR.grid(axis="y", color="#eee", lw=0.8, zorder=0)
axR.set_axisbelow(True)
for s in ("top", "right"):
    axR.spines[s].set_visible(False)
axR.set_title("the resulting PR error", fontsize=10.5, pad=8)

fig.suptitle(
    "F5 — the mixing-term lead.  The last open candidate for the UNIDENTIFIED pressure mechanism.",
    fontsize=12.6,
    fontweight="bold",
    y=0.995,
)
fig.text(
    0.5,
    -0.045,
    "$\\Delta h_{mix} = \\frac{1}{2}(W_{sep}-W_{out})^2$, with $W_{out}=\\mathrm{hypot}(C_{m2}A_2/\\pi D_2 b_2,\\; W_{u1\\xi})$ and $W_{u1\\xi}=U_1$ — an INLET-frame tangential velocity in an EXIT mixed-out state. "
    "THE CODE IS BYTE-FAITHFUL TO Kovář et al. (2021) Eq. (45), WHICH LITERALLY PRINTS $W^2_{u1\\xi}$: THIS IS NOT OUR BUG.\n"
    f"Mixing is Eckardt's LARGEST internal loss ({mix_share['Eckardt Rotor O'][0]:.2f} % of $U_2^2$ — {mix_share['Eckardt Rotor O'][1]:.0f} % of its internal budget) — and Eckardt is the machine carrying the negative sign. Found independently by two Phase-B auditors on different models.\n"
    "Reading B is a DIAGNOSTIC PROBE defined in this figure's own script, never in turbodesign/; nothing is adopted and no frozen coefficient is touched. It is NOT evidence, and it must not be adopted because it agrees better.\n"
    "READING C CANNOT BE DRAWN: Aungier (2000) is NOT HELD, so its form is unknown. The gap is the honest answer, and docs/centrifugal/28-prereg-aungier.md locks the predictions BEFORE the book is opened.",
    ha="center",
    va="top",
    fontsize=7.4,
    color="#555",
    linespacing=1.65,
)

fig.savefig(OUT / "fig05_mixing_lead.pdf", bbox_inches="tight", metadata={"CreationDate": None})
fig.savefig(OUT / "fig05_mixing_lead.png", dpi=190, bbox_inches="tight")
print(f"wrote {OUT / 'fig05_mixing_lead.png'}")
