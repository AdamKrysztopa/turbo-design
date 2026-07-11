"""Impeller loss models -- internal vs parasitic (CLAUDE.md rule 6, defect D).

Upstream ships 16 centrifugal loss correlations in ``turbodesign/loss/compressor/otac.py``
that all declare ``LossType.Enthalpy`` -- a currency ``compressor_math.py`` silently drops
to ``Yp = 0``. The equations in those classes are frequently good physics; the wiring is
what's broken, and upstream's own translations carry bugs on top of that (its
``ImpellerDiscFrictionDaily`` divides by an inlet relative-velocity magnitude instead of
``mdot``; its ``ImpellerSkinFrictionJansen`` drops the ``L/d_h`` term Jansen's own equation
requires). This module does **not** import from ``otac.py`` (it depends on upstream
``BladeRow``, which this package deliberately never imports -- ``CLAUDE.md``) and does not
reuse its arithmetic -- it re-derives each correlation from the primary/verified secondary
source in ``research/notes/02-loss-models-catalog.md``, cited inline below.

THE CENTRAL PHYSICS (CLAUDE.md rule 6, research notes S0.1 -- Oh, Yoon & Chung 1997,
Zhang et al. 2021 Eq. 6)
------------------------------------------------------------------------------------
    INTERNAL  (incidence, skin friction, clearance, mixing, shock, choke):
        entropy generated INSIDE the blade passage. Destroys P0. Does NOT change the
        work input:                                   T02 UNCHANGED, P02 DOWN.
    PARASITIC (disc friction, recirculation, leakage):
        EXTRA SHAFT WORK that never becomes useful pressure rise. ADDS to the actual
        stagnation enthalpy rise, with no static-pressure benefit:
                                                        T02 UP, P02 UNCHANGED.

    eta = (dh_Euler - dh_internal - dh_static) / (dh_Euler + dh_parasitic)
                                                   ^^^^^^^^^^^^^^^^^^^^^^^^
                                     parasitic in the DENOMINATOR (it adds work)

Lumping the two into one coefficient (upstream's single ``Yp``) makes the efficiency
rollover unreproducible at any coefficient value -- see the module docstrings of
``tests/unit/test_slice3_internal_loss.py`` / ``test_slice4_parasitic_loss.py``.

HOW AN ENTHALPY LOSS BECOMES A PRESSURE LOSS (internal only)
--------------------------------------------------------------
Research notes S0.2: "Convert [Δh] to a stagnation-pressure loss via the isentropic
relation at the local state." The standard derivation (Denton, "Loss Mechanisms in
Turbomachines", ASME 93-GT-435, 1993 S2): for a loss occurring at ~constant static
enthalpy, the entropy generated satisfies ``T*ds ~= dh_loss``, so ``ds = dh_loss/T``
(evaluated at the local, i.e. impeller-exit, static temperature -- these are all
impeller-passage correlations). Internal losses do not change T0 (this is their
defining property), so at fixed T0R the ideal-gas entropy relation
``s = cp*ln(T/Tref) - R*ln(P/Pref)`` gives ``ds = -R*ln(P0R_actual/P0R_ideal)``, i.e.

    P0R2 = P0R2_is * exp(-ds_internal / R),    ds_internal = dh_internal_total / T2

``Stage.solve`` applies this INSIDE the impeller-exit continuity solve's residual, so
every trial Cm2 the root-finder tries recomputes the internal loss and the resulting
rho2 -- the reduced density from the pressure loss is genuinely COUPLED to the solved
Cm2, not a two-pass (solve-then-correct) approximation. That coupling is real: lower
rho2 -> higher Cm2 (same mdot) -> (via ``Vt2 = sigma*U2 + Cm2*tan(beta2b)``,
beta2b < 0) lower Vt2 -> lower Euler work -> T02 genuinely falls, by ~0.7 K at the HECC
design point. This is exactly the mechanism ``test_entropy_rises_across_an_internal_loss``
and ``test_internal_loss_lowers_pressure_ratio_and_efficiency`` are checking. What
internal loss still never does is add an explicit work TERM -- ``work_actual ==
work_euler`` bit-for-bit whenever no parasitic loss is configured
(``test_internal_loss_adds_no_work_term``); the T02 shift is entirely mediated through
Vt2, never a direct enthalpy addition.

Parasitic losses do not enter this relation at all (research notes S0.1: they raise
h02 directly, "with no static-pressure benefit") -- ``Stage.solve`` adds
``parasitic_total/cp`` to the STATION's reported T0 only, after the aerodynamic
(pressure/density/velocity-triangle) solve is complete, so P02 is bit-for-bit
independent of which parasitic models are configured.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar, Dict, Literal, Optional, Protocol, Sequence, runtime_checkable

from .state import Air


@dataclass(frozen=True)
class ImpellerLossState:
    """Everything an impeller loss correlation needs, at one (trial or converged)
    impeller-exit operating state. SI throughout: J/kg, m, m/s, K, Pa, kg/s, rad/s.

    ``rho2`` is ``None`` while the internal-loss/continuity solve is still resolving
    the exit pressure (Daily & Nece needs it; Jansen does not) -- see the module
    docstring's two-pass note. A loss model that needs it must say so by raising
    (``AssertionError``/``TypeError``) rather than silently computing on ``None``.
    """

    fluid: Air
    mdot: float
    omega: float
    Z: float  # effective blade count, Impeller.Z_eff (splitter-aware)
    backsweep_deg: float  # beta2b, exit BLADE angle from meridional, negative = backswept

    # impeller inlet (station 1 / inducer eye): RMS streamline plus hub/shroud radii
    r1h: float
    r1s: float
    U1: float  # blade speed at the RMS streamline
    Vm1: float  # meridional velocity (assumed uniform across the span -- see delta_h docs)
    T1: float  # static temperature
    rho1: float  # static density

    # impeller exit (station 2)
    r2: float
    b2: float  # passage width along the exit cut, m
    U2: float
    Cm2: float
    Vt2: float
    W2: float
    T2: float  # static temperature
    rho2: Optional[float] = None  # None until the internal-loss pressure solve resolves it

    @property
    def U1h(self) -> float:
        """Hub blade speed at the LE, omega*r1h -- exact, from geometry+omega."""
        return self.omega * self.r1h

    @property
    def U1s(self) -> float:
        """Shroud blade speed at the LE, omega*r1s -- exact, from geometry+omega."""
        return self.omega * self.r1s

    @property
    def W1h(self) -> float:
        """Hub relative velocity at the LE, hypot(Vm1, U1h).

        Assumes Vm1 (meridional velocity) is uniform across the inlet span -- the
        standard single-streamline meanline simplification (this module carries no
        hub/shroud meridional-velocity distribution, unlike Aungier's curvature-driven
        split in research notes S1c). Also assumes no inlet prewhirl (Vt1=0), matching
        every station this package's ``Stage.solve`` computes (slices 1-4 carry no IGV).
        """
        return math.hypot(self.Vm1, self.U1h)

    @property
    def W1s(self) -> float:
        """Shroud relative velocity at the LE -- see :attr:`W1h`."""
        return math.hypot(self.Vm1, self.U1s)


@runtime_checkable
class LossModel(Protocol):
    """The loss-model plugin seam. ``kind`` has NO default anywhere in this module --
    every concrete class below states it explicitly, because guessing it wrong
    inverts the physics (CLAUDE.md rule 6).
    """

    kind: Literal["internal", "parasitic"]

    def delta_h(self, state: ImpellerLossState) -> float:
        """Specific enthalpy loss, J/kg (research notes S0.2's "enthalpy-loss form"),
        always >= 0 -- the sign of its effect on P0/T0 is determined by ``kind``, not
        by the sign of this return value.
        """
        ...


@dataclass(frozen=True)
class EvaluatedLosses:
    """The result of running a :class:`LossSet` against one operating state --
    resolved per-model contributions, keyed by class name, split by ``kind``.
    """

    internal: Dict[str, float]
    parasitic: Dict[str, float]

    @property
    def internal_total(self) -> float:
        return sum(self.internal.values())

    @property
    def parasitic_total(self) -> float:
        return sum(self.parasitic.values())


NO_LOSSES = EvaluatedLosses(internal={}, parasitic={})


@dataclass(frozen=True)
class LossSet:
    """A configured collection of loss models, e.g. ``LossSet([ImpellerSkinFrictionJansen()])``.

    ``Stage.solve`` (``turbodesign.centrifugal.solver``) evaluates this against the
    impeller's converged operating state and reports the result as ``OperatingPoint.losses``.
    """

    models: Sequence[LossModel]

    def evaluate(self, state: ImpellerLossState) -> EvaluatedLosses:
        """Run every configured model and split the result by ``kind``.

        Raises ``ValueError`` on any ``kind`` other than "internal"/"parasitic" --
        a configured loss model that contributes to NEITHER bucket is exactly defect D
        (``test_a_configured_loss_model_cannot_silently_contribute_nothing``): silence
        is not an option here either.
        """
        internal: Dict[str, float] = {}
        parasitic: Dict[str, float] = {}
        for model in self.models:
            name = type(model).__name__
            dh = model.delta_h(state)
            if model.kind == "internal":
                internal[name] = dh
            elif model.kind == "parasitic":
                parasitic[name] = dh
            else:
                raise ValueError(
                    f"{name}.kind={model.kind!r} is neither 'internal' nor 'parasitic' -- "
                    "LossModel.kind has no default because guessing wrong inverts the "
                    "physics (CLAUDE.md rule 6)."
                )
        return EvaluatedLosses(internal=internal, parasitic=parasitic)


# --------------------------------------------------------------------------- internal


@dataclass(frozen=True)
class ImpellerSkinFrictionJansen:
    """Jansen (1967) impeller skin-friction loss -- Oh, Yoon & Chung (1997)'s own choice
    (research notes S5c; Zhang et al. 2021, *Energies* 14(24) 8000, Eqs. (29), (32)-(33),
    verified transcription; confirmed independently by CIMdes ``loss.py::SkinFricLoss``,
    ``dH_sf = 2*cf*Lb*W_avg**2/d_hyd``). INTERNAL: turbulent wall friction over the wetted
    passage area destroys total pressure without adding work.

        Δh_sf = 2 * Cf * (L̃/d_h) * W̄²,      W̄ = (2*W2 + W1s - W1h) / 4

    ``d_h`` (Jansen's hydraulic diameter, notes S5.0 / Zhang Eq. 29) is the average of the
    exit and inlet hydraulic diameters of one blade passage:

        d_h = D2 * [ cos(b2)/(Z/pi + 2*D2*cos(b2)/b2)
                    + avg(D1s/D2, D1h/D2)*avg(cos(b1s),cos(b1h))
                      / (Z/pi + (D1s+D1h)/(D1s-D1h)*avg(cos(b1s),cos(b1h))) ]

    Blade angles ``b1h``, ``b1s`` (inlet, hub/shroud) are not carried by ``Impeller`` --
    this module's ``Stage`` has no incidence model, i.e. it assumes shockless entry
    (flow angle == blade angle at the LE), so the LE relative-flow angles
    ``atan(U1h/Vm1)``/``atan(U1s/Vm1)`` (uniform-Vm1 approximation, see
    :attr:`ImpellerLossState.W1h`) stand in for them exactly -- not an extra
    approximation on top of the model's own assumptions, the SAME one.

    ``L̃`` (blade mean camberline length) is the CIMdes/Aungier-lineage empirical closure
    from research notes S5.0, marked **# UNVERIFIED** there (code-only; no primary
    citation found):

        L_z = 2*r2*(0.014 + 0.023*r2/r1h + 1.58*phi),   phi = Vm1/U1 (LE flow coefficient)
        L̃   = (pi/4) * (2*r2 - (r1h+r1s) - b2 + 2*L_z) / (cos(b1h)+cos(b1s)+cos(b2))

    ``Cf = 0.004`` is Galvas's fixed input (NASA TN D-7487 (1973), "Skin friction loss",
    verified verbatim) -- notes S5.0: "a perfectly defensible default for a preliminary
    code", chosen over the UNVERIFIED Blasius-type fit CIMdes uses because it carries an
    actual primary citation. Overridable via the constructor for a case with a known
    Moody/Colebrook roughness.
    """

    kind: ClassVar[Literal["internal", "parasitic"]] = "internal"
    Cf: float = 0.004  # Galvas TN D-7487 (1973), verified verbatim; see class docstring.

    def delta_h(self, state: ImpellerLossState) -> float:
        r1h, r1s, r2, b2 = state.r1h, state.r1s, state.r2, state.b2
        Z = state.Z
        beta2b = math.radians(abs(state.backsweep_deg))
        Vm1, U1 = state.Vm1, state.U1
        W1h, W1s, W2 = state.W1h, state.W1s, state.W2

        beta1h = math.atan2(state.U1h, Vm1)  # shockless-entry stand-in; see class docstring
        beta1s = math.atan2(state.U1s, Vm1)

        D2, D1h, D1s = 2.0 * r2, 2.0 * r1h, 2.0 * r1s
        cos_b2 = math.cos(beta2b)
        cos_b1_mean = 0.5 * (math.cos(beta1s) + math.cos(beta1h))

        term1 = cos_b2 / (Z / math.pi + 2.0 * D2 * cos_b2 / b2)
        term2 = (0.5 * (D1s / D2 + D1h / D2) * cos_b1_mean) / (
            Z / math.pi + (D1s + D1h) / (D1s - D1h) * cos_b1_mean
        )
        d_h = D2 * (term1 + term2)

        phi = Vm1 / U1  # LE flow coefficient (documented choice; see class docstring)
        L_z = 2.0 * r2 * (0.014 + 0.023 * r2 / r1h + 1.58 * phi)
        L_tilde = (
            (math.pi / 4.0)
            * (2.0 * r2 - (r1h + r1s) - b2 + 2.0 * L_z)
            / (math.cos(beta1h) + math.cos(beta1s) + cos_b2)
        )

        W_bar = (2.0 * W2 + W1s - W1h) / 4.0

        dh = 2.0 * self.Cf * (L_tilde / d_h) * W_bar**2
        return max(dh, 0.0)


# -------------------------------------------------------------------------- parasitic


@dataclass(frozen=True)
class ImpellerDiscFrictionDaily:
    """Daily & Nece (1960) disc-friction (windage) loss -- Oh, Yoon & Chung (1997)'s own
    choice (research notes S8a; Zhang et al. 2021 Eqs. (52)-(53), a verified transcription
    of Daily, J.W. & Nece, R.E., "Chamber Dimension Effects on Induced Flow and Frictional
    Resistance of Enclosed Rotating Disks", ASME J. Basic Eng. 82(1), 1960). PARASITIC:
    torque on the impeller BACK FACE (the unshrouded side facing the casing, outside the
    primary flow passage) that consumes shaft work and heats the fluid with no static-
    pressure benefit.

        Δh_df = 0.25 * Kf * rho_bar * D2^2 * U2^3 / (4 * mdot),   rho_bar = (rho1+rho2)/2

        Kf = 3.7 * G^0.1 / sqrt(Re2)     Re2 <= 3e4   (laminar)
           = 0.102 * G^0.1 / Re2^0.2     Re2 >  3e4   (turbulent)

        Re2 = U2 * D2 / nu2,   nu2 = mu / rho2,   G = 2*eps/D2 (back-face axial-gap ratio)

    Notes S8a flags the leading ``0.25 * (.../4)`` double factor as a possible
    transcription artefact in Zhang, but it is the number the notes box and this class
    reproduces it EXACTLY -- not tuned, not "fixed" against a second source, per
    CLAUDE.md's "do not tune a coefficient to close a gap" rule. The laminar/turbulent
    transition Reynolds number is ALSO inconsistent across the literature (Zhang: 3e4;
    radcomp/CIMdes: 3e5) -- flagged, not resolved; HECC's Re2 is ~3e7 either way (see
    below), so the choice is immaterial here.

    ``G`` (the back-face axial-clearance ratio) is genuinely unmeasured for this
    machine: neither ``Impeller`` nor ``MeridionalPath`` carry a back-face cavity model.
    Daily & Nece's own experiments spanned ``G = 0.0127-0.217``; the default below
    (0.05) is the order-of-magnitude MIDPOINT of that TESTED range, not a value read off
    HECC's drawings -- **# UNVERIFIED for this specific machine.** It is not a hidden
    tuning knob, though: the exponent on G is 0.1, so at the HECC design point psi moves
    only 0.7803 -> 0.7819 (0.002, about 5% of the Slice 4 psi tolerance) across the
    ENTIRE Daily & Nece tested range -- checked numerically, not asserted by a test.
    """

    kind: ClassVar[Literal["internal", "parasitic"]] = "parasitic"
    clearance_ratio: float = 0.05  # G = 2*eps/D2; UNVERIFIED for HECC -- see class docstring
    mu: Optional[float] = None  # Pa*s; None -> state.fluid.mu (ISA constant, state.py)

    def delta_h(self, state: ImpellerLossState) -> float:
        assert state.rho2 is not None, (
            "ImpellerDiscFrictionDaily needs the impeller-exit density, which is only "
            "known once the internal-loss/continuity solve has converged -- evaluate "
            "parasitic losses AFTER internal losses, not inside the same trial step "
            "(see turbodesign.centrifugal.losses module docstring)."
        )
        D2 = 2.0 * state.r2
        U2 = state.U2
        mu = self.mu if self.mu is not None else state.fluid.mu
        rho_bar = 0.5 * (state.rho1 + state.rho2)

        Re2 = max(abs(U2) * D2 * state.rho2 / mu, 1.0)
        G = self.clearance_ratio
        if Re2 <= 3.0e4:
            Kf = 3.7 * G**0.1 / math.sqrt(Re2)
        else:
            Kf = 0.102 * G**0.1 / Re2**0.2

        dh = 0.25 * Kf * rho_bar * D2**2 * U2**3 / (4.0 * state.mdot)
        return max(dh, 0.0)


__all__ = [
    "EvaluatedLosses",
    "ImpellerDiscFrictionDaily",
    "ImpellerLossState",
    "ImpellerSkinFrictionJansen",
    "LossModel",
    "LossSet",
    "NO_LOSSES",
]
