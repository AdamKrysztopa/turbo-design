"""Residual map: model minus measured across the whole HECC archive, per speedline.

Replaces the obsolete ``choke_map.py``. That tool measured a "model chokes below the rig"
gap that turned out to be an instrument artefact -- the campaign was feeding the CORRECTED
flow at the rig-actual inlet (see ``docs/new-nasa-data/plans/_executed/03-prereg-r13.md`` E-R13e). Under the
fixed convention every case converges, so there is no choke line to draw. What the corrected
map DOES enable is the real diagnostic: the signed pressure-ratio residual, model vs measured,
across all 574 rows. That is what this reports.

Channels (both dimensionless pressure ratios, the honest validation channels -- efficiency is
excluded, prereg rule 4):
    TPR30 = P0(station 3, vaneless-space exit) / P0(inlet)   -- {impeller + vaneless}, every build
    TPR70 = stage total-pressure ratio                        -- full stage, VANED build only

Residual convention matches the scorecard: ``delta = (measured - model) / measured`` (percent).
Negative = model over-predicts pressure ratio (the standing direction). NOTHING is tuned here;
this only reads solve results and the archive, and groups them.

    uv run python my_scripts/residual_map.py            # printed table
    uv run python my_scripts/residual_map.py --csv out  # + machine-readable CSV for figures
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics as st
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_cases import read_map_rows  # noqa: E402
from hecc_decoder import load_decoder  # noqa: E402

RESULTS = REPO / "my_scripts" / "outputs" / "results.jsonl"
ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"
_DECODER_PATH = REPO / "data" / "hecc" / "archive_decoder.json"

_SPEED_GAP_RPM = 400.0  # cluster ~100 rpm set-point scatter into one nominal speedline
_CLEARANCE_TOL_M = 1e-5


def _config(source_file: str) -> str:
    return (
        source_file.replace("HECC", "")
        .replace("Data", "")
        .replace("_12MilExitClearance", "")
        .replace(".csv", "")
    )


def _cluster(values: list[float], gap: float) -> list[float]:
    out: list[float] = []
    cluster: list[float] = []
    for v in sorted(values):
        if cluster and v - cluster[-1] > gap:
            out.append(sum(cluster) / len(cluster))
            cluster = []
        cluster.append(v)
    if cluster:
        out.append(sum(cluster) / len(cluster))
    return out


def _model_tpr30(model: dict) -> float | None:
    """Model P0 ratio at station 3 (VanelessSpace exit) -- {impeller + vaneless}. Every build."""
    try:
        return model["stage_states"][0]["P0"] / model["stations"]["impeller_le"]["P0"]
    except (KeyError, IndexError, TypeError, ZeroDivisionError):
        return None


def _measured(archive: Path) -> dict:
    """(source_file, RDG) -> {'TPR30': float|None, 'TPR70': float|None} from the archive."""
    decoder = load_decoder(_DECODER_PATH)
    out = {}

    def _f(row, key):
        v = row.get(key, "")
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    for row in read_map_rows(archive, decoder):
        out[(row["source_file"], str(row["RDG"]))] = {
            "TPR30": _f(row, "TPR30"),
            "TPR70": _f(row, "TPR70"),
        }
    return out


def build_rows(records: list[dict], measured: dict) -> list[dict]:
    by_config_speeds: dict[str, list[float]] = {}
    for r in records:
        by_config_speeds.setdefault(_config(r["source_file"]), []).append(r["bcs"]["n_rpm"])
    reps = {c: _cluster(v, _SPEED_GAP_RPM) for c, v in by_config_speeds.items()}

    def key(r):
        n = r["bcs"]["n_rpm"]
        speed = min(reps[_config(r["source_file"])], key=lambda s: abs(s - n))
        clr = round(r["bcs"]["clearance_mean_m"] / _CLEARANCE_TOL_M) * _CLEARANCE_TOL_M
        return (_config(r["source_file"]), round(clr, 6), round(speed))

    groups: dict[tuple, list[dict]] = {}
    for r in records:
        groups.setdefault(key(r), []).append(r)

    rows = []
    for (config, clr, speed), recs in groups.items():
        tpr30_res, tpr70_res = [], []
        for r in recs:
            if r["status"] != "converged" or not r["model"]:
                continue
            meas = measured.get((r["source_file"], str(r["RDG"])), {})
            m30 = _model_tpr30(r["model"])
            if meas.get("TPR30") and m30:
                tpr30_res.append((meas["TPR30"] - m30) / meas["TPR30"] * 100.0)
            if meas.get("TPR70") and r["model"].get("stage_PR"):
                tpr70_res.append((meas["TPR70"] - r["model"]["stage_PR"]) / meas["TPR70"] * 100.0)

        def stat(v):
            return (
                None
                if not v
                else {"n": len(v), "median": st.median(v), "min": min(v), "max": max(v)}
            )

        rows.append(
            {
                "config": config,
                "clearance_mm": round(clr * 1000, 3),
                "speed_rpm": speed,
                "n_converged": sum(1 for r in recs if r["status"] == "converged"),
                "n_total": len(recs),
                "tpr30": stat(tpr30_res),
                "tpr70": stat(tpr70_res),
            }
        )
    rows.sort(key=lambda d: (d["config"], d["clearance_mm"], d["speed_rpm"]))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=RESULTS)
    ap.add_argument("--archive", type=Path, default=ARCHIVE)
    ap.add_argument("--csv", type=Path, default=None)
    args = ap.parse_args()

    records = [json.loads(line) for line in args.results.read_text().splitlines() if line.strip()]
    rows = build_rows(records, _measured(args.archive))

    hdr = f"{'config':<14}{'clr':>6}{'speed':>8}{'conv':>6}   {'TPR30 resid %':>22}   {'TPR70 resid %':>22}"
    print(hdr)
    print("-" * len(hdr))

    def cell(s):
        if not s:
            return f"{'--':>22}"
        return f"{s['median']:+6.1f}  [{s['min']:+5.1f},{s['max']:+5.1f}] n{s['n']:<2}".rjust(22)

    for d in rows:
        conv = f"{d['n_converged']}/{d['n_total']}"
        print(
            f"{d['config']:<14}{d['clearance_mm']:>6}{d['speed_rpm']:>8}{conv:>6}   {cell(d['tpr30'])}   {cell(d['tpr70'])}"
        )

    all30 = [x for d in rows if d["tpr30"] for x in [d["tpr30"]["median"]]]
    all70 = [x for d in rows if d["tpr70"] for x in [d["tpr70"]["median"]]]
    print("-" * len(hdr))
    if all30:
        print(
            f"TPR30 (impeller+vaneless) speedline-median residual: overall median {st.median(all30):+.1f}%"
        )
    if all70:
        print(
            f"TPR70 (full stage, vaned) speedline-median residual: overall median {st.median(all70):+.1f}%"
        )
    print("negative = model over-predicts pressure ratio (the standing direction).")

    if args.csv is not None:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        flat = []
        for d in rows:
            row = {
                k: d[k] for k in ("config", "clearance_mm", "speed_rpm", "n_converged", "n_total")
            }
            for ch in ("tpr30", "tpr70"):
                s = d[ch]
                row[f"{ch}_median"] = None if not s else round(s["median"], 3)
                row[f"{ch}_min"] = None if not s else round(s["min"], 3)
                row[f"{ch}_max"] = None if not s else round(s["max"], 3)
                row[f"{ch}_n"] = None if not s else s["n"]
            flat.append(row)
        with open(args.csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(flat[0].keys()))
            w.writeheader()
            w.writerows(flat)
        print(f"wrote {args.csv} ({len(flat)} rows)")


if __name__ == "__main__":
    main()
