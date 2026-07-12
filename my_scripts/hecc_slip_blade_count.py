"""Which blade count does the SLIP model want? A sixth free knob, previously undocumented.

    uv run python my_scripts/hecc_slip_blade_count.py

THIS IS A DIAGNOSTIC, NOT A FIT. Nothing here is adopted.

Wiesner:  sigma = 1 - sqrt(cos beta2b) / Z**0.7

Wiesner (1967) was fitted on impellers with NO SPLITTERS. Applying it to HECC's 15 main +
15 splitter impeller therefore REQUIRES choosing a Z -- and that choice was never
documented. It is not a small one: it is worth 5.5 points of psi and 7.7 points of PR.

The candidates, and what each one MEANS:

  Z = 15     the MAIN blades only. Wrong at the exit: the splitters reach the TE too.
  Z = 25.4   Z_eff, the length-weighted effective count (Aungier / Li 2023). THE VALUE IN
             USE. But its justification is about LOSS correlations (wetted area, hydraulic
             diameter), NOT about slip.
  Z = 30     ALL blades present at the exit. Slip is set by the blade-to-blade passage AT
             THE TE, and both blade rows are there. This is the defensible reading.

Two findings, and the second is the uncomfortable one:

  1. NO VALUE OF Z RECONCILES THE CONSTRAINTS. Where PR is nearly right (Z=15), psi is
     5.9% LOW. Where psi is right (Z ~ 23.5), PR is still ~4% high. Unlike the parasitic
     budget -- which cannot move pressure AT ALL (docs/PHYSICS-RULES.md rule 6, and see
     my_scripts/hecc_which_loss_is_missing.py) -- Z_slip moves all four outputs, because it
     is EULER WORK. So this closes the escape route that probe left open, and it is a third
     independent confirmation that the residual is STRUCTURAL.

  2. THE PHYSICALLY-CORRECT CHOICE (Z=30) IS THE WORST ONE. It makes psi, PR and choke all
     worse. That is the SAME PATTERN as the Figure-18 backsweep correction: moving an input
     toward what the geometry actually says pushes the model FURTHER from the measurement.
     Twice now. The model's Euler work is genuinely too high, and slip is not the escape.

Z_eff = 25.4 is RETAINED. Changing it to 30 would mean adopting a value because of what it
does to the answer -- and in the wrong direction at that. The point is to REPORT the knob,
not to turn it.
"""

from __future__ import annotations

import math
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hecc_stage import (  # noqa: E402
    BACKSWEEP,
    IMPELLER,
    MDOT_DESIGN,
    NASA,
    P01,
    RPM,
    T01,
    diffusion_system,
)

from turbodesign.centrifugal import (  # noqa: E402
    Air,
    Impeller,
    InletState,
    MeridionalPath,
    OhLossSet,
    Stage,
)
from turbodesign.centrifugal.slip import WiesnerSlip  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
NASA_CHOKE = 5.24


class FixedZWiesner(WiesnerSlip):
    """Wiesner with Z forced -- a probe of the Z-station question, not a model."""

    def __init__(self, Z_forced: float) -> None:
        self._Z = Z_forced

    # ⚠️ **kwargs, not a fixed signature. This override PINNED the argument list, and when
    # the SlipModel protocol grew `dbeta_dm` (the Qiu-slip work) THIS PROBE STOPPED RUNNING:
    #     TypeError: FixedZWiesner.sigma() got an unexpected keyword argument 'dbeta_dm'
    # It is the probe behind assumption A13 (Wiesner's Z is undefined on a splittered
    # impeller; Z_eff is a convention WE invented). A PROBE THAT NO LONGER RUNS CANNOT
    # SUPPORT A CLAIM IN THE PAPER -- and nothing noticed, because no test runs the drivers.
    def sigma(self, beta2b_deg, Z, Cm2_over_U2=None, omega=None, **kw):  # noqa: N803
        return super().sigma(
            beta2b_deg=beta2b_deg, Z=self._Z, Cm2_over_U2=Cm2_over_U2, omega=omega, **kw
        )


def _choke(stage: Stage) -> float | None:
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


def main() -> None:
    path = MeridionalPath.from_csv(
        REPO / "data" / "hecc" / "flowpath_hub.csv",
        REPO / "data" / "hecc" / "flowpath_shroud.csv",
    )
    print(__doc__.split("The candidates")[0].strip())
    print()
    print(
        f"{'Z':>6}{'sigma':>8}{'psi':>9}{'d%':>7}{'PR':>9}{'d%':>7}"
        f"{'eta':>9}{'d%':>7}{'choke':>7}{'d%':>7}  what this Z means"
    )
    print("-" * 96)
    for Z, meaning in (
        (15.0, "MAIN blades only -- wrong at the exit"),
        (25.4048, "Z_eff, length-weighted  <-- IN USE"),
        (30.0, "ALL blades at the exit -- the defensible reading"),
    ):
        stage = Stage(
            path=path,
            impeller=Impeller(backsweep_deg=BACKSWEEP, **IMPELLER),
            slip=FixedZWiesner(Z),
            losses=OhLossSet(),
            fluid=Air(),
            components=diffusion_system(),
        )
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            op = stage.solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
        c = _choke(stage)
        sigma = 1.0 - math.sqrt(math.cos(math.radians(abs(BACKSWEEP)))) / Z**0.7
        print(
            f"{Z:>6.1f}{sigma:>8.4f}"
            f"{op.psi:>9.4f}{100 * (op.psi / NASA['psi'] - 1):>+6.1f}%"
            f"{op.stage_PR:>9.4f}{100 * (op.stage_PR / NASA['PR_tt'] - 1):>+6.1f}%"
            f"{op.stage_eta_poly_realgas:>9.4f}"
            f"{100 * (op.stage_eta_poly_realgas / NASA['eta_poly'] - 1):>+6.1f}%"
            f"{c:>7.2f}{100 * (c / NASA_CHOKE - 1):>+6.1f}%  {meaning}"
        )
    print(
        f"\n{'NASA':>6}{'':>8}{NASA['psi']:>9.4f}{'':>7}{NASA['PR_tt']:>9.4f}{'':>7}"
        f"{NASA['eta_poly']:>9.4f}{'':>7}{NASA_CHOKE:>7.2f}"
    )
    print("\nNo value of Z reconciles psi, PR and choke. The residual is STRUCTURAL.")
    print("And Z = 30 -- the physically correct one -- is the WORST. Reported, not turned.")


if __name__ == "__main__":
    main()
