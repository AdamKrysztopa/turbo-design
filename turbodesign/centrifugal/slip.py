"""Slip factor models -- the centrifugal analogue of axial deviation.

``docs/PHYSICS-RULES.md`` rule 7: slip is a VELOCITY DEFICIT, not an additive deviation angle. It
enters the impeller-exit velocity triangle as

    Vt2 = sigma*U2 + Cm2*tan(beta2b)          (beta2b < 0 for backsweep)

never as ``beta2,flow = beta2b + delta`` (upstream's ``DeviationBaseClass`` returns
degrees, which would force a lossy angle<->velocity round trip -- see
``turbodesign/deviation/``, which is axial-only and NOT reused here).

Angle convention: every ``beta2b_deg`` in this module is the BLADE angle at the
impeller exit measured from the MERIDIONAL direction, negative for backsweep (the
HECC/CC3 convention -- see ``components.Impeller``). The classical slip papers
(Stodola 1927, Busemann 1928, Wiesner 1967) measure from the TANGENTIAL instead
(``sin(beta_tangential) == cos(beta_meridional)``); every formula below is already
written in the meridional convention, so no caller needs to convert.

Every coefficient below carries its source (author, year, equation). Anything not
traceable to a primary source is marked ``# UNVERIFIED`` -- see ``docs/PHYSICS-RULES.md``
("no magic numbers") and ``research/notes/01-centrifugal-meanline-methodology.md`` S3,
which is where every equation here was read from and verified (or not) against a PDF
in ``research/papers/``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Protocol, runtime_checkable


class PhysicsError(Exception):
    """Raised when a physically meaningless computation is requested.

    The one case this module guards: applying a rotor slip model (driven by the
    Coriolis-induced relative eddy) to a stationary row. ``docs/PHYSICS-RULES.md`` rule 7 /
    Qiu et al. 2011 S2 (quoted in ``research/notes/
    01-centrifugal-meanline-methodology.md`` S6): *"for a radial vaned diffuser, it is
    not correct to use any existing slip models developed for radial impellers ...
    which essentially models only the first [Coriolis] term."* Use Carter's rule
    there instead (``research/notes/02-loss-models-catalog.md`` S13c).
    """


@runtime_checkable
class SlipModel(Protocol):
    """The slip-model plugin seam (``docs/centrifugal/01-design.md`` S3.3).

    ``sigma`` returns the Whitfield slip factor, ``sigma = 1 - C_slip/U2`` (research
    notes S3.1 -- the convention that stays correct in the presence of backsweep;
    ``Cu2 = sigma*U2 - Cm2*tan(beta_tilde_2)`` there uses the OPPOSITE sign convention
    for backsweep to this module's ``beta2b_deg`` -- this module and ``Stage.solve``
    use ``Vt2 = sigma*U2 + Cm2*tan(beta2b)`` with ``beta2b_deg`` already signed
    negative for backsweep, so the signs work out consistently within
    ``turbodesign.centrifugal``; do not mix the two sign conventions).
    """

    def sigma(
        self,
        beta2b_deg: float,
        Z: float,
        Cm2_over_U2: Optional[float] = None,
        omega: Optional[float] = None,
        **kw: object,
    ) -> float: ...


def _guard_rotating(omega: Optional[float]) -> None:
    """Refuse to compute slip for a non-rotating row.

    With ``omega = 0`` the Coriolis term that drives every slip model vanishes and the
    derivation collapses (``PhysicsError`` docstring above). ``omega=None`` means "not
    stated" and is deliberately NOT guarded, so geometry-only unit tests that never
    pass ``omega`` (e.g. ``test_wiesner_slip_factor``) keep working; only an EXPLICIT
    ``omega=0`` -- a vaned diffuser actually being asked to slip -- is refused.
    """
    if omega is not None and omega == 0.0:
        raise PhysicsError(
            "slip requires a rotating row (omega != 0): the Coriolis term vanishes at "
            "omega=0 and the slip derivation collapses (Qiu et al. 2011 S2). Use "
            "Carter's rule for a stationary (vaned diffuser) row instead."
        )


@dataclass(frozen=True)
class WiesnerSlip:
    """Wiesner (1967) -- the industry-standard fit to Busemann's exact solution.

    Basic correlation (research notes S3.5, verified via Zhang et al. 2021 Eq. 9):

        sigma_B = 1 - sqrt(cos(beta2b)) / Z**0.7

    Optionally applies Wiesner's limiting-radius-ratio correction if ``r1_over_r2`` is
    supplied (``r1_over_r2 = None`` -- the default -- skips it and returns ``sigma_B``
    unmodified, which is what every test in this slice exercises):

        eps_lim = exp(-8.16*cos(beta2b)/Z)
        sigma   = sigma_B * (1 - ((r1_over_r2 - eps_lim)/(1 - eps_lim))**3)   if r1_over_r2 > eps_lim
                = sigma_B                                                     otherwise

    ⚠ UNVERIFIED: the constants ``8.16`` and the exponent ``3``. Wiesner (1967) is
    paywalled (ASME) and these could not be obtained from a primary source -- only the
    *existence and shape* of the two-branch behaviour is verified (ETC2023-167;
    Qiu 2011 S3.1). Do not trust the magnitude of the correction; verify against
    Wiesner (1967), Dixon & Hall S7, or Aungier (2000) before using it in anger.
    """

    def sigma(
        self,
        beta2b_deg: float,
        Z: float,
        Cm2_over_U2: Optional[float] = None,
        omega: Optional[float] = None,
        r1_over_r2: Optional[float] = None,
        **kw: object,
    ) -> float:
        _guard_rotating(omega)
        beta2b = math.radians(abs(beta2b_deg))
        sigma_b = 1.0 - math.sqrt(math.cos(beta2b)) / Z**0.7
        if r1_over_r2 is None:
            return sigma_b
        eps_lim = math.exp(-8.16 * math.cos(beta2b) / Z)  # UNVERIFIED: 8.16
        if r1_over_r2 <= eps_lim:
            return sigma_b
        return sigma_b * (
            1.0 - ((r1_over_r2 - eps_lim) / (1.0 - eps_lim)) ** 3
        )  # UNVERIFIED: exponent 3


@dataclass(frozen=True)
class StanitzSlip:
    """Stanitz (1952) -- derived for radial-bladed impellers, independent of beta2b.

        sigma = 1 - 0.63*pi/Z

    Source: research notes S3.3 (consistent across every secondary source and
    textbook checked; Stanitz 1952 itself was not obtained -- the 0.63 constant is
    CITED-ONLY, not independently re-derived here).
    Validity: ``-45deg <= beta2b <= +45deg`` approximately, best at ``beta2b ~ 0``.
    """

    def sigma(
        self,
        beta2b_deg: float,
        Z: float,
        Cm2_over_U2: Optional[float] = None,
        omega: Optional[float] = None,
        **kw: object,
    ) -> float:
        _guard_rotating(omega)
        return 1.0 - 0.63 * math.pi / Z


@dataclass(frozen=True)
class BusemannSlip:
    """Busemann (1928) -- the "exact" 2-D inviscid conformal-mapping solution.

    Published only as charts (``sigma = sigma(beta2', Z, r1/r2)``), so it is not
    directly implementable from a formula. Research notes S3.4 (verified, ETC2023-167
    Introduction): *"The results of Busemann (1928) are treated as an 'exact' solution
    of the problem"*, and Wiesner (1967) is *"the industry standard fit"* to it -- the
    notes explicitly say to "use Wiesner (which is a fit to Busemann)" as the
    implementable stand-in. This class does exactly that: it delegates to Wiesner's
    BASIC correlation only (no radius-ratio correction -- that piece is specific to
    Wiesner's own two-branch extension, not part of the Busemann fit being cited).
    """

    def sigma(
        self,
        beta2b_deg: float,
        Z: float,
        Cm2_over_U2: Optional[float] = None,
        omega: Optional[float] = None,
        **kw: object,
    ) -> float:
        _guard_rotating(omega)
        beta2b = math.radians(abs(beta2b_deg))
        return 1.0 - math.sqrt(math.cos(beta2b)) / Z**0.7


@dataclass(frozen=True)
class QiuSlip:
    """Qiu, Japikse, Zhao & Anderson (2011) -- the unified, flow-dependent model.

    The DEFAULT slip model for this library: the only one of the four that responds to
    the operating point, via the exit flow coefficient ``phi2 = Cm2/U2`` (research
    notes S3.6 -- needed for off-design/speedline prediction, not just a design
    point). Full model (verified, research notes S3.6):

        sigma = 1 - dsigma_radial - dsigma_turn - dsigma_passage

        dsigma_radial  = F*pi*cos(beta2b)*sin(gamma2) / Z
        dsigma_turn    = F*s2*phi2/(4*cos(beta2b)) * (dbeta/dm)_2
        dsigma_passage = -F*phi2*s2*sin(beta2b)/(4*rho2*b2) * d(rho*b)/dm

        F = 1 - 2*sin(pi/Z)*sin(pi/Z + beta2b)*cos(beta2b)*sin(gamma2) - t2/(s2*cos(beta2b))

    RESOLVED (debt D3, docs/centrifugal/17-tdd-plan.md slice S0): the body of the paper
    (Eq. 6) prints ``F`` WITHOUT the leading ``2`` on the first product term; the
    Appendix prints it WITH the ``2``. This is NOT a coin-flip between two equally
    valid readings -- the Appendix's own DERIVATION produces the ``2`` step by step:

        OC = R2*[1 - 2*sin(pi/Z2)*sin(pi/Z2 + beta2b)*cos(beta2b)*sin(gamma2)]

    walking through that geometric construction term by term reproduces the ``2``
    exactly, which means the body's Eq. (6) is a **typo**, not an alternative
    derivation. **This class uses the ``2``**, and that choice is confirmed by the
    primary source's OWN derivation -- not merely by matching CIMdes's implementation
    (research notes S3.6), though it also does that. It additionally reproduces the
    paper's own sanity check (``gamma2=90deg, F=1, dbeta/dm=0`` reduces exactly to
    Stodola, ``sigma = 1 - pi*cos(beta2b)/Z``: at ``F=1`` the two forms only differ by
    the ``2``, and the check requires the coefficient that makes the *whole bracket*
    vanish at ``beta2b=0, Z->inf``, which needs the leading ``2``).

    Status: **VERBATIM (Appendix)**. Cite: Qiu, Japikse, Zhao & Anderson (2011),
    "A Unified Slip Factor Model for Axial and Radial Impellers", J. Turbomachinery
    133(4):041018, Appendix.

    ⚠ REDUCED IMPLEMENTATION for this slice. ``sigma()``'s signature (matching
    ``SlipModel``) is ``(beta2b_deg, Z, Cm2_over_U2, omega)`` -- it does not carry
    ``dbeta/dm`` (blade-turning rate) or ``d(rho*b)/dm`` (passage-area gradient),
    because ``Impeller`` does not yet carry per-station blade-camber geometry (that
    arrives with later slices' loss models). Two documented simplifications stand in:

    1. ``gamma2 = 90deg`` (purely radial discharge, ``sin(gamma2) = 1``) -- true for
       HECC/CC3 and every case this library currently validates against; overridable
       via the ``gamma2_deg`` kwarg for a future mixed-flow impeller.
    2. ``t2/s2 = 0`` (zero blade thickness in ``F``) unless overridden via
       ``t2_over_s2`` -- omits the (typically small) thickness-blockage correction to
       the shape factor.
    3. ``dsigma_passage`` is dropped entirely (needs ``d(rho*b)/dm``, not available).
       HALF-RESOLVED (debt D1, slice S0): this is NOT a defect on top of the model's
       own reduced scope -- it is **Qiu's own validated practice**. Qiu 2011 S3.3
       states outright: *"it will always be assumed to be zero in all of our
       validation studies."* Qiu himself never carries this term either. For HECC the
       magnitude is negligible regardless (``|dsigma_passage| <= 0.006`` at the design
       point), but the point is not the size of the number -- it is that dropping it
       reproduces the primary source's methodology, not a simplification of it.
    4. ``dsigma_turn`` is approximated as ``F*phi2*tan(beta2b)/4`` -- i.e. the blade-
       turning-rate-times-pitch product ``s2*(dbeta/dm)_2/cos(beta2b)`` is replaced by
       ``tan(beta2b)``, treating "total turning experienced" as the exit blade angle
       itself (zero for a radial blade -> zero flow-coefficient sensitivity, growing
       with backsweep -> more sensitivity). ⚠ UNVERIFIED -- this specific proxy is NOT
       in Qiu 2011; it exists only to give this slice's flow-coefficient dependence
       (``test_qiu_varies_with_operating_point``) a documented, non-arbitrary shape
       instead of a bare fitted constant. Replace with the real ``dbeta/dm`` the
       moment true blade-camber geometry is available (a later slice).

       ⚠ THIS ONE REMAINS A REAL DEFECT, UNLIKE #3 ABOVE -- and it is WORSE than
       "unverified": for HECC's S-shaped blade (|beta| has a mid-chord minimum and
       *rises* toward the TE, NASA Fig. 18) the true signed ``(dbeta/dm)_2`` is
       **negative** (approx -3.5 rad/m, extracted from Appendix C), while this proxy's
       ``tan(beta2b)`` term is driven by the (positive-magnitude) backsweep and gives
       the WRONG SIGN -- it *inverts* how sigma responds to the exit flow coefficient
       (Qiu S3.2: negative ``dbeta/dm`` should make sigma *increase* with phi2; the
       proxy makes it fall). Not fixed here -- that is slice S6, which deletes the
       proxy outright rather than patching its sign.

    Sanity check preserved exactly: with ``Cm2_over_U2 = None`` (``phi2 -> 0``,
    ``dsigma_turn -> 0``) and the defaults above, this reduces to
    ``sigma = 1 - F*pi*cos(beta2b)/Z`` -- Stodola scaled by the (thickness-free,
    radial-discharge) shape factor ``F``, matching the paper's own
    ``gamma2=pi/2, F=1 -> Stodola`` sanity check once ``F`` is further set to 1.

    Validity limit (Qiu 2011 S3.1, verified): ``r1/r2 < F``. Not checked here --
    ``Impeller`` does not carry ``r1`` in this slice's minimal signature.
    """

    def sigma(
        self,
        beta2b_deg: float,
        Z: float,
        Cm2_over_U2: Optional[float] = None,
        omega: Optional[float] = None,
        gamma2_deg: float = 90.0,
        t2_over_s2: float = 0.0,
        **kw: object,
    ) -> float:
        _guard_rotating(omega)
        beta2b = math.radians(abs(beta2b_deg))
        gamma2 = math.radians(gamma2_deg)
        phi2 = 0.0 if Cm2_over_U2 is None else Cm2_over_U2

        F = (
            1.0
            - 2.0
            * math.sin(math.pi / Z)
            * math.sin(math.pi / Z + beta2b)
            * math.cos(beta2b)
            * math.sin(gamma2)
            - t2_over_s2 / math.cos(beta2b)
        )

        d_radial = F * math.pi * math.cos(beta2b) * math.sin(gamma2) / Z
        d_turn = F * phi2 * math.tan(beta2b) / 4.0  # UNVERIFIED proxy -- see class docstring

        return 1.0 - d_radial - d_turn
