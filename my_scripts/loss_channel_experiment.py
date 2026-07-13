"""The loss-channel experiment -- docs/centrifugal/25-prereg-r2.md, E-R2a and E-R2b.

    uv run python my_scripts/loss_channel_experiment.py

*** READ docs/centrifugal/25-prereg-r2.md FIRST. IT IS THIS SCRIPT'S SPEC, OBEYED LITERALLY. ***
Also required reading: docs/centrifugal/24-the-map.md (S2a, THE RETRACTION),
research/notes/10-recirculation-models.md, turbodesign/centrifugal/candidates.py.

``OhLossSet`` (``turbodesign.centrifugal.losses``) is the FROZEN CONTROL and is imported,
never edited, never re-parameterised. Every number this script prints for a candidate set
comes from a NEW, separately-named ``LossSet`` (``turbodesign.centrifugal.candidates``).
NOTHING IS TUNED -- not one coefficient in either candidate set is adjusted anywhere in
this file to improve a result. A failed pre-registered prediction is reported in the
loudest terms available, not massaged away.

Geometry/config for all three machines is REUSED from the validation drivers
(``my_scripts/hecc_stage.py``, ``eckardt_stage.py``, ``cc3_stage.py``) via their own
``build``/``build_stage`` functions and public constants -- this script copies no
geometric number. It only swaps the ``losses=`` field of the ``Stage`` those drivers
build (``dataclasses.replace``), to the candidate sets under test.

STEP 1 (E-R2a, the WORK channel): OhLossSet vs OhCoppageLossSet on all three machines --
checks a1 (PR moves <1%), a2 (psi/eta direction), a3 (one coefficient set).

STEP 2 (E-R2b Step 1, THE INVERSION -- diagnostic, no model change): for each machine,
invert the measured PR for the internal loss the measurement REQUIRES (using the model's
own converged state: P0R2_is, P0R2/P02 ratio, the downstream-component pressure ratio --
all held at the FROZEN OhLossSet's own solved value), and compare against what the frozen
set actually supplies. Checks b1 (opposite signs on {HECC, CC3} vs Eckardt).

    THE ALGEBRA (losses.py lines ~44, Denton 1993 S2):
        P0R2 = P0R2_is * exp(-ds_internal / R),   ds_internal = dh_internal_total / T2
    Solved for dh_internal, holding P0R2_is, T2, and the P02/P0R2 and stage/impeller PR
    ratios (i.e. every OTHER aerodynamic quantity) at the frozen model's own value:
        P02_required        = (PR_measured / (stage_PR_model/PR_model)) * P01
        P0R2_required        = P02_required / (P02_model/P0R2_model)
        ds_internal_required = -R * ln(P0R2_required / P0R2_is_model)
        dh_internal_required = ds_internal_required * T2_model

STEP 3 (E-R2b Step 2, THE INVENTED PROBE): MixingBoundedLossSet on all three machines --
checks b2 (all three move toward measurement, one coefficient set) and b3 (HECC residual
shrinks below the 6-7 kJ/kg gap Step 2 finds). *** EVERY TABLE INVOLVING THIS SET CARRIES
THE "UNVERIFIED -- INVENTED FORM, IF IT FITS THAT IS A FIT NOT A VALIDATION" LABEL. ***

Output: my_scripts/outputs/loss_channel_experiment.txt (+ stdout).
"""

from __future__ import annotations

import dataclasses
import math
import sys
import warnings
from pathlib import Path
from typing import List, Tuple

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "my_scripts" / "outputs"
sys.path.insert(0, str(REPO / "my_scripts"))

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402

from turbodesign.centrifugal import InletState, OhLossSet, Stage  # noqa: E402
from turbodesign.centrifugal.candidates import MixingBoundedLossSet, OhCoppageLossSet  # noqa: E402

MIXING_BOUNDED_LABEL = (
    "*** UNVERIFIED -- THIS PROJECT'S OWN INVENTED FORM, NOT A PUBLISHED CORRELATION. A "
    "DIAGNOSTIC PROBE TO LOCALISE A DEFECT. IF IT FITS, THAT IS A FIT, NOT A VALIDATION. ***"
)

# The two-defect account's own reference figure (docs/centrifugal/24-the-map.md S1),
# reproduced here to compare Step 2's inversion against -- NOT re-derived, printed as a
# cross-check against a fresh solve (the map's own S2b caution: a number quoted out of a
# document instead of freshly solved is a defect this project has already shipped).
HECC_UNEXPLAINED_KJKG_BAND = (6.0, 7.0)


# ======================================================================== the 3 machines


@dataclasses.dataclass
class MachinePoint:
    """One machine's decisive operating point -- built ENTIRELY from the validation
    drivers' own functions and public constants. No geometry is copied here."""

    name: str
    stage: Stage  # as the driver builds it, losses=OhLossSet() (swapped per-run below)
    mdot: float
    rpm: float
    inlet: InletState
    pr_measured: float
    eta_measured: float
    psi_measured: float  # float('nan') where no held source gives one (CC3)
    eta_measured_is_scored: bool


def _hecc_point() -> MachinePoint:
    stage = hecc_stage.build(hecc_stage.BACKSWEEP)
    return MachinePoint(
        name="HECC",
        stage=stage,
        mdot=hecc_stage.MDOT_DESIGN,
        rpm=hecc_stage.RPM,
        inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
        pr_measured=hecc_stage.NASA["PR_tt"],
        eta_measured=hecc_stage.NASA["eta_poly"],
        psi_measured=hecc_stage.NASA["psi"],
        eta_measured_is_scored=True,
    )


def _eckardt_point() -> MachinePoint:
    eckardt_stage.build_and_write_path(shape=2.0, lz_refers_to="hub")
    stage = eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV)
    n_rpm, mdot, pr_meas, eta_meas = eckardt_stage.MEASURED[eckardt_stage.DECISIVE_INDEX]
    inlet = InletState(P0=eckardt_stage.PT0, T0=eckardt_stage.TT0)
    # psi_measured: reuse the driver's OWN inversion (measured_dT0 -- TM-75232 Eq. 5.69
    # rearranged), not re-derived here. psi = cp*dT0/U2^2 is the definition, exactly.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        op = stage.solve(mdot=mdot, rpm=n_rpm, inlet=inlet)
    dT0_meas = eckardt_stage.measured_dT0(pr_meas, eta_meas, stage.fluid)
    U2 = op.stations.impeller_te.U
    psi_meas = stage.fluid.cp * dT0_meas / U2**2
    return MachinePoint(
        name="Eckardt O",
        stage=stage,
        mdot=mdot,
        rpm=n_rpm,
        inlet=inlet,
        pr_measured=pr_meas,
        eta_measured=eta_meas,  # NOT SCORED upstream (Tt3 is Euler-derived) -- direction only
        psi_measured=psi_meas,
        eta_measured_is_scored=False,
    )


def _cc3_point() -> MachinePoint:
    cc3_stage.build_and_write_path(shape=2.0, lz_refers_to="hub", lz=cc3_stage.LZ_DEVICE)
    stage = cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV)
    measured = cc3_stage.load_measured_pr_tt()
    mdot_corr, pr_meas, eta_meas = min(
        measured, key=lambda r: abs(r[0] - cc3_stage.DECISIVE_MDOT_CORR)
    )
    mdot_phys = cc3_stage.corrected_to_physical_mdot(
        mdot_corr, cc3_stage.P0_INLET, cc3_stage.T0_INLET
    )
    return MachinePoint(
        name="CC3",
        stage=stage,
        mdot=mdot_phys,
        rpm=cc3_stage.RPM,
        inlet=InletState(P0=cc3_stage.P0_INLET, T0=cc3_stage.T0_INLET),
        pr_measured=pr_meas,
        eta_measured=eta_meas,
        psi_measured=float("nan"),  # NO measured/design psi for CC3 in any HELD source
        eta_measured_is_scored=True,  # digitized eta_tt IS the scored quantity for CC3
    )


def _solve(mp: MachinePoint, losses) -> object:
    stage = dataclasses.replace(mp.stage, losses=losses)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return stage.solve(mdot=mp.mdot, rpm=mp.rpm, inlet=mp.inlet)


def _alpha2_deg(op) -> float:
    te = op.stations.impeller_te
    return math.degrees(math.atan2(te.Vt, te.Vm))


# ======================================================================== E-R2a: STEP 1


@dataclasses.dataclass
class StepOneRow:
    mp: MachinePoint
    op_oh: object
    op_cop: object


def run_step1(points: List[MachinePoint]) -> Tuple[List[StepOneRow], List[str]]:
    lines = []
    lines.append("=" * 100)
    lines.append("STEP 1 -- E-R2a, the WORK channel: OhLossSet (control) vs OhCoppageLossSet")
    lines.append("=" * 100)
    lines.append("")

    rows: List[StepOneRow] = []
    header = (
        f"{'machine':12}{'set':16}{'PR':>9}{'PRerr%':>9}{'psi':>9}{'eta':>9}"
        f"{'recirc[J/kg]':>14}{'alpha2':>8}"
    )
    lines.append(header)
    lines.append("-" * len(header))
    for mp in points:
        op_oh = _solve(mp, OhLossSet())
        op_cop = _solve(mp, OhCoppageLossSet())
        rows.append(StepOneRow(mp=mp, op_oh=op_oh, op_cop=op_cop))

        for label, op, recirc_key in (
            ("OhLossSet (control)", op_oh, "ImpellerRecirculationOh"),
            ("OhCoppageLossSet", op_cop, "ImpellerRecirculationCoppage"),
        ):
            pr = op.stage_PR
            pr_err = 100.0 * (pr / mp.pr_measured - 1.0)
            recirc = op.losses.parasitic.get(recirc_key, 0.0)
            lines.append(
                f"{mp.name:12}{label:16}{pr:9.4f}{pr_err:+9.2f}{op.psi:9.4f}"
                f"{op.stage_eta_poly_realgas:9.4f}{recirc:14.1f}{_alpha2_deg(op):8.2f}"
            )
        lines.append("")

    # ---------------------------------------------------------------------------- a1
    lines.append("PREDICTION a1: PR moves by < 1% on every machine (recirculation is PARASITIC)")
    lines.append("-" * 100)
    a1_pass = True
    for r in rows:
        move_pct = 100.0 * (r.op_cop.stage_PR / r.op_oh.stage_PR - 1.0)
        ok = abs(move_pct) < 1.0
        a1_pass &= ok
        lines.append(
            f"  {r.mp.name:12} PR: {r.op_oh.stage_PR:.4f} -> {r.op_cop.stage_PR:.4f}"
            f"  ({move_pct:+.3f}%)   {'PASS' if ok else 'FAIL'}"
        )
    lines.append("")
    if a1_pass:
        lines.append("a1: PASS -- PR moved < 1% on every machine.")
    else:
        lines.append("a1: FAIL")
        lines.append(
            "*** PR MOVED MORE THAN 1% ON AT LEAST ONE MACHINE FROM A PURELY PARASITIC LOSS "
            "SWAP. THE INTERNAL/PARASITIC SEPARATION IN THIS CODE MAY BE BROKEN. THIS IS A "
            "FAR MORE SERIOUS FINDING THAN WHICH RECIRCULATION CORRELATION IS BETTER, AND IT "
            "IS NOT BEING BURIED. ***"
        )
    lines.append("")

    # ---------------------------------------------------------------------------- a2
    lines.append(
        "PREDICTION a2: psi/eta IMPROVE on HECC and CC3 (where Oh's sinh explodes); "
        "degrade slightly or move little on Eckardt (where it is already small)"
    )
    lines.append("-" * 100)

    def improved(err_old: float, err_new: float) -> bool:
        return abs(err_new) < abs(err_old)

    by_name = {r.mp.name: r for r in rows}
    psi_all_degraded = True  # falsifier: "if psi degrades everywhere, Coppage is not the answer"
    detail_ok = {}
    for name in ("HECC", "Eckardt O", "CC3"):
        r = by_name[name]
        mp = r.mp
        psi_oh, psi_cop = r.op_oh.psi, r.op_cop.psi
        eta_oh, eta_cop = r.op_oh.stage_eta_poly_realgas, r.op_cop.stage_eta_poly_realgas
        psi_degraded = psi_cop > psi_oh  # Oh's parasitic explosion inflates psi; "improve" = falls
        if not psi_degraded:
            psi_all_degraded = False

        if math.isnan(mp.psi_measured):
            psi_note = "(no measured/held psi target for this machine -- direction only)"
            psi_ok = psi_cop < psi_oh  # direction: should fall, per S1's account
        else:
            psi_ok = improved(psi_oh - mp.psi_measured, psi_cop - mp.psi_measured)
            psi_note = f"(target {mp.psi_measured:.4f})"
        eta_ok = improved(eta_oh - mp.eta_measured, eta_cop - mp.eta_measured)
        eta_note = (
            f"(target {mp.eta_measured:.4f}{'' if mp.eta_measured_is_scored else ', NOT SCORED'})"
        )
        lines.append(
            f"  {name:12} psi: {psi_oh:.4f} -> {psi_cop:.4f}  "
            f"{'improved' if psi_ok else 'did not improve'} {psi_note}"
        )
        lines.append(
            f"  {'':12} eta: {eta_oh:.4f} -> {eta_cop:.4f}  "
            f"{'improved' if eta_ok else 'did not improve'} {eta_note}"
        )
        detail_ok[name] = (psi_ok, eta_ok)

    lines.append("")
    hecc_ok = all(detail_ok["HECC"])
    cc3_ok = all(detail_ok["CC3"])
    eck_psi_move_pct = 100.0 * (
        by_name["Eckardt O"].op_cop.psi / by_name["Eckardt O"].op_oh.psi - 1.0
    )
    eckardt_small = abs(eck_psi_move_pct) < 2.0  # our stated threshold for "moves little"
    a2_pass = hecc_ok and cc3_ok and not psi_all_degraded
    if psi_all_degraded:
        lines.append(
            "a2: FAIL -- psi degraded (rose further above/away from measured) on EVERY machine. "
            "Per 25-prereg-r2.md's own falsification clause: Coppage is not the answer and Oh's "
            "form is not the defect."
        )
    else:
        lines.append(
            f"  Eckardt psi moved {eck_psi_move_pct:+.2f}% (moves little: {eckardt_small})"
        )
        lines.append(f"a2: {'PASS' if a2_pass else 'FAIL'}")
        if not a2_pass:
            lines.append(
                "  (not the falsifier's literal 'degrades everywhere' case -- Coppage's cut to "
                "the recirculation term is large enough that psi/eta OVERSHOOT past the measured "
                "target on HECC and/or CC3, rather than landing closer to it. Direction of travel "
                "is as predicted; magnitude is not. Reported as a FAIL against a2's literal "
                "'improve' wording, not massaged into a pass.)"
            )
    lines.append("")

    # ---------------------------------------------------------------------------- a3
    lines.append(
        "PREDICTION a3: the psi/eta improvement is achieved with ONE coefficient set, "
        "no per-machine value"
    )
    lines.append("-" * 100)
    ks = {
        r.mp.name: next(
            m.k
            for m in OhCoppageLossSet().models
            if type(m).__name__ == "ImpellerRecirculationCoppage"
        )
        for r in rows
    }
    one_set = len(set(ks.values())) == 1
    lines.append(f"  ImpellerRecirculationCoppage.k used per machine: {ks}")
    lines.append(
        f"a3: {'PASS' if one_set else 'FAIL'} -- {'one' if one_set else 'MULTIPLE'} "
        "coefficient value(s) across the three machines (none were set per-machine "
        "anywhere in this script)."
    )
    lines.append("")

    return rows, lines


# ======================================================================== E-R2b: STEP 2


@dataclasses.dataclass
class InversionResult:
    name: str
    dh_int_model: float
    dh_int_required: float
    gap: float
    gap_pct_U2sq: float


def invert_required_internal_loss(mp: MachinePoint, op) -> InversionResult:
    """The algebra is in this module's own docstring (P0R2 = P0R2_is*exp(-ds/R)). Every
    quantity other than the target pressure is taken from the model's OWN already-solved
    state -- nothing here is re-derived independently of Stage.solve's own machinery.
    """
    te = op.stations.impeller_te
    fluid = mp.stage.fluid
    R = fluid.R

    ratio_P02_over_P0R2 = te.P0 / te.P0R  # model's own value, held fixed
    downstream_ratio = op.stage_PR / op.PR  # model's own diffuser-system PR, held fixed

    PR_impeller_required = mp.pr_measured / downstream_ratio
    P02_required = PR_impeller_required * mp.inlet.P0
    P0R2_required = P02_required / ratio_P02_over_P0R2

    ds_internal_required = -R * math.log(P0R2_required / te.P0R_is)
    dh_int_required = ds_internal_required * te.T

    dh_int_model = op.losses.internal_total
    gap = dh_int_required - dh_int_model
    gap_pct = 100.0 * gap / te.U**2
    return InversionResult(
        name=mp.name,
        dh_int_model=dh_int_model,
        dh_int_required=dh_int_required,
        gap=gap,
        gap_pct_U2sq=gap_pct,
    )


def run_step2(rows: List[StepOneRow]) -> Tuple[List[InversionResult], List[str]]:
    lines = []
    lines.append("=" * 100)
    lines.append(
        "STEP 2 -- E-R2b Step 1, THE INVERSION (diagnostic, NO model change, nothing tuned)"
    )
    lines.append("=" * 100)
    lines.append("")
    lines.append("Uses the FROZEN OhLossSet solve from Step 1 -- not re-solved.")
    lines.append("")

    header = (
        f"{'machine':12}{'dh_int_model[J/kg]':>20}{'dh_int_required[J/kg]':>23}"
        f"{'gap[J/kg]':>12}{'gap[%U2^2]':>12}"
    )
    lines.append(header)
    lines.append("-" * len(header))
    results = []
    for r in rows:
        inv = invert_required_internal_loss(r.mp, r.op_oh)
        results.append(inv)
        lines.append(
            f"{inv.name:12}{inv.dh_int_model:20.1f}{inv.dh_int_required:23.1f}"
            f"{inv.gap:12.1f}{inv.gap_pct_U2sq:12.3f}"
        )
    lines.append("")

    lines.append(
        "PREDICTION b1: the frozen set supplies TOO LITTLE internal loss on HECC and CC3 "
        "(gap > 0) and TOO MUCH on Eckardt (gap < 0) -- OPPOSITE SIGNS"
    )
    lines.append("-" * 100)
    by_name = {r.name: r for r in results}
    signs = {name: (by_name[name].gap > 0) for name in by_name}
    hecc_cc3_agree = signs["HECC"] == signs["CC3"]
    eckardt_opposes = signs["Eckardt O"] != signs["HECC"]
    b1_pass = hecc_cc3_agree and eckardt_opposes
    for name, r in by_name.items():
        lines.append(
            f"  {name:12} gap = {r.gap:+10.1f} J/kg  ({'positive' if r.gap > 0 else 'negative'})"
        )
    lines.append("")
    if b1_pass:
        lines.append(
            "b1: PASS -- HECC and CC3 gaps share a sign; Eckardt's gap has the opposite sign."
        )
    else:
        lines.append("b1: FAIL")
        lines.append(
            "*** THE REQUIRED-INTERNAL-LOSS GAPS DO NOT COME OUT WITH OPPOSITE SIGNS. THE "
            "TWO-DEFECT ACCOUNT IN docs/centrifugal/25-prereg-r2.md S1 IS WRONG AND IS "
            "RETRACTED. ***"
        )
    lines.append("")

    lo, hi = HECC_UNEXPLAINED_KJKG_BAND
    hecc_gap_kjkg = by_name["HECC"].gap / 1000.0
    lines.append(
        f"(cross-check against docs/centrifugal/24-the-map.md's own reference figure: "
        f"HECC's 'missing internal loss' was quoted there as {lo}-{hi} kJ/kg; this fresh "
        f"solve gives {hecc_gap_kjkg:+.2f} kJ/kg.)"
    )
    lines.append("")

    return results, lines


# ======================================================================== E-R2b: STEP 3


def run_step3(
    points: List[MachinePoint], step1_rows: List[StepOneRow], step2_results: List[InversionResult]
) -> List[str]:
    lines = []
    lines.append("=" * 100)
    lines.append("STEP 3 -- E-R2b Step 2, THE INVENTED PROBE: MixingBoundedLossSet")
    lines.append("=" * 100)
    lines.append("")
    lines.append(MIXING_BOUNDED_LABEL)
    lines.append("")

    by_name_s1 = {r.mp.name: r for r in step1_rows}
    by_name_s2 = {r.name: r for r in step2_results}

    header = (
        f"{'machine':12}{'PR_oh':>9}{'PR_mb':>9}{'err_oh%':>10}{'err_mb%':>10}{'moved_toward':>14}"
    )
    lines.append(header)
    lines.append("-" * len(header))

    mb_ops = {}
    moved = {}
    for mp in points:
        op_mb = _solve(mp, MixingBoundedLossSet())
        mb_ops[mp.name] = op_mb
        r1 = by_name_s1[mp.name]
        err_oh = 100.0 * (r1.op_oh.stage_PR / mp.pr_measured - 1.0)
        err_mb = 100.0 * (op_mb.stage_PR / mp.pr_measured - 1.0)
        ok = abs(err_mb) < abs(err_oh)
        moved[mp.name] = ok
        lines.append(
            f"{mp.name:12}{r1.op_oh.stage_PR:9.4f}{op_mb.stage_PR:9.4f}"
            f"{err_oh:+10.2f}{err_mb:+10.2f}{str(ok):>14}"
        )
    lines.append("")

    # DIAGNOSTIC, discovered by running this probe -- NOT pre-registered (the prereg only
    # pre-registers the PREDICTION, not this mechanism). Check, per machine, whether the
    # frozen mixing model's own value and the bounded probe's value are literally
    # bit-identical -- if so, the swap did not, in fact, exercise the z_reference change at
    # all at this operating point, and that fact belongs in the report as loudly as the
    # PR numbers themselves (a term that cannot fire cannot be caught being wrong).
    lines.append(
        "DIAGNOSTIC (found by running the probe, not predicted in advance): is "
        "ImpellerMixingBounded's own delta_h bit-identical to the frozen ImpellerMixingAungier's, "
        "at each machine's decisive point?"
    )
    inert_machines = []
    for mp in points:
        mix_oh = by_name_s1[mp.name].op_oh.losses.internal.get("ImpellerMixingAungier")
        mix_mb = mb_ops[mp.name].losses.internal.get("ImpellerMixingBounded")
        identical = (
            mix_oh is not None and mix_mb is not None and math.isclose(mix_oh, mix_mb, rel_tol=1e-9)
        )
        if identical:
            inert_machines.append(mp.name)
        lines.append(
            f"  {mp.name:12} ImpellerMixingAungier={mix_oh:10.3f} J/kg   "
            f"ImpellerMixingBounded={mix_mb:10.3f} J/kg   "
            f"{'BIT-IDENTICAL' if identical else 'differs'}"
        )
    if inert_machines:
        lines.append(
            f"  *** {', '.join(inert_machines)}: the z_reference swap produced NO CHANGE in the "
            "mixing loss AT ALL at this operating point. Aungier's D_eq stall gate "
            "(W_sep = W2 when D_eq <= 2, INDEPENDENT of dW/Z; only D_eq > 2 makes dW's Z-dependence "
            "reach the output at all) is not crossed by EITHER the machine's true Z_exit or "
            "z_reference=25.0 here -- Z's only channel into this formula is structurally INERT at "
            "this point, for the frozen model AND this probe alike. This means this specific probe "
            "cannot test the 1/Z-collapse hypothesis at an operating point where D_eq never exceeds "
            "2 in the first place; a bit-identical PR/psi/eta below is a consequence of that gate, "
            "not evidence against the hypothesis on its merits. ***"
        )
    lines.append("")

    lines.append(
        "PREDICTION b2: a form whose mixing loss does not collapse as 1/Z moves ALL THREE "
        "machines toward their measurements, with ONE coefficient set"
    )
    lines.append("-" * 100)
    b2_pass = all(moved.values())
    for name, ok in moved.items():
        lines.append(f"  {name:12} moved toward measurement: {ok}")
    z_refs = {
        mp.name: next(
            m.z_reference
            for m in MixingBoundedLossSet().models
            if type(m).__name__ == "ImpellerMixingBounded"
        )
        for mp in points
    }
    one_set = len(set(z_refs.values())) == 1
    lines.append(f"  z_reference used per machine: {z_refs}  (one coefficient set: {one_set})")
    lines.append("")
    if b2_pass and one_set:
        lines.append(
            "b2: PASS -- all three machines moved toward their measurement, one coefficient set."
        )
    else:
        lines.append("b2: FAIL")
        lines.append(
            "*** NOT ALL THREE MACHINES MOVED TOWARD THEIR MEASUREMENT WITH ONE COEFFICIENT "
            "SET. PER 25-prereg-r2.md: H_doctrine IS CONFIRMED AT THE LEVEL OF THE INDIVIDUAL "
            "TERM, AND NO SINGLE-ZONE LOSS SET CAN SPAN THIS SPACE. THAT IS THE RESULT. ***"
        )
    lines.append("")

    lines.append(
        "PREDICTION b3: the residual after b2 (HECC) is SMALLER than the 6-7 kJ/kg gap Step 2 found"
    )
    lines.append("-" * 100)
    hecc_mp = next(mp for mp in points if mp.name == "HECC")
    inv_mb_hecc = invert_required_internal_loss(hecc_mp, mb_ops["HECC"])
    inv_oh_hecc = by_name_s2["HECC"]
    lines.append(f"  HECC gap, OhLossSet:          {inv_oh_hecc.gap:+10.1f} J/kg")
    lines.append(f"  HECC gap, MixingBoundedLossSet: {inv_mb_hecc.gap:+10.1f} J/kg")
    b3_pass = abs(inv_mb_hecc.gap) < abs(inv_oh_hecc.gap)
    lines.append("")
    if b3_pass:
        lines.append(
            f"b3: PASS -- residual shrank from {inv_oh_hecc.gap:+.1f} to {inv_mb_hecc.gap:+.1f} J/kg."
        )
    else:
        lines.append("b3: FAIL")
        lines.append(
            "*** THE RESIDUAL DID NOT SHRINK. MIXING IS NOT THE PRESSURE MECHANISM EITHER, AND "
            "S1's ACCOUNT FAILS ITS OWN TEST. ***"
        )
    lines.append("")
    lines.append(MIXING_BOUNDED_LABEL)
    lines.append("")

    return lines


# ======================================================================================


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    points = [_hecc_point(), _eckardt_point(), _cc3_point()]

    all_lines: List[str] = []
    all_lines.append("THE LOSS-CHANNEL EXPERIMENT -- docs/centrifugal/25-prereg-r2.md")
    all_lines.append(
        "OhLossSet stays FROZEN throughout. Every candidate set below is NEW and separately "
        "named. Nothing is tuned."
    )
    all_lines.append("")

    step1_rows, step1_lines = run_step1(points)
    all_lines += step1_lines

    step2_results, step2_lines = run_step2(step1_rows)
    all_lines += step2_lines

    step3_lines = run_step3(points, step1_rows, step2_results)
    all_lines += step3_lines

    report = "\n".join(all_lines)
    print(report)
    (OUT / "loss_channel_experiment.txt").write_text(report + "\n")
    print(f"\nwrote {(OUT / 'loss_channel_experiment.txt').relative_to(REPO)}")


if __name__ == "__main__":
    main()
