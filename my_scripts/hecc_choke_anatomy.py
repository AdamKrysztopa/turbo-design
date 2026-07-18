"""EXPLORATORY (not pre-registered) -- anatomy of the HECC vaned-map choke mechanism.

    uv run python my_scripts/hecc_choke_anatomy.py

READ-ONLY DIAGNOSTIC. `turbodesign/` is not touched, no coefficient is changed, nothing is
adopted. Scores the maintainer's scorecard observation: the MEASURED stage speedlines (TPR70 vs
corrected flow) droop steeply at their high-flow ends while the MODEL speedlines stay flat.

Reports, per vaned speedline (steady settled rows, DFLAG=1):
  1. where the model and measured speedlines END (highest-flow row, and its status);
  2. the measured and model TPR70 droop from each speedline's peak to its high-flow end;
  3. at the highest-flow rows: the vaned-diffuser throat area ratio A_th/A*_th that drives
     Aungier's choke-onset loss (diffusion.py:_choke_loss), the onset variable x, the loss in
     J/kg, and its share of the diffuser's total loss;
  4. the model's actual continuity-limiting capacity at the diffuser (its EXIT ANNULUS, which
     is what `_vm_at_angle` brackets) versus the geometric throat's 1-D sonic capacity;
  5. the droop DECOMPOSITION -- TPR30 (impeller channel) versus the downstream recovery ratio
     TPR70/TPR30 (vaned diffuser + bend + EGV) -- which localises the missing droop;
  6. a model-only sweep PAST the last measured row at 100% and 105% Nc, to find where the
     model's own speedline actually terminates and on which station.
"""

from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hecc_campaign import LBM_TO_KG, _decoder  # noqa: E402
from hecc_cases import read_map_rows  # noqa: E402
from hecc_stage import BACKSWEEP, build  # noqa: E402

from turbodesign.centrifugal.diffusion import VanedDiffuser  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "my_scripts" / "outputs" / "results.jsonl"
ARCHIVE = ROOT / "data" / "NASA-HECC-Data-Archive"
VANED = "HECCvanedData_12MilExitClearance.csv"


def model_tpr70(model):
    if not model or len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_PR"]


def model_tpr30(model):
    if not model or not model.get("stage_states"):
        return None
    return model["stage_states"][0]["P0"] / model["stations"]["impeller_le"]["P0"]


def choke_anatomy_live() -> dict:
    """The finding-25 metrics as a dict, re-solved LIVE -- the macro generator's entry point.

    ⚠️ EXPLORATORY / POST-CAMPAIGN / NOT PRE-REGISTERED. A DIAGNOSIS, not a patch: every gap
    below is REPORTED, never closed (docs/DO-NOT-FIT.md). No coefficient, area or line of
    ``turbodesign/`` is touched. It scores no pre-registration and amends no locked verdict.

    ``main()`` reads ``my_scripts/outputs/results.jsonl``, which is UNTRACKED. This path
    re-solves the vaned rows through the same frozen model instead, so the guarded macro
    generator reproduces on a clean checkout (same pattern as
    ``hecc_er13d.clearance_slopes_live``).

    Source of record: docs/new-nasa-data/findings/25-exploratory-choke-mechanism.md.
    """
    import warnings

    import hecc_campaign as hc

    stage = build(BACKSWEEP)
    fluid = stage.fluid
    g, R = fluid.gamma, fluid.R
    vd = next(c for c in stage.components if isinstance(c, VanedDiffuser))
    A_th = vd.throat_area
    A_exit = 2.0 * math.pi * vd.r4 * vd.b * (1.0 - vd.blockage)

    decoder = _decoder()
    rows = [r for r in read_map_rows(ARCHIVE, decoder) if r["source_file"] == VANED]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        recs = [hc.solve_case(r) for r in rows]
    by_rdg = {r["RDG"]: r for r in rows}

    statuses = defaultdict(int)
    for r in recs:
        statuses[r["status"]] += 1

    lines = defaultdict(list)
    for rec in recs:
        row = by_rdg[rec["RDG"]]
        lines[round(float(row["NC"]))].append((rec["mdot_kg_s"], rec, row))
    for v in lines.values():
        v.sort(key=lambda t: t[0])

    per_speed: dict[int, dict] = {}
    for nc in sorted(lines):
        pts = lines[nc]
        meas70 = [float(row["TPR70"]) for _, _, row in pts]
        mod70 = [model_tpr70(rec["model"]) for _, rec, _ in pts]
        meas30 = [float(row["TPR30"]) for _, _, row in pts]
        mod30 = [model_tpr30(rec["model"]) for _, rec, _ in pts]

        # Stage droop: peak of the speedline -> its highest-flow settled row.
        d_meas = (meas70[-1] - max(meas70)) / max(meas70) * 100.0
        d_mod = (mod70[-1] - max(mod70)) / max(mod70) * 100.0

        # Downstream recovery ratio TPR70/TPR30 (vaned diffuser + bend + EGV), first -> last.
        dn_meas = (meas70[-1] / meas30[-1]) / (meas70[0] / meas30[0]) - 1.0
        dn_mod = (mod70[-1] / mod30[-1]) / (mod70[0] / mod30[0]) - 1.0

        # Throat state at the highest-flow settled row, on the model's own converged
        # diffuser-inlet total state, Cd = 1 (no fitted blockage).
        m_hi, rec_hi, row_hi = pts[-1]
        s3 = rec_hi["model"]["stage_states"][0]
        P0, T0 = s3["P0"], s3["T0"]
        mdot = float(row_hi["MDOTC"]) * LBM_TO_KG
        rho0, a0 = P0 / (R * T0), fluid.speed_of_sound(T0)
        A_star = (mdot / (rho0 * a0)) * ((g + 1.0) / 2.0) ** ((g + 1.0) / (2.0 * (g - 1.0)))
        ratio = A_th / A_star
        cap = (
            A_th
            * P0
            / math.sqrt(T0)
            * math.sqrt(g / R)
            * (2.0 / (g + 1.0)) ** ((g + 1.0) / (2.0 * (g - 1.0)))
        )
        per_speed[nc] = {
            "n": len(pts),
            "mdot_end": m_hi,
            "droop_meas_pct": d_meas,
            "droop_model_pct": d_mod,
            "droop_deficit": d_meas / d_mod,
            "downstream_meas_pct": 100.0 * dn_meas,
            "downstream_model_pct": 100.0 * dn_mod,
            "A_th_over_A_star": ratio,
            "x_onset": vd.choke_onset_scale * (vd.choke_onset_threshold - ratio),
            "throat_mach": throat_mach(1.0 / ratio, g) if ratio >= 1.0 else float("nan"),
            "throat_capacity": cap,
            "mdot_over_capacity": mdot / cap,
            # Sonic capacity is LINEAR in P0, so the factor by which the model's
            # diffuser-inlet total pressure exceeds the value that would just choke the
            # geometric throat at this flow is exactly capacity/mdot - 1. (E-R6's
            # "P0_3 is too high", recomputed here per speedline.)
            "p03_excess_pct": 100.0 * (cap / mdot - 1.0),
        }

    # Where the MODEL's own speedline terminates, past the last measured row. Design-point
    # inlet and nominal clearance: indicative of capacity, not a per-row restatement.
    ext = {
        nc: _extend(stage, sc, per_speed[nc]["mdot_end"]) for nc, sc in ((100, 1.00), (105, 1.05))
    }

    return {
        "exploratory": True,
        "n_rows": len(recs),
        "status_tally": dict(statuses),
        "n_choked": statuses.get("choked", 0),
        "n_converged": statuses.get("converged", 0),
        "A_throat": A_th,
        "A_exit": A_exit,
        "area_ratio": A_exit / A_th,
        "per_speed": per_speed,
        "extension": ext,
        "droop_deficit_lo": min(v["droop_deficit"] for v in per_speed.values()),
        "droop_deficit_hi": max(v["droop_deficit"] for v in per_speed.values()),
        "downstream_meas_lo": min(-v["downstream_meas_pct"] for v in per_speed.values()),
        "downstream_meas_hi": max(-v["downstream_meas_pct"] for v in per_speed.values()),
        # The range the model REPRODUCES, over the speedlines where it has the correct sign.
        # The sign-inverted line is reported separately, never folded into this range.
        "downstream_model_lo": min(
            -v["downstream_model_pct"] for v in per_speed.values() if v["downstream_model_pct"] < 0
        ),
        "downstream_model_hi": max(
            -v["downstream_model_pct"] for v in per_speed.values() if v["downstream_model_pct"] < 0
        ),
        "downstream_factor_lo": min(
            v["downstream_meas_pct"] / v["downstream_model_pct"]
            for v in per_speed.values()
            if v["downstream_model_pct"] < 0
        ),
        "downstream_factor_hi": max(
            v["downstream_meas_pct"] / v["downstream_model_pct"]
            for v in per_speed.values()
            if v["downstream_model_pct"] < 0
        ),
        # The speedlines where the model's downstream recovery ratio IMPROVES while the rig's
        # collapses -- the sign is wrong, so a meas/model RATIO there is meaningless and these
        # lines are excluded from downstream_factor_* above rather than absorbed into it.
        "downstream_signflip_speeds": [
            nc for nc, v in per_speed.items() if v["downstream_model_pct"] > 0
        ],
        "x_max": max(v["x_onset"] for v in per_speed.values()),
        # Linear term k_low*x and the high-power term x^p reach parity at this x.
        "x_parity": vd.choke_k_low ** (1.0 / (vd.choke_high_power - 1.0)),
    }


def _extend(stage, rpm_scale: float, m_end: float) -> dict:
    """Sweep the MODEL past the last measured row until it chokes; report where and how hard."""
    import warnings

    from hecc_stage import P01, RPM, T01

    from turbodesign.centrifugal import InletState
    from turbodesign.centrifugal.solver import Choked

    rpm, m = RPM * rpm_scale, m_end
    trace: list[tuple[float, float]] = []
    out = {"mdot_measured_end": m_end, "mdot_refused": None, "mdot_choke": None, "station": None}
    while m <= 8.0:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                op = stage.solve(mdot=m, rpm=rpm, inlet=InletState(P0=P01, T0=T01))
            trace.append((m, op.stage_PR))
        except Choked as e:
            # TWO different flows, and they are NOT the same number:
            #   mdot_refused -- the first requested flow the model REFUSES (where its
            #                   speedline terminates on the map). This is what finding 25's
            #                   "model terminates at" column reports.
            #   mdot_choke   -- the capacity the raising station itself reports.
            out["mdot_refused"] = m
            out["mdot_choke"] = e.mdot_choke
            out["station"] = e.station
            break
        except Exception as e:  # noqa: BLE001 -- report, never swallow
            out["error"] = f"{type(e).__name__}: {str(e)[:80]}"
            break
        m = round(m + 0.01, 6)
    if trace:
        out["mdot_last"] = trace[-1][0]
        out["TPR70_first"] = trace[0][1]
        out["TPR70_last"] = trace[-1][1]
        out["collapse_pct"] = 100.0 * (trace[-1][1] / trace[0][1] - 1.0)
        out["past_measured_pct"] = 100.0 * (trace[-1][0] - m_end) / m_end
    if out["mdot_choke"] is not None:
        out["choke_past_measured_pct"] = 100.0 * (out["mdot_choke"] - m_end) / m_end
    return out


def main() -> None:
    stage = build(BACKSWEEP)
    fluid = stage.fluid
    g, R = fluid.gamma, fluid.R
    vd = next(c for c in stage.components if isinstance(c, VanedDiffuser))
    A_th = vd.throat_area
    A_exit = 2.0 * math.pi * vd.r4 * vd.b * (1.0 - vd.blockage)

    print("=" * 78)
    print("EXPLORATORY -- HECC vaned choke anatomy (READ-ONLY, not pre-registered)")
    print("=" * 78)
    print(f"vaned diffuser geometric throat A_th = {A_th:.6f} m2  (NASA Appendix C)")
    print(f"vaned diffuser EXIT ANNULUS  A_exit  = {A_exit:.6f} m2  = 2*pi*r4*b*(1-blockage)")
    print(f"  A_exit / A_th = {A_exit / A_th:.3f}x   <-- continuity is bracketed on A_exit")
    print()

    # ---- pair campaign records with their measured rows -------------------------------
    recs = {}
    for line in open(RESULTS):
        r = json.loads(line)
        if r["source_file"] == VANED:
            recs[r["RDG"]] = r
    rows = {}
    for row in read_map_rows(ARCHIVE, _decoder()):
        if row["source_file"] == VANED:
            rows[row["RDG"]] = row
    print(f"vaned rows: {len(rows)} measured, {len(recs)} solved")
    statuses = defaultdict(int)
    for r in recs.values():
        statuses[r["status"]] += 1
    print(f"campaign status tally: {dict(statuses)}")
    print()

    # ---- group into speedlines --------------------------------------------------------
    lines = defaultdict(list)
    for rdg, rec in recs.items():
        row = rows[rdg]
        nc = round(float(row["NC"]))
        lines[nc].append((rec["mdot_kg_s"], rdg, rec, row))
    for v in lines.values():
        v.sort()

    print("-" * 78)
    print("PER-SPEEDLINE END POINTS AND DROOP  (TPR70, stage)")
    print("-" * 78)
    hdr = (
        f"{'NC%':>5} {'n':>3} {'mdot_hi':>8} {'status_hi':>10} "
        f"{'meas peak':>9} {'meas end':>8} {'meas droop':>10} "
        f"{'mod peak':>8} {'mod end':>8} {'mod droop':>9}"
    )
    print(hdr)
    summary = {}
    for nc in sorted(lines):
        pts = lines[nc]
        meas = [(m, float(row["TPR70"])) for m, _, _, row in pts]
        mod = [(m, model_tpr70(rec["model"])) for m, _, rec, _ in pts]
        mod = [(m, t) for m, t in mod if t is not None]
        m_hi, rdg_hi, rec_hi, row_hi = pts[-1]
        meas_peak = max(t for _, t in meas)
        meas_end = meas[-1][1]
        mod_peak = max(t for _, t in mod) if mod else float("nan")
        mod_end = mod[-1][1] if mod else float("nan")
        d_meas = (meas_end - meas_peak) / meas_peak * 100.0
        d_mod = (mod_end - mod_peak) / mod_peak * 100.0
        summary[nc] = (d_meas, d_mod)
        print(
            f"{nc:>5} {len(pts):>3} {m_hi:>8.3f} {rec_hi['status']:>10} "
            f"{meas_peak:>9.4f} {meas_end:>8.4f} {d_meas:>9.2f}% "
            f"{mod_peak:>8.4f} {mod_end:>8.4f} {d_mod:>8.2f}%"
        )
    print()
    print("droop = (TPR70 at highest-flow settled row - TPR70 peak on that line)/peak, %")
    print()

    # ---- throat numbers at the high-flow ends -----------------------------------------
    print("-" * 78)
    print("DIFFUSER-THROAT CHOKE-ONSET NUMBERS AT THE HIGHEST-FLOW ROWS OF EACH SPEEDLINE")
    print("-" * 78)
    print("x = choke_onset_scale*(choke_onset_threshold - A_th/A*_th); loss fires only if x>0")
    print(
        f"{'NC%':>5} {'mdot':>7} {'A*_th':>9} {'A_th/A*':>8} {'x':>8} "
        f"{'dh_ch':>9} {'Mth':>6} {'mdot_ch,th':>10} {'mdot/ch':>8}"
    )
    for nc in sorted(lines):
        m_hi, rdg_hi, rec_hi, row_hi = lines[nc][-1]
        model = rec_hi["model"]
        if not model:
            print(f"{nc:>5} {m_hi:>7.3f}   (not converged: {rec_hi['status']})")
            continue
        # diffuser inlet == the vaneless-space exit state (stage_states[0])
        st = model["stage_states"][0]
        P0, T0 = st["P0"], st["T0"]
        # solve was run in the corrected convention; mdot solved is the corrected flow
        mdot = float(row_hi["MDOTC"]) * LBM_TO_KG
        rho0 = P0 / (R * T0)
        a0 = fluid.speed_of_sound(T0)
        A_star = (mdot / (rho0 * a0)) * ((g + 1.0) / 2.0) ** ((g + 1.0) / (2.0 * (g - 1.0)))
        ratio = A_th / A_star
        x = vd.choke_onset_scale * (vd.choke_onset_threshold - ratio)
        V = st.get("V") or math.hypot(st.get("Vm", 0.0), st.get("Vt", 0.0))
        dh = 0.0 if x <= 0 else V * V * (vd.choke_k_low * x + x**vd.choke_high_power) / 2.0
        # 1-D throat Mach implied by the area ratio (subsonic branch of A/A*)
        Mth = throat_mach(1.0 / ratio if ratio > 0 else 0.0, g) if ratio >= 1.0 else float("nan")
        # 1-D sonic capacity of the GEOMETRIC throat at this stagnation state, Cd=1
        mdot_ch = (
            A_th
            * P0
            / math.sqrt(T0)
            * math.sqrt(g / R)
            * (2.0 / (g + 1.0)) ** ((g + 1.0) / (2.0 * (g - 1.0)))
        )
        print(
            f"{nc:>5} {m_hi:>7.3f} {A_star:>9.6f} {ratio:>8.3f} {x:>8.3f} "
            f"{dh:>9.1f} {Mth:>6.3f} {mdot_ch:>10.3f} {mdot / mdot_ch:>8.3f}"
        )
    print()
    print("-" * 78)
    print("WITHIN-SPEEDLINE TREND at 100% and 105% Nc (all settled rows, low->high flow)")
    print("-" * 78)
    for nc in (100, 105):
        print(f"  --- NC = {nc}% ---")
        print(
            f"    {'mdot':>7} {'A_th/A*':>8} {'x':>7} {'dh_ch':>8} {'dh_tot_vd':>10} "
            f"{'share':>6} {'TPR70_m':>8} {'TPR70_M':>8}"
        )
        for m, rdg, rec, row in lines[nc]:
            model = rec["model"]
            st = model["stage_states"][0]
            P0, T0 = st["P0"], st["T0"]
            mdot = float(row["MDOTC"]) * LBM_TO_KG
            rho0 = P0 / (R * T0)
            a0 = fluid.speed_of_sound(T0)
            A_star = (mdot / (rho0 * a0)) * ((g + 1.0) / 2.0) ** ((g + 1.0) / (2.0 * (g - 1.0)))
            ratio = A_th / A_star
            x = vd.choke_onset_scale * (vd.choke_onset_threshold - ratio)
            V = math.hypot(st["Vm"], st["Vt"])
            dh = 0.0 if x <= 0 else V * V * (vd.choke_k_low * x + x**vd.choke_high_power) / 2.0
            st4 = model["stage_states"][1] if len(model["stage_states"]) > 1 else st
            # diffuser total loss inferred from P0 drop across the vaned diffuser
            import math as _m

            dh_tot = -R * st4["T0"] * _m.log(max(st4["P0"] / st["P0"], 1e-9))
            share = dh / dh_tot * 100.0 if dh_tot > 0 else float("nan")
            print(
                f"    {m:>7.3f} {ratio:>8.3f} {x:>7.3f} {dh:>8.1f} {dh_tot:>10.1f} "
                f"{share:>5.1f}% {float(row['TPR70']):>8.4f} {model_tpr70(model):>8.4f}"
            )
    print()
    print("Mth = 1-D isentropic subsonic Mach at area ratio A_th/A*_th (nan if A_th < A*_th)")
    print("mdot_ch,th = Cd=1 sonic capacity of the geometric throat at the diffuser-inlet P0,T0")
    print("mdot/ch    = requested flow / that capacity; >1 means the real throat is past sonic")
    print()

    # ---- droop decomposition: impeller channel vs everything downstream ----------------
    print("-" * 78)
    print("DROOP DECOMPOSITION -- where along the machine is the missing droop?")
    print("-" * 78)
    print("TPR30 = impeller channel (r=9.108 in). TPR70/TPR30 = vaned diffuser + bend + EGV.")
    print(
        f"{'NC%':>5} | {'TPR30 meas':>10} {'TPR30 mod':>9} | "
        f"{'dwn meas':>9} {'dwn mod':>8}   (change first row -> last row, %)"
    )
    for nc in sorted(lines):
        pts = lines[nc]
        me = [float(row["TPR30"]) for _, _, _, row in pts]
        mo = [model_tpr30(rec["model"]) for _, _, rec, _ in pts]
        d_me = (me[-1] - max(me)) / max(me) * 100.0
        d_mo = (mo[-1] - max(mo)) / max(mo) * 100.0
        # downstream recovery ratio, first vs last settled row
        dm_f = float(pts[0][3]["TPR70"]) / float(pts[0][3]["TPR30"])
        dm_l = float(pts[-1][3]["TPR70"]) / float(pts[-1][3]["TPR30"])
        dM_f = model_tpr70(pts[0][2]["model"]) / model_tpr30(pts[0][2]["model"])
        dM_l = model_tpr70(pts[-1][2]["model"]) / model_tpr30(pts[-1][2]["model"])
        print(
            f"{nc:>5} | {d_me:>9.2f}% {d_mo:>8.2f}% | "
            f"{(dm_l - dm_f) / dm_f * 100.0:>8.2f}% {(dM_l - dM_f) / dM_f * 100.0:>7.2f}%"
        )
    print()

    # ---- model-only sweep past the last measured row -----------------------------------
    print("-" * 78)
    print("WHERE DOES THE MODEL'S OWN SPEEDLINE END?  (sweep PAST the last measured row)")
    print("-" * 78)
    print("Design-point inlet (P01,T01) and nominal clearance -- NOT the per-row rig BCs, so")
    print("these flows are indicative of the model's capacity, not a per-row restatement.")
    for nc, rpm_scale in ((100, 1.00), (105, 1.05)):
        m_end = lines[nc][-1][0]
        print(f"  --- NC = {nc}%  (measured settled rows end at mdot = {m_end:.3f} kg/s)")
        _sweep(stage, rpm_scale, m_end)
    print()


def _sweep(stage, rpm_scale: float, m_end: float) -> None:
    import warnings

    from hecc_stage import P01, RPM, T01

    from turbodesign.centrifugal import InletState
    from turbodesign.centrifugal.solver import Choked

    rpm = RPM * rpm_scale
    m, last, i = m_end, None, 0
    while m <= 8.0:
        i += 1
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                op = stage.solve(mdot=m, rpm=rpm, inlet=InletState(P0=P01, T0=T01))
            last = (m, op.stage_PR)
            if i % 5 == 1:
                print(f"      mdot={m:.3f}  TPR70={op.stage_PR:.4f}")
        except Choked as e:
            print(f"      CHOKED at mdot={m:.3f}: station='{e.station}'")
            print(f"        model capacity there = {e.mdot_choke:.3f} kg/s")
            break
        except Exception as e:  # noqa: BLE001 -- report, never swallow
            print(f"      {type(e).__name__} at mdot={m:.3f}: {str(e)[:80]}")
            break
        m = round(m + 0.01, 6)
    if last:
        print(
            f"      last converged mdot={last[0]:.3f}, TPR70={last[1]:.4f}  "
            f"-> model runs {(last[0] - m_end) / m_end * 100:.1f}% past the measured end"
        )


def throat_mach(a_star_over_a: float, g: float) -> float:
    """Subsonic M from A/A* via bisection (A/A* >= 1)."""
    ar = 1.0 / a_star_over_a if a_star_over_a > 0 else float("inf")
    if ar < 1.0:
        return float("nan")

    def f(M):
        return (1.0 / M) * ((2.0 / (g + 1.0)) * (1.0 + 0.5 * (g - 1.0) * M * M)) ** (
            (g + 1.0) / (2.0 * (g - 1.0))
        ) - ar

    lo, hi = 1e-6, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(lo) * f(mid) <= 0.0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


if __name__ == "__main__":
    main()
