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

*** KOVAR Eq. (45) IS, ON THE BALANCE OF EVIDENCE, A TYPO -- AND WE SHIPPED IT. ***
--------------------------------------------------------------------------------------
A literature sweep (29-prereg-aungier-secondary.md S1) found FOUR INDEPENDENT SECONDARY
restatements of Aungier's mixing loss. On the STATION they are UNANIMOUS, and Kovar is
the SOLE OUTLIER:

  S1  Gullu 2015,  MSc,  METU      -- cites the BOOK (Aungier 2000)   -> STATION 2
  S2  Sanz  2016,  MSc,  KTH       -- cites Aungier 1995              -> STATION 2
  S3  Gong & Chen 2014, Mech.Eng.Res. -- HELD                         -> STATION 2
  S4  Harrison 2020, PhD, Purdue, Table 2.10 p.57 -- HELD             -> STATION 2
  --  Kovar et al. 2021 -- WHAT WE TRANSCRIBED                        -> STATION 1  <- alone

AND HARRISON PRINTS KOVAR'S EQUATION TERM FOR TERM WITH ONE SUBSCRIPT DIFFERENT: same
0.5*(W_sep-W_out)^2, same two-branch W_sep, same D_eq, same dW. Only W_theta2 vs W_u1xi.

losses.py's docstring calls our transcription "verified". IT WAS -- AGAINST THE TYPO.
BEING BYTE-FAITHFUL TO A PUBLISHED SOURCE IS NOT THE SAME AS BEING RIGHT.

THE READINGS
--------------------------------------------------------------------------------------
  A  W_out = hypot(Cm_mix, U1)          AS PUBLISHED (Kovar), AS SHIPPED. A RESULT.
  B  W_out = hypot(Cm_mix, U2-Vt2)      Harrison's form.                 A PROBE.
  C  "meridional-only, NO tangential"   RETIRED -- NO SOURCE SHOWS THIS. 28-prereg's
                                        reading C guessed the shape and got the ROLE of
                                        the tangential wrong (29-prereg S1c).
  D  dh = 0.5*(Cm_wake - Cm_mix)^2      the BOOK-citing form (S1/S2/S3). A PROBE.
     Cm_wake = sqrt(W_sep^2 - (U2-Vt2)^2)

THE RESULT -- PRE-REGISTERED BEFORE IT WAS RUN (29-prereg S3)
--------------------------------------------------------------------------------------
*** CORRECT THE STATION AND THE TERM ANNIHILATES ITSELF. ***
At zero blockage on an ATTACHED impeller (D_eq <= 2):

    W_sep = W2 = hypot(Cm2, W_u2)   =>   sqrt(W_sep^2 - W_u2^2) = Cm2 = Cm_mix
    =>  dh = 0.5*(Cm2 - Cm2)^2 = 0      IDENTICALLY.

BOTH corrected readings are ANALYTICALLY ZERO. dh_mix falls 2769/1735/1198 -> ~0 J/kg.
The term can fire ONLY through exit blockage or the D_eq > 2 stall branch.

  P1 REFUTED  -- a TENTH "term that cannot fire", and this one is IN THE CANON, not in
                 our code. (Scored with a PHYSICAL tolerance: an `== 0.0` test cannot
                 detect it, because sqrt(a^2-b^2) leaves ~1e-28 J/kg of cancellation
                 noise. My first draft's test used `== 0.0` and MISSED IT. A test that
                 cannot fire catches nothing -- including one written to catch this.)
  P2 CONFIRMED -- H_doctrine SURVIVES: -1.68 / +7.21 / +20.86 %. Signs unchanged.
  P3 CONFIRMED -- the HECC gap does NOT close. It WIDENS: +5.30 % -> +7.21 %.
                  *** THE EIGHTH TIME HONEST SOURCING MOVED THE MODEL AWAY FROM THE
                      MEASUREMENT. ***
  P5 VACUOUS   -- its RATIONALE was wrong: B and D are indistinguishable because BOTH
                  annihilate the term. There was nothing to "partially restore".

NOTHING IS ADOPTED. B and D are PROBES, defined in THIS FILE, never in turbodesign/.
The primary is STILL NOT HELD -- every equation is SECONDARY. Cite "Aungier via Gullu",
never a bare "Aungier". 28-prereg-aungier.md is NOT discharged; it still needs the book.
The sources SPLIT on the algebraic form (meridional vs relative): REPORTED, NOT RESOLVED.

*** DO NOT ADOPT A READING BECAUSE IT AGREES BETTER. *** B and D move Eckardt into its
noise band -- exactly what makes them dangerous. And note they make HECC WORSE.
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


@dataclass(frozen=True)
class _MixingMeridionalProbe(ImpellerMixingAungier):
    """READING D. ⚠️ UNVERIFIED -- A DIAGNOSTIC PROBE, NOT A MODEL, NEVER ADOPTED.
    Pre-registered in docs/centrifugal/29-prereg-aungier-secondary.md BEFORE it was run.

    THE BOOK-CITING FORM. Aungier (2000) is STILL NOT HELD, but FOUR independent SECONDARY
    restatements were found, and THREE of them -- including the only one that cites the
    BOOK (Gullu 2015, METU, its ref [13]) -- give a MERIDIONAL-DIFFERENCE sudden expansion,
    not the relative-magnitude difference Kovar prints:

        Cm_wake = sqrt( W_sep^2 - W_u2^2 )      <- tangential SUBTRACTED, INSIDE the root
        Cm_mix  = Cm2 * A2 / (pi*D2*b2)
        dh_mix  = 0.5 * (Cm_wake - Cm_mix)^2    <- a difference of MERIDIONAL velocities

    This is a Borda-Carnot abrupt expansion on the MERIDIONAL component, with tangential
    momentum carried through the mix -- which is what "conservation of mass at constant
    density" actually buys. Kovar's (and Harrison's) form subtracts two full relative-
    velocity MAGNITUDES, which is not what a sudden-expansion analysis yields.

    W_u2 = U2 - Vt2 is the EXIT relative tangential (station 2), on which ALL FOUR secondary
    sources agree, and against which Kovar's `W_u1xi` (station 1) is the SOLE OUTLIER.

    *** THE PRIMARY IS NOT HELD. THIS IS SECONDARY EVIDENCE. Cite "Aungier via Gullu",
        never a bare "Aungier". The meridional-vs-relative ambiguity is REPORTED, NOT
        RESOLVED: three sources say one, two say the other, and a head-count does not
        settle a physics question. ***
    """

    def delta_h(self, state: ImpellerLossState) -> float:
        r2, b2 = state.r2, state.b2
        Z = state.Z if state.Z_exit is None else state.Z_exit
        D2 = 2.0 * r2
        W2 = state.W2
        W1xi = math.hypot(state.Vm1, state.U1)

        dW = 2.0 * math.pi * D2 * state.Vt2 / (Z * _camberline_length(state))
        Deq = ((W1xi + W2 + dW) / 2.0) / W2
        W_sep = W2 if Deq <= self.deq_threshold else W2 * Deq / self.deq_threshold

        Wu2 = state.U2 - state.Vt2  # EXIT relative tangential -- station 2

        # The wake's MERIDIONAL component, recovered from the separation velocity.
        # If the tangential exceeds W_sep the root is imaginary. That would be a REPORTABLE
        # pathology, not something to fudge -- so it returns 0 and the caller prints a flag.
        radicand = W_sep**2 - Wu2**2
        if radicand <= 0.0:
            return 0.0

        A2 = 2.0 * math.pi * r2 * b2 * (1.0 - state.blockage2)
        Cm_wake = math.sqrt(radicand)
        Cm_mix = state.Cm2 * A2 / (math.pi * D2 * b2)

        return max(self.mixing_k * (Cm_wake - Cm_mix) ** 2, 0.0)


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


# ======================================================================================
# 🛑 READING A WAS `OhLossSet()` -- AND IT WAS LABELLED "AS PUBLISHED (as shipped)".
#
# THAT LABEL BECAME A LIE THE MOMENT E-R11 LANDED. C1 adopted the exit-frame correction
# INTO `ImpellerMixingAungier` itself, so `OhLossSet()` no longer carries Kovar's Eq. (45).
# Reading A had silently become reading B, and this figure -- whose entire subject is the
# DIFFERENCE between them -- was comparing the corrected model AGAINST ITSELF. The bars
# collapsed to zero, the label offsets (written when the values were in the thousands) flew
# far outside the axes, and the saved figure ballooned to FOUR AND A HALF PAGES TALL.
#
#     THE SAME DEFECT AS fc_adoption_probe.py: A CONTROL THAT BECAME THE TREATMENT.
#     THE FIGURE DID NOT ERROR. IT KEPT DRAWING BARS. THEY WERE THE WRONG BARS.
#
# Reading A now uses `PreAdoptionMixing` -- the closure as it was ACTUALLY SHIPPED,
# recovered from git in my_scripts/preadoption_control.py and guarded, cell-for-cell,
# against the published pre-adoption table. The label is true again.
# ======================================================================================
from preadoption_control import PreAdoptionMixing  # noqa: E402

# ⚠️ THE SPY ABOVE PATCHES `ImpellerMixingAungier.delta_h`. `PreAdoptionMixing` OVERRIDES
# that method, so the patch DOES NOT REACH IT and `_CAPTURED` comes back EMPTY. Instrument
# the subclass too, or the converged-state diagnostics below silently have nothing to read.
_orig_pre_delta_h = PreAdoptionMixing.delta_h


def _spy_pre(self, state):
    _CAPTURED.append(state)
    return _orig_pre_delta_h(self, state)


PreAdoptionMixing.delta_h = _spy_pre  # figure-local instrumentation; nothing persisted

READINGS = {
    "A": _swap_mixing(OhLossSet(), PreAdoptionMixing()),
    "B": _swap_mixing(OhLossSet(), _MixingExitFrameProbe()),
    "D": _swap_mixing(OhLossSet(), _MixingMeridionalProbe()),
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


LABELS = {
    "A": "AS PUBLISHED (Kovar Eq. 45, as shipped) -- now believed to be a TYPO",
    "B": "EXIT-FRAME probe (Harrison's form)      -- UNTESTED HYPOTHESIS",
    "D": "MERIDIONAL probe (the BOOK-citing form) -- UNTESTED HYPOTHESIS, prereg R5",
}
for tag in ("A", "B", "D"):
    lab = LABELS[tag]
    print(f"  READING {tag} -- {lab}")
    for m in MACH:
        op, err, _ = data[tag][m]
        mix = _mixing_of(op)
        print(
            f"    {m:18} dh_mix = {mix:8.1f} J/kg    PR error = {err:+7.2f} %"
            f"{'   <-- IDENTICALLY ZERO (a NINTH term that cannot fire)' if mix == 0.0 else ''}"
        )
    print()

# ===================================================================== SCORE PREREG R5
# docs/centrifugal/29-prereg-aungier-secondary.md, committed 94d2b5b BEFORE reading D ran.
print("=" * 92)
print("SCORING docs/centrifugal/29-prereg-aungier-secondary.md (locked BEFORE reading D was run)")
print("=" * 92)

HECC_BAND = 0.16  # % -- the STATED 2-sigma instrument band


def _mix_of(op) -> float:
    (k,) = [k for k in op.losses.internal if "Mixing" in k]
    return op.losses.internal[k]


errA = {m: data["A"][m][1] for m in MACH}
errB = {m: data["B"][m][1] for m in MACH}
errD = {m: data["D"][m][1] for m in MACH}
mixD = {m: _mix_of(data["D"][m][0]) for m in MACH}
mixA_ref = {m: _mix_of(data["A"][m][0]) for m in MACH}

# P1 -- reading D is not identically zero on any machine.
#
# *** SCORED AGAINST A PHYSICAL TOLERANCE, NOT `== 0.0`. ***
# An `== 0.0` test CANNOT detect this term's degeneracy and my first draft's did not: reading D
# is ANALYTICALLY zero at zero blockage on an attached impeller, but it evaluates to ~1e-28 J/kg,
# not to 0.0, because sqrt(W_sep^2 - Wu2^2) loses the last bits to catastrophic cancellation.
# A test that cannot fire catches nothing -- including a test I wrote to catch exactly this.
#
# THE ALGEBRA (zero blockage, unstalled D_eq <= 2):
#     W_sep  = W2 = hypot(Cm2, Wu2)
#  => sqrt(W_sep^2 - Wu2^2) = Cm2 = Cm_mix
#  => dh = 0.5*(Cm2 - Cm2)^2 = 0    IDENTICALLY.
NEGLIGIBLE_JKG = 1.0  # J/kg -- against internal budgets of 5000-7000 J/kg, this is nothing
p1_zero = [m for m in MACH if mixD[m] < NEGLIGIBLE_JKG]
print(
    f"  P1  reading D not identically zero anywhere      "
    f"{'✅ CONFIRMED' if not p1_zero else '❌ REFUTED — DEGENERATE on ' + ', '.join(p1_zero)}"
    f"\n        dh_mix(D) = {', '.join(f'{m.split()[-1]} {mixD[m]:.2f}' for m in MACH)} J/kg"
    f"   (vs {mixA_ref['Eckardt Rotor O']:.0f} / {mixA_ref['NASA HECC']:.0f} / "
    f"{mixA_ref['NASA CC3']:.0f} J/kg as shipped)"
)
if p1_zero:
    print(
        "        *** A TENTH 'TERM THAT CANNOT FIRE'. Corrected to station 2, Aungier's mixing loss\n"
        "            is ANALYTICALLY ZERO for an ATTACHED, UNBLOCKED impeller -- under BOTH corrected\n"
        "            readings (B and D). It can only fire through exit blockage or the D_eq>2 stall\n"
        "            branch. The prereg named this outcome in advance: 'every reading of this loss is\n"
        "            degenerate -- which would itself be the result.' IT IS THE RESULT."
    )

# P2 -- H_doctrine survives: Eckardt NEGATIVE, HECC and CC3 POSITIVE
p2 = errD["Eckardt Rotor O"] < 0 < min(errD["NASA HECC"], errD["NASA CC3"])
print(
    f"  P2  H_doctrine SURVIVES (Eckardt -, HECC/CC3 +)  "
    f"{'✅ CONFIRMED' if p2 else '❌ REFUTED -- H_doctrine IS DEAD, THIS IS THE HEADLINE'}"
    f"   ({', '.join(f'{errD[m]:+.2f}' for m in MACH)} %)"
)

# P3 -- reading D does NOT close the HECC gap (stays worse than +-1.6 %)
hecc_D = abs(errD["NASA HECC"])
p3 = hecc_D > 10.0 * HECC_BAND
print(
    f"  P3  D does NOT close the HECC gap (>1.6 %)       "
    f"{'✅ CONFIRMED' if p3 else '❌ REFUTED -- THE MECHANISM IS IDENTIFIED. REWRITE THE PAPER.'}"
    f"   (HECC {errD['NASA HECC']:+.2f} % = {hecc_D / HECC_BAND:.0f}x the band)"
)

# P4 -- no per-machine coefficient needed (one set, all machines -- true by construction here)
print(
    "  P4  no per-machine coefficient needed            ✅ CONFIRMED by construction (one probe, all 3)"
)

# P5 -- D moves Eckardt LESS than B does.
# Scored honestly: they are the SAME to within 0.01 pp, because BOTH collapse the term to ~0.
# The rationale behind P5 (that D would "partially restore the loss B destroys") was WRONG --
# there is nothing to restore, because both readings are analytically degenerate.
dB = abs(errB["Eckardt Rotor O"] - errA["Eckardt Rotor O"])
dD = abs(errD["Eckardt Rotor O"] - errA["Eckardt Rotor O"])
same = abs(dD - dB) < 0.01
print(
    f"  P5  D moves Eckardt LESS than B does             "
    f"{'⚠️  VACUOUS — B and D are INDISTINGUISHABLE' if same else ('✅ CONFIRMED' if dD < dB else '❌ REFUTED')}"
    f"\n        B: {dB:+.3f} pp   D: {dD:+.3f} pp   (both from reading A)"
)
if same:
    print(
        "        The PREDICTION'S RATIONALE WAS WRONG: P5 assumed D would 'partially restore the\n"
        "        loss B destroys'. There is nothing to restore -- both readings are analytically\n"
        "        degenerate, so they land on the SAME answer. The prereg's reasoning failed even\n"
        "        where its direction did not."
    )

# ---- THE DIRECTION OF P3, and it is the headline.
d_hecc = errD["NASA HECC"] - errA["NASA HECC"]
print(
    f"\n  ⚠️  HECC moved {d_hecc:+.2f} pp — {'AWAY FROM' if abs(errD['NASA HECC']) > abs(errA['NASA HECC']) else 'TOWARD'}"
    f" the measurement ({errA['NASA HECC']:+.2f} % → {errD['NASA HECC']:+.2f} %)."
)
print(
    "      *** THE EIGHTH TIME HONEST SOURCING HAS MOVED THE MODEL AWAY FROM THE MEASUREMENT. ***"
)
print("=" * 92 + "\n")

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
A_C, B_C, D_C = "#0072B2", "#E69F00", "#009E73"
COL = {"A": A_C, "B": B_C, "D": D_C}
HATCH = {"A": None, "B": "///", "D": "\\\\\\"}
TITLE = {
    "A": "A — $W_{u1\\xi}=U_1$  (inlet)\nAS PUBLISHED · AS SHIPPED",
    "B": "B — $W_{u2}=U_2-V_{t2}$  (exit)\nHarrison's form · PROBE",
    "D": "D — meridional difference\nthe BOOK-citing form · PROBE",
}

fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.8, 6.4), gridspec_kw={"width_ratios": [1.0, 1.05]})
x = np.arange(len(MACH))
w = 0.26
_ymax = max(_mixing_of(data[t][m][0]) for t in ("A", "B", "D") for m in MACH) * 2.15

# ---------------- LEFT: the mixing loss itself. Correcting the station ANNIHILATES it.
for i, tag in enumerate(("A", "B", "D")):
    vals = [_mixing_of(data[tag][m][0]) for m in MACH]
    axL.bar(
        x + (i - 1) * w,
        vals,
        w,
        color=COL[tag],
        hatch=HATCH[tag],
        ec="white",
        zorder=3,
        label=TITLE[tag],
    )
    for xx, v in zip(x + (i - 1) * w, vals):
        # Offset RELATIVE TO THE DATA, never an absolute "+70" -- that literal assumed the
        # bars were in the thousands, and when the adoption collapsed them to zero it threw
        # every label clean outside the axes and blew the saved bounding box to four pages.
        axL.text(
            xx,
            max(v, 0) + 0.02 * _ymax,
            f"{v:.0f}" if v >= 1.0 else "≈0",
            ha="center",
            va="bottom",
            fontsize=8.4,
            fontweight="bold",
            color=COL[tag] if v >= 1.0 else "#c0392b",
        )

# *** THE CALLOUT GOES ABOVE THE DATA, NEVER ON TOP OF IT. ***
# An earlier draft floated this box in the middle of the axes, where it COVERED the HECC
# bar (1735 J/kg) and its label completely. A figure that hides a bar is a figure nobody
# can check -- the same defect as the F3 loop and the self-intersecting passage.
# The y-limit below is set from the tallest bar so the box can never collide with one.
axL.text(
    0.5,
    0.985,
    "CORRECT THE STATION AND THE TERM VANISHES.\n"
    "$\\Delta h_{mix}$: "
    + " / ".join(f"{_mixing_of(data['A'][m][0]):.0f}" for m in MACH)
    + "  →  ≈ 0 J kg$^{-1}$\n\n"
    "At zero blockage on an ATTACHED impeller,\n"
    "$W_{sep}=W_2=\\mathrm{hypot}(C_{m2},W_{u2})$, so BOTH corrected\n"
    "readings are ANALYTICALLY ZERO.",
    transform=axL.transAxes,
    ha="center",
    va="top",
    fontsize=9.4,
    fontweight="bold",
    color="#c0392b",
    linespacing=1.6,
    bbox=dict(boxstyle="round,pad=0.5", fc="#fff5f5", ec="#c0392b", lw=1.3),
)
axL.set_xticks(x)
axL.set_xticklabels(MACH, fontsize=10, fontweight="bold")
axL.set_ylabel("impeller mixing loss  $\\Delta h_{mix}$   [J kg$^{-1}$]", fontsize=10.5)
axL.set_ylim(0, _ymax)  # headroom for the callout, computed from the bars
axL.legend(
    loc="center left",
    # Over the SHORT bars and BELOW the callout -- collides with neither. The tallest bar
    # (Eckardt) reaches ~0.47 of the axis and its data label sits just above that, so the
    # legend must not extend left across it.
    bbox_to_anchor=(0.42, 0.50),
    fontsize=7.8,
    frameon=False,
    labelspacing=0.8,
)
axL.grid(axis="y", color="#eee", lw=0.8, zorder=0)
axL.set_axisbelow(True)
for s in ("top", "right"):
    axL.spines[s].set_visible(False)
axL.set_title("the mixing loss, three readings", fontsize=10.5, pad=8)

# ---------------- RIGHT: the resulting PR error.
axR.axhline(0, color="#111", lw=1.5, zorder=4)
for i, tag in enumerate(("A", "B", "D")):
    errs = [data[tag][m][1] for m in MACH]
    axR.bar(x + (i - 1) * w, errs, w, color=COL[tag], hatch=HATCH[tag], ec="white", zorder=3)
    for xx, v in zip(x + (i - 1) * w, errs):
        # stagger by reading so adjacent labels cannot collide
        dy = (0.75 + 1.55 * (i % 2)) if v > 0 else -(0.75 + 1.55 * (i % 2))
        axR.text(
            xx,
            v + dy,
            f"{v:+.2f}",
            ha="center",
            va="bottom" if v > 0 else "top",
            fontsize=8.2,
            fontweight="bold",
            color=COL[tag],
        )

axR.text(
    0.5,
    0.985,
    "THE SIGN SPLIT SURVIVES BOTH CORRECTIONS.\nEckardt stays NEGATIVE; HECC and CC3 stay POSITIVE.",
    transform=axR.transAxes,
    ha="center",
    va="top",
    fontsize=9.6,
    fontweight="bold",
    color="#111",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.45", fc="#fffbe6", ec="#111", lw=1.2),
)
# The eighth time honest sourcing moved it AWAY.
axR.annotate(
    "",
    xy=(1 + w, errD["NASA HECC"] - 0.3),
    xytext=(1 - w, errA["NASA HECC"] + 0.3),
    arrowprops=dict(arrowstyle="->", color="#c0392b", lw=2.0),
    zorder=6,
)
axR.text(
    1.05,
    12.6,
    f"HECC {errA['NASA HECC']:+.2f} % → {errD['NASA HECC']:+.2f} %\n"
    "FURTHER FROM NASA.\nThe EIGHTH time honest sourcing\nmoved the model AWAY.",
    ha="center",
    va="center",
    fontsize=8.8,
    fontweight="bold",
    color="#c0392b",
    linespacing=1.55,
    bbox=dict(boxstyle="round,pad=0.42", fc="#fff5f5", ec="#c0392b", lw=1.1),
)
axR.set_xticks(x)
axR.set_xticklabels(MACH, fontsize=10, fontweight="bold")
axR.set_ylabel("signed stage total-pressure-ratio error   [%]", fontsize=10.5)
axR.set_ylim(-8.0, 30.0)
axR.grid(axis="y", color="#eee", lw=0.8, zorder=0)
axR.set_axisbelow(True)
for s in ("top", "right"):
    axR.spines[s].set_visible(False)
axR.set_title("the resulting PR error", fontsize=10.5, pad=8)

fig.suptitle(
    "F5 — the mixing term.  Our code is byte-faithful to a published TYPO — and correcting it kills the term.",
    fontsize=12.4,
    fontweight="bold",
    y=1.0,
)
# 🛑 THE ESSAY THAT USED TO LIVE HERE IS NOW THE LaTeX CAPTION (see fig:mixing, section 8).
#
# A ~200-word fig.text() block sat at y = -0.055 with `bbox_inches="tight"`, and it blew the
# saved bounding box out to 1201 x 4449 pt -- a figure 3.7x TALLER THAN IT IS WIDE, and
# roughly FOUR AND A HALF TIMES THE HEIGHT OF THE PAGE it was meant to go on. LaTeX said
# "Float too large for page by 1041pt" and the figure could not be placed at all.
#
# It is also the wrong place for it on principle:
#
#     PROSE BAKED INTO A PNG IS PROSE NO GUARD CAN READ, NO READER CAN SEARCH,
#     AND NO TYPESETTER CAN SET.
#
# The provenance it carried (the Kovar Eq. 45 typo, the four secondary restatements, the
# pre-registration, P1/P2/P3) is LOAD-BEARING and is NOT lost -- it is in the caption, where
# it is searchable text and where the paper's rules apply to it.


fig.savefig(OUT / "fig05_mixing_lead.pdf", bbox_inches="tight", metadata={"CreationDate": None})
fig.savefig(OUT / "fig05_mixing_lead.png", dpi=190, bbox_inches="tight")
print(f"wrote {OUT / 'fig05_mixing_lead.png'}")
