"""W3a A2.2 -- the vaned diffuser's MEASURED static-pressure recovery profile.

    uv run python my_scripts/diffuser_cp.py --speed 0.70

Plan: ``docs/new-nasa-data/plans/_executed/27-w3a-diffuser-and-choke.md``, Task A2.2.
Guard: ``tests/validation/test_diffuser_cp.py``.

WHAT THIS IS. `inputs/12-station-map.md` ranks the ~96-tap vaned-diffuser static array as
the #3 "available -- not wired" channel: *"localises WHERE in the diffuser the O1 residual
originates."* This driver wires it. It is **the direct test of the diffuser losses**, and
it is the instrument the whole W3a wave was built around.

    🛑 WIRING A MEASUREMENT ADDS NO COEFFICIENT, SO IT CANNOT BE TUNED.
    That is why instruments come first (plan, box above §0.1). No coefficient is created,
    changed or fitted here; `turbodesign/` is untouched.

    🛑 THE DRIVER RECORDS. IT DOES NOT DECIDE (plan [2a]). No threshold, no acceptance
    band, no pass/fail. Scoring the modelled profile against the measured one is **Task
    A3**, and A3 is gated on a pre-registration that is **NOT SIGNED**.

THE MEASURAND.

    Cp = (P_tap − P3) / (P03 − P3)

Both the reference and the normalising dynamic head are the **diffuser inlet's own**, so
the stage's front-end offset divides out and this is a *diffuser* measurement rather than
a stage one. The model's Cp is formed the same way from the model's own station-3 state.
That is what makes the comparison a component comparison.

⚠️ **WHAT THIS CANNOT DO — carry it into every finding that uses this driver (plan [2d]).**

- **Station 3 is PRESSURE-ONLY.** `T03` is derived; there is no station-3 temperature tap.
  **This is a P₀-destruction / static-recovery measurement, NOT an energy balance.**
- **The model is MEANLINE — one averaged state per plane.** The dense array validates
  **endpoints**. The circumferential spread between taps at the same radius is
  **distortion the meanline cannot reproduce by construction**, NOT model error. It is
  reported here as a band, and `test_scatter_is_reported_as_a_band` keeps it that way.
- **The tap array is a PROFILE; the model is TWO POINTS.** The driver therefore exposes
  exactly the two planes the model really has and interpolates nothing.
- **`UFLAG` is the campaign label, never a settling flag** (CLAUDE.md rule 7b). The vaned
  map is two campaigns 18 months apart and `speedline_anatomy` measured a **4.94 %**
  cross-campaign spread in measured TPR70 at the top of this very speedline. Rows are
  campaign-labelled so any comparison can be segmented.

CHANNEL DISCOVERY. The tap list is built by reading the archive's own `*_metaData.csv`
dictionary and selecting on its `DESCRIPTION` field — **never a hard-coded list of channel
names** (plan, Task A2 preamble). The metadata also supplies each tap's `R`, `THETA`, `Z`
and `SPAN`, which is what lets the taps be placed in the passage at all.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
import warnings
from dataclasses import asdict, dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import hecc_campaign as hc  # noqa: E402
import speedline_anatomy as sa  # noqa: E402
from hecc_cases import PSI_TO_PA  # noqa: E402
from hecc_stage import BACKSWEEP, build  # noqa: E402

from turbodesign.centrifugal.diffusion import VanedDiffuser  # noqa: E402

ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"

WALL_HUB = "hub"
WALL_SHROUD = "shroud"
FAMILY_VANED = sa.FAMILY_VANED
FAMILY_VANELESS = sa.FAMILY_VANELESS

# The archive's own DESCRIPTION strings for the two tap walls. These are DICTIONARY KEYS,
# not a channel list: the channel NAMES are discovered by matching on them.
_DESC = {
    "Diffuser shroud static pressure": WALL_SHROUD,
    "Diffuser hub static pressure": WALL_HUB,
}

IN_TO_M = 0.0254

# Vane LE / TE radii, taken from the STAGE OBJECT rather than restated here, so they cannot
# drift away from the geometry the solver actually runs.
_VD = next(c for c in build(BACKSWEEP).components if isinstance(c, VanedDiffuser))
R3_M = _VD.r3
R4_M = _VD.r4


# ------------------------------------------------------------------------- the record


@dataclass(frozen=True)
class TapSpec:
    """One static-pressure tap, as the archive's own dictionary describes it."""

    cn: str
    description: str
    wall: str
    r_m: float
    theta_deg: float
    z_m: float
    span_pct: float


@dataclass(frozen=True)
class TapCp:
    cn: str
    wall: str
    r_m: float
    p_pa: float
    cp_measured: float


@dataclass(frozen=True)
class RadialBand:
    """Taps grouped by radius. ``cp_spread`` is the CIRCUMFERENTIAL + hub/shroud spread at
    one radius: a DISTORTION measurement, never a model error (plan [2d])."""

    r_m: float
    n_taps: int
    cp_median: float
    cp_min: float
    cp_max: float
    cp_spread: float


@dataclass(frozen=True)
class ModelCp:
    """The model has exactly TWO planes across this passage. Nothing is interpolated."""

    plane: str
    r_m: float
    cp_model: float


@dataclass(frozen=True)
class RowCp:
    rdg: str
    campaign: str
    dflag: str
    family: str
    nc_pct: float
    mdot_c_kg_s: float
    phi: float
    status: str
    p3_pa: float
    p03_pa: float
    dyn_head_pa: float
    mach3_measured: float
    taps: tuple = ()
    radial_bands: tuple = ()
    model: tuple = ()


# --------------------------------------------------------------------- tap discovery


def _metadata_path(config: str) -> Path:
    """The `*_metaData.csv` sitting beside the config's own data file."""
    decoder = hc._decoder()
    for row in sa.raw_rows_for(0.70, config) or []:
        pass
    # Locate by walking the archive for the data file this config decodes, then take the
    # metaData in the same directory -- so the dictionary always matches the data.
    for path in ARCHIVE.rglob("*_metaData.csv"):
        for data in path.parent.glob("*Data*.csv"):
            try:
                if decoder.config_of(data.name).key == config:
                    return path
            except Exception:  # noqa: BLE001 -- an undecoded neighbour is not our business
                continue
    raise FileNotFoundError(f"no metaData dictionary found for config {config!r}")


def tap_specs(config: str = "vaned") -> list:
    """Every diffuser static tap, READ FROM THE ARCHIVE'S OWN DICTIONARY.

    Selection is on the metadata's ``DESCRIPTION`` field. There is deliberately no list of
    channel names in this file: a hard-coded list goes stale against the archive silently
    and cannot be audited (plan, Task A2 preamble).
    """
    out = []
    with open(_metadata_path(config), newline="") as fh:
        for r in csv.DictReader(fh):
            wall = _DESC.get(r["DESCRIPTION"])
            if wall is None or not r["R"]:
                continue
            out.append(
                TapSpec(
                    cn=r["CN"],
                    description=r["DESCRIPTION"],
                    wall=wall,
                    r_m=float(r["R"]) * IN_TO_M,
                    theta_deg=float(r["THETA"]) if r["THETA"] else float("nan"),
                    z_m=float(r["Z"]) * IN_TO_M if r["Z"] else float("nan"),
                    span_pct=float(r["SPAN"]) if r["SPAN"] else float("nan"),
                )
            )
    out.sort(key=lambda t: (t.r_m, t.wall, t.cn))
    return out


# ------------------------------------------------------------------------ the profile


def _bands(taps: list, n_bins: int = 24) -> tuple:
    """Group taps into radial bins and report the SPREAD at each radius as a band."""
    if not taps:
        return ()
    lo, hi = min(t.r_m for t in taps), max(t.r_m for t in taps)
    width = (hi - lo) / n_bins if hi > lo else 1.0
    buckets: dict = {}
    for t in taps:
        k = min(int((t.r_m - lo) / width), n_bins - 1)
        buckets.setdefault(k, []).append(t)
    out = []
    for k in sorted(buckets):
        grp = buckets[k]
        cps = [t.cp_measured for t in grp]
        out.append(
            RadialBand(
                r_m=sum(t.r_m for t in grp) / len(grp),
                n_taps=len(grp),
                cp_median=statistics.median(cps),
                cp_min=min(cps),
                cp_max=max(cps),
                cp_spread=max(cps) - min(cps),
            )
        )
    return tuple(out)


def cp_profile(speed_frac: float, config: str = "vaned") -> list:
    """Measured Cp profile + the model's two endpoint Cp values, per settled row."""
    specs = tap_specs(config)
    raw = sa.raw_rows_for(speed_frac, config)
    if not raw:
        return []
    decoder = hc._decoder()
    cfg = decoder.config_of(raw[0]["source_file"])
    mdot_max = max(float(r["MDOTC"]) for r in raw)

    rows = []
    for row in raw:
        p3 = float(row["P3"]) * PSI_TO_PA
        p03 = float(row["P03"]) * PSI_TO_PA
        dyn = p03 - p3

        taps = []
        for s in specs:
            v = row.get(s.cn)
            if v in (None, ""):
                continue
            p = float(v) * PSI_TO_PA
            taps.append(TapCp(cn=s.cn, wall=s.wall, r_m=s.r_m, p_pa=p, cp_measured=(p - p3) / dyn))

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rec = hc.solve_case(row)
        model = ()
        m = rec["model"]
        if m and len(m.get("stage_states") or []) >= 2:
            le, te = m["stage_states"][0], m["stage_states"][1]
            dyn_m = le["P0"] - le["P"]
            model = (
                ModelCp("diffuser_LE", R3_M, 0.0),
                ModelCp("diffuser_TE", R4_M, (te["P"] - le["P"]) / dyn_m),
            )

        rows.append(
            RowCp(
                rdg=row["RDG"],
                campaign=row["UFLAG"],
                dflag=row["DFLAG"],
                family=sa._FAMILY_OF[cfg.diffuser],
                nc_pct=float(row["NC"]),
                mdot_c_kg_s=rec["mdot_kg_s"],
                phi=float(row["MDOTC"]) / mdot_max,
                status=rec["status"],
                p3_pa=p3,
                p03_pa=p03,
                dyn_head_pa=dyn,
                mach3_measured=float(row["M3"]) if row.get("M3") else float("nan"),
                taps=tuple(taps),
                radial_bands=_bands(taps),
                model=model,
            )
        )
    return rows


# ---------------------------------------------------------------------------- the CLI


def _print(rows: list) -> None:
    if not rows:
        print("no settled rows")
        return
    specs = tap_specs("vaned")
    print(
        f"\nfamily: {rows[0].family}   rows: {len(rows)}   taps: {len(specs)} "
        f"({sum(s.wall == WALL_SHROUD for s in specs)} shroud / "
        f"{sum(s.wall == WALL_HUB for s in specs)} hub)"
    )
    print(
        f"vane LE r3 = {R3_M:.4f} m, TE r4 = {R4_M:.4f} m   "
        f"tap radii {min(s.r_m for s in specs):.4f} .. {max(s.r_m for s in specs):.4f} m"
    )
    print(
        "campaigns: "
        f"{ {c: sum(1 for r in rows if r.campaign == c) for c in sorted({r.campaign for r in rows})} }"
    )

    print("\n-- A. MEASURED Cp profile vs radius (median over taps at that radius) " + "-" * 5)
    print("   the [min,max] spread at each radius is CIRCUMFERENTIAL + hub/shroud")
    print("   DISTORTION, which a meanline cannot reproduce by construction. NOT error.")
    r_lo, r_hi = rows[0], rows[-1]
    for lbl, r in (("LOWEST flow", r_lo), ("HIGHEST flow", r_hi)):
        print(
            f"\n   {lbl}: RDG {r.rdg}, UFLAG {r.campaign}, phi={r.phi:.3f}, "
            f"mdot_c={r.mdot_c_kg_s:.4f} kg/s, measured M3={r.mach3_measured:.4f}"
        )
        print(f"   {'r [m]':>8} {'n':>3} {'Cp med':>8} {'Cp min':>8} {'Cp max':>8} {'spread':>8}")
        for b in r.radial_bands:
            print(
                f"   {b.r_m:8.4f} {b.n_taps:3d} {b.cp_median:8.4f} {b.cp_min:8.4f} "
                f"{b.cp_max:8.4f} {b.cp_spread:8.4f}"
            )

    print("\n-- B. diffuser-EXIT Cp: measured (taps nearest r4) vs MODEL " + "-" * 14)
    print("   The model has TWO planes across this passage and nothing between them.")
    print(
        f"{'RDG':>6} {'UFLAG':>5} {'phi':>6} {'M3 meas':>8} {'Cp meas TE':>11} "
        f"{'spread':>8} {'Cp model TE':>12} {'meas-model':>11}"
    )
    for r in rows:
        te = [t for t in r.taps if t.r_m >= R4_M * 0.98]
        if not te or not r.model:
            continue
        cps = [t.cp_measured for t in te]
        cm = statistics.median(cps)
        mod = r.model[1].cp_model
        print(
            f"{r.rdg:>6} {r.campaign:>5} {r.phi:6.3f} {r.mach3_measured:8.4f} "
            f"{cm:11.4f} {max(cps) - min(cps):8.4f} {mod:12.4f} {cm - mod:11.4f}"
        )

    print("\n  Scoring this comparison is TASK A3, and the pre-registration is NOT SIGNED.")
    print("  This driver records. It contains no threshold and no verdict (plan [2a]).")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--speed", type=float, default=0.70)
    ap.add_argument("--config", default="vaned")
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()
    rows = cp_profile(args.speed, args.config)
    _print(rows)
    if args.json:
        args.json.write_text(json.dumps([asdict(r) for r in rows], indent=1))
        print(f"\nwrote {args.json}")


if __name__ == "__main__":
    main()
