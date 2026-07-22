"""W3c **E2 / E4** — the vaned-diffuser BAKE-OFF driver: D0 (control) vs D1 (Galvas 1973).

    uv run python my_scripts/w3c_bakeoff.py                 # E2: the selection line, 70 % Nc
    uv run python my_scripts/w3c_bakeoff.py --transfer      # E4: every held-out line/build

Plan: ``docs/new-nasa-data/plans/32-w3c-experiment-matrix.md`` (E2, E4).
Pre-registration: ``docs/new-nasa-data/plans/_executed/29-w3c-diffuser-bakeoff.md`` §4,
**SIGNED at commit ec24419, before any candidate ran.**

    🛑 THIS DRIVER RECORDS AND SCORES AGAINST A PRE-REGISTERED BAND. IT INVENTS NOTHING.
    Both gates below are quoted from `plans/29` §4.1 as signed. Neither is restated,
    widened or reinterpreted here, and no threshold in this file was chosen after seeing a
    result.

    🛑 IT CHANGES NO COEFFICIENT AND WIRES NOTHING INTO THE SOLVER. D1 is scored as a
    CANDIDATE against the same solved diffuser-inlet state the control receives; the stage
    model is untouched, so ``map_tracker`` is expected to be IDENTICAL before and after.
    That is not a null result, it is the experimental design: the contest is the recovery
    law alone, with everything upstream and the choke criterion held COMMON
    (``findings/30`` §3).

────────────────────────────────────────────────────────────────────────────────────────────
THE METRIC, as declared in advance (`plans/29` §4.1, signed ec24419)

    Cp = (P_TE − P3) / (P03 − P3)        at the diffuser TRAILING EDGE

measured (median of the archive taps at ``r >= 0.98·r4``) against modelled, on the whole
70 % Nc flow sweep. Both arms form Cp from the **same** station-3 reference, which is the
diffuser's OWN inlet, so the stage's front-end offset divides out and this is a component
comparison rather than a stage one.

GATE 1 — MAGNITUDE:  |Cp_model − Cp_measured| <= that row's OWN exit-plane tap spread,
                     at EVERY settled (DFLAG=1) row.
GATE 2 — SHAPE:      the model must reproduce the sign of dCp/dphi across the sweep AND
                     actually reach Cp <= 0 at phi = 1.000.
                     *"A candidate that merely flattens Cp without reversing it has not
                     reproduced the mechanism, however close its magnitude lands. Such a
                     candidate scores B3, never B1."*

BOTH are required for outcome B1. Both candidates are reported, including the loser
(`model-bakeoff` §4: reporting only the winner is a silent multiple comparison).

────────────────────────────────────────────────────────────────────────────────────────────
WHAT THIS CANNOT DO — carried from ``my_scripts/diffuser_cp.py``, and it binds every number
below:

- **Station 3 is PRESSURE-ONLY.** This is a static-recovery measurement, NOT an energy
  balance. It cannot arbitrate the loss SPLIT, only the recovery.
- **The tap spread is DISTORTION**, circumferential + hub/shroud, which a meanline cannot
  reproduce by construction. It is the band, never an error bar on the model.
- **``UFLAG`` is the campaign label, never a settling flag** (CLAUDE.md rule 7b). The vaned
  map is two campaigns 18 months apart; the campaign is printed on every row.
"""

from __future__ import annotations

import argparse
import math
import statistics
import sys
import warnings
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import diffuser_cp as dc  # noqa: E402
import hecc_campaign as hc  # noqa: E402
import speedline_anatomy as sa  # noqa: E402
from hecc_stage import BACKSWEEP, IMPELLER, build  # noqa: E402

from turbodesign.centrifugal.diffusion import FlowState, VanedDiffuser  # noqa: E402
from turbodesign.centrifugal.diffusion_candidates import (  # noqa: E402
    VanedDiffuserGalvas,
    galvas_area_ratio,
    galvas_throat_blockage,
)
from turbodesign.centrifugal.galvas_tables import GalvasRangeError  # noqa: E402
from turbodesign.centrifugal.state import Air, Choked  # noqa: E402

FLUID = Air()

# The frozen control's own geometry object -- read off the stage the solver actually runs, so
# D1 cannot silently be handed a different machine from D0.
_VD: VanedDiffuser = next(c for c in build(BACKSWEEP).components if isinstance(c, VanedDiffuser))
R2 = IMPELLER["r_te"]  # impeller exit radius: where the vaneless endwall boundary layer starts

# ── D1's two derived inputs. NEITHER IS A COEFFICIENT AND NEITHER IS PINNED. ────────────────
# AR is pure geometry and therefore constant for this machine (see galvas_area_ratio).
# B5 is a function of the LIVE STATE and is recomputed per row inside `d1_row` -- see
# galvas_throat_blockage. Anything else would be category 3.
AREA_RATIO = galvas_area_ratio(
    r4=_VD.r4,
    b=_VD.b,
    blockage=_VD.blockage,
    beta_te_rad=math.radians(_VD.beta_te_deg),
    throat_area=_VD.throat_area,
)


@dataclass(frozen=True)
class Score:
    """One settled row, both candidates, and the pre-registered band."""

    rdg: str
    campaign: str
    nc_pct: float
    phi: float
    mdot_c: float
    cp_meas: float
    spread: float  # the row's OWN band (Gate 1)
    cp_d0: float | None
    cp_d1: float | None
    d1_status: str  # "ok" | "CHOKED" | "OUT OF RANGE: ..." | "no model"
    m_th: float | None  # D1's throat Mach -- Galvas's AMT axis
    b5: float | None  # D1's derived throat blockage -- Galvas's BARR axis
    cp_star_star: float | None  # the table's own value at (M_th, B5, AR)
    cp_d1_zero_recovery: float | None  # Galvas's Cp:=0 prescription, LE->TE (see below)


def _measured_te(row) -> tuple[float, float] | None:
    te = [t.cp_measured for t in row.taps if t.r_m >= dc.R4_M * 0.98]
    if not te:
        return None
    return statistics.median(te), max(te) - min(te)


def _cp_le_to_te(inlet: FlowState, p_te: float) -> float:
    """Cp = (P_TE − P3)/(P03 − P3). The measurand, formed identically for both arms."""
    return (p_te - inlet.P) / (inlet.P0 - inlet.P)


def d1_row(inlet: FlowState, mdot: float) -> dict:
    """Score D1 at one operating point. Range errors PROPAGATE into a reported status.

    ``Cp := 0`` is reported in its own column because it is Galvas's OWN prescription for the
    vertical portion of the speedline (TN D-7487 p.8) and D1's ``solve`` deliberately does NOT
    draw through choke (see ``diffusion_candidates.VanedDiffuserGalvas.solve``). Gate 2 asks
    whether the model reaches ``Cp <= 0``; refusing to report the branch that is supposed to
    produce that would be scoring the candidate on a mechanism its author did not use.
    """
    b5 = galvas_throat_blockage(inlet, R2, FLUID)
    model = VanedDiffuserGalvas(
        r4=_VD.r4,
        b=_VD.b,
        throat_area=_VD.throat_area,
        throat_blockage=b5,
        area_ratio=AREA_RATIO,
        blockage=_VD.blockage,
    )
    out: dict = {"b5": b5, "m_th": None, "cp_ss": None, "cp": None, "cp_zero": None}
    throat = model.throat_state(inlet, min(mdot, model.throat_capacity(inlet, FLUID)), FLUID)
    out["m_th"] = throat.mach

    # Galvas's Cp := 0 branch, always computable: it needs no table lookup at all.
    try:
        zero = model._exit_state(inlet, throat, mdot, FLUID, cp_recovery=0.0)
        out["cp_zero"] = _cp_le_to_te(inlet, zero.P)
    except (ValueError, Choked):
        out["cp_zero"] = None

    try:
        exit_state = model.solve(inlet, mdot, FLUID)
    except Choked as exc:
        out["status"] = f"CHOKED ({exc})"[:60]
        return out
    except GalvasRangeError as exc:
        out["status"] = f"OUT OF RANGE: {exc}".split("(")[0].strip()
        return out
    except ValueError as exc:
        out["status"] = f"ERROR: {exc}"[:60]
        return out
    out["cp_ss"] = model.cp_recovery(throat)
    out["cp"] = _cp_le_to_te(inlet, exit_state.P)
    out["status"] = "ok"
    return out


def score_line(speed_frac: float, config: str = "vaned") -> list[Score]:
    """Every settled row of one (speed, build), scored for both candidates."""
    rows = dc.cp_profile(speed_frac, config)
    raw = {r["RDG"]: r for r in (sa.raw_rows_for(speed_frac, config) or [])}
    out: list[Score] = []
    for r in rows:
        meas = _measured_te(r)
        if meas is None:
            continue
        cp_meas, spread = meas
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rec = hc.solve_case(raw[r.rdg])
        m = rec["model"]
        if not m or len(m.get("stage_states") or []) < 2:
            out.append(
                Score(
                    r.rdg,
                    r.campaign,
                    r.nc_pct,
                    r.phi,
                    r.mdot_c_kg_s,
                    cp_meas,
                    spread,
                    None,
                    None,
                    f"no model ({rec['status']})",
                    None,
                    None,
                    None,
                    None,
                )
            )
            continue
        inlet = FlowState(**m["stage_states"][0])
        cp_d0 = _cp_le_to_te(inlet, m["stage_states"][1]["P"])
        d1 = d1_row(inlet, rec["mdot_kg_s"])
        out.append(
            Score(
                r.rdg,
                r.campaign,
                r.nc_pct,
                r.phi,
                r.mdot_c_kg_s,
                cp_meas,
                spread,
                cp_d0,
                d1["cp"],
                d1["status"],
                d1["m_th"],
                d1["b5"],
                d1["cp_ss"],
                d1["cp_zero"],
            )
        )
    return out


# ───────────────────────────────── register / macro sources (E6 §8.2 macro debt) ──────
# Everything below is consumed by my_scripts/paper_numbers_tex.py so that
# findings/tables/candidate-register.tex can compile WITHOUT A TYPED DIGIT. Each is a
# property of the FROZEN control's own geometry or of a live solve -- never a literal.


def carter_exit_angle_deg() -> float:
    """D0's frozen diffuser exit FLOW angle (Carter deviation on the TE metal angle), deg.

    ⚠️ **It is flow-independent** -- that is the M2 defect, and it is the quantity D1 removes
    by construction. It moved when F1 corrected the chord (solidity enters Carter's
    ``delta = m*theta/sqrt(sigma)``), which is exactly why it must be a macro."""
    return _VD._cascade.exit_flow_angle_deg(0.5 * (_VD.r3 + _VD.r4))


def vane_chord_meridional() -> float:
    """The SUPERSEDED chord (F1): the meridional extent ``r4 - r3``, m. Computed from the
    live geometry, so it cannot drift from the radii the solver runs."""
    return _VD.r4 - _VD.r3


def vane_arc_main() -> float:
    """The true 3-D camberline arc now carried by the control (F1), m."""
    return _VD._resolved_chord


def galvas_n_values() -> int:
    """The count of tabulated ``Cp**`` values, COUNTED from the transcribed table itself."""
    from turbodesign.centrifugal.galvas_tables import PREC

    return sum(len(row) for arr in PREC.values() for row in arr)


def df_range(speed_frac: float = 0.70, config: str = "vaned") -> tuple[float, float]:
    """Lieblein ``Df`` over one speedline, evaluated on the CONVERGED diffuser states.

    D0's own loading view (:attr:`VanedDiffuser._cascade_loading`) is used, so this is the
    number the control's loss term actually saw -- not a re-derivation."""
    cas = _VD._cascade_loading
    r_mean = 0.5 * (_VD.r3 + _VD.r4)
    vals = []
    for row in sa.raw_rows_for(speed_frac, config) or []:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rec = hc.solve_case(row)
            m = rec["model"]
            if not m or len(m.get("stage_states") or []) < 2:
                continue
            inlet = FlowState(**m["stage_states"][0])
            out = FlowState(**m["stage_states"][1])
            vals.append(cas.diffusion_factor(inlet, out.V, out.Vt, r_mean))
    return min(vals), max(vals)


# ─────────────────────────────────────────────────────────────────────── the two gates


def gate1(scores: list[Score], key) -> tuple[int, int, float]:
    """|Cp_model − Cp_meas| <= that row's OWN tap spread, at EVERY settled row.

    Returns (rows passed, rows scoreable, worst |gap|/band ratio). A row the candidate
    cannot produce a number for is NOT counted as a pass -- it is counted in neither, and
    reported separately, because "no prediction" and "a prediction inside the band" must
    never look alike.
    """
    passed = n = 0
    worst = 0.0
    for s in scores:
        v = key(s)
        if v is None:
            continue
        n += 1
        ratio = abs(v - s.cp_meas) / s.spread
        worst = max(worst, ratio)
        passed += ratio <= 1.0
    return passed, n, worst


def gate2(scores: list[Score], key) -> tuple[bool, bool, float | None]:
    """(sign of dCp/dphi reproduced, reaches Cp <= 0 at phi = 1.000, Cp at the top row).

    The measured sign is taken from the data on this very line, not asserted.
    """
    pts = [(s.phi, key(s), s.cp_meas) for s in scores if key(s) is not None]
    if len(pts) < 2:
        return False, False, None
    pts.sort()
    meas_slope = pts[-1][2] - pts[0][2]
    mod_slope = pts[-1][1] - pts[0][1]
    top = max(scores, key=lambda s: s.phi)
    top_v = key(top)
    return (
        (meas_slope < 0) == (mod_slope < 0),
        top_v is not None and top_v <= 0.0 and top.phi >= 0.999,
        top_v,
    )


# ─────────────────────────────────────────────────────────────────────────── reporting


def _print_line(scores: list[Score], title: str) -> None:
    print(f"\n{'=' * 100}\n{title}\n{'=' * 100}")
    if not scores:
        print("  no settled rows with exit-plane taps")
        return
    print(
        f"{'RDG':>6} {'UFL':>4} {'phi':>6} {'mdotc':>7} {'Cp meas':>8} {'band':>7} "
        f"{'Cp D0':>8} {'|d|/band':>9} {'Cp D1':>8} {'|d|/band':>9} "
        f"{'M_th':>6} {'B5':>7} {'Cp**':>6} {'Cp D1@Cp**=0':>13}  status"
    )
    for s in scores:

        def rat(v):
            return "     -   " if v is None else f"{abs(v - s.cp_meas) / s.spread:9.2f}"

        def num(v, w=8, p=4):
            return " " * (w - 1) + "-" if v is None else f"{v:{w}.{p}f}"

        print(
            f"{s.rdg:>6} {s.campaign:>4} {s.phi:6.3f} {s.mdot_c:7.4f} {s.cp_meas:8.4f} "
            f"{s.spread:7.4f} {num(s.cp_d0)} {rat(s.cp_d0)} {num(s.cp_d1)} {rat(s.cp_d1)} "
            f"{num(s.m_th, 6, 3)} {num(s.b5, 7, 5)} {num(s.cp_star_star, 6, 3)} "
            f"{num(s.cp_d1_zero_recovery, 13)}  {s.d1_status}"
        )

    print("\n  -- THE TWO PRE-REGISTERED GATES (plans/29 §4.1, signed ec24419) --")
    for name, key in (("D0 (control)", lambda s: s.cp_d0), ("D1 (Galvas)", lambda s: s.cp_d1)):
        p, n, worst = gate1(scores, key)
        sign_ok, neg_ok, top = gate2(scores, key)
        n_missing = sum(1 for s in scores if key(s) is None)
        print(
            f"  {name:<14} GATE 1 magnitude: {p}/{n} rows inside their own band"
            f" (worst {worst:.2f}x band; {n_missing} rows with NO prediction)"
        )
        print(
            f"  {'':<14} GATE 2 shape    : dCp/dphi sign {'REPRODUCED' if sign_ok else 'WRONG'}"
            f" · Cp<=0 at phi=1.000 {'YES' if neg_ok else 'NO'}"
            f" (Cp at top row = {'n/a' if top is None else f'{top:+.4f}'})"
        )
    # Galvas's own vertical-speedline branch, reported separately and never as D1's score.
    p, n, worst = gate1(scores, lambda s: s.cp_d1_zero_recovery)
    sign_ok, neg_ok, top = gate2(scores, lambda s: s.cp_d1_zero_recovery)
    print(
        f"  {'D1 @ Cp**:=0':<14} (Galvas p.8 vertical-speedline branch, reported SEPARATELY, "
        f"never as D1's score)"
    )
    print(
        f"  {'':<14} GATE 1: {p}/{n} inside band (worst {worst:.2f}x) · "
        f"GATE 2: sign {'REPRODUCED' if sign_ok else 'WRONG'}, "
        f"Cp<=0 at phi=1 {'YES' if neg_ok else 'NO'} "
        f"(top row Cp = {'n/a' if top is None else f'{top:+.4f}'})"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--speed", type=float, default=0.70)
    ap.add_argument("--config", default="vaned", choices=["vaned", "vaneless_bmi"])
    ap.add_argument("--transfer", action="store_true", help="E4: every held-out HECC line")
    args = ap.parse_args()

    print("\nD1 derived inputs — NEITHER IS A COEFFICIENT, NEITHER IS PINNED")
    print(f"  AR = A6/A5 = 2*pi*r4*b*(1-blockage)*cos(beta_te) / A_th = {AREA_RATIO:.4f}")
    print(f"     A6 = {AREA_RATIO * _VD.throat_area:.6f} m2   A5 = {_VD.throat_area:.6f} m2")
    print(
        f"     (the BARE ANNULUS ratio, findings/30 §1.5's upper bound, is "
        f"{2 * math.pi * _VD.r4 * _VD.b * (1 - _VD.blockage) / _VD.throat_area:.4f})"
    )
    print("  B5 = 2*(0.37*x/Re_x^0.2)/8/b, x = (r3-r2)/cos(alpha) — RECOMPUTED EVERY ROW")

    if args.transfer:
        for sp in (0.70, 0.75, 0.85, 0.90, 0.95, 1.00, 1.05):
            _print_line(
                score_line(sp, "vaned"),
                f"HECC VANED · {sp:.0%} Nc"
                + ("  ← THE SELECTION LINE (TRAINING DATA)" if sp == 0.70 else "  ← HELD OUT"),
            )
        return
    _print_line(
        score_line(args.speed, args.config),
        f"HECC {args.config.upper()} · {args.speed:.0%} Nc",
    )


if __name__ == "__main__":
    main()
