"""W3c — the COEFFICIENT-REACHABILITY diagnostic, promoted to a tracked driver.

    uv run python my_scripts/hecc_reachability.py            # run, write JSON, print summary
    uv run python my_scripts/hecc_reachability.py --speed 0.70

Promotes ``docs/new-nasa-data/findings/33-w3c-loss-vs-blockage.md`` §1 out of the
untracked scratchpad it was born in. That finding's §0 is explicit: *"a diagnosis that
cannot be regenerated cannot be checked, and cannot be shown to have stopped being true …
promoting the reconstruction into a tracked driver with a guard is the first task any
follow-on wave must do."* This is that driver.

    🛑 THIS DRIVER RECORDS. IT DOES NOT DECIDE, ADOPT OR FIT.
    Every multiplier below is a COMPUTED REQUIREMENT — the factor by which one existing,
    published coefficient would have to be scaled to make the modelled diffuser Cp equal
    the MEASURED Cp at that row. No coefficient is created, changed or written; nothing in
    ``turbodesign/`` is touched. ``git diff --stat turbodesign/`` must be EMPTY at this
    driver's commit. The verdicts live in the finding, against the numbers printed here.

    🛑 IT READS THE FROZEN MODEL ONLY. The counterfactual solve mirrors
    ``VanedDiffuser.solve`` (diffusion.py:794-890) line-for-line — the exact discipline
    ``speedline_anatomy._mirror_vaned_diffuser`` already uses. The only difference is that
    each of the three INTERNAL cascade loss terms is multiplied by a scalar k before the
    fixed point closes. Because each of ``_Cascade.incidence_loss`` /
    ``.friction_loss`` / ``.loading_loss`` is LINEAR in its own published coefficient
    (``f_inc`` / ``Cf`` / ``blade_loading_k``), multiplying the returned Δh by k is
    IDENTICAL to multiplying that coefficient by k — no coefficient is invented, and the
    frozen methods are called, never patched.

WHAT IS COMPUTED, per settled (DFLAG=1) vaned row on the 70 % Nc line:

  (a) k_finc / k_cf / k_kbl — the multiplier on ONE term (others held at their PUBLISHED
      value, choke onset kept live) required to drive modelled Cp down to measured Cp.
      Cp is monotone-decreasing in each k (more loss → lower exit P0 → lower exit static),
      so the requirement is found by bisection. If even driving the row to the point where
      the fixed-angle throat can no longer pass the flow (a ``Choked`` floor) leaves Cp
      above measured, there is NO root: ``null`` is stored, never a clamped or fabricated
      value. A "no solution" is a real, reportable outcome (findings/33 §1.3).

  (b) cp_d0            — the modelled Cp at the PUBLISHED coefficients (k = 1), the incumbent.
      cp_finc_ceiling  — the modelled Cp with ``f_inc`` raised to its PHYSICAL CEILING of
                         1.0 (others published). ``f_inc`` is the fraction of a velocity
                         component's kinetic energy destroyed (``incidence_loss``:
                         Δh = f_inc·½(V·sin Δi)²), so f_inc ≤ 1 BY CONSTRUCTION. That
                         ceiling is the whole point of §1.2's refutation: it bounds how far
                         incidence can be pushed without violating its own energy meaning.

THE MEASURAND (identical to w3c_bakeoff, plans/29 §4.1, signed):

    Cp = (P_TE − P3) / (P03 − P3)         at the diffuser TRAILING EDGE

component-level, formed from the diffuser's OWN inlet (station 3) reference. Station 3 is
PRESSURE-ONLY — a static-recovery measurement, not an energy balance. The measured Cp and
its exit-plane tap spread come straight from the archive taps via ``w3c_bakeoff`` /
``diffuser_cp`` — no measured number is typed here.

    🛑 UFLAG IS THE CAMPAIGN LABEL, NEVER A SETTLING FLAG (CLAUDE.md rule 7b). The vaned
    map is two campaigns 18 months apart; the campaign is carried on every row. §1's
    reachability uses all settled rows (both campaigns); the campaign-restricted P06 branch
    of the finding (§2.3) is NOT reproduced here — this driver is §1 only.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import diffuser_cp as dc  # noqa: E402
import hecc_campaign as hc  # noqa: E402
import speedline_anatomy as sa  # noqa: E402
import w3c_bakeoff as wb  # noqa: E402
from hecc_stage import BACKSWEEP, build  # noqa: E402

from turbodesign.centrifugal.diffusion import (  # noqa: E402
    FlowState,
    VanedDiffuser,
    _vm_at_angle,
)
from turbodesign.centrifugal.state import Air, Choked  # noqa: E402

FLUID = Air()

# The frozen control's own geometry object — read off the stage the solver actually runs,
# so the counterfactual cannot silently be handed a different machine from D0.
_VD: VanedDiffuser = next(c for c in build(BACKSWEEP).components if isinstance(c, VanedDiffuser))

# Published coefficient values, READ FROM THE FROZEN MODEL (never typed). f_inc and Cf are
# the vaned diffuser's own frozen scalars; blade_loading_k is the cascade default the
# loading loss actually uses. The ceiling 1.0 is definitional — the fraction-of-KE bound.
F_INC_PUB = _VD.f_inc
CF_PUB = _VD.Cf
K_BL_PUB = _VD._cascade_loading.blade_loading_k
F_INC_CEILING = 1.0

OUT = REPO / "my_scripts" / "outputs" / "w3c_reachability.json"


def _cp_at_multipliers(
    inlet: FlowState, mdot: float, k_finc: float, k_cf: float, k_kbl: float
) -> float | None:
    """Modelled diffuser Cp with the three INTERNAL terms scaled by (k_finc, k_cf, k_kbl).

    Mirrors ``VanedDiffuser.solve`` (diffusion.py:794-890) exactly — same two cascade
    views, same alpha4/area4/d_h, same live choke-onset term, same under-relaxed fixed
    point and break test — with each internal term multiplied by its scalar. Returns
    ``None`` when the fixed-angle row can no longer pass the flow at these multipliers
    (``Choked``): that is the reachability FLOOR, reported as "no number", never clamped.
    """
    vd = _VD
    cas, cas_load = vd._cascade, vd._cascade_loading
    r_mean = 0.5 * (vd.r3 + vd.r4)
    T0 = inlet.T0
    alpha4 = math.radians(cas.exit_flow_angle_deg(r_mean))
    area4 = 2.0 * math.pi * vd.r4 * vd.b * (1.0 - vd.blockage)
    d_h = (
        2.0
        * vd.b
        * (2.0 * math.pi * r_mean / cas_load.n_vanes)
        / (vd.b + 2.0 * math.pi * r_mean / cas_load.n_vanes)
    )

    # Constant across the fixed point (functions of the frozen inlet only): the incidence
    # loss (keyed off the LE metal angle, not the exit velocity) and the choke-onset loss.
    dh_inc = cas.incidence_loss(inlet)
    dh_choke = vd._choke_loss(inlet, mdot, FLUID)

    P0 = inlet.P0
    try:
        for _ in range(200):
            Vm4 = _vm_at_angle(P0, T0, alpha4, area4, mdot, FLUID)
            V4 = Vm4 / math.cos(alpha4)
            Vt4 = Vm4 * math.tan(alpha4)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                dh_load = cas_load.loading_loss(inlet, V4, Vt4, r_mean)
            dh_fric = cas.friction_loss(inlet, V4, d_h)
            dh_total = k_finc * dh_inc + k_cf * dh_fric + k_kbl * dh_load + dh_choke
            T4 = T0 - V4 * V4 / (2.0 * FLUID.cp)
            P0_new = inlet.P0 * math.exp(-(dh_total / T4) / FLUID.R)
            P0_new = P0 + 0.5 * (P0_new - P0)  # under-relax: the Df feedback is stiff
            if abs(P0_new - P0) < 1e-8 * P0:
                P0 = P0_new
                break
            P0 = P0_new

        # Exit static on the converged state — the same P a state_from_totals build yields.
        Vm4 = _vm_at_angle(P0, T0, alpha4, area4, mdot, FLUID)
    except Choked:
        return None
    V4 = Vm4 / math.cos(alpha4)
    T4 = T0 - V4 * V4 / (2.0 * FLUID.cp)
    P4 = P0 * (T4 / T0) ** (FLUID.gamma / (FLUID.gamma - 1.0))
    return (P4 - inlet.P) / (inlet.P0 - inlet.P)


def _required_multiplier(inlet: FlowState, mdot: float, term: str, cp_meas: float) -> float | None:
    """The multiplier k on ONE term that makes modelled Cp == cp_meas. ``None`` if no root.

    Cp is monotone-decreasing in k. Bracket [k_lo, k_hi] with Cp(k_lo) >= cp_meas >= Cp(k_hi),
    then bisect. k_lo = 0 (term off — the maximum reachable Cp): if Cp there is already below
    cp_meas, reaching cp_meas would need a NEGATIVE coefficient — no physical root, ``None``.
    Expanding k_hi, a ``Choked`` floor (Cp = None) is treated as the reachability ceiling: if
    the lowest attainable Cp before choke is still above cp_meas, there is no root, ``None``.
    """

    def cp_of(k: float) -> float | None:
        mult = {
            "f_inc": (k, 1.0, 1.0),
            "Cf": (1.0, k, 1.0),
            "k_bl": (1.0, 1.0, k),
        }[term]
        return _cp_at_multipliers(inlet, mdot, *mult)

    cp_lo = cp_of(0.0)  # term off: the highest attainable Cp
    if cp_lo is None or cp_lo < cp_meas:
        # Even with the term entirely removed the model sits below the measurement; no k>=0
        # raises Cp to it (the requirement would be a negative coefficient).
        return None

    # Expand k_hi until Cp(k_hi) <= cp_meas, or a Choked floor is met.
    k_lo, k_hi = 0.0, 1.0
    cp_hi = cp_of(k_hi)
    while cp_hi is not None and cp_hi > cp_meas and k_hi < 1e9:
        k_lo, k_hi = k_hi, k_hi * 2.0
        cp_hi = cp_of(k_hi)

    if cp_hi is None:
        # Choke between k_lo and k_hi. Find the choke boundary; the last feasible Cp is the
        # reachability floor. If that floor is still above cp_meas, no root exists.
        a, b, cp_a = k_lo, k_hi, cp_of(k_lo)
        for _ in range(100):
            m = 0.5 * (a + b)
            cm = cp_of(m)
            if cm is None:
                b = m
            else:
                a, cp_a = m, cm
        if cp_a is None or cp_a > cp_meas:
            return None
        k_hi = a  # feasible; Cp(a) <= cp_meas, bracket is [k_lo, a]
    elif cp_hi > cp_meas:
        return None  # k_hi hit 1e9 and still above measured — unreachable

    # Bisect for Cp(k) == cp_meas within [k_lo, k_hi].
    for _ in range(200):
        m = 0.5 * (k_lo + k_hi)
        cm = cp_of(m)
        if cm is None:  # stepped past the choke floor — pull back
            k_hi = m
            continue
        if cm > cp_meas:
            k_lo = m
        else:
            k_hi = m
    return 0.5 * (k_lo + k_hi)


def build_rows(speed_frac: float, config: str = "vaned") -> list[dict]:
    """Per-row reachability record, mirroring w3c_bakeoff.score_line's row iteration."""
    profile = dc.cp_profile(speed_frac, config)
    raw = {r["RDG"]: r for r in (sa.raw_rows_for(speed_frac, config) or [])}
    rows: list[dict] = []
    for r in profile:
        meas = wb._measured_te(r)
        if meas is None:
            continue
        cp_meas, spread = meas
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rec = hc.solve_case(raw[r.rdg])
        m = rec["model"]
        if not m or len(m.get("stage_states") or []) < 2:
            continue
        inlet = FlowState(**m["stage_states"][0])
        mdot = rec["mdot_kg_s"]

        # cp_d0: the incumbent, at the published coefficients. Reproduced by the mirror at
        # k = 1, and cross-checked against the solver's own exit static (self-check below).
        cp_d0 = _cp_at_multipliers(inlet, mdot, 1.0, 1.0, 1.0)
        cp_d0_solver = wb._cp_le_to_te(inlet, m["stage_states"][1]["P"])

        k_finc = _required_multiplier(inlet, mdot, "f_inc", cp_meas)
        k_cf = _required_multiplier(inlet, mdot, "Cf", cp_meas)
        k_kbl = _required_multiplier(inlet, mdot, "k_bl", cp_meas)
        cp_finc_ceiling = _cp_at_multipliers(inlet, mdot, F_INC_CEILING / F_INC_PUB, 1.0, 1.0)

        rows.append(
            {
                "rdg": r.rdg,
                "campaign": r.campaign,
                "phi": r.phi,
                "mdot_c": r.mdot_c_kg_s,
                "cp_meas": cp_meas,
                "spread": spread,
                "cp_d0": cp_d0,
                "cp_d0_solver": cp_d0_solver,
                "k_finc": k_finc,
                "k_cf": k_cf,
                "k_kbl": k_kbl,
                "finc_req": None if k_finc is None else k_finc * F_INC_PUB,
                "cf_req": None if k_cf is None else k_cf * CF_PUB,
                "kbl_req": None if k_kbl is None else k_kbl * K_BL_PUB,
                "cp_finc_ceiling": cp_finc_ceiling,
                # kept only for the second pass; popped before the row is serialised.
                "_inlet": inlet,
                "_mdot": mdot,
            }
        )
    rows.sort(key=lambda d: d["phi"])

    # ---- second pass: the SINGLE-CONSTANT-COEFFICIENT studies (friction, blockage). ----
    # findings/33 §1.2 scores ONE coefficient value across the whole line: the value that
    # hits the top (highest-flow / choke) row. For friction and blade-loading blockage that
    # value is the top row's cf_req / kbl_req, held constant. As a multiplier on the frozen
    # coefficient it is exactly that row's k_cf / k_kbl, applied to every row — so the mirror
    # is reused unchanged; only the constant it holds is new. A held value that drives a row
    # to the Choked floor stores null for that row (never clamped).
    top = _top_row(rows)
    k_cf_const = top["k_cf"]  # None only if the top row itself had no root (not expected)
    k_kbl_const = top["k_kbl"]
    for d in rows:
        inlet, mdot = d.pop("_inlet"), d.pop("_mdot")
        d["cp_cf_study"] = (
            None if k_cf_const is None else _cp_at_multipliers(inlet, mdot, 1.0, k_cf_const, 1.0)
        )
        d["cp_kbl_study"] = (
            None if k_kbl_const is None else _cp_at_multipliers(inlet, mdot, 1.0, 1.0, k_kbl_const)
        )
    return rows


def _top_row(rows: list[dict]) -> dict:
    """The highest-flow (choke) row: the value whose coefficient the §1.2 studies hold.

    Keyed on (phi, mdot_c) so the two phi = 1.000 rows tie-break on corrected flow — this
    picks the collapse row (findings/33 §1.2 uses its cf_req = 0.0836, kbl_req = 0.8815)."""
    return max(rows, key=lambda d: (d["phi"], d["mdot_c"]))


def _band_ratio(row: dict, key: str) -> float | None:
    v = row[key]
    if v is None or row["spread"] == 0.0:
        return None
    return abs(v - row["cp_meas"]) / row["spread"]


def summarize(rows: list[dict]) -> dict:
    finc = [r["finc_req"] for r in rows if r["finc_req"] is not None]
    cf = [r["cf_req"] for r in rows if r["cf_req"] is not None]
    kbl = [r["kbl_req"] for r in rows if r["kbl_req"] is not None]
    ceil_ratios = [
        (_band_ratio(r, "cp_finc_ceiling"), r) for r in rows if r["cp_finc_ceiling"] is not None
    ]
    ceil_ratios = [(x, r) for x, r in ceil_ratios if x is not None]
    reached = [(x, r) for x, r in ceil_ratios if x <= 1.0]
    worst = max(ceil_ratios, key=lambda t: t[0]) if ceil_ratios else None
    d0_repro = max(
        (abs(r["cp_d0"] - r["cp_d0_solver"]) for r in rows if r["cp_d0"] is not None),
        default=None,
    )
    top = _top_row(rows) if rows else None

    def _study_worst(key: str) -> float | None:
        ratios = [_band_ratio(r, key) for r in rows]
        ratios = [x for x in ratios if x is not None]
        return max(ratios) if ratios else None

    return {
        "n_rows": len(rows),
        "finc_req_min": min(finc) if finc else None,
        "finc_req_max": max(finc) if finc else None,
        "finc_no_solution_rows": sum(1 for r in rows if r["finc_req"] is None),
        "cf_req_min": min(cf) if cf else None,
        "cf_req_max": max(cf) if cf else None,
        "kbl_req_min": min(kbl) if kbl else None,
        "kbl_req_max": max(kbl) if kbl else None,
        "finc_ceiling_reaches_band_anywhere": bool(reached),
        "finc_ceiling_reached_rdgs": [r["rdg"] for _, r in reached],
        "finc_ceiling_reached_band_worst": None if worst is None else worst[0],
        "finc_ceiling_band_worst_rdg": None if worst is None else worst[1]["rdg"],
        # §1.2 single-constant-coefficient studies: the held value (top-row required
        # coefficient) and the worst-row band multiple it lands at across the whole sweep.
        "cf_study_value": None if top is None else top["cf_req"],
        "cf_study_band_worst": _study_worst("cp_cf_study"),
        "kbl_study_value": None if top is None else top["kbl_req"],
        "kbl_study_band_worst": _study_worst("cp_kbl_study"),
        "cp_d0_mirror_vs_solver_max_abs_err": d0_repro,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--speed", type=float, default=0.70)
    ap.add_argument("--config", default="vaned")
    ap.add_argument("--json", type=Path, default=OUT)
    args = ap.parse_args()

    rows = build_rows(args.speed, args.config)
    summary = summarize(rows)

    # HARD self-check (physics review, 2026-07-23): the k=1 mirror MUST reproduce the frozen
    # solver's Cp on every solved row. If it does not, the reachability multipliers below are
    # measured against the wrong baseline and are meaningless. Assert -- never merely print --
    # so a divergent mirror halts the run instead of shipping a plausible-but-wrong number.
    #   NOTE on the choke FLOOR: the mirror's only Choked path is the ANNULUS (area4) continuity
    #   peak inside VanedDiffuser._vm_at_angle, NOT the geometric-throat gate the frozen solve
    #   raises first. Here that is inert -- throat_capacity is loss-independent, every included
    #   row clears it at k=1, and raising k never lowers it -- so the mirror and the frozen solver
    #   floor on the same passage at the same k. A "no-solution" row is that annulus choke.
    _repro = summary["cp_d0_mirror_vs_solver_max_abs_err"]
    assert _repro is not None and _repro < 1e-9, (
        f"mirror diverged from the frozen solver (max |Cp err| = {_repro}); the reachability "
        "multipliers are invalid -- fix the mirror before trusting this run"
    )

    payload = {
        "speed": f"{round(args.speed * 100)}",
        "published": {
            "f_inc": F_INC_PUB,
            "Cf": CF_PUB,
            "k_bl": K_BL_PUB,
            "f_inc_ceiling": F_INC_CEILING,
        },
        "rows": rows,
        "summary": summary,
    }
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(payload, indent=1))

    # ---- sanity summary (printed, not decided) ----
    print(f"wrote {args.json}")
    print(f"rows: {summary['n_rows']} (vaned {args.config}, {payload['speed']}% Nc)")
    print(
        f"cp_d0 mirror-vs-solver max |err|: {summary['cp_d0_mirror_vs_solver_max_abs_err']:.2e}"
        "   (k=1 mirror reproduces the frozen solver's Cp)"
    )
    print(
        f"f_inc required: {summary['finc_req_min']:.3f} .. {summary['finc_req_max']:.3f}"
        f"   (published {F_INC_PUB}, ceiling {F_INC_CEILING};"
        f" {summary['finc_no_solution_rows']} rows no-solution)"
    )
    print(
        f"Cf   required: {summary['cf_req_min']:.4f} .. {summary['cf_req_max']:.4f}"
        f"   (published {CF_PUB})"
    )
    print(
        f"k_bl required: {summary['kbl_req_min']:.4f} .. {summary['kbl_req_max']:.4f}"
        f"   (published {K_BL_PUB})"
    )
    reach = summary["finc_ceiling_reaches_band_anywhere"]
    print(
        f"f_inc = {F_INC_CEILING} (ceiling) reaches the measured Cp band ANYWHERE: "
        f"{'YES ' + str(summary['finc_ceiling_reached_rdgs']) if reach else 'NO'}"
        f"   (best it does is {summary['finc_ceiling_reached_band_worst']:.2f}x band"
        f" at worst row RDG {summary['finc_ceiling_band_worst_rdg']})"
    )
    print(
        f"Cf held CONSTANT at top-row {summary['cf_study_value']:.4f}: worst-row band "
        f"{summary['cf_study_band_worst']:.2f}x  (matches at choke, far off at low flow)"
    )
    print(
        f"k_bl held CONSTANT at top-row {summary['kbl_study_value']:.4f}: worst-row band "
        f"{summary['kbl_study_band_worst']:.2f}x"
    )
    print("\nRECORDS ONLY — verdicts live in findings/33; nothing here is adopted.")


if __name__ == "__main__":
    main()
