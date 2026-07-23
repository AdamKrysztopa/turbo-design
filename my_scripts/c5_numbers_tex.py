"""GENERATE docs/paper/v3/tex/generated/c5-numbers.tex -- COMPANION C5's NUMBERS AS MACROS.

    uv run python my_scripts/c5_numbers_tex.py

WHY
----------------------------------------------------------------------------------------
Companion C5 ("The Validation") never types a numeric literal. Every figure it quotes is a
`\\Cfive...` macro emitted here from a LIVE re-solve of the M5 MIT/Deniz leg -- the baseline
(`mit_deniz_baseline.build_baseline`), the component bake-off (`mit_deniz_bakeoff.build`) and
the leave-one-out transfer to HECC (`mit_deniz_transfer.collect`). Re-solving live (not reading a
committed JSON) means the file reproduces on a clean checkout.

    THE DRIVERS ARE THE RECORD.  THIS TURNS THEIR RESULTS INTO SYMBOLS THE AUTHOR
    CANNOT MIS-TYPE.

`tests/validation/test_c5_numbers_tex.py` fails if the committed file drifts from a fresh
regeneration.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "my_scripts"))

warnings.simplefilter("ignore")

OUT = REPO / "docs" / "paper" / "v3" / "tex" / "generated" / "c5-numbers.tex"


def _macro(name: str, value: str) -> str:
    return f"\\newcommand{{\\{name}}}{{{value}}}\n"


def build() -> str:
    import mit_deniz_bakeoff as bo
    import mit_deniz_transfer as tr

    # --- component bake-off on the MIT straight-channel (the selection target) --------------
    bake = bo.bakeoff("straight_channel")
    d0 = bake["summaries"]["D0"]
    dgal = bake["summaries"]["D_GAL"]

    # --- leave-one-out transfer to the HECC vaned stage -------------------------------------
    t = tr.collect()

    lines: list[str] = []
    lines.append("% =====================================================================\n")
    lines.append("%  C5 NUMBERS -- GENERATED, DO NOT EDIT.\n")
    lines.append("%  Source: my_scripts/c5_numbers_tex.py  <-  LIVE re-solve of the M5 MIT leg\n")
    lines.append("%          (mit_deniz_bakeoff.bakeoff + mit_deniz_transfer.collect)\n")
    lines.append("%  Guard : tests/validation/test_c5_numbers_tex.py\n")
    lines.append("%  NEVER TYPE A NUMBER. Regenerate; never hand-edit.\n")
    lines.append("% =====================================================================\n")

    # ---- MIT component selection: D0 vs D-GAL vs the measured band --------------------------
    lines.append(_macro("CfiveMITnrows", str(d0["n_curve_rows"])))
    lines.append(_macro("CfiveMITrefMach", f"{bake['reference_mach']:.2f}"))
    lines.append(_macro("CfiveMITdzeroWithinBand", str(d0["n_within_band"])))
    lines.append(_macro("CfiveMITdgalWithinBand", str(dgal["n_within_band"])))
    lines.append(_macro("CfiveMITdzeroResidual", f"{d0['mean_signed_residual']:.3f}"))
    lines.append(_macro("CfiveMITdgalResidual", f"{dgal['mean_signed_residual']:.3f}"))
    lines.append(_macro("CfiveMITdzeroRms", f"{d0['rms_residual']:.3f}"))
    lines.append(_macro("CfiveMITdgalRms", f"{dgal['rms_residual']:.3f}"))

    # ---- HECC leave-one-out transfer of the MIT winner (D-GAL) -----------------------------
    lines.append(_macro("CfiveHeccArGalvas", f"{t['ar_galvas_hecc']:.2f}"))
    lines.append(_macro("CfiveHeccNboth", str(t["n_scored_both"])))
    lines.append(_macro("CfiveHeccNworse", str(t["n_dgal_worse_than_d0"])))
    lines.append(_macro("CfiveHeccDzeroAbsErr", f"{t['d0_mean_abs_err_tpr70']:.3f}"))
    lines.append(_macro("CfiveHeccDgalAbsErr", f"{t['dgal_mean_abs_err_tpr70']:.3f}"))
    lines.append(_macro("CfiveHeccDzeroSignedErr", f"{t['d0_mean_signed_err']:.3f}"))
    lines.append(_macro("CfiveHeccDgalSignedErr", f"{t['dgal_mean_signed_err']:.3f}"))
    lines.append(_macro("CfiveHeccDgalOutRange", str(t["dgal_out_of_range"])))

    return "".join(lines)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build())
    print(f"wrote {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
