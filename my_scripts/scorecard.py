"""P2b scorecard generator, v2 -- reads results.jsonl (+ ledger) and the archive,
emits ONE self-contained HTML file. NEVER SOLVES.

    uv run python my_scripts/scorecard.py --results out/results.jsonl -o out/scorecard.html
    uv run python my_scripts/scorecard.py --results out/candidate.jsonl \
                                          --baseline out/baseline.jsonl -o out/compare.html

v2 reshapes v1 (commit a61d3f7) around the instrument the user actually asked for: the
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

See docs/new-nasa-data/06-campaign-design.md Sec 3 for the section-by-section spec this file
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
        "(docs/new-nasa-data/05-phase0-geometry-verdict.md line 155)",
    },
    {
        "reference": "NASA 3D RANS (Part 2)",
        "geometry": "design-intent",
        "thermal_state": "hot",
        "config": "vaneless",
        "error_pct": 4.9,
        "source": "docs/new-nasa-data/05-phase0-geometry-verdict.md lines 160-166 "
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

# Only the vaned build has a vaned diffuser + EGV -- the other 7 get the "NOT A STAGE MEASURAND"
# label on the TPR70 map instead of a chart (never a blank one).
HARDWARE_HAS_TPR70 = {"vaned_12mil"}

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
    """TPR70 (station 7, stage exit, r->12.06in) exists ONLY for the vaned config -- vaneless/
    tduct have no 90-degree bend model (08 Sec: 'Blocked'; P4). For those configs
    ``stage_states`` has length 1 (VanelessSpace only) and stage_PR is really the TPR30 plane
    again, so it must NOT be reported as TPR70."""
    if cfg_key != "vaned" or not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_PR"]


def _model_ttr30(model: dict) -> float | None:
    """T0 ratio at the VanelessSpace exit (station 3) -- same plane _model_tpr30 uses."""
    if not model or not model.get("stage_states"):
        return None
    t0_exit = model["stage_states"][0]["T0"]
    t0_in = model["stations"]["impeller_le"]["T0"]
    return t0_exit / t0_in


def _model_ttr70(model: dict, cfg_key: str) -> float | None:
    """T0 ratio at the EGV exit (station 7) -- vaned only, same gate as _model_tpr70."""
    if cfg_key != "vaned" or not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    t0_exit = model["stage_states"][2]["T0"]
    t0_in = model["stations"]["impeller_le"]["T0"]
    return t0_exit / t0_in


def _model_p03(model: dict) -> float | None:
    """Absolute total pressure at the station-3 plane (VanelessSpace exit), psia -- same plane
    _model_tpr30 uses, converted from the model's SI Pa to match the archive's P03 (psia)."""
    if not model or not model.get("stage_states"):
        return None
    return model["stage_states"][0]["P0"] / PA_PER_PSI


def _model_p07(model: dict, cfg_key: str) -> float | None:
    """Absolute total pressure at the station-7 plane (EGV exit), psia -- vaned only, same gate
    as _model_tpr70 (no 90-degree bend model exists for other configs)."""
    if cfg_key != "vaned" or not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_states"][2]["P0"] / PA_PER_PSI


def _model_t07(model: dict, cfg_key: str) -> float | None:
    """Absolute total temperature at the station-7 plane, deg R -- vaned only, same gate."""
    if cfg_key != "vaned" or not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_states"][2]["T0"] * K_TO_R


def _model_eta70_poly_realgas(model: dict, cfg_key: str) -> float | None:
    """stage_eta_poly_realgas -- the same real-gas polytropic quantity
    my_scripts/hecc_stage.py's own design_point_table() compares to NASA's eta_poly. This is a
    DIFFERENT definition from the archive's ETA70 (isentropic, per HECCvaned_metaData.csv:
    "Stage isentropic efficiency") -- compared here against the archive's ETAPOLY70 channel
    only, never against ETA70."""
    if cfg_key != "vaned" or not model:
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
    p07_model = _model_p07(model, cfg.key) if status == "converged" else None
    t07_model = _model_t07(model, cfg.key) if status == "converged" else None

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

    # P07/T07: station-7 absolute total pressure/temperature -- vaned tap only. On the 3
    # vaneless-family builds these ARE measured columns (the archive records them at every RDG)
    # but station 7 is NOT the stage-exit plane there -- there is no vaned diffuser/EGV, so it is
    # not the stage measurand the vaned build's number is. Marked "no_band" with that reason
    # rather than scored, exactly like TPR70/TTR70 above.
    if cfg.key == "vaned":
        channels["P07"] = _channel(
            x_true=p07_true,
            x_model=p07_model,
            band_abs=None,
            scoreable="no_band",
            why="no stated band anywhere in the sources (same status as TPR70 outside the "
            "design point)",
        )
        channels["T07"] = _channel(
            x_true=t07_true,
            x_model=t07_model,
            band_abs=None,
            scoreable="no_band",
            why="no stated band anywhere in the sources (same status as TTR70)",
        )
    else:
        channels["P07"] = _channel(
            x_true=p07_true,
            x_model=None,
            band_abs=None,
            scoreable="no_band",
            why="NOT A STAGE MEASURAND on this build -- no vaned diffuser/EGV; this tap is not "
            "the stage-exit plane the vaned build's P07 is",
        )
        channels["T07"] = _channel(
            x_true=t07_true,
            x_model=None,
            band_abs=None,
            scoreable="no_band",
            why="NOT A STAGE MEASURAND on this build -- no vaned diffuser/EGV",
        )

    # TPR70: scoreable only at the ONE design-point row (Sec 3.1); every other vaned row is
    # shown (it IS a measured channel) but with no band -- the band is quoted for one design
    # point, not per row (08 Sec 5). Non-vaned configs never have a model TPR70 at all (no bend
    # model) -- shown as measured-only.
    if cfg.key == "vaned":
        if is_design_point and tpr70_true is not None:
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
                why="band is quoted for the design point only, not per row (08 Sec 5)",
            )
    else:
        channels["TPR70"] = _channel(
            x_true=tpr70_true,
            x_model=None,
            band_abs=None,
            scoreable="no_band",
            why="no 90-degree bend model exists for this config yet (P4); "
            "TPR70 is measured but not modelled here",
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
    if cfg.key == "vaned":
        channels["TTR70"] = _channel(
            x_true=ttr70_true,
            x_model=ttr70_model,
            band_abs=None,
            scoreable="no_band",
            why="Braunscheidel's stated 2-sigma band covers TPR70 only (Sec 4.2 p.6), "
            "not TTR70 -- no band stated for this channel at any row",
        )
    else:
        channels["TTR70"] = _channel(
            x_true=ttr70_true,
            x_model=None,
            band_abs=None,
            scoreable="no_band",
            why="no vaned diffuser/EGV model exists for this config; "
            "TTR70 is measured but not modelled here",
        )

    # ETAPOLY70: model's stage_eta_poly_realgas is the SAME polytropic definition as this
    # archive channel (both real-gas polytropic) -- compared directly, still with no stated
    # band. ETA70 (isentropic) is a DIFFERENT definition and is shown measured-only, never
    # compared against a polytropic model value -- comparing across definitions without a
    # gamma-conversion is not attempted here.
    if cfg.key == "vaned":
        channels["ETAPOLY70"] = _channel(
            x_true=etapoly70_true,
            x_model=eta70poly_model,
            band_abs=None,
            scoreable="no_band",
            why="both real-gas polytropic (model stage_eta_poly_realgas vs archive "
            "ETAPOLY70) -- no stated band anywhere",
        )
    else:
        channels["ETAPOLY70"] = _channel(
            x_true=etapoly70_true,
            x_model=None,
            band_abs=None,
            scoreable="no_band",
            why="no vaned diffuser/EGV model exists for this config",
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
    }


# --------------------------------------------------------------------- HTML template
#
# Self-contained: no CDN, no external fonts, no network (constraint). Palette is the dataviz
# skill's validated 8-slot categorical set (references/palette.md), PASS on both light and dark
# surfaces (scripts/validate_palette.js) -- reused byte-for-byte from v1, never re-derived. Dark
# mode is SELECTED from the same ramps (a data-theme toggle), not an automatic flip, and also
# follows prefers-color-scheme by default (palette.md's documented pattern).
#
# Color roles on this page (fixed, never reassigned):
#   - 8 categorical slots -> the 8 hardware builds (HARDWARE_ORDER), used on filter cards.
#   - Per-speed dot color on the maps -> the SAME 8 slots, indexed by observed_speed_buckets
#     (<=8 bands always -- 7 today). A different identity axis from hardware, reusing the same
#     validated ordering rather than inventing a second ramp.
#   - Envelope hulls are NOT identity -- they are one of two fixed roles regardless of speed or
#     hardware: measured = neutral ink (--text-secondary, solid), model = --series-8 (red,
# unused by the 7 speed bands, dashed). Different colour AND different style, never
#     confusable with a speed-band dot.

CSS = """
:root {
  color-scheme: light;
  --surface-1: #fcfcfb;
  --surface-2: #f9f9f7;
  --text-primary: #0b0b0b;
  --text-secondary: #52514e;
  --text-muted: #898781;
  --gridline: #e1e0d9;
  --baseline: #c3c2b7;
  --border: rgba(11,11,11,0.10);
  --good: #0ca30c;
  --warning: #fab219;
  --serious: #ec835a;
  --critical: #d03b3b;
  --delta-good: #006300;
  --series-1: #2a78d6; /* blue */
  --series-2: #008300; /* green */
  --series-3: #e87ba4; /* magenta */
  --series-4: #eda100; /* yellow */
  --series-5: #1baf7a; /* aqua */
  --series-6: #eb6834; /* orange */
  --series-7: #4a3aa7; /* violet */
  --series-8: #e34948; /* red */
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) {
    color-scheme: dark;
    --surface-1: #1a1a19;
    --surface-2: #0d0d0d;
    --text-primary: #ffffff;
    --text-secondary: #c3c2b7;
    --text-muted: #898781;
    --gridline: #2c2c2a;
    --baseline: #383835;
    --border: rgba(255,255,255,0.10);
    --good: #0ca30c;
    --warning: #fab219;
    --serious: #ec835a;
    --critical: #d03b3b;
    --delta-good: #0ca30c;
    --series-1: #3987e5;
    --series-2: #008300;
    --series-3: #d55181;
    --series-4: #c98500;
    --series-5: #199e70;
    --series-6: #d95926;
    --series-7: #9085e9;
    --series-8: #e66767;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --surface-1: #1a1a19;
  --surface-2: #0d0d0d;
  --text-primary: #ffffff;
  --text-secondary: #c3c2b7;
  --text-muted: #898781;
  --gridline: #2c2c2a;
  --baseline: #383835;
  --border: rgba(255,255,255,0.10);
  --delta-good: #0ca30c;
  --series-1: #3987e5;
  --series-2: #008300;
  --series-3: #d55181;
  --series-4: #c98500;
  --series-5: #199e70;
  --series-6: #d95926;
  --series-7: #9085e9;
  --series-8: #e66767;
}

* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: var(--surface-2);
  color: var(--text-primary);
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  font-size: 14px;
  line-height: 1.5;
}
.mono { font-variant-numeric: tabular-nums; font-feature-settings: "tnum"; }
code, .num, td.num, .kpi-value {
  font-family: ui-monospace, "SF Mono", "Cascadia Mono", Menlo, Consolas, monospace;
}

.page {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
  max-width: 1520px;
  margin: 0 auto;
  padding: 16px;
}

.panel {
  background: var(--surface-1);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
  min-width: 0;
}
.panel h2 {
  margin: 0 0 12px 0;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-secondary);
  font-weight: 600;
}
.panel h3 {
  margin: 0 0 8px 0;
  font-size: 12px;
  color: var(--text-muted);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

/* header */
.topbar {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; padding: 4px 2px 12px 2px;
}
.topbar .title { font-size: 17px; font-weight: 700; letter-spacing: -0.01em; }
.topbar .subtitle { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.theme-toggle {
  border: 1px solid var(--border); background: var(--surface-1); color: var(--text-primary);
  border-radius: 8px; padding: 6px 10px; font-size: 12px; cursor: pointer;
}
.theme-toggle:focus-visible, button:focus-visible, select:focus-visible, a:focus-visible,
input:focus-visible {
  outline: 2px solid var(--series-1); outline-offset: 2px;
}

.banner {
  border-radius: 10px; padding: 12px 16px; font-size: 13px; font-weight: 600;
  background: color-mix(in oklab, var(--critical) 16%, var(--surface-1));
  border: 1px solid var(--critical); color: var(--text-primary);
}

/* KPI row */
.kpi-row {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px;
}
.kpi-tile {
  border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px;
  background: var(--surface-2);
}
.kpi-tile .kpi-label { font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.04em; }
.kpi-tile .kpi-value { font-size: 22px; font-weight: 700; margin-top: 2px; }
.kpi-tile .kpi-frac { font-size: 11px; color: var(--text-secondary); }
.kpi-bar { height: 4px; border-radius: 2px; background: var(--gridline); margin-top: 6px; overflow: hidden; }
.kpi-bar > span { display: block; height: 100%; background: var(--series-1); border-radius: 2px; }

/* hardware filter (Sec 1) */
.hw-row {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 10px;
}
.hw-card {
  text-align: left; cursor: pointer; border-radius: 8px; padding: 10px 12px;
  border: 1.5px solid var(--border); background: var(--surface-2); color: var(--text-primary);
  font: inherit; display: flex; flex-direction: column; gap: 4px;
}
.hw-card .hw-swatch { width: 14px; height: 14px; border-radius: 4px; }
.hw-card .hw-label { font-weight: 700; font-size: 13px; display: flex; align-items: center; gap: 6px; }
.hw-card .hw-detail { font-size: 11px; color: var(--text-secondary); }
.hw-card .hw-conv { font-size: 11px; color: var(--text-muted); }
.hw-card.active { border-color: var(--text-primary); background: color-mix(in oklab, var(--series-1) 10%, var(--surface-2)); }

/* two maps side by side */
.maps-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@media (max-width: 900px) { .maps-row { grid-template-columns: 1fr; } }
.map-not-applicable {
  border: 1px dashed var(--border); border-radius: 8px; padding: 28px 16px; text-align: center;
  color: var(--text-muted); font-size: 13px; font-weight: 600; background: var(--surface-2);
}

/* dropdowns / inputs */
.controls { display: flex; flex-wrap: wrap; gap: 12px; }
.controls label { display: block; font-size: 11px; color: var(--text-muted); margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.04em; }
.controls select {
  min-width: 260px; max-width: 100%; padding: 7px 10px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text-primary);
  font-size: 13px;
}

/* filter-by-settings (Sec 6) */
.filter-group { margin-bottom: 14px; }
.filter-group .filter-title { font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 6px; font-weight: 600; }
.filter-opts { display: flex; flex-wrap: wrap; gap: 6px 12px; }
.filter-opt { display: flex; align-items: center; gap: 5px; font-size: 12.5px; }
.filter-opt input[type="checkbox"] { margin: 0; }
.filter-opt .fo-swatch { width: 10px; height: 10px; border-radius: 3px; flex: none; }
.filter-count { font-size: 12.5px; font-weight: 700; margin-top: 4px; }
.filter-steady { display: flex; align-items: flex-start; gap: 8px; font-size: 12px; color: var(--text-secondary); }
.filter-steady input { margin-top: 3px; }

/* legend */
.legend-item { display: flex; gap: 8px; margin-bottom: 10px; font-size: 12.5px; color: var(--text-secondary); }
.legend-item b { color: var(--text-primary); }
.swatch { width: 12px; height: 12px; border-radius: 3px; flex: none; margin-top: 2px; }

/* chart */
.chart-wrap { position: relative; }
svg.chart { width: 100%; height: 320px; display: block; overflow: visible; }
.axis-label { fill: var(--text-muted); font-size: 10px; }
.gridline { stroke: var(--gridline); stroke-width: 1; }
.axisline { stroke: var(--baseline); stroke-width: 1; }
.mark-measured { fill-opacity: 1; }
.mark-model { fill: none; stroke-width: 1.6; }
.mark-selected { stroke: var(--text-primary); stroke-width: 2.4; }
.hull-measured { fill: color-mix(in oklab, var(--text-secondary) 8%, transparent); stroke: var(--text-secondary); stroke-width: 2; }
.hull-model { fill: color-mix(in oklab, var(--series-8) 10%, transparent); stroke: var(--series-8); stroke-width: 2; stroke-dasharray: 6 4; }
.tooltip {
  position: absolute; pointer-events: none; background: var(--surface-1);
  border: 1px solid var(--border); border-radius: 6px; padding: 6px 8px; font-size: 11.5px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.18); display: none; white-space: nowrap; z-index: 5;
}
.chart-legend { display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 8px; font-size: 11.5px; color: var(--text-secondary); }
.chart-legend .item { display: flex; align-items: center; gap: 5px; }
.chart-legend .dot { width: 9px; height: 9px; border-radius: 50%; }
.chart-legend .ring { width: 9px; height: 9px; border-radius: 50%; border: 1.6px solid currentColor; background: transparent; }
.chart-legend .line { width: 16px; height: 0; border-top: 2px solid currentColor; }
.chart-legend .dashed-line { width: 16px; height: 0; border-top: 2px dashed currentColor; }
.sparsity-note { font-size: 11.5px; color: var(--text-muted); margin-top: 6px; font-weight: 600; }

/* 2x2 mission grid (Sec 3-5): x-section top-left, cycle point top-right,
   table bottom-left, filters bottom-right */
/* Master-detail (Sec 3-4): x-section (detail) stays visible beside the point selector
   (master) -- selecting a different hardware/point must never require scrolling a full
   screen to see the effect (the #1 usability complaint on v2). Both panes share ONE fixed
   viewing height; the master list scrolls internally, the detail redraws in place. Cycle
   point detail + filters sit in a second row below, out of the way of that pairing. */
.mission-grid {
  display: grid; grid-template-columns: 1.35fr 1fr; grid-template-rows: auto auto; gap: 16px;
}
@media (max-width: 1100px) { .mission-grid { grid-template-columns: 1fr; } }

.master-detail-row {
  display: grid; grid-template-columns: 1.3fr 1fr; gap: 16px; align-items: start;
}
@media (max-width: 1100px) { .master-detail-row { grid-template-columns: 1fr; } }
.master-detail-row .panel { height: 100%; display: flex; flex-direction: column; min-height: 0; }
.master-detail-row .table-scroll { max-height: 600px; }

/* x-section */
.xsection-wrap { position: relative; }
svg.xsection { width: 100%; height: 600px; display: block; }
.xs-hub-shroud { fill: color-mix(in oklab, var(--series-1) 6%, transparent); stroke: none; }
.xs-hub-line, .xs-shroud-line { fill: none; stroke: var(--text-secondary); stroke-width: 1.8; }
.xs-centerline { stroke: var(--baseline); stroke-width: 1; stroke-dasharray: 3 3; }
.xs-pin { fill: var(--text-primary); stroke: var(--surface-1); stroke-width: 1.5; }
.xs-leader { stroke: var(--text-muted); stroke-width: 1; fill: none; }
.xs-box { fill: var(--surface-1); stroke-width: 1.4; rx: 6; }
.xs-box-bc { stroke: var(--good); }
.xs-box-cmp { stroke: var(--series-1); }
.xs-box-title { font-size: 10.5px; font-weight: 700; }
.xs-box-title-bc { fill: var(--good); }
.xs-box-title-cmp { fill: var(--series-1); }
.xs-box-row { font-size: 10px; fill: var(--text-primary); font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
.xs-box-row-muted { fill: var(--text-muted); }
.xs-inline-label { font-size: 11.5px; fill: var(--text-secondary); }
.xs-exception { fill: var(--critical); font-weight: 700; }
/* honesty badges inside x-section callouts -- the same discipline as the table's
   score-* classes, rendered as SVG tspans (never a raw exception dump inline) */
.xs-badge { font-size: 9px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.02em; }
.xs-badge-notconverged { fill: var(--critical); cursor: help; }
.xs-badge-imposed { fill: var(--good); font-weight: 600; text-transform: none; }
.xs-badge-derived { fill: var(--text-muted); font-weight: 600; text-transform: none; font-style: italic; }
.xs-badge-nsm { fill: var(--text-muted); font-weight: 700; }
.xs-badge-muted { fill: var(--text-muted); font-weight: 600; text-transform: none; }
.xs-legend { font-size: 11px; color: var(--text-secondary); margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px 16px; }
.xs-legend b { color: var(--text-primary); }

/* tables */
table { border-collapse: collapse; width: 100%; font-size: 12.5px; }
th, td { padding: 5px 8px; border-bottom: 1px solid var(--gridline); text-align: left; white-space: nowrap; }
th { color: var(--text-muted); font-weight: 600; font-size: 11px; text-transform: uppercase; letter-spacing: 0.03em; position: sticky; top: 0; background: var(--surface-1); }
td.num, th.num { text-align: right; }
tr.row-selected td { background: color-mix(in oklab, var(--series-1) 14%, transparent); }
tr.row-grey td { color: var(--text-muted); }
tr.js-hidden { display: none; }
tr:hover td { background: color-mix(in oklab, var(--text-primary) 5%, transparent); cursor: pointer; }
.table-scroll { overflow-x: auto; max-height: 420px; overflow-y: auto; border: 1px solid var(--border); border-radius: 8px; }
.table-empty-state { display: none; padding: 24px; text-align: center; color: var(--text-muted); font-size: 13px; font-weight: 600; }

.badge {
  display: inline-block; padding: 1px 7px; border-radius: 999px; font-size: 10.5px; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.03em;
}
.badge-converged { background: color-mix(in oklab, var(--good) 22%, transparent); color: var(--good); }
.badge-choked { background: color-mix(in oklab, var(--warning) 30%, transparent); color: #8a5a00; }
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) .badge-choked { color: #ffd479; }
}
:root[data-theme="dark"] .badge-choked { color: #ffd479; }
.badge-not_converged { background: color-mix(in oklab, var(--serious) 26%, transparent); color: var(--serious); }
.badge-error { background: color-mix(in oklab, var(--critical) 22%, transparent); color: var(--critical); }

.score-yes { color: var(--good); font-weight: 700; }
.score-diagnostic_only { color: var(--text-muted); }
.score-no_band { color: var(--text-muted); font-style: italic; }
.score-derived { color: var(--text-muted); font-style: italic; text-decoration: line-through; }
.score-refused { color: var(--critical); font-style: italic; }

dl.details-grid { display: grid; grid-template-columns: max-content 1fr; gap: 4px 12px; margin: 0; font-size: 12px; }
dl.details-grid dt { color: var(--text-muted); }
dl.details-grid dd { margin: 0; }
.flag { color: var(--warning); font-weight: 700; }

.loss-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.loss-cols table td.num { text-align: right; }

details > summary { cursor: pointer; font-size: 12px; color: var(--text-secondary); padding: 4px 0; }
.cycle-point-body { max-height: 640px; overflow-y: auto; }
"""


def _esc(s) -> str:
    if s is None:
        return ""
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _fnum(x, digits=3) -> str:
    if x is None:
        return "&mdash;"
    return f"{x:.{digits}f}"


def _fpct(x, digits=2) -> str:
    if x is None:
        return "&mdash;"
    return f"{x:+.{digits}f}%"


SERIES_VARS = [f"var(--series-{i})" for i in range(1, 9)]


def render_topbar(ctx: dict) -> str:
    mismatch_html = ""
    if ctx["baseline_from"] and ctx["ledger_mismatch"]:
        mismatch_html = (
            '<div class="banner">&#9888; COEFFICIENT LEDGER MISMATCH: '
            f"<code>{_esc(ctx['generated_from'])}</code> and "
            f"<code>{_esc(ctx['baseline_from'])}</code> were solved under DIFFERENT "
            "frozen coefficient sets. A comparison across two coefficient sets is a "
            "DIFFERENT claim from a comparison across two geometries -- every &Delta;-of-&Delta; "
            "below reflects BOTH a possible model change AND a possible input change. "
            "(Sec 3.6)</div>"
        )
    elif ctx["baseline_from"]:
        mismatch_html = (
            '<div class="banner" style="background: color-mix(in oklab, var(--good) 14%, var(--surface-1)); '
            'border-color: var(--good);">Ledger check: baseline and candidate share the same frozen '
            "coefficient set. &Delta;-of-&Delta; reflects a pure model/input change. (Sec 3.6)</div>"
        )
    return f"""
    <div class="topbar">
      <div>
        <div class="title">HECC archive campaign &mdash; scorecard</div>
        <div class="subtitle mono">source: {_esc(ctx["generated_from"])}
        {" &middot; baseline: " + _esc(ctx["baseline_from"]) if ctx["baseline_from"] else ""}
        &middot; ledger {_esc((ctx["ledger_hash"] or "n/a"))[:12]}</div>
      </div>
      <button class="theme-toggle" id="themeToggle" type="button">Toggle dark / light</button>
    </div>
    {mismatch_html}
    """


def render_kpis(kpis: dict) -> str:
    def tile(label, b):
        n_tot = b["n_total"]
        n_conv = b["n_converged"]
        frac = (n_conv / n_tot * 100) if n_tot else 0.0
        return f"""
        <div class="kpi-tile">
          <div class="kpi-label">{_esc(label)}</div>
          <div class="kpi-value">{n_conv}/{n_tot} <span style="font-size:12px;color:var(--text-muted);">({frac:.0f}%)</span></div>
          <div class="kpi-frac">choked {b["n_choked"]} &middot; not-conv {b["n_not_converged"]} &middot; error {b["n_error"]}</div>
          <div class="kpi-bar"><span style="width:{frac:.1f}%"></span></div>
        </div>"""

    tiles = [tile("Overall (574 manifest rows)", kpis["overall"])]
    for key in CONFIG_ORDER:
        b = kpis["by_config"].get(key)
        if not b:
            continue
        tiles.append(tile(b["label"], b))
    return f'<div class="kpi-row">{"".join(tiles)}</div>'


def render_hardware_filter(ctx: dict) -> str:
    cards = []
    for i, hw in enumerate(ctx["hardware_builds"]):
        color = SERIES_VARS[i % 8]
        clr_txt = (
            f"mean {hw['mean_clearance_mil']:.3f} mil ({_esc(hw['clearance_convention'])})"
            if hw["mean_clearance_mil"] is not None
            else "clearance unknown"
        )
        tpr70_txt = (
            "TPR30 + TPR70 maps" if hw["has_tpr70"] else "TPR30 map only (no vaned diffuser/EGV)"
        )
        cards.append(
            f"""<button type="button" class="hw-card" data-hw-key="{_esc(hw["key"])}">
              <span class="hw-label"><span class="hw-swatch" style="background:{color}"></span>{_esc(hw["label"])}</span>
              <span class="hw-detail">{clr_txt}</span>
              <span class="hw-detail">{_esc(tpr70_txt)} &middot; b3={hw["b3_in"]:.3f} in</span>
              <span class="hw-conv">{hw["n_converged"]}/{hw["n_total"]} converged</span>
            </button>"""
        )
    return f"""
    <div class="panel">
      <h2>1. Hardware filter &mdash; config &times; clearance = the physical build</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">Three different
      "12 mil" conventions exist in this archive and are NOT the same gap: vaned mean 10.552 mil,
      BMI mean 10.821 mil, tduct mean &asymp;12.0 mil (13.8% apart). Each card shows its build's
      REAL mean clearance, not the nominal label.</p>
      <div class="hw-row" id="hwRow">{"".join(cards)}</div>
    </div>
    """


def render_maps_panel() -> str:
    return """
    <div class="panel">
      <h2>2. Envelope and impeller map &mdash; measured vs model, for the selected hardware</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">Envelope = the
      OUTLINE of the extreme points a build actually reached (convex hull). Measured hull:
      neutral, solid. Model hull: red, dashed. The model hull is NEVER smoothed or extrapolated
      to look more complete than it is -- a small dashed blob inside a big solid one is the
      finding, not a bug.</p>
      <div class="maps-row">
        <div>
          <h3>mdot_c vs TPR30</h3>
          <div class="chart-wrap">
            <div id="map30Wrap"></div>
            <div id="map30Tooltip" class="tooltip"></div>
          </div>
          <div id="map30Legend" class="chart-legend"></div>
          <div id="map30Sparsity" class="sparsity-note"></div>
        </div>
        <div>
          <h3>mdot_c vs TPR70</h3>
          <div id="map70NotApplicable" class="map-not-applicable" style="display:none;">
            NOT A STAGE MEASURAND &mdash; this build has no vaned diffuser or EGV
          </div>
          <div id="map70Chart">
            <div class="chart-wrap">
              <div id="map70Wrap"></div>
              <div id="map70Tooltip" class="tooltip"></div>
            </div>
            <div id="map70Legend" class="chart-legend"></div>
            <div id="map70Sparsity" class="sparsity-note"></div>
          </div>
        </div>
      </div>
    </div>
    """


def render_xsection_panel() -> str:
    return """
    <div class="panel">
      <h2>4. The impeller x-section &mdash; detail (click a point at right)</h2>
      <div class="xsection-wrap">
        <div id="xsectionWrap"></div>
      </div>
      <div class="xs-legend">
        <div><span style="color:var(--good);font-weight:700;">green</span> = imposed BC (input, not validated)</div>
        <div><b>IMPOSED</b> = conserved through the machine, not a per-station measurement</div>
        <div><b>DERIVED</b> = computed from another channel, not an independent tap</div>
        <div><b>NOT A STAGE MEASURAND</b> = no vaned diffuser/EGV on this build</div>
        <div><b style="color:var(--critical);">NOT CONVERGED</b> = hover for the solver exception, full text also below</div>
        <div>&Delta; = true &minus; model, always</div>
      </div>
    </div>
    """


def render_cycle_point_panel() -> str:
    return """
    <div class="panel">
      <h2>5. Cycle point &mdash; raw archive channels + full model state</h2>
      <div class="cycle-point-body">
        <div id="runDetails"></div>
        <div id="rawData" style="margin-top:8px;"></div>
      </div>
    </div>
    """


def render_filter_panel(ctx: dict) -> str:
    arch_opts = "".join(
        f"""<label class="filter-opt"><input type="checkbox" class="f-arch" value="{_esc(k)}" checked>
        <span class="fo-swatch" style="background:{SERIES_VARS[i % 8]}"></span>{_esc(k)}</label>"""
        for i, k in enumerate(CONFIG_ORDER)
    )
    speed_opts = "".join(
        f"""<label class="filter-opt"><input type="checkbox" class="f-speed" value="{s:.0f}" checked>
        {s:.0f}% Nc</label>"""
        for s in ctx["speed_buckets"]
    )
    clr_opts = "".join(
        f"""<label class="filter-opt"><input type="checkbox" class="f-clr" value="{c:.0f}" checked>
        {c:.0f} mil</label>"""
        for c in ctx["clearance_buckets"]
    )
    return f"""
    <div class="panel">
      <h2>6. Filter by settings</h2>
      <div class="filter-group">
        <div class="filter-title">Architecture</div>
        <div class="filter-opts">{arch_opts}</div>
      </div>
      <div class="filter-group">
        <div class="filter-title">Corrected speed (nearest 5%, computed from NC)</div>
        <div class="filter-opts">{speed_opts}</div>
      </div>
      <div class="filter-group">
        <div class="filter-title">Clearance (nominal, mil)</div>
        <div class="filter-opts">{clr_opts}</div>
      </div>
      <div class="filter-group">
        <div class="filter-title">Steady states only</div>
        <label class="filter-steady">
          <input type="checkbox" id="steadyToggle" checked>
          <span><b>ON and satisfied -- all 574 archive points are steady-state (DFLAG=1).</b>
          "Steady-state speedline recording" holds for every manifest row in every one of the 6
          source files (HECC Data Read-Me.pdf Table 3 p.14 / Table 9 p.19): NASA pre-filtered
          transients at acquisition (Braunscheidel 2015: 2-min dwell, 20-scan average per point).
          Toggling this off has zero effect -- all 574 rows shown either way -- because there are
          no non-steady rows in this archive to reveal; that null result IS the honest answer,
          left interactive rather than disabled so it can be checked. A per-row <code>UFLAG</code> ("unsteady
          data flag") column exists and varies (-1/0/1) on the vaned build only, but its values
          are <b># UNVERIFIED</b> &mdash; the Read-Me never defines them anywhere (checked: zero
          occurrences of "UFLAG" in the full extracted text) &mdash; <code>UFLAG</code> is
          campaign-correlated, NOT the steady flag, and this project does not wire a toggle to a
          channel it cannot interpret.</span>
        </label>
      </div>
      <div class="filter-count" id="filterCount"></div>
      <h3 style="margin-top:14px;">How to read this page</h3>
      <div class="legend-item"><b>&Delta; = true &minus; model.</b> Always. Positive &Delta; &rArr; the model UNDER-predicts.</div>
      <div class="legend-item"><b>k = |&Delta;| / band.</b> k&gt;1 &rArr; outside the instrument. k is meaningless where no
        band is stated &mdash; those rows are greyed and cannot be scored.</div>
      <div class="legend-item"><span class="score-yes">&#9679;</span> <b>scoreable = yes</b>: has a stated 2&sigma; band with
        a stated coverage factor. Only stage TPR70 at ONE design-point row qualifies.</div>
      <div class="legend-item"><span class="score-no_band">&#9675;</span> <b>no band</b>: measured but not scoreable here.</div>
      <div class="legend-item"><span class="score-derived">&#9675;</span> <b>derived</b>: ETA30 is computed FROM TPR30, not
        an independent measurement &mdash; refused, never scored beside TPR30.</div>
      <div class="legend-item"><b>Internal vs parasitic losses</b> are listed separately and NEVER summed (CLAUDE.md rule 6).</div>
      <div class="legend-item"><b>Grey table row</b> &rArr; not scoreable, hover/expand for why.</div>
    </div>
    """


def render_cfd_table(cfd_rows: list[dict]) -> str:
    rows_html = []
    for r in cfd_rows:
        if r.get("unavailable_reason"):
            rows_html.append(
                f"<tr class='row-grey'><td>{_esc(r['reference'])}</td><td colspan='4'>"
                f"UNAVAILABLE &mdash; {_esc(r['unavailable_reason'])}</td></tr>"
            )
            continue
        rows_html.append(
            f"<tr><td>{_esc(r['reference'])}</td><td>{_esc(r['geometry'])}</td>"
            f"<td>{_esc(r['thermal_state'])}</td><td>{_esc(r['config'])}</td>"
            f"<td class='num'>{_fpct(r['error_pct'])}</td></tr>"
        )
    return f"""
    <div class="panel">
      <h2>CFD / meanline reference rows (Sec 3.2)</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">A CFD error quoted without its
      geometry and thermal state is not a number. NASA's 1.90% (Part 1 Table 3) is the AS-MANUFACTURED,
      COLD case; on the DESIGN-INTENT, HOT geometry we actually model, NASA's own CFD misses by &approx;4.9%.</p>
      <div class="table-scroll"><table>
        <thead><tr><th>reference</th><th>geometry</th><th>thermal state</th><th>config</th><th class="num">error on stage PR</th></tr></thead>
        <tbody>{"".join(rows_html)}</tbody>
      </table></div>
    </div>
    """


def render_slope_panel(slope: dict) -> str:
    def fit_row(label, fit):
        if fit is None:
            return f"<tr><td>{label}</td><td colspan='4' class='score-refused'>REFUSED &mdash; see note</td></tr>"
        return (
            f"<tr><td>{label}</td><td class='num'>{_fpct(fit['pct_per_mil'])}</td>"
            f"<td class='num'>{_fnum(fit['r2'], 3)}</td><td class='num'>{fit['n']}</td></tr>"
        )

    refusal_note = ""
    if slope["refused"]:
        refusal_note = (
            f'<p class="flag" style="font-size:12.5px;">REFUSED: only {slope["n_used"]}/{slope["n_total"]} '
            f"({slope['convergence_fraction'] * 100:.0f}%) of this band's rows converged &mdash; below the stated "
            f"{slope['refusal_threshold'] * 100:.0f}% threshold. A slope through the survivors of this failure rate "
            "is a survivorship artefact, not a measurement. The model is at its WORST exactly at the speed line "
            "this slope needs.</p>"
        )
    return f"""
    <div class="panel">
      <h2>Clearance sensitivity slope &mdash; {_esc(slope["config_key"])} (Sec 3.1/2a)</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">{_esc(slope["method"])}, band {_esc(slope["band"])}.
      Quote the slope, never its third digit &mdash; R&sup2; and n travel with it so a reader can judge that.
      n_used/n_total is printed beside every slope (Sec 2a item 3); a slope fit below
      {slope["refusal_threshold"] * 100:.0f}% convergence is REFUSED outright (Sec 2a item 4), never shown with an asterisk.</p>
      <div class="table-scroll"><table>
        <thead><tr><th></th><th class="num">slope (%/mil)</th><th class="num">R&sup2;</th><th class="num">n</th></tr></thead>
        <tbody>
          {fit_row("measured", slope["measured"])}
          {fit_row(f"model (used {slope['n_used']}/{slope['n_total']})", slope["model"])}
        </tbody>
      </table></div>
      {refusal_note}
    </div>
    """


STATUS_LABEL = {
    "converged": "converged",
    "choked": "choked",
    "not_converged": "not-conv",
    "error": "error",
}


def render_case_table(cases: list[dict]) -> str:
    rows = []
    for c in cases:
        tpr70 = c["channels"]["TPR70"]
        tpr30 = c["channels"]["TPR30"]
        grey = "row-grey" if c["status"] != "converged" else ""
        dp_flag = (
            ' <span class="flag" title="design-point band applies here">&#9733;</span>'
            if c["is_design_point"]
            else ""
        )
        speed_attr = f"{c['speed_bucket']:.0f}" if c["speed_bucket"] is not None else ""
        clr_attr = (
            f"{c['clearance_bucket_mil']:.0f}" if c["clearance_bucket_mil"] is not None else ""
        )
        rows.append(
            f"<tr class='{grey}' data-case-id='{_esc(c['case_id'])}' "
            f"data-hw-key='{_esc(c['hardware_key'])}' data-config='{_esc(c['config_key'])}' "
            f"data-speed='{speed_attr}' data-clearance='{clr_attr}'>"
            f"<td>{_esc(c['hardware_label'])}</td>"
            f"<td>{_esc(c['config_key'])}</td>"
            f"<td class='num'>{_esc(c['RDG'])}{dp_flag}</td>"
            f"<td class='num'>{_fnum(c['NC'], 1)}</td>"
            f"<td class='num'>{_fnum(c['MDOTC'], 2)}</td>"
            f"<td><span class='badge badge-{c['status']}'>{STATUS_LABEL[c['status']]}</span></td>"
            f"<td class='num'>{_fnum(tpr30['x_true'])}</td>"
            f"<td class='num'>{_fnum(tpr30['x_model'])}</td>"
            f"<td class='num'>{_fnum(tpr30['delta'])}</td>"
            f"<td class='score-{tpr30['scoreable']}'>{tpr30['scoreable']}</td>"
            f"<td class='num'>{_fnum(tpr70['x_true'])}</td>"
            f"<td class='num'>{_fnum(tpr70['x_model'])}</td>"
            f"<td class='num'>{_fnum(tpr70['delta'])}</td>"
            f"<td class='score-{tpr70['scoreable']}'>{tpr70['scoreable']}</td>"
            "</tr>"
        )
    return f"""
    <div class="panel">
      <h2>3. Point selector &mdash; master list, every manifest row (574), never omitted (Sec 2a item 2)</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">Click a row to select it as the
      mission point. The x-section (detail) at left updates <b>in place</b> &mdash; no scrolling needed to see
      the effect of a selection; this list and the x-section are always co-visible. Non-converged rows ARE
      selectable -- the x-section then shows a compact NOT CONVERGED badge, and the full exception in the
      Cycle Point panel below. Sign convention: &Delta; = true &minus; model, always. &#9733; marks the ONE row
      the TPR70 design-point band applies to. This table is never filtered away by the hardware selection
      above; the filter panel below narrows it.</p>
      <div class="table-scroll">
        <table id="caseTable">
          <thead><tr>
            <th>hardware</th><th>config</th><th class="num">RDG</th><th class="num">NC%</th><th class="num">MDOTC</th><th>status</th>
            <th class="num">TPR30 true</th><th class="num">TPR30 model</th><th class="num">&Delta;30</th><th>scoreable?</th>
            <th class="num">TPR70 true</th><th class="num">TPR70 model</th><th class="num">&Delta;70</th><th>scoreable?</th>
          </tr></thead>
          <tbody>{"".join(rows)}</tbody>
        </table>
        <div class="table-empty-state" id="tableEmptyState">No rows for this combination.</div>
      </div>
    </div>
    """


JS = """
const DATA = __DATA_JSON__;

function fmt(x, d) { if (x === null || x === undefined) return '-'; return Number(x).toFixed(d === undefined ? 3 : d); }
function fpct(x, d) { if (x === null || x === undefined) return '-'; return (x >= 0 ? '+' : '') + Number(x).toFixed(d===undefined?2:d) + '%'; }

// ---- theme toggle: SELECTED, not an automatic flip (dataviz palette.md) ----
(function initTheme() {
  const btn = document.getElementById('themeToggle');
  const root = document.documentElement;
  const saved = localStorage.getItem('scorecard-theme');
  if (saved) root.setAttribute('data-theme', saved);
  btn.addEventListener('click', () => {
    const cur = root.getAttribute('data-theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const curEffective = cur || (prefersDark ? 'dark' : 'light');
    const next = curEffective === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    localStorage.setItem('scorecard-theme', next);
  });
})();

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#888';
}
function hwColor(key) {
  const idx = DATA.hardware_order.indexOf(key);
  return idx >= 0 ? cssVar(`--series-${(idx % 8) + 1}`) : cssVar('--text-muted');
}
function speedColor(speed) {
  const idx = DATA.speed_buckets.indexOf(speed);
  return idx >= 0 ? cssVar(`--series-${(idx % 8) + 1}`) : cssVar('--text-muted');
}
const MEASURED_HULL_COLOR = () => cssVar('--text-secondary');
const MODEL_HULL_COLOR = () => cssVar('--series-8');

// ---------------------------------------------------------------- state
let selectedHardware = null;
let selectedCaseId = null;
let filterState = { archs: new Set(), speeds: new Set(), clearances: new Set() };

function initFilterDefaults() {
  document.querySelectorAll('.f-arch').forEach(cb => filterState.archs.add(cb.value));
  document.querySelectorAll('.f-speed').forEach(cb => filterState.speeds.add(Number(cb.value)));
  document.querySelectorAll('.f-clr').forEach(cb => filterState.clearances.add(Number(cb.value)));
}

// ---------------------------------------------------------------- convex hull
// Monotone-chain convex hull -- the "envelope" IS the outline of the extreme points, computed,
// never eyeballed or smoothed toward completeness.
function convexHull(points) {
  const pts = points.slice().sort((a, b) => a.x - b.x || a.y - b.y);
  if (pts.length < 3) return pts;
  const cross = (o, a, b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const lower = [];
  for (const p of pts) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
    lower.push(p);
  }
  const upper = [];
  for (let i = pts.length - 1; i >= 0; i--) {
    const p = pts[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
    upper.push(p);
  }
  upper.pop();
  lower.pop();
  return lower.concat(upper);
}

// ---------------------------------------------------------------- filters (table + maps)
function rowPasses(el) {
  const cfg = el.dataset.config;
  const spd = el.dataset.speed === '' ? null : Number(el.dataset.speed);
  const clr = el.dataset.clearance === '' ? null : Number(el.dataset.clearance);
  if (filterState.archs.size && cfg && !filterState.archs.has(cfg)) return false;
  if (filterState.speeds.size && spd !== null && !filterState.speeds.has(spd)) return false;
  if (filterState.clearances.size && clr !== null && !filterState.clearances.has(clr)) return false;
  return true;
}
function pointPasses(p) {
  if (filterState.archs.size && p.config_key && !filterState.archs.has(p.config_key)) return false;
  if (filterState.speeds.size && p.speed_bucket !== null && p.speed_bucket !== undefined &&
      !filterState.speeds.has(p.speed_bucket)) return false;
  if (filterState.clearances.size && p.clearance_bucket_mil !== null && p.clearance_bucket_mil !== undefined &&
      !filterState.clearances.has(p.clearance_bucket_mil)) return false;
  return true;
}

function applyTableFilter() {
  const rows = document.querySelectorAll('#caseTable tbody tr');
  let visible = 0;
  rows.forEach(tr => {
    const ok = rowPasses(tr);
    tr.classList.toggle('js-hidden', !ok);
    if (ok) visible++;
  });
  document.getElementById('filterCount').textContent = `${visible} of ${rows.length} rows`;
  document.getElementById('tableEmptyState').style.display = visible === 0 ? 'block' : 'none';
}

function onFilterChange() {
  filterState.archs = new Set(Array.from(document.querySelectorAll('.f-arch:checked')).map(cb => cb.value));
  filterState.speeds = new Set(Array.from(document.querySelectorAll('.f-speed:checked')).map(cb => Number(cb.value)));
  filterState.clearances = new Set(Array.from(document.querySelectorAll('.f-clr:checked')).map(cb => Number(cb.value)));
  applyTableFilter();
  drawMaps(selectedHardware, selectedCaseId);
}

// ---------------------------------------------------------------- hardware filter (Sec 1)
function onHardwareCardClick(key) {
  setHardware(key);
  const group = DATA.map_points.filter(p => p.hardware_key === key);
  const dp = group.find(p => p.is_design_point) || group[0];
  if (dp) selectCase(dp.case_id);
}

function setHardware(key) {
  selectedHardware = key;
  document.querySelectorAll('.hw-card').forEach(el => {
    el.classList.toggle('active', el.dataset.hwKey === key);
  });
  drawMaps(key, selectedCaseId);
}

document.addEventListener('DOMContentLoaded', () => {
  initFilterDefaults();
  document.querySelectorAll('.hw-card').forEach(el => {
    el.addEventListener('click', () => onHardwareCardClick(el.dataset.hwKey));
  });
  document.querySelectorAll('.f-arch, .f-speed, .f-clr').forEach(cb => {
    cb.addEventListener('change', onFilterChange);
  });
  applyTableFilter();

  document.querySelectorAll('#caseTable tbody tr').forEach(tr => {
    tr.addEventListener('click', () => {
      const id = tr.getAttribute('data-case-id');
      setHardware(tr.dataset.hwKey);
      selectCase(id);
    });
  });

  const firstHw = (DATA.hardware_builds[0] || {}).key;
  if (firstHw) onHardwareCardClick(firstHw);
});

function highlightTableRow(caseId) {
  document.querySelectorAll('#caseTable tr.row-selected').forEach(tr => tr.classList.remove('row-selected'));
  const tr = document.querySelector(`#caseTable tr[data-case-id="${CSS.escape(caseId)}"]`);
  if (tr) { tr.classList.add('row-selected'); tr.scrollIntoView({block: 'center', behavior: 'smooth'}); }
}

function selectCase(caseId) {
  selectedCaseId = caseId;
  const c = DATA.cases[caseId];
  if (!c) return;
  renderRunDetails(c);
  renderRawData(c);
  highlightTableRow(caseId);
  buildXSection(c);
  drawMaps(selectedHardware, caseId);
}

// ---------------------------------------------------------------- the two maps (Sec 2)
function drawOneMap(channelKey, ids, hardwareKey, selectedId) {
  const wrap = document.getElementById(ids.wrap);
  const trueKey = channelKey + '_true', modelKey = channelKey + '_model';
  const pts = DATA.map_points.filter(p => p.hardware_key === hardwareKey && pointPasses(p));
  const measured = pts.filter(p => p[trueKey] !== null && p[trueKey] !== undefined && p.MDOTC !== null && p.MDOTC !== undefined);
  const modelPts = pts.filter(p => p[modelKey] !== null && p[modelKey] !== undefined && p.MDOTC !== null && p.MDOTC !== undefined);

  if (!measured.length && !modelPts.length) {
    wrap.innerHTML = '<p style="color:var(--text-muted);font-size:12.5px;padding:24px 0;text-align:center;">No rows for this combination.</p>';
    document.getElementById(ids.legend).innerHTML = '';
    document.getElementById(ids.sparsity).textContent = '';
    return;
  }

  const W = 520, H = 300, M = { l: 54, r: 16, t: 14, b: 34 };
  const xsAll = pts.map(p => p.MDOTC).filter(v => v !== null && v !== undefined);
  const ysAll = measured.map(p => p[trueKey]).concat(modelPts.map(p => p[modelKey]));
  const xMin = Math.min(...xsAll), xMax = Math.max(...xsAll);
  const yMin = Math.min(...ysAll), yMax = Math.max(...ysAll);
  const xPad = (xMax - xMin) * 0.06 || 1, yPad = (yMax - yMin) * 0.10 || 0.1;
  const x0 = xMin - xPad, x1 = xMax + xPad, y0 = yMin - yPad, y1 = yMax + yPad;
  const sx = v => M.l + (v - x0) / (x1 - x0) * (W - M.l - M.r);
  const sy = v => H - M.b - (v - y0) / (y1 - y0) * (H - M.t - M.b);

  let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${channelKey} map, ${hardwareKey}">`;
  const nY = 5;
  for (let i = 0; i <= nY; i++) {
    const yv = y0 + (y1 - y0) * i / nY;
    svg += `<line class="gridline" x1="${M.l}" x2="${W - M.r}" y1="${sy(yv)}" y2="${sy(yv)}" />`;
    svg += `<text class="axis-label" x="${M.l - 6}" y="${sy(yv) + 3}" text-anchor="end">${yv.toFixed(2)}</text>`;
  }
  svg += `<line class="axisline" x1="${M.l}" x2="${W - M.r}" y1="${H - M.b}" y2="${H - M.b}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${M.l}" y1="${M.t}" y2="${H - M.b}" />`;
  const nX = 4;
  for (let i = 0; i <= nX; i++) {
    const xv = x0 + (x1 - x0) * i / nX;
    svg += `<text class="axis-label" x="${sx(xv)}" y="${H - M.b + 16}" text-anchor="middle">${xv.toFixed(1)}</text>`;
  }
  svg += `<text class="axis-label" x="${(M.l + W - M.r) / 2}" y="${H - 4}" text-anchor="middle">corrected mass flow, lbm/s</text>`;
  svg += `<text class="axis-label" transform="translate(12 ${(M.t + H - M.b) / 2}) rotate(-90)" text-anchor="middle">${channelKey.toUpperCase()}</text>`;

  // envelopes: convex hull of the EXTREME points actually reached, never smoothed toward
  // completeness. Fixed roles regardless of speed: measured = neutral solid, model = red dashed.
  const measuredHullPts = measured.map(p => ({ x: p.MDOTC, y: p[trueKey], case_id: p.case_id }));
  const modelHullPts = modelPts.filter(p => p.status === 'converged').map(p => ({ x: p.MDOTC, y: p[modelKey], case_id: p.case_id }));
  function hullShape(hullPts, cls) {
    const hull = convexHull(hullPts);
    if (hull.length >= 3) {
      return `<polygon class="${cls}" points="${hull.map(p => sx(p.x) + ',' + sy(p.y)).join(' ')}" />`;
    }
    if (hull.length === 2) {
      return `<line class="${cls}" x1="${sx(hull[0].x)}" y1="${sy(hull[0].y)}" x2="${sx(hull[1].x)}" y2="${sy(hull[1].y)}" />`;
    }
    return '';
  }
  svg += hullShape(measuredHullPts, 'hull-measured');
  svg += hullShape(modelHullPts, 'hull-model');

  for (const p of measured) {
    const color = speedColor(p.speed_bucket);
    const sel = p.case_id === selectedId ? ' mark-selected' : '';
    svg += `<circle class="mark-measured${sel}" cx="${sx(p.MDOTC)}" cy="${sy(p[trueKey])}" r="4" fill="${color}" data-case="${p.case_id}" data-kind="measured" data-y="${trueKey}" />`;
  }
  for (const p of modelPts) {
    const color = speedColor(p.speed_bucket);
    const sel = p.case_id === selectedId ? ' mark-selected' : '';
    svg += `<circle class="mark-model${sel}" cx="${sx(p.MDOTC)}" cy="${sy(p[modelKey])}" r="4" stroke="${color}" data-case="${p.case_id}" data-kind="model" data-y="${modelKey}" />`;
  }
  svg += `</svg>`;
  wrap.innerHTML = svg;

  document.getElementById(ids.sparsity).textContent =
    `${modelPts.length} model points shown of ${measured.length} measured (rig) points -- the gap is the finding, not smoothed over.`;

  const speedsPresent = Array.from(new Set(pts.map(p => p.speed_bucket).filter(v => v !== null && v !== undefined))).sort((a, b) => a - b);
  document.getElementById(ids.legend).innerHTML = speedsPresent.map(s =>
    `<div class="item"><span class="dot" style="background:${speedColor(s)}"></span>${s}% Nc</div>`
  ).join('') + `
    <div class="item"><span class="line" style="color:${MEASURED_HULL_COLOR()}"></span>measured envelope</div>
    <div class="item"><span class="dashed-line" style="color:${MODEL_HULL_COLOR()}"></span>model envelope</div>
    <div class="item"><span class="dot" style="background:${cssVar('--text-muted')}"></span>filled = measured</div>
    <div class="item"><span class="ring" style="color:${cssVar('--text-muted')}"></span>ring = model</div>`;

  const tip = document.getElementById(ids.tooltip);
  wrap.querySelectorAll('circle').forEach(el => {
    el.addEventListener('mouseenter', () => {
      const p = DATA.map_points.find(m => m.case_id === el.getAttribute('data-case'));
      const yk = el.getAttribute('data-y');
      tip.style.display = 'block';
      tip.innerHTML = `RDG ${p.RDG} &middot; ${fmt(p.NC, 1)}% Nc &middot; ${fmt(p.MDOTC, 2)} lbm/s<br>` +
        `${yk} = ${fmt(p[yk], 3)} &middot; ${p.status}`;
    });
    el.addEventListener('mousemove', (e) => {
      const rect = wrap.getBoundingClientRect();
      tip.style.left = (e.clientX - rect.left + 14) + 'px';
      tip.style.top = (e.clientY - rect.top + 10) + 'px';
    });
    el.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
    el.addEventListener('click', () => {
      const caseId = el.getAttribute('data-case');
      selectCase(caseId);
    });
  });
}

function drawMaps(hardwareKey, selectedId) {
  if (!hardwareKey) return;
  drawOneMap('tpr30', { wrap: 'map30Wrap', legend: 'map30Legend', sparsity: 'map30Sparsity', tooltip: 'map30Tooltip' }, hardwareKey, selectedId);
  const hw = DATA.hardware_builds.find(h => h.key === hardwareKey);
  const naEl = document.getElementById('map70NotApplicable');
  const chartEl = document.getElementById('map70Chart');
  if (hw && hw.has_tpr70) {
    naEl.style.display = 'none';
    chartEl.style.display = '';
    drawOneMap('tpr70', { wrap: 'map70Wrap', legend: 'map70Legend', sparsity: 'map70Sparsity', tooltip: 'map70Tooltip' }, hardwareKey, selectedId);
  } else {
    naEl.style.display = '';
    chartEl.style.display = 'none';
  }
}

// ---------------------------------------------------------------- x-section (Sec 4)
function svgEsc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

// Every measured station: what was measured AND can be validated by model -- P, T, AND flow,
// never only P. Honesty discipline carries into these callouts exactly as in the 574-row table:
// a Delta is never printed for a channel that is derived, imposed, or unmeasured -- it gets a
// badge instead (CLAUDE.md "honesty about what is validatable is the whole point").

function metricRow(label, ch, unit, decimals, isConverged) {
  const trueTxt = (ch.x_true === null || ch.x_true === undefined) ? 'n/a' : Number(ch.x_true).toFixed(decimals);
  if (!isConverged) {
    // The box TITLE already carries a single [NOT CONVERGED] badge (with the hover tooltip) --
    // repeating it on every row would be the same clutter the v2 exception-dump was, just
    // smaller. Measured values still print; there is simply no model/Delta to show.
    return { text: `${label}  true=${trueTxt} ${unit} (model: see title badge)` };
  }
  if (ch.x_model === null || ch.x_model === undefined) {
    return { text: `${label}  true=${trueTxt} ${unit}`, badgeText: 'no model', badgeCls: 'xs-badge-muted' };
  }
  const modelTxt = Number(ch.x_model).toFixed(decimals);
  const deltaTxt = (ch.delta >= 0 ? '+' : '') + Number(ch.delta).toFixed(decimals);
  let note = '';
  if (ch.scoreable === 'yes') note = ' [scoreable, stated band]';
  else if (ch.scoreable === 'no_band') note = ' [no band]';
  return { text: `${label}  true=${trueTxt} model=${modelTxt} Delta=${deltaTxt} ${unit}${note}` };
}

function imposedRow(label, value, unit, decimals) {
  const txt = (value === null || value === undefined) ? 'n/a' : Number(value).toFixed(decimals);
  return { text: `${label} = ${txt} ${unit}`, badgeText: 'IMPOSED - conserved', badgeCls: 'xs-badge-imposed' };
}

function derivedRow(label, value, decimals, note) {
  const txt = (value === null || value === undefined) ? 'n/a' : Number(value).toFixed(decimals);
  return { text: `${label} = ${txt}`, badgeText: note, badgeCls: 'xs-badge-derived' };
}

function buildXSection(c) {
  const wrap = document.getElementById('xsectionWrap');
  const hub = DATA.flowpath.hub, shroud = DATA.flowpath.shroud;
  const xs = hub.concat(shroud).map(p => p[0]);
  const rs = hub.concat(shroud).map(p => p[1]);
  const xMin = Math.min(...xs), xMax = Math.max(...xs);
  const rMax = Math.max(...rs);

  const W = 1040, H = 600;
  const PX = { x0: 70, x1: 560, yBase: 540, yTop: 40 };
  const sx = x => PX.x0 + (x - xMin) / (xMax - xMin) * (PX.x1 - PX.x0);
  const sr = r => PX.yBase - (r / (rMax * 1.05)) * (PX.yBase - PX.yTop);

  // NOTE: <polygon>/<polyline> `points` is a plain "x,y x,y ..." list -- NOT path (`d`)
  // syntax. No "M"/"L" tokens here (an earlier draft had them and silently rendered nothing).
  const hubPts = hub.map(p => `${sx(p[0]).toFixed(1)},${sr(p[1]).toFixed(1)}`);
  const shroudPts = shroud.map(p => `${sx(p[0]).toFixed(1)},${sr(p[1]).toFixed(1)}`);
  const silhouettePts = hubPts.concat(shroudPts.slice().reverse()).join(' ');

  let svg = `<svg class="xsection" viewBox="0 0 ${W} ${H}" role="img" aria-label="Impeller meridional x-section">`;
  svg += `<line class="xs-centerline" x1="${PX.x0 - 20}" y1="${PX.yBase}" x2="${PX.x1 + 10}" y2="${PX.yBase}" />`;
  svg += `<polygon class="xs-hub-shroud" points="${silhouettePts}" />`;
  svg += `<polyline class="xs-hub-line" points="${hubPts.join(' ')}" />`;
  svg += `<polyline class="xs-shroud-line" points="${shroudPts.join(' ')}" />`;

  // station pins
  const pins = DATA.station_pins;
  function pin(p) { return { x: sx(p.x), y: sr(p.r) }; }
  const s0P = pin(pins.le), s3P = pin(pins.s3), s7P = pin(pins.s7);

  // inline geometry label (top-left, over the flowpath -- ASCII-safe throughout, no exotic
  // glyphs, bulletproof regardless of how the page is served)
  const b2mm = c.b2_in !== null && c.b2_in !== undefined ? (c.b2_in * 25.4).toFixed(2) : 'n/a';
  const b3mm = (c.b3_in * 25.4).toFixed(2);
  const clrTxt = c.clearance_mean_mil !== null ? c.clearance_mean_mil.toFixed(3) + ' mil' : 'n/a';
  svg += `<text class="xs-inline-label" x="16" y="20">${svgEsc(c.hardware_label)} | ${svgEsc(c.config_key)}</text>`;
  svg += `<text class="xs-inline-label" x="16" y="36">clearance mean ${clrTxt} (${svgEsc(c.clearance_convention)}) | b2=${b2mm} mm (${fmt(c.b2_in,3)} in) | b3=${b3mm} mm (${fmt(c.b3_in,3)} in)</text>`;

  const isConverged = c.status === 'converged';

  // ---- assemble the three callout boxes, stacked in the RIGHT-hand rail in the same
  // top-to-bottom order as their pins actually land on the flowpath (station 7 highest r,
  // station 0 lowest) -- this is what makes every leader a short non-crossing elbow, by
  // construction, rather than by luck.
  const BOX_X = 610, BOX_W = 410;

  // Station 7 -- stage exit, r=12.06in. Vaned only; NOT A STAGE MEASURAND elsewhere.
  let box7Rows;
  const box7Title = 'Station 7 -- stage exit (r=12.06 in)';
  if (c.config_key !== 'vaned') {
    box7Rows = [{ text: '', badgeText: 'NOT A STAGE MEASURAND -- no vaned diffuser/EGV', badgeCls: 'xs-badge-nsm' }];
  } else {
    box7Rows = [
      metricRow('P07', c.channels.P07, 'psia', 3, isConverged),
      metricRow('T07', c.channels.T07, 'R', 2, isConverged),
      metricRow('TPR70', c.channels.TPR70, '', 4, isConverged),
      metricRow('TTR70', c.channels.TTR70, '', 4, isConverged),
      { text: `ETA70  true=${fmt(c.channels.ETA70.x_true, 4)}`, badgeText: 'measured only -- model reports polytropic (ETAPOLY70)', badgeCls: 'xs-badge-muted' },
      imposedRow('mdot_c', c.MDOTC, 'lbm/s', 2),
    ];
  }
  const box7TitleBadge = (c.config_key === 'vaned' && !isConverged) ? { text: 'NOT CONVERGED', cls: 'xs-badge-notconverged', title: c.error } : null;

  // Station 3 -- diffuser LE, r=9.108in. Present for every build.
  const box3Rows = [
    metricRow('P03', c.channels.P03, 'psia', 3, isConverged),
    metricRow('TPR30', c.channels.TPR30, '', 4, isConverged),
    derivedRow('T03 (TTR30)', c.channels.TTR30.x_true, 4, 'DERIVED -- no station-3 temperature tap'),
    imposedRow('mdot_c', c.MDOTC, 'lbm/s', 2),
  ];
  const box3TitleBadge = !isConverged ? { text: 'NOT CONVERGED', cls: 'xs-badge-notconverged', title: c.error } : null;

  // Station 0 -- plenum inlet. Green: these are the IMPOSED boundary condition, inputs, not
  // validated (we solve AT the measured flow and speed, so there is nothing to score here).
  const t00 = c.T00_degR;
  const box0Rows = [
    { text: `P00 = ${fmt(c.P00_psia, 2)} psia` },
    { text: `T00 = ${fmt(t00, 1)} R` },
    { text: `mdot_c = ${fmt(c.MDOTC, 2)} lbm/s` },
    { text: `N = ${fmt(c.NC, 2)} % Nc` },
  ];

  // Lay the three boxes out top-to-bottom in pin-height order (7, 3, 0) so every leader is a
  // short elbow that never has to cross another one.
  let cursorY = 16;
  const laidOut = [];
  for (const [title, kind, rows, titleBadge, pinPt] of [
    [box7Title, 'cmp', box7Rows, box7TitleBadge, s7P],
    ['Station 3 -- diffuser LE (r=9.108 in)', 'cmp', box3Rows, box3TitleBadge, s3P],
    ['Station 0 -- plenum inlet (BC, imposed)', 'bc', box0Rows, null, s0P],
  ]) {
    const h = 34 + rows.length * 16 + 10;
    const box = { x: BOX_X, y: cursorY, w: BOX_W, h };
    laidOut.push({ box, title, kind, rows, titleBadge, pinPt });
    cursorY += h + 18;
  }

  for (let i = 0; i < laidOut.length; i++) {
    const { box, title, kind, rows, titleBadge, pinPt } = laidOut[i];
    svg += calloutBox(box, title, kind, rows, titleBadge);
    const turnX = box.x - 24 - i * 10;
    svg += leaderElbow(pinPt, { x: box.x, y: box.y + Math.min(24, box.h / 2) }, turnX);
    svg += `<circle class="xs-pin" cx="${pinPt.x}" cy="${pinPt.y}" r="4" />`;
  }

  svg += `</svg>`;
  wrap.innerHTML = svg;
}

function calloutBox(box, title, kind, rows, titleBadge) {
  let out = `<rect class="xs-box xs-box-${kind}" x="${box.x}" y="${box.y}" width="${box.w}" height="${box.h}" rx="6" />`;
  out += `<text class="xs-box-title xs-box-title-${kind}" x="${box.x + 8}" y="${box.y + 16}">${svgEsc(title)}`;
  if (titleBadge) {
    out += `<tspan class="xs-badge ${titleBadge.cls}" dx="6">[${svgEsc(titleBadge.text)}]`;
    if (titleBadge.title) out += `<title>${svgEsc(titleBadge.title)}</title>`;
    out += `</tspan>`;
  }
  out += `</text>`;
  let ty = box.y + 32;
  for (const row of rows) {
    out += `<text class="xs-box-row" x="${box.x + 8}" y="${ty}">${svgEsc(row.text)}`;
    if (row.badgeText) {
      out += `<tspan class="xs-badge ${row.badgeCls || 'xs-badge-muted'}" dx="6">[${svgEsc(row.badgeText)}]`;
      if (row.badgeTitle && row.badgeCls === 'xs-badge-notconverged') {
        // full exception text lives in the native SVG <title> tooltip AND in the Cycle Point
        // panel below -- NEVER dumped inline in the callout itself (that was the v2 bug).
      }
      out += `</tspan>`;
    }
    out += `</text>`;
    ty += 16;
  }
  return out;
}

function leaderElbow(pin, boxAnchor, turnX) {
  return `<path class="xs-leader" d="M ${pin.x.toFixed(1)} ${pin.y.toFixed(1)} `
    + `L ${turnX.toFixed(1)} ${pin.y.toFixed(1)} `
    + `L ${turnX.toFixed(1)} ${boxAnchor.y.toFixed(1)} `
    + `L ${boxAnchor.x.toFixed(1)} ${boxAnchor.y.toFixed(1)}" />`;
}

// ---------------------------------------------------------------- cycle point panel (Sec 5)
function renderRunDetails(c) {
  const el = document.getElementById('runDetails');
  const stdDayFlag = (c.P00_psia !== null && Math.abs(c.P00_psia - 14.696) < 0.05)
    ? '<span class="flag">&#9888; looks like standard-day P00 -- verify</span>' : 'measured per-reading (not standard-day)';
  const clearOffset = (c.TCEXSET_mil !== null && c.TCEX1_mil !== null) ? (c.TCEXSET_mil - c.TCEX1_mil).toFixed(3) : '-';
  el.innerHTML = `
    <dl class="details-grid">
      <dt>Hardware</dt><dd>${svgEsc(c.hardware_label)} &middot; ${c.diffuser} / ${c.inlet}</dd>
      <dt>Sweep</dt><dd>${c.config_key} &middot; source ${c.source_file} row ${c.row_index}</dd>
      <dt>Measured BCs</dt><dd>P00=${fmt(c.P00_psia,2)} psia (${stdDayFlag}) &middot; NC=${fmt(c.NC,2)}%</dd>
      <dt>Clearance</dt><dd>TCEX1=${fmt(c.TCEX1_mil,3)} mil, TCEXSET=${fmt(c.TCEXSET_mil,3)} mil, offset=${clearOffset} mil
        (<span class="flag">gate G3</span>) &middot; mean=${fmt(c.clearance_mean_mil,3)} mil &middot; convention: ${c.clearance_convention}</dd>
      <dt>Seal</dt><dd>CLSDP=${fmt(c.CLSDP_psid,3)} psid</dd>
      <dt>Run</dt><dd>RDG ${c.RDG} &middot; ${c.source_file} &middot; row ${c.row_index}${c.is_design_point ? ' &middot; <b>DESIGN POINT</b>' : ''}</dd>
      <dt>Model</dt><dd>ledger ${(c.coeff_ledger_hash||'').slice(0,12)} &middot; b2=${fmt(c.b2_in,3)} in &middot; b3=${c.b3_in} in &middot;
        <span class="badge badge-${c.status}">${c.status}</span>${c.error ? ' &mdash; ' + c.error : ''}</dd>
    </dl>`;
}

function lossTable(losses) {
  if (!losses) return '<p>no model state (non-converged case)</p>';
  const row = (k, v) => `<tr><td>${k}</td><td class="num">${Number(v).toFixed(1)} J/kg</td></tr>`;
  const intRows = Object.entries(losses.internal || {}).map(([k,v]) => row(k,v)).join('');
  const parRows = Object.entries(losses.parasitic || {}).map(([k,v]) => row(k,v)).join('');
  return `<div class="loss-cols">
    <div><h3>Internal (destroy P0, no work)</h3><table>${intRows}</table></div>
    <div><h3>Parasitic (add work, no &Delta;P)</h3><table>${parRows}</table></div>
  </div>`;
}

function stationTable(stations) {
  if (!stations) return '';
  const keys = ['P0','T0','P','T','P0R','P0R_is','T0R','rothalpy','U','Vm','Vt','W','s'];
  const cols = Object.keys(stations);
  let html = '<table><thead><tr><th>field</th>' + cols.map(c => `<th class="num">${c}</th>`).join('') + '</tr></thead><tbody>';
  for (const k of keys) {
    html += `<tr><td>${k}</td>` + cols.map(c => `<td class="num">${fmt(stations[c][k], 2)}</td>`).join('') + '</tr>';
  }
  html += '</tbody></table>';
  return html;
}

function renderRawData(c) {
  const el = document.getElementById('rawData');
  const m = c.model;
  let modelHtml = '<p>Case did not converge -- no model state. Actual exception:</p>' +
    `<p class="mono" style="color:var(--critical);">${svgEsc(c.error || 'unknown')}</p>`;
  if (m) {
    modelHtml = `
      <h3>Station-by-station state (impeller LE / TE)</h3>
      <div class="table-scroll">${stationTable(m.stations)}</div>
      <h3 style="margin-top:12px;">Slip factor &amp; residual</h3>
      <p class="mono">sigma = ${fmt(m.slip_factor,4)} &middot; TE mass-flux residual = ${Number(m.te_residual).toExponential(2)}</p>
      <h3 style="margin-top:12px;">Per-model losses, split internal/parasitic (CLAUDE.md rule 6, NEVER summed)</h3>
      ${lossTable(m.losses)}`;
  }
  const measuredRows = Object.entries(c.raw_measured).map(([k,v]) =>
    `<tr><td>${k}</td><td class="num">${v}</td></tr>`).join('');
  el.innerHTML = `
    <details open><summary>Measured side &mdash; raw archive channels, RDG ${c.RDG}, ${c.source_file} row ${c.row_index}</summary>
      <div class="table-scroll"><table><thead><tr><th>channel</th><th class="num">raw value</th></tr></thead>
      <tbody>${measuredRows}</tbody></table></div>
    </details>
    <details style="margin-top:8px;"><summary>Model side &mdash; full solved state</summary>${modelHtml}</details>
  `;
}
"""


def render_html(ctx: dict, cases: list[dict]) -> str:
    data_json = json.dumps(ctx)
    js = JS.replace("__DATA_JSON__", data_json)

    body = f"""
    <div class="page">
      {render_topbar(ctx)}

      <div class="panel">
        <h2>Convergence &mdash; before any &Delta; (Sec 2a item 1)</h2>
        {render_kpis(ctx["kpis"])}
      </div>

      {render_hardware_filter(ctx)}

      {render_maps_panel()}

      <div class="master-detail-row">
        {render_xsection_panel()}
        {render_case_table(cases)}
      </div>

      <div class="mission-grid">
        {render_cycle_point_panel()}
        {render_filter_panel(ctx)}
      </div>

      {render_slope_panel(ctx["slope"])}
      {render_cfd_table(ctx["cfd_rows"])}
    </div>
    """

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HECC scorecard</title>
<style>{CSS}</style>
</head>
<body>
{body}
<script>{js}</script>
</body>
</html>
"""


# --------------------------------------------------------------------- CLI


def generate(results_path: Path, out_path: Path, baseline_path: Path | None, archive: Path) -> None:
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

    ctx = build_context(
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
    html = render_html(ctx, cases)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", required=True, type=Path, help="results.jsonl to score")
    parser.add_argument("-o", "--out", required=True, type=Path, help="output HTML path")
    parser.add_argument(
        "--baseline", type=Path, default=None, help="optional baseline results.jsonl"
    )
    parser.add_argument("--archive", type=Path, default=ARCHIVE_DEFAULT, help="archive root")
    args = parser.parse_args(argv)

    generate(args.results, args.out, args.baseline, args.archive)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
