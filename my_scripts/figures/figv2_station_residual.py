"""FIG-M2 -- the station-resolved residual: where in the machine the departure appears.

    uv run python my_scripts/figures/figv2_station_residual.py

    -> docs/paper/v2/tex/figures/figv2_station_residual.pdf
       docs/paper/v2/tex/figures/figv2_station_residual.png

The two station channels that SPLIT the stage, side by side:

    TPR60 = P06 / P00  -- station 6, EGV LEADING EDGE. Everything upstream of the EGV:
                          impeller + vaneless space + vaned diffuser + the bend.
    TPR70 = P07 / P00  -- station 7, STAGE EXIT. The above, plus the EGV.

    The difference between the two columns is EXACTLY the EGV row. If the residual were
    an EGV modelling defect, it would appear between them. Read the bottom row across:
    it does not. The residual is already fully developed at station 6.
    (docs/new-nasa-data/inputs/12-station-map.md: station 6 "splits O1"; the model plane
    is stage_states[1], the diffuser exit taken as the EGV inlet.)

LAYOUT NOTE -- WHY THIS IS NOT A TWIN-AXIS PLOT. The obvious rendering is measured and
model on a left axis with the residual on a right axis. That is a DUAL-AXIS chart, and a
dual-axis chart lets the author set the crossing point and therefore the apparent story:
the two scales are chosen, so the visual agreement is chosen. The same information is
carried here by two panels on a SHARED x axis -- values on top, residual underneath,
zero drawn as a rule -- with nothing decided by the choice of scale.

Nothing on this figure is typed; see _figv2_style.py for the data contract.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from _figv2_style import (  # noqa: E402
    DATA_PATH,
    HARDWARE_KEY,
    INK,
    INK_2,
    INK_MUTED,
    REPO,
    channel,
    load,
    provenance,
    rows,
    save,
    speed_buckets,
    speed_ramp,
    style,
    tidy,
)

COLUMNS = [
    dict(
        chan="TPR60",
        title="station 6 — EGV leading edge",
        sub="TPR60 = $P_{06}/P_{00}$  ·  impeller + vaneless + vaned diffuser + bend",
    ),
    dict(
        chan="TPR70",
        title="station 7 — stage exit",
        sub="TPR70 = $P_{07}/P_{00}$  ·  the same, plus the EGV",
    ),
]


def main() -> None:
    style()
    data = load()
    sel = rows(data, HARDWARE_KEY)
    buckets = speed_buckets(sel)
    ramp = speed_ramp(buckets)
    build_label = data["cases"][sel[0]["case_id"]]["hardware_label"]

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(7.1, 4.75),
        sharex="col",
        gridspec_kw=dict(height_ratios=[1.42, 1.0], hspace=0.13, wspace=0.20),
    )
    fig.subplots_adjust(top=0.815, bottom=0.215, left=0.088, right=0.985)

    summary: dict[str, dict[str, float]] = {}

    for col, spec in enumerate(COLUMNS):
        ax_val, ax_res = axes[0][col], axes[1][col]
        chan = spec["chan"]

        pts = [(p, channel(data, p, chan)) for p in sel]

        # ---------------- top: measured and model, both on ONE axis, in ONE unit
        for p, ch in pts:
            ax_val.plot(
                p["MDOTC"],
                ch["x_model"],
                marker="o",
                ms=3.6,
                mfc="none",
                mec=ramp[p["speed_bucket"]],
                mew=0.95,
                ls="",
                zorder=5,
            )
        for p, ch in pts:
            ax_val.plot(
                p["MDOTC"],
                ch["x_true"],
                marker="o",
                ms=3.5,
                mfc=ramp[p["speed_bucket"]],
                mec="white",
                mew=0.4,
                ls="",
                zorder=6,
            )

        # ---------------- bottom: the residual, signed, against a drawn zero
        ax_res.axhline(0.0, color=INK, lw=0.9, ls=(0, (4.0, 2.5)), zorder=4)
        for p, ch in pts:
            ax_res.plot(
                p["MDOTC"],
                ch["delta"],
                marker="o",
                ms=3.5,
                mfc=ramp[p["speed_bucket"]],
                mec="white",
                mew=0.4,
                ls="",
                zorder=6,
            )

        deltas = np.array([ch["delta"] for _, ch in pts], dtype=float)
        rel = np.array([100.0 * ch["delta"] / ch["x_true"] for _, ch in pts], dtype=float)
        summary[chan] = dict(
            mean=float(deltas.mean()),
            worst=float(np.abs(deltas).max()),
            mean_rel=float(rel.mean()),
            worst_rel=float(np.abs(rel).max()),
        )

        ax_val.set_title(spec["title"], fontsize=8.6, fontweight="bold", color=INK, pad=26)
        ax_val.text(
            0.5,
            1.112,
            spec["sub"],
            transform=ax_val.transAxes,
            ha="center",
            va="bottom",
            fontsize=6.6,
            color=INK_MUTED,
        )
        ax_res.set_xlabel("corrected mass flow  [lbm/s]")
        if col == 0:
            ax_val.set_ylabel("total-pressure ratio  [—]")
            # Sign convention stated IN WORDS, matching Section 6's prose and the \Anat*
            # macros, so the reader never reconciles a symbol against the text.
            ax_res.set_ylabel("residual  Δ = rig − model  [—]\nnegative ⇒ the model over-predicts")

        # The residual's own headline, computed -- placed in the COLUMN HEADER, not in
        # the residual box. Both residual panels run their points right down into the
        # bottom-left corner, so a stats box there would cover the largest residuals on
        # the figure: the very marks the panel exists to show.
        s = summary[chan]
        ax_val.text(
            0.5,
            1.058,
            f"mean Δ {s['mean']:+.3f}  ({s['mean_rel']:+.1f} %)   ·   worst |Δ| {s['worst']:.3f}",
            transform=ax_val.transAxes,
            ha="center",
            va="bottom",
            fontsize=6.9,
            color=INK_2,
            fontweight="bold",
        )
        tidy(ax_val, xgrid=True)
        tidy(ax_res, xgrid=True)

    # One y range per ROW across both columns -- the columns are only comparable if the
    # eye is not rescaled between them, and the comparison IS the figure.
    for row in axes:
        lo = min(a.get_ylim()[0] for a in row)
        hi = max(a.get_ylim()[1] for a in row)
        for a in row:
            a.set_ylim(lo, hi)
    axes[0][1].set_ylabel("")
    axes[1][1].set_ylabel("")

    # ---------------------------------------------------------------- legends
    speed_handles = [
        plt.Line2D(
            [], [], marker="o", ls="", ms=4.0, mfc=ramp[b], mec="white", mew=0.4, label=f"{b:g}% Nc"
        )
        for b in buckets
    ]
    fig.legend(
        handles=speed_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.077),
        ncol=len(buckets),
        handletextpad=0.3,
        columnspacing=1.15,
        borderpad=0.0,
        title="shaft speed, sequential light → dark",
        title_fontsize=6.8,
    )
    role_handles = [
        plt.Line2D(
            [],
            [],
            marker="o",
            ls="",
            ms=4.2,
            mfc=INK_2,
            mec="white",
            mew=0.4,
            label="measured (rig)",
        ),
        plt.Line2D(
            [], [], marker="o", ls="", ms=4.2, mfc="none", mec=INK_2, mew=0.95, label="model"
        ),
        plt.Line2D([], [], color=INK, lw=0.9, ls=(0, (4.0, 2.5)), label="Δ = 0, perfect agreement"),
    ]
    fig.legend(
        handles=role_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.006),
        ncol=3,
        handletextpad=0.5,
        columnspacing=1.9,
        borderpad=0.0,
    )

    # ---------------------------------------------------------------- titles & footer
    fig.suptitle(
        "FIG-M2 — the residual is already fully developed at the EGV leading edge.",
        fontsize=10.2,
        fontweight="bold",
        y=0.995,
    )
    fig.text(
        0.5,
        0.942,
        f"NASA HECC, {build_label} build — the only difference between the two columns is the EGV row.",
        ha="center",
        va="bottom",
        fontsize=7.4,
        color=INK_2,
    )

    s60, s70 = summary["TPR60"], summary["TPR70"]
    mdot = [p["MDOTC"] for p in sel]
    provenance(
        fig,
        f"{len(sel)} steady rows ({data['steady']['flag']} whitelist, all converged) · "
        f"{len(buckets)} speedlines {', '.join(f'{b:g}' for b in buckets)} % Nc · "
        f"corrected mass flow {min(mdot):.2f}–{max(mdot):.2f} lbm/s.\n"
        f"Signed residual Δ = rig − model (negative ⇒ the model over-predicts): station 6 mean{s60['mean']:+.3f} ({s60['mean_rel']:+.2f} %), "
        f"worst |{s60['worst']:.3f}| — station 7 mean {s70['mean']:+.3f} ({s70['mean_rel']:+.2f} %), "
        f"worst |{s70['worst']:.3f}|. Adding the EGV row moves the mean residual by "
        f"{s70['mean'] - s60['mean']:+.3f} — it does NOT grow across the EGV: |mean Δ| at station 7 is "
        f"{abs(s70['mean']) / abs(s60['mean']):.2f}× the value already present at station 6.\n"
        "TPR60 and TPR70 are both diagnostic-only channels — no per-row uncertainty band is stated anywhere in the "
        "sources, so no band is drawn. Two shared-x panels, never a twin y axis.\n"
        f"All values read at run time from {DATA_PATH.relative_to(REPO)} — the scorecard's own payload "
        f"(built from {Path(data['generated_from']).name}). No number on this figure is typed.",
        y=-0.010,
    )

    save(fig, "figv2_station_residual")

    print(f"\n  build          {build_label}")
    print(f"  rows drawn     {len(sel)}")
    print(f"  speedlines     {len(buckets)}  {buckets}")
    for k, s in summary.items():
        print(
            f"  {k:<6}  mean Δ {s['mean']:+.4f} ({s['mean_rel']:+.2f} %)   "
            f"worst |Δ| {s['worst']:.4f} ({s['worst_rel']:.2f} %)"
        )


if __name__ == "__main__":
    main()
