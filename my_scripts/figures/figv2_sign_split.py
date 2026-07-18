"""FIG-M4 -- the three-machine sign split, RE-SOLVED from the live drivers.

    uv run python my_scripts/figures/figv2_sign_split.py

    -> docs/paper/v2/tex/figures/figv2_sign_split.pdf
       docs/paper/v2/tex/figures/figv2_sign_split.png

THE CLAIM: one frozen coefficient set, three centrifugal machines, and the signed stage
total-pressure-ratio errors DO NOT SHARE A SIGN. There is therefore no bias to calibrate
out -- any coefficient move that pulls one machine toward zero pushes another away. Each
error also sits well outside its own machine's band, so none of the three is a near-miss
that instrument scatter could absorb.

WHERE THE NUMBERS COME FROM -- the same place the prose macros come from, on purpose.
`\\PREck`, `\\PRHecc`, `\\PRCthree` in docs/paper/tex/generated/numbers.tex are emitted by
my_scripts/paper_numbers_tex.py, which re-solves each machine through
`correlation_audit.SOLVERS` under `OhLossSet()` and takes
`100*(op.stage_PR/pr_measured - 1)`. THIS FILE CALLS THE SAME ENTRY POINTS WITH THE SAME
LOSS SET. The figure and the prose cannot disagree, because they are one computation run
twice -- not a figure and a transcription of a figure. (This generator does not read
numbers.tex; it recomputes. `--check` verifies the two agree.)

    uv run python my_scripts/figures/figv2_sign_split.py --check

  ...prints each plotted value beside its macro in numbers.tex and exits non-zero on a
  disagreement. Nothing on the figure is typed.

🛑 THE THREE BANDS ARE NOT THE SAME KIND OF OBJECT, AND THE FIGURE SAYS SO ON ITS FACE.

    Eckardt  1.5 %  -- VALUE stated by the source (TM-75232 Table 5.1, the wider end).
                       COVERAGE FACTOR NOT STATED.
    HECC     0.16 % -- VALUE stated by the source (Braunscheidel 2014 Table 5:
                       +/-0.0074 on 4.6847). COVERAGE FACTOR NOT STATED -- Table 5's
                       column header reads only "(+/-Uncertainty)".
    CC3      2.0 %  -- A DIGITIZATION FLOOR WE INVENTED. It is a SCALED band; it bounds
                       OUR OWN confidence and does not measure CC3. A scaled band can
                       never buy a PASS.

NO BAND ON THIS FIGURE IS LABELLED "2-sigma", and none may be: paper_numbers_tex.py
deletes `\\PRBandHeccCoverage` ON PURPOSE and emits
`\\EckBandCoverage = NOT STATED BY THE SOURCE`. Claiming a coverage factor these sources
do not state is a false claim this project has already made once and retracted. The
multiples k = |error| / band are drawn because they are the honest statement of "how far
outside its own instrument", but they are NOT comparable machine-to-machine and the
figure labels them per machine, never as a ranking.
"""

from __future__ import annotations

import re
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import transforms  # noqa: E402
import numpy as np  # noqa: E402

from _figv2_style import (  # noqa: E402
    INK,
    INK_2,
    INK_MUTED,
    REPO,
    provenance,
    save,
    style,
    tidy,
)

sys.path.insert(0, str(REPO / "my_scripts"))
warnings.simplefilter("ignore")

import correlation_audit as ca  # noqa: E402
import current_numbers as cn  # noqa: E402
from turbodesign.centrifugal.losses import OhLossSet  # noqa: E402

NUMBERS_TEX = REPO / "docs" / "paper" / "tex" / "generated" / "numbers.tex"

# name -> (macro suffix, band value, what KIND of object the band is)
MACHINES = [
    dict(
        name="Eckardt Rotor O",
        label="Eckardt\nRotor O",
        suffix="Eck",
        band_rel=cn.ECK_PR_BAND_REL,
        band_kind="VALUE stated by the source\n(TM-75232 Table 5.1, wider end)\ncoverage factor NOT stated",
        measurand="IMPELLER-ONLY",
    ),
    dict(
        name="NASA HECC",
        label="NASA\nHECC",
        suffix="Hecc",
        band_rel=cn.HECC_PR_BAND_REL,
        band_kind="VALUE stated by the source\n(Braunscheidel 2014 Table 5)\ncoverage factor NOT stated",
        measurand="STAGE",
    ),
    dict(
        name="NASA CC3",
        label="NASA\nCC3",
        suffix="Cthree",
        band_rel=cn.CC3_PR_BAND_REL,
        band_kind="DIGITIZATION FLOOR WE INVENTED\na SCALED band — bounds OUR confidence,\ndoes not measure CC3",
        measurand="IMPELLER-ONLY",
    ),
]

POS, NEG = "#c0392b", "#1f6feb"  # sign, and ONLY sign, is what colour encodes here


def solve_live() -> dict[str, dict[str, float]]:
    """Re-solve all three machines through the macro pipeline's own entry points.

    This is a deliberate duplication of paper_numbers_tex.py's loop, NOT an import of its
    output: the point is that the figure performs the computation rather than quoting it.
    Any drift between the two is a real disagreement and `--check` will find it.
    """
    out: dict[str, dict[str, float]] = {}
    for name, solver in ca.SOLVERS.items():
        ca._CAP.clear()
        op, pr_meas, mdot, pt0, tt0 = solver(OhLossSet())
        matches = [s for s in ca._CAP if abs(s.mdot - mdot) < 1e-6]
        assert matches, f"{name}: the spy never saw the decisive mdot"
        out[name] = dict(
            err=100.0 * (op.stage_PR / pr_meas - 1.0),
            pr_model=float(op.stage_PR),
            pr_meas=float(pr_meas),
        )
    return out


def read_macros() -> dict[str, str]:
    """Every \\newcommand in numbers.tex, as {macro name: body}. Used ONLY by --check."""
    if not NUMBERS_TEX.exists():
        raise SystemExit(f"missing {NUMBERS_TEX}")
    pat = re.compile(r"\\newcommand\{\\(\w+)\}\{(.*?)\}\s*(?:%.*)?$", re.M)
    return {m.group(1): m.group(2) for m in pat.finditer(NUMBERS_TEX.read_text())}


def check(res: dict[str, dict[str, float]]) -> int:
    """Cross-check every plotted value against its macro. Non-zero exit on disagreement."""
    macros = read_macros()
    bad = 0
    print(f"cross-check against {NUMBERS_TEX.relative_to(REPO)}\n")
    print(f"  {'macro':<16}{'numbers.tex':>16}{'re-solved here':>18}   verdict")
    for m in MACHINES:
        s = m["suffix"]
        for macro, live, fmt in (
            (f"PR{s}", res[m["name"]]["err"], lambda v: f"{v:+.2f}\\%"),
            (
                f"KPR{s}",
                abs(res[m["name"]]["err"]) / (100.0 * m["band_rel"]),
                lambda v: f"\\ensuremath{{{v:.2f}\\times}}",
            ),
        ):
            want, got = macros.get(macro), fmt(live)
            ok = want == got
            bad += not ok
            print(
                f"  \\{macro:<15}{want or '(absent)':>16}{got:>18}   {'OK' if ok else '*** MISMATCH ***'}"
            )
    for macro, live in (
        ("EckBand", 100 * cn.ECK_PR_BAND_REL),
        ("PRBandHecc", 100 * cn.HECC_PR_BAND_REL),
        ("CthreeBand", 100 * cn.CC3_PR_BAND_REL),
    ):
        want = macros.get(macro)
        got = f"{live:.2f}\\%" if macro == "PRBandHecc" else f"{live:.1f}\\%"
        ok = want == got
        bad += not ok
        print(
            f"  \\{macro:<15}{want or '(absent)':>16}{got:>18}   {'OK' if ok else '*** MISMATCH ***'}"
        )
    # The coverage claim the sources do NOT support must stay deleted.
    if "PRBandHeccCoverage" in macros:
        print("\n*** \\PRBandHeccCoverage HAS BEEN REINSTATED. The sources do not state a")
        print("    coverage factor for HECC's band. This figure must not imply one.")
        bad += 1
    print(f"\n{'all values agree' if not bad else f'{bad} DISAGREEMENT(S)'}")
    return 1 if bad else 0


def main() -> None:
    style()
    print("re-solving all three machines through correlation_audit.SOLVERS ...")
    res = solve_live()
    for m in MACHINES:
        r = res[m["name"]]
        print(
            f"  {m['name']:<16} err {r['err']:+7.2f} %   "
            f"model {r['pr_model']:.4f}  measured {r['pr_meas']:.4f}"
        )

    if "--check" in sys.argv:
        raise SystemExit(check(res))

    fig, ax = plt.subplots(figsize=(7.1, 4.3))
    fig.subplots_adjust(top=0.845, bottom=0.415, left=0.098, right=0.985)

    xs = np.arange(len(MACHINES))
    for i, m in enumerate(MACHINES):
        err = res[m["name"]]["err"]
        band = 100.0 * m["band_rel"]
        k = abs(err) / band
        colour = POS if err > 0 else NEG

        # The band, drawn ON ZERO -- it is what the instrument can resolve, not a band
        # around the model's answer. Hatched, because the three are NOT like-for-like and
        # a solid grey block would read as one comparable object three times over.
        ax.add_patch(
            plt.Rectangle(
                (i - 0.30, -band),
                0.60,
                2 * band,
                fc="none",
                ec=INK_2,
                lw=0.8,
                hatch="////",
                alpha=0.55,
                zorder=3,
            )
        )
        # The band's own value, sitting on TOP of its own rectangle. It used to be set to
        # the left of the rectangle on the zero line, where it overprinted both the zero
        # rule and the "perfect agreement" note -- a figure that overprints its own number
        # is a figure that mis-reports it.
        ax.annotate(
            f"±{band:.2f} %",
            xy=(i + 0.32, band),
            xytext=(0, 1.5),
            textcoords="offset points",
            ha="left",
            va="bottom",
            fontsize=6.8,
            color=INK_2,
            zorder=7,
        )

        # the error itself. MARKER encodes the measurand, colour encodes the SIGN --
        # and the sign is also stated in the data label, so colour is never load-alone.
        marker = "s" if m["measurand"] == "STAGE" else "o"
        ax.plot([i], [err], marker, ms=11.5, color=colour, mec="white", mew=1.3, zorder=6)
        ax.annotate(
            f"{err:+.2f} %",
            xy=(i, err),
            xytext=(0, 15 if err > 0 else -19),
            textcoords="offset points",
            ha="center",
            fontsize=9.6,
            fontweight="bold",
            color=colour,
            zorder=7,
        )
        ax.annotate(
            f"{k:.2f}× its own band",
            xy=(i, err),
            xytext=(0, 29 if err > 0 else -31),
            textcoords="offset points",
            ha="center",
            fontsize=6.9,
            color=INK_2,
            zorder=7,
        )

    ax.axhline(0.0, color=INK, lw=1.2, zorder=4)
    ax.text(
        -0.55,
        0.7,
        "perfect agreement",
        fontsize=6.9,
        color=INK_2,
        style="italic",
        va="bottom",
        ha="left",
        zorder=7,
    )

    # ---- The per-machine block: measurand, and WHAT KIND OF OBJECT that machine's band
    #      is. This lives BELOW THE AXES, in a blended transform (x in data, y in axes
    #      fraction), not inside the data area. It was inside the axes at a hand-picked
    #      y, where Eckardt's own "-2.73 %" data label landed on top of its
    #      "IMPELLER-ONLY" badge -- the exact overprint defect fig02_the_map.py records
    #      in its own comments. Outside the axes it cannot collide with a datum at all.
    errs = [res[m["name"]]["err"] for m in MACHINES]
    blend = transforms.blended_transform_factory(ax.transData, ax.transAxes)
    for i, m in enumerate(MACHINES):
        colour = POS if res[m["name"]]["err"] > 0 else NEG
        ax.text(
            i,
            -0.255,
            m["measurand"],
            transform=blend,
            ha="center",
            va="center",
            fontsize=7.0,
            fontweight="bold",
            color=colour,
            clip_on=False,
            zorder=7,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=colour, lw=0.8),
        )
        ax.text(
            i,
            -0.315,
            m["band_kind"],
            transform=blend,
            ha="center",
            va="top",
            fontsize=6.2,
            color=INK_MUTED,
            linespacing=1.5,
            clip_on=False,
            zorder=7,
        )

    ax.set_xticks(xs)
    ax.set_xticklabels(
        [m["label"] for m in MACHINES], fontsize=9.0, fontweight="bold", linespacing=1.4
    )
    # Stated IN WORDS and IN SYMBOLS: this is the same convention \PREck / \PRHecc /
    # \PRCthree carry, and this figure asserts its plotted values against those macros.
    ax.set_ylabel(
        "signed stage-PR error, (model − rig)/rig   [%]\npositive ⇒ the model over-predicts"
    )
    ax.set_ylim(min(errs) - 9.5, max(errs) + 8.5)
    ax.set_xlim(-0.62, len(MACHINES) - 0.38)
    ax.tick_params(axis="x", length=0, pad=6)
    tidy(ax)

    # THE claim, stated on the figure. It sits in the empty low-centre region: up at the
    # top it covered HECC's own "12.31x its own band" label -- a claim box that hides one
    # of the three numbers it is making a claim about.
    ax.text(
        1.10,
        min(errs) - 3.1,
        "THE ERRORS DO NOT SHARE A SIGN.\nThere is no bias to calibrate out.",
        fontsize=8.8,
        fontweight="bold",
        color=INK,
        ha="center",
        va="center",
        linespacing=1.5,
        bbox=dict(boxstyle="round,pad=0.45", fc="#fffbe6", ec=INK, lw=0.9),
        zorder=8,
    )

    legend_handles = [
        plt.Line2D(
            [],
            [],
            marker="s",
            ls="",
            ms=7.5,
            color=POS,
            mec="white",
            mew=1.0,
            label="STAGE measurand",
        ),
        plt.Line2D(
            [],
            [],
            marker="o",
            ls="",
            ms=7.5,
            color=NEG,
            mec="white",
            mew=1.0,
            label="IMPELLER-ONLY measurand",
        ),
        plt.Rectangle(
            (0, 0),
            1,
            1,
            fc="none",
            ec=INK_2,
            lw=0.8,
            hatch="////",
            label="each machine's own band — NOT like-for-like (see below)",
        ),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.028),
        ncol=3,
        handletextpad=0.55,
        columnspacing=1.5,
        borderpad=0.0,
    )

    fig.suptitle(
        "FIG-M4 — one frozen coefficient set, three machines, nothing tuned.",
        fontsize=10.2,
        fontweight="bold",
        y=0.995,
    )
    fig.text(
        0.5,
        0.938,
        "Every error re-solved by this script through the same entry points that emit the paper's macros.",
        ha="center",
        va="bottom",
        fontsize=7.4,
        color=INK_2,
    )

    provenance(
        fig,
        "Signed error = 100·(model stage PR / measured PR − 1), re-solved here through correlation_audit.SOLVERS under "
        "OhLossSet() — the same computation that emits \\PREck, \\PRHecc and \\PRCthree, so figure and prose cannot "
        "disagree (verify: this script with --check).\n"
        "THE THREE BANDS ARE NOT THE SAME KIND OF OBJECT. Eckardt's and HECC's band VALUES are stated by their sources; "
        "NEITHER SOURCE STATES A COVERAGE FACTOR, so no band here is a 2σ band and none is labelled one. CC3's is a "
        "digitization floor this project invented: it bounds our own confidence, does not measure CC3, and a scaled "
        "band can never buy a pass.\n"
        "The multiples k = |error| / band are each machine against ITS OWN instrument. They are not a ranking and are "
        "not comparable across the three.\n"
        "The confound is stated, not buried: HECC is a STAGE measurand; Eckardt and CC3 are IMPELLER-ONLY.",
        y=-0.010,
    )

    save(fig, "figv2_sign_split")


if __name__ == "__main__":
    main()
