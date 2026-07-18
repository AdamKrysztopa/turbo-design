import csv

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load(p):
    xs, rs = [], []
    with open(p) as f:
        for row in csv.DictReader(l for l in f if not l.startswith("#")):
            xs.append(float(row["x_m"]))
            rs.append(float(row["r_m"]))
    return np.array(xs), np.array(rs)


xh, rh = load("data/cc3/flowpath_hub.csv")
xs, rs = load("data/cc3/flowpath_shroud.csv")

r_te = 0.2155
r1s = 0.105
r1h = 0.041
r_A = 1.18 * r_te  # exit rating station
r_sv = 1.10 * r_te  # secondary survey

# meridional arclength along hub, 30% -> splitter LE (McKain Table III starts at %M/M0=30)
m = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xh), np.diff(rh)))])
# blade region only: LE where hub first reaches x of main LE (x=0 by construction)
le_i = int(np.argmin(np.abs(xh - 0.0)))
te_i = int(np.argmin(np.abs(rh - r_te)))
mb = m[le_i : te_i + 1]
mb = (mb - mb[0]) / (mb[-1] - mb[0])
sp_i = le_i + int(np.argmin(np.abs(mb - 0.30)))

fig, ax = plt.subplots(figsize=(4.6, 3.5))
ax.plot(xh, rh, color="#222", lw=1.8, solid_capstyle="round")
ax.plot(xs, rs, color="#222", lw=1.8, solid_capstyle="round")
ax.fill(
    np.concatenate([xh, xs[::-1]]),
    np.concatenate([rh, rs[::-1]]),
    color="#cfe0ef",
    alpha=0.55,
    lw=0,
)

# impeller blade region shading
sel = (np.arange(len(xh)) >= le_i) & (np.arange(len(xh)) <= te_i)
ax.fill(
    np.concatenate([xh[sel], xs[sel][::-1]]),
    np.concatenate([rh[sel], rs[sel][::-1]]),
    color="#9dbdd8",
    alpha=0.75,
    lw=0,
)

# vaneless diffuser: from TE radius out to A, at the exit passage height
x_te_h, x_te_s = xh[te_i], xs[te_i]
for rr in (r_te, r_A):
    pass
ax.add_patch(
    plt.Rectangle(
        (min(x_te_h, x_te_s), r_te),
        abs(x_te_s - x_te_h),
        r_A - r_te,
        facecolor="#eef3f7",
        edgecolor="#222",
        lw=1.2,
        zorder=1,
    )
)


def tag(x, y, lab, dx=0.006, dy=0.004, c="#b2182b"):
    ax.plot([x], [y], "o", ms=4.5, mfc=c, mec="white", mew=0.8, zorder=6)
    ax.annotate(
        lab,
        (x, y),
        textcoords="offset points",
        xytext=(dx * 900, dy * 900),
        fontsize=9,
        fontweight="bold",
        color=c,
        zorder=7,
    )


tag(xs[le_i], rs[le_i], "B")  # main blade LE (shroud)
tag(xh[sp_i], rh[sp_i], "C", dx=0.002, dy=-0.010)  # splitter LE, 30% M/M0
tag(x_te_s, r_te, "E", dx=0.004, dy=0.001)  # impeller TE
xa = 0.5 * (x_te_h + x_te_s)
tag(xa, r_A, "A", dx=0.004, dy=0.002)  # exit rating station
ax.plot([min(x_te_h, x_te_s), max(x_te_h, x_te_s)], [r_sv, r_sv], color="#666", lw=0.9, ls=":")
ax.annotate(
    "survey $R/R_{TE}=1.10$",
    (max(x_te_h, x_te_s), r_sv),
    textcoords="offset points",
    xytext=(9, -2),
    fontsize=6.5,
    color="#555",
    va="center",
)
ax.annotate(
    "$R/R_{TE}=1.18$",
    (xa, r_A),
    textcoords="offset points",
    xytext=(12, 6),
    fontsize=6.5,
    color="#b2182b",
)
ax.annotate(
    "$r_2 = 215.5$ mm",
    (x_te_s, r_te),
    textcoords="offset points",
    xytext=(14, -9),
    fontsize=6.5,
    color="#333",
)
ax.annotate(
    "$r_{1s} = 105$ mm",
    (xs[le_i], r1s),
    textcoords="offset points",
    xytext=(-4, 9),
    fontsize=6.5,
    color="#333",
    ha="right",
)
ax.annotate(
    "$r_{1h} = 41$ mm",
    (xh[le_i], r1h),
    textcoords="offset points",
    xytext=(-4, -10),
    fontsize=6.5,
    color="#333",
    ha="right",
)
ax.annotate(
    "impeller\n15 main + 15 splitter",
    (0.048, 0.088),
    fontsize=7,
    color="#25506f",
    ha="center",
    va="center",
    fontweight="bold",
)
ax.annotate(
    "vaneless diffuser",
    (xa, 0.5 * (r_te + r_A)),
    fontsize=6.5,
    color="#444",
    ha="right",
    va="center",
    xytext=(-14, 0),
    textcoords="offset points",
)

ax.set_xlabel("axial coordinate $x$  [m]", fontsize=8)
ax.set_ylabel("radius $r$  [m]", fontsize=8)
ax.tick_params(labelsize=7)
ax.set_aspect("equal")
ax.grid(alpha=0.18, lw=0.5)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.set_xlim(min(xh.min(), xs.min()) - 0.005, max(x_te_s, x_te_h) + 0.075)
ax.set_ylim(0.015, r_A + 0.030)
fig.tight_layout(pad=0.3)
out = "docs/paper/tex/companions/figures/rig_cc3_meridional_redrawn.png"
fig.savefig(out, dpi=300)
print("wrote", out, "splitter LE x,r =", round(float(xh[sp_i]), 4), round(float(rh[sp_i]), 4))
