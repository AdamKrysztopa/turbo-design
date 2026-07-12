"""F4 -- THE LOSS BUDGET, normalised by U2^2. And it is NOT ONE MODEL.

    uv run python my_scripts/figures/fig04_loss_budget.py

WHAT THIS FIGURE CARRIES
--------------------------------------------------------------------------------------
Two things, and the second is the one no document disclosed until Phase B.

1. RULE 6 IS DRAWN, NOT LUMPED (docs/PHYSICS-RULES.md rule 6).
   INTERNAL losses (incidence, blade loading, skin friction, clearance, mixing, choke,
   entrance diffusion) DESTROY TOTAL PRESSURE and add NO work.
   PARASITIC losses (disc friction, recirculation, leakage) ADD WORK and add NO pressure.
   They are different physics, not bookkeeping, so they are drawn as two separate bars --
   NEVER summed into a single "Yp". Parasitic is HATCHED throughout.

   The pattern is then visible at a glance: as exit swirl rises across the three machines
   the PARASITIC channel explodes while the INTERNAL channel collapses. That is a real,
   re-solved observation. It is NOT a mechanism -- the mechanism is UNIDENTIFIED, and two
   candidates that looked exactly like this were proposed and REFUTED by their own probes
   (docs/centrifugal/24-the-map.md S2a). This figure reports the budget; it explains nothing.

2. "ONE COEFFICIENT SET" IS NOT "ONE MODEL".
   Terms that are STRUCTURALLY ZERO on a machine are drawn as an explicit hollow marker on
   that machine's bar, not silently omitted. A term that cannot fire cannot be caught being
   wrong -- this project's signature defect class, and it is LIVE on two of three validation
   machines:

     ImpellerEntranceDiffusionAungier -- 0.0 on Eckardt and CC3 (neither publishes a throat area)
     ImpellerChokeAungier             -- 0.0 on ALL THREE (inert at every reachable flow)

   Every one of those omissions works AGAINST the model (adding the missing term would push
   Eckardt further negative and inflate CC3 further positive), so the falsification survives.
   But the reader must be able to SEE that the three machines do not run the same model.

Every number is RE-SOLVED here from the drivers' own entry points. Nothing is retyped.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter("ignore")

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402

# --------------------------------------------------------------- RE-SOLVE, do not retype
print("re-solving all three machines from the drivers' own entry points ...")

hecc_st = hecc_stage.build(hecc_stage.BACKSWEEP)
hecc_op = hecc_st.solve(
    mdot=hecc_stage.MDOT_DESIGN,
    rpm=hecc_stage.RPM,
    inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
)

eck = eckardt_stage.solve_all(
    eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV)
)
eck_op = eck[min(range(len(eck)), key=lambda i: abs(eck[i].mdot - 5.31))].op

cc3_res = cc3_stage.solve_all(
    cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV),
    cc3_stage.load_measured_pr_tt(),
)
cc3_op = cc3_res[
    min(
        range(len(cc3_res)),
        key=lambda i: abs(cc3_res[i].mdot_corr - cc3_stage.DECISIVE_MDOT_CORR),
    )
].op

MACHINES = [
    ("Eckardt Rotor O", eck_op, "IMPELLER-ONLY"),
    ("NASA HECC", hecc_op, "STAGE"),
    ("NASA CC3", cc3_op, "IMPELLER-ONLY"),
]

# Short, physical names -- the class name is the source of truth, this is only the label.
LABEL = {
    "ImpellerIncidenceConrad": "incidence (Conrad)",
    "ImpellerBladeLoadingCoppage": "blade loading (Coppage)",
    "ImpellerSkinFrictionJansen": "skin friction (Jansen)",
    "ImpellerClearanceJansen": "clearance (Jansen)",
    "ImpellerMixingAungier": "mixing (Aungier)",
    "ImpellerChokeAungier": "choke (Aungier)",
    "ImpellerEntranceDiffusionAungier": "entrance diffusion (Aungier)",
    "ImpellerDiscFrictionDaily": "disc friction (Daily & Nece)",
    "ImpellerRecirculationOh": "recirculation (Oh)",
    "ImpellerLeakageAungier": "leakage (Aungier)",
}
# Okabe-Ito: colourblind-safe qualitative palette.
COLOR = {
    "ImpellerIncidenceConrad": "#000000",
    "ImpellerBladeLoadingCoppage": "#E69F00",
    "ImpellerSkinFrictionJansen": "#56B4E9",
    "ImpellerClearanceJansen": "#009E73",
    "ImpellerMixingAungier": "#0072B2",
    "ImpellerChokeAungier": "#F0E442",
    "ImpellerEntranceDiffusionAungier": "#CC79A7",
    "ImpellerDiscFrictionDaily": "#D55E00",
    "ImpellerRecirculationOh": "#8B1A1A",
    "ImpellerLeakageAungier": "#999999",
}

# Everything below is expressed as a PERCENTAGE OF U2^2 -- the only normalisation that makes
# machines of different size and speed comparable.
budget = {}
for name, op, _ in MACHINES:
    U2 = op.stations.impeller_te.U
    budget[name] = dict(
        U2=U2,
        internal={k: 100.0 * v / U2**2 for k, v in op.losses.internal.items()},
        parasitic={k: 100.0 * v / U2**2 for k, v in op.losses.parasitic.items()},
        internal_J={k: v for k, v in op.losses.internal.items()},
        parasitic_J={k: v for k, v in op.losses.parasitic.items()},
    )
    z = [
        k
        for k, v in list(op.losses.internal.items()) + list(op.losses.parasitic.items())
        if v == 0.0
    ]
    print(f"\n  {name.replace(chr(10), ' '):18} U2 = {U2:7.2f} m/s")
    print(
        f"    internal  {100 * op.losses.internal_total / U2**2:6.3f} % of U2^2"
        f"   ({op.losses.internal_total:8.1f} J/kg)"
    )
    print(
        f"    parasitic {100 * op.losses.parasitic_total / U2**2:6.3f} % of U2^2"
        f"   ({op.losses.parasitic_total:8.1f} J/kg)"
    )
    print(f"    STRUCTURALLY ZERO: {', '.join(z) if z else '(none)'}")

INTERNAL_KEYS = list(budget[MACHINES[0][0]]["internal"].keys())
PARASITIC_KEYS = list(budget[MACHINES[0][0]]["parasitic"].keys())

# --------------------------------------------------------------- the figure
fig, ax = plt.subplots(figsize=(12.6, 6.9))
W = 0.32
GAP = 0.045
zero_marks = []  # (x, key) -- every term that is structurally zero, drawn explicitly

for i, (name, _, measurand) in enumerate(MACHINES):
    b = budget[name]
    for keys, kind, xoff in (
        (INTERNAL_KEYS, "internal", -(W / 2 + GAP)),
        (PARASITIC_KEYS, "parasitic", +(W / 2 + GAP)),
    ):
        bottom = 0.0
        x = i + xoff
        for k in keys:
            v = b[kind][k]
            if v == 0.0:
                zero_marks.append((x, k))
                continue
            ax.bar(
                x,
                v,
                W,
                bottom=bottom,
                color=COLOR[k],
                edgecolor="white",
                lw=0.7,
                hatch="////" if kind == "parasitic" else None,
                zorder=3,
            )
            # label any slice fat enough to hold text
            if v > 0.42:
                ax.text(
                    x,
                    bottom + v / 2,
                    f"{v:.2f}",
                    ha="center",
                    va="center",
                    fontsize=7.6,
                    color="white",
                    fontweight="bold",
                    zorder=4,
                )
            bottom += v
        total = bottom
        ax.text(
            x,
            total + 0.16,
            f"{total:.2f} %",
            ha="center",
            va="bottom",
            fontsize=9.6,
            fontweight="bold",
            color="#111",
            zorder=4,
        )
        ax.text(
            x,
            -0.30,
            "INTERNAL\ndestroys P₀" if kind == "internal" else "PARASITIC\nadds work",
            ha="center",
            va="top",
            fontsize=8.0,
            fontweight="bold",
            color="#333" if kind == "internal" else "#8B1A1A",
            linespacing=1.35,
        )

    ax.text(
        i,
        -1.52,
        measurand,
        ha="center",
        va="center",
        fontsize=7.8,
        fontweight="bold",
        color="#555",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#999", lw=0.9),
    )

# ---- THE STRUCTURALLY-ZERO MARKS. A term that cannot fire cannot be caught being wrong.
# Fan them out: two terms are zero on Eckardt and CC3, and a mark you cannot SEE is no
# better than a term that cannot FIRE.
from collections import defaultdict  # noqa: E402

by_x = defaultdict(list)
for x, k in zero_marks:
    by_x[x].append(k)
for x, ks in by_x.items():
    offs = np.linspace(-0.055 * (len(ks) - 1), 0.055 * (len(ks) - 1), len(ks))
    for k, dx in zip(ks, offs):
        ax.plot(
            [x + dx],
            [0.0],
            marker="X",
            ms=13,
            mew=1.3,
            mec="#111",
            color=COLOR[k],
            zorder=7,
            clip_on=False,
        )

ax.axhline(0, color="#111", lw=1.2, zorder=5)

ax.set_xticks(range(len(MACHINES)))
ax.set_xticklabels([m[0] for m in MACHINES], fontsize=12.5, fontweight="bold")
ax.tick_params(axis="x", length=0, pad=40)
ax.tick_params(axis="y", labelsize=9.5)
ax.set_ylabel("loss  /  U₂²      [% of U₂²]", fontsize=11.5)
ax.set_ylim(0, 10.4)
ax.set_xlim(-0.62, 2.62)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_visible(False)
ax.grid(axis="y", color="#eee", lw=0.8, zorder=0)
ax.set_axisbelow(True)

# The observation -- stated as an observation, NOT as a mechanism.
# EVERY NUMBER IN THIS BOX IS COMPUTED FROM THE SOLVED BUDGET. None is typed.
int_tot = [sum(budget[m[0]]["internal"].values()) for m in MACHINES]
par_tot = [sum(budget[m[0]]["parasitic"].values()) for m in MACHINES]
print(
    f"\n  INTERNAL  {' -> '.join(f'{v:.2f}' for v in int_tot)} %"
    f"   ({int_tot[0] / int_tot[-1]:.1f}x collapse)"
)
print(
    f"  PARASITIC {' -> '.join(f'{v:.2f}' for v in par_tot)} %"
    f"   ({par_tot[-1] / par_tot[0]:.1f}x explosion)"
)

ax.annotate(
    "",
    xy=(2 + W / 2 + GAP, par_tot[-1] - 0.15),
    xytext=(0 + W / 2 + GAP, par_tot[0] + 0.30),
    arrowprops=dict(arrowstyle="->", color="#8B1A1A", lw=2.0, ls=(0, (5, 3)), alpha=0.8),
    zorder=2,
)
ax.text(
    0.98,
    9.62,
    f"PARASITIC   {' → '.join(f'{v:.2f}' for v in par_tot)} %"
    f"   — {par_tot[-1] / par_tot[0]:.0f}× explosion\n"
    f"INTERNAL    {' → '.join(f'{v:.2f}' for v in int_tot)} %"
    f"   — {int_tot[0] / int_tot[-1]:.1f}× collapse",
    fontsize=9.4,
    color="#8B1A1A",
    fontweight="bold",
    ha="center",
    va="center",
    linespacing=1.6,
    bbox=dict(boxstyle="round,pad=0.45", fc="#fff5f5", ec="#8B1A1A", lw=1.0),
)

handles = [Patch(fc=COLOR[k], ec="white", label=LABEL[k]) for k in INTERNAL_KEYS]
handles += [
    Patch(fc=COLOR[k], ec="white", hatch="////", label=LABEL[k] + "  (parasitic)")
    for k in PARASITIC_KEYS
]
handles += [
    plt.Line2D(
        [],
        [],
        marker="x",
        ls="",
        color="#333",
        mew=2.4,
        ms=9,
        label="✗  STRUCTURALLY ZERO on this machine",
    )
]
ax.legend(
    handles=handles,
    loc="center left",
    bbox_to_anchor=(1.01, 0.52),
    fontsize=8.6,
    frameon=False,
    borderpad=0.2,
    labelspacing=0.62,
)

fig.suptitle(
    "F4 — the loss budget, normalised by U₂².  Internal and parasitic are different physics (rule 6).",
    fontsize=12.8,
    fontweight="bold",
    y=0.975,
)
fig.text(
    0.5,
    -0.055,
    "Every term RE-SOLVED by this script from the drivers' own entry points (`op.losses.internal` / `.parasitic`), normalised by each machine's own solved U₂. "
    "Parasitic is HATCHED and never summed into the internal bar:\n"
    "an internal loss destroys P₀ and adds no work; a parasitic loss adds work and no pressure. Lumping them into one $Y_p$ is what makes the efficiency rollover unreproducible at any coefficient value.\n"
    "✗ marks a term that is STRUCTURALLY ZERO on that machine — entrance diffusion is zero on Eckardt and CC3 (neither publishes a throat area) and choke is zero on all three. "
    "ONE COEFFICIENT SET IS NOT ONE MODEL.\n"
    "Every such omission works AGAINST the model, so the falsification survives — but the reader must be able to see it. The rising-parasitic / falling-internal pattern is an OBSERVATION, not a mechanism: "
    "two mechanisms of exactly this shape were proposed and REFUTED (24-the-map.md §2a).",
    ha="center",
    va="top",
    fontsize=7.5,
    color="#555",
    linespacing=1.65,
)

fig.savefig(OUT / "fig04_loss_budget.pdf", bbox_inches="tight", metadata={"CreationDate": None})
fig.savefig(OUT / "fig04_loss_budget.png", dpi=190, bbox_inches="tight")
print(f"\nwrote {OUT / 'fig04_loss_budget.png'}")
