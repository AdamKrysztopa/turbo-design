"""GENERATE docs/paper/v3/tex/generated/c4-numbers.tex -- COMPANION C4's NUMBERS AS MACROS.

    uv run python my_scripts/c4_numbers_tex.py

WHY
----------------------------------------------------------------------------------------
Companion C4 ("The Vaned Diffuser") never types a numeric literal. Every figure it quotes
is a `\\Cfour...` macro emitted here from the pre-registered W3d bake-off record
(`my_scripts/outputs/w3d_bakeoff.json`) plus a LIVE re-solve of the choke anatomy
(`hecc_choke_anatomy.choke_anatomy_live`). There is no literal in the .tex to go stale.

    THE JSON IS THE BAKE-OFF RECORD.  THIS TURNS ITS ROWS INTO SYMBOLS THE AUTHOR
    CANNOT MIS-TYPE.

`tests/validation/test_c4_numbers_tex.py` fails if the committed file drifts from a fresh
regeneration.
"""

from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "my_scripts"))

warnings.simplefilter("ignore")

BAKEOFF = REPO / "my_scripts" / "outputs" / "w3d_bakeoff.json"
W3C = REPO / "my_scripts" / "outputs" / "w3c_bakeoff.json"  # D1 Galvas-Cp recovery bake-off
REACH = REPO / "my_scripts" / "outputs" / "w3c_reachability.json"  # loss-term reachability
OUT = REPO / "docs" / "paper" / "v3" / "tex" / "generated" / "c4-numbers.tex"

# LaTeX macros cannot contain digits -> spell the speedline out.
SPEED_NAME = {
    "70": "Seventy",
    "75": "SeventyFive",
    "85": "EightyFive",
    "90": "Ninety",
    "95": "NinetyFive",
    "100": "Hundred",
    "105": "HundredFive",
}
SPEEDS = ["70", "75", "85", "90", "95", "100", "105"]


def _droop(x: float) -> str:
    """Signed droop percentage; the value already carries its sign (e.g. -19.8\\%)."""
    return f"{x:.1f}\\%"


def _macro(name: str, value: str) -> str:
    return f"\\newcommand{{\\{name}}}{{{value}}}\n"


def build() -> str:
    d = json.loads(BAKEOFF.read_text())
    speeds = d["speeds"]

    lines: list[str] = []
    lines.append("% =====================================================================\n")
    lines.append("%  C4 NUMBERS -- GENERATED, DO NOT EDIT.\n")
    lines.append(
        "%  Source: my_scripts/c4_numbers_tex.py  <-  my_scripts/outputs/w3d_bakeoff.json\n"
    )
    lines.append("%          + LIVE re-solve: hecc_choke_anatomy.choke_anatomy_live()\n")
    lines.append("%  Guard : tests/validation/test_c4_numbers_tex.py\n")
    lines.append("%  NEVER TYPE A NUMBER. Regenerate; never hand-edit.\n")
    lines.append("% =====================================================================\n")

    # ---- per-speedline droops (measured, D0 control, D-GAL variant) --------------------
    for s in SPEEDS:
        nm = SPEED_NAME[s]
        raw = speeds[s]["raw"]
        lines.append(_macro(f"CfourMeasDroop{nm}", _droop(raw["meas"]["droop_pct"])))
        lines.append(_macro(f"CfourDzeroDroop{nm}", _droop(raw["d0"]["droop_pct"])))
        lines.append(_macro(f"CfourDgalDroop{nm}", _droop(raw["dgal"]["droop_pct"])))

    # ---- component-level diffuser recovery (Cp), 70% line ------------------------------
    cp = d["component_cp_70"]
    peak, end = cp[0], cp[-1]
    lines.append(_macro("CfourCpMeasPeak", f"{peak['cp_meas']:.3f}"))
    lines.append(_macro("CfourCpMeasEnd", f"{end['cp_meas']:.3f}"))
    lines.append(_macro("CfourCpDzeroEnd", f"{end['cp_d0']:.3f}"))
    lines.append(_macro("CfourCpDgalEnd", f"{end['cp_dgal']:.3f}"))
    lines.append(_macro("CfourPhiEnd", f"{end['phi']:.2f}"))

    # ---- Galvas endwall blockage B5 range across every settled row ---------------------
    b5 = [r["b5"] for s in SPEEDS for r in speeds[s]["rows"]]
    lines.append(_macro("CfourBfiveLo", f"{min(b5):.4f}"))
    lines.append(_macro("CfourBfiveHi", f"{max(b5):.4f}"))

    # ---- 70% campaign-segmented droops (dominant segment 0, rebuild segment 1) ---------
    seg = speeds["70"]["segmented"]
    lines.append(_macro("CfourMeasDroopSegZero", _droop(seg["0"]["meas"]["droop_pct"])))
    lines.append(_macro("CfourMeasDroopSegOne", _droop(seg["1"]["meas"]["droop_pct"])))
    lines.append(_macro("CfourDgalDroopSegZero", _droop(seg["0"]["dgal"]["droop_pct"])))

    # ---- number of vaned speedlines ----------------------------------------------------
    lines.append(_macro("CfourNspeeds", str(len(SPEEDS))))

    # ---- choke anatomy at the highest-flow settled 100% row (LIVE re-solve) ------------
    #  hecc_choke_anatomy.choke_anatomy_live() re-solves the vaned rows through the SAME
    #  frozen model, so this reproduces on a clean checkout. per_speed[100] holds the
    #  geometric-throat 1-D sonic capacity and the measured-flow/capacity fraction.
    import hecc_choke_anatomy as hca  # noqa: E402  (heavy import; kept local to build())

    ps = hca.choke_anatomy_live()["per_speed"][100]
    throat_cap = ps["throat_capacity"]
    frac = ps["mdot_over_capacity"]  # measured MDOTC / geometric-throat capacity
    meas_choke = frac * throat_cap
    lines.append(_macro("CfourThroatCapHundred", f"{throat_cap:.2f}"))
    lines.append(_macro("CfourMeasChokeHundred", f"{meas_choke:.2f}"))
    lines.append(_macro("CfourChokeFracHundred", f"{100.0 * frac:.1f}\\%"))
    # effective-area DEFICIT the rig implies = 1 - (measured choke / geometric capacity).
    lines.append(_macro("CfourChokeAreaDeficit", f"{100.0 * (1.0 - frac):.1f}\\%"))

    # ---- exit-annulus / geometric-throat ratio: the PRE-C1 defect magnitude A_exit/A_th -------
    #  Computed live from the SAME frozen VanedDiffuser the solver runs, so it cannot go stale.
    #  A_exit is the radial-station annulus 2*pi*r4*b*(1-blockage) (the b2 rule); A_th its throat.
    import math  # noqa: E402

    from hecc_stage import BACKSWEEP, build  # noqa: E402

    from turbodesign.centrifugal.diffusion import VanedDiffuser  # noqa: E402

    _vd = next(c for c in build(BACKSWEEP).components if isinstance(c, VanedDiffuser))
    _a_exit = 2.0 * math.pi * _vd.r4 * _vd.b * (1.0 - _vd.blockage)
    lines.append(_macro("CfourExitThroatRatio", f"{_a_exit / _vd.throat_area:.2f}"))

    # ---- D1 Galvas-Cp recovery bake-off (W3c, findings/32): the 70% selection line ---------
    #  w3c_cp_bakeoff_json.py <- w3c_bakeoff.score_line. Both candidates fail every row: the
    #  count of rows inside their own band IS the result (outcome B4).
    w3c = json.loads(W3C.read_text())["speeds"]["70"]
    lines.append(_macro("CfourDoneScoreableSeventy", str(w3c["d1_scoreable"])))
    lines.append(_macro("CfourDoneInBandSeventy", str(w3c["d1_in_band"])))
    lines.append(_macro("CfourDzeroInBandSeventy", str(w3c["d0_in_band"])))
    lines.append(_macro("CfourDoneNrowsSeventy", str(w3c["n_rows"])))

    # ---- Loss-term REACHABILITY diagnostic (W3c, findings/33 -> tracked hecc_reachability.py)
    #  The multiplier each internal term needs to close the measured Cp, and whether incidence
    #  at its physical ceiling (f_inc = 1.0, fraction of KE) EVER reaches the band.
    r = json.loads(REACH.read_text())["summary"]
    pub = json.loads(REACH.read_text())["published"]
    lines.append(_macro("CfourFincPub", f"{pub['f_inc']:.1f}"))
    lines.append(_macro("CfourFincCeiling", f"{pub['f_inc_ceiling']:.1f}"))
    lines.append(_macro("CfourFincReqLo", f"{r['finc_req_min']:.0f}"))
    lines.append(_macro("CfourFincReqHi", f"{r['finc_req_max']:.0f}"))
    lines.append(_macro("CfourFincReqTimesLo", f"{r['finc_req_min'] / pub['f_inc']:.0f}"))
    lines.append(_macro("CfourFincReqTimesHi", f"{r['finc_req_max'] / pub['f_inc']:.0f}"))
    lines.append(_macro("CfourFincCeilingWorstBand", f"{r['finc_ceiling_reached_band_worst']:.1f}"))
    lines.append(_macro("CfourReachNrows", str(r["n_rows"])))

    return "".join(lines)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build())
    print(f"wrote {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
