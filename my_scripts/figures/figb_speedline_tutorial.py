"""FIG-B1 -- the TUTORIAL speedline figure for Paper B (the user's guide).

    uv run python my_scripts/figures/figb_speedline_tutorial.py

    -> docs/paper/v2/tex/figures/figb_speedline.pdf
       docs/paper/v2/tex/figures/figb_speedline.png

WHY THIS FIGURE EXISTS, AND WHY IT IS NOT fig07/figv2_map
--------------------------------------------------------------------------------------
Paper B is a GUIDE. Its off-design section teaches three things and only three:

    (1) what a speedline IS -- a sweep of mass flow at fixed shaft speed;
    (2) how to read its HIGH-FLOW end (choke: the line turns down at almost
        constant corrected flow);
    (3) how to read its LOW-FLOW end (surge/stall: a boundary a steady meanline
        solver does not predict, so the line simply keeps going).

The falsification figures (fig07_hecc_speedline, fig02_the_map, figv2_map) carry panel
titles and callout boxes that ARGUE Paper A's case -- "FALSIFIED beyond the instrument",
"the stage plane departs", the three-machine sign split. That argument belongs in Paper A.
Here it would be off-topic and, at print size, illegible.

So this figure is deliberately NEUTRAL: no verdict language, no callout boxes, one short
provenance line. It still shows the model against the measurement -- a guide that hid the
residual would be dishonest -- but it labels the anatomy, not the argument. The size and
direction of the high-flow departure is stated in the caption and in Paper B section 5,
in prose, from generated macros.

DATA
--------------------------------------------------------------------------------------
Read at run time from the scorecard payload via _figv2_style.load(), the same steady
(DFLAG=1) row set every other v2 map figure uses. Nothing here is typed.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.pyplot as plt  # noqa: E402

from _figv2_style import (  # noqa: E402
    DATA_PATH,
    HULL_MODEL,
    INK,
    INK_2,
    INK_MUTED,
    REPO,
    load,
    provenance,
    rows,
    save,
    speed_buckets,
    speed_ramp,
    style,
    tidy,
)

# The speed whose line is anatomised on the left. 100 % Nc is the design speed and the
# best-populated line in the archive; it is selected by VALUE, and the script fails loudly
# if the payload does not carry it rather than silently drawing a different speed.
TEACHING_SPEED = 100.0

# The channel. TPR70 is the STAGE total-pressure ratio -- the quantity `op.stage_PR`
# returns in the tutorial's own sweep listing, so the figure and the code agree.
KEY, CHAN = "tpr70", "TPR70"


def _line(sel, bucket, key):
    """One speedline's (mdot, value) pairs, sorted in flow -- the sweep's own order."""
    pts = [
        (p["MDOTC"], p[key])
        for p in sel
        if p["speed_bucket"] == bucket and p[key] is not None and p["MDOTC"] is not None
    ]
    return sorted(pts)


def main() -> None:
    style()
    data = load()
    sel = rows(data)
    buckets = speed_buckets(sel)
    if TEACHING_SPEED not in buckets:
        raise SystemExit(
            f"speed bucket {TEACHING_SPEED:g} % Nc absent from the payload "
            f"(present: {buckets}); pick one that exists rather than drawing another."
        )
    ramp = speed_ramp(buckets)
    build_label = data["cases"][sel[0]["case_id"]]["hardware_label"]

    fig, (ax_one, ax_all) = plt.subplots(1, 2, figsize=(7.1, 3.55))
    fig.subplots_adjust(top=0.855, bottom=0.235, left=0.085, right=0.985, wspace=0.24)

    # ================================================== LEFT: one speedline, annotated
    meas = _line(sel, TEACHING_SPEED, KEY + "_true")
    mod = _line(sel, TEACHING_SPEED, KEY + "_model")

    ax_one.plot(
        [q[0] for q in meas],
        [q[1] for q in meas],
        marker="o",
        ms=4.2,
        mfc=INK_2,
        mec="white",
        mew=0.5,
        ls="-",
        lw=0.9,
        color=INK_2,
        zorder=6,
        label="measured (rig)",
    )
    ax_one.plot(
        [q[0] for q in mod],
        [q[1] for q in mod],
        marker="o",
        ms=4.2,
        mfc="none",
        mec=HULL_MODEL,
        mew=1.0,
        ls=(0, (5.0, 3.0)),
        lw=0.9,
        color=HULL_MODEL,
        zorder=5,
        label="model (this tutorial's sweep)",
    )

    # ---- the two ends, labelled as ANATOMY. Both anchors are data points, not guesses.
    #      `hi` is the HIGHEST-FLOW settled point (bottom right of the line: the rig's
    #      choke end) and `lo` the LOWEST-FLOW one (top left: the throttled end). The
    #      y-limits are taken from the values actually plotted, so neither end can be
    #      clipped off the axes by a hand-chosen range.
    hi = max(meas)
    lo = min(meas)
    ys = [q[1] for q in meas] + [q[1] for q in mod]
    span = max(ys) - min(ys)
    ax_one.set_ylim(min(ys) - 0.10 * span, max(ys) + 0.26 * span)

    ax_one.annotate(
        "low-flow end: SURGE / STALL —\nunsteady, and not predicted by\na steady meanline solve",
        xy=lo,
        xytext=(0.055, 0.34),
        textcoords="axes fraction",
        fontsize=6.6,
        color=INK_2,
        ha="left",
        va="top",
        linespacing=1.45,
        arrowprops=dict(arrowstyle="->", color=INK_MUTED, lw=0.7, shrinkB=3),
        zorder=8,
    )
    ax_one.annotate(
        "high-flow end: CHOKE —\nthe measured line turns down\nat nearly constant flow",
        xy=hi,
        xytext=(0.975, 0.965),
        textcoords="axes fraction",
        fontsize=6.6,
        color=INK_2,
        ha="right",
        va="top",
        linespacing=1.45,
        arrowprops=dict(arrowstyle="->", color=INK_MUTED, lw=0.7, shrinkB=3),
        zorder=8,
    )

    ax_one.set_xlabel("corrected mass flow  [lbm/s]")
    ax_one.set_ylabel("stage total-pressure ratio  [—]")
    ax_one.set_title(
        f"one speedline, {TEACHING_SPEED:g} % Nc — and its two ends",
        fontsize=8.4,
        fontweight="bold",
        color=INK,
        pad=6,
    )
    ax_one.legend(loc="lower left", fontsize=6.8, borderpad=0.0, handletextpad=0.5, ncol=1)
    tidy(ax_one, xgrid=True)

    # ================================================== RIGHT: the family = the map
    for b in buckets:
        for key, kw in (
            (KEY + "_true", dict(mfc=ramp[b], mec="white", mew=0.45, ls="-")),
            (KEY + "_model", dict(mfc="none", mec=ramp[b], mew=0.9, ls=(0, (4.0, 2.5)))),
        ):
            pts = _line(sel, b, key)
            if not pts:
                continue
            ax_all.plot(
                [q[0] for q in pts],
                [q[1] for q in pts],
                marker="o",
                ms=3.2,
                lw=0.7,
                color=ramp[b],
                zorder=5,
                **kw,
            )
        anchor = max(_line(sel, b, KEY + "_true") or [(0, 0)])
        ax_all.annotate(
            f"{b:g}%",
            xy=anchor,
            xytext=(4.0, -1.0),
            textcoords="offset points",
            fontsize=6.4,
            color=ramp[b],
            fontweight="bold",
            ha="left",
            va="center",
            zorder=7,
        )

    ax_all.set_xlabel("corrected mass flow  [lbm/s]")
    ax_all.set_ylabel("stage total-pressure ratio  [—]")
    ax_all.set_title(
        "the map — one speedline per shaft speed",
        fontsize=8.4,
        fontweight="bold",
        color=INK,
        pad=6,
    )
    ax_all.text(
        0.035,
        0.965,
        "filled + solid = measured\nopen + dashed = model\nlight → dark = 70 → 105 % Nc",
        transform=ax_all.transAxes,
        ha="left",
        va="top",
        fontsize=6.5,
        color=INK_2,
        linespacing=1.5,
    )
    tidy(ax_all, xgrid=True)

    # ================================================== title + ONE provenance line
    fig.suptitle(
        "FIG-B1 — reading a speedline, and reading a map.",
        fontsize=9.8,
        fontweight="bold",
        y=0.995,
    )

    mdot = [p["MDOTC"] for p in sel]
    provenance(
        fig,
        f"NASA HECC, {build_label} build: {len(sel)} steady rows "
        f"({data['steady']['flag']}), {len(buckets)} speedlines, corrected mass flow "
        f"{min(mdot):.2f}–{max(mdot):.2f} lbm/s, model re-solved under the single frozen "
        f"coefficient set — read at run time from {DATA_PATH.relative_to(REPO)}; "
        "no number on this figure is typed.",
        y=-0.020,
    )

    save(fig, "figb_speedline")

    print(f"\n  build            {build_label}")
    print(f"  speedlines       {len(buckets)}  {buckets}")
    print(f"  teaching line    {TEACHING_SPEED:g} % Nc, {len(meas)} measured / {len(mod)} model")
    print(f"  channel          {CHAN}")


if __name__ == "__main__":
    main()
