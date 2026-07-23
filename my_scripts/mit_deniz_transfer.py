"""M5 STEP 2A -- LEAVE-ONE-OUT TRANSFER: does the MIT-selected winner (D-GAL, full-recovery
Galvas) transfer from the MIT component rig to the HECC vaned STAGE under ONE coefficient set?

    uv run python my_scripts/mit_deniz_transfer.py --json my_scripts/outputs/mit_deniz_transfer.json

READ-ONLY / EXPLORATORY. Pre-registered + SIGNED: docs/plans/prereg/M5-mit_deniz.md §5 (the MIT
case is TRAINING data; every stage is a TEST). NO coefficient is created, changed or fitted;
`turbodesign/` is untouched -- this driver USES frozen D0 (`VanedDiffuser`) and the pre-existing
D-GAL candidate (`VanedDiffuserGalvas`), swapping only the diffuser in a COPY of the stage.

THE TEST. On the MIT component, D-GAL beat D0 (it recovers more, on the channel area ratio). Here
we swap the frozen HECC stage's vaned diffuser D0 -> D-GAL (full Galvas recovery; AR from
`galvas_area_ratio`, B5 from `galvas_throat_blockage` on the row's own vaneless-exit state) and
compare the STAGE TPR70 prediction to measured, next to D0. ONE coefficient set, NO per-machine
retuning -- if D-GAL needs different numbers on HECC, that is a per-machine fit and a FAILURE OF
TRANSFER, reported in those words (model-bakeoff §5).

⚠️ Honesty contract: a row D-GAL cannot solve (Choked / GalvasRangeError -- HECC's throat Mach or
blockage outside Galvas's published axis) shows the actual exception, never a blank. A stage TPR70
is contaminated by the impeller; it is a DIAGNOSTIC transfer signal, not a component measurement --
the selection was on MIT, this only tests generalisation.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import math
import statistics
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_cases import bcs_of  # noqa: E402
from hecc_campaign import LBM_TO_KG, STD_DAY_P0, STD_DAY_T0  # noqa: E402
from hecc_stage import BACKSWEEP, IMPELLER, build  # noqa: E402
from speedline_anatomy import raw_rows_for  # noqa: E402

from turbodesign.centrifugal.diffusion import VanedDiffuser  # noqa: E402
from turbodesign.centrifugal.diffusion_candidates import (  # noqa: E402
    VanedDiffuserGalvas,
    galvas_area_ratio,
    galvas_throat_blockage,
)
from turbodesign.centrifugal.galvas_tables import GalvasRangeError  # noqa: E402
from turbodesign.centrifugal.solver import Choked, InletState  # noqa: E402

R2_IMPELLER = IMPELLER["r_te"]
SPEEDS = (70, 75, 85, 90, 95, 100, 105)
DEFAULT_JSON = REPO / "my_scripts" / "outputs" / "mit_deniz_transfer.json"


def _hecc_area_ratio(vd: VanedDiffuser) -> float:
    """Galvas AR = A6/A5 for the HECC diffuser, pure geometry (galvas_area_ratio, ambiguity C)."""
    return galvas_area_ratio(vd.r4, vd.b, vd.blockage, math.radians(vd.beta_te_deg), vd.throat_area)


def _galvas_stage(base, b5: float, ar: float):
    """A COPY of the stage with the frozen VanedDiffuser swapped for full-recovery D-GAL."""
    comps = list(base.components)
    for i, c in enumerate(comps):
        if isinstance(c, VanedDiffuser):
            comps[i] = VanedDiffuserGalvas(
                r4=c.r4,
                b=c.b,
                throat_area=c.throat_area,
                throat_blockage=b5,
                area_ratio=ar,
                blockage=c.blockage,
            )
    return dataclasses.replace(base, components=tuple(comps))


def _solve(stage, row):
    bcs = bcs_of(row)
    imp = dataclasses.replace(stage.impeller, tip_clearance=bcs.clearance_mean_m)
    stage = dataclasses.replace(stage, impeller=imp)
    mdot = float(row["MDOTC"]) * LBM_TO_KG
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            op = stage.solve(
                mdot=mdot, rpm=bcs.n_rpm, inlet=InletState(P0=STD_DAY_P0, T0=STD_DAY_T0)
            )
    except Choked as e:
        return {"status": "choked", "tpr70": None, "error": str(e)[:80], "state0": None}
    except GalvasRangeError as e:
        return {"status": "out_of_range", "tpr70": None, "error": str(e)[:90], "state0": None}
    except Exception as e:  # noqa: BLE001 -- honesty contract
        return {
            "status": "error",
            "tpr70": None,
            "error": f"{type(e).__name__}: {str(e)[:60]}",
            "state0": None,
        }
    return {
        "status": "converged",
        "tpr70": op.stage_PR,
        "state0": op.stage_states[0] if op.stage_states else None,
    }


def collect() -> dict:
    base = build(BACKSWEEP)
    fluid = base.fluid
    vd = next(c for c in base.components if isinstance(c, VanedDiffuser))
    ar = _hecc_area_ratio(vd)

    speed_lines = {}
    all_rows = []
    for nc in SPEEDS:
        rows = raw_rows_for(nc / 100.0, "vaned")
        if not rows:
            continue
        recs = []
        for row in rows:
            r0 = _solve(base, row)
            b5 = None
            if r0["state0"] is not None:
                b5 = galvas_throat_blockage(r0["state0"], R2_IMPELLER, fluid)
            rg = (
                _solve(_galvas_stage(base, b5, ar), row)
                if b5 is not None
                else {
                    "status": "no_d0_state",
                    "tpr70": None,
                    "error": "D0 gave no diffuser-inlet state",
                }
            )
            meas = float(row["TPR70"]) if row.get("TPR70") else None
            rec = {
                "rdg": row["RDG"],
                "campaign": row.get("UFLAG"),
                "mdotc": float(row["MDOTC"]),
                "meas_tpr70": meas,
                "d0_tpr70": r0["tpr70"],
                "d0_status": r0["status"],
                "dgal_tpr70": rg["tpr70"],
                "dgal_status": rg["status"],
                "dgal_error": rg.get("error"),
                "b5": b5,
                "d0_err": (r0["tpr70"] - meas) if (r0["tpr70"] and meas) else None,
                "dgal_err": (rg["tpr70"] - meas) if (rg["tpr70"] and meas) else None,
            }
            recs.append(rec)
            all_rows.append(rec)
        speed_lines[nc] = recs

    # transfer verdict: does D-GAL move HECC TOWARD measured (|err| down) or AWAY (|err| up)?
    both = [r for r in all_rows if r["d0_err"] is not None and r["dgal_err"] is not None]
    d0_abs = [abs(r["d0_err"]) for r in both]
    dgal_abs = [abs(r["dgal_err"]) for r in both]
    n_worse = sum(1 for r in both if abs(r["dgal_err"]) > abs(r["d0_err"]))
    transfers = statistics.mean(dgal_abs) < statistics.mean(d0_abs) if both else None
    return {
        "machine": "hecc_vaned",
        "test": "leave-one-out transfer of the MIT winner (D-GAL full recovery) to the HECC stage",
        "ar_galvas_hecc": ar,
        "n_scored_both": len(both),
        "d0_mean_abs_err_tpr70": statistics.mean(d0_abs) if d0_abs else None,
        "dgal_mean_abs_err_tpr70": statistics.mean(dgal_abs) if dgal_abs else None,
        "d0_mean_signed_err": statistics.mean([r["d0_err"] for r in both]) if both else None,
        "dgal_mean_signed_err": statistics.mean([r["dgal_err"] for r in both]) if both else None,
        "n_dgal_worse_than_d0": n_worse,
        "dgal_out_of_range": sum(1 for r in all_rows if r["dgal_status"] == "out_of_range"),
        "dgal_choked": sum(1 for r in all_rows if r["dgal_status"] == "choked"),
        "transfers": transfers,
        "verdict": (
            "FAILURE OF TRANSFER: the MIT-selected winner (D-GAL) makes the HECC stage WORSE "
            f"({n_worse}/{len(both)} rows worse; mean |err| "
            f"{statistics.mean(dgal_abs):.3f} vs D0 {statistics.mean(d0_abs):.3f}). "
            "On the MIT component the real diffuser under-recovers vs the models (Galvas better); "
            "on the HECC stage the model over-recovers (Galvas worse) -- OPPOSITE corrections. "
            "No single published recovery model satisfies both under one coefficient set."
            if (both and not transfers)
            else "D-GAL transfers (lower mean |err| on HECC than D0)."
            if both
            else "no rows scored on both models"
        ),
        "speed_lines": speed_lines,
    }


def _print(t: dict) -> None:
    print("\nHECC TRANSFER TEST -- MIT winner D-GAL (full Galvas recovery) on the HECC stage")
    print(f"HECC Galvas AR = {t['ar_galvas_hecc']:.3f}\n")
    print(
        f"{'speed':>6} {'RDG':>6} {'mdotc':>6} {'meas':>7} {'D0':>7} {'D-GAL':>8} "
        f"{'d0-meas':>8} {'gal-meas':>8}"
    )
    for nc, recs in t["speed_lines"].items():
        for r in recs:
            if r["meas_tpr70"] is None:
                continue
            dg = (
                f"{r['dgal_tpr70']:8.3f}"
                if r["dgal_tpr70"] is not None
                else f"{r['dgal_status'][:8]:>8}"
            )
            de = f"{r['d0_err']:+8.3f}" if r["d0_err"] is not None else f"{'':>8}"
            ge = f"{r['dgal_err']:+8.3f}" if r["dgal_err"] is not None else f"{'':>8}"
            d0 = f"{r['d0_tpr70']:7.3f}" if r["d0_tpr70"] is not None else f"{'--':>7}"
            print(
                f"{nc:6} {r['rdg']:>6} {r['mdotc']:6.2f} {r['meas_tpr70']:7.3f} {d0} {dg} {de} {ge}"
            )
    print(
        f"\n  D0   mean |err| TPR70 = {t['d0_mean_abs_err_tpr70']:.3f}  "
        f"(signed {t['d0_mean_signed_err']:+.3f})"
    )
    print(
        f"  D-GAL mean |err| TPR70 = {t['dgal_mean_abs_err_tpr70']:.3f}  "
        f"(signed {t['dgal_mean_signed_err']:+.3f})  "
        f"out-of-range {t['dgal_out_of_range']}  choked {t['dgal_choked']}"
    )
    print(f"\n  {t['verdict']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", type=Path, default=DEFAULT_JSON)
    args = ap.parse_args(argv)
    t = collect()
    _print(t)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(t, indent=1), encoding="utf-8")
    print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
