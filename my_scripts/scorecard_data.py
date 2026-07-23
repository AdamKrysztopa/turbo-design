"""P2b scorecard DATA layer -- reads results.jsonl (+ ledger) and the archive, derives the whole
view-model, and emits ONE data file: scorecard-data.json. NEVER SOLVES, NEVER EMITS HTML.

    uv run python my_scripts/scorecard_data.py \
        --results my_scripts/outputs/results.jsonl \
        -o docs/new-nasa-data/scorecard/scorecard-data.json

This is the harvested computation half of the old my_scripts/scorecard.py (which string-built
HTML inside Python -- that shape is gone). Every honesty flag is baked into the JSON here; the
front end (docs/new-nasa-data/scorecard/index.html + style.css + app.js) only RENDERS those
flags, it never decides them. scorecard_bundle.py inlines the JSON + CSS + JS into one
self-contained docs/new-nasa-data/scorecard.html.

The view-model reshapes v1 (commit a61d3f7) around the instrument the user actually asked for: the
scorecard IS THE MACHINE, with numbers pinned to the stations they physically live at, filtered
first by the PHYSICAL BUILD (config x clearance), not by an abstract dropdown.

Hierarchy, top to bottom:
  1. Hardware filter  -- config x clearance = the physical build under test (8 builds; three
     different "12 mil" conventions get their real mean clearance printed beside the label).
  2. Two maps side by side, mc vs TPR30 and mc vs TPR70, for the SELECTED hardware -- measured
     points, model points, measured envelope (convex hull of the extremes actually reached),
     model envelope (same, model side) -- solid vs dashed, so a small model hull inside a big
     rig hull reads as a SHAPE, not a percentage. TPR70 does not exist as a stage measurand on
     the three vaneless-family builds; those show a label, never a blank chart.
  3. Mission point -- click a map point OR a table row to select it. Non-converged points are
     selectable; the model side then shows the actual solver exception, not a blank cell.
  4. The impeller x-section -- the meridional flowpath (data/hecc/flowpath_hub.csv +
     flowpath_shroud.csv) with green BC callouts (what we imposed) and blue comparison callouts
     (measured / model / diff) pinned to the stations they come from.
  5. Cycle point panel -- raw archive channels + full model state (v1's version, kept, shrunk).
  6. Filter by settings -- LIVE filter controls (architecture / speed band / clearance / a
     steady-state toggle), not just a color key -- narrows the table AND the maps together.

See docs/plans/06-campaign-design.md Sec 3 for the section-by-section spec this file
still implements for everything v1 got right (Sec 2a's convergence contract, Sec 3.1's
scoreable/band honesty, Sec 3.2's CFD reference rows, Sec 3.6's ledger-mismatch banner).

Import convention: my_scripts is NOT a package (git-excluded on purpose -- 06 Sec[2]). sys.path
insertion + flat imports, same pattern as hecc_campaign.py.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_MY_SCRIPTS = str(REPO / "my_scripts")
if _MY_SCRIPTS not in sys.path:
    sys.path.insert(0, _MY_SCRIPTS)

from hecc_cases import read_map_rows  # noqa: E402
from hecc_decoder import Decoder, load_decoder  # noqa: E402

ARCHIVE_DEFAULT = REPO / "data" / "NASA-HECC-Data-Archive"
DECODER_PATH = REPO / "data" / "hecc" / "archive_decoder.json"
CURRENT_NUMBERS = REPO / "docs" / "paper" / "CURRENT-NUMBERS.md"
FLOWPATH_HUB_CSV = REPO / "data" / "hecc" / "flowpath_hub.csv"
FLOWPATH_SHROUD_CSV = REPO / "data" / "hecc" / "flowpath_shroud.csv"

IN_M = 0.0254  # in -> m, same conversion hecc_cases.py/hecc_stage.py use
PA_PER_PSI = 6894.757  # Pa -> psia, model reports SI internally (CLAUDE.md: "SI everywhere")
K_TO_R = 1.8  # exact: both Kelvin and Rankine are absolute scales, T[R] = T[K] * 1.8

# Station radii, m -- CITED, not re-derived: these are my_scripts/hecc_stage.py's own geometry
# (diffusion_system() / IMPELLER['r_te']). This file draws pin locations from them; it does not
# invent geometry.
R2_TE_M = 0.21581  # impeller exit -- IMPELLER['r_te'], NASA Table 2
R3_M = 9.1074 * IN_M  # VanelessSpace exit == "station 3" (TPR30/TTR30 plane)
R7_M = 12.056 * IN_M  # ExitGuideVanes r_mean == "station 7" (TPR70/TTR70/ETA*70 plane, vaned only)

# A slope or aggregate fit on fewer than this fraction of its group's manifest rows is REFUSED --
# shown as a refusal, never as a number with an asterisk (06 Sec 2a item 4). Stated here, and on
# the page, so the threshold itself is auditable.
CONVERGENCE_REFUSAL_THRESHOLD = 0.50

# The ONE row the archive's own design-point band applies to (08 Sec 5, 06 Sec 3.1): nearest CSV
# row to Braunscheidel's stated 4.6847 anchor is RDG 8787 (TPR70 = 4.662645 -- gate G4's
# "untraceable digits"). Every OTHER vaned row has no band.
DESIGN_POINT_KEY = ("HECCvanedData_12MilExitClearance.csv", "8787")

# Stage TPR70's stated 2-sigma band, coverage factor STATED -- Braunscheidel 2015 Sec 4.2 p.6,
# quoted for the design point ONLY (06 Sec 3.1). This is a literature citation, not a solved
# number: it is the fact that MAKES scoring possible at all.
DESIGN_POINT_TPR70_BAND_REL = 0.0016  # 0.16%, 2-sigma, coverage factor stated

# The NASA CFD literature rows (06 Sec 3.2) -- citations, not our solves. A CFD error quoted
# without its geometry/thermal-state is not a number (spec sec 3.2).
CFD_LITERATURE_ROWS = [
    {
        "reference": "NASA 3D RANS (Part 1 Table 3)",
        "geometry": "as-manufactured",
        "thermal_state": "COLD",
        "config": "vaned",
        "error_pct": 1.90,
        "source": "Braunscheidel/Harrison Part 1 Table 3, verbatim verified "
        "(docs/new-nasa-data/findings/05-phase0-geometry-verdict.md line 155)",
    },
    {
        "reference": "NASA 3D RANS (Part 2)",
        "geometry": "design-intent",
        "thermal_state": "hot",
        "config": "vaneless",
        "error_pct": 4.9,
        "source": "docs/new-nasa-data/findings/05-phase0-geometry-verdict.md lines 160-166 "
        "(approximate, NASA does not publish a precise digit here)",
    },
]


# --------------------------------------------------------------------- loading


def load_results(path: Path) -> list[dict]:
    records = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def load_ledger(results_path: Path) -> dict | None:
    ledger_path = results_path.with_name(results_path.name + ".ledger.json")
    if not ledger_path.exists():
        return None
    return json.loads(ledger_path.read_text(encoding="utf-8"))


def load_archive_index(archive: Path, decoder: Decoder) -> dict[tuple[str, str], dict]:
    """(source_file, RDG) -> raw archive row dict (strings, as read). Keyed exactly
    as hecc_cases.census does -- (source_file, RDG), NEVER RDG alone (08 Sec 1.1)."""
    rows = read_map_rows(archive, decoder)
    return {(r["source_file"], r["RDG"]): r for r in rows}


# ---------------------------------------------------------------- flowpath geometry
#
# data/hecc/flowpath_{hub,shroud}.csv are the archive's own reconstructed meridional path
# (x_m, r_m), LE to stage exit -- verified numerically before use: the curves' final radii
# (~0.301/0.313 m) land within 1-2% of station 7's r=0.306 m with a hub-shroud gap consistent
# with the EGV's own b (0.4803 in = 0.0122 m). This file draws them as given; it does not
# resample, smooth, or otherwise reinterpret them.


def load_flowpath_curve(path: Path) -> list[tuple[float, float]]:
    """One (x_m, r_m) pair per row, in file order."""
    pts = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            pts.append((float(row["x_m"]), float(row["r_m"])))
    return pts


def _nearest_xr(points: list[tuple[float, float]], r_target: float) -> tuple[float, float]:
    """The point on this curve closest in r to r_target -- pins a station callout to an
    ACTUAL point on the reconstructed flowpath, never an invented coordinate."""
    return min(points, key=lambda xr: abs(xr[1] - r_target))


def station_pins(hub: list, shroud: list) -> dict:
    """Hub/shroud straddle midpoint (x, r) for each named station -- the callout's leader-line
    target. Station 7 is geometrically well-defined on every build's flowpath even though the
    MEASUREMENT only exists on the vaned build -- that absence is a data fact handled at the
    case level (channels["TPR70"]), not by hiding the geometry here."""

    def straddle(r_target: float) -> dict:
        h = _nearest_xr(hub, r_target)
        s = _nearest_xr(shroud, r_target)
        return {"x": (h[0] + s[0]) / 2.0, "r": (h[1] + s[1]) / 2.0}

    return {
        "le": {"x": (hub[0][0] + shroud[0][0]) / 2.0, "r": (hub[0][1] + shroud[0][1]) / 2.0},
        "te": straddle(R2_TE_M),
        "s3": straddle(R3_M),
        "s7": straddle(R7_M),
    }


# ------------------------------------------------------------------- one channel
#
# A "channel" is one measured-vs-model comparison (TPR30, TPR70, ...). Building one is the whole
# point of Sec 3.1 -- it NEVER returns a number without also returning whether that number may be
# scored, and why.


def _channel(
    *,
    x_true: float | None,
    x_model: float | None,
    band_abs: float | None,
    scoreable: str,
    why: str,
) -> dict:
    """Sec 3.1 in one place: Delta = true - model, ALWAYS (spec Sec 3, "Sign convention").
    k = |Delta|/band, only where a band exists (Sec 3.8 legend). ``scoreable`` in
    {"yes", "diagnostic_only", "no_band", "derived", "refused"}.
    """
    delta = None
    k = None
    if x_true is not None and x_model is not None:
        delta = x_true - x_model
        if band_abs:
            k = abs(delta) / band_abs
    return {
        "x_true": x_true,
        "x_model": x_model,
        "delta": delta,
        "band_abs": band_abs,
        "k": k,
        "scoreable": scoreable,
        "why": why,
    }


def _f(row: dict, key: str) -> float | None:
    v = row.get(key, "")
    if v in ("", None):
        return None
    try:
        return float(v)
    except ValueError:
        return None


# ------------------------------------------------------------- hardware builds (first filter)
#
# "Hardware" = config x clearance, the physical build actually on the rig -- the user's own
# framing: "envelope and impeller map should be printed per configuration and clearance -- so
# HARDWARE DRIVEN (first filter to choose)". Eight physical builds exist. Five decoder configs
# map 1:1; the sixth (tduct_td00_sweep) is itself four clearances, and a dedicated 12-mil-only
# file (tduct_td00_12) records the SAME physical hardware as the sweep's own 12-mil rows (the
# same "same physical point in two files" fact hecc_cases.py's census already documents at the
# per-RDG level) -- so those two merge into one "TD00 . 12 mil" build.

CLEARANCE_BUCKETS_MIL = [12.0, 18.0, 24.0, 30.0]


def _clearance_bucket(mil: float | None) -> float | None:
    if mil is None:
        return None
    return min(CLEARANCE_BUCKETS_MIL, key=lambda b: abs(b - mil))


def hardware_key_of(cfg_key: str, clearance_mean_mil: float | None) -> tuple[str, str]:
    """(hardware_key, hardware_label) for one case. Physical names, never filenames."""
    if cfg_key in ("tduct_td00_sweep", "tduct_td00_12"):
        bucket = _clearance_bucket(clearance_mean_mil)
        if bucket is None:
            return "td00_unknown", "TD00 - clearance unknown"
        b = int(bucket)
        return f"td00_{b}mil", f"TD00 - {b} mil"
    if cfg_key == "vaned":
        return "vaned_12mil", "Vaned - 12 mil"
    if cfg_key == "vaneless_bmi":
        return "vaneless_bmi_12mil", "Vaneless BMI - 12 mil"
    if cfg_key == "tduct_td00_clsdp0":
        return "td00_12mil_clsdp0", "TD00 - 12 mil - seal dP~0"
    if cfg_key == "tduct_td01":
        return "td01_12mil", "TD01 - 12 mil"
    raise KeyError(f"unrecognised config_key {cfg_key!r} -- add its hardware bucket")


# Fixed order (dataviz: "assign categorical hues in fixed order, never cycled") -- exactly 8
# builds, one per palette slot. Never re-sorted by count or convergence rate.
HARDWARE_ORDER = [
    "vaned_12mil",
    "vaneless_bmi_12mil",
    "td00_12mil",
    "td00_18mil",
    "td00_24mil",
    "td00_30mil",
    "td00_12mil_clsdp0",
    "td01_12mil",
]

# P4: EVERY build is now a full stage (vaneless diffuser -> 90-deg bend -> EGV -> station 7;
# bend + EGV are shared hardware, Harrison 2024 §4.2), so all 8 buckets carry a model TPR70 and
# get a chart on the map. Before P4 only the vaned build did.
HARDWARE_HAS_TPR70 = set(HARDWARE_ORDER)

# Fixed categorical order for the 6 raw decoder configs (the "architecture" filter facet --
# coarser than, and independent of, the 8-way hardware split above).
CONFIG_ORDER = [
    "vaned",
    "vaneless_bmi",
    "tduct_td00_12",
    "tduct_td00_sweep",
    "tduct_td00_clsdp0",
    "tduct_td01",
]


def hardware_builds(cases: list[dict]) -> list[dict]:
    by_key = defaultdict(list)
    for c in cases:
        by_key[c["hardware_key"]].append(c)
    out = []
    for key in HARDWARE_ORDER:
        group = by_key.get(key)
        if not group:
            continue
        n_tot = len(group)
        n_conv = sum(1 for c in group if c["status"] == "converged")
        clr_vals = [c["clearance_mean_mil"] for c in group if c["clearance_mean_mil"] is not None]
        mean_clr = sum(clr_vals) / len(clr_vals) if clr_vals else None
        conventions = sorted({c["clearance_convention"] for c in group})
        out.append(
            {
                "key": key,
                "label": group[0]["hardware_label"],
                "n_total": n_tot,
                "n_converged": n_conv,
                "mean_clearance_mil": mean_clr,
                "clearance_convention": " + ".join(conventions),
                "has_tpr70": key in HARDWARE_HAS_TPR70,
                "b3_in": group[0]["b3_in"],
                "diffuser": group[0]["diffuser"],
                "inlet": group[0]["inlet"],
            }
        )
    return out


# --------------------------------------------------------------------- build_cases


def _model_tpr30(model: dict) -> float | None:
    """The TPR30 plane (r=9.108in) is the exit of the FIRST diffusion component -- always a
    VanelessSpace, present for every config (08 Sec 2). Same formula for vaned and
    vaneless/tduct alike; only the length of ``stage_states`` differs."""
    if not model or not model.get("stage_states"):
        return None
    p0_exit = model["stage_states"][0]["P0"]
    p0_in = model["stations"]["impeller_le"]["P0"]
    return p0_exit / p0_in


def _model_tpr70(model: dict, cfg_key: str) -> float | None:
    """TPR70 (station 7, stage exit, r->12.06in) = the FULL-STAGE pressure ratio, the exit of
    the last component (always the EGV). P4 made the vaneless build a full stage too (vaneless
    diffuser -> 90-deg bend -> EGV), so this is now scored for BOTH vaned and vaneless/tduct.
    The gate is structural: a full stage has >= 3 stationary states; an impeller-only run
    (should not occur post-P4) would have 1 and stage_PR would really be the TPR30 plane, so it
    must NOT be reported as TPR70."""
    if not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_PR"]


def _model_ttr30(model: dict) -> float | None:
    """T0 RISE ratio (T0_exit/T0_in - 1), to match the archive TTR channels, at the
    VanelessSpace exit (station 3) -- same plane _model_tpr30 uses."""
    if not model or not model.get("stage_states"):
        return None
    t0_exit = model["stage_states"][0]["T0"]
    t0_in = model["stations"]["impeller_le"]["T0"]
    return t0_exit / t0_in - 1.0


def _model_ttr70(model: dict, cfg_key: str) -> float | None:
    """T0 RISE ratio (T0_exit/T0_in - 1), to match the archive TTR channels, at the EGV exit
    (station 7, the LAST state) -- full stage, same gate as _model_tpr70. (T0 is conserved
    across every stationary component, so the bend insertion does not move this;
    ``stage_states[-1]`` is used for correctness regardless.)"""
    if not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    t0_exit = model["stage_states"][-1]["T0"]
    t0_in = model["stations"]["impeller_le"]["T0"]
    return t0_exit / t0_in - 1.0


def _model_p03(model: dict) -> float | None:
    """Absolute total pressure at the station-3 plane (VanelessSpace exit), psia -- same plane
    _model_tpr30 uses, converted from the model's SI Pa to match the archive's P03 (psia)."""
    if not model or not model.get("stage_states"):
        return None
    return model["stage_states"][0]["P0"] / PA_PER_PSI


def _model_tpr60(model: dict, cfg_key: str) -> float | None:
    """Station-6 (EGV LE) total-pressure RATIO P06/P00 -- full stage. A RATIO, not an absolute:
    under the corrected-flow convention the model runs at standard-day inlet while the rig runs
    at its own reduced plenum pressure, so only P/P00 ratios are inlet-invariant and comparable
    (absolute psia would be dominated by the inlet-pressure scale, not physics). The EGV inlet is
    the state just UPSTREAM of the EGV -- the bend exit ``stage_states[-2]`` (P4 added the bend as
    its own solve station; before P4 this read the VanedDiffuser exit and the bend was lumped
    in). SPLITS the {diffuser+bend+EGV} bucket (docs/new-nasa-data/inputs/12-station-map.md)."""
    if not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    p01 = model.get("stations", {}).get("impeller_le", {}).get("P0")
    if not p01:
        return None
    return model["stage_states"][-2]["P0"] / p01


def _model_p07(model: dict, cfg_key: str) -> float | None:
    """Absolute total pressure at the station-7 plane (EGV exit, the LAST state), psia -- full
    stage, same gate as _model_tpr70 (P4 made the vaneless build a full stage too)."""
    if not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_states"][-1]["P0"] / PA_PER_PSI


def _model_t07(model: dict, cfg_key: str) -> float | None:
    """Absolute total temperature at the station-7 plane (the LAST state), deg R -- same gate."""
    if not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_states"][-1]["T0"] * K_TO_R


def _model_eta70_poly_realgas(model: dict, cfg_key: str) -> float | None:
    """stage_eta_poly_realgas -- the same real-gas polytropic quantity
    my_scripts/hecc_stage.py's own design_point_table() compares to NASA's eta_poly. This is a
    DIFFERENT definition from the archive's ETA70 (isentropic, per HECCvaned_metaData.csv:
    "Stage isentropic efficiency") -- compared here against the archive's ETAPOLY70 channel
    only, never against ETA70. Full stage on every build post-P4 (efficiency is diagnostic, not
    a validation channel -- prereg R13 rule 4)."""
    if not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model.get("stage_eta_poly_realgas")


def build_case(record: dict, archive_row: dict | None, cfg) -> dict:
    """One row of the scorecard. ``record`` is a results.jsonl line; ``archive_row`` is the
    matching raw archive row (None only if the archive index is somehow missing a manifest key,
    which build_cases() treats as a hard error, never a silent drop -- Sec 2a item 2)."""
    model = record.get("model")
    status = record["status"]
    is_design_point = (record["source_file"], record["RDG"]) == DESIGN_POINT_KEY

    row = archive_row or {}
    nc = _f(row, "NC")
    mdotc = _f(row, "MDOTC")
    tcex1 = _f(row, "TCEX1")
    tcexset = _f(row, "TCEXSET")
    p00 = _f(row, "P00")
    t00 = _f(row, "T00")
    clsdp = _f(row, "CLSDP")
    b2_in = _f(row, "B2")  # archive's own impeller-exit blade height column, IN (0.609 in)

    tpr70_true = _f(row, "TPR70")
    tpr30_true = _f(row, "TPR30")
    eta30_true = _f(row, "ETA30")
    ttr30_true = _f(row, "TTR30")
    ttr70_true = _f(row, "TTR70")
    eta70_true = _f(row, "ETA70")
    etapoly70_true = _f(row, "ETAPOLY70")
    p03_true = _f(row, "P03")  # diffuser LE (station 3) absolute total pressure, psia
    p06_true = _f(row, "P06")  # EGV LE (station 6) absolute total pressure, psia -- vaned tap
    p07_true = _f(row, "P07")  # stage exit (station 7) absolute total pressure, psia -- vaned tap
    t07_true = _f(row, "T07")  # stage exit (station 7) absolute total temperature, deg R

    # Sec 3.7 "measured side": every archive channel behind X_true, raw as recorded (units per
    # HECCvaned_metaData.csv), traceable without leaving the page.
    raw_measured = {
        k: row.get(k, "")
        for k in (
            "P00",
            "T00",
            "NCRPM",
            "NC",
            "MDOTC",
            "TCEX1",
            "TCEXSET",
            "CLSDP",
            "B2",
            "P03",
            "P07",
            "T07",
            "TPR70",
            "TTR70",
            "ETA70",
            "ETAPOLY70",
            "TPR30",
            "TTR30",
            "ETA30",
            "ETAPOLY30",
        )
        if k in row
    }

    tpr30_model = _model_tpr30(model) if status == "converged" else None
    tpr70_model = _model_tpr70(model, cfg.key) if status == "converged" else None
    ttr30_model = _model_ttr30(model) if status == "converged" else None
    ttr70_model = _model_ttr70(model, cfg.key) if status == "converged" else None
    eta70poly_model = _model_eta70_poly_realgas(model, cfg.key) if status == "converged" else None
    p03_model = _model_p03(model) if status == "converged" else None
    tpr60_model = _model_tpr60(model, cfg.key) if status == "converged" else None
    p07_model = _model_p07(model, cfg.key) if status == "converged" else None
    p00_true = _f(row, "P00")
    t00_true = _f(row, "T00")
    tpr60_true = (p06_true / p00_true) if (p06_true is not None and p00_true) else None

    # Model ABSOLUTE pressures/temperatures come out at the MODEL's inlet (standard-day under the
    # corrected convention); the rig ran at its own reduced plenum. Comparing absolutes across
    # different inlets is meaningless -- the delta would be the inlet scale, not physics (a
    # measured-vs-model PR that agrees while the absolute does not PROVES only that the inlets
    # differ). So scale the model absolute to the RIG inlet before any absolute comparison:
    #   P_model@rig = P_model x (P00_rig / P0_model_inlet)   ==   P00_rig x (model PR)
    # Exact and convention-agnostic (physical convention -> scale ~ 1). RATIOS need no scaling.
    # See docs/new-nasa-data/inputs/12-station-map.md.
    _mi = (model or {}).get("stations", {}).get("impeller_le", {})
    _p_scale = (p00_true / (_mi["P0"] / PA_PER_PSI)) if (p00_true and _mi.get("P0")) else None
    _t_scale = (t00_true / (_mi["T0"] * 9.0 / 5.0)) if (t00_true and _mi.get("T0")) else None
    if p03_model is not None and _p_scale:
        p03_model *= _p_scale
    if p07_model is not None and _p_scale:
        p07_model *= _p_scale
    # (t07_model is scaled by _t_scale where it is defined, below)
    t07_model = _model_t07(model, cfg.key) if status == "converged" else None
    if t07_model is not None and _t_scale:  # rig-inlet scale, same as the pressures above
        t07_model *= _t_scale

    channels = {}

    # P03: station-3 absolute total pressure. Present for every config (the VanelessSpace exit
    # exists everywhere) -- same honesty status as TPR30 (diagnostic only, no stated band).
    channels["P03"] = _channel(
        x_true=p03_true,
        x_model=p03_model,
        band_abs=None,
        scoreable="diagnostic_only",
        why="no stated band anywhere in the sources (same status as TPR30)",
    )

    # TPR60: EGV-LE (station 6) total-pressure RATIO P06/P00 -- vaned tap. A RATIO (not absolute
    # psia) because model and rig are at different inlet pressures under the corrected convention
    # (see _model_tpr60). Model plane is the VanedDiffuser exit (bend has no solve station), so
    # this SPLITS the bucket: TPR30->TPR60 is the vaned-diffuser+bend, TPR60->TPR70 is the EGV.
    channels["TPR60"] = _channel(
        x_true=tpr60_true,
        x_model=tpr60_model,
        band_abs=None,
        scoreable="diagnostic_only",
        why="EGV-LE total-pressure ratio; diagnostic only (no stated band). Splits "
        "{diffuser+bend} from {EGV}. Present on every full-stage build (P4).",
    )

    # P07/T07: station-7 absolute total pressure/temperature. The vaneless build DOES have a
    # station-7 stage exit (Harrison 2024 §4.2: same station nomenclature; bend + EGV are shared
    # hardware), so P4 gives these a model value on every full-stage build, exactly like TPR70.
    # No stated band anywhere for an absolute P07/T07, so diagnostic-only. (Absolute pressures are
    # rig-inlet-scaled; see the _p_scale note above.)
    channels["P07"] = _channel(
        x_true=p07_true,
        x_model=p07_model,
        band_abs=None,
        scoreable="no_band",
        why="no stated band anywhere in the sources (same status as TPR70 outside the "
        "design point); full-stage model via the P4 bend + EGV",
    )
    channels["T07"] = _channel(
        x_true=t07_true,
        x_model=t07_model,
        band_abs=None,
        scoreable="no_band",
        why="no stated band anywhere in the sources (same status as TTR70)",
    )

    # TPR70: the FULL-STAGE pressure ratio. P4 made the vaneless build a full stage too (vaneless
    # diffuser -> 90-deg bend -> EGV), so EVERY config now carries a model TPR70. Scoreable with a
    # band ONLY at the vaned design point (Braunscheidel's +/-0.16% covers that one row); every
    # other row is shown (it IS a measured channel) but with no per-row band (08 Sec 5). The
    # vaneless design-point k-sigma (its own +/-0.55%, GT2023-103128) is scored in the E-R13c
    # result doc, not here -- this map is diagnostic.
    if cfg.key == "vaned" and is_design_point and tpr70_true is not None:
        band = DESIGN_POINT_TPR70_BAND_REL * tpr70_true
        channels["TPR70"] = _channel(
            x_true=tpr70_true,
            x_model=tpr70_model,
            band_abs=band,
            scoreable="yes",
            why="design point only, +/-0.16% 2-sigma, coverage factor STATED "
            "(Braunscheidel 2015 Sec 4.2 p.6)",
        )
    else:
        channels["TPR70"] = _channel(
            x_true=tpr70_true,
            x_model=tpr70_model,
            band_abs=None,
            scoreable="no_band",
            why="full-stage model TPR70 (P4 bend model); no per-row band "
            "(band quoted for the design point only, 08 Sec 5)",
        )

    # TPR30: diagnostic only, everywhere -- no stated band anywhere (08 Sec 5).
    channels["TPR30"] = _channel(
        x_true=tpr30_true,
        x_model=tpr30_model,
        band_abs=None,
        scoreable="diagnostic_only",
        why="no stated band anywhere in the sources",
    )

    # TTR30/TTR70: same honesty rule as TPR -- no stated band anywhere for a temperature ratio
    # either (Braunscheidel's stated 2-sigma band covers TPR70 only, Sec 4.2 p.6). TTR70 exists
    # model-side only on the vaned build, exactly like TPR70.
    channels["TTR30"] = _channel(
        x_true=ttr30_true,
        x_model=ttr30_model,
        band_abs=None,
        scoreable="diagnostic_only",
        why="no stated band anywhere in the sources (same status as TPR30)",
    )
    channels["TTR70"] = _channel(
        x_true=ttr70_true,
        x_model=ttr70_model,
        band_abs=None,
        scoreable="no_band",
        why="Braunscheidel's stated 2-sigma band covers TPR70 only (Sec 4.2 p.6), "
        "not TTR70 -- no band stated for this channel at any row. Full-stage model (P4).",
    )

    # ETAPOLY70: model's stage_eta_poly_realgas is the SAME polytropic definition as this
    # archive channel (both real-gas polytropic) -- compared directly, still with no stated
    # band. ETA70 (isentropic) is a DIFFERENT definition and is shown measured-only, never
    # compared against a polytropic model value -- comparing across definitions without a
    # gamma-conversion is not attempted here.
    channels["ETAPOLY70"] = _channel(
        x_true=etapoly70_true,
        x_model=eta70poly_model,
        band_abs=None,
        scoreable="no_band",
        why="both real-gas polytropic (model stage_eta_poly_realgas vs archive ETAPOLY70) -- "
        "no stated band anywhere; efficiency is NOT a validation channel here (+/-5-10% + a "
        "heat-transfer bias, prereg R13 rule 4). Full-stage model (P4).",
    )
    channels["ETA70"] = _channel(
        x_true=eta70_true,
        x_model=None,
        band_abs=None,
        scoreable="no_band",
        why="isentropic total-to-total efficiency -- the model reports polytropic "
        "(stage_eta_poly_realgas, see ETAPOLY70); never compared across definitions here",
    )

    # ETA30: refused -- derived from TPR30+TTR70, not measured (08 Sec 5).
    channels["ETA30"] = _channel(
        x_true=eta30_true,
        x_model=None,
        band_abs=None,
        scoreable="derived",
        why="DERIVED from TPR30+TTR70 (reproduced to 2.4e-4), not an independent "
        "measurement -- scoring it beside TPR30 double-counts",
    )

    clearance_mean_mil = (
        (tcex1 + tcexset) / 2.0 if tcex1 is not None and tcexset is not None else None
    )
    hardware_key, hardware_label = hardware_key_of(cfg.key, clearance_mean_mil)

    return {
        "case_id": record["case_id"],
        "source_file": record["source_file"],
        "row_index": record["row_index"],
        "RDG": record["RDG"],
        "config_key": cfg.key,
        "config_label": cfg.label,
        "diffuser": cfg.diffuser,
        "inlet": cfg.inlet,
        "b3_in": cfg.b3_in,
        "b2_in": b2_in,
        "clearance_convention": cfg.clearance_convention,
        "hardware_key": hardware_key,
        "hardware_label": hardware_label,
        "status": status,
        "error": record.get("error"),
        "is_design_point": is_design_point,
        "NC": nc,
        "MDOTC": mdotc,
        "TCEX1_mil": tcex1,
        "TCEXSET_mil": tcexset,
        "clearance_mean_mil": clearance_mean_mil,
        "clearance_bucket_mil": _clearance_bucket(clearance_mean_mil),
        "speed_bucket": _speed_bucket(nc),
        "CLSDP_psid": clsdp,
        "P00_psia": p00,
        "T00_degR": t00,
        "channels": channels,
        "model": model,
        "raw_measured": raw_measured,
        "coeff_ledger_hash": record.get("coeff_ledger_hash"),
    }


def build_cases(records: list[dict], archive_index: dict, decoder: Decoder) -> list[dict]:
    """Every manifest row becomes a case, NEVER omitted (Sec 2a item 2: 'a gap in a speedline
    is a finding; a missing row is a lie'). ``archive_index`` is keyed (source_file, RDG); a
    results record with no archive match is a hard bug in the upstream driver, not something to
    swallow here.
    """
    cases = []
    for record in records:
        key = (record["source_file"], record["RDG"])
        archive_row = archive_index.get(key)
        if archive_row is None:
            raise KeyError(
                f"{key!r} is in results.jsonl but not in the archive index -- "
                "the driver and the scorecard disagree about the manifest. "
                "Never silently drop this row."
            )
        cfg = decoder.config_of(record["source_file"])
        cases.append(build_case(record, archive_row, cfg))
    return cases


# --------------------------------------------------------------------- Sec 2a: KPIs


def convergence_kpis(cases: list[dict]) -> dict:
    """n_converged / n_total per config, AND overall -- computed from the file, FIRST, before
    any Delta (Sec 2a item 1). Never hard-coded."""
    by_config = defaultdict(
        lambda: {"n_converged": 0, "n_choked": 0, "n_not_converged": 0, "n_error": 0, "n_total": 0}
    )
    for c in cases:
        bucket = by_config[c["config_key"]]
        bucket["n_total"] += 1
        bucket[f"n_{c['status']}"] += 1
        bucket.setdefault("label", c["config_label"])
    overall = {"n_converged": 0, "n_choked": 0, "n_not_converged": 0, "n_error": 0, "n_total": 0}
    for b in by_config.values():
        for k in ("n_converged", "n_choked", "n_not_converged", "n_error", "n_total"):
            overall[k] += b[k]
    return {"overall": overall, "by_config": dict(by_config)}


# --------------------------------------------------------------------- Sec 3.1/3.4 slopes
#
# 08 Sec 2.1: TPR30 depends primarily on corrected speed and corrected mass flow -- a raw
# regression of TPR30 against clearance alone, across the whole sweep, is confounded by both
# (verified: it flips sign vs 08's own finding). The bias-immune method (08 Sec 2.1: "at matched
# (mc, Nc), omega cancels exactly") isolates the ~100% Nc line (13 rows at EACH clearance,
# overlapping mc 9.47-12.49) and controls for mc explicitly. We reproduce that control with a
# 2-predictor OLS -- TPR30 ~ a + b*clearance_mil + c*MDOTC -- rather than a matched-pairs
# average, and report b. This is OUR method, computed fresh from the file every time (never
# hand-typed), not a re-quote of 08's own numbers.

NEAR_DESIGN_SPEED_NC_MIN = 97.0  # isolates the ~100% Nc cluster (next line down is ~95%)


def _linreg_controlled(clearance: list[float], mdotc: list[float], y: list[float]) -> dict | None:
    """OLS y ~ a + b*clearance + c*mdotc. Returns the clearance coefficient b
    (mdotc-controlled) plus the fit's R^2 and n. None if underdetermined."""
    import numpy as np

    n = len(y)
    if n < 4 or len(set(clearance)) < 2:
        return None
    x = np.column_stack([np.ones(n), clearance, mdotc])
    y_arr = np.array(y)
    coeffs, *_ = np.linalg.lstsq(x, y_arr, rcond=None)
    pred = x @ coeffs
    ss_res = float(np.sum((y_arr - pred) ** 2))
    ss_tot = float(np.sum((y_arr - y_arr.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else None
    return {"slope": float(coeffs[1]), "intercept": float(coeffs[0]), "r2": r2, "n": n}


def clearance_slope(cases: list[dict], config_key: str = "tduct_td00_sweep") -> dict:
    """The clearance sweep slope, measured AND model, TPR30 vs clearance_mean_mil, controlling
    for corrected mass flow, restricted to the ~100% Nc matched-flow band (08 Sec 2.1 -- "the
    good one", bias-immune). Fit on ALL manifest rows in that band for the measured side (a rig
    measurement does not depend on our solver); fit on CONVERGED rows only for the model side,
    with n_used/n_total printed beside it always (Sec 2a item 3), and REFUSED if the converged
    fraction is below CONVERGENCE_REFUSAL_THRESHOLD (Sec 2a item 4).

    Reports the slope as %/mil relative to the mean TPR30 in the band. Quote the slope, never
    its third digit (08 Sec 5): the R^2 and n travel with it so a reader can judge that for
    themselves.
    """
    group = [
        c
        for c in cases
        if c["config_key"] == config_key
        and c["NC"] is not None
        and c["NC"] >= NEAR_DESIGN_SPEED_NC_MIN
    ]
    n_total = len(group)

    def _xyz(rows, x_key):
        usable = [
            r
            for r in rows
            if r["clearance_mean_mil"] is not None
            and r["MDOTC"] is not None
            and r["channels"]["TPR30"][x_key] is not None
        ]
        clr = [r["clearance_mean_mil"] for r in usable]
        mdc = [r["MDOTC"] for r in usable]
        y = [r["channels"]["TPR30"][x_key] for r in usable]
        return clr, mdc, y

    m_clr, m_mdc, m_y = _xyz(group, "x_true")
    measured_fit = _linreg_controlled(m_clr, m_mdc, m_y)
    mean_true = sum(m_y) / len(m_y) if m_y else None

    converged = [c for c in group if c["status"] == "converged"]
    n_used = len(converged)
    c_clr, c_mdc, c_y = _xyz(converged, "x_model")
    model_fit = _linreg_controlled(c_clr, c_mdc, c_y)

    frac = (n_used / n_total) if n_total else 0.0
    refused = frac < CONVERGENCE_REFUSAL_THRESHOLD

    def _pct_per_mil(fit, mean_ref):
        if fit is None or not mean_ref:
            return None
        return 100.0 * fit["slope"] / mean_ref

    return {
        "config_key": config_key,
        "band": f"NC >= {NEAR_DESIGN_SPEED_NC_MIN}",
        "n_total": n_total,
        "n_used": n_used,
        "convergence_fraction": frac,
        "refused": refused,
        "refusal_threshold": CONVERGENCE_REFUSAL_THRESHOLD,
        "method": "OLS TPR30 ~ a + b*clearance_mil + c*MDOTC (mass-flow controlled), "
        f"restricted to {NEAR_DESIGN_SPEED_NC_MIN}%+ corrected speed",
        "measured": (
            {**measured_fit, "pct_per_mil": _pct_per_mil(measured_fit, mean_true)}
            if measured_fit
            else None
        ),
        "model": (
            {**model_fit, "pct_per_mil": _pct_per_mil(model_fit, mean_true)}
            if (model_fit and not refused)
            else None
        ),
    }


# --------------------------------------------------------------------- Sec 3.2 CFD rows


def cfd_reference_rows(current_numbers_path: Path = CURRENT_NUMBERS) -> list[dict]:
    """The CFD reference table (Sec 3.2). NASA's two literature rows are fixed citations
    (CFD_LITERATURE_ROWS); OUR meanline row is parsed live from docs/paper/CURRENT-NUMBERS.md --
    the generated, test-guarded source of truth (CLAUDE.md: "quote the generator, never your
    memory") -- never hand-typed. If the pattern is not found the row is OMITTED with an
    explicit reason, never silently filled from memory.
    """
    rows = list(CFD_LITERATURE_ROWS)
    our_row = {
        "reference": "our meanline (design point)",
        "geometry": "design-intent",
        "thermal_state": "hot",
        "config": "vaned",
        "error_pct": None,
        "source": f"parsed from {current_numbers_path.relative_to(REPO)}",
        "unavailable_reason": None,
    }
    try:
        text = current_numbers_path.read_text(encoding="utf-8")
    except OSError as exc:
        our_row["unavailable_reason"] = f"could not read {current_numbers_path}: {exc}"
        rows.append(our_row)
        return rows

    m = re.search(
        r"\*\*NASA HECC\*\* \(design point\).*?\|\s*\**([+-]?\d+\.?\d*)\s*%\**\s*\|",
        text,
    )
    if m is None:
        our_row["unavailable_reason"] = (
            "the 'NASA HECC (design point)' row pattern was not found in "
            "CURRENT-NUMBERS.md -- regenerate it (uv run python my_scripts/current_numbers.py) "
            "rather than trusting a stale figure"
        )
    else:
        our_row["error_pct"] = float(m.group(1))
    rows.append(our_row)
    return rows


# --------------------------------------------------------------------- Sec 3.6 ledger


def ledger_mismatch(ledger_a: dict | None, ledger_b: dict | None) -> bool:
    """True iff two coefficient-ledger blobs differ. Sec 3.6: announced loudly at the top of
    the page if two files are compared -- a comparison across two different coefficient sets is
    a DIFFERENT claim from a comparison across two geometries."""
    if ledger_a is None or ledger_b is None:
        return False
    return ledger_a != ledger_b


def _speed_bucket(nc: float | None) -> float | None:
    """Round corrected speed to the nearest 5% -- the archive's nominal speed lines (e.g.
    74.9/75.0/75.1, or the true 104.99% max, all belong to a single named line). Used for
    grouping/coloring the map overlay and for the speed-band filter facet -- never for anything
    that feeds a Delta."""
    if nc is None:
        return None
    return round(nc / 5.0) * 5.0


def observed_speed_buckets(cases: list[dict]) -> list[float]:
    """The speed bands that actually occur, COMPUTED from NC every time -- never a hardcoded
    list (a hardcoded [70,75,...,105] would silently go stale the day a new speedline is added,
    and would wrongly suggest 105% was ever exactly reached: the true max is 104.99%)."""
    return sorted({c["speed_bucket"] for c in cases if c["speed_bucket"] is not None})


def observed_clearance_buckets(cases: list[dict]) -> list[float]:
    return sorted(
        {c["clearance_bucket_mil"] for c in cases if c["clearance_bucket_mil"] is not None}
    )


# --------------------------------------------------------------------- map points (Sec 3.3)


def _map_point(c: dict) -> dict:
    tpr30 = c["channels"]["TPR30"]
    tpr70 = c["channels"]["TPR70"]
    return {
        "case_id": c["case_id"],
        "RDG": c["RDG"],
        "status": c["status"],
        "hardware_key": c["hardware_key"],
        "config_key": c["config_key"],
        "speed_bucket": c["speed_bucket"],
        "clearance_bucket_mil": c["clearance_bucket_mil"],
        "NC": c["NC"],
        "MDOTC": c["MDOTC"],
        "tpr30_true": tpr30["x_true"],
        "tpr30_model": tpr30["x_model"],
        "tpr70_true": tpr70["x_true"],
        "tpr70_model": tpr70["x_model"],
        "is_design_point": c["is_design_point"],
    }


# --------------------------------------------------------------------- context assembly


def build_context(
    cases: list[dict],
    decoder: Decoder,
    kpis: dict,
    slope: dict,
    cfd_rows: list[dict],
    ledger: dict | None,
    baseline_ledger: dict | None,
    results_path: Path,
    baseline_path: Path | None,
    hub_pts: list[tuple[float, float]],
    shroud_pts: list[tuple[float, float]],
    pins: dict,
) -> dict:
    """Everything the HTML template needs, as one JSON-serializable dict. All cases embedded as
    JSON, selection in JS, no server (Sec 3.4)."""
    return {
        "generated_from": str(results_path),
        "baseline_from": str(baseline_path) if baseline_path else None,
        "ledger_hash": (ledger or {}).get("_hash") if ledger else None,
        "ledger_mismatch": ledger_mismatch(ledger, baseline_ledger) if baseline_path else False,
        "kpis": kpis,
        "slope": slope,
        "cfd_rows": cfd_rows,
        "config_order": CONFIG_ORDER,
        "hardware_order": HARDWARE_ORDER,
        "hardware_builds": hardware_builds(cases),
        "speed_buckets": observed_speed_buckets(cases),
        "clearance_buckets": observed_clearance_buckets(cases),
        "flowpath": {
            "hub": [[round(x, 5), round(r, 5)] for x, r in hub_pts],
            "shroud": [[round(x, 5), round(r, 5)] for x, r in shroud_pts],
        },
        "station_pins": pins,
        "map_points": [_map_point(c) for c in cases],
        "cases": {c["case_id"]: c for c in cases},
        "convergence_refusal_threshold": CONVERGENCE_REFUSAL_THRESHOLD,
        # Steady-state honesty flag, baked in so the UI renders it, never decides it (06 Sec 2a,
        # 08 Sec: "DFLAG=1" -- every manifest row is a settled speedline recording; UFLAG is
        # campaign-correlated and UNVERIFIED, NOT the steady flag). all=True is the honest null
        # result: there are no non-steady rows in this archive to reveal, so the toggle is left
        # interactive (checkable) rather than disabled.
        "steady": {"all": True, "flag": "DFLAG=1", "n_total": len(cases)},
    }


# --------------------------------------------------------------------- view-model assembly + CLI


def build_view_model(results_path: Path, baseline_path: Path | None, archive: Path) -> dict:
    """The whole scorecard view-model as one JSON-serializable dict -- every honesty flag baked
    in. This is the ONLY contract the front end consumes; it renders these flags and never
    re-derives a verdict. Mirrors the old generate() pipeline exactly, minus the HTML step."""
    decoder = load_decoder(DECODER_PATH)
    archive_index = load_archive_index(archive, decoder)

    records = load_results(results_path)
    ledger = load_ledger(results_path)
    cases = build_cases(records, archive_index, decoder)

    baseline_ledger = load_ledger(baseline_path) if baseline_path else None

    kpis = convergence_kpis(cases)
    slope = clearance_slope(cases)
    cfd_rows = cfd_reference_rows()

    hub_pts = load_flowpath_curve(FLOWPATH_HUB_CSV)
    shroud_pts = load_flowpath_curve(FLOWPATH_SHROUD_CSV)
    pins = station_pins(hub_pts, shroud_pts)

    return build_context(
        cases,
        decoder,
        kpis,
        slope,
        cfd_rows,
        ledger,
        baseline_ledger,
        results_path,
        baseline_path,
        hub_pts,
        shroud_pts,
        pins,
    )


# --------------------------------------------------------- component machines (M5, --machine)
#
# The HECC card above is a STAGE machine: maps, hardware builds, flowpath, stations. A COMPONENT
# machine (mit_deniz) is different in kind (docs/plans/M5-validation-campaign.md Part 1): the
# abscissa is diffuser-inlet flow angle, the ordinate is Cp, the "machine" panel is the
# vaned-diffuser channel. Its baseline is solved by my_scripts/mit_deniz_baseline.py; this file
# DERIVES the render-ready view-model from that solved JSON -- it NEVER solves (same contract as
# the HECC path). Every honesty flag (scoreable/band/within-band/verdict) is baked in here so the
# front end only RENDERS it.

COMPONENT_MACHINES = {"mit_deniz"}

# Thin single-measurand STAGE machines whose driver (stage_scorecard.py) emits a neutral
# ``kind:"xy"`` baseline (pressure ratio vs mass flow). Different in kind from both the HECC map
# and the MIT component card -- a single xy panel + the honesty table.
XY_MACHINES = {"eckardt_O", "cc3"}


def build_xy_view_model(baseline_path: Path) -> dict:
    """Render-ready view-model for a thin xy stage card (Eckardt O, CC3) from a stage_scorecard.py
    baseline. The driver already solved and scored each row; here we only add the render fields the
    front end must not decide: per-row within-band, per-panel axis bounds, and a verdict string
    built from the counts (never from memory)."""
    base = json.loads(baseline_path.read_text(encoding="utf-8"))
    panels = base["panels"]
    for panel in panels.values():
        rows = panel["rows"]
        for r in rows:
            r["within_band"] = bool(
                r.get("scoreable") == "yes" and r.get("k") is not None and r["k"] <= 1.0
            )
        xs = [r["x"] for r in rows]
        ys = [r["y_meas"] for r in rows] + [r["y_model"] for r in rows if r["y_model"] is not None]
        ys += [r["y_meas"] + r["band"] for r in rows] + [r["y_meas"] - r["band"] for r in rows]
        panel["axis"] = {
            "x_min": min(xs),
            "x_max": max(xs),
            "y_min": min(ys),
            "y_max": max(ys),
        }
        scoreable = [r for r in rows if r["scoreable"] == "yes"]
        within = sum(1 for r in scoreable if r["within_band"])
        if not scoreable:
            signed = [r["delta"] for r in rows if r["y_model"] is not None]
            mean = (sum(signed) / len(signed)) if signed else 0.0
            direction = "over-predicts" if mean < 0 else "under-predicts"
            panel["verdict"] = (
                f"DIAGNOSTIC (no measured band): model {direction} by "
                f"{abs(mean):.3f} on average across {len(rows)} rows -- can only fail or be "
                "inconclusive, never a pass"
            )
        elif within == 0:
            signed = [r["delta"] for r in scoreable]
            mean = sum(signed) / len(signed)
            direction = "over-predicts" if mean < 0 else "under-predicts"
            panel["verdict"] = (
                f"FALSIFIED: 0/{len(scoreable)} scored rows within band; model {direction} by "
                f"{abs(mean):.3f} on average"
            )
        elif within == len(scoreable):
            panel["verdict"] = f"all {within} scored rows within band"
        else:
            panel["verdict"] = f"{within}/{len(scoreable)} scored rows within band"
    return {
        "machine": base["machine"],
        "kind": "xy",
        "measurand": base["measurand"],
        "model": base["model"],
        "source": base["source"],
        "abscissa_label": base["abscissa_label"],
        "ordinate_label": base["ordinate_label"],
        "band_note": base["band_note"],
        "generated_from": str(baseline_path),
        "panels": panels,
        "legend": {
            "band": base["band_note"],
            "honesty": "a non-converged point shows the actual solver exception, never a blank; a "
            "row with no measured band is diagnostic, never scored as a pass.",
        },
    }


def build_component_view_model(baseline_path: Path) -> dict:
    """Render-ready component view-model from a *_baseline.json (mit_deniz_baseline.py output).

    The solve already happened in the driver; here we only add the render fields the front end
    must not decide for itself: per-row within-band boolean, per-diffuser axis bounds, and a
    machine-level verdict string built from the counts (never from memory)."""
    base = json.loads(baseline_path.read_text(encoding="utf-8"))
    diffusers = base["diffusers"]

    for blk in diffusers.values():
        rows = blk["rows"]
        for r in rows:
            r["within_band"] = bool(r.get("k") is not None and r["k"] <= 1.0)
        s = blk["summary"]
        cps = [r["cp_meas"] for r in rows] + [
            r["cp_model"] for r in rows if r["cp_model"] is not None
        ]
        # Axis bounds computed from the data every time (never hard-coded -> never stale).
        blk["axis"] = {
            "alpha_min": min(r["alpha_deg"] for r in rows),
            "alpha_max": max(r["alpha_deg"] for r in rows),
            "cp_min": min(cps) if cps else 0.0,
            "cp_max": max(cps) if cps else 1.0,
        }
        n, within = s["n_scored"], s["n_within_band"]
        if s["n_no_model"] == n == 0:
            verdict = "no scoreable rows"
        elif within == 0 and n > 0:
            verdict = (
                f"FALSIFIED: 0/{n} scored rows within band; D0 under-recovers "
                f"(mean residual meas-model = {(s['mean_signed_residual'] or 0):+.3f} Cp), "
                f"and chokes at inlet Mach {s['choke_onset_min_mach']} where MIT runs to "
                f"{s['mit_mach_ceiling']:.2f}"
            )
        elif within == n:
            verdict = f"all {n} scored rows within band"
        else:
            verdict = f"{within}/{n} scored rows within band"
        blk["verdict"] = verdict

    return {
        "machine": base["machine"],
        "kind": "component",
        "measurand": base["measurand"],
        "source": base["source"],
        "model": base["model"],
        "alpha_convention": base["alpha_convention"],
        "generated_from": str(baseline_path),
        "diffusers": diffusers,
        # Honesty legend, baked so the page renders it verbatim (never re-decided in JS).
        "legend": {
            "band": "measured band = digitized scatter half-width (Cp_band); NOT a formal "
            "coverage-factored U except the alpha_crit stall rows (+-0.5 deg)",
            "reference_mach": "MIT Cp(alpha) is Mach-collapsed; D0 is not. The scalar residual is "
            "scored at the highest inlet Mach with full-alpha-range convergence (data-driven, not "
            "cherry-picked); the Mach sweep shows D0's collapse-failure.",
            "cannot": "pressure-only (not an energy balance); no torque channel (no "
            "parasitic/internal split); component rig with a synthesised inlet (certifies the "
            "diffuser, not a full-stage match).",
            "honesty": "a non-converged point shows the actual solver exception, never a blank.",
        },
    }


def generate_data(
    results_path: Path,
    out_path: Path,
    baseline_path: Path | None,
    archive: Path,
    machine: str = "hecc_vaned",
) -> dict:
    """Write the view-model to ``out_path`` as JSON. Returns the view-model too, for callers
    (scorecard_bundle.py, tests) that want it without re-reading the file. ``machine`` selects
    the STAGE HECC path (default) or a COMPONENT path (e.g. mit_deniz), whose ``results_path``
    is the driver's *_baseline.json rather than a results.jsonl."""
    if machine in COMPONENT_MACHINES:
        ctx = build_component_view_model(results_path)
    elif machine in XY_MACHINES:
        ctx = build_xy_view_model(results_path)
    else:
        ctx = build_view_model(results_path, baseline_path, archive)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(ctx), encoding="utf-8")
    return ctx


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--machine",
        default="hecc_vaned",
        help="hecc_vaned (STAGE, default) or a COMPONENT machine (mit_deniz); the component "
        "path reads a *_baseline.json instead of results.jsonl",
    )
    parser.add_argument(
        "--results",
        required=True,
        type=Path,
        help="results.jsonl (stage) OR *_baseline.json (component) to score",
    )
    parser.add_argument(
        "-o", "--out", required=True, type=Path, help="output scorecard-data.json path"
    )
    parser.add_argument(
        "--baseline", type=Path, default=None, help="optional baseline results.jsonl"
    )
    parser.add_argument("--archive", type=Path, default=ARCHIVE_DEFAULT, help="archive root")
    args = parser.parse_args(argv)

    ctx = generate_data(args.results, args.out, args.baseline, args.archive, args.machine)
    if ctx.get("kind") == "component":
        n = sum(len(b["rows"]) for b in ctx["diffusers"].values())
        print(f"wrote {args.out} (component {ctx['machine']}, {n} rows)")
    elif ctx.get("kind") == "xy":
        n = sum(len(p["rows"]) for p in ctx["panels"].values())
        print(f"wrote {args.out} (xy {ctx['machine']}, {n} rows)")
    else:
        print(f"wrote {args.out} ({len(ctx['cases'])} cases)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
