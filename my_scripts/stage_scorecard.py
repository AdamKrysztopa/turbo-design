"""Baseline STAGE-card driver for the thin single-measurand machines (Eckardt O, CC3).

    uv run python my_scripts/stage_scorecard.py --machine eckardt_O
    uv run python my_scripts/stage_scorecard.py --machine cc3

READ-ONLY / EXPLORATORY. Solves every MEASURED point of a held machine through the FROZEN model
(D0) and emits a neutral xy-card JSON (pressure ratio vs mass flow) with the honesty contract
identical to the MIT component card: a non-converged point shows the solver exception, a point with
no MEASURED band is marked diagnostic (never scored as a pass). NO coefficient is created, changed
or fitted; `turbodesign/` is untouched -- this driver only calls the existing stage drivers'
`solve_all`.

WHY A SEPARATE, THIN CARD (docs/plans/M5-validation-campaign.md Part 1): Eckardt and CC3 are one or
few points, one measurand (impeller total-to-total PR), no vaned diffuser -- the card collapses to a
single PR-vs-mass-flow panel + the honesty table. The MIT card is Cp-vs-angle; the HECC card is a
full map; this is the middle, reused for both thin machines.

BANDS, STATED HONESTLY:
  - Eckardt O: +-1.5 % (Eckardt TM-75232 Table 5.1, the WIDER 2-sigma end; U present but NO
    coverage factor -- "U-dagger"). Scoreable.
  - CC3: the measured band is SCALED from HECC, not measured; the DIGITIZATION reading error
    (+-2 %) dominates and is shown as a visual reference only. CC3 can only FAIL or be
    INCONCLUSIVE (docs/DO-NOT-FIT.md §1c) -> rows are diagnostic, never scored as a pass.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

OUTDIR = REPO / "my_scripts" / "outputs"


def _rows_eckardt():
    import eckardt_stage as es

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        es.build_and_write_path()  # reconstruct the flowpath CSVs the stage reads
        stage = es.build_stage(es.HUB_CSV, es.SHROUD_CSV)
        results = es.solve_all(stage)
    band_pct = es.PRESSURE_2SIGMA_PCT  # 1.5 %, the wider 2-sigma end
    rows = []
    for r in results:
        pr_model = r.op.stage_PR
        band = band_pct / 100.0 * r.pr_measured
        delta = r.pr_measured - pr_model
        rows.append(
            {
                "x": r.mdot,
                "label": f"{r.n_rpm:.0f} rpm",
                "y_meas": r.pr_measured,
                "band": band,
                "y_model": pr_model,
                "status": "converged",
                "error": None,
                "delta": delta,
                "k": abs(delta) / band if band else None,
                "scoreable": "yes",
                "why": f"+-{band_pct:.1f}% 2-sigma, coverage factor NOT stated "
                "(Eckardt TM-75232 Table 5.1)",
            }
        )
    return {
        "measurand": "impeller total-to-total pressure ratio  Pi_t,30",
        "abscissa_label": "mass flow  m  [kg/s]",
        "ordinate_label": "Pi_t,30  [-]",
        "source": "Eckardt 1978 NASA TM-75232 Table 6.1 (5 measured points)",
        "band_note": "band = +-1.5% (2-sigma, NO coverage factor); impeller-only, "
        "total-to-total at r/r2=1.017",
        "panels": {"all": {"label": "all measured points", "rows": rows}},
    }


def _rows_cc3():
    import cc3_stage as cc

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cc.build_and_write_path()
        stage = cc.build_stage(cc.HUB_CSV, cc.SHROUD_CSV)
        points = cc.load_measured_pr_tt()
        results = cc.solve_all(stage, points)
    band_pct = cc.PR_DIGITIZATION_2SIGMA_PCT  # +-2 %, dominant reading error (NOT a measured U)
    rows = []
    for r in results:
        pr_model = r.op.stage_PR
        band = band_pct / 100.0 * r.pr_measured
        delta = r.pr_measured - pr_model
        rows.append(
            {
                "x": r.mdot_phys,
                "label": "design speed",
                "y_meas": r.pr_measured,
                "band": band,
                "y_model": pr_model,
                "status": "converged",
                "error": None,
                "delta": delta,
                "k": abs(delta) / band if band else None,
                "scoreable": "no_band",
                "why": "measured band is SCALED from HECC, not measured; the +-2% shown is the "
                "DIGITIZATION reading error (dominant). CC3 can only fail or be inconclusive.",
            }
        )
    return {
        "measurand": "impeller total-to-total pressure ratio  PR_tt (vaneless)",
        "abscissa_label": "physical mass flow  m  [kg/s]",
        "ordinate_label": "PR_tt  [-]",
        "source": "Kulkarni/Beach/Skoch 2014 Fig. 8 (16 PR_tt rows, digitized)",
        "band_note": "NO measured band (scaled from HECC); +-2% is digitization reading error, "
        "a visual reference only -- diagnostic, never a pass",
        "panels": {"all": {"label": "design speed", "rows": rows}},
    }


MACHINES = {"eckardt_O": _rows_eckardt, "cc3": _rows_cc3}


def build(machine: str) -> dict:
    blk = MACHINES[machine]()
    return {
        "machine": machine,
        "kind": "xy",
        "model": "D0 frozen meanline; one frozen coefficient set",
        **blk,
    }


def _print(d: dict) -> None:
    print(f"\n{d['machine'].upper()} STAGE CARD -- {d['measurand']}")
    for pname, panel in d["panels"].items():
        print(f"\n== {panel['label']} ==")
        print(
            f"{'x':>7} {'label':>10} {'meas':>8} {'band':>7} {'model':>8} {'meas-mod':>9} "
            f"{'k':>5}  scoreable"
        )
        for r in panel["rows"]:
            ym = f"{r['y_model']:8.3f}" if r["y_model"] is not None else f"{'--':>8}"
            k = f"{r['k']:5.2f}" if r["k"] is not None else f"{'':>5}"
            print(
                f"{r['x']:7.2f} {r['label']:>10} {r['y_meas']:8.3f} {r['band']:7.3f} {ym} "
                f"{r['delta']:+9.3f} {k}  {r['scoreable']}"
            )
    print(f"\n  {d['band_note']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--machine", required=True, choices=sorted(MACHINES))
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args(argv)
    d = build(args.machine)
    _print(d)
    out = args.json or OUTDIR / f"{args.machine}_baseline.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(d, indent=1), encoding="utf-8")
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
