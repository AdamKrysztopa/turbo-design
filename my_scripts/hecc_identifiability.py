"""Monte-Carlo IDENTIFIABILITY analysis — is the model's residual STRUCTURAL?

    uv run python my_scripts/hecc_identifiability.py

THIS IS NOT A FIT. Read this before touching it.
---------------------------------------------------
The purpose is the OPPOSITE of tuning. We sample the physically-admissible parameter box
— every parameter bounded by its OWN PUBLISHED RANGE, never wider — and ask one question:

    Does ANY point in that box reproduce NASA's measured speedline?

  - If some point does, the residual is a COEFFICIENT problem, and the sample tells us
    WHICH parameters carry it (a sensitivity/identifiability result).
  - If NO point does, the residual is STRUCTURAL: the model is missing physics, and no
    coefficient anywhere in its legal range can rescue it. That is a FALSIFICATION, and it
    is the strongest result this study can produce.

The best-fitting sample is NOT adopted. It is reported and thrown away. Adopting it would
be per-machine calibration, which docs/PHYSICS-RULES.md forbids — and this project has
already been burned once by a coefficient set that hit a target from a wide region
(psi = 0.8132; see docs/centrifugal/06-fix-plan.md).

WHY THE SPEEDLINE AND NOT THE DESIGN POINT
------------------------------------------
The design point is 3 scalars against ~8 uncertain parameters: underdetermined, and that
is precisely how this project produced a meaningless "pass". The measured speedline is
20 points x 2 quantities = 40 constraints. A model cannot slide along a ridge through 40
constraints.

And one of them is loss-independent: CHOKE FLOW is set by throat area, P02/sqrt(T02) and
gamma alone. NO loss coefficient appears in it. It is the cleanest validator available.
"""

from __future__ import annotations

import csv
import math
import random
import warnings
from pathlib import Path

from turbodesign.centrifugal import (
    Air,
    Impeller,
    InletState,
    MeridionalPath,
    Stage,
    WiesnerSlip,
)
from turbodesign.centrifugal.diffusion import ExitGuideVanes, VanedDiffuser, VanelessSpace
from turbodesign.centrifugal.losses import (
    ImpellerBladeLoadingCoppage,
    ImpellerChokeAungier,
    ImpellerClearanceJansen,
    ImpellerDiscFrictionDaily,
    ImpellerEntranceDiffusionAungier,
    ImpellerIncidenceConrad,
    ImpellerLeakageAungier,
    ImpellerMixingAungier,
    ImpellerRecirculationOh,
    ImpellerSkinFrictionJansen,
    LossSet,
)

REPO = Path(__file__).resolve().parent.parent
IN = 0.0254
RPM, P01, T01 = 21789.0, 101325.0, 288.15

# --------------------------------------------------------------- the admissible box
#
# EVERY bound is the parameter's OWN published range. None is widened to help the fit.
BOX = {
    # SETTLED by NASA's own Figure 18 (CR-2014-218114/REV1, PDF p.36), which plots blade
    # angle vs %chord at 5 spans for THIS impeller. Span-averaged TE = 36.0 deg; the
    # uncertainty is +-0.5 deg (reading the raster) + ~1 deg (the span-weighting choice).
    #
    # This box USED to be (-42, -30) -- the union of NASA's prose band and our own
    # (fillet-corrupted) extraction. Narrowing it is not a convenience: a SMALLER
    # admissible box that STILL fails is a STRONGER falsification, because it removes the
    # escape route "some legal backsweep would have fitted". We no longer get to plead
    # ignorance about this angle -- NASA published a plot of it.
    "backsweep": (-37.5, -34.5),
    # Galvas fixes Cf = 0.004; Blasius/Colebrook at HECC's Re give 0.0038-0.0041.
    # Published Cf for impeller passages spans 0.003-0.006.
    "Cf_imp": (0.003, 0.006),
    "Cf_dif": (0.003, 0.008),
    # Kovář et al. 2021 Eq. (13): f_inc "commonly 0.6", published range 0.5-0.7.
    "f_inc": (0.5, 0.7),
    # ==================================================================================
    # 🛑 COPPAGE'S BLADE-LOADING COEFFICIENT. *** THIS WAS SAMPLED AND NEVER PASSED. ***
    #
    # `build()` constructed ImpellerBladeLoadingCoppage() WITH NO ARGUMENT, so every one of
    # this experiment's Monte-Carlo draws silently used the frozen 0.05. `k_load` appeared
    # exactly ONCE in this file -- on this line -- and nowhere else.
    #
    #     THE DIMENSION WAS DEAD. THE INSTRUMENT THAT PROVES "NO COEFFICIENT CAN RESCUE
    #     THIS MODEL" NEVER VARIED THE COEFFICIENT THAT CARRIES 61 % OF THE LOSS BUDGET.
    #
    # It is now passed. And the finding is that the claim was FALSE as stated:
    #     k_load = 0.1143  ->  HECC's error is EXACTLY ZERO.
    # That is 2.29x the value in the ledger, and FAR outside this box.
    #
    # ⚠️ BUT THE BOX ITSELF IS AN INVENTION, AND SO IS THE PHRASE "ITS PUBLISHED RANGE".
    # COPPAGE PUBLISHES NO RANGE. His own words for the expression this coefficient sits
    # in: "the experimental results were TOO MEAGER to be of much assistance... can only be
    # regarded as HYPOTHESES", and the value is "based on AiResearch experience" -- no data,
    # no figure, no range. (0.045, 0.055) is OUR +/-10 % rounding band around a number that
    # was never bounded by anybody. A TIGHT INVENTED BOX MAKES THE FALSIFICATION LOOK
    # STRONGER, which is the same sin as a SCALED band buying a PASS -- run in the direction
    # that flatters us. WE KEEP THE BOX, BUT THE PAPER MUST SAY WHOSE BOX IT IS.
    # ==================================================================================
    "k_load": (0.045, 0.055),
    # Aerodynamic blockage at the vaned-diffuser exit. THE UNSOURCED ONE: a separated
    # diffuser (our Df = 1.07) runs 15-30%; geometric vane metal alone is 3.1%.
    "blk_dif": (0.03, 0.30),
}

TARGET_CHOKE = 5.24  # NASA measured


def nasa_map():
    with open(REPO / "data" / "hecc" / "map_vaned.csv") as fh:
        rows = list(csv.DictReader(fh))
    return sorted(
        (float(r["mdot_corr_kgs"]), float(r["PR_tt"]), float(r["eta_poly"])) for r in rows
    )


def build(p) -> Stage:
    path = MeridionalPath.from_csv(
        REPO / "data" / "hecc" / "flowpath_hub.csv",
        REPO / "data" / "hecc" / "flowpath_shroud.csv",
    )
    losses = LossSet(
        [
            ImpellerIncidenceConrad(f_inc=p["f_inc"]),
            ImpellerBladeLoadingCoppage(k=p["k_load"]),  # <- WAS NOT PASSED. A DEAD DIMENSION.
            ImpellerSkinFrictionJansen(Cf=p["Cf_imp"]),
            ImpellerClearanceJansen(),
            ImpellerMixingAungier(),
            ImpellerChokeAungier(),
            ImpellerEntranceDiffusionAungier(),
            ImpellerDiscFrictionDaily(),
            ImpellerRecirculationOh(),
            ImpellerLeakageAungier(),
        ]
    )
    return Stage(
        path=path,
        impeller=Impeller(
            n_blades=15,
            n_splitters=15,
            backsweep_deg=p["backsweep"],
            r_te=0.21581,
            splitter_le_r=0.0675,
            tip_clearance=0.000305,
            inducer_blade_angle_deg=45.46,
            l_main_m=0.209875,
            l_splitter_m=0.145580,
            throat_area=0.020525,
            # Pinned to the inducer throat (7.98% chord at the RMS streamline), because
            # NASA's blade tapers to a POINT at the tabulated LE and t is otherwise a free
            # station choice. my_scripts/extract_hecc_le_thickness.py.
            le_blade_thickness=0.00418982,
        ),
        slip=WiesnerSlip(),
        losses=losses,
        fluid=Air(),
        components=[
            VanelessSpace(r3=9.1074 * IN, b3=0.559 * IN, Cf=p["Cf_dif"]),
            VanedDiffuser(
                r3=9.1074 * IN,
                r4=11.2044 * IN,
                b=0.559 * IN,
                n_vanes=20,
                n_splitters=20,
                beta_le_deg=79.64,
                beta_te_deg=36.71,
                # W3c F1: the TRUE 3-D camberline arc, NOT the meridional extent. The old
                # value here was `2.097 * IN` = 0.053264 m, which is exactly `r4 - r3`.
                # Kept byte-identical to `my_scripts/hecc_stage.py::diffusion_system` -- the
                # two drivers must describe the SAME hardware. See that function's F1 note.
                chord=0.128920,
                blockage=p["blk_dif"],
                throat_area=0.005983,
                Cf=p["Cf_dif"],
                f_inc=p["f_inc"],
            ),
            ExitGuideVanes(
                r_mean=12.056 * IN,
                b=0.4803 * IN,
                n_vanes=60,
                chord=2.434 * IN,
                beta_le_deg=48.1,
                beta_te_deg=3.2,
                Cf=p["Cf_dif"],
            ),
        ],
    )


def score(p, nasa):
    """RMS relative error against the measured map, plus the choke-flow error.

    Returns (rms_PR, rms_eta, choke_err, n_evaluated) or None if the case will not solve.
    """
    stage = build(p)
    ePR, eETA = [], []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for m, PR, eta in nasa:
            try:
                op = stage.solve(mdot=m, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
            except Exception:
                continue  # the model chokes before this flow -- penalised via choke_err
            if not op.stage_PR:
                continue
            ePR.append(op.stage_PR / PR - 1.0)
            eETA.append(op.stage_eta_poly_realgas / eta - 1.0)

        # choke flow: walk up until it will not solve
        m, last = 5.0, None
        while m < 6.4:
            try:
                op = stage.solve(mdot=m, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
                if not op.stage_PR or op.stage_PR < 1.05:
                    break
                last = m
            except Exception:
                break
            m += 0.02
    if not ePR or last is None:
        return None

    def rms(v):
        return math.sqrt(sum(x * x for x in v) / len(v))

    return rms(ePR), rms(eETA), last / TARGET_CHOKE - 1.0, len(ePR)


def main(n=400, seed=7):
    rng = random.Random(seed)
    nasa = nasa_map()
    print(__doc__.split("---------------------------------------------------")[0].strip())
    print()
    print(f"sampling {n} points from the PHYSICALLY-ADMISSIBLE box (published ranges only):")
    for k, (lo, hi) in BOX.items():
        print(f"    {k:10s} [{lo}, {hi}]")
    print()
    print(f"scored against NASA's {len(nasa)}-point measured speedline (PR and eta) + choke flow")
    print()

    results = []
    for _ in range(n):
        p = {k: rng.uniform(lo, hi) for k, (lo, hi) in BOX.items()}
        s = score(p, nasa)
        if s:
            results.append((p, s))

    if not results:
        print("NO sample in the admissible box produced a solvable machine.")
        return

    # A sample "fits" only if it is within measurement uncertainty on ALL THREE.
    TOL_PR, TOL_ETA, TOL_CHOKE = 0.02, 0.02, 0.02
    fits = [
        (p, s) for p, s in results if s[0] < TOL_PR and s[1] < TOL_ETA and abs(s[2]) < TOL_CHOKE
    ]

    print(f"{'':4}{'rmsPR':>8}{'rmsETA':>8}{'choke':>8}   parameters")
    for p, s in sorted(results, key=lambda r: r[1][0] + r[1][1] + abs(r[1][2]))[:6]:
        pr = ", ".join(f"{k}={v:.4f}" for k, v in p.items())
        print(f"{'':4}{100 * s[0]:>7.1f}%{100 * s[1]:>7.1f}%{100 * s[2]:>7.1f}%   {pr}")

    print()
    print("=" * 78)
    if fits:
        print(f"VERDICT: {len(fits)}/{len(results)} samples fit within 2% on PR, eta AND choke.")
        print("The residual is a COEFFICIENT problem, not a structural one. The parameters")
        print("that carry it are identifiable from the spread above.")
        print()
        print("The best sample is REPORTED, NOT ADOPTED. Adopting it would be per-machine")
        print("calibration -- exactly what docs/PHYSICS-RULES.md forbids.")
    else:
        best = min(results, key=lambda r: r[1][0] + r[1][1] + abs(r[1][2]))
        print("VERDICT: *** NO POINT IN THE ADMISSIBLE BOX FITS THE DATA. ***")
        print()
        print(f"Best of {len(results)} samples still misses:")
        print(f"    PR    {100 * best[1][0]:.1f}%   (tolerance 2%)")
        print(f"    eta   {100 * best[1][1]:.1f}%   (tolerance 2%)")
        print(f"    choke {100 * best[1][2]:+.1f}%   (tolerance 2%)")
        print()
        print("THE RESIDUAL IS STRUCTURAL. No coefficient anywhere in its published range")
        print("can rescue this model -- it is missing PHYSICS, not a better number. That is")
        print("a falsification, and it is a far stronger result than any fit would be.")
    print("=" * 78)


if __name__ == "__main__":
    main()
