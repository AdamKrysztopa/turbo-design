"""Geometry sensitivity gate -- THE BLOCKING GATE this project's headline result must survive.

    uv run python my_scripts/geometry_sensitivity.py

WHY THIS FILE EXISTS -- the gate it replaces was VACUOUS
----------------------------------------------------------------------------------------
``eckardt_stage.py --sensitivity`` and ``cc3_stage.py --sensitivity`` perturb the
FLOWPATH RECONSTRUCTION's free parameters (superellipse ``shape``, ``lz_refers_to``,
and for CC3 ``Lz`` itself) and report a spread of EXACTLY 0.000 percentage points.
That is not a pass -- it is a bug signature (``docs/PHYSICS-RULES.md``: "when a model
is insensitive to a first-order physical input, that is a bug signature"). It is exactly
zero because ``turbodesign.centrifugal.solver.Stage.solve`` never reads the reconstructed
CURVE's shape for anything the model's PR depends on: it reads exactly three things from
``self.path`` --

    self.path.station_at_x(x_le) / self.path.inducer_eye()   -- ONCE, the impeller LE
    self.path.station_at_radius(r_te)                         -- ONCE, the impeller TE

(verified by reading ``turbodesign/centrifugal/solver.py`` directly -- these are the
ONLY three call sites) -- plus a handful of scalar ``Impeller`` fields (``r_te``,
``tip_clearance``, ``backsweep_deg``, ``inducer_blade_angle_deg``, ``le_blade_thickness``,
``blockage``, ``l_blade_m``, ``l_main_m``, ``l_splitter_m``, ``splitter_le_r``). The
downstream diffusion components (``VanelessSpace``/``VanedDiffuser``/``ExitGuideVanes``)
take their own scalar ``r3``/``b3``/etc. directly and never touch ``self.path`` at all
(verified: no ``self.path`` reference anywhere in ``turbodesign/centrifugal/diffusion.py``).

So the model is blind to the reconstructed ARC, but it is absolutely NOT blind to the
ENDPOINT SCALARS (``r1h``, ``r1s``, ``r2``, ``b2``) or the ``Impeller`` fields above --
THOSE are exactly what it reads, and THIS is the gate that perturbs them, each one at a
time, within its own published uncertainty, and asks whether that alone could produce
the reported PR error.

THE MECHANISM (one wrapper, used for every machine)
----------------------------------------------------------------------------------------
``_EndpointOverridePath`` wraps a machine's real ``MeridionalPath`` (HECC: NASA Appendix
C measured coordinates; Eckardt/CC3: ``flowpath_builder.build_flowpath``'s scalar
reconstruction) and shifts ONLY the LE station's ``r_hub``/``r_shroud`` (feeding
``r1h``/``r1s``) or the TE station's ``b`` (feeding ``b2``) by an explicit delta -- the
arc SHAPE in between is untouched, because the model never reads it anyway (see above;
this is not a new claim, it is the SAME finding ``22-eckardt-result.md`` S4 and
``24-the-map.md`` S4 already made, applied on purpose rather than discovered by
accident). ``r2`` is perturbed differently and more directly: it is already a pure
scalar, ``Impeller.r_te`` (``U2 = omega*r_te`` reads it directly, not through the path),
so its row overrides that field via ``dataclasses.replace``.

Every other row (backsweep, inducer blade angle, tip clearance, LE thickness, blockage,
Z_eff, blade lengths) is a genuine ``Impeller`` scalar field and is perturbed the same
way: ``dataclasses.replace(base_impeller, **{field: value})``.

Nothing here duplicates a driver's configuration. Every baseline ``Stage`` is built by
calling the driver's OWN function (``hecc_stage.build``, ``eckardt_stage.build_stage``,
``cc3_stage.build_stage``) with the driver's OWN module constants; this file only ever
swaps ``path``/``impeller`` on the ALREADY-BUILT ``Stage`` (``Stage`` and ``Impeller``
are both frozen dataclasses, so ``dataclasses.replace`` is exact and safe).

TOUCHES NOTHING under ``turbodesign/``, ``data/coefficients.md``, ``tests/``, or the
three existing drivers -- imports their build functions and module constants only.
"""

from __future__ import annotations

import dataclasses
import math
import sys
import warnings
from dataclasses import dataclass, replace
from pathlib import Path
from typing import List, Optional, Tuple

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "my_scripts" / "outputs"

sys.path.insert(0, str(REPO / "my_scripts"))
import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402

import turbodesign.centrifugal.losses as losses_mod  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402

# ============================================================================ the wrapper


class _EndpointOverridePath:
    """Wraps a real ``MeridionalPath`` and additively perturbs ONLY the two endpoint
    scalars ``Stage.solve`` actually reads (see module docstring): the LE station's
    ``r_hub``/``r_shroud`` (``r1h``/``r1s``) and the TE station's ``b`` (``b2``).

    ``solver.py`` calls exactly three methods on ``self.path`` -- ``station_at_x``,
    ``inducer_eye``, ``station_at_radius`` -- always in the same two roles (LE, TE).
    That structural fact (verified by reading the source, not assumed) is what makes
    this wrapper exact rather than a guess: there is no third role to worry about
    getting wrong.

    LE: both curves share ``x`` at an axial cut by construction (``inducer_eye``'s
    argmin-hub point and ``station_at_x``'s ``x_target`` are both passed to hub AND
    shroud identically), so ``b = |r_shroud - r_hub|`` EXACTLY -- recomputed here, not
    left stale, so a perturbed ``r1h``/``r1s`` yields an internally consistent inlet
    annulus area (docs/PHYSICS-RULES.md rule 4's b-along-x formula, mirrored at an
    axial station).

    TE: ``b2`` is overridden directly on the ``Station`` returned by
    ``station_at_radius`` -- ``r2`` itself is NOT perturbed here (it is not even read
    from the path for anything but ``area``/``b``: ``U2 = omega*impeller.r_te`` reads
    the scalar directly), so an ``r2`` row overrides ``Impeller.r_te`` instead, never
    this wrapper.
    """

    def __init__(self, inner, dr1h: float = 0.0, dr1s: float = 0.0, db2: float = 0.0) -> None:
        self._inner = inner
        self._dr1h = dr1h
        self._dr1s = dr1s
        self._db2 = db2

    def _shift_le(self, st):
        if self._dr1h == 0.0 and self._dr1s == 0.0:
            return st
        r_hub = st.r_hub + self._dr1h
        r_shroud = st.r_shroud + self._dr1s
        return replace(
            st,
            r_hub=r_hub,
            r_shroud=r_shroud,
            r_mean=0.5 * (r_hub + r_shroud),
            b=abs(r_shroud - r_hub),
        )

    def inducer_eye(self):
        return self._shift_le(self._inner.inducer_eye())

    def station_at_x(self, x):
        return self._shift_le(self._inner.station_at_x(x))

    def station_at_radius(self, r):
        st = self._inner.station_at_radius(r)
        if self._db2 == 0.0:
            return st
        return replace(st, b=st.b + self._db2)

    def __getattr__(self, item):  # defensive: anything unexpected falls through untouched
        return getattr(self._inner, item)


# ============================================================================ per-row plumbing


@dataclass
class Row:
    name: str
    nominal: str
    band: str
    dpr_minus: Optional[float]
    dpr_plus: Optional[float]
    dint_minus: Optional[float] = None
    dint_plus: Optional[float] = None
    drec_minus: Optional[float] = None
    drec_plus: Optional[float] = None
    note: str = ""

    def _absmax(self, a: Optional[float], b: Optional[float]) -> float:
        vals = [abs(v) for v in (a, b) if v is not None]
        return max(vals) if vals else 0.0

    @property
    def absmax_pr(self) -> float:
        return self._absmax(self.dpr_minus, self.dpr_plus)

    @property
    def absmax_int(self) -> float:
        return self._absmax(self.dint_minus, self.dint_plus)

    @property
    def absmax_rec(self) -> float:
        return self._absmax(self.drec_minus, self.drec_plus)


@dataclass
class MachineResult:
    name: str
    rows: List[Row]
    # ⚠️ HISTORICAL. The pre-E-R3 published number (24-the-map.md). It is NOT what the
    # gate scores against -- `base[0]`, the RE-SOLVED error, is. This field survives ONLY
    # as a drift tripwire (see machine_table). Scoring a control against a transcribed
    # summary is the defect the control exists to catch.
    reported_error_pct: float
    base: Tuple[float, float, float]  # (PR err%, internal % of U2^2, recirc % of U2^2)


def _metrics_for(
    base_stage,
    mdot: float,
    rpm: float,
    inlet: InletState,
    pr_meas: float,
    impeller_overrides: Optional[dict] = None,
    dr1h: float = 0.0,
    dr1s: float = 0.0,
    db2: float = 0.0,
) -> Optional[Tuple[float, float, float]]:
    """(PR err % vs pr_meas, internal-loss % of U2^2, recirculation-loss % of U2^2), or
    None if the perturbed geometry fails to solve (choke / no subsonic root) -- reported
    as a skip, never silently dropped."""
    path = base_stage.path
    if dr1h or dr1s or db2:
        path = _EndpointOverridePath(path, dr1h=dr1h, dr1s=dr1s, db2=db2)
    impeller = base_stage.impeller
    if impeller_overrides:
        impeller = dataclasses.replace(impeller, **impeller_overrides)
    variant = dataclasses.replace(base_stage, path=path, impeller=impeller)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            op = variant.solve(mdot=mdot, rpm=rpm, inlet=inlet)
    except Exception as exc:  # choked / no subsonic solution for this perturbation
        print(
            f"      [solve failed for a perturbation of {base_stage.impeller.n_blades} "
            f"blade machine: {exc}]"
        )
        return None
    U2 = op.stations.impeller_te.U
    err_pct = 100.0 * (op.stage_PR / pr_meas - 1.0)
    internal_pct = 100.0 * op.losses.internal_total / U2**2
    recirc_pct = 100.0 * op.losses.parasitic.get("ImpellerRecirculationOh", 0.0) / U2**2
    return err_pct, internal_pct, recirc_pct


def add_row(name, nominal, band, base, minus, plus, note: str = "") -> Row:
    def d(pert, i):
        return None if pert is None else pert[i] - base[i]

    return Row(
        name=name,
        nominal=nominal,
        band=band,
        dpr_minus=d(minus, 0),
        dpr_plus=d(plus, 0),
        dint_minus=d(minus, 1),
        dint_plus=d(plus, 1),
        drec_minus=d(minus, 2),
        drec_plus=d(plus, 2),
        note=note,
    )


def _capture_camberline_length(base_stage, mdot, rpm, inlet) -> float:
    """The nominal ``L_tilde`` the UNVERIFIED Gambini & Vellini fallback closure
    (``turbodesign.centrifugal.losses._camberline_length``) actually returns for CC3 at
    its decisive point -- captured by a temporary spy around the real function during a
    real solve, not re-derived by hand (which would risk a second, independent
    transcription of an already-``# UNVERIFIED`` closure). ``_camberline_length`` is a
    pure function of the operating-point state (it needs only ``r1h``, ``r1s``, ``r2``,
    ``b2``, ``Vm1``, ``U1``/``U2``, ``backsweep_deg`` -- all fixed once mdot/rpm/inlet
    are fixed), so it returns the identical value at every call within one ``solve``;
    the last captured value is used.
    """
    orig = losses_mod._camberline_length
    captured: dict = {}

    def spy(state):
        v = orig(state)
        captured["v"] = v
        return v

    losses_mod._camberline_length = spy
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            base_stage.solve(mdot=mdot, rpm=rpm, inlet=inlet)
    finally:
        losses_mod._camberline_length = orig
    return captured["v"]


# ============================================================================ HECC


def run_hecc() -> MachineResult:
    print("\n" + "=" * 100)
    print("HECC -- design point (my_scripts/hecc_stage.py)")
    print("=" * 100)

    base_stage = hecc_stage.build(hecc_stage.BACKSWEEP)
    mdot, rpm = hecc_stage.MDOT_DESIGN, hecc_stage.RPM
    inlet = InletState(P0=hecc_stage.P01, T0=hecc_stage.T01)
    pr_meas = hecc_stage.NASA["PR_tt"]
    base = _metrics_for(base_stage, mdot, rpm, inlet, pr_meas)
    imp = base_stage.impeller
    le0 = base_stage.path.inducer_eye()
    te0 = base_stage.path.station_at_radius(imp.r_te)

    rows: List[Row] = []
    d = 0.0001  # +-0.1 mm -- NASA Appendix C is a COORDINATE TABLE, finer than the
    # mm-resolution PRINTED scalars Kovář et al./Kulkarni give for Eckardt/CC3 (task brief).

    rows.append(
        add_row(
            "r1h",
            f"{le0.r_hub * 1000:.4f} mm",
            "+-0.1 mm (NASA App. C coordinate table -- finer than a mm print)",
            base,
            _metrics_for(base_stage, mdot, rpm, inlet, pr_meas, dr1h=-d),
            _metrics_for(base_stage, mdot, rpm, inlet, pr_meas, dr1h=+d),
        )
    )
    rows.append(
        add_row(
            "r1s",
            f"{le0.r_shroud * 1000:.4f} mm",
            "+-0.1 mm (NASA App. C coordinate table)",
            base,
            _metrics_for(base_stage, mdot, rpm, inlet, pr_meas, dr1s=-d),
            _metrics_for(base_stage, mdot, rpm, inlet, pr_meas, dr1s=+d),
        )
    )
    rows.append(
        add_row(
            "r2",
            f"{imp.r_te * 1000:.4f} mm",
            "+-0.1 mm (NASA App. C coordinate table)",
            base,
            _metrics_for(
                base_stage, mdot, rpm, inlet, pr_meas, impeller_overrides={"r_te": imp.r_te - d}
            ),
            _metrics_for(
                base_stage, mdot, rpm, inlet, pr_meas, impeller_overrides={"r_te": imp.r_te + d}
            ),
        )
    )
    rows.append(
        add_row(
            "b2",
            f"{te0.b * 1000:.4f} mm",
            "+-0.1 mm (NASA App. C coordinate table)",
            base,
            _metrics_for(base_stage, mdot, rpm, inlet, pr_meas, db2=-d),
            _metrics_for(base_stage, mdot, rpm, inlet, pr_meas, db2=+d),
        )
    )

    tc = imp.tip_clearance
    rows.append(
        add_row(
            "tip_clearance",
            f"{tc * 1000:.4f} mm",
            "+-10% (HECC's measured schedule is FLAT -- the 4x LE/knee/TE schedule belongs "
            "to CC3, not HECC)",
            base,
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"tip_clearance": tc * 0.9},
            ),
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"tip_clearance": tc * 1.1},
            ),
        )
    )

    bs = hecc_stage.BACKSWEEP
    rows.append(
        add_row(
            "backsweep_deg",
            f"{bs:.2f} deg",
            "+-1.5 deg (Fig-18 raster read +-0.5 deg, plus ~1 deg span-weighting choice, "
            "coefficients.md S1)",
            base,
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"backsweep_deg": bs - 1.5},
            ),
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"backsweep_deg": bs + 1.5},
            ),
        )
    )

    ang = imp.inducer_blade_angle_deg
    rows.append(
        add_row(
            "inducer_blade_angle_deg",
            f"{ang:.2f} deg",
            "+-1 deg",
            base,
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"inducer_blade_angle_deg": ang - 1.0},
            ),
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"inducer_blade_angle_deg": ang + 1.0},
            ),
        )
    )

    t1 = imp.le_blade_thickness
    rows.append(
        add_row(
            "le_blade_thickness (t1)",
            f"{t1 * 1000:.4f} mm (adopted: inducer throat, S2b)",
            "STATION CHOICE (coefficients.md S2b): 0% chord (0.0) -> throat (adopted, "
            "0.00418982 m)",
            base,
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"le_blade_thickness": 0.0},
            ),
            None,
            note="nominal IS the upper (throat) end of the station-choice band; only the "
            "0%-chord alternative exists below it, so only '-band' is populated",
        )
    )

    bl = imp.blockage
    rows.append(
        add_row(
            "blockage",
            f"{bl:.6f}",
            "+-0.002 (S3.1a independent-read spread)",
            base,
            _metrics_for(
                base_stage, mdot, rpm, inlet, pr_meas, impeller_overrides={"blockage": bl - 0.002}
            ),
            _metrics_for(
                base_stage, mdot, rpm, inlet, pr_meas, impeller_overrides={"blockage": bl + 0.002}
            ),
        )
    )

    rows.append(
        add_row(
            "Z_eff",
            f"{imp.Z_eff:.4f} (measured l_main_m/l_splitter_m)",
            "25.4048 (measured) -> 30 (naive, knob #6, coefficients.md S5)",
            base,
            None,
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={"l_splitter_m": imp.l_main_m},
            ),
            note="+band forces l_splitter_m=l_main_m (ratio 1.0), i.e. Z_eff=n_blades+"
            "n_splitters=30.0 exactly -- the naive value knob #6 warns against",
        )
    )

    f = 0.02
    rows.append(
        add_row(
            "l_blade_m/l_main_m",
            f"{imp.l_blade_m:.6f} m / {imp.l_main_m:.6f} m",
            "+-2% (measured; l_blade_m, l_main_m, l_splitter_m scaled TOGETHER to hold "
            "Z_eff fixed while testing blade-length-scale uncertainty in isolation)",
            base,
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={
                    "l_blade_m": imp.l_blade_m * (1 - f),
                    "l_main_m": imp.l_main_m * (1 - f),
                    "l_splitter_m": imp.l_splitter_m * (1 - f),
                },
            ),
            _metrics_for(
                base_stage,
                mdot,
                rpm,
                inlet,
                pr_meas,
                impeller_overrides={
                    "l_blade_m": imp.l_blade_m * (1 + f),
                    "l_main_m": imp.l_main_m * (1 + f),
                    "l_splitter_m": imp.l_splitter_m * (1 + f),
                },
            ),
        )
    )

    return MachineResult(name="HECC", rows=rows, reported_error_pct=5.79, base=base)


# ============================================================================ Eckardt O


def run_eckardt() -> MachineResult:
    print("\n" + "=" * 100)
    print("Eckardt O -- 14 000 rpm, 5.31 kg/s (my_scripts/eckardt_stage.py)")
    print("=" * 100)

    eckardt_stage.build_and_write_path(shape=2.0, lz_refers_to="hub")  # canonical, per main()
    base_stage = eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV)
    n_rpm, mdot, pr_meas, _eta = eckardt_stage.MEASURED[eckardt_stage.DECISIVE_INDEX]
    inlet = InletState(P0=eckardt_stage.PT0, T0=eckardt_stage.TT0)
    base = _metrics_for(base_stage, mdot, n_rpm, inlet, pr_meas)
    imp = base_stage.impeller
    le0 = base_stage.path.station_at_x(imp.x_le)
    te0 = base_stage.path.station_at_radius(imp.r_te)

    rows: List[Row] = []
    d = 0.0005  # +-0.5 mm -- Kovář et al. Table 1 prints mm

    rows.append(
        add_row(
            "r1h",
            f"{le0.r_hub * 1000:.4f} mm",
            "+-0.5 mm (Kovář et al. Table 1, mm print)",
            base,
            _metrics_for(base_stage, mdot, n_rpm, inlet, pr_meas, dr1h=-d),
            _metrics_for(base_stage, mdot, n_rpm, inlet, pr_meas, dr1h=+d),
        )
    )
    rows.append(
        add_row(
            "r1s",
            f"{le0.r_shroud * 1000:.4f} mm",
            "+-0.5 mm (Kovář et al. Table 1)",
            base,
            _metrics_for(base_stage, mdot, n_rpm, inlet, pr_meas, dr1s=-d),
            _metrics_for(base_stage, mdot, n_rpm, inlet, pr_meas, dr1s=+d),
        )
    )
    rows.append(
        add_row(
            "r2",
            f"{imp.r_te * 1000:.4f} mm",
            "+-0.5 mm (Kovář et al. Table 1)",
            base,
            _metrics_for(
                base_stage, mdot, n_rpm, inlet, pr_meas, impeller_overrides={"r_te": imp.r_te - d}
            ),
            _metrics_for(
                base_stage, mdot, n_rpm, inlet, pr_meas, impeller_overrides={"r_te": imp.r_te + d}
            ),
        )
    )
    rows.append(
        add_row(
            "b2",
            f"{te0.b * 1000:.4f} mm",
            "+-0.5 mm (Kovář et al. Table 1)",
            base,
            _metrics_for(base_stage, mdot, n_rpm, inlet, pr_meas, db2=-d),
            _metrics_for(base_stage, mdot, n_rpm, inlet, pr_meas, db2=+d),
        )
    )

    tc = imp.tip_clearance
    rows.append(
        add_row(
            "tip_clearance",
            f"{tc * 1000:.4f} mm",
            "+-10%",
            base,
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"tip_clearance": tc * 0.9},
            ),
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"tip_clearance": tc * 1.1},
            ),
        )
    )

    bs = imp.backsweep_deg
    rows.append(
        add_row(
            "backsweep_deg",
            f"{bs:.2f} deg (RADIAL blades, 0 deg EXACT by design)",
            "+-1 deg (perturbed anyway -- a 'radial' blade is still a manufactured part)",
            base,
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"backsweep_deg": bs - 1.0},
            ),
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"backsweep_deg": bs + 1.0},
            ),
        )
    )

    ang = imp.inducer_blade_angle_deg
    rows.append(
        add_row(
            "inducer_blade_angle_deg",
            f"{ang:.2f} deg",
            "+-1 deg (Kovář et al. print whole degrees)",
            base,
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"inducer_blade_angle_deg": ang - 1.0},
            ),
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"inducer_blade_angle_deg": ang + 1.0},
            ),
        )
    )

    t1 = imp.le_blade_thickness
    rows.append(
        add_row(
            "le_blade_thickness (t1)",
            f"{t1 * 1000:.4f} mm",
            "+-0.2 mm",
            base,
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"le_blade_thickness": t1 - 0.0002},
            ),
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={"le_blade_thickness": t1 + 0.0002},
            ),
        )
    )

    rows.append(
        add_row(
            "blockage",
            "0.0 (no measured value for Eckardt)",
            "0.0 -> 0.0158 (HECC's value; NOT a correction -- a bound on our ignorance)",
            base,
            None,
            _metrics_for(
                base_stage, mdot, n_rpm, inlet, pr_meas, impeller_overrides={"blockage": 0.0158}
            ),
        )
    )

    rows.append(
        add_row(
            "Z_eff",
            f"{imp.Z_eff:.1f} (n_blades, no splitters)",
            "n/a -- 20 EXACT, no splitters to perturb",
            base,
            None,
            None,
            note="n_splitters=0 => Impeller.Z_eff==n_blades==20 UNCONDITIONALLY (its own "
            "n_splitters<=0 branch), independent of any blade-length input -- "
            "structural, not merely observed at this point",
        )
    )

    f = 0.02
    rows.append(
        add_row(
            "l_blade_m/l_main_m",
            f"{imp.l_blade_m:.6f} m / {imp.l_main_m:.6f} m",
            "+-2% (measured, Kovář et al. Table 1, scaled together)",
            base,
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={
                    "l_blade_m": imp.l_blade_m * (1 - f),
                    "l_main_m": imp.l_main_m * (1 - f),
                },
            ),
            _metrics_for(
                base_stage,
                mdot,
                n_rpm,
                inlet,
                pr_meas,
                impeller_overrides={
                    "l_blade_m": imp.l_blade_m * (1 + f),
                    "l_main_m": imp.l_main_m * (1 + f),
                },
            ),
        )
    )

    return MachineResult(name="Eckardt O", rows=rows, reported_error_pct=-4.57, base=base)


# ============================================================================ CC3


def run_cc3() -> MachineResult:
    print("\n" + "=" * 100)
    print("CC3 -- mdot_corr=4.563 kg/s (my_scripts/cc3_stage.py)")
    print("=" * 100)

    cc3_stage.build_and_write_path(shape=2.0, lz_refers_to="hub", lz=cc3_stage.LZ_DEVICE)
    base_stage = cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV)
    measured = cc3_stage.load_measured_pr_tt()
    mdot_corr, pr_meas, _eta_meas = min(
        measured, key=lambda r: abs(r[0] - cc3_stage.DECISIVE_MDOT_CORR)
    )
    mdot_phys = cc3_stage.corrected_to_physical_mdot(
        mdot_corr, cc3_stage.P0_INLET, cc3_stage.T0_INLET
    )
    rpm = cc3_stage.RPM
    inlet = InletState(P0=cc3_stage.P0_INLET, T0=cc3_stage.T0_INLET)
    base = _metrics_for(base_stage, mdot_phys, rpm, inlet, pr_meas)
    imp = base_stage.impeller
    le0 = base_stage.path.station_at_x(imp.x_le)
    te0 = base_stage.path.station_at_radius(imp.r_te)

    rows: List[Row] = []
    d = 0.0005  # +-0.5 mm -- Kulkarni Table 1 prints mm

    def m(**kw):
        return _metrics_for(base_stage, mdot_phys, rpm, inlet, pr_meas, **kw)

    rows.append(
        add_row(
            "r1h",
            f"{le0.r_hub * 1000:.4f} mm",
            "+-0.5 mm (Kulkarni Table 1)",
            base,
            m(dr1h=-d),
            m(dr1h=+d),
        )
    )
    rows.append(
        add_row(
            "r1s",
            f"{le0.r_shroud * 1000:.4f} mm",
            "+-0.5 mm (Kulkarni Table 1)",
            base,
            m(dr1s=-d),
            m(dr1s=+d),
        )
    )
    rows.append(
        add_row(
            "r2",
            f"{imp.r_te * 1000:.4f} mm",
            "+-0.5 mm (Kulkarni Table 1)",
            base,
            m(impeller_overrides={"r_te": imp.r_te - d}),
            m(impeller_overrides={"r_te": imp.r_te + d}),
        )
    )
    rows.append(
        add_row(
            "b2",
            f"{te0.b * 1000:.4f} mm",
            "+-0.5 mm (Kulkarni Table 1)",
            base,
            m(db2=-d),
            m(db2=+d),
        )
    )

    rows.append(
        add_row(
            "tip_clearance",
            f"{imp.tip_clearance * 1000:.4f} mm (TE, adopted)",
            "FULL PUBLISHED SCHEDULE (Kulkarni Sec. II): LE 0.1524 -> knee 0.6096 mm, a 4x "
            "range -- coefficients.md already calls a single value 'a known approximation "
            "error'",
            base,
            m(impeller_overrides={"tip_clearance": cc3_stage.TIP_CLEARANCE_LE}),
            m(impeller_overrides={"tip_clearance": cc3_stage.TIP_CLEARANCE_KNEE}),
            note="-band = LE (0.1524 mm), +band = knee (0.6096 mm); nominal is the ADOPTED "
            "TE value (0.2032 mm), Jansen's clearance loss being an exit quantity",
        )
    )

    bs = imp.backsweep_deg
    rows.append(
        add_row(
            "backsweep_deg",
            f"{bs:.1f} deg",
            "+-3 deg (Kulkarni/McKain 50 deg vs Medic ~47 deg -- UNRESOLVED disagreement, "
            "the single largest geometric uncertainty in the campaign)",
            base,
            m(impeller_overrides={"backsweep_deg": bs - 3.0}),
            m(impeller_overrides={"backsweep_deg": bs + 3.0}),
        )
    )

    ang = imp.inducer_blade_angle_deg
    rows.append(
        add_row(
            "inducer_blade_angle_deg",
            f"{ang:.1f} deg",
            "+-1.3 deg (own two-window cross-check spread, cc3_stage.py docstring)",
            base,
            m(impeller_overrides={"inducer_blade_angle_deg": ang - 1.3}),
            m(impeller_overrides={"inducer_blade_angle_deg": ang + 1.3}),
        )
    )

    rows.append(
        add_row(
            "le_blade_thickness (t1)",
            "N/A",
            "N/A -- not supplied for CC3 (no measured LE thickness in any held source)",
            base,
            None,
            None,
            note="reported as N/A per the task brief; excluded from the geometric band "
            "(no perturbation is possible without inventing a number)",
        )
    )

    rows.append(
        add_row(
            "blockage",
            "0.0 (no measured value for CC3)",
            "0.0 -> 0.0158 (HECC's value; NOT a correction -- a bound on our ignorance)",
            base,
            None,
            m(impeller_overrides={"blockage": 0.0158}),
        )
    )

    # McKain states the splitter LE begins at 30% of the main blade's own meridional
    # length (a STATED fact, cc3_stage.py's own MCKAIN_SPLITTER_LE_FRACTION_OF_MO) --
    # that is L_split/L_full = 0.70 exactly. Impeller.Z_eff's radial-extent fallback
    # (splitter_le_r given, r_le_hint None => r_le=0) needs
    # splitter_le_r = r_te*(1 - 0.70) to reproduce Z_eff = 15 + 15*0.70 = 25.5 exactly.
    z_eff_25_5_splitter_le_r = cc3_stage.R2 * (1.0 - 0.70)
    rows.append(
        add_row(
            "Z_eff",
            f"{imp.Z_eff:.1f} (naive, as-run: n_blades+n_splitters)",
            "30 (naive, AS RUN) -> 25.5 (McKain-implied, splitter LE at 30% M/M0)",
            base,
            m(impeller_overrides={"splitter_le_r": z_eff_25_5_splitter_le_r}),
            None,
            note="-band forces splitter_le_r so Z_eff=n_blades+n_splitters*0.70=25.5 "
            "exactly, from McKain's STATED (not transcribed) 30%-M/M0 fact",
        )
    )

    # l_blade_m / l_main_m are None for CC3 -> the UNVERIFIED Gambini & Vellini
    # fallback (_camberline_length) sets the length scale for skin friction, mixing
    # AND leakage. Capture what it actually returns at THIS operating point, then
    # perturb the resulting L_tilde +-30% by supplying it explicitly (forcing every
    # consumer onto the SAME perturbed value, rather than leaving leakage's own
    # None-triggered re-derivation out of sync with skin friction/mixing's).
    Lt = _capture_camberline_length(base_stage, mdot_phys, rpm, inlet)
    rows.append(
        add_row(
            "l_blade_m/l_main_m (L_tilde, UNVERIFIED Gambini fallback)",
            f"{Lt:.6f} m (fallback closure output, NOT measured)",
            "+-30% (no measured value exists at all -- reported as a bound on our "
            "ignorance, not an instrument uncertainty)",
            base,
            m(impeller_overrides={"l_blade_m": Lt * 0.7, "l_main_m": Lt * 0.7}),
            m(impeller_overrides={"l_blade_m": Lt * 1.3, "l_main_m": Lt * 1.3}),
        )
    )

    return MachineResult(name="CC3", rows=rows, reported_error_pct=20.94, base=base)


# ============================================================================ reporting


def _rss(vals: List[float]) -> float:
    return math.sqrt(sum(v * v for v in vals))


def _linear(vals: List[float]) -> float:
    return sum(vals)


def _fmt(v: Optional[float]) -> str:
    return "n/a" if v is None else f"{v:+.4f}"


def machine_table(mr: MachineResult) -> str:
    lines = []
    lines.append(
        f"{mr.name} -- nominal model PR err = {mr.base[0]:+.2f}%  "
        f"(reported/published: {mr.reported_error_pct:+.2f}%)"
    )
    lines.append(
        f"    nominal internal loss = {mr.base[1]:.2f}% of U2^2   "
        f"nominal recirculation loss = {mr.base[2]:.2f}% of U2^2"
    )
    lines.append("-" * 110)
    hdr = f"  {'input':46}{'dPR@-band [pp]':>16}{'dPR@+band [pp]':>16}{'|dPR|max [pp]':>16}"
    lines.append(hdr)
    lines.append("  " + "-" * 106)
    for r in sorted(mr.rows, key=lambda r: r.absmax_pr, reverse=True):
        lines.append(
            f"  {r.name:46}{_fmt(r.dpr_minus):>16}{_fmt(r.dpr_plus):>16}{r.absmax_pr:>16.4f}"
        )
        lines.append(f"      nominal: {r.nominal}")
        lines.append(f"      band:    {r.band}")
        if r.note:
            lines.append(f"      note:    {r.note}")
    lines.append("")

    pr_vals = [r.absmax_pr for r in mr.rows]
    rss_pr = _rss(pr_vals)
    lin_pr = _linear(pr_vals)
    lines.append(
        f"  TOTAL GEOMETRIC BAND on PR, RSS  (assumes independence, an approximation): "
        f"{rss_pr:.4f} pp"
    )
    lines.append(
        f"  TOTAL GEOMETRIC BAND on PR, LINEAR worst-case (all inputs pushed the same "
        f"way -- an upper bound): {lin_pr:.4f} pp"
    )
    lines.append("")

    # *** SCORE THE GATE AGAINST THE RE-SOLVED ERROR, NEVER AGAINST A DOCUMENT. ***
    # This used to read `mr.reported_error_pct` -- a HARDCODED transcription of
    # 24-the-map.md's published number (5.79 / -4.57 / 20.94). Those are PRE-E-R3 and
    # went stale the moment E-R3 landed, so the BLOCKING geometry gate was scoring the
    # model against a number copied out of a summary while `mr.base[0]` -- the value it
    # had just re-solved itself -- sat unused two lines above.
    #
    # "Reading a number out of our own document instead of re-running the model" is the
    # defect this project has recorded FIVE times (24-the-map.md S2b). Here it was living
    # inside a CONTROL. The verdict does not change (no sign can flip either way), but
    # every ratio it printed was wrong.
    solved_abs = abs(mr.base[0])
    ratio_rss = math.inf if rss_pr == 0.0 else solved_abs / rss_pr
    if ratio_rss > 3.0:
        v = "ROBUST -- the error is NOT geometry"
    elif ratio_rss > 1.0:
        v = "WEAKENED -- geometry is a material fraction of it"
    else:
        v = (
            "*** INVALIDATED -- THE RE-SOLVED ERROR IS WITHIN THE GEOMETRIC UNCERTAINTY "
            "AND CANNOT BE CLAIMED ***"
        )
    lines.append("  *** THE GATE ***")
    lines.append(
        f"    RE-SOLVED PR error = {mr.base[0]:+.2f}%   "
        f"RSS band = {rss_pr:.4f} pp   linear band = {lin_pr:.4f} pp   "
        f"ratio (re-solved/RSS) = {ratio_rss:.2f}x"
    )
    lines.append(f"    VERDICT: {v}")
    drift = mr.base[0] - mr.reported_error_pct
    if abs(drift) > 0.005:
        lines.append(
            f"    ⚠️  DRIFT vs the published number ({mr.reported_error_pct:+.2f}%): "
            f"{drift:+.2f} pp. The gate scores the RE-SOLVED value; the published one is "
            f"kept only as this tripwire."
        )
    lines.append("")
    return "\n".join(lines)


def headline_check(results: List[MachineResult]) -> str:
    """24-the-map.md S2 claims a MONOTONIC trend: internal loss collapses 6.48% -> 3.49%
    -> 2.48% of U2^2 (Eckardt -> HECC -> CC3) while recirculation explodes 0.49% ->
    4.85% -> 7.38% across the SAME ordering, and the PR error's sign tracks it. Could the
    geometric bands computed above alone REORDER these three machines, or flip a PR-error
    sign? Answered here with numbers, not adjectives.
    """
    lines = ["*** THE HEADLINE CHECK (docs/centrifugal/24-the-map.md S2) ***", "=" * 100, ""]

    by_name = {r.name: r for r in results}
    order = ["Eckardt O", "HECC", "CC3"]  # the doc's claimed monotonic ordering

    # HONESTY CHECK, found as a side effect of running this gate, not gone looking for:
    # 24-the-map.md S2 quotes HECC internal/recirculation as 3.49%/4.85% of U2^2. This
    # driver's NOMINAL run (frozen coefficients, unmodified) reproduces 3.05%/4.34% --
    # the STAGE PR error (+5.79%) matches the doc EXACTLY, but the internal/recirc SPLIT
    # does not. Most likely explanation: commits e10b665/7c826b4 ("R9/R10 -- Jansen
    # clearance and Aungier mixing get the true exit blade count; diffuser friction d_h
    # convention") landed AFTER 24-the-map.md's loss-budget table was written and shifted
    # the internal/parasitic split without moving stage PR enough to matter for the
    # headline number. Reported here so the numbers below are not silently compared
    # against a stale table -- they use THIS run's own nominal values throughout, never
    # the doc's hardcoded 3.49/4.85.
    doc_hecc_internal, doc_hecc_recirc = 3.49, 4.85
    hecc_now = by_name["HECC"]
    if (
        abs(hecc_now.base[1] - doc_hecc_internal) > 0.05
        or abs(hecc_now.base[2] - doc_hecc_recirc) > 0.05
    ):
        lines.append(
            "NOTE: 24-the-map.md's HECC loss-budget numbers "
            f"(internal {doc_hecc_internal:.2f}%, recirc {doc_hecc_recirc:.2f}%) are STALE "
            f"relative to the current frozen code -- this run's nominal HECC values are "
            f"internal {hecc_now.base[1]:.2f}%, recirc {hecc_now.base[2]:.2f}% (stage PR "
            "error still matches the doc exactly, +5.79%). Likely cause: commits "
            "e10b665/7c826b4 (R9/R10) landed after that table was written. Every range "
            "below uses THIS run's nominal values, not the doc's."
        )
        lines.append("")

    def band(mr: MachineResult, absmax_attr: str) -> float:
        return _rss([getattr(r, absmax_attr) for r in mr.rows])

    lines.append("Internal loss, % of U2^2 (doc claims Eckardt > HECC > CC3, monotonic):")
    int_ranges = {}
    for name in order:
        mr = by_name[name]
        b = band(mr, "absmax_int")
        lo, hi = mr.base[1] - b, mr.base[1] + b
        int_ranges[name] = (lo, mr.base[1], hi)
        lines.append(
            f"    {name:10}: nominal {mr.base[1]:6.2f}%   RSS band +-{b:5.2f} pp   "
            f"range [{lo:6.2f}, {hi:6.2f}]%"
        )
    lines.append("")
    lines.append("Recirculation loss, % of U2^2 (doc claims Eckardt < HECC < CC3, monotonic):")
    rec_ranges = {}
    for name in order:
        mr = by_name[name]
        b = band(mr, "absmax_rec")
        lo, hi = mr.base[2] - b, mr.base[2] + b
        rec_ranges[name] = (lo, mr.base[2], hi)
        lines.append(
            f"    {name:10}: nominal {mr.base[2]:6.2f}%   RSS band +-{b:5.2f} pp   "
            f"range [{lo:6.2f}, {hi:6.2f}]%"
        )
    lines.append("")

    def could_reorder(ranges: dict, order: List[str], increasing: bool) -> Tuple[bool, str]:
        seq = order if increasing else list(reversed(order))
        # seq is claimed ascending; check each adjacent pair's ranges for overlap/inversion
        msgs = []
        reorder = False
        for a, b in zip(seq, seq[1:]):
            hi_a = ranges[a][2]
            lo_b = ranges[b][0]
            if hi_a >= lo_b:
                reorder = True
                msgs.append(
                    f"{a} upper ({hi_a:.2f}%) >= {b} lower ({lo_b:.2f}%): "
                    "bands OVERLAP -- could reorder or tie"
                )
            else:
                msgs.append(
                    f"{a} upper ({hi_a:.2f}%) < {b} lower ({lo_b:.2f}%): "
                    "bands do NOT overlap -- ordering holds"
                )
        return reorder, "; ".join(msgs)

    int_reorder, int_msg = could_reorder(int_ranges, order, increasing=False)  # Eckardt>HECC>CC3
    rec_reorder, rec_msg = could_reorder(rec_ranges, order, increasing=True)  # Eckardt<HECC<CC3

    lines.append(
        f"COULD THE GEOMETRIC BANDS REORDER THE INTERNAL-LOSS TREND? "
        f"{'YES' if int_reorder else 'NO'}"
    )
    lines.append(f"    {int_msg}")
    lines.append(
        f"COULD THE GEOMETRIC BANDS REORDER THE RECIRCULATION TREND? "
        f"{'YES' if rec_reorder else 'NO'}"
    )
    lines.append(f"    {rec_msg}")
    lines.append("")

    lines.append("Could the geometric band alone FLIP the sign of any machine's PR error?")
    # Scored against the RE-SOLVED error (mr.base[0]), never the hardcoded published one.
    # See machine_table() -- this check used mr.reported_error_pct, which is pre-E-R3.
    any_flip = False
    for mr in results:
        rss_pr = _rss([r.absmax_pr for r in mr.rows])
        lo, hi = mr.base[0] - rss_pr, mr.base[0] + rss_pr
        flips = lo <= 0.0 <= hi
        any_flip = any_flip or flips
        lines.append(
            f"    {mr.name:10}: re-solved {mr.base[0]:+6.2f}%  +-{rss_pr:5.2f} pp "
            f"-> range [{lo:+6.2f}, {hi:+6.2f}]%   crosses zero: {'YES' if flips else 'no'}"
        )
    lines.append("")
    lines.append(
        f"HEADLINE VERDICT: reorder-capable = {'YES' if (int_reorder or rec_reorder) else 'NO'}; "
        f"sign-flip-capable = {'YES' if any_flip else 'NO'}."
    )
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    results = [run_hecc(), run_eckardt(), run_cc3()]

    report_parts = [
        "GEOMETRY SENSITIVITY GATE -- can published geometric uncertainty alone explain "
        "each machine's reported PR error?",
        "See my_scripts/geometry_sensitivity.py module docstring for the mechanism and "
        "why the existing --sensitivity gates (eckardt_stage.py, cc3_stage.py) are "
        "VACUOUS for this model class (they perturb the reconstructed arc, which the "
        "meanline solver never reads; this gate perturbs the endpoint scalars it DOES "
        "read).",
        "",
    ]
    for mr in results:
        print(machine_table(mr))
        report_parts.append(machine_table(mr))

    hc = headline_check(results)
    print(hc)
    report_parts.append(hc)

    text = "\n".join(report_parts) + "\n"
    out_path = OUT / "geometry_sensitivity.txt"
    out_path.write_text(text)
    print(f"\nwrote {out_path.relative_to(REPO)}")


if __name__ == "__main__":
    main()
