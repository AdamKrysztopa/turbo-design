"""ONE ROOT ERROR, OR FOUR? Scale the dominant parasitic term and watch psi, PR AND choke.

THIS IS A DIAGNOSTIC, NOT A FIT. Nothing here is adopted. The question is structural:
does a SINGLE error explain psi (+1.7%), PR (+5.1%) and choke (+9%) simultaneously?

If it does, they are not four failures -- they are one failure observed four ways, and the
Monte-Carlo's inability to fit is explained by the fact that its box DID NOT CONTAIN this
parameter (Oh's recirculation has no published range to sample).
"""

import sys
import warnings
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, "my_scripts")
from hecc_stage import BACKSWEEP, IMPELLER, MDOT_DESIGN, NASA, P01, RPM, T01, diffusion_system

from turbodesign.centrifugal import Air, Impeller, InletState, MeridionalPath, Stage, WiesnerSlip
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

REPO = Path(__file__).resolve().parent.parent  # was an ABSOLUTE PATH to one laptop.
path = MeridionalPath.from_csv(
    REPO / "data/hecc/flowpath_hub.csv", REPO / "data/hecc/flowpath_shroud.csv"
)


@dataclass(frozen=True)
class ScaledRecirc:
    """Oh's recirculation, scaled. A DIAGNOSTIC PROBE -- not a model, not adopted."""

    kind = "parasitic"
    scale: float = 1.0

    def delta_h(self, state):
        return self.scale * ImpellerRecirculationOh().delta_h(state)


def build(scale):
    return Stage(
        path=path,
        impeller=Impeller(backsweep_deg=BACKSWEEP, **IMPELLER),
        slip=WiesnerSlip(),
        losses=LossSet(
            [
                ImpellerIncidenceConrad(),
                ImpellerBladeLoadingCoppage(),
                ImpellerSkinFrictionJansen(),
                ImpellerClearanceJansen(),
                ImpellerMixingAungier(),
                ImpellerChokeAungier(),
                ImpellerEntranceDiffusionAungier(),
                ImpellerDiscFrictionDaily(),
                ScaledRecirc(scale=scale),
                ImpellerLeakageAungier(),
            ]
        ),
        fluid=Air(),
        components=diffusion_system(),
    )


def choke(stage):
    m, last = 5.0, None
    while m < 6.2:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                op = stage.solve(mdot=m, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
            if not op.stage_PR or op.stage_PR < 1.05:
                break
            last = m
        except Exception:
            break
        m += 0.02
    return last


print("Scaling ONLY Oh's recirculation -- the term that is 90.1% of all parasitic work.")
print("Everything else is untouched, at its published value.\n")
print(f"{'scale':>7}{'psi':>9}{'d%':>7}{'PR':>9}{'d%':>7}{'eta':>9}{'d%':>7}{'choke':>8}{'d%':>7}")
print("-" * 70)
for s in (1.0, 0.9, 0.8, 0.75, 0.7, 0.6, 0.0):
    st = build(s)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        op = st.solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
    c = choke(st)
    dp = 100 * (op.psi / NASA["psi"] - 1)
    dpr = 100 * (op.stage_PR / NASA["PR_tt"] - 1)
    de = 100 * (op.stage_eta_poly_realgas / NASA["eta_poly"] - 1)
    dc = 100 * (c / 5.24 - 1) if c else float("nan")
    mark = "  <-- as published" if s == 1.0 else ""
    print(
        f"{s:>7.2f}{op.psi:>9.4f}{dp:>+6.1f}%{op.stage_PR:>9.4f}{dpr:>+6.1f}%"
        f"{op.stage_eta_poly_realgas:>9.4f}{de:>+6.1f}%{c:>8.2f}{dc:>+6.1f}%{mark}"
    )

print("\nNASA measured:  psi 0.8100   PR 4.6847   eta 0.8553   choke 5.24")
