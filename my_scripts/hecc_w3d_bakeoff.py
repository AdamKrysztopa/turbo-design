"""W3d — the vaned-diffuser THROAT-BLOCKAGE bake-off DRIVER (D0 vs D-GAL).

    uv run python my_scripts/hecc_w3d_bakeoff.py

READ-ONLY / EXPLORATORY. Pre-registered in docs/plans/30-w3d-throat-blockage-
bakeoff.md. ``turbodesign/`` is NOT touched; D0 (VanedDiffuser) stays byte-identical and the
candidate D-GAL (VanedDiffuserGalvasChoke) is a SEPARATE object, swapped into a copy of the
stage here -- never adopted into the frozen build.

It solves EVERY vaned DFLAG=1 settled row through BOTH the control (D0) and the Galvas-throat-
blockage candidate (D-GAL), and reports, per speedline:
  - TPR70 droop (peak -> highest-flow end) for measured / D0 / D-GAL, scored TWO ways
    (prereg §3): (a) raw DFLAG=1 rows; (b) steady RE-SEGMENTED by campaign (UFLAG);
  - Galvas's derived throat blockage B5 at the top rows (is it in the published 0.02-0.12 axis?);
  - the diffuser-exit static-recovery Cp: measured vs D0 vs D-GAL at the 70% settled rows.

It also emits the TPR70 plot (measured vs D0 vs D-GAL) under
docs/new-nasa-data/findings/figures/ and a JSON summary to my_scripts/outputs/.
"""

from __future__ import annotations

import dataclasses
import json
import statistics
import sys
import warnings
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "my_scripts"))

import diffuser_cp as dcp  # noqa: E402
from hecc_cases import bcs_of  # noqa: E402
from hecc_campaign import LBM_TO_KG, STD_DAY_P0, STD_DAY_T0  # noqa: E402
from hecc_stage import BACKSWEEP, IMPELLER, build  # noqa: E402
from speedline_anatomy import raw_rows_for  # noqa: E402

from turbodesign.centrifugal.diffusion import VanedDiffuser  # noqa: E402
from turbodesign.centrifugal.diffusion_candidates import (  # noqa: E402
    VanedDiffuserGalvasChoke,
    galvas_throat_blockage,
)
from turbodesign.centrifugal.solver import Choked, InletState  # noqa: E402

R2_IMPELLER = IMPELLER["r_te"]  # impeller exit radius, where the endwall BL starts (B5)
SPEEDS = (70, 75, 85, 90, 95, 100, 105)
OUT = REPO / "my_scripts" / "outputs"
FIGDIR = REPO / "docs" / "new-nasa-data" / "findings" / "figures"


def dgal_stage(base):
    """A copy of ``base`` with the VanedDiffuser swapped for D-GAL (same geometry, + r2)."""
    comps = list(base.components)
    for i, c in enumerate(comps):
        if isinstance(c, VanedDiffuser):
            fields = {f.name: getattr(c, f.name) for f in dataclasses.fields(c) if f.name != "name"}
            comps[i] = VanedDiffuserGalvasChoke(**fields, r2=R2_IMPELLER)
    return dataclasses.replace(base, components=tuple(comps))


def _solve_row(stage, row):
    """Solve one row under the corrected convention (per-row clearance + speed)."""
    bcs = bcs_of(row)
    impeller = dataclasses.replace(stage.impeller, tip_clearance=bcs.clearance_mean_m)
    stage = dataclasses.replace(stage, impeller=impeller)
    mdot = float(row["MDOTC"]) * LBM_TO_KG
    inlet = InletState(P0=STD_DAY_P0, T0=STD_DAY_T0)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            op = stage.solve(mdot=mdot, rpm=bcs.n_rpm, inlet=inlet)
    except Choked as e:
        return {"status": "choked", "tpr70": None, "mdot_choke": e.mdot_choke, "station": e.station}
    except Exception as e:  # noqa: BLE001 -- report, never swallow
        return {"status": "error", "tpr70": None, "error": f"{type(e).__name__}: {str(e)[:70]}"}
    return {
        "status": "converged",
        "tpr70": op.stage_PR,
        "state0": op.stage_states[0],  # vaned-diffuser inlet == vaneless exit (Galvas station 4)
        "te": op.stage_states[1] if len(op.stage_states) > 1 else None,
    }


def _droop(mdots, tpr):
    """(peak, end, droop%) over the rows where tpr is not None, sorted by flow already."""
    pairs = [(m, t) for m, t in zip(mdots, tpr) if t is not None]
    if len(pairs) < 2:
        return None
    peak = max(t for _, t in pairs)
    end = pairs[-1][1]
    return {"peak": peak, "end": end, "droop_pct": (end - peak) / peak * 100.0}


def collect():
    base = build(BACKSWEEP)
    fluid = base.fluid
    dg = dgal_stage(base)
    result = {"speeds": {}, "r2_impeller": R2_IMPELLER}
    for nc in SPEEDS:
        rows = raw_rows_for(nc / 100.0, "vaned")
        if not rows:
            continue
        recs = []
        for row in rows:
            r0 = _solve_row(base, row)
            rg = _solve_row(dg, row)
            b5 = None
            st = r0.get("state0") or rg.get("state0")
            if st is not None:
                b5 = galvas_throat_blockage(st, R2_IMPELLER, fluid)
            recs.append(
                {
                    "rdg": row["RDG"],
                    "campaign": row["UFLAG"],
                    "mdot": float(row["MDOTC"]) * LBM_TO_KG,
                    "meas_tpr70": float(row["TPR70"]),
                    "d0_tpr70": r0["tpr70"],
                    "d0_status": r0["status"],
                    "dgal_tpr70": rg["tpr70"],
                    "dgal_status": rg["status"],
                    "b5": b5,
                }
            )
        mdots = [r["mdot"] for r in recs]
        raw = {
            "meas": _droop(mdots, [r["meas_tpr70"] for r in recs]),
            "d0": _droop(mdots, [r["d0_tpr70"] for r in recs]),
            "dgal": _droop(mdots, [r["dgal_tpr70"] for r in recs]),
        }
        # Steady RE-SEGMENTED by campaign (UFLAG): the vaned map is two campaigns 18 months
        # apart, so "the last reading at this speed" can silently be the 2014 rebuild. Segment
        # per continuous test session and score droop WITHIN each (rule 7b / prereg §3).
        by_camp = defaultdict(list)
        for r in recs:
            by_camp[r["campaign"]].append(r)
        seg = {}
        for camp, rs in by_camp.items():
            rs = sorted(rs, key=lambda x: x["mdot"])
            ms = [r["mdot"] for r in rs]
            seg[camp] = {
                "n": len(rs),
                "meas": _droop(ms, [r["meas_tpr70"] for r in rs]),
                "d0": _droop(ms, [r["d0_tpr70"] for r in rs]),
                "dgal": _droop(ms, [r["dgal_tpr70"] for r in rs]),
            }
        result["speeds"][nc] = {"rows": recs, "raw": raw, "segmented": seg}
    return result


def component_cp_70():
    """Diffuser-exit Cp at the 70% settled rows: measured vs D0 vs D-GAL.

    Measured = median of taps within 2% of r4 (diffuser_cp §B). D0 model = diffuser_cp's own
    LE->TE plane Cp. D-GAL model = the same plane recomputed on the D-GAL solve.
    """
    base = build(BACKSWEEP)
    dg = dgal_stage(base)
    rows = dcp.cp_profile(0.70, "vaned")  # measured + D0 model, per settled row
    # Map RDG -> raw archive row so D-GAL can be re-solved on the identical BCs.
    raw_by_rdg = {r["RDG"]: r for r in raw_rows_for(0.70, "vaned")}
    out = []
    for r in rows:
        te = [t for t in r.taps if t.r_m >= dcp.R4_M * 0.98]
        if not te or not r.model:
            continue
        cp_meas = statistics.median(t.cp_measured for t in te)
        cp_d0 = r.model[1].cp_model
        # D-GAL: recompute the model TE Cp = (P_te - P_le)/(P0_le - P_le) on the D-GAL solve.
        cp_dgal = None
        arow = raw_by_rdg.get(r.rdg)
        if arow is not None:
            rg = _solve_row(dg, arow)
            if rg["status"] == "converged" and rg["te"] is not None:
                le, tte = rg["state0"], rg["te"]
                dyn = le.P0 - le.P
                cp_dgal = (tte.P - le.P) / dyn if dyn else None
        out.append(
            {
                "rdg": r.rdg,
                "campaign": r.campaign,
                "phi": r.phi,
                "cp_meas": cp_meas,
                "cp_d0": cp_d0,
                "cp_dgal": cp_dgal,
            }
        )
    return out


def make_plot(data):
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib missing -- skipping plot)")
        return None
    FIGDIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9.5, 6.5))
    cmap = plt.get_cmap("viridis")
    # keys may be ints (in-memory) or strings (loaded from JSON) -- order NUMERICALLY.
    speeds = sorted(data["speeds"], key=lambda s: int(s))
    # ONE colour per speedline (Nc); EVERY speedline the SAME style (uniform ms/lw).
    for i, nc in enumerate(speeds):
        col = cmap(i / max(len(speeds) - 1, 1))
        recs = sorted(data["speeds"][nc]["rows"], key=lambda r: r["mdot"])
        m = [r["mdot"] for r in recs]
        first = i == 0
        # TEST (measured): MARKERS ONLY -- never connect the near-choke scatter (it
        # is real, same-flow readings, and a line through it draws ugly vertical merges).
        ax.plot(
            m,
            [r["meas_tpr70"] for r in recs],
            "o",
            color=col,
            ms=4,
            linestyle="none",
            zorder=4,
            label="test (measured)" if first else None,
        )
        d0 = [(mm, r["d0_tpr70"]) for mm, r in zip(m, recs) if r["d0_tpr70"] is not None]
        dg = [(mm, r["dgal_tpr70"]) for mm, r in zip(m, recs) if r["dgal_tpr70"] is not None]
        # BASE (D0): dashed, per-speedline colour, uniform width.
        if d0:
            ax.plot(
                *zip(*d0),
                "--",
                color=col,
                lw=1.5,
                zorder=3,
                label="base (D0)" if first else None,
            )
        # EXPERIMENT (study): dotted RED on EVERY speedline, uniform width.
        if dg:
            ax.plot(
                *zip(*dg),
                ":",
                color="crimson",
                lw=1.5,
                zorder=5,
                label="experiment (D-GAL)" if first else None,
            )
    ax.set_xlabel("corrected mass flow, kg/s")
    ax.set_ylabel(r"stage $TPR_{70}$")
    ax.set_title(
        "HECC vaned map — $TPR_{70}$: test (o), base D0 (--), experiment D-GAL (:)\n"
        "one colour per speedline (Nc); all speedlines same style. No coefficient tuned.",
        fontsize=10,
    )
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    path = FIGDIR / "w3d_tpr70_d0_vs_dgal.png"
    fig.savefig(path, dpi=150)
    print(f"wrote {path.relative_to(REPO)}")
    return path


def _fmt_droop(d):
    if d is None:
        return "   n/a  "
    return f"{d['droop_pct']:+6.1f}%"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = collect()

    print("=" * 92)
    print("W3d THROAT-BLOCKAGE BAKE-OFF  —  D0 (control) vs D-GAL (Galvas throat blockage)")
    print("=" * 92)
    print(f"r2 (impeller exit, B5 path start) = {R2_IMPELLER:.5f} m")
    print()

    print("-- (A) TPR70 DROOP, RAW DFLAG=1 rows  (peak -> highest-flow end) --")
    print(f"{'NC%':>5} {'nrows':>5} {'meas droop':>11} {'D0 droop':>10} {'D-GAL droop':>12}")
    for nc in sorted(data["speeds"]):
        s = data["speeds"][nc]
        print(
            f"{nc:>5} {len(s['rows']):>5} {_fmt_droop(s['raw']['meas']):>11} "
            f"{_fmt_droop(s['raw']['d0']):>10} {_fmt_droop(s['raw']['dgal']):>12}"
        )
    print()

    print("-- (B) TPR70 DROOP, STEADY RE-SEGMENTED by campaign (UFLAG) --")
    print(
        f"{'NC%':>5} {'UFLAG':>6} {'n':>3} {'meas droop':>11} {'D0 droop':>10} {'D-GAL droop':>12}"
    )
    for nc in sorted(data["speeds"]):
        for camp, seg in sorted(data["speeds"][nc]["segmented"].items()):
            print(
                f"{nc:>5} {camp:>6} {seg['n']:>3} {_fmt_droop(seg['meas']):>11} "
                f"{_fmt_droop(seg['d0']):>10} {_fmt_droop(seg['dgal']):>12}"
            )
    print()

    print("-- (C) Galvas throat blockage B5 at the TOP (highest-flow) row of each speedline --")
    print("   Galvas's published BARR axis is 0.02-0.12.")
    print(f"{'NC%':>5} {'top mdot':>9} {'B5':>8} {'in 0.02-0.12?':>14}")
    b5_all = []
    for nc in sorted(data["speeds"]):
        recs = data["speeds"][nc]["rows"]
        top = recs[-1]
        b5 = top["b5"]
        if b5 is not None:
            b5_all.append(b5)
            inrange = "yes" if 0.02 <= b5 <= 0.12 else ("<0.02" if b5 < 0.02 else ">0.12")
            print(f"{nc:>5} {top['mdot']:>9.3f} {b5:>8.4f} {inrange:>14}")
        else:
            print(f"{nc:>5} {top['mdot']:>9.3f}    (no converged state)")
    if b5_all:
        print(f"   B5 range across top rows: {min(b5_all):.4f} .. {max(b5_all):.4f}")
    print()

    print("-- (D) DIFFUSER-EXIT Cp at 70% settled rows: measured vs D0 vs D-GAL --")
    cp = component_cp_70()
    print(f"{'RDG':>6} {'UFLAG':>6} {'phi':>6} {'Cp meas':>9} {'Cp D0':>8} {'Cp D-GAL':>9}")
    for r in cp:
        dgal_s = f"{r['cp_dgal']:9.4f}" if r["cp_dgal"] is not None else "   choked"
        print(
            f"{r['rdg']:>6} {r['campaign']:>6} {r['phi']:6.3f} {r['cp_meas']:9.4f} "
            f"{r['cp_d0']:8.4f} {dgal_s}"
        )
    print()

    make_plot(data)

    # JSON summary (states dropped -- not JSON-safe and not needed downstream).
    slim = {"r2_impeller": R2_IMPELLER, "speeds": {}}
    for nc, s in data["speeds"].items():
        slim["speeds"][str(nc)] = {
            "raw": s["raw"],
            "segmented": s["segmented"],
            "rows": [{k: v for k, v in r.items() if k != "state0"} for r in s["rows"]],
        }
    slim["component_cp_70"] = cp
    (OUT / "w3d_bakeoff.json").write_text(json.dumps(slim, indent=2, default=str))
    print(f"wrote {(OUT / 'w3d_bakeoff.json').relative_to(REPO)}")


if __name__ == "__main__":
    main()
