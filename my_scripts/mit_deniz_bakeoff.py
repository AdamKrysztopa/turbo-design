"""M5 STEP 1(c) -- the MIT/Deniz component BAKE-OFF: D0 vs D-GAL vs D4 on Cp(alpha).

    uv run python my_scripts/mit_deniz_bakeoff.py --json my_scripts/outputs/mit_deniz_bakeoff.json

READ-ONLY / EXPLORATORY. Pre-registered + SIGNED: docs/plans/prereg/M5-mit_deniz.md.
Selects on the COMPONENT measurement (MIT Cp = f(inlet angle)), never a stage number
(model-bakeoff §2). NO coefficient is created, changed or fitted; `turbodesign/` is untouched --
this driver USES the frozen D0 (`VanedDiffuser`) and the pre-existing D-GAL candidate
(`VanedDiffuserGalvas`), so `git diff --stat turbodesign/` stays empty.

THE CANDIDATE TABLE, after opening every source (model-bakeoff §1 -- the table SHRANK):

  RUN (a closed form + published coefficients + a stated range + a test):
    D0    incumbent (frozen)         VanedDiffuser -- annulus recovery (AR = r4/r3 ~ 1.49)
    D-GAL Galvas 1973 NASA TN D-7487 VanedDiffuserGalvas -- Cp** on the CHANNEL area ratio
                                     AR=2.34 + throat Mach + derived throat blockage B5
    D4    MIT angle-collapse         the measured Cp(alpha) curve itself (Deniz 1997 Fig 4.4).
                                     CIRCULAR on MIT by construction -> a TRANSFER benchmark,
                                     not a MIT-metric winner (prereg §3). Kept in the driver
                                     (it is the measurement, not a physics model).
  BLOCKED-with-reason (reported, not dropped -- model-bakeoff §1):
    D1  Runstadler-Dean  primary paywalled; only secondhand redraws exist.
    D2  Aungier          held Aungier 1995 references the vaned-diffuser equations to the
                         un-held Aungier 1990; the recovery law is not printed to implementability.
    D3  Klausner         no primary held; the Dumitrescu 2025 review that traces it is not held.

THE METRIC (declared in advance, prereg §2): component Cp = (P_exit - P_in)/(P0_in - P_in),
diffuser-inlet frame, scored vs the MIT band at a COMMON reference inlet Mach (the highest at
which every RUN physics candidate converges across the full alpha range -- fair to all).

⚠️ Same honesty contract as the baseline: a non-converged point shows the actual solver
exception (Choked / GalvasRangeError), never a blank. Range guard: each candidate is scored only
inside its published validity axes; outside is an ERROR, not an extrapolation.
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

import mit_deniz_baseline as mdb  # noqa: E402
from turbodesign.centrifugal.diffusion_candidates import (  # noqa: E402
    VanedDiffuserGalvas,
    galvas_throat_blockage,
)
from turbodesign.centrifugal.galvas_tables import GalvasRangeError  # noqa: E402
from turbodesign.centrifugal.state import Choked  # noqa: E402

DEFAULT_JSON = REPO / "my_scripts" / "outputs" / "mit_deniz_bakeoff.json"

# MIT Galvas inputs -- GEOMETRY from Table 2.2 (mit_deniz_geometry.md), not fitted. The channel
# area ratio A6/A5 is the quantity D0's annulus model lacks; it is per-build (Table 2.2 "AR").
GALVAS_AR = {"straight_channel": 2.34, "discrete_passage": 4.29}
R2_IMPELLER_MIT = 0.184  # impeller exit radius r_i' -- where the vaneless endwall BL starts (B5)

MACH_SWEEP = mdb.MACH_SWEEP


# ---------------------------------------------------------------- the three candidate Cp(alpha)


def _cp_d0(vd0, alpha_deg, mach_in, fluid):
    """Frozen incumbent D0 -- annulus recovery. Returns (cp|None, status, error)."""
    inlet, mdot = mdb._inlet_state(vd0, alpha_deg, mach_in, fluid)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = vd0.solve(inlet, mdot, fluid)
    except Choked as e:
        return None, "choked", str(e)
    except Exception as e:  # noqa: BLE001
        return None, "error", f"{type(e).__name__}: {e}"
    return (out.P - inlet.P) / (inlet.P0 - inlet.P), "converged", None


def _cp_dgal(vd0, diffuser, alpha_deg, mach_in, fluid):
    """D-GAL Galvas -- channel Cp** on the build's own AR (Table 2.2) + throat Mach + derived B5.
    Same inlet as D0; per-build geometry (straight AR=2.34 r4=0.303; discrete AR=4.29 r4=0.281)."""
    inlet, mdot = mdb._inlet_state(vd0, alpha_deg, mach_in, fluid)
    try:
        b5 = galvas_throat_blockage(inlet, R2_IMPELLER_MIT, fluid)
    except Exception as e:  # noqa: BLE001
        return None, "error", f"B5 {type(e).__name__}: {e}", None
    geom = mdb.GEOMETRY[diffuser]
    gal = VanedDiffuserGalvas(
        r4=geom["r4"],
        b=geom["b"],
        throat_area=geom["throat_area"],
        throat_blockage=b5,
        area_ratio=GALVAS_AR[diffuser],
    )
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = gal.solve(inlet, mdot, fluid)
    except Choked as e:
        return None, "choked", str(e), b5
    except GalvasRangeError as e:
        return None, "out_of_range", str(e), b5
    except Exception as e:  # noqa: BLE001
        return None, "error", f"{type(e).__name__}: {e}", b5
    return (out.P - inlet.P) / (inlet.P0 - inlet.P), "converged", None, b5


def _cp_d4(alpha_deg, curve):
    """D4 MIT angle-collapse: the measured Cp(alpha) curve itself, linearly interpolated.
    CIRCULAR on MIT (it IS the training data) -- reported, judged on transfer, never a winner."""
    xs = [a for a, _ in curve]
    if alpha_deg <= xs[0]:
        return curve[0][1]
    if alpha_deg >= xs[-1]:
        return curve[-1][1]
    for (a0, c0), (a1, c1) in zip(curve, curve[1:]):
        if a0 <= alpha_deg <= a1:
            t = (alpha_deg - a0) / (a1 - a0)
            return c0 + t * (c1 - c0)
    return curve[-1][1]


# ------------------------------------------------------------------------ the bake-off


def _common_reference_mach(vd0, diffuser, curve_alphas, fluid) -> float:
    """Highest swept inlet Mach at which BOTH RUN physics candidates (D0, D-GAL) converge for
    every alpha -- a single fair reference for the comparison. Falls back to the lowest."""
    for mach in sorted(MACH_SWEEP, reverse=True):
        ok = True
        for a in curve_alphas:
            if _cp_d0(vd0, a, mach, fluid)[1] != "converged":
                ok = False
                break
            if _cp_dgal(vd0, diffuser, a, mach, fluid)[1] != "converged":
                ok = False
                break
        if ok:
            return mach
    return min(MACH_SWEEP)


def bakeoff(diffuser: str = "straight_channel", csv_path: Path = mdb.CSV_PATH) -> dict:
    fluid = mdb._fluid()
    vd0 = mdb.VanedDiffuser(**mdb.GEOMETRY[diffuser])
    rows = [
        r for r in mdb.load_rows(csv_path) if r["diffuser"] == diffuser and r["kind"] == "curve"
    ]
    curve = [(float(r["alpha_deg"]), float(r["Cp"])) for r in rows]
    alphas = [a for a, _ in curve]
    ref_mach = _common_reference_mach(vd0, diffuser, alphas, fluid)

    scored = []
    for r in rows:
        a, cp_meas, band = float(r["alpha_deg"]), float(r["Cp"]), float(r["Cp_band"])
        cp0, s0, e0 = _cp_d0(vd0, a, ref_mach, fluid)
        cpg, sg, eg, b5 = _cp_dgal(vd0, diffuser, a, ref_mach, fluid)
        cp4 = _cp_d4(a, curve)
        row = {"alpha_deg": a, "cp_meas": cp_meas, "cp_band": band}
        for cid, cp, st, er in (
            ("D0", cp0, s0, e0),
            ("D_GAL", cpg, sg, eg),
            ("D4", cp4, "converged", None),
        ):
            delta = (cp_meas - cp) if cp is not None else None
            row[cid] = {
                "cp_model": cp,
                "status": st,
                "error": er,
                "delta": delta,
                "k": (abs(delta) / band if (delta is not None and band) else None),
                "within_band": bool(delta is not None and band and abs(delta) <= band),
            }
        row["D_GAL"]["B5"] = b5
        scored.append(row)

    def _summ(cid):
        conv = [r[cid] for r in scored if r[cid]["status"] == "converged"]
        deltas = [c["delta"] for c in conv if c["delta"] is not None]
        return {
            "n_scored": len(conv),
            "n_curve_rows": len(scored),
            "n_within_band": sum(1 for c in conv if c["within_band"]),
            "mean_signed_residual": (sum(deltas) / len(deltas)) if deltas else None,
            "rms_residual": (math.sqrt(sum(d * d for d in deltas) / len(deltas)))
            if deltas
            else None,
            "n_out_of_range": sum(1 for r in scored if r[cid]["status"] == "out_of_range"),
            "n_choked": sum(1 for r in scored if r[cid]["status"] == "choked"),
        }

    summaries = {cid: _summ(cid) for cid in ("D0", "D_GAL", "D4")}

    # SELECTION among the RUN PHYSICS candidates (D0, D-GAL) on the MIT band. D4 is circular
    # (excluded from selection, kept as the transfer benchmark). Winner = lower RMS residual;
    # a candidate only "wins outright" if it also reaches the band (n_within_band > 0).
    physics = {"D0": summaries["D0"], "D_GAL": summaries["D_GAL"]}
    ranked = sorted(physics, key=lambda c: physics[c]["rms_residual"] or 9e9)
    winner = ranked[0]
    reaches_band = summaries[winner]["n_within_band"] > 0
    return {
        "machine": "mit_deniz",
        "diffuser": diffuser,
        "metric": "component Cp = f(inlet angle), diffuser-inlet frame",
        "reference_mach": ref_mach,
        "candidates_run": ["D0", "D_GAL", "D4"],
        "candidates_blocked": {
            "D1": "Runstadler-Dean primary paywalled; secondhand only",
            "D2": "Aungier 1995 (held) references the vaned-diffuser equations to un-held Aungier 1990",
            "D3": "Klausner primary + Dumitrescu review both un-held",
        },
        "rows": scored,
        "summaries": summaries,
        "selection": {
            "among": ["D0", "D_GAL"],
            "excluded_circular": ["D4"],
            "winner": winner,
            "reaches_band": reaches_band,
            "verdict": (
                f"{winner} wins on RMS residual ("
                f"{_fmt(summaries[winner]['rms_residual'])} vs "
                f"{_fmt(summaries[ranked[-1]]['rms_residual'])}), but "
                + (
                    "STILL FALSIFIED: 0 rows within band -- neither published physics model reaches "
                    "the MIT band; the residual is structural."
                    if not reaches_band
                    else "reaches the band."
                )
            ),
        },
    }


def _fmt(x) -> str:
    """RMS residual for the verdict string; a candidate with no converged rows reads 'n/a'."""
    return f"{x:.3f}" if x is not None else "n/a"


def _print(bo: dict) -> None:
    print(
        f"\nMIT/DENIZ COMPONENT BAKE-OFF  --  {bo['diffuser']}  (reference inlet Mach "
        f"{bo['reference_mach']:.2f})"
    )
    print(f"metric: {bo['metric']}\n")
    print(
        f"{'alpha':>6} {'meas':>6} {'band':>5} | {'D0':>7} {'D-GAL':>7} {'D4':>6} | "
        f"{'k:D0':>5} {'k:GAL':>6}"
    )
    for r in bo["rows"]:

        def cell(c):
            return f"{c['cp_model']:7.3f}" if c["cp_model"] is not None else f"{c['status'][:7]:>7}"

        k0 = f"{r['D0']['k']:5.1f}" if r["D0"]["k"] is not None else f"{'':>5}"
        kg = f"{r['D_GAL']['k']:6.1f}" if r["D_GAL"]["k"] is not None else f"{'':>6}"
        print(
            f"{r['alpha_deg']:6.1f} {r['cp_meas']:6.3f} {r['cp_band']:5.3f} | "
            f"{cell(r['D0'])} {cell(r['D_GAL'])} {r['D4']['cp_model']:6.3f} | {k0} {kg}"
        )
    print()
    for cid in ("D0", "D_GAL", "D4"):
        s = bo["summaries"][cid]
        mr = s["mean_signed_residual"]
        print(
            f"  {cid:6}: within band {s['n_within_band']}/{s['n_scored']}  "
            f"mean residual (meas-model) {(mr if mr is not None else 0):+.3f}  "
            f"RMS {_fmt(s['rms_residual'])}  out-of-range {s['n_out_of_range']}  "
            f"choked {s['n_choked']}"
        )
    print(f"\n  BLOCKED (need paper): {', '.join(bo['candidates_blocked'])}")
    print(f"  SELECTION: {bo['selection']['verdict']}")


def build(csv_path: Path = mdb.CSV_PATH) -> dict:
    return {
        "machine": "mit_deniz",
        "measurand": "component vaned-diffuser Cp = f(momentum-averaged inlet flow angle)",
        "diffusers": {d: bakeoff(d, csv_path) for d in ("straight_channel", "discrete_passage")},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", type=Path, default=DEFAULT_JSON)
    ap.add_argument("--csv", type=Path, default=mdb.CSV_PATH)
    args = ap.parse_args(argv)
    out = build(args.csv)
    for d in out["diffusers"].values():
        _print(d)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
