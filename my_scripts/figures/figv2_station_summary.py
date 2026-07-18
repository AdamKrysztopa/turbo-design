"""FIG-M3 -- where the residual ENTERS the machine: one panel per measurement plane.

    uv run python my_scripts/figures/figv2_station_summary.py

    -> docs/paper/v2/tex/figures/figv2_station_summary.pdf
       docs/paper/v2/tex/figures/figv2_station_summary.png

Three panels, walking downstream through the stage, all on ONE shared vertical scale:

    station 3  TPR30 = P03/P00   impeller + vaneless space
    station 6  TPR60 = P06/P00   + vaned diffuser + bend
    station 7  TPR70 = P07/P00   + EGV

The quantity plotted is the RELATIVE residual, 100·(rig − model)/rig -- the scorecard
payload's own `delta / x_true`, where `delta = x_true - x_model` (scorecard_data.py:209).
NEGATIVE therefore means the MODEL OVER-PREDICTS the pressure ratio, which is the
convention findings 24 and 26 use. (This label previously read "(model − rig)/rig",
which inverted the sign of every number in the footer relative to what is plotted.)
Relative, because
the three planes sit at different absolute pressure ratios and an absolute Δ would make
the downstream panels look worse for no reason other than that the numbers are bigger.
A shared y scale then answers the only question the figure asks: BETWEEN WHICH TWO
PLANES DOES THE RESIDUAL APPEAR?

    It is small at station 3 and large at stations 6 and 7. The step is between 3 and 6.
    That interval contains the VANED DIFFUSER and the BEND -- and NOT the impeller,
    which the station-3 panel exonerates, nor the EGV, which the 6->7 pair exonerates.

This is a localisation, not a diagnosis: the 3->6 interval holds two components and this
figure cannot separate them. It says where to look, and it says so honestly.

Nothing here is typed; see _figv2_style.py for the data contract.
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

PANELS = [
    dict(chan="TPR30", station="station 3", what="impeller + vaneless space"),
    dict(chan="TPR60", station="station 6", what="+ vaned diffuser + bend"),
    dict(chan="TPR70", station="station 7", what="+ EGV"),
]


def main() -> None:
    style()
    data = load()
    sel = rows(data, HARDWARE_KEY)
    buckets = speed_buckets(sel)
    ramp = speed_ramp(buckets)
    build_label = data["cases"][sel[0]["case_id"]]["hardware_label"]

    fig, axes = plt.subplots(1, 3, figsize=(7.1, 3.35), sharey=True)
    fig.subplots_adjust(top=0.775, bottom=0.275, left=0.085, right=0.988, wspace=0.09)

    summary: dict[str, dict[str, float]] = {}

    for ax, panel in zip(axes, PANELS):
        chan = panel["chan"]
        xs = np.array([p["MDOTC"] for p in sel], dtype=float)
        rel = np.array(
            [
                100.0 * channel(data, p, chan)["delta"] / channel(data, p, chan)["x_true"]
                for p in sel
            ],
            dtype=float,
        )
        summary[chan] = dict(
            mean=float(rel.mean()),
            worst=float(np.abs(rel).max()),
            band=float(rel.max() - rel.min()),
        )

        ax.axhline(0.0, color=INK, lw=0.9, ls=(0, (4.0, 2.5)), zorder=4)
        for p, r in zip(sel, rel):
            ax.plot(
                p["MDOTC"],
                r,
                marker="o",
                ms=3.5,
                mfc=ramp[p["speed_bucket"]],
                mec="white",
                mew=0.4,
                ls="",
                zorder=6,
            )

        ax.set_title(panel["station"], fontsize=8.8, fontweight="bold", color=INK, pad=26)
        ax.text(
            0.5,
            1.118,
            panel["what"],
            transform=ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=6.8,
            color=INK_2,
        )
        ax.text(
            0.5,
            1.062,
            chan,
            transform=ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=6.6,
            color=INK_MUTED,
        )
        ax.set_xlabel("corrected mass flow  [lbm/s]")
        # The panel's headline sits in the HEADER, not in the plot box. Stations 6 and 7
        # fill their lower half with data; a stats box placed there would sit on top of
        # the very points that carry the finding.
        s = summary[chan]
        ax.text(
            0.5,
            1.008,
            f"mean {s['mean']:+.2f} %   ·   worst | {s['worst']:.1f} %",
            transform=ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=6.9,
            color=INK_2,
            fontweight="bold",
        )
        tidy(ax, xgrid=True)
        _ = xs  # xs is the panel's own x data; kept explicit for readability

    # The sign convention is stated IN WORDS on the axis, not left to the reader to infer
    # from the symbols. Section 6 of the paper declares the same convention in its prose, and
    # the \Anat* / \Env* macros carry it, so figure and text cannot disagree.
    axes[0].set_ylabel(
        "relative residual  (rig − model)/rig   [%]\nnegative ⇒ the model over-predicts"
    )

    # ---------------------------------------------------------------- legend
    speed_handles = [
        plt.Line2D(
            [], [], marker="o", ls="", ms=4.0, mfc=ramp[b], mec="white", mew=0.4, label=f"{b:g}% Nc"
        )
        for b in buckets
    ]
    fig.legend(
        handles=speed_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.012),
        ncol=len(buckets),
        handletextpad=0.3,
        columnspacing=1.15,
        borderpad=0.0,
        title="shaft speed, sequential light → dark   ·   dashed rule = perfect agreement",
        title_fontsize=6.8,
    )

    # ---------------------------------------------------------------- titles & footer
    fig.suptitle(
        "FIG-M3 — the residual enters between station 3 and station 6.",
        fontsize=10.2,
        fontweight="bold",
        y=1.010,
    )
    fig.text(
        0.5,
        0.930,
        f"NASA HECC, {build_label} build — one shared vertical scale, so the panels are comparable by construction.",
        ha="center",
        va="bottom",
        fontsize=7.4,
        color=INK_2,
    )

    s3, s6, s7 = summary["TPR30"], summary["TPR60"], summary["TPR70"]
    mdot = [p["MDOTC"] for p in sel]
    provenance(
        fig,
        f"{len(sel)} steady rows ({data['steady']['flag']} whitelist, all converged) · "
        f"{len(buckets)} speedlines {', '.join(f'{b:g}' for b in buckets)} % Nc · "
        f"corrected mass flow {min(mdot):.2f}–{max(mdot):.2f} lbm/s.\n"
        f"Mean relative residual: station 3 {s3['mean']:+.2f} %, station 6 {s6['mean']:+.2f} %, "
        f"station 7 {s7['mean']:+.2f} %.  Worst |residual|: {s3['worst']:.1f} % / {s6['worst']:.1f} % / "
        f"{s7['worst']:.1f} %.  Crossing the 3→6 interval multiplies the worst residual by "
        f"{s6['worst'] / s3['worst']:.1f}×; crossing 6→7 changes it by "
        f"{s7['worst'] / s6['worst']:.2f}×.\n"
        "The 3→6 interval contains BOTH the vaned diffuser and the bend; this figure localises the residual to that "
        "interval and cannot separate the two. No uncertainty band is drawn because none is stated for any of the three "
        "channels anywhere in the sources.\n"
        f"All values read at run time from {DATA_PATH.relative_to(REPO)} — the scorecard's own payload "
        f"(built from {Path(data['generated_from']).name}). No number on this figure is typed.",
        y=-0.010,
    )

    save(fig, "figv2_station_summary")

    print(f"\n  build          {build_label}")
    print(f"  rows drawn     {len(sel)}")
    print(f"  speedlines     {len(buckets)}  {buckets}")
    for k, s in summary.items():
        print(
            f"  {k:<6}  mean {s['mean']:+.3f} %   worst |{s['worst']:.2f}| %   spread {s['band']:.2f} pp"
        )


if __name__ == "__main__":
    main()
