"""EXPLORATORY map anatomy: where the HECC vaned stage residual lives, in (speed x flow).

NOT PRE-REGISTERED. Post-campaign. This script ADDS flow-resolved anatomy on top of the
LOCKED outcome O1; it does not amend, reopen or re-score any verdict. Nothing here is fitted:
it reads the existing solve results (``my_scripts/outputs/results.jsonl``) and the raw archive,
and groups them. No coefficient, no driver and no test is touched.

Origin: the maintainer's inspection of the interactive scorecard for the HECC vaned build
(147 scored rows, 7 speedlines 70-105% Nc) produced four observations --
  (1) TPR30 tracks well across the whole map;
  (2) TPR70 error grows at high power and high flow;
  (3) at the high-flow end the MEASURED TPR70 droops steeply while the MODEL stays flat;
  (4) the station-6 channel (P06/P00) residual grows strongly at high flow, worst at 100/105%.
This script quantifies all four.

Channels (all inlet-normalised total-pressure ratios, so model and rig are comparable under the
corrected convention -- see ``my_scripts/scorecard_data.py``):
    TPR30 = P03/P00  -- vaneless-space exit  {impeller + vaneless}
    TPR60 = P06/P00  -- EGV leading edge     {impeller + vaneless + vaned diffuser + bend}
    TPR70 = P07/P00  -- stage exit           {the whole stage}
and the two LEGS they define, which is what localises the residual:
    L_diff = TPR60 / TPR30   -- vaned diffuser + 90-deg bend
    L_egv  = TPR70 / TPR60   -- exit guide vanes

Residual convention matches the scorecard: ``delta_rel = (measured - model)/measured * 100``.
Negative = model over-predicts pressure ratio.

Rows: the vaned build only (``hardware_key == "vaned_12mil"``), steady settled rows exactly as
the existing pipeline selects them (DFLAG=1 whitelist; all 147 vaned manifest rows carry
DFLAG=1). ``UFLAG`` is read ONLY as the campaign label -- never as a settling flag
(CLAUDE.md rule 7b) -- because the station-6 tap turns out to be campaign-dependent.

    uv run python my_scripts/hecc_map_anatomy.py               # printed tables
    uv run python my_scripts/hecc_map_anatomy.py --csv out.csv # + per-row machine-readable CSV
    uv run python my_scripts/hecc_map_anatomy.py --figs        # + docs/.../figures/map-anatomy-*.png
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
from scorecard_data import (  # noqa: E402
    build_cases,
    load_archive_index,
    load_results,
)

RESULTS = REPO / "my_scripts" / "outputs" / "results.jsonl"
ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"
DECODER_PATH = REPO / "data" / "hecc" / "archive_decoder.json"
FIG_DIR = REPO / "docs" / "new-nasa-data" / "findings" / "figures"

HARDWARE = "vaned_12mil"
CHANNELS = ("TPR30", "TPR60", "TPR70")

# --- metric knobs, all stated, none fitted ---------------------------------------------------
N_EDGE = 3  # points averaged at each end of a speedline for the lo/hi contrast
N_SLOPE = 5  # points used for the end-of-speedline droop slope d(TPR)/d(mdotc)
PLATEAU_PHI = 0.98  # "top band" = points within 2% of the speedline's max corrected flow
ONSET_PCT = 2.0  # droop is called ON when the measured TPR70 residual passes -2% for good
TIGHT_PHI = 0.997  # "tight flow window" at the top speed: the near-vertical throttle segment


# ---------------------------------------------------------------------------- data assembly


def channel(case: dict, name: str, field: str) -> float | None:
    ch = case.get("channels", {}).get(name)
    return None if not ch else ch.get(field)


def leg(case: dict, field: str, num: str, den: str) -> float | None:
    """A LEG is the pressure ratio ACROSS one component group: (downstream TPR)/(upstream TPR).
    Both are inlet-normalised, so the inlet divides out and the leg is the component's own
    total-pressure recovery -- the quantity that localises the residual."""
    a, b = channel(case, num, field), channel(case, den, field)
    if a is None or b is None or not b:
        return None
    return a / b


def rel_residual(case: dict, name: str) -> float | None:
    """(measured - model)/measured, percent. Negative = model over-predicts."""
    t, m = channel(case, name, "x_true"), channel(case, name, "x_model")
    if t is None or m is None or not t:
        return None
    return 100.0 * (t - m) / t


def leg_residual(case: dict, num: str, den: str) -> float | None:
    t, m = leg(case, "x_true", num, den), leg(case, "x_model", num, den)
    if t is None or m is None or not t:
        return None
    return 100.0 * (t - m) / t


def load_anatomy_rows(results_path: Path, archive: Path) -> list[dict]:
    """The vaned-build cases, rebuilt from results.jsonl through the SAME code path the
    scorecard uses, annotated with the archive's UFLAG campaign label and normalised flow."""
    decoder = load_decoder(DECODER_PATH)
    records = load_results(results_path)
    index = load_archive_index(archive, decoder)
    return _annotate(build_cases(records, index, decoder), decoder, archive)


def solve_anatomy_rows(archive: Path = ARCHIVE) -> list[dict]:
    """SELF-CONTAINED variant of ``load_anatomy_rows``: re-solves the vaned rows LIVE.

    ``load_anatomy_rows`` reads ``my_scripts/outputs/results.jsonl``, which is UNTRACKED --
    fine for an interactive study, fatal for a guarded macro generator that must reproduce on
    a clean checkout. This path solves the same rows through the same frozen model
    (``hecc_campaign.solve_case``) instead, exactly as ``hecc_er13d.clearance_slopes_live``
    does for E-R13d. Nothing is tuned; no coefficient is touched.
    """
    import warnings  # noqa: PLC0415

    import hecc_campaign as hc  # noqa: PLC0415

    decoder = load_decoder(DECODER_PATH)
    rows = [r for r in read_map_rows(archive, decoder) if decoder.config_of(r["source_file"])]
    vaned = [r for r in rows if decoder.config_of(r["source_file"]).key == "vaned"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # correlation-range warnings; do not pollute the guard
        records = [hc.solve_case(r) for r in vaned]
    index = load_archive_index(archive, decoder)
    return _annotate(build_cases(records, index, decoder), decoder, archive)


def _annotate(cases: list[dict], decoder, archive: Path) -> list[dict]:
    """Apply the DFLAG=1 steady gate, attach the UFLAG campaign label, and normalise flow."""
    cases = [c for c in cases if c["hardware_key"] == HARDWARE]

    uflag = {}
    dflag = {}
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

    for sb in sorted({c["speed_bucket"] for c in out}):
        line = [c for c in out if c["speed_bucket"] == sb]
        mmax = max(c["MDOTC"] for c in line)
        for c in line:
            c["phi"] = c["MDOTC"] / mmax  # flow as a fraction of this speedline's max
            c["mdotc_max"] = mmax
    return out


def speedlines(rows: list[dict]) -> list[tuple[float, list[dict]]]:
    return [
        (sb, sorted([c for c in rows if c["speed_bucket"] == sb], key=lambda c: c["MDOTC"]))
        for sb in sorted({c["speed_bucket"] for c in rows})
    ]


# ---------------------------------------------------------------------------- metrics


def _mean(vals: list[float | None]) -> float | None:
    v = [x for x in vals if x is not None]
    return st.mean(v) if v else None


def _slope(xs: list[float], ys: list[float]) -> float | None:
    """OLS slope dy/dx. Returns None when x has no spread (a fully vertical throttle line --
    which is itself the signature we are measuring, so it is reported, never silently zeroed)."""
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    if den < 1e-12:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def edge_contrast(line: list[dict], n_edge: int = N_EDGE) -> dict:
    """Mean residual over the n_edge LOWEST-flow settled points vs the n_edge HIGHEST."""
    lo, hi = line[:n_edge], line[-n_edge:]
    out = {
        "n_edge": n_edge,
        "mdotc_lo": _mean([c["MDOTC"] for c in lo]),
        "mdotc_hi": _mean([c["MDOTC"] for c in hi]),
    }
    for ch in CHANNELS:
        out[f"{ch}_lo"] = _mean([rel_residual(c, ch) for c in lo])
        out[f"{ch}_hi"] = _mean([rel_residual(c, ch) for c in hi])
    for name, (a, b) in {
        "Ldiff": ("TPR60", "TPR30"),
        "Legv": ("TPR70", "TPR60"),
        "Ltot": ("TPR70", "TPR30"),
    }.items():
        out[f"{name}_lo"] = _mean([leg_residual(c, a, b) for c in lo])
        out[f"{name}_hi"] = _mean([leg_residual(c, a, b) for c in hi])
    return out


def droop(line: list[dict], ch: str, n_slope: int = N_SLOPE) -> dict:
    """The end-of-speedline droop, TWO ways, because near choke the flow saturates and a
    d(PR)/d(mdot) slope becomes ill-conditioned exactly where the physics is most interesting.

      slope     -- OLS d(TPR)/d(mdotc) over the last n_slope points. Reported for both sides;
                   ``flatness`` = slope_meas / slope_model is observation 3 as one number.
      band_drop -- max(TPR) - min(TPR) over the top-band points (phi >= PLATEAU_PHI). This is
                   the VERTICAL extent of the speedline at essentially fixed corrected flow,
                   and it is immune to the near-zero d(mdot) that breaks the slope.
    """
    tail = line[-n_slope:]
    xs = [c["MDOTC"] for c in tail]
    ym = [channel(c, ch, "x_true") for c in tail]
    yM = [channel(c, ch, "x_model") for c in tail]
    s_meas = None if any(v is None for v in ym) else _slope(xs, ym)
    s_model = None if any(v is None for v in yM) else _slope(xs, yM)

    band = [c for c in line if c["phi"] >= PLATEAU_PHI]
    bm = [channel(c, ch, "x_true") for c in band]
    bM = [channel(c, ch, "x_model") for c in band]
    bm = [v for v in bm if v is not None]
    bM = [v for v in bM if v is not None]

    return {
        "channel": ch,
        "n_slope": len(tail),
        "mdotc_span": max(xs) - min(xs),
        "slope_meas": s_meas,
        "slope_model": s_model,
        "flatness": (s_meas / s_model) if (s_meas is not None and s_model) else None,
        "n_band": len(band),
        "band_mdot_span_pct": 100.0
        * (max(c["MDOTC"] for c in band) - min(c["MDOTC"] for c in band))
        / band[0]["mdotc_max"]
        if band
        else None,
        "band_drop_meas_pct": 100.0 * (max(bm) - min(bm)) / max(bm) if bm else None,
        "band_drop_model_pct": 100.0 * (max(bM) - min(bM)) / max(bM) if bM else None,
    }


def droop_onset(line: list[dict], ch: str = "TPR70", pct: float = ONSET_PCT) -> dict:
    """The flow fraction at which the measured channel departs from the model FOR GOOD.

    phi_onset = the smallest phi such that EVERY settled point at that flow or above has a
    residual more negative than -pct. Below it the model is inside the band; above it, never
    again. Reported with what the MODEL is doing there (its own residual and local slope)."""
    res = [(c["phi"], rel_residual(c, ch), c) for c in line]
    res = [(p, r, c) for p, r, c in res if r is not None]
    if not res:
        return {"channel": ch, "phi_onset": None}
    onset = None
    for i in range(len(res)):
        if all(r < -pct for _, r, _ in res[i:]):
            onset = res[i]
            break
    if onset is None:
        return {"channel": ch, "phi_onset": None, "threshold_pct": pct}
    phi, resid, case = onset
    return {
        "channel": ch,
        "threshold_pct": pct,
        "phi_onset": phi,
        "mdotc_onset": case["MDOTC"],
        "RDG": case["RDG"],
        "resid_at_onset": resid,
        "n_points_above": sum(1 for p, _, _ in res if p >= phi),
        "TPR30_resid_at_onset": rel_residual(case, "TPR30"),
    }


def campaign_p06_audit(rows: list[dict]) -> list[dict]:
    """Station-6 tap sanity, split by campaign. P06 is an EGV-LEADING-EDGE total pressure, so
    the measured ratio P06/P07 must be >= 1: total pressure cannot RISE across a stationary
    row. Where it does, the tap -- not the stage -- is the thing being measured."""
    out = []
    for u in sorted({c["UFLAG"] for c in rows}, key=lambda x: (x is None, x)):
        sub = [c for c in rows if c["UFLAG"] == u]
        r_meas = [
            channel(c, "TPR60", "x_true") / channel(c, "TPR70", "x_true")
            for c in sub
            if channel(c, "TPR60", "x_true") and channel(c, "TPR70", "x_true")
        ]
        r_model = [
            channel(c, "TPR60", "x_model") / channel(c, "TPR70", "x_model")
            for c in sub
            if channel(c, "TPR60", "x_model") and channel(c, "TPR70", "x_model")
        ]
        if not r_meas:
            continue
        out.append(
            {
                "UFLAG": u,
                "n": len(sub),
                "rdg_prefixes": "".join(sorted({str(c["RDG"])[0] for c in sub})),
                "p06_over_p07_meas_med": st.median(r_meas),
                "p06_over_p07_meas_min": min(r_meas),
                "p06_over_p07_meas_max": max(r_meas),
                "frac_below_one": sum(1 for x in r_meas if x < 1.0) / len(r_meas),
                "p06_over_p07_model_med": st.median(r_model) if r_model else None,
            }
        )
    return out


# ---------------------------------------------------------------------------- reporting


def _f(v, w=8, p=2, sign=True):
    if v is None:
        return " " * (w - 2) + "--"
    return f"{v:{'+' if sign else ''}{w}.{p}f}"


def report(rows: list[dict]) -> None:
    lines = speedlines(rows)
    print(
        f"HECC VANED BUILD -- EXPLORATORY map anatomy  (n = {len(rows)} steady settled rows, "
        f"DFLAG=1, {len(lines)} speedlines)"
    )
    print("residual = (measured - model)/measured x 100 ; negative = model OVER-predicts PR\n")

    print(
        "== A. Low-flow vs high-flow residual, per speedline and per channel "
        f"(mean of the {N_EDGE} lowest / {N_EDGE} highest settled mdot_c) =="
    )
    hdr = (
        f"{'Nc%':>5}{'n':>4}{'mdot_lo':>9}{'mdot_hi':>9} | "
        f"{'TPR30 lo':>9}{'hi':>9} | {'TPR60 lo':>9}{'hi':>9} | {'TPR70 lo':>9}{'hi':>9}"
    )
    print(hdr)
    print("-" * len(hdr))
    for sb, line in lines:
        e = edge_contrast(line)
        print(
            f"{sb:5.0f}{len(line):4d}{e['mdotc_lo']:9.3f}{e['mdotc_hi']:9.3f} | "
            f"{_f(e['TPR30_lo'], 9)}{_f(e['TPR30_hi'], 9)} | "
            f"{_f(e['TPR60_lo'], 9)}{_f(e['TPR60_hi'], 9)} | "
            f"{_f(e['TPR70_lo'], 9)}{_f(e['TPR70_hi'], 9)}"
        )

    print("\n== B. Which LEG carries it: recovery across each component group ==")
    print(
        "   L_diff = TPR60/TPR30 (vaned diffuser + bend)   L_egv = TPR70/TPR60 (EGV)"
        "   L_tot = TPR70/TPR30"
    )
    hdr = (
        f"{'Nc%':>5} | {'L_diff lo':>10}{'hi':>10} | {'L_egv lo':>10}{'hi':>10} | "
        f"{'L_tot lo':>10}{'hi':>10}"
    )
    print(hdr)
    print("-" * len(hdr))
    for sb, line in lines:
        e = edge_contrast(line)
        print(
            f"{sb:5.0f} | {_f(e['Ldiff_lo'], 10)}{_f(e['Ldiff_hi'], 10)} | "
            f"{_f(e['Legv_lo'], 10)}{_f(e['Legv_hi'], 10)} | "
            f"{_f(e['Ltot_lo'], 10)}{_f(e['Ltot_hi'], 10)}"
        )

    print(f"\n== C. End-of-speedline droop, MEASURED vs MODEL (last {N_SLOPE} settled points) ==")
    print("   slope = d(TPR)/d(mdot_c) [1/(kg/s)] ; flatness = slope_meas / slope_model")
    print(
        f"   band  = points within {100 * (1 - PLATEAU_PHI):.0f}% of max flow; "
        "band drop = vertical extent of the line there, % of its own max"
    )
    hdr = (
        f"{'Nc%':>5}{'ch':>7} | {'slope_meas':>11}{'slope_mod':>11}{'flatness':>10} | "
        f"{'nband':>6}{'d_mdot%':>9}{'drop_meas%':>11}{'drop_mod%':>10}"
    )
    print(hdr)
    print("-" * len(hdr))
    for sb, line in lines:
        for ch in ("TPR70", "TPR30"):
            d = droop(line, ch)
            print(
                f"{sb:5.0f}{ch:>7} | {_f(d['slope_meas'], 11, 4)}{_f(d['slope_model'], 11, 4)}"
                f"{_f(d['flatness'], 10, 1)} | {d['n_band']:6d}"
                f"{_f(d['band_mdot_span_pct'], 9, 2, False)}"
                f"{_f(d['band_drop_meas_pct'], 11, 2, False)}"
                f"{_f(d['band_drop_model_pct'], 10, 2, False)}"
            )

    print(
        f"\n== D. Droop onset: smallest flow fraction above which TPR70 residual stays below "
        f"-{ONSET_PCT:.0f}% =="
    )
    hdr = (
        f"{'Nc%':>5}{'phi_onset':>11}{'mdot_c':>9}{'RDG':>7}{'resid70':>10}{'resid30':>10}"
        f"{'n_above':>9}"
    )
    print(hdr)
    print("-" * len(hdr))
    for sb, line in lines:
        o = droop_onset(line)
        if o.get("phi_onset") is None:
            print(f"{sb:5.0f}{'--':>11}")
            continue
        print(
            f"{sb:5.0f}{o['phi_onset']:11.3f}{o['mdotc_onset']:9.3f}{o['RDG']:>7}"
            f"{_f(o['resid_at_onset'], 10)}{_f(o['TPR30_resid_at_onset'], 10)}"
            f"{o['n_points_above']:9d}"
        )

    print(
        "\n== E. Station-6 tap audit by CAMPAIGN (UFLAG is the campaign label, NOT a settling "
        "flag -- CLAUDE.md rule 7b) =="
    )
    print(
        "   measured P06/P07 < 1 is physically impossible: total pressure cannot rise "
        "across the EGV."
    )
    hdr = (
        f"{'UFLAG':>6}{'n':>5}{'RDG pfx':>9}{'P06/P07 med':>13}{'min':>9}{'max':>9}"
        f"{'frac<1':>9}{'model med':>11}"
    )
    print(hdr)
    print("-" * len(hdr))
    for a in campaign_p06_audit(rows):
        print(
            f"{str(a['UFLAG']):>6}{a['n']:5d}{a['rdg_prefixes']:>9}"
            f"{a['p06_over_p07_meas_med']:13.4f}{a['p06_over_p07_meas_min']:9.4f}"
            f"{a['p06_over_p07_meas_max']:9.4f}{a['frac_below_one']:9.2f}"
            f"{_f(a['p06_over_p07_model_med'], 11, 4, False)}"
        )


# ---------------------------------------------------------------------------- outputs


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    flat = []
    for c in sorted(rows, key=lambda c: (c["speed_bucket"], c["MDOTC"])):
        rec = {
            "speed_bucket": c["speed_bucket"],
            "NC": round(c["NC"], 3),
            "RDG": c["RDG"],
            "UFLAG": c["UFLAG"],
            "MDOTC": round(c["MDOTC"], 5),
            "phi": round(c["phi"], 5),
        }
        for ch in CHANNELS:
            rec[f"{ch}_meas"] = channel(c, ch, "x_true")
            rec[f"{ch}_model"] = channel(c, ch, "x_model")
            r = rel_residual(c, ch)
            rec[f"{ch}_resid_pct"] = None if r is None else round(r, 4)
        for name, (a, b) in {
            "Ldiff": ("TPR60", "TPR30"),
            "Legv": ("TPR70", "TPR60"),
            "Ltot": ("TPR70", "TPR30"),
        }.items():
            rec[f"{name}_meas"] = leg(c, "x_true", a, b)
            rec[f"{name}_model"] = leg(c, "x_model", a, b)
            r = leg_residual(c, a, b)
            rec[f"{name}_resid_pct"] = None if r is None else round(r, 4)
        flat.append(rec)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat[0].keys()))
        w.writeheader()
        w.writerows(flat)
    print(f"\nwrote {path} ({len(flat)} rows)")


def make_figures(rows: list[dict], out_dir: Path) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not available -- skipping figures")
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = speedlines(rows)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharex=True)
    for ax, ch, ttl in (
        (axes[0], "TPR30", "TPR30 (impeller + vaneless)"),
        (axes[1], "TPR70", "TPR70 (full stage)"),
    ):
        for sb, line in lines:
            x = [c["MDOTC"] for c in line]
            ax.plot(
                x,
                [channel(c, ch, "x_true") for c in line],
                "o-",
                ms=3,
                lw=1.2,
                label=f"{sb:.0f}% meas",
            )
            ax.plot(
                x,
                [channel(c, ch, "x_model") for c in line],
                "s--",
                ms=3,
                lw=1.0,
                alpha=0.6,
                label=f"{sb:.0f}% model",
            )
        ax.set_xlabel("corrected mass flow  [lbm/s]")
        ax.set_ylabel("total-pressure ratio")
        ax.set_title(ttl)
        ax.grid(alpha=0.3)
    axes[1].legend(fontsize=6, ncol=2)
    fig.suptitle("EXPLORATORY -- HECC vaned map: measured (solid) vs model (dashed)")
    fig.tight_layout()
    fig.savefig(out_dir / "map-anatomy-hulls.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 5))
    for sb, line in lines:
        ax.plot(
            [c["phi"] for c in line],
            [rel_residual(c, "TPR70") for c in line],
            "o-",
            ms=3,
            lw=1.2,
            label=f"{sb:.0f}% TPR70",
        )
        ax.plot(
            [c["phi"] for c in line],
            [rel_residual(c, "TPR30") for c in line],
            "^--",
            ms=3,
            lw=0.9,
            alpha=0.5,
            label=f"{sb:.0f}% TPR30",
        )
    ax.axhline(0, color="k", lw=0.8)
    ax.axhline(-ONSET_PCT, color="r", lw=0.8, ls=":")
    ax.set_xlabel("flow fraction  mdot_c / mdot_c,max(speedline)")
    ax.set_ylabel("residual (measured - model)/measured  [%]")
    ax.set_title(
        "EXPLORATORY -- residual vs normalised flow\nTPR70 diverges above phi ~ 0.95; TPR30 does not"
    )
    ax.grid(alpha=0.3)
    ax.legend(fontsize=6, ncol=2)
    fig.tight_layout()
    fig.savefig(out_dir / "map-anatomy-residual-vs-flow.png", dpi=150)
    plt.close(fig)
    print(f"wrote figures to {out_dir}")


def map_anatomy_live(archive: Path = ARCHIVE) -> dict:
    """The finding-24 metrics as a dict, re-solved LIVE -- the macro generator's entry point.

    ⚠️ EXPLORATORY / POST-CAMPAIGN / NOT PRE-REGISTERED. These numbers ADD flow-resolved
    anatomy on top of the locked outcome O1; they amend no verdict and score no
    pre-registration. Nothing here is fitted (docs/DO-NOT-FIT.md); every knob (N_EDGE,
    PLATEAU_PHI, ONSET_PCT, TIGHT_PHI) is a stated module constant, not a tuned parameter.

    Source of record: docs/new-nasa-data/findings/24-exploratory-map-anatomy.md.
    """
    rows = solve_anatomy_rows(archive)
    lines = speedlines(rows)

    r30 = [v for v in (rel_residual(c, "TPR30") for c in rows) if v is not None]
    r70 = [v for v in (rel_residual(c, "TPR70") for c in rows) if v is not None]

    # The worst high-flow stage residual, and TPR30 ON THE SAME ROW -- the contrast that
    # carries "downstream-only": the stage channel collapses where the impeller one does not.
    worst = min(
        (c for c in rows if rel_residual(c, "TPR70") is not None),
        key=lambda c: rel_residual(c, "TPR70"),
    )

    # The tight flow window at the TOP speed: a near-vertical throttle traverse, where the
    # measured stage pressure moves while the corrected flow does not.
    _, top = lines[-1]
    tight = [c for c in top if c["phi"] >= TIGHT_PHI]
    t30 = [rel_residual(c, "TPR30") for c in tight]
    t70 = [rel_residual(c, "TPR70") for c in tight]

    drops = {ch: [droop(line, ch) for _, line in lines] for ch in ("TPR70", "TPR30")}
    onsets = [droop_onset(line) for _, line in lines]
    onsets = [o for o in onsets if o.get("phi_onset") is not None]

    def _band(ch: str, key: str) -> list[float]:
        return [d[key] for d in drops[ch] if d[key] is not None]

    def _ratio(ch: str) -> list[float]:
        return [
            d["band_drop_meas_pct"] / d["band_drop_model_pct"]
            for d in drops[ch]
            if d["band_drop_meas_pct"] is not None and d["band_drop_model_pct"]
        ]

    # Campaign split in the top band -- the P06 tap caveat (FACT-BASE 2a verdict 12).
    top_band = [c for c in rows if c["phi"] >= PLATEAU_PHI]
    camp = {}
    for u in sorted({c["UFLAG"] for c in top_band if c["UFLAG"] is not None}):
        sub = [c for c in top_band if c["UFLAG"] == u]
        camp[u] = {
            "n": len(sub),
            "Ltot": st.median([x for x in (leg_residual(c, "TPR70", "TPR30") for c in sub) if x]),
            "Ldiff": st.median([x for x in (leg_residual(c, "TPR60", "TPR30") for c in sub) if x]),
        }
    p06 = campaign_p06_audit(rows)

    return {
        "exploratory": True,
        "n_rows": len(rows),
        "n_speedlines": len(lines),
        "TPR30_median": st.median(r30),
        "TPR30_min": min(r30),
        "TPR30_max": max(r30),
        "TPR30_mean_abs": st.mean([abs(v) for v in r30]),
        "TPR70_median": st.median(r70),
        "TPR70_min": min(r70),
        "TPR70_max": max(r70),
        "worst_TPR70": rel_residual(worst, "TPR70"),
        "worst_TPR30": rel_residual(worst, "TPR30"),
        "worst_speed_bucket": worst["speed_bucket"],
        "worst_RDG": worst["RDG"],
        "tight_phi": TIGHT_PHI,
        "tight_n": len(tight),
        "tight_speed_bucket": top[0]["speed_bucket"],
        "tight_flow_window_pct": 100.0
        * (max(c["MDOTC"] for c in tight) - min(c["MDOTC"] for c in tight))
        / tight[0]["mdotc_max"],
        "tight_TPR30_span": max(t30) - min(t30),
        "tight_TPR70_span": max(t70) - min(t70),
        "tight_TPR70_min": min(t70),
        "tight_TPR70_max": max(t70),
        "band_phi": PLATEAU_PHI,
        "drop70_meas_lo": min(_band("TPR70", "band_drop_meas_pct")),
        "drop70_meas_hi": max(_band("TPR70", "band_drop_meas_pct")),
        "drop70_model_lo": min(_band("TPR70", "band_drop_model_pct")),
        "drop70_model_hi": max(_band("TPR70", "band_drop_model_pct")),
        "drop70_ratio_lo": min(_ratio("TPR70")),
        "drop70_ratio_hi": max(_ratio("TPR70")),
        "drop30_meas_lo": min(_band("TPR30", "band_drop_meas_pct")),
        "drop30_meas_hi": max(_band("TPR30", "band_drop_meas_pct")),
        "drop30_model_lo": min(_band("TPR30", "band_drop_model_pct")),
        "drop30_model_hi": max(_band("TPR30", "band_drop_model_pct")),
        "drop30_ratio_max": max(_ratio("TPR30")),
        "phi_onset_lo": min(o["phi_onset"] for o in onsets),
        "phi_onset_hi": max(o["phi_onset"] for o in onsets),
        "phi_onset_median": st.median([o["phi_onset"] for o in onsets]),
        "n_above_onset": sum(o["n_points_above"] for o in onsets),
        "frac_above_onset": 100.0 * sum(o["n_points_above"] for o in onsets) / len(rows),
        "campaign_top_band": camp,
        # The two REAL campaigns are UFLAG 0 and 1 (the 18-months-apart rebuild). UFLAG=-1 is a
        # 1-row residue and is deliberately EXCLUDED from the split -- a median over one point
        # is not a campaign. Selecting on the two named labels, never on min()/max() of the set.
        "Ltot_campaign_gap": abs(camp["0"]["Ltot"] - camp["1"]["Ltot"]),
        "Ldiff_campaign_gap": abs(camp["0"]["Ldiff"] - camp["1"]["Ldiff"]),
        "p06_worst_frac_below_one": max(a["frac_below_one"] for a in p06),
        "p06_worst_median": min(a["p06_over_p07_meas_med"] for a in p06),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=RESULTS)
    ap.add_argument("--archive", type=Path, default=ARCHIVE)
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--figs", action="store_true")
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()

    rows = load_anatomy_rows(args.results, args.archive)
    report(rows)
    if args.csv:
        write_csv(rows, args.csv)
    if args.json:
        payload = {
            "exploratory": True,
            "hardware": HARDWARE,
            "n_rows": len(rows),
            "speedlines": [
                {
                    "speed_bucket": sb,
                    "n": len(line),
                    "edge": edge_contrast(line),
                    "droop": {ch: droop(line, ch) for ch in ("TPR70", "TPR30", "TPR60")},
                    "onset": droop_onset(line),
                }
                for sb, line in speedlines(rows)
            ],
            "campaign_p06_audit": campaign_p06_audit(rows),
        }
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, indent=2))
        print(f"\nwrote {args.json}")
    if args.figs:
        make_figures(rows, FIG_DIR)


if __name__ == "__main__":
    main()
