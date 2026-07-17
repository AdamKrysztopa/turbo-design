"""P2b scorecard generator -- reads results.jsonl (+ ledger) and the archive,
emits ONE self-contained HTML file. NEVER SOLVES.

    uv run python my_scripts/scorecard.py --results out/results.jsonl -o out/scorecard.html
    uv run python my_scripts/scorecard.py --results out/candidate.jsonl \
                                          --baseline out/baseline.jsonl -o out/compare.html

See docs/new-nasa-data/06-campaign-design.md Sec 3 -- this file implements that
spec section by section (each helper below is commented with its subsection).
Sec 2a is the convergence contract: the driver never decides whether a case
counts; THIS file makes that decision, visibly, never silently.

Import convention: my_scripts is NOT a package (git-excluded on purpose --
06 Sec[2]). sys.path insertion + flat imports, same pattern as hecc_campaign.py.
"""

from __future__ import annotations

import argparse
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

# A slope or aggregate fit on fewer than this fraction of its group's manifest rows
# is REFUSED -- shown as a refusal, never as a number with an asterisk (06 Sec 2a
# item 4: "the tool does not present a number it cannot qualify"). Stated here,
# and on the page, so the threshold itself is auditable.
CONVERGENCE_REFUSAL_THRESHOLD = 0.50

# The ONE row the archive's own design-point band applies to (08 Sec 5, 06 Sec 3.1):
# nearest CSV row to Braunscheidel's stated 4.6847 anchor is RDG 8787 (TPR70 =
# 4.662645 -- gate G4's "untraceable digits"). Every OTHER vaned row has no band.
DESIGN_POINT_KEY = ("HECCvanedData_12MilExitClearance.csv", "8787")

# Stage TPR70's stated 2-sigma band, coverage factor STATED -- Braunscheidel 2015
# Sec 4.2 p.6, quoted for the design point ONLY (06 Sec 3.1). This is a literature
# citation, not a solved number: it is the fact that MAKES scoring possible at all.
DESIGN_POINT_TPR70_BAND_REL = 0.0016  # 0.16%, 2-sigma, coverage factor stated

# The NASA CFD literature rows (06 Sec 3.2) -- citations, not our solves. A CFD
# error quoted without its geometry/thermal-state is not a number (spec sec 3.2).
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


# ------------------------------------------------------------------- one channel
#
# A "channel" is one measured-vs-model comparison (TPR30, TPR70, ...). Building one
# is the whole point of Sec 3.1 -- it NEVER returns a number without also returning
# whether that number may be scored, and why.


def _channel(
    *,
    x_true: float | None,
    x_model: float | None,
    band_abs: float | None,
    scoreable: str,
    why: str,
) -> dict:
    """Sec 3.1 in one place: Delta = true - model, ALWAYS (spec Sec 3, "Sign
    convention"). k = |Delta|/band, only where a band exists (Sec 3.8 legend).
    ``scoreable`` in {"yes", "diagnostic_only", "no_band", "derived", "refused"}.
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


# --------------------------------------------------------------------- build_cases


def _model_tpr30(model: dict) -> float | None:
    """The TPR30 plane (r=9.108in) is the exit of the FIRST diffusion component --
    always a VanelessSpace, present for every config (08 Sec 2). Same formula for
    vaned and vaneless/tduct alike; only the length of ``stage_states`` differs."""
    if not model or not model.get("stage_states"):
        return None
    p0_exit = model["stage_states"][0]["P0"]
    p0_in = model["stations"]["impeller_le"]["P0"]
    return p0_exit / p0_in


def _model_tpr70(model: dict, cfg_key: str) -> float | None:
    """TPR70 (station 7, stage exit, r->12.18in) exists ONLY for the vaned config --
    vaneless/tduct have no 90-degree bend model (08 Sec: 'Blocked'; P4). For those
    configs ``stage_states`` has length 1 (VanelessSpace only) and stage_PR is really
    the TPR30 plane again, so it must NOT be reported as TPR70."""
    if cfg_key != "vaned" or not model:
        return None
    if len(model.get("stage_states") or []) < 3:
        return None
    return model["stage_PR"]


def build_case(record: dict, archive_row: dict | None, cfg) -> dict:
    """One row of the scorecard. ``record`` is a results.jsonl line; ``archive_row``
    is the matching raw archive row (None only if the archive index is somehow
    missing a manifest key, which build_cases() treats as a hard error, never a
    silent drop -- Sec 2a item 2)."""
    model = record.get("model")
    status = record["status"]
    is_design_point = (record["source_file"], record["RDG"]) == DESIGN_POINT_KEY

    row = archive_row or {}
    nc = _f(row, "NC")
    mdotc = _f(row, "MDOTC")
    tcex1 = _f(row, "TCEX1")
    tcexset = _f(row, "TCEXSET")
    p00 = _f(row, "P00")
    clsdp = _f(row, "CLSDP")

    tpr70_true = _f(row, "TPR70")
    tpr30_true = _f(row, "TPR30")
    eta30_true = _f(row, "ETA30")

    # Sec 3.7 "measured side": every archive channel behind X_true, raw as recorded
    # (units per HECCvaned_metaData.csv), traceable without leaving the page.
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

    channels = {}

    # TPR70: scoreable only at the ONE design-point row (Sec 3.1); every other
    # vaned row is shown (it IS a measured channel) but with no band -- the band is
    # quoted for one design point, not per row (08 Sec 5). Non-vaned configs never
    # have a model TPR70 at all (no bend model) -- shown as measured-only.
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
        "clearance_convention": cfg.clearance_convention,
        "status": status,
        "error": record.get("error"),
        "is_design_point": is_design_point,
        "NC": nc,
        "MDOTC": mdotc,
        "TCEX1_mil": tcex1,
        "TCEXSET_mil": tcexset,
        "clearance_mean_mil": clearance_mean_mil,
        "CLSDP_psid": clsdp,
        "P00_psia": p00,
        "channels": channels,
        "model": model,
        "raw_measured": raw_measured,
        "coeff_ledger_hash": record.get("coeff_ledger_hash"),
    }


def build_cases(records: list[dict], archive_index: dict, decoder: Decoder) -> list[dict]:
    """Every manifest row becomes a case, NEVER omitted (Sec 2a item 2: 'a gap in a
    speedline is a finding; a missing row is a lie'). ``archive_index`` is keyed
    (source_file, RDG); a results record with no archive match is a hard bug in the
    upstream driver, not something to swallow here.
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
    """n_converged / n_total per config, AND overall -- computed from the file,
    FIRST, before any Delta (Sec 2a item 1). Never hard-coded."""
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
# 08 Sec 2.1: TPR30 depends primarily on corrected speed and corrected mass flow --
# a raw regression of TPR30 against clearance alone, across the whole sweep, is
# confounded by both (verified: it flips sign vs 08's own finding). The bias-immune
# method (08 Sec 2.1: "at matched (mc, Nc), omega cancels exactly") isolates the
# ~100% Nc line (13 rows at EACH clearance, overlapping mc 9.47-12.49) and controls
# for mc explicitly. We reproduce that control with a 2-predictor OLS --
# TPR30 ~ a + b*clearance_mil + c*MDOTC -- rather than a matched-pairs average, and
# report b. This is OUR method, computed fresh from the file every time (never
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
    """The clearance sweep slope, measured AND model, TPR30 vs clearance_mean_mil,
    controlling for corrected mass flow, restricted to the ~100% Nc matched-flow
    band (08 Sec 2.1 -- "the good one", bias-immune). Fit on ALL manifest rows in
    that band for the measured side (a rig measurement does not depend on our
    solver); fit on CONVERGED rows only for the model side, with n_used/n_total
    printed beside it always (Sec 2a item 3), and REFUSED if the converged
    fraction is below CONVERGENCE_REFUSAL_THRESHOLD (Sec 2a item 4).

    Reports the slope as %/mil relative to the mean TPR30 in the band. Quote the
    slope, never its third digit (08 Sec 5): the R^2 and n travel with it so a
    reader can judge that for themselves.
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
    """The CFD reference table (Sec 3.2). NASA's two literature rows are fixed
    citations (CFD_LITERATURE_ROWS); OUR meanline row is parsed live from
    docs/paper/CURRENT-NUMBERS.md -- the generated, test-guarded source of truth
    (CLAUDE.md: "quote the generator, never your memory") -- never hand-typed.
    If the pattern is not found the row is OMITTED with an explicit reason, never
    silently filled from memory.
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
    """True iff two coefficient-ledger blobs differ. Sec 3.6: announced loudly at
    the top of the page if two files are compared -- a comparison across two
    different coefficient sets is a DIFFERENT claim from a comparison across two
    geometries."""
    if ledger_a is None or ledger_b is None:
        return False
    return ledger_a != ledger_b


# --------------------------------------------------------------------- Sec 3.4 dropdowns

# Fixed categorical order (dataviz: "assign categorical hues in fixed order, never
# cycled") -- the six decoder config keys, in the order they appear in the decoder
# table / 08's census, never re-sorted by count or by convergence rate.
CONFIG_ORDER = [
    "vaned",
    "vaneless_bmi",
    "tduct_td00_12",
    "tduct_td00_sweep",
    "tduct_td00_clsdp0",
    "tduct_td01",
]


def _speed_bucket(nc: float | None) -> float | None:
    """Round corrected speed to the nearest 5% -- the archive's nominal speed
    lines (e.g. 74.9/75.0/75.1 all belong to the '75%' line). Used only for
    grouping/coloring the map overlay and counting 'n speeds' in the dropdown
    label -- never for anything that feeds a Delta."""
    if nc is None:
        return None
    return round(nc / 5.0) * 5.0


def _point_role(group_by_speed: dict, case: dict) -> str:
    """A rough, clearly-heuristic position label within its own speedline, used
    only for the dropdown-2 text (spec Sec 3.4 example: 'near design' / 'near
    surge'). Ranks by corrected mass flow within the (config, speed-bucket) group:
    lowest MDOTC -> 'near surge', highest -> 'high flow', middle third -> 'near
    design'. This is a DISPLAY convenience, not a scored quantity.
    """
    key = (case["config_key"], _speed_bucket(case["NC"]))
    siblings = group_by_speed.get(key, [])
    if case["MDOTC"] is None or len(siblings) < 3:
        return ""
    ordered = sorted((s for s in siblings if s["MDOTC"] is not None), key=lambda s: s["MDOTC"])
    idx = ordered.index(case)
    frac = idx / (len(ordered) - 1)
    if frac <= 0.15:
        return "near surge"
    if frac >= 0.85:
        return "high flow"
    if 0.35 <= frac <= 0.65:
        return "near design"
    return ""


def dropdown1_options(cases: list[dict], decoder: Decoder) -> list[dict]:
    """Sec 3.4 dropdown 1: dataset/sweep, physical names, point count, RDG key
    stays visible in brackets nowhere here (that's dropdown 2) -- but the
    provenance filename stays available in each option's data for the 'how to
    read' panel to cite."""
    out = []
    for key in CONFIG_ORDER:
        group = [c for c in cases if c["config_key"] == key]
        if not group:
            continue
        n_speeds = len({_speed_bucket(c["NC"]) for c in group if c["NC"] is not None})
        cfg = decoder.config_of(group[0]["source_file"])
        out.append(
            {
                "key": key,
                "label": f"{cfg.label}  ({len(group)} pts, {n_speeds} speeds)",
                "n": len(group),
            }
        )
    return out


def dropdown2_options(cases: list[dict]) -> dict[str, list[dict]]:
    """Sec 3.4 dropdown 2: one option per point in the selected config, physical
    text, RDG always visible in brackets (the provenance key back into the
    archive -- every number on screen must trace to it)."""
    group_by_speed = defaultdict(list)
    for c in cases:
        group_by_speed[(c["config_key"], _speed_bucket(c["NC"]))].append(c)

    out = defaultdict(list)
    for c in cases:
        role = _point_role(group_by_speed, c)
        nc_txt = f"{c['NC']:.1f} % Nc" if c["NC"] is not None else "Nc ?"
        mdotc_txt = f"mdot={c['MDOTC']:.2f} lbm/s" if c["MDOTC"] is not None else "mdot ?"
        tpr = (
            c["channels"]["TPR70"]["x_true"]
            if c["config_key"] == "vaned"
            else c["channels"]["TPR30"]["x_true"]
        )
        tpr_label = "TPR70" if c["config_key"] == "vaned" else "TPR30"
        tpr_txt = f"{tpr_label}={tpr:.2f}" if tpr is not None else f"{tpr_label}=?"
        role_txt = f" · {role}" if role else ""
        label = f"{nc_txt} · {mdotc_txt} · {tpr_txt}{role_txt}  [RDG {c['RDG']}]"
        out[c["config_key"]].append(
            {"case_id": c["case_id"], "label": label, "status": c["status"]}
        )
    return dict(out)


# --------------------------------------------------------------------- context assembly

# Canonical speed lines across the WHOLE archive (computed once, not per config) --
# so a given nominal speed keeps the same categorical color everywhere (dataviz:
# "color follows the entity, never its rank"; anti-pattern: "recolor-on-filter").
CANONICAL_SPEED_BUCKETS = [70.0, 75.0, 85.0, 90.0, 95.0, 100.0, 105.0]


def _map_point(c: dict) -> dict:
    y_key = "TPR70" if c["config_key"] == "vaned" else "TPR30"
    ch = c["channels"][y_key]
    return {
        "case_id": c["case_id"],
        "RDG": c["RDG"],
        "status": c["status"],
        "speed_bucket": _speed_bucket(c["NC"]),
        "NC": c["NC"],
        "MDOTC": c["MDOTC"],
        "y_channel": y_key,
        "y_true": ch["x_true"],
        "y_model": ch["x_model"],
        "is_design_point": c["is_design_point"],
    }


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
) -> dict:
    """Everything the HTML template needs, as one JSON-serializable dict. All
    cases embedded as JSON, selection in JS, no server (Sec 3.4)."""
    return {
        "generated_from": str(results_path),
        "baseline_from": str(baseline_path) if baseline_path else None,
        "ledger_hash": (ledger or {}).get("_hash") if ledger else None,
        "ledger_mismatch": ledger_mismatch(ledger, baseline_ledger) if baseline_path else False,
        "kpis": kpis,
        "slope": slope,
        "cfd_rows": cfd_rows,
        "config_order": CONFIG_ORDER,
        "speed_buckets": CANONICAL_SPEED_BUCKETS,
        "dropdown1": dropdown1_options(cases, decoder),
        "dropdown2": dropdown2_options(cases),
        "map_points": [_map_point(c) for c in cases],
        "cases": {c["case_id"]: c for c in cases},
        "convergence_refusal_threshold": CONVERGENCE_REFUSAL_THRESHOLD,
    }


# --------------------------------------------------------------------- HTML template
#
# Self-contained: no CDN, no external fonts, no network (constraint). Palette is
# the dataviz skill's validated 8-slot categorical set (references/palette.md),
# PASS on both light and dark surfaces (scripts/validate_palette.js) -- see
# .superpowers/sdd/p2b-report.md for the validator transcript. Dark mode is
# SELECTED from the same ramps (a data-theme toggle), not an automatic flip, and
# also follows prefers-color-scheme by default (palette.md's documented pattern).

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
  grid-template-columns: 1fr 320px;
  gap: 16px;
  max-width: 1400px;
  margin: 0 auto;
  padding: 16px;
}
@media (max-width: 980px) {
  .page { grid-template-columns: 1fr; }
}
.main-col { min-width: 0; display: flex; flex-direction: column; gap: 16px; }
.side-col { min-width: 0; }

.panel {
  background: var(--surface-1);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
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
  gap: 12px; padding: 4px 2px 12px 2px; grid-column: 1 / -1;
}
.topbar .title { font-size: 17px; font-weight: 700; letter-spacing: -0.01em; }
.topbar .subtitle { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.theme-toggle {
  border: 1px solid var(--border); background: var(--surface-1); color: var(--text-primary);
  border-radius: 8px; padding: 6px 10px; font-size: 12px; cursor: pointer;
}
.theme-toggle:focus-visible, button:focus-visible, select:focus-visible, a:focus-visible {
  outline: 2px solid var(--series-1); outline-offset: 2px;
}

.banner {
  grid-column: 1 / -1;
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

/* dropdowns */
.controls { display: flex; flex-wrap: wrap; gap: 12px; }
.controls label { display: block; font-size: 11px; color: var(--text-muted); margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.04em; }
.controls select {
  min-width: 260px; max-width: 100%; padding: 7px 10px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text-primary);
  font-size: 13px;
}

/* legend */
.legend-item { display: flex; gap: 8px; margin-bottom: 10px; font-size: 12.5px; color: var(--text-secondary); }
.legend-item b { color: var(--text-primary); }
.swatch { width: 12px; height: 12px; border-radius: 3px; flex: none; margin-top: 2px; }

/* chart */
.chart-wrap { position: relative; }
svg.chart { width: 100%; height: 340px; display: block; overflow: visible; }
.axis-label { fill: var(--text-muted); font-size: 10px; }
.gridline { stroke: var(--gridline); stroke-width: 1; }
.axisline { stroke: var(--baseline); stroke-width: 1; }
.mark-measured { fill-opacity: 1; }
.mark-model { fill: none; stroke-width: 1.6; }
.mark-selected { stroke: var(--text-primary); stroke-width: 2; }
.tooltip {
  position: absolute; pointer-events: none; background: var(--surface-1);
  border: 1px solid var(--border); border-radius: 6px; padding: 6px 8px; font-size: 11.5px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.18); display: none; white-space: nowrap; z-index: 5;
}
.chart-legend { display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 8px; font-size: 11.5px; color: var(--text-secondary); }
.chart-legend .item { display: flex; align-items: center; gap: 5px; }
.chart-legend .dot { width: 9px; height: 9px; border-radius: 50%; }
.chart-legend .ring { width: 9px; height: 9px; border-radius: 50%; border: 1.6px solid currentColor; background: transparent; }
.sparsity-note { font-size: 11.5px; color: var(--text-muted); margin-top: 6px; }

/* tables */
table { border-collapse: collapse; width: 100%; font-size: 12.5px; }
th, td { padding: 5px 8px; border-bottom: 1px solid var(--gridline); text-align: left; white-space: nowrap; }
th { color: var(--text-muted); font-weight: 600; font-size: 11px; text-transform: uppercase; letter-spacing: 0.03em; position: sticky; top: 0; background: var(--surface-1); }
td.num, th.num { text-align: right; }
tr.row-selected td { background: color-mix(in oklab, var(--series-1) 14%, transparent); }
tr.row-grey td { color: var(--text-muted); }
tr:hover td { background: color-mix(in oklab, var(--text-primary) 5%, transparent); cursor: pointer; }
.table-scroll { overflow-x: auto; max-height: 480px; overflow-y: auto; border: 1px solid var(--border); border-radius: 8px; }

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

dl.details-grid { display: grid; grid-template-columns: max-content 1fr; gap: 4px 12px; margin: 0; font-size: 12.5px; }
dl.details-grid dt { color: var(--text-muted); }
dl.details-grid dd { margin: 0; }
.flag { color: var(--warning); font-weight: 700; }

.loss-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.loss-cols table td.num { text-align: right; }

details > summary { cursor: pointer; font-size: 12.5px; color: var(--text-secondary); padding: 4px 0; }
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


def render_kpis(kpis: dict, decoder: Decoder) -> str:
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


def render_legend() -> str:
    config_swatches = "".join(
        f'<div class="legend-item"><span class="swatch" style="background:{SERIES_VARS[i % 8]}"></span>'
        f"<span>{_esc(key)}</span></div>"
        for i, key in enumerate(CONFIG_ORDER)
    )
    speed_swatches = "".join(
        f'<div class="legend-item"><span class="swatch" style="background:{SERIES_VARS[i % 8]}"></span>'
        f"<span>{int(s)}% Nc</span></div>"
        for i, s in enumerate(CANONICAL_SPEED_BUCKETS)
    )
    return f"""
    <div class="panel" style="position:sticky; top:16px;">
      <h2>How to read this page</h2>
      <div class="legend-item"><b>&Delta; = true &minus; model.</b> Always. Positive &Delta; &rArr; the model UNDER-predicts.</div>
      <div class="legend-item"><b>k = |&Delta;| / band.</b> k&gt;1 &rArr; outside the instrument. k is meaningless where no
        band is stated &mdash; those rows are greyed and cannot be scored.</div>
      <div class="legend-item"><span class="score-yes">&#9679;</span> <b>scoreable = yes</b>: has a stated 2&sigma; band with
        a stated coverage factor. Only stage TPR70 at ONE design-point row qualifies.</div>
      <div class="legend-item"><span class="score-diagnostic_only">&#9675;</span> <b>diagnostic only</b>: no stated band
        anywhere (TPR30, everywhere).</div>
      <div class="legend-item"><span class="score-no_band">&#9675;</span> <b>no band</b>: measured but not scoreable here
        (TPR70 off the one design point; TPR70 on configs with no bend model).</div>
      <div class="legend-item"><span class="score-derived">&#9675;</span> <b>derived</b>: ETA30 is computed FROM TPR30, not
        an independent measurement &mdash; refused, never scored beside TPR30.</div>
      <div class="legend-item"><span class="flag">&#9888;</span> a known silent-failure mode is active on this case; hover
        for the specific one.</div>
      <div class="legend-item"><b>Internal vs parasitic losses</b> are listed separately and NEVER summed (CLAUDE.md rule 6:
        different physics &mdash; internal destroys P0 without changing work; parasitic adds work without a pressure
        signature).</div>
      <div class="legend-item">A band without a stated coverage factor is <b>not</b> a 2&sigma; band. Where a source omits
        it, this page says so rather than assuming.</div>
      <div class="legend-item"><b>Grey table row</b> &rArr; not scoreable, hover/expand for why.</div>
      <h3 style="margin-top:14px;">Config color key</h3>
      {config_swatches}
      <h3 style="margin-top:14px;">Speed color key (map chart)</h3>
      {speed_swatches}
      <div class="chart-legend" style="margin-top:6px;">
        <div class="item"><span class="dot" style="background:var(--text-secondary)"></span>measured</div>
        <div class="item"><span class="ring" style="color:var(--text-secondary)"></span>model</div>
      </div>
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
        rows.append(
            f"<tr class='{grey}' data-case-id='{_esc(c['case_id'])}'>"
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
      <h2>Every manifest row (574) &mdash; never omitted (Sec 2a item 2)</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">Click a row to select it above. Sign
      convention: &Delta; = true &minus; model, always. &#9733; marks the ONE row the TPR70 design-point band applies to.</p>
      <div class="table-scroll"><table id="caseTable">
        <thead><tr>
          <th>config</th><th class="num">RDG</th><th class="num">NC%</th><th class="num">MDOTC</th><th>status</th>
          <th class="num">TPR30 true</th><th class="num">TPR30 model</th><th class="num">&Delta;30</th><th>scoreable?</th>
          <th class="num">TPR70 true</th><th class="num">TPR70 model</th><th class="num">&Delta;70</th><th>scoreable?</th>
        </tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table></div>
    </div>
    """


JS = """
const DATA = __DATA_JSON__;

function fmt(x, d) { if (x === null || x === undefined) return '—'; return Number(x).toFixed(d === undefined ? 3 : d); }
function fpct(x, d) { if (x === null || x === undefined) return '—'; return (x >= 0 ? '+' : '') + Number(x).toFixed(d===undefined?2:d) + '%'; }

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

function seriesColorForSpeed(speed) {
  const idx = DATA.speed_buckets.indexOf(speed);
  const cssVar = idx >= 0 ? `--series-${(idx % 8) + 1}` : '--text-muted';
  return getComputedStyle(document.documentElement).getPropertyValue(cssVar).trim() || '#888';
}
function seriesColorForConfig(key) {
  const idx = DATA.config_order.indexOf(key);
  const cssVar = idx >= 0 ? `--series-${(idx % 8) + 1}` : '--text-muted';
  return getComputedStyle(document.documentElement).getPropertyValue(cssVar).trim() || '#888';
}

let selectedCaseId = null;

function populateDropdown2(configKey) {
  const sel = document.getElementById('pointSelect');
  sel.innerHTML = '';
  const opts = DATA.dropdown2[configKey] || [];
  for (const o of opts) {
    const el = document.createElement('option');
    el.value = o.case_id;
    el.textContent = o.label + (o.status !== 'converged' ? '  [' + o.status + ']' : '');
    sel.appendChild(el);
  }
  if (opts.length) {
    sel.value = opts[0].case_id;
    selectCase(opts[0].case_id);
  }
}

function onConfigChange() {
  const key = document.getElementById('configSelect').value;
  populateDropdown2(key);
  drawMap(key);
}

function onPointChange() {
  selectCase(document.getElementById('pointSelect').value);
}

function selectCase(caseId) {
  selectedCaseId = caseId;
  const c = DATA.cases[caseId];
  if (!c) return;
  renderRunDetails(c);
  renderRawData(c);
  highlightTableRow(caseId);
  const key = document.getElementById('configSelect').value;
  drawMap(key, caseId);
}

function highlightTableRow(caseId) {
  document.querySelectorAll('#caseTable tr.row-selected').forEach(tr => tr.classList.remove('row-selected'));
  const tr = document.querySelector(`#caseTable tr[data-case-id="${CSS.escape(caseId)}"]`);
  if (tr) { tr.classList.add('row-selected'); tr.scrollIntoView({block: 'center', behavior: 'smooth'}); }
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('#caseTable tbody tr').forEach(tr => {
    tr.addEventListener('click', () => {
      const id = tr.getAttribute('data-case-id');
      const c = DATA.cases[id];
      document.getElementById('configSelect').value = c.config_key;
      populateDropdown2(c.config_key);
      document.getElementById('pointSelect').value = id;
      selectCase(id);
    });
  });
  document.getElementById('configSelect').addEventListener('change', onConfigChange);
  document.getElementById('pointSelect').addEventListener('change', onPointChange);
  const firstKey = DATA.config_order.find(k => DATA.dropdown2[k] && DATA.dropdown2[k].length);
  document.getElementById('configSelect').value = firstKey;
  populateDropdown2(firstKey);
  drawMap(firstKey, selectedCaseId);
});

// ---- map chart: SVG scatter, one <polyline> per speedline, measured=filled dot
// (solid line), model=open ring (dashed line). Sec 3.3: sparsity must be VISIBLE,
// never smoothed over -- a config with 18 model points beside 147 measured points
// shows exactly that: a short dashed line among a long solid one. ----
function drawMap(configKey, selectedId) {
  const wrap = document.getElementById('mapChartWrap');
  const pts = DATA.map_points.filter(p => DATA.cases[p.case_id].config_key === configKey);
  if (!pts.length) { wrap.innerHTML = '<p>No points.</p>'; return; }

  const W = 900, H = 340, M = { l: 54, r: 16, t: 14, b: 34 };
  const xs = pts.map(p => p.MDOTC).filter(v => v !== null && v !== undefined);
  const ysAll = pts.flatMap(p => [p.y_true, p.y_model]).filter(v => v !== null && v !== undefined);
  const xMin = Math.min(...xs), xMax = Math.max(...xs);
  const yMin = Math.min(...ysAll), yMax = Math.max(...ysAll);
  const xPad = (xMax - xMin) * 0.06 || 1, yPad = (yMax - yMin) * 0.08 || 0.1;
  const x0 = xMin - xPad, x1 = xMax + xPad, y0 = yMin - yPad, y1 = yMax + yPad;
  const sx = v => M.l + (v - x0) / (x1 - x0) * (W - M.l - M.r);
  const sy = v => H - M.b - (v - y0) / (y1 - y0) * (H - M.t - M.b);

  const bySpeed = {};
  for (const p of pts) {
    const k = p.speed_bucket;
    (bySpeed[k] = bySpeed[k] || []).push(p);
  }
  const speeds = Object.keys(bySpeed).map(Number).sort((a,b) => a-b);

  let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Model vs measured, ${configKey}">`;
  // gridlines
  const nY = 5;
  for (let i = 0; i <= nY; i++) {
    const yv = y0 + (y1 - y0) * i / nY;
    svg += `<line class="gridline" x1="${M.l}" x2="${W-M.r}" y1="${sy(yv)}" y2="${sy(yv)}" />`;
    svg += `<text class="axis-label" x="${M.l-6}" y="${sy(yv)+3}" text-anchor="end">${yv.toFixed(2)}</text>`;
  }
  svg += `<line class="axisline" x1="${M.l}" x2="${W-M.r}" y1="${H-M.b}" y2="${H-M.b}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${M.l}" y1="${M.t}" y2="${H-M.b}" />`;
  const nX = 5;
  for (let i = 0; i <= nX; i++) {
    const xv = x0 + (x1 - x0) * i / nX;
    svg += `<text class="axis-label" x="${sx(xv)}" y="${H-M.b+16}" text-anchor="middle">${xv.toFixed(1)}</text>`;
  }
  svg += `<text class="axis-label" x="${(M.l+W-M.r)/2}" y="${H-4}" text-anchor="middle">corrected mass flow MDOTC (lbm/s)</text>`;
  svg += `<text class="axis-label" transform="translate(12 ${(M.t+H-M.b)/2}) rotate(-90)" text-anchor="middle">${pts[0].y_channel}</text>`;

  for (const speed of speeds) {
    const group = bySpeed[speed].slice().sort((a,b) => a.MDOTC - b.MDOTC);
    const color = seriesColorForSpeed(speed);
    const measuredPts = group.filter(p => p.y_true !== null && p.y_true !== undefined);
    const modelPts = group.filter(p => p.y_model !== null && p.y_model !== undefined);
    if (measuredPts.length > 1) {
      svg += `<polyline fill="none" stroke="${color}" stroke-width="1.4" points="${measuredPts.map(p => sx(p.MDOTC)+','+sy(p.y_true)).join(' ')}" />`;
    }
    if (modelPts.length > 1) {
      svg += `<polyline class="mark-model" fill="none" stroke="${color}" stroke-dasharray="4 3" points="${modelPts.map(p => sx(p.MDOTC)+','+sy(p.y_model)).join(' ')}" />`;
    }
    for (const p of measuredPts) {
      const sel = p.case_id === selectedId ? ' mark-selected' : '';
      svg += `<circle class="mark-measured${sel}" cx="${sx(p.MDOTC)}" cy="${sy(p.y_true)}" r="4" fill="${color}" data-case="${p.case_id}" data-kind="measured" />`;
    }
    for (const p of modelPts) {
      const sel = p.case_id === selectedId ? ' mark-selected' : '';
      svg += `<circle class="mark-model${sel}" cx="${sx(p.MDOTC)}" cy="${sy(p.y_model)}" r="4" stroke="${color}" data-case="${p.case_id}" data-kind="model" />`;
    }
  }
  svg += `</svg>`;
  wrap.innerHTML = svg;

  const nConverged = pts.filter(p => p.status === 'converged').length;
  document.getElementById('mapSparsity').textContent =
    `${nConverged} model points shown of ${pts.length} measured (rig) points on this map -- the gap is the finding, not smoothed over.`;

  const legendEl = document.getElementById('mapChartLegend');
  legendEl.innerHTML = speeds.map(s => {
    const c = seriesColorForSpeed(s);
    return `<div class="item"><span class="dot" style="background:${c}"></span>${s}% Nc</div>`;
  }).join('');

  const tip = document.getElementById('chartTooltip');
  wrap.querySelectorAll('circle').forEach(el => {
    el.addEventListener('mouseenter', (e) => {
      const p = DATA.map_points.find(m => m.case_id === el.getAttribute('data-case'));
      tip.style.display = 'block';
      tip.innerHTML = `RDG ${DATA.cases[p.case_id].RDG} &middot; ${p.NC?.toFixed(1)}% Nc &middot; ${p.MDOTC?.toFixed(2)} lbm/s<br>`+
        `true=${fmt(p.y_true,3)} model=${fmt(p.y_model,3)} &middot; ${p.status}`;
    });
    el.addEventListener('mousemove', (e) => {
      const rect = wrap.getBoundingClientRect();
      tip.style.left = (e.clientX - rect.left + 14) + 'px';
      tip.style.top = (e.clientY - rect.top + 10) + 'px';
    });
    el.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
    el.addEventListener('click', () => {
      const caseId = el.getAttribute('data-case');
      document.getElementById('pointSelect').value = caseId;
      selectCase(caseId);
    });
  });
}

function renderRunDetails(c) {
  const el = document.getElementById('runDetails');
  const stdDayFlag = (c.P00_psia !== null && Math.abs(c.P00_psia - 14.696) < 0.05)
    ? '<span class="flag">&#9888; looks like standard-day P00 -- verify</span>' : 'measured per-reading (not standard-day)';
  const clearOffset = (c.TCEXSET_mil !== null && c.TCEX1_mil !== null) ? (c.TCEXSET_mil - c.TCEX1_mil).toFixed(3) : '—';
  el.innerHTML = `
    <dl class="details-grid">
      <dt>Configuration</dt><dd>${c.diffuser} / ${c.inlet} &middot; ${c.config_label}</dd>
      <dt>Sweep</dt><dd>${c.config_key} &middot; source ${c.source_file} row ${c.row_index}</dd>
      <dt>Measured BCs</dt><dd>P00=${fmt(c.P00_psia,2)} psia (${stdDayFlag}) &middot; NC=${fmt(c.NC,2)}%</dd>
      <dt>Clearance</dt><dd>TCEX1=${fmt(c.TCEX1_mil,3)} mil, TCEXSET=${fmt(c.TCEXSET_mil,3)} mil, offset=${clearOffset} mil
        (<span class="flag">gate G3</span>) &middot; mean=${fmt(c.clearance_mean_mil,3)} mil &middot; convention: ${c.clearance_convention}</dd>
      <dt>Seal</dt><dd>CLSDP=${fmt(c.CLSDP_psid,3)} psid</dd>
      <dt>Run</dt><dd>RDG ${c.RDG} &middot; ${c.source_file} &middot; row ${c.row_index}${c.is_design_point ? ' &middot; <b>DESIGN POINT</b>' : ''}</dd>
      <dt>Model</dt><dd>ledger ${(c.coeff_ledger_hash||'').slice(0,12)} &middot; ${c.b3_in} in b3 &middot;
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
  let modelHtml = '<p>Case did not converge -- no model state.</p>';
  if (m) {
    modelHtml = `
      <h3>Station-by-station state (impeller LE / TE)</h3>
      <p style="font-size:11.5px;color:var(--text-muted);">Fields shown are exactly what
        hecc_campaign.py's OperatingPoint emits (P0/T0/P/T/P0R/P0R_is/T0R/rothalpy/U/Vm/Vt/W/s).
        r, area, blockage, M, M_m, alpha/beta are not persisted by the driver at this station and
        are not fabricated here.</p>
      <div class="table-scroll">${stationTable(m.stations)}</div>
      <h3 style="margin-top:12px;">Slip factor &amp; residual (Sec 2b -- computed, not solver-persisted)</h3>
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


def render_html(ctx: dict, cases: list[dict], decoder: Decoder) -> str:
    data_json = json.dumps(ctx)
    js = JS.replace("__DATA_JSON__", data_json)

    dropdown1_html = "".join(
        f'<option value="{_esc(o["key"])}">{_esc(o["label"])}</option>' for o in ctx["dropdown1"]
    )

    body = f"""
    <div class="page">
      {render_topbar(ctx)}
      <div class="main-col">
        <div class="panel">
          <h2>Convergence &mdash; before any &Delta; (Sec 2a item 1)</h2>
          {render_kpis(ctx["kpis"], decoder)}
        </div>

        <div class="panel">
          <h2>Selection (Sec 3.4)</h2>
          <div class="controls">
            <div>
              <label for="configSelect">Dataset / sweep</label>
              <select id="configSelect">{dropdown1_html}</select>
            </div>
            <div>
              <label for="pointSelect">Operating point</label>
              <select id="pointSelect"></select>
            </div>
          </div>
        </div>

        <div class="panel">
          <h2>Map overlay &mdash; model vs measured (Sec 3.3)</h2>
          <div class="chart-wrap">
            <div id="mapChartWrap"></div>
            <div id="chartTooltip" class="tooltip"></div>
          </div>
          <div id="mapChartLegend" class="chart-legend"></div>
          <div id="mapSparsity" class="sparsity-note"></div>
        </div>

        <div class="panel">
          <h2>Run / sweep details (Sec 3.5)</h2>
          <div id="runDetails"></div>
        </div>

        <div class="panel">
          <h2>Raw data access (Sec 3.7)</h2>
          <div id="rawData"></div>
        </div>

        {render_slope_panel(ctx["slope"])}
        {render_cfd_table(ctx["cfd_rows"])}
        {render_case_table(cases)}
      </div>
      <div class="side-col">
        {render_legend()}
      </div>
    </div>
    """

    return f"""<title>HECC scorecard</title>
<style>{CSS}</style>
{body}
<script>{js}</script>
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
    )
    html = render_html(ctx, cases, decoder)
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
