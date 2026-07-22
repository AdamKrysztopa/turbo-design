"""THE MAP TRACKER -- one command, one snapshot, appended to a tracked log.

    uv run python my_scripts/map_tracker.py            # print the snapshot
    uv run python my_scripts/map_tracker.py --append   # ALSO append it to the log

Log: ``docs/new-nasa-data/findings/MAP-TRACKER.md``.

WHY THIS EXISTS. Every change to this model gets argued about in prose, and prose does not
show whether the MAP moved. This driver reduces the vaned map to a fixed, small set of
shape numbers and stamps them with the git commit and the coefficient-ledger hash, so that
two snapshots can be put side by side and the question *"did that help?"* has an answer
instead of an opinion.

    🛑 IT RECORDS. IT DOES NOT DECIDE.
    No threshold, no target, no pass/fail, no "improved"/"worse" verdict. It prints
    numbers and a DELTA against the previous snapshot. Whether a delta is an improvement
    is a judgement for a human, made against a pre-registered outcome table -- not a flag
    this file sets. A tracker that graded itself would become a thing to optimise, and
    optimising a tracker is fitting (``docs/DO-NOT-FIT.md``).

    🛑 IT CHANGES NOTHING. Read-only w.r.t. ``turbodesign/``; no coefficient is touched.

WHAT IT TRACKS, AND WHY EACH ONE.

  ``tpr70_resid_median_by_phi``  the stage residual, binned by flow fraction. This is the
        map the maintainer actually looks at. The high-phi bin is where the model fails.
  ``band_drop_meas`` / ``band_drop_model``  the vertical extent of each speedline over its
        own top band -- findings/24's metric, immune to the near-zero d(mdot) near choke
        where a slope is the wrong instrument.
  ``droop_deficit``  measured drop / model drop. The single number that says how much of
        the collapse the model reproduces.
  ``cp_te_meas`` / ``cp_te_model``  the DIFFUSER's own static-pressure recovery at its
        exit (A2.2). A stage number cannot tell you whether the diffuser is the cause;
        this one is measured at the component.
  ``campaign_spread``  the 2013/2014 reproducibility of the measured channel itself, at
        matched corrected flow. **A residual smaller than this number means nothing**
        (gate G5), so it travels WITH the residuals, never in a footnote.

CAMPAIGNS ARE NEVER POOLED IN THE SPREAD ROW, AND FAMILIES ARE NEVER POOLED AT ALL
(plan [2b]; CLAUDE.md rule 7b -- ``UFLAG`` is the campaign label, never a settling flag).
"""

from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import diffuser_cp as dc  # noqa: E402
import speedline_anatomy as sa  # noqa: E402

LOG = REPO / "docs" / "new-nasa-data" / "findings" / "MAP-TRACKER.md"

# Stated selection knobs, identical to findings/24 and /26 so snapshots are comparable with
# the existing record. None is fitted, and none decides anything.
PHI_BINS = ((0.00, 0.90), (0.90, 0.95), (0.95, 0.98), (0.98, 1.01))
TOP_BAND_PHI = 0.98
SPEEDS = (0.70, 0.75, 0.85, 0.90, 0.95, 1.00, 1.05)


def _git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def _ledger_hash() -> str:
    import hecc_campaign as hc

    return hc._ledger_hash()[:12]


def _drop_pct(vals: list) -> float:
    """Vertical extent of a speedline over its top band, as a % of its own maximum."""
    if len(vals) < 2:
        return float("nan")
    return 100.0 * (max(vals) - min(vals)) / max(vals)


def snapshot(config: str = "vaned") -> dict:
    per_speed = {}
    all_rows = []
    for sp in SPEEDS:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rows = sa.ledger(sp, config)
        if not rows:
            continue
        all_rows.extend(rows)
        band = [r for r in rows if r.phi >= TOP_BAND_PHI]
        meas = [r.tpr70_measured for r in band if r.tpr70_measured is not None]
        mod = [r.tpr70_model for r in band if r.tpr70_model is not None]
        dm, dd = _drop_pct(meas), _drop_pct(mod)
        pairs = sa.matched_cross_campaign_pairs(rows)
        spread = [
            100.0
            * abs(a.tpr70_measured - b.tpr70_measured)
            / max(a.tpr70_measured, b.tpr70_measured)
            for a, b in pairs
        ]
        per_speed[f"{sp:.2f}"] = {
            "n_rows": len(rows),
            "n_top_band": len(band),
            "band_drop_meas_pct": dm,
            "band_drop_model_pct": dd,
            "droop_deficit": (dm / dd) if dd and dd == dd and dd != 0 else float("nan"),
            "campaign_spread_tpr70_pct": max(spread) if spread else None,
        }

    resid = {}
    for lo, hi in PHI_BINS:
        sel = [
            100.0 * (r.tpr70_measured - r.tpr70_model) / r.tpr70_measured
            for r in all_rows
            if lo <= r.phi < hi and r.tpr70_measured and r.tpr70_model
        ]
        resid[f"{lo:.2f}-{hi:.2f}"] = {
            "n": len(sel),
            "median_pct": statistics.median(sel) if sel else None,
            "min_pct": min(sel) if sel else None,
        }

    # The DIFFUSER's own recovery, at the diagnosis line (A2.2). One component number, so a
    # stage residual can never again be attributed to the diffuser by assertion alone.
    #
    # THE VANELESS BUILD HAS NO VANED-DIFFUSER TAP ARRAY, and that is physics, not a gap in the
    # archive: there are no vanes to instrument. So K1 (Kurz 2013, plans/29 section 4.4) CANNOT
    # be tested on Cp -- it is tested on the TPR droop above, which both builds do have.
    # Recorded explicitly rather than silently returning an empty dict, because "no number here"
    # and "the number is zero" must never look alike in a tracker.
    cp = {}
    crows = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            crows = dc.cp_profile(0.70, config)
    except FileNotFoundError as exc:
        cp = {"unavailable": f"{exc}"}
    if crows:
        hi = crows[-1]
        te = [t.cp_measured for t in hi.taps if t.r_m >= dc.R4_M * 0.98]
        cp = {
            "speed_frac": 0.70,
            "rdg_highest_flow": hi.rdg,
            "campaign": hi.campaign,
            "cp_te_measured": statistics.median(te) if te else None,
            "cp_te_model": hi.model[1].cp_model if hi.model else None,
            "cp_te_tap_spread": (max(te) - min(te)) if te else None,
        }

    return {
        "git_sha": _git_sha(),
        "coeff_ledger_hash": _ledger_hash(),
        "config_family": sa.FAMILY_VANED if config == "vaned" else sa.FAMILY_VANELESS,
        "config_key": config,
        "n_rows_total": len(all_rows),
        "per_speed": per_speed,
        "tpr70_resid_by_phi": resid,
        "diffuser_cp": cp,
    }


def _fmt(snap: dict) -> str:
    L = []
    L.append(
        f"### snapshot · `{snap['git_sha']}` · ledger `{snap['coeff_ledger_hash']}` "
        f"· {snap['config_family']} · {snap['n_rows_total']} rows"
    )
    L.append("")
    L.append("| Nc | n | n top | meas drop % | model drop % | droop deficit | campaign spread % |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for sp, d in snap["per_speed"].items():
        cs = d["campaign_spread_tpr70_pct"]
        L.append(
            f"| {float(sp):.0%} | {d['n_rows']} | {d['n_top_band']} | "
            f"{d['band_drop_meas_pct']:.2f} | {d['band_drop_model_pct']:.2f} | "
            f"{d['droop_deficit']:.1f} | {'-' if cs is None else f'{cs:.2f}'} |"
        )
    L.append("")
    L.append("| phi bin | n | TPR70 resid median % | worst % |")
    L.append("|---|---:|---:|---:|")
    for k, d in snap["tpr70_resid_by_phi"].items():
        if not d["n"]:
            continue
        L.append(f"| {k} | {d['n']} | {d['median_pct']:.2f} | {d['min_pct']:.2f} |")
    c = snap["diffuser_cp"]
    if c.get("unavailable"):
        L.append("")
        L.append(
            "**Diffuser Cp: NOT MEASURABLE on this build** — a vaneless diffuser has no vanes "
            "to instrument, so there is no tap array. This is physics, not a missing file. "
            "K1 is therefore tested on the TPR droop above, which both builds have."
        )
    elif c:
        L.append("")
        L.append(
            f"**Diffuser Cp at 70 % Nc, highest flow (RDG {c['rdg_highest_flow']}, "
            f"UFLAG {c['campaign']}):** measured **{c['cp_te_measured']:.4f}** "
            f"(tap spread {c['cp_te_tap_spread']:.4f}) vs model "
            f"**{c['cp_te_model']:.4f}**."
        )
    L.append("")
    L.append("> Records only. No threshold, no target, no verdict -- whether a delta is an")
    L.append("> improvement is a human judgement against a pre-registered outcome table.")
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--append", action="store_true", help="append the snapshot to the log")
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--note", default="", help="one line of context for this snapshot")
    # K1 (Kurz et al. 2013, plans/29 section 4.4): the vaneless build is the held-out test of
    # "the collapse is vaned-specific". snapshot() has always taken this argument; only the CLI
    # was missing, which meant the test could not be run from a tracked command.
    # VANED AND VANELESS ARE NEVER POOLED -- each --config produces its OWN snapshot block,
    # labelled with its family. Two segregated families compared, never merged.
    # The key is the DECODER's key, not a friendly name. The vaneless build is `vaneless_bmi`
    # (50 DFLAG=1 rows); passing "vaneless" silently matched nothing and produced a 0-row
    # snapshot -- which looked like "the vaneless build does not droop" rather than "you asked
    # the wrong question". Constrained to the real keys so that failure mode cannot recur.
    ap.add_argument(
        "--config",
        default="vaned",
        choices=["vaned", "vaneless_bmi"],
        help="decoder config key to snapshot (families are NEVER pooled)",
    )
    args = ap.parse_args()

    snap = snapshot(args.config)
    block = _fmt(snap)
    if args.note:
        block += f"\n\n*note: {args.note}*\n"
    print(block)
    if args.json:
        args.json.write_text(json.dumps(snap, indent=1))
    if args.append:
        if not LOG.exists():
            LOG.write_text(
                "# MAP TRACKER — the vaned map, snapshot by snapshot\n\n"
                "Generated by `uv run python my_scripts/map_tracker.py --append`.\n"
                "**Never hand-edited.** Each entry is stamped with the git commit and the\n"
                "frozen-coefficient ledger hash, so a change in the numbers can always be\n"
                "traced to a change in the code or in the coefficients — or to neither,\n"
                "which is itself the finding.\n\n"
                "> This file RECORDS. It contains no target and no verdict.\n\n---\n\n"
            )
        with open(LOG, "a") as fh:
            fh.write("\n" + block + "\n\n---\n")
        print(f"\nappended to {LOG.relative_to(REPO)}")


if __name__ == "__main__":
    main()
