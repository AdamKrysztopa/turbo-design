"""E-R13d -- the clearance-sweep slope (blind headline leg, prereg 03-prereg-r13.md Sec E-R13d).

Governs nothing; it reports. The committed TPR30 slope is the one from the frozen
scorecard driver ``scorecard_data.clearance_slope`` -- this module CALLS it, does not
re-implement it. It adds two things the committed driver does not carry: (1) the SAME
mass-flow-controlled fit on TPR70 (the full-stage plane), and (2) the standard error /
95% CI on the clearance coefficient b, so the D1-vs-D3 call (model within measured
scatter, or too shallow) is a number and not an eyeball.

Method (08 Sec 2.1, "the good one"): OLS  TPR ~ a + b*clearance_mil + c*MDOTC, restricted
to the near-design corrected-speed band (NC >= 97), so omega cancels and mass flow is
controlled. Measured side: ALL band rows. Model side: converged rows only, refused if
the converged fraction < 0.50. Nothing is tuned; no coefficient is touched.

LOCKED CAVEAT (prereg): clearance moves BOTH an internal loss (Jansen clearance) AND
leakage (parasitic). With NO torque channel this sweep cannot separate them; it scores
the SUM only. A D3 verdict says "the SUM is too weak in the model", never that either
mechanism alone is under- or over-modelled.

Run:  uv run python my_scripts/hecc_er13d.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "my_scripts"))

import scorecard_data as sd  # noqa: E402

RESULTS = REPO / "my_scripts" / "outputs" / "results.jsonl"


def _band_rows(cases: list[dict]) -> list[dict]:
    return [
        c
        for c in cases
        if c["config_key"] == "tduct_td00_sweep"
        and c["NC"] is not None
        and c["NC"] >= sd.NEAR_DESIGN_SPEED_NC_MIN
    ]


def _fit_with_se(rows: list[dict], channel: str, x_key: str) -> dict:
    """OLS y ~ a + b*clearance + c*mdotc, returning b as %/mil with its standard error
    and a 95% CI (t, dof=n-3). Same predictors and control as clearance_slope()."""
    usable = [
        r
        for r in rows
        if r["clearance_mean_mil"] is not None
        and r["MDOTC"] is not None
        and r["channels"][channel][x_key] is not None
    ]
    clr = np.array([r["clearance_mean_mil"] for r in usable])
    mdc = np.array([r["MDOTC"] for r in usable])
    y = np.array([r["channels"][channel][x_key] for r in usable])
    n = len(y)
    X = np.column_stack([np.ones(n), clr, mdc])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = n - 3
    sigma2 = float(resid @ resid) / dof
    cov = sigma2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    mean_y = float(y.mean())
    ss_res = float(resid @ resid)
    ss_tot = float(((y - mean_y) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else None
    tcrit = 2.01  # ~ dof 49
    b, se_b = float(beta[1]), float(se[1])
    return {
        "channel": channel,
        "n": n,
        "mean_y": mean_y,
        "r2": r2,
        "pct_per_mil": 100.0 * b / mean_y,
        "se_pct_per_mil": 100.0 * se_b / mean_y,
        "ci95_pct_per_mil": (
            100.0 * (b - tcrit * se_b) / mean_y,
            100.0 * (b + tcrit * se_b) / mean_y,
        ),
        "clearance_levels_mil": sorted({round(v, 1) for v in clr.tolist()}),
    }


def clearance_slopes_live() -> dict:
    """Self-contained E-R13d recompute -- NO results.jsonl.

    Solves the ``tduct_td00_sweep`` archive rows live through the frozen model
    (``hecc_campaign.solve_case``), then runs the SAME mass-flow-controlled OLS as
    ``main()`` (``_fit_with_se`` on ``_band_rows``). This lets the guarded macro generator
    ``paper_numbers_tex.py`` emit the E-R13d numbers on a CLEAN checkout, where
    ``results.jsonl`` is absent -- the reason these were \\TODOnum in the v2 papers. Nothing
    is tuned; no coefficient is touched. Reproduces ``findings/17`` exactly (TPR30 ratio
    0.54, TPR70 0.55). Source: docs/new-nasa-data/findings/17-er13d-result.md.
    """
    import warnings  # noqa: PLC0415

    import hecc_campaign as hc  # noqa: PLC0415
    from hecc_cases import read_map_rows  # noqa: PLC0415

    decoder = sd.load_decoder(sd.DECODER_PATH)
    archive_index = sd.load_archive_index(sd.ARCHIVE_DEFAULT, decoder)
    rows = read_map_rows(sd.ARCHIVE_DEFAULT, decoder)
    sweep = [r for r in rows if decoder.config_of(r["source_file"]).key == "tduct_td00_sweep"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # correlation-range warnings; do not pollute the guard
        records = [hc.solve_case(r) for r in sweep]
    cases = sd.build_cases(records, archive_index, decoder)
    band = _band_rows(cases)
    conv = [c for c in band if c["status"] == "converged"]
    out: dict[str, dict] = {}
    for ch in ("TPR30", "TPR70"):
        meas = _fit_with_se(band, ch, "x_true")
        mod = _fit_with_se(conv, ch, "x_model")
        out[ch] = {
            "measured_pct_per_mil": meas["pct_per_mil"],
            "model_pct_per_mil": mod["pct_per_mil"],
            "ratio": mod["pct_per_mil"] / meas["pct_per_mil"],
            "meas_ci95": meas["ci95_pct_per_mil"],
            "model_ci95": mod["ci95_pct_per_mil"],
        }
    return out


def main() -> int:
    decoder = sd.load_decoder(sd.DECODER_PATH)
    archive_index = sd.load_archive_index(sd.ARCHIVE_DEFAULT, decoder)
    records = sd.load_results(RESULTS)
    cases = sd.build_cases(records, archive_index, decoder)

    # (1) committed TPR30 slope -- straight from the frozen driver.
    committed = sd.clearance_slope(cases, config_key="tduct_td00_sweep")
    print("=== committed clearance_slope() -- TPR30 ===")
    print(
        f"  band {committed['band']}  n_total {committed['n_total']}  "
        f"n_used {committed['n_used']}  refused {committed['refused']}"
    )
    print(
        f"  measured  {committed['measured']['pct_per_mil']:+.4f} %/mil  "
        f"r2 {committed['measured']['r2']:.4f}"
    )
    print(
        f"  model     {committed['model']['pct_per_mil']:+.4f} %/mil  "
        f"r2 {committed['model']['r2']:.4f}"
    )

    # (2) SE / CI, and TPR70 mirror.
    band = _band_rows(cases)
    conv = [c for c in band if c["status"] == "converged"]
    print()
    for ch in ("TPR30", "TPR70"):
        meas = _fit_with_se(band, ch, "x_true")
        mod = _fit_with_se(conv, ch, "x_model")
        z = (mod["pct_per_mil"] - meas["pct_per_mil"]) / meas["se_pct_per_mil"]
        ratio = mod["pct_per_mil"] / meas["pct_per_mil"]
        print(f"=== {ch} (mass-flow-controlled, NC>=97) ===")
        print(
            f"  MEASURED {meas['pct_per_mil']:+.4f} %/mil  "
            f"+/-{meas['se_pct_per_mil']:.4f}(1se)  "
            f"95%CI[{meas['ci95_pct_per_mil'][0]:+.4f},{meas['ci95_pct_per_mil'][1]:+.4f}]  "
            f"r2 {meas['r2']:.4f}  n {meas['n']}"
        )
        print(
            f"  MODEL    {mod['pct_per_mil']:+.4f} %/mil  "
            f"+/-{mod['se_pct_per_mil']:.4f}(1se)  "
            f"95%CI[{mod['ci95_pct_per_mil'][0]:+.4f},{mod['ci95_pct_per_mil'][1]:+.4f}]  "
            f"r2 {mod['r2']:.4f}  n {mod['n']}"
        )
        print(
            f"  sign: measured {'<0' if meas['pct_per_mil'] < 0 else '>=0'}, "
            f"model {'<0' if mod['pct_per_mil'] < 0 else '>=0'}"
        )
        print(
            f"  model/measured magnitude ratio {ratio:.3f}; "
            f"model is {z:+.2f} measured-SE from measured slope"
        )
        print(f"  clearance levels present (mil): {meas['clearance_levels_mil']}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
