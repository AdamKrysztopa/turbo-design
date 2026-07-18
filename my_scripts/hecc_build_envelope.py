"""EXPLORATORY validation ENVELOPE across all eight HECC builds: where the model is trustworthy.

NOT PRE-REGISTERED. Post-campaign. This script is the POSITIVE counterpart to findings 24/25:
it quantifies AGREEMENT as symmetrically as those quantified disagreement, so Paper A can state
a bounded envelope instead of only a failure. It ADDS to the LOCKED outcome O1 and to E-R13d's
verdict D3; it does not amend, soften, reopen or re-score either. Nothing here is fitted: it
reads the existing solve results (``my_scripts/outputs/results.jsonl``) and the raw archive, and
groups them. No coefficient, no driver and no test is touched.

Origin: the maintainer's inspection of the interactive scorecard's HARDWARE filter. Eight
physical builds are scored there. On the TD00 12 mil seal-dP~0 build (54 rows, 85-100 % Nc) the
maintainer observed the model rings sitting on the measured points for BOTH TPR30 and TPR70
across the whole map -- unlike the vaned build, where TPR70 departs badly at high flow. The
hypothesis under test is therefore:

    the model is sound end-to-end on builds WITHOUT a vaned diffuser, and fails downstream only
    when a vaned diffuser is present.

⚠️ WHAT THIS SCRIPT MAY AND MAY NOT CONCLUDE (docs/paper/v2/tex/FACT-BASE.md Sec 3).
Reporting genuine agreement on a named build, at a named channel, over a named range is the
POINT of this study and is permitted. Writing that the model "matches", "is validated" or "is
vindicated" is NOT, at any residual level. Every number below is a BOUNDED ENVELOPE statement.
The falsification and outcome O1 stand untouched, and nothing here softens them.

⚠️ MEASURAND HONESTY -- carried in the output itself, not left to the reader.
``scorecard_data`` marks TPR30 ``diagnostic_only`` and TPR70 ``no_band`` on EVERY row of all
eight builds, with exactly ONE exception: the vaned design point (RDG 8787), which carries
Braunscheidel's stated +/-0.16 % 2-sigma band. No non-vaned row is scoreable to k-sigma anywhere
(08-design-space.md Sec 5). AGREEMENT ON AN UNBANDED CHANNEL IS NOT A PASSED BAND TEST, and this
driver prints that status beside every build so the two can never be quoted apart.

Channels (inlet-normalised total-pressure ratios, so the rig's reduced plenum and the model's
standard-day inlet divide out -- see ``scorecard_data._model_tpr30`` / ``_model_tpr70``):
    TPR30 = P03/P00  -- vaneless-space exit   {impeller + vaneless space}   present on all 8
    TPR70 = stage    -- stage exit (station 7) {the whole stage}            present on all 8
TPR60 (station 6) is deliberately NOT used: finding 24 established that tap is CAMPAIGN-DEPENDENT
and physically impossible in one campaign, and it exists on the vaned build only. No conclusion
here rests on a P06 level.

Residual convention matches the scorecard and finding 24:
    delta_rel = (measured - model)/measured * 100      negative = model OVER-predicts PR.

Rows: steady settled rows exactly as the existing pipeline selects them -- the DFLAG=1 whitelist.
``UFLAG`` is read ONLY as the campaign label, never as a settling flag (CLAUDE.md rule 7b); the
driver prints the campaign census per build and segments any build that spans more than one.

    uv run python my_scripts/hecc_build_envelope.py               # printed tables
    uv run python my_scripts/hecc_build_envelope.py --csv out.csv # + per-row CSV
    uv run python my_scripts/hecc_build_envelope.py --json out.json
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import statistics as st
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_cases import read_map_rows  # noqa: E402
from hecc_decoder import load_decoder  # noqa: E402
from scorecard_data import (  # noqa: E402
    HARDWARE_ORDER,
    build_cases,
    load_archive_index,
    load_results,
)

RESULTS = REPO / "my_scripts" / "outputs" / "results.jsonl"
ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"
DECODER_PATH = REPO / "data" / "hecc" / "archive_decoder.json"

CHANNELS = ("TPR30", "TPR70")

# --- metric knobs, all stated, none fitted -----------------------------------------------------
# Deliberately IDENTICAL to my_scripts/hecc_map_anatomy.py (finding 24) so the two studies are
# directly comparable. Changing one without the other would break that comparability.
N_EDGE = 3  # points per end of a speedline for the low-flow vs high-flow contrast
PLATEAU_PHI = 0.98  # phi >= this defines the "top band" used for the band-drop metric

# The clearance ladder, in the order the gap opens. VANELESS-ONLY -- see the caveat in `report`.
CLEARANCE_LADDER = ["td00_12mil", "td00_18mil", "td00_24mil", "td00_30mil"]
LADDER_MIL = {"td00_12mil": 12.0, "td00_18mil": 18.0, "td00_24mil": 24.0, "td00_30mil": 30.0}

# Architecture of each build: does it carry a VANED diffuser? This is the hypothesis's splitting
# variable, so it is declared explicitly rather than inferred from a name at use-time.
HAS_VANED_DIFFUSER = {k: (k == "vaned_12mil") for k in HARDWARE_ORDER}


# ---------------------------------------------------------------------------- data assembly


def channel(case: dict, name: str, field: str) -> float | None:
    ch = case.get("channels", {}).get(name)
    return None if not ch else ch.get(field)


def rel_residual(case: dict, name: str) -> float | None:
    """(measured - model)/measured, percent. Negative = model over-predicts."""
    t, m = channel(case, name, "x_true"), channel(case, name, "x_model")
    if t is None or m is None or not t:
        return None
    return 100.0 * (t - m) / t


def load_rows(results_path: Path = RESULTS, archive: Path = ARCHIVE) -> list[dict]:
    """ALL eight builds, rebuilt from results.jsonl through the SAME code path the scorecard
    uses, gated to steady settled rows and annotated with campaign label and normalised flow."""
    decoder = load_decoder(DECODER_PATH)
    cases = build_cases(load_results(results_path), load_archive_index(archive, decoder), decoder)
    return _annotate(cases, decoder, archive)


def _annotate(cases: list[dict], decoder, archive: Path) -> list[dict]:
    """Apply the DFLAG=1 steady gate, attach the UFLAG campaign label, and normalise flow.

    Shared by ``load_rows`` (reads the untracked results.jsonl) and ``solve_envelope_rows``
    (re-solves live), so the two paths cannot drift in how rows are gated or how phi is formed.
    """
    uflag, dflag = {}, {}
    for r in read_map_rows(archive, decoder):
        uflag[(r["source_file"], str(r["RDG"]))] = r.get("UFLAG")
        dflag[(r["source_file"], str(r["RDG"]))] = r.get("DFLAG")

    out = []
    for c in cases:
        key = (c["source_file"], str(c["RDG"]))
        # Steady gate, stated explicitly rather than assumed: DFLAG=1 whitelist (rule 7b).
        if dflag.get(key) != "1":
            continue
        c = dict(c)
        c["UFLAG"] = uflag.get(key)
        out.append(c)

    # phi = flow as a fraction of this (build, speedline)'s own max settled corrected flow. It is
    # normalised PER BUILD -- different builds choke at different flows, so a single global
    # normaliser would smear the high-flow end that is the whole point of the comparison.
    for hk in {c["hardware_key"] for c in out}:
        for sb in {c["speed_bucket"] for c in out if c["hardware_key"] == hk}:
            line = [c for c in out if c["hardware_key"] == hk and c["speed_bucket"] == sb]
            mmax = max(c["MDOTC"] for c in line)
            for c in line:
                c["phi"] = c["MDOTC"] / mmax
                c["mdotc_max"] = mmax
    return out


def solve_envelope_rows(archive: Path = ARCHIVE) -> list[dict]:
    """SELF-CONTAINED variant of ``load_rows``: re-solves ALL EIGHT BUILDS' rows LIVE.

    ``load_rows`` reads ``my_scripts/outputs/results.jsonl``, which is UNTRACKED -- fine for an
    interactive study, fatal for a guarded macro generator that must reproduce on a clean
    checkout. This path solves the same rows through the same frozen model
    (``hecc_campaign.solve_case``) instead, exactly as ``hecc_map_anatomy.solve_anatomy_rows``
    does for finding 24 and ``hecc_er13d.clearance_slopes_live`` does for E-R13d. Nothing is
    tuned; no coefficient is touched; the metric knobs (N_EDGE, PLATEAU_PHI, PHI_BINS,
    PHI_ENVELOPE) are stated module constants, not fitted parameters.
    """
    import warnings  # noqa: PLC0415

    import hecc_campaign as hc  # noqa: PLC0415

    decoder = load_decoder(DECODER_PATH)
    raw = [r for r in read_map_rows(archive, decoder) if decoder.config_of(r["source_file"])]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # correlation-range warnings; do not pollute the guard
        records = [hc.solve_case(r) for r in raw]
    index = load_archive_index(archive, decoder)
    return _annotate(build_cases(records, index, decoder), decoder, archive)


def build_envelope_live(archive: Path = ARCHIVE) -> dict:
    """The finding-26 envelope metrics as a dict, re-solved LIVE -- the macro generator's entry.

    ⚠️ EXPLORATORY / POST-CAMPAIGN / NOT PRE-REGISTERED. These numbers ADD a bounded envelope on
    top of the locked outcome O1; they amend, soften and re-open NO verdict, and the model
    remains falsified on the map. Every positive number here is a BOUNDED ENVELOPE statement --
    "on builds X, at channel Y, over range Z, the residual is R" -- never a verdict, and never a
    passed band test: TPR30 is ``diagnostic_only`` on all eight builds and TPR70 is unbanded on
    573 of 574 rows (see ``scoreable`` in every build summary).

    ⚠️ ONE DEFECT, THREE VIEWS. This is the SAME downstream deficit findings 24 and 25 measure,
    seen from the positive side. It corroborates them; it does NOT add to them.

    Source of record: docs/new-nasa-data/findings/26-exploratory-build-envelope.md.
    """
    rows = solve_envelope_rows(archive)
    builds = {hk: build_summary(rows, hk) for hk in HARDWARE_ORDER}
    builds = {k: v for k, v in builds.items() if v}
    env = envelope_by_phi(rows)
    sampling = {e["hardware_key"]: e for e in edge_sampling(rows)}

    vaned_keys = [k for k, v in builds.items() if v["has_vaned_diffuser"]]
    other_keys = [k for k, v in builds.items() if not v["has_vaned_diffuser"]]
    if len(vaned_keys) != 1:
        raise SystemExit(f"expected exactly one vaned build, got {vaned_keys}")
    vk = vaned_keys[0]

    splits_other = [builds[k]["split_iqr"] for k in other_keys if builds[k]["split_iqr"]]
    dep_other = [
        builds[k]["departure_mean"]["TPR70"]
        for k in other_keys
        if builds[k]["departure_mean"]["TPR70"] is not None
    ]
    med30_other = [builds[k]["stats"]["TPR30"]["median"] for k in other_keys]
    med70_other = [builds[k]["stats"]["TPR70"]["median"] for k in other_keys]

    below = env["below"]["all_builds"]
    # The envelope bound: the widest excursion either channel makes below the onset, over ALL
    # eight builds. Reported as the two-sided bound the section quotes, plus the row count.
    lo = min(below["TPR30"]["min"], below["TPR70"]["min"])
    hi = max(below["TPR30"]["max"], below["TPR70"]["max"])

    return {
        "exploratory": True,
        "n_rows": len(rows),
        "n_builds": len(builds),
        "phi_envelope": env["phi_envelope"],
        "plateau_phi": PLATEAU_PHI,
        "vaned_key": vk,
        # --- the envelope statement (finding 26 Sec 5)
        "env_below_lo": lo,
        "env_below_hi": hi,
        "env_below_n": below["TPR30"]["n"] + below["TPR70"]["n"],
        "env_below_n_rows": len([c for c in rows if c["phi"] < env["phi_envelope"]]),
        "env_below_TPR30_median": below["TPR30"]["median"],
        "env_below_TPR70_median": below["TPR70"]["median"],
        "env_below_vaned_TPR70_lo": env["below"]["vaned"]["TPR70"]["min"],
        "env_below_vaned_TPR70_hi": env["below"]["vaned"]["TPR70"]["max"],
        # --- the split index (finding 26 Sec 3a)
        "split_vaned": builds[vk]["split_iqr"],
        "split_other_lo": min(splits_other),
        "split_other_hi": max(splits_other),
        # --- high-flow departure (finding 26 Sec 3b)
        "departure_vaned_TPR70": builds[vk]["departure_mean"]["TPR70"],
        "departure_other_TPR70_lo": min(dep_other),
        "departure_other_TPR70_hi": max(dep_other),
        # --- exposure asymmetry (finding 26 Sec 7.5) -- MUST ship with any positive claim
        "frac_top_band_vaned": sampling[vk]["frac_top_band"],
        "n_top_band_vaned": sampling[vk]["n_top_band"],
        "max_per_speedline_vaned": sampling[vk]["max_per_speedline"],
        "max_per_speedline_other_lo": min(sampling[k]["max_per_speedline"] for k in other_keys),
        "max_per_speedline_other_hi": max(sampling[k]["max_per_speedline"] for k in other_keys),
        "frac_top_band_other_lo": min(sampling[k]["frac_top_band"] for k in other_keys),
        "frac_top_band_other_hi": max(sampling[k]["frac_top_band"] for k in other_keys),
        # --- whole-map medians, non-vaned family (finding 26 Sec 2)
        "med_other_TPR30_lo": min(med30_other),
        "med_other_TPR30_hi": max(med30_other),
        "med_other_TPR70_lo": min(med70_other),
        "med_other_TPR70_hi": max(med70_other),
        # --- the common-mode high-flow degradation on the non-vaned builds (Sec 4 / Sec 8)
        "topband_other_TPR30_p5": env["bins"]["non_vaned"][-1]["TPR30"]["p5"],
        "topband_other_TPR70_p5": env["bins"]["non_vaned"][-1]["TPR70"]["p5"],
        "topband_vaned_TPR70_median": env["bins"]["vaned"][-1]["TPR70"]["median"],
        "topband_vaned_TPR70_p5": env["bins"]["vaned"][-1]["TPR70"]["p5"],
        "topband_vaned_TPR30_median": env["bins"]["vaned"][-1]["TPR30"]["median"],
        # --- clearance drift, confound-removed (Sec 6). DIRECTION ONLY -- NOT a re-derivation
        #     of E-R13d's verdict D3, which is a different estimator and still governs.
        "clearance_matched": clearance_ladder_matched(rows),
        # --- measurand honesty, carried with the numbers, never left to the reader
        "scoreable": {
            ch: sorted({s for b in builds.values() for s in b["scoreable"][ch]}) for ch in CHANNELS
        },
        "builds": builds,
        "envelope": env,
        "sampling": sampling,
    }


def build_rows(rows: list[dict], hk: str) -> list[dict]:
    return [c for c in rows if c["hardware_key"] == hk]


def speedlines(rows: list[dict]) -> list[tuple[float, list[dict]]]:
    return [
        (sb, sorted([c for c in rows if c["speed_bucket"] == sb], key=lambda c: c["MDOTC"]))
        for sb in sorted({c["speed_bucket"] for c in rows})
    ]


def dedup_physical(rows: list[dict]) -> list[dict]:
    """Drop the manifest DOUBLE-COUNT: TD00 12 mil records 63 RDGs in BOTH the 12Mil file and the
    allClearance file (08-design-space.md Sec 1.1 -- 574 manifest rows, 511 physical points). On
    those shared RDGs ``TPR30`` and ``TPR70`` are string-identical between the two files, so this
    only reweights; it is reported as a sensitivity, never silently applied."""
    seen, out = set(), []
    for c in sorted(rows, key=lambda c: c["source_file"]):
        key = (c["hardware_key"], str(c["RDG"]))
        if key in seen:
            continue
        seen.add(key)
        out.append(c)
    return out


# ---------------------------------------------------------------------------- metrics


def _mean(vals) -> float | None:
    v = [x for x in vals if x is not None]
    return st.mean(v) if v else None


def spread(vals: list[float]) -> dict:
    """Median, inter-quartile range, full range, and the worst-by-magnitude value."""
    v = sorted(vals)
    n = len(v)
    if not n:
        return {}
    q = st.quantiles(v, n=4) if n > 3 else [v[0], st.median(v), v[-1]]
    return {
        "n": n,
        "median": st.median(v),
        "q1": q[0],
        "q3": q[2],
        "iqr": q[2] - q[0],
        "min": v[0],
        "max": v[-1],
        "worst": max(v, key=abs),
    }


def channel_stats(rows: list[dict], ch: str) -> dict:
    """Residual distribution for one channel, plus WHERE the worst row sits."""
    pairs = [(rel_residual(c, ch), c) for c in rows]
    pairs = [(r, c) for r, c in pairs if r is not None]
    if not pairs:
        return {}
    s = spread([r for r, _ in pairs])
    worst_r, worst_c = max(pairs, key=lambda p: abs(p[0]))
    s["worst_at"] = {
        "Nc_pct": worst_c["speed_bucket"],
        "mdotc": worst_c["MDOTC"],
        "phi": worst_c["phi"],
        "RDG": str(worst_c["RDG"]),
        "source_file": worst_c["source_file"],
    }
    return s


def edge_contrast(line: list[dict], n_edge: int = N_EDGE) -> dict:
    """Mean residual over the n_edge LOWEST-flow settled points vs the n_edge HIGHEST -- the
    IDENTICAL low-flow/high-flow contrast finding 24 used, so the two studies compare directly."""
    lo, hi = line[:n_edge], line[-n_edge:]
    out = {
        "n_edge": n_edge,
        "n_line": len(line),
        "mdotc_lo": _mean([c["MDOTC"] for c in lo]),
        "mdotc_hi": _mean([c["MDOTC"] for c in hi]),
    }
    for ch in CHANNELS:
        out[f"{ch}_lo"] = _mean([rel_residual(c, ch) for c in lo])
        out[f"{ch}_hi"] = _mean([rel_residual(c, ch) for c in hi])
        if out[f"{ch}_lo"] is not None and out[f"{ch}_hi"] is not None:
            # The DEPARTURE: how many points the residual moves from the low-flow end to the
            # high-flow end. This is the quantity that is huge on the vaned build's TPR70.
            out[f"{ch}_departure"] = out[f"{ch}_hi"] - out[f"{ch}_lo"]
    return out


def band_drop(line: list[dict], ch: str, plateau_phi: float = PLATEAU_PHI) -> dict:
    """Vertical extent of the speedline over the top band (phi >= plateau_phi), as a percentage
    of its own maximum, MEASURED and MODEL. Finding 24's metric verbatim: near choke the flow
    saturates, so d(PR)/d(mdot) is ill-conditioned exactly where the physics is interesting; the
    band drop is immune to the near-zero d(mdot)."""
    band = [c for c in line if c["phi"] >= plateau_phi]
    out = {"n_band": len(band)}
    for side, field in (("meas", "x_true"), ("model", "x_model")):
        v = [channel(c, ch, field) for c in band]
        v = [x for x in v if x is not None]
        out[f"drop_{side}_pct"] = 100.0 * (max(v) - min(v)) / max(v) if len(v) > 1 else None
    dm, dd = out.get("drop_meas_pct"), out.get("drop_model_pct")
    out["drop_ratio"] = (dm / dd) if (dm is not None and dd) else None
    return out


def build_summary(rows: list[dict], hk: str) -> dict:
    """Everything a paper table row needs for ONE build."""
    g = build_rows(rows, hk)
    if not g:
        return {}
    lines = speedlines(g)
    stats = {ch: channel_stats(g, ch) for ch in CHANNELS}

    # The SPLIT INDEX: how much wider the stage-channel residual is than the impeller-exit
    # channel's, on the same rows. ~1 means the two stations agree equally well; >>1 is the
    # "impeller right / stage wrong" signature.
    s30, s70 = stats["TPR30"], stats["TPR70"]
    split_iqr = (s70["iqr"] / s30["iqr"]) if (s30.get("iqr") and s70.get("iqr")) else None
    split_range = (
        ((s70["max"] - s70["min"]) / (s30["max"] - s30["min"]))
        if (s30.get("max") is not None and (s30["max"] - s30["min"]))
        else None
    )

    # Mean high-flow departure across this build's speedlines, per channel.
    departures = {ch: [] for ch in CHANNELS}
    drops = {ch: {"meas": [], "model": [], "ratio": []} for ch in CHANNELS}
    for _sb, line in lines:
        e = edge_contrast(line)
        for ch in CHANNELS:
            if e.get(f"{ch}_departure") is not None:
                departures[ch].append(e[f"{ch}_departure"])
            b = band_drop(line, ch)
            for k, key in (("meas", "drop_meas_pct"), ("model", "drop_model_pct")):
                if b.get(key) is not None:
                    drops[ch][k].append(b[key])
            if b.get("drop_ratio") is not None:
                drops[ch]["ratio"].append(b["drop_ratio"])

    campaigns = collections.Counter(c["UFLAG"] for c in g)
    return {
        "hardware_key": hk,
        "label": g[0]["hardware_label"],
        "has_vaned_diffuser": HAS_VANED_DIFFUSER[hk],
        "n_rows": len(g),
        "n_physical": len(dedup_physical(g)),
        "n_converged": sum(1 for c in g if c["status"] == "converged"),
        "speeds": sorted({c["speed_bucket"] for c in g}),
        "campaigns": dict(campaigns),
        "spans_campaigns": len(campaigns) > 1,
        "mean_clearance_mil": _mean([c["clearance_mean_mil"] for c in g]),
        "stats": stats,
        "split_iqr": split_iqr,
        "split_range": split_range,
        "departure_mean": {ch: _mean(departures[ch]) for ch in CHANNELS},
        "departure_worst": {
            ch: (max(departures[ch], key=abs) if departures[ch] else None) for ch in CHANNELS
        },
        "band_drop_mean": {ch: {k: _mean(v) for k, v in drops[ch].items()} for ch in CHANNELS},
        # Measurand honesty, carried WITH the numbers (see the module docstring).
        "scoreable": {
            ch: sorted({(c.get("channels", {}).get(ch) or {}).get("scoreable") for c in g})
            for ch in CHANNELS
        },
    }


def clearance_ladder(rows: list[dict]) -> dict:
    """Median residual vs clearance across the TD00 12/18/24/30 mil ladder.

    ⚠️ This is a MEDIAN-OF-RESIDUALS descriptive trend over each build's whole settled map. It is
    NOT E-R13d. E-R13d's verdict D3 is a regression of PR on clearance inside the ~100 % Nc
    MATCHED-FLOW band, computed by the frozen ``scorecard_data.clearance_slope`` and called by
    ``my_scripts/hecc_er13d.py``. The two are different estimators on overlapping rows; this one
    is reported only for its DIRECTION, which must agree with D3, and it may never be quoted as
    re-deriving, refining or replacing D3's slope."""
    out = {"builds": [], "note": "descriptive median trend; NOT the E-R13d estimator"}
    for hk in CLEARANCE_LADDER:
        g = build_rows(rows, hk)
        if not g:
            continue
        row = {"hardware_key": hk, "clearance_mil": LADDER_MIL[hk], "n": len(g)}
        for ch in CHANNELS:
            s = channel_stats(g, ch)
            row[f"{ch}_median"] = s.get("median")
            row[f"{ch}_iqr"] = s.get("iqr")
        out["builds"].append(row)
    # Direction only: sign of the change in median residual from the tightest to the widest gap.
    for ch in CHANNELS:
        v = [b[f"{ch}_median"] for b in out["builds"] if b.get(f"{ch}_median") is not None]
        if len(v) > 1:
            out[f"{ch}_delta_12_to_30"] = v[-1] - v[0]
            out[f"{ch}_monotonic"] = all(a >= b for a, b in zip(v, v[1:]))
    return out


def clearance_ladder_matched(rows: list[dict]) -> dict:
    """The ladder AGAIN, with the ladder's own worst confound removed.

    The four clearance builds do NOT cover the same map: 12 mil carries five speedlines, 30 mil
    carries ONE (100 % Nc, 13 rows). A median over each build's whole map therefore compares
    different (speed, flow) populations, and part of any trend would be that difference rather
    than clearance. This restricts every build to **100 % Nc** (the only speed all four share)
    AND to the corrected-flow interval all four actually span, so the comparison is like-for-like.
    Still a descriptive median, still NOT the E-R13d estimator -- direction only."""
    at100 = {
        hk: [c for c in build_rows(rows, hk) if c["speed_bucket"] == 100.0]
        for hk in CLEARANCE_LADDER
    }
    at100 = {k: v for k, v in at100.items() if v}
    if len(at100) < 2:
        return {}
    lo = max(min(c["MDOTC"] for c in v) for v in at100.values())
    hi = min(max(c["MDOTC"] for c in v) for v in at100.values())
    out = {"speed_bucket": 100.0, "mdotc_lo": lo, "mdotc_hi": hi, "builds": []}
    for hk, v in at100.items():
        g = [c for c in v if lo <= c["MDOTC"] <= hi]
        row = {"hardware_key": hk, "clearance_mil": LADDER_MIL[hk], "n": len(g)}
        for ch in CHANNELS:
            row[f"{ch}_median"] = channel_stats(g, ch).get("median")
        out["builds"].append(row)
    out["builds"].sort(key=lambda b: b["clearance_mil"])
    for ch in CHANNELS:
        v = [b[f"{ch}_median"] for b in out["builds"] if b.get(f"{ch}_median") is not None]
        mils = [b["clearance_mil"] for b in out["builds"] if b.get(f"{ch}_median") is not None]
        if len(v) > 1:
            out[f"{ch}_delta"] = v[-1] - v[0]
            out[f"{ch}_drift_pct_per_mil"] = (v[-1] - v[0]) / (mils[-1] - mils[0])
            out[f"{ch}_monotonic"] = all(a >= b for a, b in zip(v, v[1:]))
    return out


PHI_BINS = [(0.0, 0.85), (0.85, 0.90), (0.90, 0.95), (0.95, 0.98), (0.98, 1.001)]
PHI_ENVELOPE = 0.95  # the boundary finding 24 independently located as the divergence onset


def envelope_by_phi(rows: list[dict]) -> dict:
    """Residual vs NORMALISED FLOW, split by architecture -- the actual envelope boundary.

    Grouping by build alone confounds architecture with WHERE ON THE MAP each build was run.
    Binning in phi separates them, and it is the same coordinate finding 24 used, so the two
    studies land on the same axis."""

    def stats(group: list[dict], ch: str) -> dict:
        v = sorted(x for x in (rel_residual(c, ch) for c in group) if x is not None)
        if len(v) < 3:
            return {"n": len(v)}
        n = len(v)
        return {
            "n": n,
            "median": st.median(v),
            "p5": v[max(0, int(0.05 * n))],
            "p95": v[min(n - 1, int(0.95 * n))],
            "min": v[0],
            "max": v[-1],
            "worst": max(v, key=abs),
        }

    out = {"phi_envelope": PHI_ENVELOPE, "bins": {}, "below": {}}
    for arch, want in (("vaned", True), ("non_vaned", False)):
        grp = [c for c in rows if HAS_VANED_DIFFUSER[c["hardware_key"]] is want]
        out["bins"][arch] = [
            {
                "lo": a,
                "hi": b,
                **{ch: stats([c for c in grp if a <= c["phi"] < b], ch) for ch in CHANNELS},
            }
            for a, b in PHI_BINS
        ]
        below = [c for c in grp if c["phi"] < PHI_ENVELOPE]
        out["below"][arch] = {ch: stats(below, ch) for ch in CHANNELS}
    allbelow = [c for c in rows if c["phi"] < PHI_ENVELOPE]
    out["below"]["all_builds"] = {ch: stats(allbelow, ch) for ch in CHANNELS}
    return out


def edge_sampling(rows: list[dict]) -> list[dict]:
    """How densely does each build's map SAMPLE the near-choke edge where the vaned build fails?

    This is the exposure question, and it must be answered before any build is called 'clean':
    a build whose speedlines stop short of the near-vertical throttle line has not been TESTED
    in the regime that breaks the vaned build, so its agreement there is untested, not passed."""
    out = []
    for hk in HARDWARE_ORDER:
        g = build_rows(rows, hk)
        if not g:
            continue
        per_line = {}
        total = 0
        for sb, line in speedlines(g):
            n = len([c for c in line if c["phi"] >= PLATEAU_PHI])
            per_line[sb] = n
            total += n
        out.append(
            {
                "hardware_key": hk,
                "label": g[0]["hardware_label"],
                "n_rows": len(g),
                "n_top_band": total,
                "frac_top_band": total / len(g),
                "per_speedline": per_line,
                "max_per_speedline": max(per_line.values()) if per_line else 0,
            }
        )
    return out


# ---------------------------------------------------------------------------- reporting


def _f(v, w=8, p=2, sign=True):
    if v is None:
        return " " * (w - 2) + "--"
    return f"{v:{'+' if sign else ''}{w}.{p}f}"


def report(rows: list[dict]) -> dict:
    summaries = [s for s in (build_summary(rows, hk) for hk in HARDWARE_ORDER) if s]

    print(
        f"HECC BUILD ENVELOPE -- EXPLORATORY, post-campaign, NOT pre-registered  "
        f"({len(rows)} steady settled rows, DFLAG=1, {len(summaries)} builds)"
    )
    print("residual = (measured - model)/measured x 100 ; negative = model OVER-predicts PR")
    print(
        "⚠️ TPR30 is DIAGNOSTIC (no published band, any build); TPR70 has a stated band on ONE row\n"
        "   only (the vaned design point). Agreement below is a BOUNDED ENVELOPE, never a band test.\n"
    )

    print("== A. Per-build residual distribution, both channels, all settled rows ==")
    hdr = (
        f"{'build':24s}{'vaned?':>7}{'n':>5}{'uniq':>6} | "
        f"{'T30 med':>9}{'IQR':>7}{'T30 wst':>9} | {'T70 med':>9}{'IQR':>7}{'T70 wst':>9} | "
        f"{'IQR70/30':>9}"
    )
    print(hdr)
    print("-" * len(hdr))
    for s in summaries:
        a, b = s["stats"]["TPR30"], s["stats"]["TPR70"]
        print(
            f"{s['label']:24s}{'YES' if s['has_vaned_diffuser'] else 'no':>7}"
            f"{s['n_rows']:5d}{s['n_physical']:6d} | "
            f"{_f(a.get('median'), 9)}{_f(a.get('iqr'), 7, sign=False)}{_f(a.get('worst'), 9)} | "
            f"{_f(b.get('median'), 9)}{_f(b.get('iqr'), 7, sign=False)}{_f(b.get('worst'), 9)} | "
            f"{_f(s.get('split_iqr'), 9, sign=False)}"
        )

    print("\n   worst-row location (where the largest-magnitude residual sits):")
    for s in summaries:
        for ch in CHANNELS:
            w = s["stats"][ch].get("worst_at")
            if w:
                print(
                    f"     {s['label']:24s}{ch:6s}{_f(s['stats'][ch]['worst'], 9)} at "
                    f"Nc={w['Nc_pct']:.0f}%  mdotc={w['mdotc']:.3f}  phi={w['phi']:.3f}  "
                    f"RDG {w['RDG']}"
                )

    print(
        f"\n== B. Low-flow vs high-flow contrast, per build per speedline "
        f"(mean of {N_EDGE} lowest / {N_EDGE} highest settled mdot_c) =="
    )
    print("   DEPARTURE = (high-flow mean residual) - (low-flow mean residual), in points.")
    hdr = (
        f"{'build':24s}{'Nc%':>5}{'n':>4} | {'T30 lo':>8}{'T30 hi':>8}{'T30 dep':>9} | "
        f"{'T70 lo':>8}{'T70 hi':>8}{'T70 dep':>9}"
    )
    print(hdr)
    print("-" * len(hdr))
    for s in summaries:
        g = build_rows(rows, s["hardware_key"])
        for sb, line in speedlines(g):
            e = edge_contrast(line)
            print(
                f"{s['label']:24s}{sb:5.0f}{e['n_line']:4d} | "
                f"{_f(e.get('TPR30_lo'), 8)}{_f(e.get('TPR30_hi'), 8)}"
                f"{_f(e.get('TPR30_departure'), 9)} | "
                f"{_f(e.get('TPR70_lo'), 8)}{_f(e.get('TPR70_hi'), 8)}"
                f"{_f(e.get('TPR70_departure'), 9)}"
            )

    print(
        f"\n== C. Is the high-flow departure PRESENT or ABSENT? (top band phi >= {PLATEAU_PHI}) =="
    )
    print("   drop = vertical extent of the speedline in the top band, % of its own max.")
    print("   ratio = measured drop / model drop. Finding 24 found 10x-45x on the vaned TPR70.")
    hdr = (
        f"{'build':24s} | {'T30 meas':>9}{'T30 mdl':>9}{'ratio':>8} | "
        f"{'T70 meas':>9}{'T70 mdl':>9}{'ratio':>8} | {'T70 dep':>9}"
    )
    print(hdr)
    print("-" * len(hdr))
    for s in summaries:
        d30, d70 = s["band_drop_mean"]["TPR30"], s["band_drop_mean"]["TPR70"]
        print(
            f"{s['label']:24s} | "
            f"{_f(d30.get('meas'), 9, sign=False)}{_f(d30.get('model'), 9, sign=False)}"
            f"{_f(d30.get('ratio'), 8, 1, sign=False)} | "
            f"{_f(d70.get('meas'), 9, sign=False)}{_f(d70.get('model'), 9, sign=False)}"
            f"{_f(d70.get('ratio'), 8, 1, sign=False)} | "
            f"{_f(s['departure_mean']['TPR70'], 9)}"
        )

    print("\n== D. Campaign census (UFLAG = CAMPAIGN, never a settling flag -- rule 7b) ==")
    for s in summaries:
        flag = "  <-- SPANS CAMPAIGNS, segment before quoting" if s["spans_campaigns"] else ""
        print(f"   {s['label']:24s} n={s['n_rows']:4d}  UFLAG={s['campaigns']}{flag}")

    print("\n== E. Clearance ladder, TD00 12/18/24/30 mil (E-R13d's sweep hardware) ==")
    print("   ⚠️ VANELESS-ONLY sweep (archive confound). ⚠️ Descriptive medians, NOT the E-R13d")
    print("      estimator -- direction only; D3's slope stands as the quoted result.")
    lad = clearance_ladder(rows)
    hdr = f"{'build':16s}{'mil':>6}{'n':>5} | {'T30 med':>9}{'T30 IQR':>9} | {'T70 med':>9}{'T70 IQR':>9}"
    print(hdr)
    print("-" * len(hdr))
    for b in lad["builds"]:
        print(
            f"{b['hardware_key']:16s}{b['clearance_mil']:6.0f}{b['n']:5d} | "
            f"{_f(b.get('TPR30_median'), 9)}{_f(b.get('TPR30_iqr'), 9, sign=False)} | "
            f"{_f(b.get('TPR70_median'), 9)}{_f(b.get('TPR70_iqr'), 9, sign=False)}"
        )
    for ch in CHANNELS:
        print(
            f"   {ch}: median residual moves {_f(lad.get(f'{ch}_delta_12_to_30'), 6)} points "
            f"from 12 to 30 mil; monotonic = {lad.get(f'{ch}_monotonic')}"
        )

    print(
        "\n== E2. The SAME ladder, confound removed: 100 % Nc only, matched corrected-flow band =="
    )
    ladm = clearance_ladder_matched(rows)
    if ladm:
        print(
            f"   all four builds restricted to Nc=100 % and mdot_c in "
            f"[{ladm['mdotc_lo']:.3f}, {ladm['mdotc_hi']:.3f}] kg/s"
        )
        hdr = f"{'build':16s}{'mil':>6}{'n':>5} | {'T30 med':>9} | {'T70 med':>9}"
        print(hdr)
        print("-" * len(hdr))
        for b in ladm["builds"]:
            print(
                f"{b['hardware_key']:16s}{b['clearance_mil']:6.0f}{b['n']:5d} | "
                f"{_f(b.get('TPR30_median'), 9)} | {_f(b.get('TPR70_median'), 9)}"
            )
        for ch in CHANNELS:
            print(
                f"   {ch}: {_f(ladm.get(f'{ch}_delta'), 6)} points over 12->30 mil = "
                f"{_f(ladm.get(f'{ch}_drift_pct_per_mil'), 7, 3)} %/mil residual drift; "
                f"monotonic = {ladm.get(f'{ch}_monotonic')}"
            )

    print("\n== G. EXPOSURE: how densely does each build sample the near-choke edge? ==")
    print(f"   Rows with phi >= {PLATEAU_PHI}. A build that does not DWELL on the near-vertical")
    print("   throttle line has not been tested in the regime that breaks the vaned build.")
    hdr = f"{'build':24s}{'n':>5}{'top band':>10}{'frac':>8}{'max/line':>10}"
    print(hdr)
    print("-" * len(hdr))
    for e in edge_sampling(rows):
        print(
            f"{e['label']:24s}{e['n_rows']:5d}{e['n_top_band']:10d}"
            f"{e['frac_top_band']:8.2f}{e['max_per_speedline']:10d}"
        )

    print("\n== H. THE ENVELOPE: residual vs normalised flow, by architecture ==")
    env = envelope_by_phi(rows)
    for arch in ("non_vaned", "vaned"):
        print(f"\n   {'NON-VANED (7 builds)' if arch == 'non_vaned' else 'VANED (1 build)'}")
        hdr = (
            f"{'phi bin':>12}{'n':>5} | {'T30 med':>9}{'p5':>9}{'p95':>9} | "
            f"{'T70 med':>9}{'p5':>9}{'p95':>9}"
        )
        print(hdr)
        print("   " + "-" * (len(hdr) - 3))
        for b in env["bins"][arch]:
            a30, a70 = b["TPR30"], b["TPR70"]
            if a30.get("median") is None:
                print(
                    f"{b['lo']:.2f}-{b['hi']:.2f}".rjust(12) + f"{a30.get('n', 0):5d} |  (too few)"
                )
                continue
            print(
                f"{b['lo']:.2f}-{b['hi']:.2f}".rjust(12) + f"{a30['n']:5d} | "
                f"{_f(a30['median'], 9)}{_f(a30['p5'], 9)}{_f(a30['p95'], 9)} | "
                f"{_f(a70['median'], 9)}{_f(a70['p5'], 9)}{_f(a70['p95'], 9)}"
            )
    print(f"\n   ENVELOPE STATEMENT -- all settled rows BELOW phi = {env['phi_envelope']}:")
    for arch in ("all_builds", "non_vaned", "vaned"):
        for ch in CHANNELS:
            s = env["below"][arch][ch]
            if s.get("median") is None:
                continue
            print(
                f"     {arch:12s}{ch:6s} n={s['n']:4d}  median {_f(s['median'], 7)}  "
                f"range [{_f(s['min'], 7)}, {_f(s['max'], 7)}]  worst {_f(s['worst'], 7)}"
            )

    print("\n== F. Measurand / band status, carried with the numbers ==")
    for s in summaries:
        print(
            f"   {s['label']:24s} TPR30 {s['scoreable']['TPR30']}   TPR70 {s['scoreable']['TPR70']}"
        )

    return {
        "builds": summaries,
        "clearance_ladder": lad,
        "clearance_ladder_matched": ladm,
        "edge_sampling": edge_sampling(rows),
        "envelope_by_phi": env,
        "n_rows": len(rows),
    }


# ---------------------------------------------------------------------------- outputs


def write_csv(rows: list[dict], path: Path) -> None:
    cols = [
        "hardware_key",
        "hardware_label",
        "source_file",
        "RDG",
        "UFLAG",
        "status",
        "speed_bucket",
        "MDOTC",
        "phi",
        "clearance_mean_mil",
        "TPR30_meas",
        "TPR30_model",
        "TPR30_resid",
        "TPR70_meas",
        "TPR70_model",
        "TPR70_resid",
    ]
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for c in sorted(rows, key=lambda c: (c["hardware_key"], c["speed_bucket"], c["MDOTC"])):
            rec = {k: c.get(k) for k in cols if k in c}
            rec["hardware_label"] = c["hardware_label"]
            rec["RDG"] = str(c["RDG"])
            for ch in CHANNELS:
                rec[f"{ch}_meas"] = channel(c, ch, "x_true")
                rec[f"{ch}_model"] = channel(c, ch, "x_model")
                rec[f"{ch}_resid"] = rel_residual(c, ch)
            w.writerow(rec)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=RESULTS)
    ap.add_argument("--archive", type=Path, default=ARCHIVE)
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()

    rows = load_rows(args.results, args.archive)
    out = report(rows)
    if args.csv:
        write_csv(rows, args.csv)
        print(f"\nwrote {args.csv} ({len(rows)} rows)")
    if args.json:
        args.json.write_text(json.dumps(out, indent=2, default=str))
        print(f"wrote {args.json}")


if __name__ == "__main__":
    main()
