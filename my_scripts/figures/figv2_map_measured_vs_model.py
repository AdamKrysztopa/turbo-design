"""FIG-M1 -- the v2 campaign's own map: measured vs model, impeller plane vs stage plane.

    uv run python my_scripts/figures/figv2_map_measured_vs_model.py

    -> docs/paper/v2/tex/figures/figv2_map.pdf
       docs/paper/v2/tex/figures/figv2_map.png

THE CLAIM THIS FIGURE CARRIES (O1 localisation, seen directly):

    TPR30 -- the impeller + vaneless-space plane -- TRACKS the rig across the whole map.
    TPR70 -- the same solve carried through to stage exit -- DEPARTS from it.

    Same rows. Same solve. Same frozen coefficient set. The only difference between the
    two panels is WHERE IN THE MACHINE the comparison is taken. That is what localises
    the defect downstream of station 3, and it is why the two panels sit side by side
    on one axis pair rather than in two separate figures.

Every mark, every count and every number in the footer is read from the scorecard
payload at run time -- see _figv2_style.py for the data contract and the steady-row
refusal. Nothing here is typed.

THE MODEL HULL IS NEVER FLATTERED. It is the convex hull of the points the model
actually reached, by the same monotone-chain routine the scorecard uses. Where it is
smaller than the measured hull, it is drawn smaller: the shortfall is a result.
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
    HULL_MEASURED,
    HULL_MODEL,
    INK,
    INK_2,
    INK_MUTED,
    REPO,
    channel,
    draw_hull,
    load,
    provenance,
    rows,
    save,
    speed_buckets,
    speed_ramp,
    style,
    tidy,
)

# The two planes. Both are diagnostic-only channels in the payload (no stated per-row
# band anywhere in the sources); the figure compares them to EACH OTHER, which is what
# the O1 localisation actually rests on -- not to a band neither of them has.
PANELS = [
    dict(
        key="tpr30",
        chan="TPR30",
        title="TPR30 — impeller + vaneless space",
        sub="station 3 total / inlet total",
    ),
    dict(
        key="tpr70",
        chan="TPR70",
        title="TPR70 — full stage",
        sub="station 7 total / inlet total",
    ),
]


def main() -> None:
    style()
    data = load()
    sel = rows(data, HARDWARE_KEY)
    buckets = speed_buckets(sel)
    ramp = speed_ramp(buckets)

    build_label = data["cases"][sel[0]["case_id"]]["hardware_label"]

    fig, axes = plt.subplots(1, 2, figsize=(7.1, 4.15))
    # Room reserved up top for the two title lines and down bottom for the two legend
    # rows, so that NOTHING is ever laid over the data. The legends are figure-level:
    # both panels share one speed key and one measured/model key, and a key drawn once
    # is a key that cannot disagree with itself.
    fig.subplots_adjust(top=0.855, bottom=0.265, left=0.085, right=0.985, wspace=0.10)

    stats: dict[str, tuple[float, float]] = {}

    for ax, panel in zip(axes, PANELS):
        tkey, mkey = panel["key"] + "_true", panel["key"] + "_model"
        meas = [p for p in sel if p[tkey] is not None and p["MDOTC"] is not None]
        mod = [p for p in sel if p[mkey] is not None and p["MDOTC"] is not None]

        # ---- envelopes first, so the marks sit on top of them
        draw_hull(ax, [(p["MDOTC"], p[tkey]) for p in meas], HULL_MEASURED, False, zorder=3)
        draw_hull(ax, [(p["MDOTC"], p[mkey]) for p in mod], HULL_MODEL, True, zorder=4)

        # ---- model = OPEN RING. Drawn under the measured discs so a coincident pair
        #      still reads as "the disc sits in the ring" rather than hiding it.
        for p in mod:
            ax.plot(
                p["MDOTC"],
                p[mkey],
                marker="o",
                ms=4.0,
                mfc="none",
                mec=ramp[p["speed_bucket"]],
                mew=1.0,
                ls="",
                zorder=5,
            )
        # ---- measured = FILLED DISC, with a thin white ring so dense clusters separate
        for p in meas:
            ax.plot(
                p["MDOTC"],
                p[tkey],
                marker="o",
                ms=3.9,
                mfc=ramp[p["speed_bucket"]],
                mec="white",
                mew=0.45,
                ls="",
                zorder=6,
            )

        # ---- direct speedline labels: colour is never the only cue for identity.
        #      Anchored on the highest-flow MEASURED point of each speed, nudged outward.
        for b in buckets:
            pts = [p for p in meas if p["speed_bucket"] == b]
            if not pts:
                continue
            anchor = max(pts, key=lambda p: p["MDOTC"])
            ax.annotate(
                f"{b:g}%",
                xy=(anchor["MDOTC"], anchor[tkey]),
                xytext=(4.2, -1.0),
                textcoords="offset points",
                fontsize=6.6,
                color=ramp[b],
                fontweight="bold",
                ha="left",
                va="center",
                zorder=7,
            )

        # ---- the panel's own headline number, COMPUTED from the payload
        rel = [
            100.0
            * channel(data, p, panel["chan"])["delta"]
            / channel(data, p, panel["chan"])["x_true"]
            for p in sel
        ]
        mean_rel, worst = float(np.mean(rel)), float(np.max(np.abs(rel)))
        stats[panel["chan"]] = (mean_rel, worst)

        ax.set_xlabel("corrected mass flow  [lbm/s]")
        ax.set_ylabel("total-pressure ratio  [—]")
        ax.set_title(panel["title"], fontsize=8.6, fontweight="bold", color=INK, pad=13.5)
        ax.text(
            0.5,
            1.008,
            panel["sub"],
            transform=ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=6.7,
            color=INK_MUTED,
        )
        ax.text(
            0.035,
            0.965,
            # The sign convention is NOT repeated here: widening this box collides with the
            # top-speed data and the 105 % speedline label. It is stated in words twice
            # already -- in the figure's own footer block below and in the LaTeX caption --
            # which is where a reader looks for it.
            f"mean {mean_rel:+.2f} %   |  worst | {worst:.1f} %",
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=7.0,
            color=INK_2,
            bbox=dict(
                boxstyle="round,pad=0.34",
                fc="white",
                ec=HULL_MODEL if worst > 10 else INK_MUTED,
                lw=0.7,
                alpha=0.94,
            ),
        )
        tidy(ax, xgrid=True)

    # Common y range: the two panels are only comparable if the eye is not rescaled
    # between them. This is the whole point of the figure.
    lo = min(a.get_ylim()[0] for a in axes)
    hi = max(a.get_ylim()[1] for a in axes)
    for a in axes:
        a.set_ylim(lo, hi)
    axes[1].set_ylabel("")

    # ---------------------------------------------------------------- legends
    speed_handles = [
        plt.Line2D(
            [], [], marker="o", ls="", ms=4.2, mfc=ramp[b], mec="white", mew=0.4, label=f"{b:g}% Nc"
        )
        for b in buckets
    ]
    fig.legend(
        handles=speed_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.080),
        ncol=len(buckets),
        handletextpad=0.3,
        columnspacing=1.15,
        borderpad=0.0,
        title="shaft speed, sequential light → dark  (also direct-labelled on each speedline)",
        title_fontsize=6.8,
    )

    role_handles = [
        plt.Line2D(
            [],
            [],
            marker="o",
            ls="",
            ms=4.4,
            mfc=INK_2,
            mec="white",
            mew=0.45,
            label="measured (rig)",
        ),
        plt.Line2D(
            [], [], marker="o", ls="", ms=4.4, mfc="none", mec=INK_2, mew=1.0, label="model"
        ),
        plt.Line2D([], [], color=HULL_MEASURED, lw=1.15, label="measured envelope"),
        plt.Line2D(
            [],
            [],
            color=HULL_MODEL,
            lw=1.15,
            ls=(0, (5.0, 3.0)),
            label="model envelope (not extrapolated)",
        ),
    ]
    fig.legend(
        handles=role_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.008),
        ncol=4,
        handletextpad=0.5,
        columnspacing=1.6,
        borderpad=0.0,
    )

    # ---------------------------------------------------------------- titles & footer
    n30, n70 = stats["TPR30"], stats["TPR70"]
    fig.suptitle(
        "FIG-M1 — the impeller plane tracks; the stage plane departs.",
        fontsize=10.2,
        fontweight="bold",
        y=0.995,
    )
    fig.text(
        0.5,
        0.940,
        f"NASA HECC, {build_label} build — same rows, same solve, same frozen coefficient set; "
        "only the comparison plane changes.",
        ha="center",
        va="bottom",
        fontsize=7.4,
        color=INK_2,
    )

    mdot = [p["MDOTC"] for p in sel]
    provenance(
        fig,
        f"{len(sel)} steady rows ({data['steady']['flag']} whitelist, all converged) · "
        f"{len(buckets)} speedlines {', '.join(f'{b:g}' for b in buckets)} % Nc · "
        f"corrected mass flow {min(mdot):.2f}–{max(mdot):.2f} lbm/s.  "
        f"Signed relative residual (rig − model) / rig, negative ⇒ the model over-predicts: TPR30 mean{n30[0]:+.2f} %, worst |{n30[1]:.2f}| % — "
        f"TPR70 mean {n70[0]:+.2f} %, worst |{n70[1]:.2f}| %.\n"
        "Envelopes are convex hulls of the points ACTUALLY REACHED (monotone chain, the scorecard's own routine) "
        "— never smoothed, never extrapolated toward completeness; where the model reached less of the map, its hull is smaller.\n"
        f"All values read at run time from {DATA_PATH.relative_to(REPO)} — the scorecard's own payload "
        f"(built from {Path(data['generated_from']).name}). No number on this figure is typed.",
        y=-0.010,
    )

    save(fig, "figv2_map")

    print(f"\n  build          {build_label}")
    print(f"  rows drawn     {len(sel)}")
    print(f"  speedlines     {len(buckets)}  {buckets}")
    for k, (m, w) in stats.items():
        print(f"  {k:<6}         mean {m:+.3f} %   worst |{w:.2f}| %")


if __name__ == "__main__":
    main()
