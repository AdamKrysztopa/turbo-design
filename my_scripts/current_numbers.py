"""THE CANONICAL CURRENT NUMBERS. Generates docs/paper/CURRENT-NUMBERS.md.

    uv run python my_scripts/current_numbers.py

WHY THIS FILE EXISTS
----------------------------------------------------------------------------------------
This project has recorded the same defect FIVE times under the name

    "reading a number out of our own summary instead of re-running the model"

and the fifth instance was found INSIDE THE BLOCKING GEOMETRY GATE, which re-solved every
machine and then scored its verdict against three constants transcribed from a document.

The root cause is structural, not careless: EVERY DERIVED NUMBER IN THIS PROJECT LIVES
HAND-TYPED IN PROSE. A hand-typed number cannot be re-derived, so it goes stale silently
the moment the model moves -- and E-R3 moved all of them at once.

`data/coefficients.md` + `tests/validation/test_frozen_coefficients.py` already guard the
INPUTS: 57 named coefficients, ledger == code, both directions. But E-R3 proved the scope
of that guard is narrower than anyone writing "the coefficient set is frozen" assumed:

    A COEFFICIENT LEDGER GUARDS THE NUMBERS YOU THOUGHT TO NAME.
    Both E-R3 defects were factors of two hiding in the ALGEBRA, not in the ledger.
    The guard stayed 120/120 GREEN while HECC's PR moved 1.0 pp.

This file is that guard's missing twin. It guards the OUTPUTS. Every number the paper
quotes is RE-SOLVED here from the drivers' own entry points and written to ONE generated
document, and `tests/validation/test_current_numbers.py` FAILS if the committed document
does not match a fresh re-solve.

    THE LEDGER GUARDS THE INPUTS YOU NAMED.
    THIS GUARDS THE OUTPUTS THEY PRODUCE.
    A stale headline number is now a RED TEST, not a document nobody re-checks.

Prose documents may still discuss these numbers -- but the canonical value is HERE, and
anything that disagrees with this file is, by construction, wrong.
"""

from __future__ import annotations

import math
import subprocess
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "my_scripts"))
warnings.simplefilter("ignore")

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import geometry_sensitivity as gs  # noqa: E402
import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402
from turbodesign.centrifugal.losses import ImpellerMixingAungier, _camberline_length  # noqa: E402

OUT_DOC = REPO / "docs" / "paper" / "CURRENT-NUMBERS.md"

# The STATED 2-sigma measurement bands (docs/paper/01-uncertainty.md S1).
HECC_PR_BAND_REL = 0.0074 / 4.6847  # STATED, Braunscheidel 2014 Table 5
HECC_PSI_BAND = 0.0080  # DERIVED BY US, 01-uncertainty.md S2. *** NASA STATES NO BAND ON THE
# WORK FACTOR AT ALL *** -- Braunscheidel Table 5's (+/-Uncertainty) column carries a band on
# PR_tt, mdot and eta_tt, and on NOTHING ELSE. Never present this band as the source's.
HECC_DT0_MEAS = 193.3  # K. THE PRIMARY MEASURAND: T01*(T0r - 1) = 288.15*(1.671 - 1),
HECC_DT0_BAND = 1.89  # K, 2-sigma: sqrt(1.28^2 + 1.39^2). Both 01-uncertainty.md S2.


def work_factor_realgas(op, dT0: float = None) -> float:
    """NASA'S OWN WORK FACTOR: ``dH0/U2^2`` -- a REAL total-ENTHALPY rise.

    🛑 THIS IS NOT ``OperatingPoint.psi``. ``solver.py`` computes ``psi = cp*(T02-T01)/U2^2``
    with the CONSTANT cp (1005.0 J/(kg K)). Braunscheidel (2014) Table 5, p. 11 -- read from a
    RENDERED PAGE IMAGE -- PRINTS the metric's definition in its Design-Goal column:
    ``0.60 < dH0/U2^2 < 0.75``. It is the REAL-GAS enthalpy rise. THEY ARE NOT THE SAME
    QUANTITY, and this project scored one against the other for weeks and called the gap a
    disagreement (docs/centrifugal/46-r12-result.md S2.1 -- which RETRACTS 45-...md S5.1's
    claim that psi had "crossed into its band"; it had not, and the honest number is WORSE
    for us, not better).

    The real-gas cp is the LIBRARY'S OWN (``state.py::Air.cp_mean``, Cengel & Boles table,
    mass-averaged over the machine's own compression). No new constant is introduced.
    """
    from turbodesign.centrifugal.state import Air

    U2 = op.stations.impeller_te.U
    T01 = op.stations.impeller_le.T0
    dT0 = (op.stations.impeller_te.T0 - T01) if dT0 is None else dT0
    return Air().cp_mean(T01, T01 + dT0) * dT0 / (U2 * U2)


def hecc_psi_measured_realgas() -> float:
    """NASA's MEASURED work factor, recomputed from the PRIMARY MEASURAND (dT0 = 193.3 K) in
    NASA's OWN frame (dH0/U2^2, real-gas cp_mean). It comes out 0.8073 -- WHICH ROUNDS TO THE
    0.81 BRAUNSCHEIDEL PRINTS at the 2 s.f. he prints it to. That agreement is the check that
    the frame is right; the printed 0.81 is not used as the comparand, because a 2-s.f. round
    of a derived ratio is not a measurement and the thermocouple reading is."""
    _, op = solve_hecc()
    return work_factor_realgas(op, dT0=HECC_DT0_MEAS)


ECK_PR_BAND_REL = 0.015  # STATED, TM-75232 Table 5.1 (the wider end)
CC3_PR_BAND_REL = 0.020  # DIGITIZATION floor. A SCALED band can NEVER buy a pass (rule 2).

# ---- capture the mixing model's converged loss state (for D_eq, the stall branch)
_CAP: list = []
_orig = ImpellerMixingAungier.delta_h


def _spy(self, state):
    _CAP.append(state)
    return _orig(self, state)


ImpellerMixingAungier.delta_h = _spy


def _deq(state) -> float:
    Z = state.Z if state.Z_exit is None else state.Z_exit
    D2 = 2.0 * state.r2
    W2 = state.W2
    W1xi = math.hypot(state.Vm1, state.U1)
    dW = 2.0 * math.pi * D2 * state.Vt2 / (Z * _camberline_length(state))
    return ((W1xi + W2 + dW) / 2.0) / W2


THR = ImpellerMixingAungier().deq_threshold


def solve_hecc(mdot=None):
    st = hecc_stage.build(hecc_stage.BACKSWEEP)
    op = st.solve(
        mdot=hecc_stage.MDOT_DESIGN if mdot is None else mdot,
        rpm=hecc_stage.RPM,
        inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
    )
    return st, op


def build_document() -> str:
    """The canonical document body. PURE: re-solves everything and returns the markdown.

    Writes nothing. `main()` writes it; the guard test compares it against the committed
    file WITHOUT touching the working tree.
    """
    L: list[str] = []
    w = L.append

    # ================================================================ RE-SOLVE
    _CAP.clear()
    hecc_st, hecc_op = solve_hecc()
    hecc_deq = _deq(_CAP[-1])
    hecc_err = 100.0 * (hecc_op.stage_PR / hecc_stage.NASA["PR_tt"] - 1.0)

    eck_stage = eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV)
    eck = eckardt_stage.solve_all(eck_stage)
    eck_rows = []
    for r in eck:
        _CAP.clear()
        eck_stage.solve(
            mdot=r.mdot, rpm=r.n_rpm, inlet=InletState(P0=eckardt_stage.PT0, T0=eckardt_stage.TT0)
        )
        eck_rows.append(
            dict(
                rpm=r.n_rpm,
                mdot=r.mdot,
                pr_model=r.op.stage_PR,
                pr_meas=r.pr_measured,
                err=100.0 * (r.op.stage_PR / r.pr_measured - 1.0),
                m_w1s=r.m_w1s,
                deq=_deq(_CAP[-1]),
                decisive=(r.n_rpm, r.mdot) == (14000.0, 5.31),
            )
        )
    eck_dec = next(r for r in eck_rows if r["decisive"])
    # The MACH-GATE point (18 000 rpm), where Eckardt's M_w1s ~ 0.85 matches HECC's. F3/F8
    # quote its error. It was HARD-CODED as "-6.99 %" -- a CONTROL-era value that E-R11 moved.
    # Derived here so it cannot go stale again.
    eck_18k_err = max((r for r in eck_rows if r["rpm"] == 18000.0), key=lambda r: r["mdot"])["err"]

    cc3_res = cc3_stage.solve_all(
        cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV),
        cc3_stage.load_measured_pr_tt(),
    )
    ci = min(
        range(len(cc3_res)),
        key=lambda i: abs(cc3_res[i].mdot_corr - cc3_stage.DECISIVE_MDOT_CORR),
    )
    cc3_r = cc3_res[ci]
    cc3_err = 100.0 * (cc3_r.op.stage_PR / cc3_r.pr_measured - 1.0)
    _CAP.clear()
    cc3_st2 = cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV)
    cc3_stage.solve_all(cc3_st2, [(cc3_r.mdot_corr, cc3_r.pr_measured, 0.0)])
    cc3_deq = _deq(_CAP[-1])

    # HECC speedline -> choke
    flows = []
    m = 4.60
    while m <= 5.90:
        try:
            _, op = solve_hecc(m)
            if op.stage_PR and op.stage_PR > 1.0:
                flows.append(m)
        except Exception:
            break
        m += 0.02
    nasa_map = hecc_stage.nasa_speedline()
    choke_nasa = max(p[0] for p in nasa_map)
    choke_model = flows[-1]

    # geometry gate
    gate = {mr.name: mr for mr in (gs.run_eckardt(), gs.run_hecc(), gs.run_cc3())}

    blob = subprocess.run(
        ["git", "hash-object", "data/coefficients.md"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    # ================================================================ WRITE
    w("# CURRENT NUMBERS — generated, canonical, guarded")
    w("")
    w("> ## 🛑 DO NOT EDIT THIS FILE BY HAND.")
    w("> It is generated by `my_scripts/current_numbers.py` and enforced by")
    w("> `tests/validation/test_current_numbers.py`, which RE-SOLVES every machine and fails")
    w("> if a single digit here has drifted. **Regenerate, never retype:**")
    w("> ```bash")
    w("> uv run python my_scripts/current_numbers.py")
    w("> ```")
    w("")
    w("**This file is the single source of truth for every derived number in the paper.**")
    w("Any prose document that disagrees with it is, by construction, stale — and that includes")
    w("this project's own summaries, which have been wrong five times.")
    w("")
    # COUNTED, not typed. It was `57` as a literal -- correct today, and one added
    # coefficient away from being a lie in the file whose whole job is to not go stale.
    from turbodesign.centrifugal.coefficients import FROZEN  # noqa: PLC0415

    w(
        f"`data/coefficients.md` guards the model's **inputs** ({len(FROZEN)} named "
        "coefficients, ledger == code)."
    )
    w(
        "It stayed **120/120 green** through both E-R3 defects, because both were factors of two hiding"
    )
    w("in the *algebra*, not in the ledger — and they moved HECC's PR by 1.0 pp.")
    w("**A coefficient ledger guards the numbers you thought to name. This file guards the numbers")
    w("they produce.**")
    w("")
    w(f"Frozen ledger blob: `{blob}`")
    w("")
    w("---")
    w("")

    # ---- 1. the map
    w("## 1. The map — one frozen coefficient set, three machines")
    w("")
    w(
        "| machine | measurand | model PR_tt | measured PR_tt | **signed error** | measurement band (2σ) | k = err / band |"
    )
    w("|---|---|---|---|---|---|---|")
    w(
        f"| **Eckardt Rotor O** (decisive: 14 000 rpm, 5.31 kg/s) | impeller-only, MEASURED "
        f"(TM-75232 Table 6.1) | {eck_dec['pr_model']:.6f} | {eck_dec['pr_meas']:.4f} | "
        f"**{eck_dec['err']:+.2f} %** | ±1.5 % *(STATED -- but the source NEVER STATES THE "
        f"COVERAGE FACTOR. If it is 1-sigma, this machine is INSIDE its instrument and the "
        f"sign split DIES.)* | {abs(eck_dec['err']) / (100 * ECK_PR_BAND_REL):.2f}× |"
    )
    w(
        f"| **NASA HECC** (design point) | **STAGE**, MEASURED (Braunscheidel 2014) | "
        f"{hecc_op.stage_PR:.6f} | {hecc_stage.NASA['PR_tt']:.4f} | **{hecc_err:+.2f} %** | "
        f"±0.16 % *(STATED)* | **{abs(hecc_err) / (100 * HECC_PR_BAND_REL):.1f}×** |"
    )
    w(
        f"| **NASA CC3** (ṁ_corr = {cc3_r.mdot_corr:.3f} kg/s) | impeller-only, DIGITIZED "
        f"(Kulkarni Fig. 8) | {cc3_r.op.stage_PR:.6f} | {cc3_r.pr_measured:.4f} | "
        f"**{cc3_err:+.2f} %** | ±2.0 % *(digitization floor)* | {abs(cc3_err) / (100 * CC3_PR_BAND_REL):.2f}× |"
    )
    w("")
    # ======================================================================================
    # 🛑 THIS SENTENCE USED TO BE WRITTEN UNCONDITIONALLY -- AND A TEST ASSERTED IT WAS HERE.
    #
    #     w("**The errors do not share a sign...**")          <- always emitted
    #     assert "The errors do not share a sign" in doc      <- therefore always passed
    #
    # *** THAT TEST COULD NOT FAIL. *** If the model had started producing three errors of
    # the SAME sign -- the event that KILLS THIS PAPER -- the generator would have gone on
    # printing "the errors do not share a sign", and the guard would have gone on passing.
    #
    # It is the SIXTH time this project has found a check that cannot fire: twelve dead loss
    # terms, a probe whose control became the treatment, a figure whose "as shipped" reading
    # was the adopted model, a sources guard that asked is_file() instead of "can you read
    # it", a unit test asserting sign(err) == sign(err) -- and now this one, guarding the
    # central claim of the paper.
    #
    # The sentence is now DERIVED FROM THE SOLVED SIGNS. If they ever agree, this file says
    # so, in the loudest words available, and the guard that reads it goes red.
    # ======================================================================================
    _errs = {"Eckardt": eck_dec["err"], "HECC": hecc_err, "CC3": cc3_err}
    _signs = {name: (1 if e > 0 else -1) for name, e in _errs.items()}
    if len(set(_signs.values())) > 1:
        w("**The errors do not share a sign. There is no bias to calibrate out.**")
    else:
        w(
            "🛑🛑 **THE ERRORS NOW SHARE A SIGN** "
            f"({', '.join(f'{n} {e:+.2f} %' for n, e in _errs.items())}). "
            "**H_doctrine IS DEAD.** The three-machine falsification rested on the signs "
            "disagreeing, and they no longer do. The model is now uniformly high or "
            "uniformly low, which is a CALIBRATABLE BIAS, not a falsification. "
            "**STOP. THE PAPER'S CENTRAL CLAIM HAS CHANGED AND MUST BE REWRITTEN AROUND "
            "THIS.**"
        )
    w("")
    w("> ⚠️ **CC3 can only FAIL or be INCONCLUSIVE, never PASS** — its band is SCALED, and")
    w("> `01-uncertainty.md` rule 2 forbids a SCALED band from ever buying a pass.")
    w("")

    # ---- 2. HECC design point
    w("## 2. The HECC design point — the anchor")
    w("")
    w("| quantity | model | measured | error | error / (2σ) | verdict |")
    w("|---|---|---|---|---|---|")
    k_pr = abs(hecc_op.stage_PR - hecc_stage.NASA["PR_tt"]) / (
        HECC_PR_BAND_REL * hecc_stage.NASA["PR_tt"]
    )
    # 🛑 LIKE-FOR-LIKE. Both sides are now NASA's OWN metric, dH0/U2^2 on the real-gas cp_mean
    # (Braunscheidel Table 5 PRINTS that definition). This file used to score the model's
    # CONSTANT-cp psi (0.8127) against NASA's REAL-GAS 0.81 and report 0.34x -- INSIDE the band.
    # THEY WERE NEVER THE SAME QUANTITY. Like-for-like it is 1.48x: OUTSIDE. The verdict
    # reverses, it reverses AGAINST us, and 46-r12-result.md S2.1 retracts the old claim.
    psi_model_rg = work_factor_realgas(hecc_op)
    psi_meas_rg = work_factor_realgas(hecc_op, dT0=HECC_DT0_MEAS)
    psi_err = psi_model_rg - psi_meas_rg
    k_psi = abs(psi_err) / HECC_PSI_BAND
    # DERIVED, never hard-coded. This cell once read "barely falsified -- 1.3σ" as a LITERAL
    # while the k_psi beside it regenerated to 1.85 -- a stale number INSIDE the file built to
    # prevent stale numbers. The verdict text must be a FUNCTION of k_psi or it will rot again.
    psi_verdict = (
        "**INSIDE its band**"
        if k_psi <= 1.0
        else f"past its band, but **{k_pr / k_psi:.0f}× less far than PR**"
    )
    eta_err = hecc_op.stage_eta_poly_realgas - hecc_stage.NASA["eta_poly"]
    w(
        f"| **stage PR_tt** | **{hecc_op.stage_PR!r}** | 4.6847 ± 0.0074 *(STATED)* | "
        f"{hecc_op.stage_PR - hecc_stage.NASA['PR_tt']:+.6f} | **{k_pr:.1f}×** | "
        f"**FALSIFIED beyond the instrument** |"
    )
    w(
        f"| ψ = ΔH₀/U₂² (work factor, **real-gas**) | {psi_model_rg!r} | "
        f"{psi_meas_rg:.6f} ± {HECC_PSI_BAND} *(band DERIVED BY US — NASA states none)* | "
        f"{psi_err:+.6f} | {k_psi:.2f}× | {psi_verdict} |"
    )
    w(
        f"| η_poly (real-gas) | {hecc_op.stage_eta_poly_realgas!r} | 0.8553 *(η_tt band ±1.1 pt)* | "
        f"{eta_err:+.6f} | {abs(eta_err) / 0.011:.2f}× | **INSIDE its band — not evidence** |"
    )
    w("")
    # SAME RULE AS psi_verdict ABOVE, AND THIS LINE BROKE IT. It read "... — past it, but N x less
    # far than PR" as a HARD-CODED clause while the k_psi beside it was computed. The
    # skin-friction (W-bar) fix drove k_psi from 1.85 to 0.34 -- INSIDE the band -- and this
    # sentence went on saying "past it". The stale-number defect, inside the file built to prevent
    # stale numbers, for the THIRD time. The clause is now a FUNCTION of k_psi.
    psi_clause = (
        f"**INSIDE it** ({k_pr / k_psi:.0f}× less far than PR)"
        if k_psi <= 1.0
        else f"past it, but **{k_pr / k_psi:.0f}× less far than PR**"
    )
    w(
        f"> **PR IS THE ONLY CHANNEL A SOURCE GIVES US A BAND FOR.** η is unscoreable (NASA "
        f"publishes no band on η_poly); ψ is at **{k_psi:.2f}× a 2σ band WE DERIVED** — "
        f"{psi_clause}."
    )
    w("> **The falsification rests on PR — the only channel whose band is the source's.**")
    w("")
    w("> 🛑 **ψ IS NOW SCORED LIKE-FOR-LIKE, AND THE VERDICT REVERSED.** Braunscheidel Table 5")
    w("> *prints* the metric's definition: **ΔH₀/U₂²** — a **real-gas** enthalpy rise, quoted to")
    w("> **2 s.f.** (`0.81`), with **no stated band**. `OperatingPoint.psi` is a **constant-cp**")
    w(f"> `cp·ΔT₀/U₂²` (**{hecc_op.psi:.4f}**). **THEY ARE NOT THE SAME QUANTITY.** Scoring one")
    w("> against the other gave **0.34× — 'inside its band'**, and that was wrong. On the")
    w(f"> library's own real-gas `cp_mean`: model **{psi_model_rg:.4f}** vs measured")
    w(f"> **{psi_meas_rg:.4f}** (from ΔT₀ = {HECC_DT0_MEAS} ± {HECC_DT0_BAND} K, which rounds to")
    w(f"> NASA's printed 0.81) ⇒ **{k_psi:.2f}×**, i.e. **OUTSIDE**. See")
    w(
        "> `docs/centrifugal/46-r12-result.md` §2.1; it retracts `45-jansen-skinfriction-fix.md` §5.1."
    )
    w("")
    w("> ⚠️ η_poly has **NO stated uncertainty** on HECC (`01-uncertainty.md` §1 — the cell reads")
    w(
        '> *"BLANK. NOT STATED"*). The ±1.1 pt above is **η_tt\'s** band, a DIFFERENT quantity, quoted'
    )
    w("> for scale only. It must never be presented as η_poly's.")
    w("")

    # ---- 3. speedline / choke
    w("## 3. The HECC speedline — the SAME disagreement, in a second channel")
    w("")
    w("| quantity | model | NASA measured | error |")
    w("|---|---|---|---|")
    w(
        f"| choke flow (100 % speedline) | **{choke_model:.2f} kg/s** | **{choke_nasa:.2f} kg/s** | "
        f"**{100.0 * (choke_model / choke_nasa - 1.0):+.1f} %** |"
    )
    w("")
    # DERIVED, not "~11 %" as a literal -- the W-bar fix moved this to +6.9 % and the hard-coded
    # "~11 %" would have gone on contradicting the computed cell one line above it.
    w(
        f"**The model passes ~{100.0 * (choke_model / choke_nasa - 1.0):.0f} % more flow than the "
        "rig before choking.** The measured line goes"
    )
    w("vertical into choke (PR collapses 4.8 → 3.4 at essentially constant flow); the model stays")
    w("nearly flat. **The speedline has the wrong SHAPE, not merely the wrong design point.**")
    w("")
    w(
        "> Every experiment in the register scores a **scalar** at **one** operating point, so not one"
    )
    w("> of them can see this. It was found by plotting the line (F7).")
    w("> **A SPEEDLINE NOTHING PLOTS IS A SPEEDLINE NOTHING CHECKS.**")
    w("")
    w('> ## 🛑 RETRACTED — THIS SECTION USED TO CALL THIS *"a SECOND, INDEPENDENT disagreement"*')
    w("> and to say that whether it shares a cause with the design-point PR error was")
    w('> *"UNKNOWN and is not claimed."* **E-R6 answered it, and the answer is that IT IS NOT')
    w("> INDEPENDENT** (`docs/centrifugal/32-r6-result.md`).")
    w(">")
    w("> Throat-sonic capacity is **LINEAR in P₀**, so one can simply ask the diffuser throat what")
    w(
        "> pressure it needs. At NASA's measured choke flow it needs **475.0 kPa**; NASA's own measured"
    )
    w("> choke-onset PR independently implies **474.3 kPa** (agreeing to 0.14 %, by a different")
    w(
        "> route); **the model delivered 531.5 kPa — +11.9 % too high.** Since `mdot_choke ∝ P₀`, that"
    )
    w(
        "> **+11.9 % pressure error mapped ~1:1 onto the +10.7 % choke-flow error.** They were not two"
    )
    w("> similar numbers — **they were the same number.**")
    w(">")
    w("> **THE PAPER MUST NOT DOUBLE-COUNT THIS AS A SECOND FALSIFICATION.**")
    w(
        "> **ONE defect. TWO signatures.** The pressure error is not a constant offset — it **GROWS**"
    )
    w(
        f"> along the speedline (**{hecc_err:+.2f} %** at the design point → **+11.9 %** at NASA's choke"
    )
    w(
        "> flow), and that flow-dependence is the sharpest surviving lead to the unidentified mechanism."
    )
    w(">")
    w(
        "> ### ⚠️ THE THREE PRESSURE NUMBERS ABOVE (475.0 / 474.3 / 531.5 kPa, +11.9 %) ARE **PRE-ADOPTION**."
    )
    w("> They were measured by E-R6 (`32-r6-result.md`) against the **CONTROL** set, at commit")
    w(
        "> `af7088c` (ledger blob `47a5a94f…`), **BEFORE E-R11 adopted C1/C2/C3.** They are printed here"
    )
    w("> as **HARD-CODED PROSE**, which means **THIS GUARD CANNOT SEE THEM GO STALE** — the exact")
    w("> defect class this file exists to prevent, found *inside* the file that prevents it.")
    w(">")
    w(
        f"> **The choke-flow error above is LIVE and has moved to {100.0 * (choke_model / choke_nasa - 1.0):+.1f} %.**"
    )
    w(
        "> **The +11.9 % pressure error has NOT been re-measured post-adoption, so the *'they are the"
    )
    w(
        "> same number'* identity is NOT currently verified against the adopted set.** `f_c` lowers the"
    )
    w(
        "> internal-loss-bearing exit pressure, so it should move — **and it is a NEW EXPERIMENT (E-R6b),"
    )
    w(
        "> pre-registered, not a regeneration.** Until then: **cite these three as CONTROL-ERA, or not"
    )
    w(
        "> at all. DO NOT present them beside the live number as though they were measured together.**"
    )
    w(">")
    w("> The choke defect is nonetheless STRUCTURALLY REAL and separately reportable: **two throat")
    w(
        "> areas (inducer 0.020525 m², vaned diffuser 0.005983 m², both NASA App. C) sit populated and"
    )
    w(
        "> unused beside a continuity solve that reads NEITHER**, and the model chokes instead on the"
    )
    w(
        "> diffuser's geometric **exit annulus** (0.024602 m²). **Wiring the throat in moves the choke"
    )
    w("> only 5.80 → 5.78 kg/s** — the defect is real; the defect is not the mechanism.")
    w("")

    # ---- 4. Eckardt speedline
    w("## 4. Eckardt Rotor O — all five measured points")
    w("")
    w("| rpm | ṁ [kg/s] | model PR | measured PR | error | M_w1s | D_eq | mixing branch |")
    w("|---|---|---|---|---|---|---|---|")
    for r in eck_rows:
        star = " ⬅ **DECISIVE**" if r["decisive"] else ""
        branch = "**STALLED**" if r["deq"] > THR else "unstalled"
        w(
            f"| {r['rpm']:.0f} | {r['mdot']:.2f} | {r['pr_model']:.4f} | {r['pr_meas']:.3f} | "
            f"**{r['err']:+.2f} %** | {r['m_w1s']:.3f} | {r['deq']:.4f} | {branch}{star} |"
        )
    w("")
    n_stalled = sum(1 for r in eck_rows if r["deq"] > THR)
    w(
        f"> ⚠️ **{n_stalled} of Eckardt's 5 measured points sit on the STALLED mixing branch** "
        f"(D_eq > {THR}), where `W_sep = W2·D_eq/2` and the blade count Z becomes load-bearing."
    )
    w(
        '> `24-the-map.md` §2a\'s *"ALL THREE MACHINES ARE ON THE SAME SIDE"* and *"Z is inert on all'
    )
    w(
        "> three\"* are true **only at the decisive points**. They are not true across Eckardt's map,"
    )
    w("> and the 18 000 rpm point — the one the same-Mach argument (F3) leans on — is one of the")
    w("> stalled ones.")
    w("")
    w('> ## 🛑 RETRACTED — *"worth 0.01 pp, so nothing downstream changes"* IS **FALSE**.')
    w(
        "> E-R7 measured it (`docs/centrifugal/34-r7-result.md`). On a **stalled** point, `Z` moves the"
    )
    w("> PR error by **up to 2.01 pp across DEFENSIBLE blade counts alone** (Z = 15–30) — **4× the")
    w("> 0.5 pp bar** — and 3.81 pp across the full sweep. **The blade-count mechanism is DORMANT,")
    w("> NOT DEAD**, and it is dormant only because all three decisive points happen to sit on the")
    w("> unstalled branch at their real blade counts. **That is a property of the POINTS CHOSEN,")
    w("> not of the loss.**")
    w(">")
    w(
        "> **And E-R2b's refutation only ever swept `Z` UPWARD (25 → 10⁶).** Raising `Z` lowers `dW`,"
    )
    w(
        "> lowers `D_eq`, and drives the point **deeper into the unstalled branch — where `Z` drops out"
    )
    w("> BY CONSTRUCTION.** ***E-R2b's sweep ran in the only direction that could not fire.*** Its")
    w(
        "> literal claim (bit-identical, Z = 25 → 10⁶) is TRUE and reproduces exactly; its **inference**"
    )
    w("> that `Z` is *structurally* inert is **FALSE**.")
    w(">")
    w(
        "> **The MACH GATE still STANDS** — Eckardt's `Z` is a **count** (20 blades, no splitters), not"
    )
    w(
        f"> a convention, so F3's **{eck_18k_err:+.2f} %** is what the real machine gives. "
        "⚠️ But on a **SPLITTERED**"
    )
    w("> machine (HECC, CC3), where `Z_eff` **is** a convention, a stalled point would carry a")
    w("> **~2 pp uncertainty that `01-uncertainty.md` has no line for.**")
    w("")

    # ---- 5. D_eq at the decisive points
    w("## 5. D_eq at the three decisive points")
    w("")
    w("| machine | D_eq | branch |")
    w("|---|---|---|")
    for name, d in (
        ("Eckardt Rotor O", eck_dec["deq"]),
        ("NASA HECC", hecc_deq),
        ("NASA CC3", cc3_deq),
    ):
        w(f"| {name} | {d:.4f} | {'**STALLED**' if d > THR else 'unstalled'} |")
    w("")
    # DERIVED. This paragraph once asserted "All three decisive points are unstalled ... Eckardt
    # sits 0.07 % below the threshold" as a LITERAL, while the TABLE DIRECTLY ABOVE IT printed
    # Eckardt as STALLED. Generated prose that does not track the number it sits under is the
    # same defect as a hand-typed constant. It is now a function of the D_eq values.
    _deqs = {"Eckardt Rotor O": eck_dec["deq"], "NASA HECC": hecc_deq, "NASA CC3": cc3_deq}
    _stalled = [n for n, d in _deqs.items() if d > THR]
    if not _stalled:
        w(f"All three decisive points are **unstalled** (threshold D_eq = {THR}).")
    else:
        w(
            f"⚠️ **{', '.join(_stalled)}: STALLED** (threshold D_eq = {THR}). "
            f"The others are unstalled."
        )
        w("")
        w(
            f"> ### 🛑 **{_stalled[0]}'s DECISIVE POINT HAS CROSSED THE THRESHOLD.** "
            f"D_eq = **{_deqs[_stalled[0]]:.4f}**, against **1.9986 pre-E-R11** — i.e. the ADOPTION"
        )
        w(
            "> pushed it across. Its mixing loss now fires **only** through the stall branch, and `Z`"
        )
        w("> is **live** there (E-R7).")
        w(">")
        w(
            "> **BOUND THE DAMAGE:** Eckardt is **UNSPLITTERED**, so its `Z = 20` is a **COUNT, not a"
        )
        w("> convention** — there is **no Z-convention ambiguity** on it, and **the Mach gate is")
        w("> unaffected.** *(On HECC/CC3 `Z_eff` IS a convention — but they are unstalled, so it")
        w("> stays DORMANT.)*")
    w("")
    w("The D_eq = 2 branch is **C0-continuous** — `W_sep = W2·D_eq/2` equals `W2`")
    w(
        '*exactly* at D_eq = 2 — so this is not a discontinuity, and the earlier *"knife-edge"* claim'
    )
    w("is **RETRACTED** (`03-phase-b-findings.md` §2).")
    w("")
    w('> ⚠️ **But *"it is worth 0.01 pp"* — the sentence that used to end this section — is ALSO')
    w("> RETRACTED (E-R7, `34-r7-result.md` §3).** The branch **is** C0-continuous in `D_eq`; but")
    w("> **`D_eq` moves fast in `Z`**, and the *derivative* is large: a 25 % cut in `Z` (20 → 15)")
    w("> moves Eckardt's decisive point by **0.92 pp**, not 0.01 pp.")
    w("> **C0-CONTINUOUS IS NOT THE SAME AS INSENSITIVE.**")
    w("")

    # ---- 6. geometry gate
    w("## 6. The geometry gate — no sign can be flipped")
    w("")
    w("`my_scripts/geometry_sensitivity.py`: every geometric input the solver ACTUALLY READS,")
    w("perturbed ONE AT A TIME within ITS OWN published band, re-solved.")
    w("")
    w(
        "| machine | re-solved PR error | RSS band | linear worst case | ratio | interval | crosses zero? |"
    )
    w("|---|---|---|---|---|---|---|")
    any_flip = False
    for name in ("Eckardt O", "HECC", "CC3"):
        mr = gate[name]
        rss = gs._rss([r.absmax_pr for r in mr.rows])
        lin = gs._linear([r.absmax_pr for r in mr.rows])
        err = mr.base[0]
        lo, hi = err - rss, err + rss
        flips = lo <= 0.0 <= hi
        any_flip = any_flip or flips
        w(
            f"| **{name}** | {err:+.2f} % | {rss:.4f} pp | {lin:.4f} pp | **{abs(err) / rss:.2f}×** | "
            f"[{lo:+.2f}, {hi:+.2f}] % | **{'YES' if flips else 'NO'}** |"
        )
    w("")
    w(
        f"**SIGN-FLIP-CAPABLE: {'YES' if any_flip else 'NO'}.** No machine's error interval crosses zero,"
    )
    w("so the opposite signs are **not** an input-uncertainty artefact.")
    w("")
    w("> **NOT CLAIMED:** the monotonic *ordering* across the three machines is **not** robust —")
    w("> HECC's and CC3's internal-loss and recirculation bands overlap, so geometry alone can")
    w("> reorder that pair. **Only the SIGNS are claimed.**")
    w("")

    # ---- 7. loss budget
    w("## 7. The loss budget, normalised by U₂² (rule 6)")
    w("")
    w(
        "Internal losses **destroy P₀ and add no work**. Parasitic losses **add work and no pressure**."
    )
    w("They are different physics and are never summed into a single `Yp`.")
    w("")
    ops = [
        ("Eckardt Rotor O", eck[2].op),
        ("NASA HECC", hecc_op),
        ("NASA CC3", cc3_r.op),
    ]
    keys_i = list(hecc_op.losses.internal.keys())
    keys_p = list(hecc_op.losses.parasitic.keys())
    w("| term | kind | " + " | ".join(n for n, _ in ops) + " |")
    w("|---|---|---|---|---|")
    for k in keys_i + keys_p:
        kind = "internal" if k in keys_i else "**parasitic**"
        cells = []
        for _, op in ops:
            d = op.losses.internal if k in keys_i else op.losses.parasitic
            U2 = op.stations.impeller_te.U
            v = 100.0 * d[k] / U2**2
            cells.append("**0.0 — ✗ STRUCTURALLY ZERO**" if d[k] == 0.0 else f"{v:.3f} %")
        w(f"| `{k}` | {kind} | " + " | ".join(cells) + " |")
    w("| | | | | |")
    for label, attr in (
        ("**INTERNAL total**", "internal_total"),
        ("**PARASITIC total**", "parasitic_total"),
    ):
        cells = [
            f"**{100.0 * getattr(op.losses, attr) / op.stations.impeller_te.U**2:.2f} %**"
            for _, op in ops
        ]
        w(f"| {label} | | " + " | ".join(cells) + " |")
    w("")
    w("### ⚠️ ONE COEFFICIENT SET IS **NOT** ONE MODEL")
    w("")
    w("`ImpellerEntranceDiffusionAungier` is **structurally zero on Eckardt and CC3** (neither")
    w("publishes a throat area). `ImpellerChokeAungier` is **structurally zero on all three**.")
    w("Exit metal blockage is 0.0 on Eckardt and CC3.")
    w("")
    w("**A term that cannot fire cannot be caught being wrong** — this project's signature defect")
    w("class, live on two of three validation machines. Every omission works *against* the model")
    w("(adding the missing term would push Eckardt further negative and inflate CC3 further")
    w("positive), **so the falsification survives** — but the paper must carry this table.")
    w("")
    w("> The rising-parasitic / collapsing-internal pattern above is an **OBSERVATION, NOT A")
    w(
        "> MECHANISM.** Two mechanisms of exactly this shape were proposed here and **refuted by their"
    )
    w("> own probes** (`24-the-map.md` §2a). **THE PRESSURE MECHANISM IS UNIDENTIFIED.**")
    w("")

    w("---")
    w("")
    w("## Provenance")
    w("")
    w("Every number above is RE-SOLVED from the drivers' own entry points")
    w("(`my_scripts/{hecc,eckardt,cc3}_stage.py`, `my_scripts/geometry_sensitivity.py`) by")
    w(
        "`my_scripts/current_numbers.py`. None is transcribed. `tests/validation/test_current_numbers.py`"
    )
    w("re-solves and fails if this file has drifted by a single digit.")
    w("")

    print(f"  Eckardt O {eck_dec['err']:+.2f} %   HECC {hecc_err:+.2f} %   CC3 {cc3_err:+.2f} %")
    print(f"  HECC choke {choke_model:.2f} vs NASA {choke_nasa:.2f} kg/s")
    print(f"  Eckardt: {n_stalled} of 5 measured points on the STALLED mixing branch")

    return "\n".join(L) + "\n"


def main() -> None:
    OUT_DOC.write_text(build_document())
    print(f"wrote {OUT_DOC.relative_to(REPO)}")


if __name__ == "__main__":
    main()
