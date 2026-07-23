"""C4 companion — the ONE shared slide style.

Every diffuser-study slide in the C4 companion is drawn through this module, so the visual
language is byte-identical across studies (the failure mode the maintainer flagged: "not like 60
is 3 point, rest 1.5!"). The idiom, fixed once here:

    test        measured rig data   -> MARKERS ONLY ("o"), never a connecting line
                                       (near-choke rows are real same-flow readings; a line
                                        through them draws spurious vertical merges)
    base        the incumbent D0    -> dashed  "--", uniform width
    experiment  the study candidate -> dotted  ":",  RED, uniform width, on top

No number is ever typed here: callers pass arrays that came from a solve or a tracked JSON.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# One palette, everywhere.
MEAS = "#111111"  # test  (measured) — black, single-line panels
BASE = "#2166AC"  # base  (incumbent D0) — blue, single-line panels
STUDY = "crimson"  # experiment (the study candidate) — RED, every panel

_MS = 4.0  # marker size — the SAME on every speedline / panel
_LW = 1.5  # line width  — the SAME on every curve


def _clean(pairs):
    """Drop (x, None) pairs so a candidate that cannot score a row leaves a GAP, never a zero."""
    return [(x, y) for x, y in pairs if y is not None]


def study_slide(
    path: Path,
    *,
    title: str,
    xlabel: str,
    ylabel: str,
    x,
    meas,
    base,
    study,
    study_label: str,
    figsize=(6.6, 4.6),
) -> Path:
    """One single-speedline study panel: test (o) / base (--) / experiment (:).

    x, meas, base, study are equal-length arrays; None entries are skipped per curve.
    study_label names the candidate (e.g. "experiment (D1 Galvas Cp)").
    """
    fig, ax = plt.subplots(figsize=figsize)
    m = _clean(zip(x, meas))
    if m:
        ax.plot(*zip(*m), "o", color=MEAS, ms=_MS, linestyle="none", zorder=4, label="test")
    b = _clean(zip(x, base))
    if b:
        ax.plot(*zip(*b), "--", color=BASE, lw=_LW, zorder=3, label="base")
    s = _clean(zip(x, study))
    if s:
        ax.plot(*zip(*s), ":", color=STUDY, lw=_LW, zorder=5, label=study_label)
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.set_title(title, fontsize=9.5)
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="best", framealpha=0.9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def map_slide(
    path: Path,
    *,
    title: str,
    xlabel: str,
    ylabel: str,
    speeds: list[str],
    series,
    study_label: str,
    figsize=(9.5, 6.5),
) -> Path:
    """The full-map panel: every speedline, test (o) / base (--) / experiment (:).

    series(nc) -> (x, meas, base, study) equal-length arrays for that speedline.
    One colour per speedline (Nc) for test+base; the experiment curve is RED on every line.
    """
    cmap = plt.get_cmap("viridis")
    fig, ax = plt.subplots(figsize=figsize)
    speeds = sorted(speeds, key=lambda s: int(s))
    for i, nc in enumerate(speeds):
        col = cmap(i / max(len(speeds) - 1, 1))
        x, meas, base, study = series(nc)
        first = i == 0
        m = _clean(zip(x, meas))
        if m:
            ax.plot(
                *zip(*m),
                "o",
                color=col,
                ms=_MS,
                linestyle="none",
                zorder=4,
                label="test" if first else None,
            )
        b = _clean(zip(x, base))
        if b:
            ax.plot(*zip(*b), "--", color=col, lw=_LW, zorder=3, label="base" if first else None)
        s = _clean(zip(x, study))
        if s:
            ax.plot(
                *zip(*s),
                ":",
                color=STUDY,
                lw=_LW,
                zorder=5,
                label=study_label if first else None,
            )
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
