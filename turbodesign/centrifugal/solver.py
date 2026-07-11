"""StageSolver -- slice 1: an isentropic (no slip, no losses) impeller.

This is the tracer bullet: the smallest whole machine that proves the
rothalpy-consistent ideal relative total pressure fixes the impeller pressure-ratio
bug (``docs/centrifugal/00-root-cause-analysis.md`` defect A). No diffuser, no slip,
no loss model -- those are added in slices 2-5 through the ``slip=`` / ``losses=``
seams, which this solver already accepts (as ``None``) without changing its shape.

Station numbering follows ``docs/centrifugal/01-design.md`` S3.5: 0 inlet -> 1 impeller
LE -> 2 impeller TE. Slice 1 stops at 2 (no diffuser).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterator, Optional

from scipy.optimize import brentq

from .components import Impeller
from .geometry import MeridionalPath
from .state import Air, ThermoState, entropy, rothalpy


@dataclass(frozen=True)
class InletState:
    """Stage inlet boundary condition: absolute total pressure and temperature."""

    P0: float
    T0: float


class StationSeries:
    """The solved stage stations, both iterable and accessible by name."""

    def __init__(self, impeller_le: ThermoState, impeller_te: ThermoState) -> None:
        self.impeller_le = impeller_le
        self.impeller_te = impeller_te

    def __iter__(self) -> Iterator[ThermoState]:
        return iter((self.impeller_le, self.impeller_te))


@dataclass(frozen=True)
class OperatingPoint:
    """The solved operating point: overall performance plus every station state."""

    PR: float  # impeller total-to-total pressure ratio (P02/P01; no diffuser in slice 1)
    psi: float  # work factor, Cp*dT0 / U2**2
    stations: StationSeries


def _solve_for_velocity(residual, lo: float = 1.0, hi0: float = 40.0, growth: float = 1.6):
    """Bracket and solve ``residual(V) = 0`` for a velocity, walking outward from ``lo``.

    Continuity residuals here (mass-flow surplus/deficit vs. a guessed meridional
    velocity) are negative at V -> 0 (no flow) and positive just past the physical
    operating point, staying positive up to the choke peak before turning negative
    again as static temperature collapses. Walking outward and stopping at the first
    sign change finds that first (subsonic, physically relevant) root without ever
    reaching into the choke/negative-temperature region beyond it.
    """
    f_lo = residual(lo)
    hi = hi0
    for _ in range(80):
        f_hi = residual(hi)
        if f_lo * f_hi < 0.0:
            return brentq(residual, lo, hi, xtol=1e-10)
        lo, f_lo = hi, f_hi
        hi *= growth
    raise RuntimeError("could not bracket a continuity solution")


@dataclass(frozen=True)
class Stage:
    """A centrifugal compressor stage: geometry + components + fluid.

    ``slip`` and ``losses`` are accepted and, in slice 1, must be ``None`` -- the
    seams slices 2-5 fill in (``turbodesign.centrifugal.slip.SlipModel`` /
    ``turbodesign.centrifugal.losses.LossModel``) without changing this API.
    ``diffuser`` is likewise unused in slice 1 (``op.PR`` is the impeller-only
    pressure ratio).
    """

    path: MeridionalPath
    impeller: Impeller
    diffuser: Optional[object] = None
    slip: Optional[object] = None
    losses: Optional[object] = None
    fluid: Air = Air()

    def solve(self, mdot: float, rpm: float, inlet: InletState) -> OperatingPoint:
        if self.slip is not None:
            raise NotImplementedError("slip models are not yet implemented (slice 2)")
        if self.losses is not None:
            raise NotImplementedError("loss models are not yet implemented (slice 4)")

        fluid = self.fluid
        cp, R = fluid.cp, fluid.R
        # Isentropic exponent as cp/R, not gamma/(gamma-1): cp, R and gamma are
        # independently-published constants (CLAUDE.md / Slice 1 spec: 1005, 287, 1.4)
        # that do not exactly satisfy cp = gamma*R/(gamma-1) (1005 vs 1004.5). The
        # entropy formula below is s = cp*ln(T/Tref) - R*ln(P/Pref); the isentropic
        # relation P/Pref = (T/Tref)**n is only *exactly* consistent with it -- i.e.
        # gives ds = 0 to machine precision, not just approximately -- when n = cp/R.
        n = cp / R
        omega = rpm * math.pi / 30.0
        T01, P01 = inlet.T0, inlet.P0

        # ---- impeller inlet (the inducer eye; see geometry.MeridionalPath.inducer_eye)
        le_geom = self.path.inducer_eye()
        r1h, r1s = le_geom.r_hub, le_geom.r_shroud
        A1 = le_geom.area  # blockage=0.0 by default: no boundary-layer assumption at inlet
        # Streamline-consistent: the whole relative-frame closure is evaluated on ONE
        # streamline, the RMS radius (area-representative for an annulus).
        r1_rms = math.sqrt(0.5 * (r1h**2 + r1s**2))
        U1 = omega * r1_rms

        def le_residual(Cx: float) -> float:
            T1 = T01 - Cx**2 / (2.0 * cp)
            P1 = P01 * (T1 / T01) ** n
            rho1 = P1 / (R * T1)
            return rho1 * Cx * A1 - mdot

        Cx1 = _solve_for_velocity(le_residual)
        T1 = T01 - Cx1**2 / (2.0 * cp)
        P1 = P01 * (T1 / T01) ** n
        Vm1 = Cx1
        Vx1 = Vm1 * math.cos(le_geom.phi)
        Vr1 = Vm1 * math.sin(le_geom.phi)
        W1 = math.hypot(Vm1, U1)  # no inlet prewhirl: Vt1 = 0
        T0R1 = T1 + W1**2 / (2.0 * cp)
        P0R1 = P1 * (T0R1 / T1) ** n
        I1 = rothalpy(T1, W1, U1, fluid)
        s1 = entropy(T1, P1, T01, P01, fluid)

        le_state = ThermoState(
            P0=P01,
            T0=T01,
            P=P1,
            T=T1,
            P0R=P0R1,
            P0R_is=P0R1,
            T0R=T0R1,
            rothalpy=I1,
            U=U1,
            Vm=Vm1,
            Vx=Vx1,
            Vr=Vr1,
            Vt=0.0,
            W=W1,
            s=s1,
        )

        # ---- impeller exit
        te_geom = self.path.station_at_radius(self.impeller.r_te).with_blockage(
            self.impeller.blockage
        )
        A2 = te_geom.area
        U2 = omega * self.impeller.r_te
        tan_b2b = math.tan(math.radians(self.impeller.backsweep_deg))

        def te_residual(Cm2: float) -> float:
            Vt2 = U2 + Cm2 * tan_b2b  # no slip in slice 1: perfect blade guidance
            w = U2 * Vt2  # Euler work, no inlet swirl
            T02 = T01 + w / cp
            W2 = math.hypot(Cm2, Vt2 - U2)
            T2 = T02 - (Cm2**2 + Vt2**2) / (2.0 * cp)
            T0R2 = T2 + W2**2 / (2.0 * cp)
            # THE fix: never P0R2_is = P0R1 (valid only if U1 == U2).
            P0R2_is = P0R1 * (T0R2 / T0R1) ** n
            P2 = P0R2_is * (T2 / T0R2) ** n  # no losses in slice 1
            rho2 = P2 / (R * T2)
            return rho2 * Cm2 * A2 - mdot

        Cm2 = _solve_for_velocity(te_residual)
        Vt2 = U2 + Cm2 * tan_b2b
        w = U2 * Vt2
        T02 = T01 + w / cp
        W2 = math.hypot(Cm2, Vt2 - U2)
        T2 = T02 - (Cm2**2 + Vt2**2) / (2.0 * cp)
        T0R2 = T2 + W2**2 / (2.0 * cp)
        P0R2_is = P0R1 * (T0R2 / T0R1) ** n
        P0R2 = P0R2_is  # slice 1: no internal losses to subtract
        P2 = P0R2 * (T2 / T0R2) ** n
        P02 = P2 * (T02 / T2) ** n
        Vx2 = Cm2 * math.cos(te_geom.phi)
        Vr2 = Cm2 * math.sin(te_geom.phi)
        I2 = rothalpy(T2, W2, U2, fluid)
        s2 = entropy(T2, P2, T01, P01, fluid)

        te_state = ThermoState(
            P0=P02,
            T0=T02,
            P=P2,
            T=T2,
            P0R=P0R2,
            P0R_is=P0R2_is,
            T0R=T0R2,
            rothalpy=I2,
            U=U2,
            Vm=Cm2,
            Vx=Vx2,
            Vr=Vr2,
            Vt=Vt2,
            W=W2,
            s=s2,
        )

        PR = P02 / P01
        psi = cp * (T02 - T01) / U2**2

        return OperatingPoint(PR=PR, psi=psi, stations=StationSeries(le_state, te_state))
