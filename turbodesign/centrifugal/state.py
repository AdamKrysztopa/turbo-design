"""Thermodynamic + kinematic state -- what the flow is doing.

The rothalpy-consistent core (``docs/centrifugal/01-design.md`` S3.2, fixing defect A
of ``docs/centrifugal/00-root-cause-analysis.md``):

    I       = h + W**2/2 - U**2/2                       # conserved across the impeller
    T0R2    = (I + U2**2/2) / Cp
    P0R2_is = P0R1 * (T0R2/T0R1)**(gamma/(gamma-1))      # <-- never just P0R1

``ThermoState.P0R_is`` makes that ideal relative total pressure a first-class,
independently-inspectable field, specifically so a test can assert it is not equal to
``P0R1`` (the bug this whole slice exists to catch).

Velocity triangles are meridional-referenced throughout: ``Vx = Vm*cos(phi)``,
``Vr = Vm*sin(phi)``, so ``Vm**2 == Vx**2 + Vr**2`` by construction (never
``Vr = W*sin(phi)`` -- defect E).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Air:
    """Constant-property ideal gas.

    TWO independent constants, never three. ``cp`` and ``R`` are primary; ``gamma`` is
    DERIVED. Do not "restore" gamma as an input field.

    An ideal gas is fixed by any two of (cp, cv, gamma, R), bound by

        cp = gamma*R/(gamma-1)      <=>      gamma = cp/(cp - R)

    Supplying all three OVER-DETERMINES the gas. If they do not satisfy that identity,
    the model silently **manufactures entropy from nothing**: an analytically isentropic,
    loss-free impeller closure reports

        ds = ln(T2/T1) * (cp - gamma*R/(gamma-1))

    The Slice 1 spec asked for cp=1005, gamma=1.4, R=287 -- which are inconsistent
    (1.4*287/0.4 = 1004.5, not 1005) and produced ds = +0.185 J/(kg K) across a LOSSLESS
    impeller. ``test_entropy_does_not_decrease`` caught it; nothing else did.

    Deriving gamma from (cp, R) fixes it at the source and keeps the two identities that
    matter algebraically exact:

        cp/R == gamma/(gamma-1)     (the isentropic P-T exponent)
        a    == sqrt(gamma*R*T)     (speed of sound -- needed for the Slice 10 choke
                                     criterion, which is on the MERIDIONAL Mach number)

    True gamma for cp=1005, R=287 is 1.39972, not 1.4. The difference is negligible in
    magnitude (~0.02% on the speed of sound) but the *inconsistency* is not: it is the
    difference between a model that enforces its thermodynamic identities and one that
    merely hopes they hold.

    The seam stays narrow so a Cantera-backed, T-dependent-cp gas can replace this later
    -- any such replacement MUST preserve the identities above.
    """

    cp: float = 1005.0
    R: float = 287.0
    # Dynamic viscosity, Pa*s. ISA standard-atmosphere value for air at 288.15 K
    # (ISO 2533:1975 / Sutherland's law reference point -- e.g. White, "Viscous Fluid
    # Flow", Table 1.3). Held CONSTANT, consistent with this class's existing
    # constant-cp/constant-R simplification. Needed from slice 3/4 onward for the
    # Reynolds numbers in the Jansen skin-friction and Daily & Nece disc-friction
    # correlations (turbodesign.centrifugal.losses); slices 1/2 never reference it.
    mu: float = 1.81e-5

    @property
    def gamma(self) -> float:
        """gamma = cp/cv = cp/(cp - R). DERIVED -- never an independent input."""
        return self.cp / (self.cp - self.R)

    @property
    def cv(self) -> float:
        return self.cp - self.R

    def speed_of_sound(self, T: float) -> float:
        """a = sqrt(gamma*R*T)."""
        return math.sqrt(self.gamma * self.R * T)


@dataclass(frozen=True)
class ThermoState:
    """The thermodynamic + kinematic state of the flow at one station.

    Frame discipline (``CLAUDE.md`` rule 2): ``P0``/``T0`` are absolute-frame totals;
    ``P0R``/``T0R`` are relative-frame totals; ``P0R_is`` is the *ideal* (rothalpy-
    consistent, possibly loss-free) relative total pressure -- distinct from ``P0R``
    the moment a loss model subtracts something from it (slice 2+).
    """

    P0: float  # absolute total pressure, Pa
    T0: float  # absolute total temperature, K
    P: float  # static pressure, Pa
    T: float  # static temperature, K
    P0R: float  # actual relative total pressure, Pa
    P0R_is: float  # ideal (rothalpy-consistent) relative total pressure, Pa
    T0R: float  # relative total temperature, K
    rothalpy: float  # I = h + W**2/2 - U**2/2, J/kg
    U: float  # blade speed, m/s
    Vm: float  # meridional velocity, m/s
    Vx: float  # axial component of Vm, m/s
    Vr: float  # radial component of Vm, m/s
    Vt: float  # absolute tangential velocity, m/s
    W: float  # relative velocity magnitude, m/s
    s: float  # specific entropy relative to the stage inlet, J/(kg K)


def entropy(T: float, P: float, T_ref: float, P_ref: float, fluid: Air) -> float:
    """s - s_ref for a constant-Cp ideal gas: s = Cp*ln(T/T_ref) - R*ln(P/P_ref).

    Frame-independent (a function of the local static state only), so it is valid to
    evaluate on either the absolute or relative static state -- they are the same
    static point. Standard ideal-gas entropy relation (e.g. Cengel & Boles,
    *Thermodynamics*, Eq. 7-34).
    """
    return fluid.cp * math.log(T / T_ref) - fluid.R * math.log(P / P_ref)


def rothalpy(T: float, W: float, U: float, fluid: Air) -> float:
    """I = h + W**2/2 - U**2/2, with h = Cp*T for a constant-Cp ideal gas.

    Conserved across a rotor (CLAUDE.md rule 3) -- the ``-U**2/2`` term is identically
    zero only when U is constant, i.e. only for an axial machine.
    """
    return fluid.cp * T + 0.5 * W**2 - 0.5 * U**2
