"""Station-4 blockage reconstruction — promotes findings/33 §2 to a tracked instrument.

    uv run python my_scripts/diffuser_blockage.py --speed 0.70

THE QUESTION (findings/33). The measured vaned-diffuser static-pressure recovery `Cp` collapses
to zero and below at high flow. That has two physically distinct causes: (A) total pressure is
DESTROYED (a loss, what every bake-off candidate assumes), or (B) the flow never decelerates —
separation shrinks the effective area, dynamic head survives as a jet and mixes out downstream
of the tap plane. This driver reads the archive and tests branch (A) against a hard constraint.

THE CONSTRAINT. Total pressure cannot RISE across a stationary passage, so `P04 >= P06`, and
`P06` is measured. Reconstruct the station-4 total pressure implied by reading the measured exit
static as a full, uniform channel (branch A), and compare its implied 3->4 loss to the measured
3->6 loss. If branch (A) needs MORE loss to 4 than the measurement records all the way to 6, it
implies `P04 < P06` — impossible — and branch (A) is refuted. The same inequality, inverted,
is a model-free LOWER BOUND on the exit blockage.

MEASUREMENT-ONLY. The reconstruction uses measured statics (`P03`, `P3`, the exit taps),
measured physical `MDOT`, and measured `T07` as `T04` (a stationary row does no work, so
`T04 = T03 = T07`; CLAUDE.md rule 2). The exit flow ANGLE is the control's Carter angle — the
one modelled input, and it makes branch (A) look BETTER (a larger angle would need even more
blockage), so it cannot manufacture the contradiction. No solved model total pressure enters.

ADMISSIBILITY IS PHYSICAL, NOT A CAMPAIGN LABEL. `P06` is usable only where `P06 > P07` (a
total-pressure drop across the stationary bend). findings/24 found one campaign reads
`P06 < P07`, which is impossible and is excluded. The gate is `P06 > P07`. `UFLAG` is the
campaign label and is NEVER consulted for admissibility (CLAUDE.md rule 7b); on this line the
physical gate happens to coincide with `UFLAG == 0`, and that coincidence is recorded, not
relied upon.

THIS DRIVER RECORDS. It contains no threshold, no acceptance band and no verdict; the
adjudication is in findings/33, in prose, against the numbers printed here.
"""

from __future__ import annotations

import argparse
import math
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "my_scripts"))

import diffuser_cp as dc  # noqa: E402
import speedline_anatomy as sa  # noqa: E402
from hecc_cases import PSI_TO_PA  # noqa: E402

from turbodesign.centrifugal.diffusion import VanedDiffuser  # noqa: E402
from turbodesign.centrifugal.state import Air  # noqa: E402
from hecc_stage import BACKSWEEP, build  # noqa: E402

FLUID = Air()
RANKINE_TO_K = 5.0 / 9.0
LBM_TO_KG = 0.45359237

_VD: VanedDiffuser = next(c for c in build(BACKSWEEP).components if isinstance(c, VanedDiffuser))
R4 = _VD.r4
B4 = _VD.b
AREA4_GEOM = 2.0 * math.pi * _VD.r4 * _VD.b * (1.0 - _VD.blockage)
# The control's exit flow angle (Carter deviation on the metal TE angle). The ONE modelled
# input; using it makes branch (A) look as favourable as possible (see module docstring).
from turbodesign.centrifugal.diffusion import _Cascade  # noqa: E402

_CAS = _Cascade(
    beta_le_deg=_VD.beta_le_deg,
    beta_te_deg=_VD.beta_te_deg,
    chord=_VD._resolved_chord,
    n_vanes=_VD.n_vanes + _VD.n_splitters,
)
ALPHA4_DEG = _CAS.exit_flow_angle_deg(0.5 * (_VD.r3 + _VD.r4))


@dataclass(frozen=True)
class BlockageRow:
    """One settled row. RECORDS ONLY — carries no verdict (see test_ledger_carries_no_verdict)."""

    rdg: str
    campaign: str  # UFLAG -- the CAMPAIGN label, never an admissibility flag
    dflag: str
    config_family: str
    phi: float
    mdot_c_kg_s: float
    cp_te_measured: float
    # measured pressures, Pa
    p03_pa: float
    p3_pa: float
    p4_te_pa: float  # median of the exit taps (r >= 0.98 r4)
    p06_pa: Optional[float]
    p07_pa: Optional[float]
    # branch (A): the full-channel reading
    v4_full_channel: float
    omega_full_channel_3to4: float  # (P03 - P04_A)/(P03 - P3)
    p04_full_channel_provenance: str
    # the measured comparator and the admissibility gate
    omega_measured_3to6: Optional[float]  # (P03 - P06)/(P03 - P3)
    p06_admissible: bool  # == (P06 > P07); NOT a UFLAG test
    # the model-free bound (only where admissible)
    blockage_lower_bound: Optional[float]  # 1 - A_eff/A_geom at P04 = P06


def _full_channel_p04(p03: float, p3: float, p4: float, t04: float, mdot: float) -> tuple:
    """Branch (A): treat the measured exit static p4 as a uniform full-channel static.

    From continuity at the FULL geometric area, back out V4, then the total pressure that
    static+velocity imply. Measured inputs only. Returns (V4, P04_A).
    """
    rho4 = p4 / (FLUID.R * (t04 - 0.0))  # static density from measured static p4 and T (iterated)
    # V4 from continuity at full area and the fixed exit angle: mdot = rho4 * Vm4 * A_geom,
    # V4 = Vm4 / cos(alpha4). Iterate rho4 with the static temperature it implies.
    alpha4 = math.radians(ALPHA4_DEG)
    for _ in range(100):
        vm4 = mdot / (rho4 * AREA4_GEOM)
        v4 = vm4 / math.cos(alpha4)
        t_static = t04 - v4 * v4 / (2.0 * FLUID.cp)
        rho_new = p4 / (FLUID.R * t_static)
        if abs(rho_new - rho4) < 1e-9 * rho4:
            rho4 = rho_new
            break
        rho4 = rho_new
    t_static = t04 - v4 * v4 / (2.0 * FLUID.cp)
    p04 = p4 * (t04 / t_static) ** (FLUID.gamma / (FLUID.gamma - 1.0))
    return v4, p04


def _blockage_bound(
    p03: float, p3: float, p4: float, t04: float, mdot: float, p04_target: float
) -> float:
    """The effective-area ratio for which the JET (at reduced area) has total pressure p04_target,
    then 1 - that ratio. With p04_target = P06 (its lowest admissible value) this is a model-free
    lower bound on blockage. Solves mdot = rho_jet * Vm_jet * (A_geom * frac) for frac."""
    alpha4 = math.radians(ALPHA4_DEG)
    # jet static is the measured p4; its total is p04_target; that fixes the jet static T and V.
    t_static = t04 * (p4 / p04_target) ** ((FLUID.gamma - 1.0) / FLUID.gamma)
    v_jet = math.sqrt(max(2.0 * FLUID.cp * (t04 - t_static), 0.0))
    vm_jet = v_jet * math.cos(alpha4)
    rho_jet = p4 / (FLUID.R * t_static)
    area_eff = mdot / (rho_jet * vm_jet) if rho_jet * vm_jet > 0 else float("inf")
    return 1.0 - area_eff / AREA4_GEOM


def reconstruct(speed_frac: float = 0.70) -> list:
    """The settled rows of one vaned speedline, each reconstructed. RECORDS ONLY."""
    prof = dc.cp_profile(speed_frac, "vaned")
    raw = {r["RDG"]: r for r in (sa.raw_rows_for(speed_frac, "vaned") or [])}
    out = []
    for row in prof:
        rr = raw.get(row.rdg)
        if rr is None:
            continue
        te_p = [t.p_pa for t in row.taps if t.r_m >= dc.R4_M * 0.98]
        te_cp = [t.cp_measured for t in row.taps if t.r_m >= dc.R4_M * 0.98]
        if not te_p:
            continue
        p03 = float(rr["P03"]) * PSI_TO_PA
        p3 = float(rr["P3"]) * PSI_TO_PA
        p4 = statistics.median(te_p)
        t04 = float(rr["T07"]) * RANKINE_TO_K
        mdot = float(rr["MDOT"]) * LBM_TO_KG
        p06 = float(rr["P06"]) * PSI_TO_PA if rr.get("P06") else None
        p07 = float(rr["P07"]) * PSI_TO_PA if rr.get("P07") else None

        v4, p04_A = _full_channel_p04(p03, p3, p4, t04, mdot)
        omega_A = (p03 - p04_A) / (p03 - p3)
        admissible = p06 is not None and p07 is not None and p06 > p07
        omega_meas = (p03 - p06) / (p03 - p3) if p06 is not None else None
        blk = _blockage_bound(p03, p3, p4, t04, mdot, p06) if admissible else None

        out.append(
            BlockageRow(
                rdg=row.rdg,
                campaign=row.campaign,
                dflag=row.dflag,
                config_family=row.family,
                phi=row.phi,
                mdot_c_kg_s=row.mdot_c_kg_s,
                cp_te_measured=statistics.median(te_cp),
                p03_pa=p03,
                p3_pa=p3,
                p4_te_pa=p4,
                p06_pa=p06,
                p07_pa=p07,
                v4_full_channel=v4,
                omega_full_channel_3to4=omega_A,
                p04_full_channel_provenance="measured statics + MDOT + T07",
                omega_measured_3to6=omega_meas,
                p06_admissible=admissible,
                blockage_lower_bound=blk,
            )
        )
    return out


def _print(rows: list) -> None:
    print(
        f"\nstation-4 blockage reconstruction  ({rows[0].config_family}, "
        f"{len(rows)} settled rows, exit angle {ALPHA4_DEG:.3f} deg)"
    )
    print("  branch (A) = read the exit static as a full uniform channel. P0 cannot rise across")
    print("  a stationary passage, so P04 >= P06 (measured). Admissible where P06 > P07 only.\n")
    print(
        f"{'RDG':>6}{'UFL':>4}{'phi':>7}{'Cp_TE':>8}{'omega_A':>9}{'omega_36':>9}"
        f"{'P06>P07':>8}{'blk_bound':>10}"
    )
    for r in rows:
        om6 = f"{r.omega_measured_3to6:9.3f}" if r.omega_measured_3to6 is not None else f"{'-':>9}"
        blk = (
            f"{r.blockage_lower_bound:10.3f}"
            if r.blockage_lower_bound is not None
            else f"{'-':>10}"
        )
        print(
            f"{r.rdg:>6}{r.campaign:>4}{r.phi:7.3f}{r.cp_te_measured:8.4f}"
            f"{r.omega_full_channel_3to4:9.3f}{om6}{str(r.p06_admissible):>8}{blk}"
        )
    adm = [r for r in rows if r.p06_admissible]
    contra = [r for r in adm if r.omega_full_channel_3to4 > r.omega_measured_3to6]
    print(
        f"\n  admissible rows (P06>P07): {len(adm)}   "
        f"branch-(A) CONTRADICTED (omega_A > omega_36): {len(contra)}/{len(adm)}"
    )
    if adm:
        top = max(adm, key=lambda r: r.mdot_c_kg_s)
        print(
            f"  blockage lower bound at the top admissible flow (RDG {top.rdg}): "
            f"{top.blockage_lower_bound:.3f}"
        )
    print("\n  This driver RECORDS. No threshold, no verdict -- see findings/33 for adjudication.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--speed", type=float, default=0.70)
    args = ap.parse_args()
    _print(reconstruct(args.speed))


if __name__ == "__main__":
    main()
