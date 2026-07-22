"""W3c — the ENVELOPE ERROR: measured-vs-model convex hulls scored by IoU.

    uv run python my_scripts/figures/fig_w3c_iou_envelopes.py

    -> docs/new-nasa-data/findings/figures/fig_w3c_iou_envelopes.png     (the summary)
    -> docs/new-nasa-data/findings/figures/fig_w3c_iou_speedlines.png    (the series)

NOTHING IN THIS FIGURE IS TYPED. Every hull, every IoU and every count is computed at run
time from the tracked driver `speedline_anatomy.ledger()`, over the speed list the tracker
itself uses (`map_tracker.SPEEDS`). Re-running it after a code or coefficient change
redraws it; it cannot go stale silently.

WHY IoU. The campaign already draws two envelopes on every map panel -- the region the RIG
reached and the region the MODEL reached -- and until now the comparison between them was
left to the eye. IoU = |A n B| / |A u B| is the scalar form of what the eye is doing, and
it is the right scalar because it punishes BOTH failure directions with one number:

    UNDER-COVERAGE   the model hull is smaller -- the model refuses operating points the
                     rig actually reached (its speedlines stop short, or it collapses the
                     pressure range the rig covered);
    OVER-REACH       the model hull extends into a region the rig never visited.

An area ratio, or a droop-deficit column, detects neither. A model hull of exactly the
right AREA sitting in the WRONG PLACE scores 1.00 on an area ratio and near zero here.
IoU is scale-free and bounded [0, 1], so TPR30 and TPR70 sit on one comparable scale with
no normalising constant chosen by anybody.

THE FRAME, STATED. IoU is a ratio of areas, so the plane it is computed in has to be
declared. Both hulls are normalised into the MEASURED hull's bounding box -- the rig's own
extent defines the frame, and the model is scored against it. Note honestly what that does:
IoU is invariant under ANY affine map applied to both polygons, so the normalisation cannot
move the number (tests/unit/test_iou_metric.py asserts this directly). It pins the frame to
the DATA rather than to the plotting units, so a reader working in lbm/s recovers the same
value a reader working in kg/s does. Reproducibility guarantee, not a correction.

FAMILIES ARE NEVER POOLED. Vaned and vaneless get separate hulls, separate IoUs and
separate rows. No statistic is ever computed across the two.

PHI IS NOT A COORDINATE HERE. `phi = mdot_c / max(mdot_c)` is normalised PER SPEEDLINE, so
every line of every build has a phi = 1.00 row by construction and phi cannot compare two
builds or two speeds. The hulls are built on ACTUAL corrected mass flow [kg/s].

WHAT THE READER SHOULD DISPUTE FIRST. The model is solved AT THE RIG'S OWN CORRECTED FLOW,
row by row, so the two hulls share their x-extent almost exactly: this IoU is dominated by
the PRESSURE-RATIO disagreement, and it can only see flow-range shortfall where a row failed
to converge and dropped out. That is a property of the campaign's design, not of the metric.

🛑 IT RECORDS. No threshold, no target, no pass/fail. Whether an IoU is "good" is a human
judgement against a pre-registered outcome, not a line in a generator.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
sys.path.insert(0, str(REPO / "my_scripts" / "figures"))

import map_tracker as mt  # noqa: E402
import speedline_anatomy as sa  # noqa: E402

from _figv2_style import convex_hull, hull_iou  # noqa: E402

OUT = REPO / "docs" / "new-nasa-data" / "findings" / "figures"

# The two builds, never pooled. Keys are the archive's own config keys.
BUILDS = (("vaned", "VANED"), ("vaneless_bmi", "VANELESS (BMI)"))

# The two comparison planes, exactly the pair FIG-M1 puts side by side: station 3 is the
# impeller + vaneless space, station 7 is the full stage. The only difference between the
# two panels is WHERE IN THE MACHINE the envelope is taken.
PLANES = (
    ("tpr30", "TPR30 — impeller + vaneless space"),
    ("tpr70", "TPR70 — full stage"),
)

INK = "#0b0b0b"
MUTED = "#87867f"
GRID = "#e6e6e3"
C_MEAS = "#52514e"  # measured envelope: neutral, solid
C_MODEL = "#e34948"  # model envelope: red, dashed
C_BUILD = {"vaned": "#e34948", "vaneless_bmi": "#2b6cb0"}


# ------------------------------------------------------------------------------ data


def collect() -> dict:
    """Every number in both figures, computed from the tracked driver."""
    out: dict = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for cfg, _ in BUILDS:
            per_speed = {}
            for sp in mt.SPEEDS:
                rows = sa.ledger(sp, cfg)
                rows = [r for r in rows if r.status == "converged"]
                if not rows:
                    continue
                per_speed[sp] = rows
            out[cfg] = per_speed
    return out


def points(rows, plane: str, which: str) -> list[tuple[float, float]]:
    """(corrected mass flow [kg/s], total-pressure ratio) for one plane, measured or model.

    ACTUAL corrected flow, never phi: phi is per-speedline normalised and is not a
    cross-build or cross-speed coordinate.
    """
    key = f"{plane}_{which}"
    return [(r.mdot_c_kg_s, getattr(r, key)) for r in rows if getattr(r, key) is not None]


def iou_table(data: dict) -> dict:
    """Whole-map and per-speedline IoU, per build, per plane. No cross-family statistic."""
    table: dict = {}
    for cfg, _ in BUILDS:
        per_speed = data[cfg]
        allrows = [r for rows in per_speed.values() for r in rows]
        table[cfg] = {"whole": {}, "by_speed": {}, "n_rows": len(allrows)}
        for plane, _t in PLANES:
            table[cfg]["whole"][plane] = hull_iou(
                points(allrows, plane, "measured"), points(allrows, plane, "model")
            )
            table[cfg]["by_speed"][plane] = {
                sp: hull_iou(points(rows, plane, "measured"), points(rows, plane, "model"))
                for sp, rows in per_speed.items()
            }
    return table


# ------------------------------------------------------------------------------ drawing


def _hull_patch(ax, pts, colour, dashed: bool, zorder: int, label=None) -> None:
    hull = convex_hull(list(pts))
    if len(hull) < 2:
        return
    closed = hull + [hull[0]]
    ax.fill(
        [q[0] for q in hull],
        [q[1] for q in hull],
        facecolor=colour,
        alpha=0.075,
        edgecolor="none",
        zorder=zorder - 1,
    )
    ax.plot(
        [q[0] for q in closed],
        [q[1] for q in closed],
        color=colour,
        lw=1.4,
        ls=(0, (5.0, 3.0)) if dashed else "solid",
        solid_capstyle="round",
        zorder=zorder,
        label=label,
    )


def _rc() -> None:
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.edgecolor": MUTED,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "figure.dpi": 160,
        }
    )


def summary_figure(data: dict, table: dict) -> Path:
    """One row per BUILD; two envelope panels + the per-speedline IoU strip."""
    _rc()
    fig, axes = plt.subplots(len(BUILDS), 3, figsize=(13.6, 8.2))

    for irow, (cfg, label) in enumerate(BUILDS):
        per_speed = data[cfg]
        allrows = [r for rows in per_speed.values() for r in rows]

        for icol, (plane, ptitle) in enumerate(PLANES):
            ax = axes[irow][icol]
            meas = points(allrows, plane, "measured")
            mod = points(allrows, plane, "model")
            _hull_patch(ax, meas, C_MEAS, False, 3, "measured envelope")
            _hull_patch(ax, mod, C_MODEL, True, 5, "model envelope")
            ax.plot(
                [p[0] for p in meas],
                [p[1] for p in meas],
                "o",
                ms=3.2,
                mfc=C_MEAS,
                mec="white",
                mew=0.4,
                ls="",
                zorder=6,
            )
            ax.plot(
                [p[0] for p in mod],
                [p[1] for p in mod],
                "o",
                ms=3.4,
                mfc="none",
                mec=C_MODEL,
                mew=0.9,
                ls="",
                zorder=6,
            )
            v = table[cfg]["whole"][plane]
            ax.text(
                0.035,
                0.965,
                f"IoU = {v:.3f}",
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=10.5,
                color=INK,
                bbox=dict(
                    boxstyle="round,pad=0.36", fc="white", ec=C_BUILD[cfg], lw=0.9, alpha=0.95
                ),
            )
            ax.set_xlabel(r"corrected mass flow  $\dot{m}_c$  [kg/s]")
            ax.set_ylabel("total-pressure ratio  [—]")
            ax.set_title(
                f"({'abcdef'[irow * 3 + icol]}) {label} · {ptitle}", fontsize=9.5, loc="left"
            )
            ax.grid(True, color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            if irow == 0 and icol == 0:
                ax.legend(frameon=False, fontsize=7.6, loc="lower right")

        # ---- per-speedline strip: a single bad speed cannot hide inside a good map number
        ax = axes[irow][2]
        speeds = sorted(per_speed)
        xs = list(range(len(speeds)))
        w = 0.36
        for k, (plane, _t) in enumerate(PLANES):
            vals = [table[cfg]["by_speed"][plane][sp] for sp in speeds]
            ax.bar(
                [x + (k - 0.5) * w for x in xs],
                vals,
                width=w,
                color=C_BUILD[cfg],
                alpha=1.0 if k == 0 else 0.45,
                edgecolor=C_BUILD[cfg],
                lw=0.8,
                label=plane.upper(),
                zorder=3,
            )
            for x, val in zip(xs, vals):
                ax.text(
                    x + (k - 0.5) * w,
                    val + 0.015,
                    f"{val:.2f}",
                    ha="center",
                    va="bottom",
                    fontsize=6.4,
                    color=INK,
                    zorder=4,
                )
        for k, (plane, _t) in enumerate(PLANES):
            ax.axhline(
                table[cfg]["whole"][plane],
                color=C_BUILD[cfg],
                lw=1.0,
                ls=":" if k else "--",
                alpha=0.9,
                zorder=2,
            )
        ax.set_xticks(xs)
        ax.set_xticklabels([f"{sp * 100:.0f}" for sp in speeds])
        ax.set_ylim(0.0, 1.06)
        ax.set_xlabel("corrected speed  $N_c$  [%]")
        ax.set_ylabel("IoU  [—]")
        ax.set_title(
            f"({'abcdef'[irow * 3 + 2]}) {label} · IoU per speedline", fontsize=9.5, loc="left"
        )
        ax.legend(frameon=False, fontsize=7.6, loc="upper right", ncol=2)
        ax.grid(True, axis="y", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.text(
            0.5,
            -0.235,
            "dashed / dotted rules = the WHOLE-MAP IoU of this build.\n"
            "Per-speedline hulls are slivers; their IoU is a different, stricter question.",
            transform=ax.transAxes,
            ha="center",
            va="top",
            fontsize=7.0,
            color=MUTED,
        )

    fig.suptitle(
        "W3c · envelope error as INTERSECTION OVER UNION — measured hull vs model hull  "
        "· families never pooled · every value computed, none typed",
        fontsize=10.5,
        y=0.995,
    )
    fig.text(
        0.5,
        0.005,
        "IoU = |A ∩ B| / |A ∪ B| of the two CONVEX HULLS (monotone chain, the scorecard's own routine) — "
        "the outline of the points ACTUALLY REACHED, never smoothed, never extrapolated.\n"
        "Both hulls are normalised into the MEASURED hull's bounding box, so the rig's own extent defines the frame and the "
        "value does not depend on plotting units (kg/s vs lbm/s). IoU is invariant under any affine map applied to both hulls, "
        "so this pins the frame — it does not change the number.\n"
        "IoU penalises UNDER-COVERAGE (model hull too small: it refuses flows the rig reached) and OVER-REACH (model hull where "
        "the rig never went) alike; a hull of the right area in the wrong place scores near zero, which an area ratio cannot see.\n"
        "Hulls use ACTUAL corrected mass flow, never phi (phi is normalised per speedline). Converged rows only, DFLAG=1 settled "
        "rows only. THIS FIGURE RECORDS: no threshold and no verdict is drawn on it.",
        ha="center",
        va="top",
        fontsize=6.9,
        color=MUTED,
    )
    fig.tight_layout(rect=(0, 0.085, 1, 0.975))
    path = OUT / "fig_w3c_iou_envelopes.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def series_figure(data: dict, table: dict) -> Path:
    """The series: one envelope panel per speedline, per build, each scored by its own IoU."""
    _rc()
    ncol = max(len(data[cfg]) for cfg, _ in BUILDS)
    nrow = len(BUILDS) * len(PLANES)
    fig, axes = plt.subplots(nrow, ncol, figsize=(2.35 * ncol, 2.5 * nrow), squeeze=False)

    r = 0
    for cfg, label in BUILDS:
        per_speed = data[cfg]
        speeds = sorted(per_speed)
        for plane, ptitle in PLANES:
            for c in range(ncol):
                ax = axes[r][c]
                if c >= len(speeds):
                    ax.axis("off")
                    continue
                sp = speeds[c]
                rows = per_speed[sp]
                meas = points(rows, plane, "measured")
                mod = points(rows, plane, "model")
                _hull_patch(ax, meas, C_MEAS, False, 3)
                _hull_patch(ax, mod, C_MODEL, True, 5)
                ax.plot(
                    [p[0] for p in meas],
                    [p[1] for p in meas],
                    "o",
                    ms=2.6,
                    mfc=C_MEAS,
                    mec="white",
                    mew=0.3,
                    ls="",
                    zorder=6,
                )
                ax.plot(
                    [p[0] for p in mod],
                    [p[1] for p in mod],
                    "o",
                    ms=2.8,
                    mfc="none",
                    mec=C_MODEL,
                    mew=0.8,
                    ls="",
                    zorder=6,
                )
                v = table[cfg]["by_speed"][plane][sp]
                ax.set_title(
                    f"{label.split()[0]} · {plane.upper()} · {sp * 100:.0f}% $N_c$\n"
                    f"IoU = {v:.3f}   (n = {len(meas)})",
                    fontsize=7.4,
                    loc="left",
                    color=C_BUILD[cfg],
                )
                ax.tick_params(labelsize=6.2)
                ax.grid(True, color=GRID, lw=0.5)
                ax.set_axisbelow(True)
                if c == 0:
                    ax.set_ylabel("TPR  [—]", fontsize=7.2)
                ax.set_xlabel(r"$\dot{m}_c$ [kg/s]", fontsize=7.2)
            r += 1

    fig.suptitle(
        "W3c · the series — one measured-vs-model envelope per speedline, each scored by its own IoU  "
        "· solid = measured, dashed = model · families never pooled",
        fontsize=10.0,
        y=0.998,
    )
    fig.text(
        0.5,
        0.002,
        "Per-speedline hulls are thin slivers in (mdot_c, TPR), so these IoUs are a stricter question than the whole-map value and "
        "are NOT comparable with it. IoU computed in the MEASURED hull's bounding-box frame; actual corrected flow, never phi. "
        "Converged, DFLAG=1 settled rows only. Records only — no threshold is drawn.",
        ha="center",
        va="top",
        fontsize=6.8,
        color=MUTED,
    )
    fig.tight_layout(rect=(0, 0.028, 1, 0.985))
    path = OUT / "fig_w3c_iou_speedlines.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = collect()
    table = iou_table(data)

    p1 = summary_figure(data, table)
    p2 = series_figure(data, table)
    print(f"wrote {p1.relative_to(REPO)}")
    print(f"wrote {p2.relative_to(REPO)}")

    for cfg, label in BUILDS:
        t = table[cfg]
        print(f"\n{label}  ({cfg})  converged rows drawn: {t['n_rows']}")
        for plane, _ttl in PLANES:
            print(f"  whole-map IoU  {plane.upper():>6} = {t['whole'][plane]:.4f}")
        for sp in sorted(data[cfg]):
            vals = "  ".join(
                f"{plane.upper()}={t['by_speed'][plane][sp]:.4f}" for plane, _ in PLANES
            )
            print(f"    Nc={sp * 100:5.1f}%  n={len(data[cfg][sp]):3d}  {vals}")


if __name__ == "__main__":
    main()
