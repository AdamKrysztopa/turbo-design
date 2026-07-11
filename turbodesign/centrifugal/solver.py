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


class Choked(Exception):
    """Raised when a requested mass flow exceeds what a station can pass at Mm=1.

    Choke is on the MERIDIONAL Mach number (``CLAUDE.md`` rule 5) -- never the
    absolute Mach, which routinely exceeds 1 at a centrifugal impeller exit without
    choking. Slice 10 needs choke detection anyway; this comes free from bounding the
    continuity solve on ``[eps, V_star]`` (see ``_solve_for_meridional_velocity``).
    """

    def __init__(self, station: str, mdot: float, mdot_choke: float) -> None:
        self.station = station
        self.mdot = mdot
        self.mdot_choke = mdot_choke
        super().__init__(
            f"{station} is choked: requested mdot={mdot:.4f} kg/s exceeds the "
            f"sonic (Mm=1) mass flow {mdot_choke:.4f} kg/s"
        )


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


def _sonic_root(C0: float, C1: float, C2: float, fluid: Air) -> float:
    """Positive root of ``Cm**2 = gamma*R*(C0 + C1*Cm - C2*Cm**2)`` -- the meridional
    velocity where the MERIDIONAL Mach number equals 1, for a local static temperature
    ``T(Cm) = C0 + C1*Cm - C2*Cm**2``.

    This generalises :func:`_sonic_meridional_velocity` to a T(Cm) that has a LINEAR
    term as well as the quadratic one. That linear term is exactly zero in slice 1 (no
    slip: ``Vt2 = U2 + Cm2*tan(beta2b)``, and the linear-in-Cm2 pieces cancel -- see
    that function's docstring), which is why slice 1 never needed this. Slip breaks
    the cancellation: ``Vt2 = sigma*U2 + Cm2*tan(beta2b)`` with ``sigma < 1`` decouples
    the constant offset from ``U2``, so ``T2(Cm2)`` picks up a genuine linear term (see
    the derivation in ``Stage.solve``'s impeller-exit block). Substituting
    ``Cm**2 = gamma*R*T(Cm)`` gives a quadratic in ``Cm``, solved directly below --
    still closed-form, no iteration.

    Reduces exactly to ``_sonic_meridional_velocity(T0_eff, k, fluid)`` when ``C1 = 0``
    (verified: with ``a = 1 + gamma*R*C2``, ``b = 0``, the positive root is
    ``sqrt(gamma*R*C0/a)``, which is ``_sonic_meridional_velocity``'s formula with
    ``T0_eff = C0`` and ``(gamma-1)*k/2 = gamma*R*C2``).
    """
    gR = fluid.gamma * fluid.R
    a = 1.0 + gR * C2
    b = -gR * C1
    c = -gR * C0
    disc = b * b - 4.0 * a * c
    return (-b + math.sqrt(disc)) / (2.0 * a)


def _sonic_meridional_velocity(T0_eff: float, k: float, fluid: Air) -> float:
    """The meridional velocity ``V_star`` where the MERIDIONAL Mach number equals 1.

    Valid at any station whose local static temperature can be written
    ``T(Vm) = T0_eff - k*Vm**2/(2*cp)``: ``k = 1`` at an inlet with no swirl (the
    absolute velocity is purely meridional, so this is exactly ``T1 = T01 -
    Cx1**2/(2*cp)``); ``k = 1 + tan(beta2b)**2`` at the impeller exit, because
    ``Vt2 = U2 + Cm2*tan(beta2b)`` couples the swirl -- and hence T02 and the
    ``Vt2**2`` term -- back to Cm2, and the linear-in-Cm2 terms cancel exactly,
    leaving ``T2(Cm2) = T01 + U2**2/(2*cp) - (1+tan(beta2b)**2)*Cm2**2/(2*cp)``, the
    same shape with ``T0_eff = T01 + U2**2/(2*cp)``.

    Substituting into ``Vm**2 = gamma*R*T(Vm)`` and solving for ``Vm`` (using
    ``gamma*R = cp*(gamma-1)``) gives the closed form below -- no iteration needed.
    """
    R = fluid.R
    gamma = fluid.gamma
    return math.sqrt(gamma * R * T0_eff / (1.0 + (gamma - 1.0) * k / 2.0))


def _solve_for_meridional_velocity(
    residual, V_star: float, station: str, mdot: float, eps: float = 1e-6
):
    """Solve ``residual(Vm) = 0`` for Vm on ``(0, V_star]`` -- the subsonic branch only.

    ``V_star`` is the sonic (Mm=1) meridional velocity (see
    ``_sonic_meridional_velocity``). The mass-flux residual is monotone increasing on
    this interval, so it brackets a root IFF ``mdot <= mdot_choke`` -- no outward grid
    walk, no risk of stepping over both the subsonic and supersonic roots into
    negative-temperature territory (CLAUDE.md rule 5: bound on the MERIDIONAL Mach,
    never on ``|V|`` -- at the impeller exit M2 can be ~1.08 while Mm2 is ~0.22, so
    bounding on |V| would reject perfectly valid, unchoked operating points).

    If ``residual(V_star) < 0``, the station cannot pass the requested mass flow even
    at Mm=1: raise :class:`Choked` by name instead of walking on into ``T < 0``, where
    ``(negative)**n`` for non-integer ``n`` returns a complex number.
    """
    f_lo = residual(eps)
    f_hi = residual(V_star)
    if f_hi < 0.0:
        raise Choked(station, mdot, mdot_choke=f_hi + mdot)
    if f_lo >= 0.0:
        # mdot ~ 0 (or negative): no physical operating point on this branch either.
        raise Choked(station, mdot, mdot_choke=f_lo + mdot)
    return brentq(residual, eps, V_star, xtol=1e-10)


@dataclass(frozen=True)
class Stage:
    """A centrifugal compressor stage: geometry + components + fluid.

    ``slip`` accepts any ``turbodesign.centrifugal.slip.SlipModel`` (``None`` means
    perfect blade guidance, slice 1's assumption). ``losses`` is accepted and must
    still be ``None`` -- that seam lands in slice 4
    (``turbodesign.centrifugal.losses.LossModel``) without changing this API.
    ``diffuser`` is likewise accepted but must be ``None`` here: silently ignoring a
    configured diffuser would return the impeller-only PR with no error and no
    warning, exactly the ``LossType.Enthalpy`` failure mode (a configured component
    that contributes nothing -- ``CLAUDE.md``'s "single most important thing to know"
    table). ``op.PR`` is the impeller-only pressure ratio until slice 3 fills this in.
    """

    path: MeridionalPath
    impeller: Impeller
    diffuser: Optional[object] = None
    slip: Optional[object] = None
    losses: Optional[object] = None
    fluid: Air = Air()

    def solve(self, mdot: float, rpm: float, inlet: InletState) -> OperatingPoint:
        if self.diffuser is not None:
            raise NotImplementedError("diffusers are not yet implemented (slice 3)")
        if self.losses is not None:
            raise NotImplementedError("loss models are not yet implemented (slice 4)")

        fluid = self.fluid
        cp, R = fluid.cp, fluid.R
        # Isentropic exponent as cp/R, not gamma/(gamma-1). These are equal exactly:
        # state.Air derives gamma from (cp, R) precisely so cp/R == gamma/(gamma-1) to
        # machine precision (see Air's docstring). Written as cp/R here only because
        # that is the form the entropy relation below needs directly -- not because it
        # differs from gamma/(gamma-1). Do not reintroduce an independently-supplied
        # gamma; that is exactly what breaks the identity (Air's docstring works the
        # cp=1005/gamma=1.4/R=287 example that manufactured ds=+0.185 J/(kg K) across a
        # lossless impeller).
        n = cp / R
        omega = rpm * math.pi / 30.0
        T01, P01 = inlet.T0, inlet.P0

        # ---- impeller inlet (the inducer eye; see geometry.MeridionalPath.inducer_eye)
        le_geom = (
            self.path.station_at_x(self.impeller.x_le)
            if self.impeller.x_le is not None
            else self.path.inducer_eye()
        )
        r1h, r1s = le_geom.r_hub, le_geom.r_shroud
        A1 = le_geom.area  # blockage=0.0 by default: no boundary-layer assumption at inlet
        # Streamline-consistent: the whole relative-frame closure is evaluated on ONE
        # streamline, the RMS radius (area-representative for an annulus).
        r1_rms = math.sqrt(0.5 * (r1h**2 + r1s**2))
        U1 = omega * r1_rms

        def le_residual(Cx: float) -> float:
            T1 = T01 - Cx**2 / (2.0 * cp)
            if T1 <= 0.0:
                return -mdot  # guard: never let a negative T reach T1**n (complex result)
            P1 = P01 * (T1 / T01) ** n
            rho1 = P1 / (R * T1)
            return rho1 * Cx * A1 - mdot

        V_star1 = _sonic_meridional_velocity(T0_eff=T01, k=1.0, fluid=fluid)
        Cx1 = _solve_for_meridional_velocity(le_residual, V_star1, "impeller inlet", mdot)
        T1 = T01 - Cx1**2 / (2.0 * cp)
        P1 = P01 * (T1 / T01) ** n
        assert Cx1 < fluid.speed_of_sound(T1), (
            "impeller inlet root is not on the subsonic branch (Mm >= 1) -- the "
            "[eps, V_star] bound should make this unreachable; something upstream "
            "moved the bracket"
        )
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
        Z_eff = self.impeller.Z_eff

        def _vt2(Cm2: float) -> float:
            """Vt2 = sigma*U2 + Cm2*tan(beta2b) (CLAUDE.md rule 7): a velocity
            deficit, never an additive angle. ``sigma = 1`` (perfect blade guidance)
            when no slip model is configured -- slice 1's assumption, preserved
            exactly as the ``self.slip is None`` branch.
            """
            if self.slip is None:
                return U2 + Cm2 * tan_b2b
            sigma = self.slip.sigma(
                beta2b_deg=self.impeller.backsweep_deg,
                Z=Z_eff,
                Cm2_over_U2=Cm2 / U2,
                omega=omega,
            )
            return sigma * U2 + Cm2 * tan_b2b

        def te_residual(Cm2: float) -> float:
            Vt2 = _vt2(Cm2)
            w = U2 * Vt2  # Euler work, no inlet swirl
            T02 = T01 + w / cp
            W2 = math.hypot(Cm2, Vt2 - U2)
            T2 = T02 - (Cm2**2 + Vt2**2) / (2.0 * cp)
            if T2 <= 0.0:
                return -mdot  # guard: never let a negative T reach T2**n (complex result)
            T0R2 = T2 + W2**2 / (2.0 * cp)
            # THE fix: never P0R2_is = P0R1 (valid only if U1 == U2).
            P0R2_is = P0R1 * (T0R2 / T0R1) ** n
            P2 = P0R2_is * (T2 / T0R2) ** n  # no losses in slice 1/2
            rho2 = P2 / (R * T2)
            return rho2 * Cm2 * A2 - mdot

        if self.slip is None:
            # T2(Cm2) = T0_eff - (1+tan(beta2b)**2)*Cm2**2/(2cp): see
            # _sonic_meridional_velocity's docstring for the derivation of T0_eff and k.
            T0_eff2 = T01 + U2**2 / (2.0 * cp)
            V_star2 = _sonic_meridional_velocity(T0_eff2, 1.0 + tan_b2b**2, fluid)
        else:
            # Slip decouples the tangential-velocity offset from U2 (sigma < 1), so the
            # linear-in-Cm2 terms that cancelled exactly above no longer do: T2(Cm2)
            # becomes a genuine quadratic C0 + C1*Cm2 - C2*Cm2**2 (see _sonic_root's
            # docstring for the derivation). sigma is evaluated once here at a
            # reference operating point purely to get a search BRACKET -- exact for
            # the geometry-only models (Wiesner/Stanitz/Busemann, whose sigma does not
            # depend on Cm2_over_U2 at all) and an adequate approximation for Qiu's
            # flow-dependent sigma, because te_residual/_vt2 re-evaluate sigma at the
            # true trial Cm2 on every call -- the bracket only needs to contain the
            # root, not equal it.
            sigma_ref = self.slip.sigma(
                beta2b_deg=self.impeller.backsweep_deg, Z=Z_eff, Cm2_over_U2=None, omega=omega
            )
            a = sigma_ref * U2
            C0 = T01 + U2 * a / cp - a**2 / (2.0 * cp)
            C1 = tan_b2b * (U2 - a) / cp
            C2 = (1.0 + tan_b2b**2) / (2.0 * cp)
            V_star2 = _sonic_root(C0, C1, C2, fluid)
        Cm2 = _solve_for_meridional_velocity(te_residual, V_star2, "impeller exit", mdot)
        Vt2 = _vt2(Cm2)
        w = U2 * Vt2
        T02 = T01 + w / cp
        W2 = math.hypot(Cm2, Vt2 - U2)
        T2 = T02 - (Cm2**2 + Vt2**2) / (2.0 * cp)
        assert Cm2 < fluid.speed_of_sound(T2), (
            "impeller exit root is not on the subsonic branch (Mm >= 1) -- the "
            "[eps, V_star] bound should make this unreachable; something upstream "
            "moved the bracket"
        )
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
