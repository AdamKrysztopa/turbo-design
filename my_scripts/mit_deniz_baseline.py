"""M5 STEP 1(a) -- the MIT/Deniz COMPONENT baseline: frozen D0 vs measured Cp(alpha).

    uv run python my_scripts/mit_deniz_baseline.py --json my_scripts/outputs/mit_deniz_baseline.json

READ-ONLY / EXPLORATORY. Baseline before candidates (model-bakeoff skill; docs/plans/
M5-validation-campaign.md Part 1). NO coefficient is created, changed or fitted here;
`turbodesign/` is untouched. This driver SOLVES and RECORDS; it renders no verdict beyond the
band comparison the metric (data/experiments/BAKEOFF-PLAN.md §2) already declared.

WHAT THIS IS. The humbling snapshot: the FROZEN vaned-diffuser model (D0) evaluated on the
MIT straight-channel diffuser's OWN hardware (geometry: data/experiments/datasets/
mit_deniz_geometry.md, transcribed from Deniz 1997 GTL #225 Table 2.2), swept across the
measured diffuser-inlet flow angles, scored against the measured Cp(alpha) collapse curve
(data/experiments/datasets/mit_deniz_cp_alpha.csv). BEFORE any candidate.

THE MEASURAND (component, not stage -- BAKEOFF-PLAN.md §2, model-bakeoff §2):

    Cp = (P_exit - P_inlet) / (P0_inlet - P_inlet)

referenced to the diffuser INLET's own total and static -- a *diffuser* recovery, formed the
same way from the model's own inlet state, so it is a component comparison. Selection is on
THIS, never on a stage PR.

THE REFERENCE INLET MACH. MIT's Cp(alpha) is Mach-COLLAPSED (its central claim P1: Cp depends
on inlet angle, essentially NOT on inlet Mach up to >1.0). D0 is not Mach-invariant, so a
scalar residual needs a declared reference. We declare it PRINCIPLED, not cherry-picked:
`REFERENCE_MACH` is the highest swept inlet Mach at which D0 converges across the FULL measured
alpha range (so every scoreable row has a model value). D0's strong Mach dependence and its
premature choke are then reported as the Mach SWEEP -- the direct test of the collapse claim,
not hidden behind the single reference.

⚠️ WHAT THIS CANNOT DO (carry into every finding):
- Pressure-only: a P0-destruction / static-recovery measurement, NOT an energy balance.
- No torque channel anywhere -> parasitic/internal loss CANNOT be split.
- A component rig with a synthesised inlet: it certifies the DIFFUSER, not a full-stage match.
- The measured band is the DIGITIZED scatter half-width (mit_deniz_cp_alpha.csv), not a formal
  coverage-factored U except for the alpha_crit stall rows (+-0.5 deg).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import warnings
from dataclasses import asdict, dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

from turbodesign.centrifugal.diffusion import VanedDiffuser, state_from_totals  # noqa: E402
from turbodesign.centrifugal.state import Air, Choked  # noqa: E402

CSV_PATH = REPO / "data" / "experiments" / "datasets" / "mit_deniz_cp_alpha.csv"
DEFAULT_JSON = REPO / "my_scripts" / "outputs" / "mit_deniz_baseline.json"

# MIT straight-channel + discrete-passage diffuser geometry -- TRANSCRIBED, not fitted, from
# Deniz 1997 GTL #225 Table 2.2 (p.78). Full provenance + internal-consistency checks in
# data/experiments/datasets/mit_deniz_geometry.md. Only geometry is MIT; the frozen coefficient
# set (Cf, f_inc, choke constants) is unchanged -- that is the one-set rule.
GEOMETRY = {
    "straight_channel": dict(
        r3=0.203,  # r1, vane LE / diffuser inlet radius
        r4=0.303,  # r2, vane TE / diffuser exit radius
        b=0.009,  # passage depth
        n_vanes=30,  # Z_v
        n_splitters=0,
        beta_le_deg=69.0,  # vane angle from radial; straight channel -> LE == TE (~zero camber)
        beta_te_deg=69.0,
        throat_area=30 * 0.014 * 0.009,  # Z_v * W_th * b = 0.00378 m^2 (total geometric throat)
        chord=0.138,  # measured channel length L
        blockage=0.0,  # baseline; MIT controls inlet blockage separately
        name="VanedDiffuser_MIT_straight",
    ),
    # Discrete-passage build is a pipe/vane-island type, modelled here through the SAME frozen
    # cascade as a rougher secondary check (its AR=4.29 and L=0.112 differ; W_th/2theta not
    # tabulated for it, so the throat area is taken equal to the straight build's per the thesis
    # design rule "throat area chosen the same", §2.2). Reported as diagnostic, not the target.
    "discrete_passage": dict(
        r3=0.203,
        r4=0.281,  # r2 discrete column
        b=0.009,
        n_vanes=30,
        n_splitters=0,
        beta_le_deg=69.0,
        beta_te_deg=69.0,
        throat_area=30 * 0.014 * 0.009,
        chord=0.112,  # L discrete column
        blockage=0.0,
        name="VanedDiffuser_MIT_discrete",
    ),
}

# The inlet-Mach sweep. MIT spans 0.2 -> ~1.15 (the collapse range). The reference is chosen
# DATA-DRIVEN below (highest Mach with full-range convergence), never hand-picked.
MACH_SWEEP = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.15]

# Representative diffuser-inlet totals. Cp is a RATIO -> the absolute P0 level cancels; only
# inlet Mach and angle (and mild real-gas T dependence) matter. A plausible station state.
P0_INLET = 3.0e5
T0_INLET = 450.0


@dataclass(frozen=True)
class MachPoint:
    mach: float
    cp_model: float | None
    status: str  # "converged" | "choked" | "error"
    error: str | None


@dataclass(frozen=True)
class RowScore:
    diffuser: str
    alpha_deg: float
    cp_meas: float
    cp_band: float
    kind: str  # "curve" | "stall"
    source_fig: str
    # at the declared reference Mach:
    cp_model: float | None
    status: str
    error: str | None
    delta: float | None  # cp_meas - cp_model
    k: float | None  # |delta| / band
    scoreable: str  # "yes" | "no_model" | "stall"
    why: str
    # the sweep (diagnostic; the P1 collapse test):
    sweep: tuple
    choke_onset_mach: float | None  # lowest swept Mach at which D0 chokes for this alpha


def _fluid() -> Air:
    return Air()


def _inlet_state(vd: VanedDiffuser, alpha_deg: float, mach_in: float, fluid: Air):
    """A diffuser-inlet FlowState at (alpha from radial, inlet absolute Mach) + the mdot it
    implies through the inlet annulus. alpha_MIT (from radial) == FlowState.alpha (from
    meridional) at a radial station -- see mit_deniz_geometry.md."""
    alpha = math.radians(alpha_deg)
    V = mach_in * fluid.speed_of_sound(T0_INLET)
    for _ in range(100):  # converge V against the temperature-dependent sound speed
        T = T0_INLET - V * V / (2.0 * fluid.cp)
        V_new = mach_in * fluid.speed_of_sound(T)
        if abs(V_new - V) < 1e-9:
            V = V_new
            break
        V = V_new
    Vm, Vt = V * math.cos(alpha), V * math.sin(alpha)
    inlet = state_from_totals(P0_INLET, T0_INLET, Vm, Vt, vd.r3, vd.b, fluid, s=0.0)
    area_in = 2.0 * math.pi * vd.r3 * vd.b
    mdot = inlet.rho * Vm * area_in
    return inlet, mdot


def _cp_through_d0(vd: VanedDiffuser, alpha_deg: float, mach_in: float, fluid: Air) -> MachPoint:
    """Solve one (alpha, Mach) through the frozen D0 diffuser; return Cp or the exception."""
    inlet, mdot = _inlet_state(vd, alpha_deg, mach_in, fluid)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # range warnings are recorded structurally, not here
            out = vd.solve(inlet, mdot, fluid)
    except Choked as exc:
        return MachPoint(mach_in, None, "choked", str(exc))
    except Exception as exc:  # noqa: BLE001 -- honesty contract: show the ACTUAL solver exception
        return MachPoint(mach_in, None, "error", f"{type(exc).__name__}: {exc}")
    dyn = inlet.P0 - inlet.P
    if dyn <= 0.0:
        return MachPoint(mach_in, None, "error", "non-positive inlet dynamic head")
    return MachPoint(mach_in, (out.P - inlet.P) / dyn, "converged", None)


def _reference_mach(sweeps_by_alpha: dict) -> float:
    """The highest swept inlet Mach at which D0 converges for EVERY scoreable alpha of this
    diffuser -- a principled, data-driven reference so every row has a model value. Falls back
    to the lowest swept Mach if none is universally convergent (then some rows are no_model)."""
    for mach in sorted(MACH_SWEEP, reverse=True):
        if all(
            any(p.mach == mach and p.status == "converged" for p in sweep)
            for sweep in sweeps_by_alpha.values()
        ):
            return mach
    return min(MACH_SWEEP)


def score_diffuser(diffuser: str, rows: list[dict], fluid: Air) -> dict:
    """Solve every row of one diffuser build through frozen D0; score curve rows at the
    reference Mach; keep the full sweep as the collapse diagnostic."""
    vd = VanedDiffuser(**GEOMETRY[diffuser])
    curve_rows = [r for r in rows if r["kind"] == "curve"]
    stall_rows = [r for r in rows if r["kind"] == "stall"]

    # First pass: full Mach sweep per curve alpha (needed to choose the reference Mach).
    sweeps: dict[float, list] = {}
    for r in curve_rows:
        a = float(r["alpha_deg"])
        sweeps[a] = [_cp_through_d0(vd, a, m, fluid) for m in MACH_SWEEP]
    ref_mach = _reference_mach(sweeps) if sweeps else min(MACH_SWEEP)

    scored: list[RowScore] = []
    for r in curve_rows:
        a = float(r["alpha_deg"])
        band = float(r["Cp_band"])
        cp_meas = float(r["Cp"])
        sweep = sweeps[a]
        ref = next(p for p in sweep if p.mach == ref_mach)
        choke_onset = next((p.mach for p in sweep if p.status == "choked"), None)
        if ref.status == "converged":
            delta = cp_meas - ref.cp_model
            k = abs(delta) / band if band else None
            scoreable, why = "yes", f"scored at reference inlet Mach {ref_mach:.2f}"
        else:
            delta = k = None
            scoreable = "no_model"
            why = f"D0 does not converge at reference Mach {ref_mach:.2f}: {ref.error}"
        scored.append(
            RowScore(
                diffuser=diffuser,
                alpha_deg=a,
                cp_meas=cp_meas,
                cp_band=band,
                kind="curve",
                source_fig=r["source_fig"],
                cp_model=ref.cp_model,
                status=ref.status,
                error=ref.error,
                delta=delta,
                k=k,
                scoreable=scoreable,
                why=why,
                sweep=tuple(sweeps[a]),
                choke_onset_mach=choke_onset,
            )
        )

    # Stall rows: the operating-range limit (alpha_crit). D0's own range limit is where it first
    # chokes as alpha DECREASES at the reference Mach (a diffuser opens up / chokes at low angle);
    # compared to MIT's measured alpha_crit +-0.5. Scored on the RANGE, never on Cp.
    stall = []
    for r in stall_rows:
        a = float(r["alpha_deg"])
        stall.append(
            {
                "alpha_crit_meas_deg": a,
                "band_deg": float(r["Cp_band"]) if r["kind"] != "stall" else 0.5,
                "source_fig": r["source_fig"],
                "why": "MIT rotating-stall onset (momentum-averaged inlet angle), +-0.5 deg",
            }
        )

    convergent = [s for s in scored if s.scoreable == "yes"]
    deltas = [s.delta for s in convergent]
    ks = [s.k for s in convergent if s.k is not None]
    summary = {
        "n_curve_rows": len(scored),
        "n_scored": len(convergent),
        "n_no_model": sum(1 for s in scored if s.scoreable == "no_model"),
        "reference_mach": ref_mach,
        "mean_signed_residual": (sum(deltas) / len(deltas)) if deltas else None,
        "rms_residual": (math.sqrt(sum(d * d for d in deltas) / len(deltas))) if deltas else None,
        "max_k": max(ks) if ks else None,
        "n_within_band": sum(1 for s in convergent if s.k is not None and s.k <= 1.0),
        # the P1 collapse test: does D0 stay convergent across the MIT Mach range?
        "highest_full_range_convergent_mach": ref_mach,
        "mit_mach_ceiling": max(MACH_SWEEP),
        "choke_onset_min_mach": min(
            (s.choke_onset_mach for s in scored if s.choke_onset_mach is not None),
            default=None,
        ),
    }
    return {
        "diffuser": diffuser,
        "geometry": {k: v for k, v in GEOMETRY[diffuser].items() if k != "name"},
        "rows": [asdict(s) for s in scored],
        "stall": stall,
        "summary": summary,
    }


def load_rows(csv_path: Path = CSV_PATH) -> list[dict]:
    with open(csv_path, newline="", encoding="utf-8") as fh:
        return [r for r in csv.DictReader(_decomment(fh)) if r.get("diffuser")]


def _decomment(fh):
    for line in fh:
        if not line.lstrip().startswith("#"):
            yield line


def build_baseline(csv_path: Path = CSV_PATH) -> dict:
    fluid = _fluid()
    rows = load_rows(csv_path)
    by_diff: dict[str, list] = {}
    for r in rows:
        by_diff.setdefault(r["diffuser"], []).append(r)
    return {
        "machine": "mit_deniz",
        "measurand": "component vaned-diffuser Cp = f(momentum-averaged inlet flow angle)",
        "source": "Deniz 1997 GTL #225; geometry Table 2.2 (mit_deniz_geometry.md); "
        "Cp(alpha) mit_deniz_cp_alpha.csv",
        "model": "D0 frozen VanedDiffuser on MIT geometry; one frozen coefficient set",
        "alpha_convention": "from radial (90 deg = pure swirl) == FlowState.alpha (from meridional)",
        "diffusers": {d: score_diffuser(d, rs, fluid) for d, rs in sorted(by_diff.items())},
    }


def _print(baseline: dict) -> None:
    print("\nMIT/DENIZ COMPONENT BASELINE  --  frozen D0 vs measured Cp(alpha)")
    print(f"measurand: {baseline['measurand']}")
    for d, blk in baseline["diffusers"].items():
        s = blk["summary"]
        print(
            f"\n== {d} ==  (reference inlet Mach {s['reference_mach']:.2f}; "
            f"MIT runs to {s['mit_mach_ceiling']:.2f})"
        )
        print(
            f"{'alpha':>6} {'Cp meas':>8} {'band':>6} {'Cp D0':>8} {'D0-meas':>8} "
            f"{'k':>5} {'choke@M':>8} status"
        )
        for r in blk["rows"]:
            cm = f"{r['cp_model']:8.3f}" if r["cp_model"] is not None else f"{'--':>8}"
            dl = f"{-r['delta']:+8.3f}" if r["delta"] is not None else f"{'':>8}"
            kk = f"{r['k']:5.2f}" if r["k"] is not None else f"{'':>5}"
            ch = (
                f"{r['choke_onset_mach']:8.2f}"
                if r["choke_onset_mach"] is not None
                else f"{'--':>8}"
            )
            print(
                f"{r['alpha_deg']:6.1f} {r['cp_meas']:8.3f} {r['cp_band']:6.3f} {cm} {dl} "
                f"{kk} {ch}  {r['status']}"
            )
        print(
            f"   n_scored={s['n_scored']}/{s['n_curve_rows']}  "
            f"mean signed residual (meas-model)={(s['mean_signed_residual'] or 0):+.3f}  "
            f"RMS={s['rms_residual']:.3f}  within band={s['n_within_band']}  "
            f"D0 first chokes @ M_in={s['choke_onset_min_mach']}"
        )
        for st in blk["stall"]:
            print(
                f"   MIT alpha_crit = {st['alpha_crit_meas_deg']:.1f} +- {st['band_deg']:.1f} deg "
                f"({st['source_fig']})"
            )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", type=Path, default=DEFAULT_JSON, help="output JSON path")
    ap.add_argument("--csv", type=Path, default=CSV_PATH)
    args = ap.parse_args(argv)
    baseline = build_baseline(args.csv)
    _print(baseline)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(baseline, indent=1), encoding="utf-8")
    print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
