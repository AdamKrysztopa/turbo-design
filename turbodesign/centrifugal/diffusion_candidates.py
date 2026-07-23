"""Vaned-diffuser CANDIDATE models for the W3c bake-off (`plans/32` E1b).

**THIS MODULE IS NOT THE FROZEN CONTROL.** ``turbodesign.centrifugal.diffusion.VanedDiffuser``
(**D0**) stays byte-identical and is never edited, subclassed or wrapped here -- exactly the
discipline ``candidates.py`` already follows for the R2 loss-channel experiment, and required by
``.claude/skills/model-bakeoff/SKILL.md`` §3 (*"the incumbent stays byte-identical. If it
changes, the control is gone."*). Every class below is a NEW, separately-named object.

This is a **category-2 change** (`model-bakeoff` §0): SELECTION among PUBLISHED models. It adds
**zero adjustable degrees of freedom** -- every number it uses is either a machine geometry input
supplied by the caller, a quantity DERIVED here from geometry and the live state, or one of the
120 values Galvas printed in his own program listing (``galvas_tables.py``).

**Nothing is added to ``coefficients.FROZEN``.** ⚠️ **CORRECTION, MADE LOUDLY:** an earlier
version of this line also claimed *"nothing is added to ``coefficients.CANDIDATES``: D1 has no
coefficient of its own."* That became FALSE at E1b. Closing ambiguity (D) -- deriving the throat
blockage instead of letting a caller pick it -- brought the two constants of the turbulent
flat-plate law (``C = 0.37``, ``n = 1/5``) into this module. They are declared in
``coefficients.CANDIDATES`` (never ``FROZEN``) with a row in ``data/coefficients.md`` §12, and
they are marked ``# UNVERIFIED``: **Galvas states the method on p.7 but prints neither number,
and no source in ``research/`` prints them either.** That is the honest status and it travels
with every D1 result.

════════════════════════════════════════════════════════════════════════════════════════════
SOURCE — M. R. Galvas, *"FORTRAN Program for Predicting Off-Design Performance of Centrifugal
Compressors"*, **NASA TN D-7487** (1973). Read off the scan at 200 dpi, page by page.

⚠️ **PAGE-NUMBER CORRECTION, MADE LOUDLY.** `plans/32` E1b and `findings/30` §1.4 attribute the
vaned-diffuser loss equation, the "one-dimensional continuity" exit statement and the
"zero static pressure recovery ... for the cases of vaned diffuser choke" sentence to **printed
p.6**. They are not on p.6. Verified against the scan (PDF pages 10-12 of
``research/papers/galvas_1973_NASA-TN-D-7487_offdesign-centrifugal.pdf``):

    printed p.6  -- skin friction, disk friction, recirculation, *vaneless* diffuser loss
    printed p.7  -- **"Vaned diffuser loss"**: the Cp** description, *"The vaned diffuser exit
                    critical velocity ratio is calculated using one-dimensional continuity"*,
                    and the loss equation itself (**UNNUMBERED in the source**)
    printed p.8  -- the vaned-diffuser CHOKE equation and *"The vertical portions of the speed
                    lines are approximated through the assumption of zero static pressure
                    recovery in the vaned diffuser for the cases of vaned diffuser choke."*
    printed p.18 -- nomenclature of the FORTRAN variables (``AR = A6/A5``, ``AMT = M5``,
                    ``ADTH = A5``, ``B = B5``, ``BARR`` = throat blockages, ``AL3 = alpha_4``)
    printed p.26 -- the ``PREC1..PREC5`` / ``AMT`` / ``BARR`` DATA statements (``galvas_tables``)

The physics is exactly as `plans/32` describes it; only the page numbers move. Cited here as
found, not as briefed.

THE LOSS EQUATION, as printed on p.7 (no equation number appears beside it):

    Δh_VD = c_p · T3′ · [ (p6/p6′)^((γ−1)/γ)  −  (p6/p5′)^((γ−1)/γ) ]

STATIONS (Galvas's own, nomenclature p.18 and the station figure p.7):
    3 = impeller exit · 4 = vaned diffuser LEADING EDGE · 5 = vaned diffuser THROAT ·
    6 = vaned diffuser EXIT.   A prime (′) denotes ABSOLUTE TOTAL.
Our :class:`~turbodesign.centrifugal.diffusion.VanedDiffuser` inlet (the state at ``r3`` in THIS
codebase's naming) is **Galvas's station 4**, not his station 3. ``T3′`` is nonetheless the right
temperature to use: a vaneless space and a vaned diffuser are both stationary rows, so
``T3′ = T4′ = T6′ = inlet.T0`` exactly (docs/PHYSICS-RULES.md rule 2). No conversion is needed and
none is silently performed.

Algebraically the printed form is ``Δh_VD = c_p·(T6 − T6,is)``: the actual exit static temperature
minus the one reached by isentropic expansion from the THROAT total pressure ``p5′`` down to the
exit static pressure ``p6``. Units J/kg. Positive whenever ``p5′ ≥ p6′``.

STATED VALIDITY RANGE (``galvas_tables``, read off the axes themselves):
    throat Mach ≤ **0.8** · throat blockage ≤ **0.12** · area ratio **1.2 … 5.0**
:func:`~turbodesign.centrifugal.galvas_tables.cp_star_star` **raises**
:class:`~turbodesign.centrifugal.galvas_tables.GalvasRangeError` outside them and this module lets
that propagate untouched. **It never clamps to a table edge.** `plans/29` §4.3 declared, before
any run, that HECC's held-out 85-105 % lines will cross ``M_th = 0.8`` and leave the table; that
is a **stated-limit failure to be reported as one**, not an extrapolation.

GALVAS'S OWN DECLARED ASSUMPTION, which travels with every number D1 produces:
    *"These data were recorded for channel diffusers with SYMMETRICAL PRESSURE LOADINGS about the
    channel centerline. The vaned diffuser in a centrifugal compressor is loaded with a PRESSURE
    GRADIENT ACROSS THE CHANNEL. In this analysis IT WAS ASSUMED that the difference in the
    loadings ... would have NO EFFECT on calculated diffuser recovery."* (p.7)

════════════════════════════════════════════════════════════════════════════════════════════
🛑 FOUR PLACES WHERE THE SOURCE IS SILENT OR AMBIGUOUS. **Flagged, not quietly closed.**
Each is a decision the maintainer must ratify before D1 is scored (E2).

**(A) The definition of ``Cp**`` is NEVER PRINTED in TN D-7487.** Galvas calls it "the value of
static pressure recovery coefficient corresponding to the vaned diffuser geometric area ratio,
inlet Mach number, and aerodynamic blockage" and points at his reference 8 (the square-throat
diffuser test data), which we do not hold. This module uses the STANDARD channel-diffuser
definition, referenced to the throat:

        Cp = (p6 − p5) / (p5′ − p5)                    ⇒   p6 = p5 + Cp**·(p5′ − p5)

Source for the definition, not for the value: **Dixon & Hall, 7th ed., §7.11**. It is the only
definition under which Galvas's own loss equation closes (it is what makes ``p6`` computable from
the table at all), and it is universal in the diffuser literature -- but it is an INFERENCE from
a source we hold onto a source we do not. `# UNVERIFIED against Galvas's reference 8.`

**(B) ``p5′`` — the loss from the vane LEADING EDGE to the THROAT is not given.** Galvas prints a
separate symbol for the throat total pressure (``p5′``) but no equation producing it from ``p4′``,
and no vane-leading-edge incidence loss anywhere in the vaned-diffuser section. This module
therefore takes ``p5′ = p4′ = inlet.P0`` -- **no loss between the vane LE and the throat**.
Consequence, stated because it is the whole shape of D1: ``Δh_VD`` is then the ENTIRE
total-pressure loss from the vane leading edge to the diffuser exit, and D1 has **exactly one
loss mechanism** -- the channel's failure to recover. There is no incidence term, no friction
term and no blade-loading term, by construction. That is the contest against D0, which has four.

**(C) The AREA RATIO is ``A6/A5``, and ``A6`` is a CHANNEL area — NOT the exit annulus.**
Nomenclature p.18 reads ``AR   A6/A5`` and ``ADTH   A5``. ``findings/30`` §1.5 computes
``AR = 0.024602 / 0.005983 = 4.112`` using the **exit ANNULUS** ``2πr4·b`` for ``A6``. Those are
different quantities: for a radial cascade the summed channel exit area is smaller than the
annulus by roughly the cosine of the channel direction, so 4.112 is an **upper bound** on
Galvas's ``AR``, not Galvas's ``AR``. Both candidate values sit inside 1.2-5.0, so the guard
cannot catch the difference, and it moves ``Cp**`` materially.
**This module refuses to decide.** :attr:`VanedDiffuserGalvas.area_ratio` is a REQUIRED input with
no default; the caller declares which area it measured. Choosing it here would be picking a value
that changes the answer -- category 3.

**(D) The THROAT BLOCKAGE is an input we cannot compute.** Galvas obtains it from *"a one-seventh
power velocity distribution in the boundary layer along the vaneless space endwalls ... used to
calculate the displacement thickness representing vaned diffuser throat blockage"* (p.7). This
project implements no such boundary-layer integration, so
:attr:`VanedDiffuserGalvas.throat_blockage` is a REQUIRED input with no default.
⚠️ **THIS IS THE ONE PLACE D1 COULD SMUGGLE IN A FIT.** ``Cp**`` falls monotonically with
blockage across every one of Galvas's five arrays, so a blockage *chosen* rather than *derived*
is a free parameter wearing a physics costume -- precisely what ``docs/DO-NOT-FIT.md`` forbids.
It must be derived from geometry/boundary-layer reasoning and declared BEFORE D1 is scored, and
the same value must be used on every machine.

A fifth, minor one: the printed choke equation on p.8 is
``(w√T3′ / (p5′·A5·B5))_max = √( (γ/R)·(2/(γ+1))^((γ+1)/(γ−1)) )`` -- i.e. Dixon & Hall Eq. (7.60)
with the throat area multiplied by ``B5``. But ``B5`` is the same symbol whose array ``BARR``
holds 0.02…0.12, i.e. a BLOCKAGE FRACTION, and multiplying by 0.02 would be absurd. The only
consistent reading is an effective area ``A5·(1 − B5)``, which is what
:meth:`VanedDiffuserGalvas.throat_capacity` implements. Flagged; the notation, not the physics,
is the ambiguity.

════════════════════════════════════════════════════════════════════════════════════════════
WHAT D1 REMOVES BY CONSTRUCTION — the M2 defect.

*"The vaned diffuser exit critical velocity ratio is calculated using ONE-DIMENSIONAL
CONTINUITY."* (p.7) Galvas computes a **velocity magnitude**, never an exit flow angle: his
nomenclature carries ``alpha`` only as far as ``AL3 = alpha_4``, the vaned diffuser LEADING edge.
There is no ``alpha_5`` and no ``alpha_6`` in TN D-7487.

So D1 has **no deviation rule, no Carter's rule, no exit-angle field and no exit-angle method** --
the control's frozen exit angle (``\DiffExitAngle``, generated) does not exist here, structurally
rather than by tuning. *(That angle read 46.445° before W3c F1 corrected the vane chord to the true
camberline arc; do not retype either value -- quote the macro.)*
``tests/unit/test_diffusion_galvas_candidate.py`` asserts that by name.

**How the velocity triangle closes without an angle** (the one construction in this module that
is neither printed nor a citation -- read it critically): mass conservation is applied on the two
control surfaces that already exist, at the single exit static density,

    ṁ = ρ6·V6·A6                      (Galvas's own 1-D continuity, through the CHANNEL area)
    ṁ = ρ6·Vm6·2πr4·b(1−blockage)     (the ANNULUS -- the surface Vm crosses, by definition)

    ⇒ cos(alpha6) = Vm6/V6 = A6 / A_annulus,      Vt6 = √(V6² − Vm6²)

Both statements are exact mass balances on real surfaces at one density; neither is a correlation
and neither introduces a parameter. The exit swirl is then a pure consequence of the two areas.
Note the trap this exposes: if ``A6`` is taken as the annulus (ambiguity (C) above), the identity
returns ``alpha6 = 0`` -- a swirl-free radial diffuser exit, which is nonsense. **That is a
feature: the wrong area choice fails visibly instead of silently.**
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from .coefficients import candidate
from .diffusion import (
    FlowState,
    VanedDiffuser,
    _with_entropy,
    solve_vm_from_continuity,
    state_from_totals,
)
from .galvas_tables import cp_star_star
from .state import Air, Choked

__all__ = [
    "GalvasThroatState",
    "VanedDiffuserGalvas",
    "VanedDiffuserGalvasChoke",
    "galvas_area_ratio",
    "galvas_throat_blockage",
]


# ════════════════════════════════════════════════════════════════════════════════════════════
# THE TWO REQUIRED INPUTS, DERIVED — ambiguities (C) and (D) of the module docstring, CLOSED.
#
# Both are computed here from GEOMETRY and from the LIVE SOLVED STATE. Neither is a value
# anybody picked, and neither is stored anywhere: there is no default, no table, no frozen
# constant, and nothing is added to ``coefficients.CANDIDATES``. That is the whole point --
# `docs/DO-NOT-FIT.md` category 3 is entered the moment a *value* is chosen, and a function
# that computes one from published geometry and a published boundary-layer law never is.
# ════════════════════════════════════════════════════════════════════════════════════════════


def galvas_area_ratio(
    r4: float, b: float, blockage: float, beta_te_rad: float, throat_area: float
) -> float:
    """Galvas's ``AR = A6/A5`` for a RADIAL VANED CASCADE. Pure geometry, no fitted quantity.

    **Ambiguity (C), closed.** Nomenclature p.18 reads ``AR   A6/A5`` with ``ADTH = A5`` the
    throat. ``A6`` is the **CHANNEL exit area**, not the bare exit annulus. ``findings/30``
    §1.5 computed ``AR = 0.024602/0.005983 = 4.112`` using the bare annulus; that is an UPPER
    BOUND on Galvas's ``AR``, not Galvas's ``AR``, because the channel exit plane is normal to
    the vane and the annulus is normal to the radius. The two differ by the projection of one
    onto the other, which for a cascade leaving at the TE metal angle ``beta_te`` from
    meridional is exactly ``cos(beta_te)``:

        A6 = 2*pi*r4*b*(1 - blockage) * cos(beta_te)
        AR = A6 / A5

    Every input is measured geometry (NASA Appendix C for ``beta_te``, the flowpath for
    ``r4``/``b``, the vane TE thicknesses for ``blockage``, the passage count for ``A5``).
    **No coefficient appears, and no number is chosen.** Both this value and the bare-annulus
    upper bound lie inside Galvas's published 1.2-5.0, so the range guard cannot arbitrate
    between them -- which is precisely why the derivation is written out rather than assumed.

    ⚠️ The projection is taken on the **METAL** angle, not on a computed flow angle. D1 has no
    exit flow angle by construction (see the module docstring); using one here would smuggle
    the very deviation rule D1 exists to remove, and would make a geometric area ratio depend
    on the operating point. ``beta_te`` is a property of the hardware.
    """
    return (2.0 * math.pi * r4 * b * (1.0 - blockage) * math.cos(beta_te_rad)) / throat_area


def galvas_throat_blockage(vaneless_exit: FlowState, r2: float, fluid: Air) -> float:
    """Galvas's throat aerodynamic blockage ``B5``, by **his own method**, from the LIVE state.

    **Ambiguity (D), closed.** Galvas, TN D-7487 printed p.7: *"a one-seventh power velocity
    distribution in the boundary layer along the vaneless space endwalls ... used to calculate
    the displacement thickness representing vaned diffuser throat blockage."* That is the
    standard turbulent flat-plate development, and it is written here in the standard form:

        x      = (r3 - r2) / cos(alpha)          the VANELESS SPIRAL PATH LENGTH -- a particle
                                                 leaving the impeller at flow angle ``alpha``
                                                 travels this far, not the radial gap
        Re_x   = rho * V * x / mu(T)             on the LIVE vaneless-space state
        delta  = 0.37 * x / Re_x**0.2            turbulent flat plate, Prandtl 1/7-power
        delta* = delta / 8                       1/7-power law: delta*/delta = 1/8 exactly
        B5     = 2 * delta* / b                  TWO endwalls, hub and shroud

    ``mu`` is **Sutherland's law at the local static temperature**
    (:meth:`~turbodesign.centrifugal.state.Air.viscosity`, already in this codebase and
    already sourced), not the 288.15 K constant: the vaneless space runs 100-200 K hotter and
    the constant would understate ``mu`` by ~25 %.

    🛑 **THE VALUE MUST VARY ALONG THE SPEEDLINE, AND IT DOES**, because ``rho``, ``V``,
    ``alpha`` and ``T`` all do. Pinning it -- to a representative value, to the design point,
    to anything -- would convert a derived quantity into a chosen one, i.e. into the free
    parameter the module docstring's ambiguity (D) warns is the ONE place D1 could smuggle in
    a fit. It is therefore recomputed at every operating point from that point's own state.

    If the result leaves Galvas's published ``BARR`` axis (0.02-0.12),
    :func:`~turbodesign.centrifugal.galvas_tables.cp_star_star` **raises**
    :class:`~turbodesign.centrifugal.galvas_tables.GalvasRangeError` when it is used. Nothing
    is clamped here and nothing is clamped there: outside the axis there is no prediction
    (`docs/DO-NOT-FIT.md` rule 7).

    :param vaneless_exit: the solver's own vaneless-space exit state (= the vane-LE state,
        Galvas station 4). Supplies ``r3``, ``b``, ``rho``, ``V``, ``T`` and ``alpha``.
    :param r2: impeller exit radius, m -- where the vaneless endwall boundary layer starts.
    """
    x = (vaneless_exit.r - r2) / math.cos(vaneless_exit.alpha)
    re_x = vaneless_exit.rho * vaneless_exit.V * x / fluid.viscosity(vaneless_exit.T)
    # C and n by NAME, never as bare literals -- chain of custody via CANDIDATES (NOT FROZEN)
    # and data/coefficients.md §12. Both are `# UNVERIFIED`: Galvas states the METHOD (p.7) but
    # prints neither constant, and no source in research/ prints them either.
    delta = (
        candidate("candidate.galvas_throat_blockage.plate_c")
        * x
        / re_x ** candidate("candidate.galvas_throat_blockage.re_exponent")
    )
    # delta*/delta = 1/8 EXACTLY for a 1/7-power profile: int(1 - (y/delta)^(1/7)) dy over
    # [0, delta] = delta*(1 - 7/8). ALGEBRA, not physics -- which is why 8 is on the freeze
    # guard's structural allowlist rather than in a coefficient table.
    delta_star = delta / 8.0
    return 2.0 * delta_star / vaneless_exit.b


@dataclass(frozen=True)
class GalvasThroatState:
    """The vaned-diffuser THROAT (Galvas station 5). A 1-D state, no velocity triangle.

    Galvas's throat is a channel cross-section, not an annulus: only the magnitude of the
    velocity through it is defined, which is why this carries ``V`` and not ``(Vm, Vt)``.
    """

    V: float  # velocity magnitude through the blocked throat, m/s
    T: float  # static temperature, K
    P: float  # static pressure, Pa  -- p5
    P0: float  # absolute total pressure, Pa -- p5' (= the vane-LE total; see ambiguity (B))
    T0: float  # absolute total temperature, K -- conserved, U = 0
    mach: float  # throat Mach number -- Galvas's AMT axis (nomenclature p.18: AMT = M5)
    area: float  # BLOCKED throat area actually used by continuity, m2
    choked: bool  # the requested flow reaches or exceeds the throat's 1-D capacity


def _v_from_static_continuity(P: float, T0: float, area: float, mdot: float, fluid: Air) -> float:
    """Velocity satisfying ``rho(V)·V·area = mdot`` at FIXED STATIC pressure and total temperature.

    This is Galvas's *"exit critical velocity ratio ... calculated using one-dimensional
    continuity"* (p.7), in SI rather than in critical-velocity-ratio form.

    ⚠️ It is a DIFFERENT solve from
    :func:`~turbodesign.centrifugal.diffusion.solve_vm_from_continuity`, and deliberately so.
    That one holds the TOTAL pressure fixed, so the mass flux has a maximum at Ma = 1 and two
    roots -- hence its bisection from the subsonic side and its ``Choked`` branch. Here the
    STATIC pressure is fixed by ``Cp**``, so ``rho = P/(R·T)`` RISES as V rises (T falls) and the
    flux ``rho·V·area`` is **strictly monotone increasing**: exactly one root, and no choke
    condition at this station. Do not "fix" this by analogy with the other solver.
    """

    def flux(V: float) -> float:
        T = T0 - V * V / (2.0 * fluid.cp)
        if T <= 1.0:
            return math.inf
        return (P / (fluid.R * T)) * V * area - mdot

    lo, hi = 1e-6, 1.0
    for _ in range(200):
        T = T0 - hi * hi / (2.0 * fluid.cp)
        if T <= 1.0 or flux(hi) >= 0.0:
            break
        hi *= 1.05
    if flux(hi) < 0.0:
        raise ValueError(
            f"vaned diffuser exit cannot pass mdot={mdot:.4f} kg/s through area={area:.6f} m2 "
            f"at static P={P:.1f} Pa before the total enthalpy at T0={T0:.1f} K is exhausted"
        )
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if flux(mid) <= 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


@dataclass(frozen=True)
class VanedDiffuserGalvas:
    """**D1** — the vaned diffuser after Galvas (1973), NASA TN D-7487. A BAKE-OFF CANDIDATE.

    The exit state is computed from **throat continuity × area ratio** and the tabulated
    ``Cp**``; the loss is the unnumbered equation printed on p.7. See the module docstring for
    the full citation, the stated validity range, Galvas's own declared assumption, and the four
    places where the source is silent -- **read those before using any number this class returns.**

    ⚠️ **NO SLIP MODEL, EVER** (docs/PHYSICS-RULES.md rule 8). A vaned diffuser is a stationary
    cascade; at omega = 0 the Coriolis term the slip derivation rests on vanishes. This class
    accepts no slip parameter and there is no code path to one.

    ⚠️ **NO EXIT FLOW ANGLE.** Not a Carter deviation, not a metal angle, not a correlation --
    Galvas computes none, so neither does this. The exit swirl falls out of two mass balances
    (module docstring, "How the velocity triangle closes without an angle").
    """

    r4: float  # vaned diffuser exit radius, m
    b: float  # passage height at r4, m -- measured ALONG x at a radial station (rule 4)
    throat_area: float  # A5, GEOMETRIC total throat area of all passages, m2
    # B5. REQUIRED, no default -- see ambiguity (D). A per-machine AERO INPUT, NOT a coefficient.
    throat_blockage: float
    # AR = A6/A5. REQUIRED, no default -- see ambiguity (C). GEOMETRY, NOT a coefficient.
    area_ratio: float
    blockage: float = 0.0  # aerodynamic blockage of the EXIT ANNULUS (per-machine geometry)
    name: str = "VanedDiffuserGalvas"

    @property
    def effective_throat_area(self) -> float:
        """``A5·(1 − B5)`` — the blocked throat area continuity actually sees. Ambiguity (E)."""
        return self.throat_area * (1.0 - self.throat_blockage)

    @property
    def exit_area(self) -> float:
        """``A6 = AR·A5`` — the CHANNEL exit area (nomenclature p.18: ``AR   A6/A5``).

        No exit blockage is applied: Galvas states one at the throat only, and inventing a
        second would be a coefficient. See ambiguity (C) for what ``A6`` must mean."""
        return self.area_ratio * self.throat_area

    @property
    def annulus_area(self) -> float:
        """``2πr4·b·(1 − blockage)`` — the exit annulus. ONE formula, valid at any phi
        (docs/PHYSICS-RULES.md rule 4); never branch on "does this station look axial"."""
        return 2.0 * math.pi * self.r4 * self.b * (1.0 - self.blockage)

    def throat_capacity(self, inlet: FlowState, fluid: Air) -> float:
        """The most mass flow the blocked geometric throat can pass, kg/s.

            ṁ_max = A5·(1−B5)·ρ0·a0·[2/(γ+1)]^((γ+1)/(2(γ−1)))

        **Galvas, TN D-7487, printed p.8**, rearranged from his flow-function form
        ``(w√T3′/(p5′A5B5))_max = √((γ/R)(2/(γ+1))^((γ+1)/(γ−1)))`` -- which is
        **Dixon & Hall, 7th ed., Eq. (7.60)** with a blocked area. Two sources, one criterion;
        it is the SAME criterion the control uses (``VanedDiffuser.throat_capacity``, task C1),
        so the bake-off holds the choke test COMMON and contests only the recovery law
        (``findings/30`` §3).

        Evaluated at the diffuser-INLET stagnation state, exactly as the control does: with
        ``p5′ = p4′`` (ambiguity (B)) that is not an approximation here, it is the model.
        """
        g = fluid.gamma
        rho0 = inlet.P0 / (fluid.R * inlet.T0)
        a0 = fluid.speed_of_sound(inlet.T0)
        return (
            self.effective_throat_area
            * rho0
            * a0
            * (2.0 / (g + 1.0)) ** ((g + 1.0) / (2.0 * (g - 1.0)))
        )

    def throat_state(self, inlet: FlowState, mdot: float, fluid: Air) -> GalvasThroatState:
        """Station 5 by 1-D continuity on the blocked geometric throat.

        Reuses the frozen module's own subsonic-root solver
        (:func:`~turbodesign.centrifugal.diffusion.solve_vm_from_continuity`, called with zero
        swirl -- a throat is a channel, so the flux peak is at Ma = 1 and the "meridional"
        argument IS the whole velocity).

        At or above capacity the throat is SONIC and ``choked`` is set. Nothing is raised here:
        Galvas's ``Cp := 0`` prescription needs the choked throat state to exist, and
        :meth:`solve` -- not this -- is where the campaign's ``Choked`` decision is taken.
        """
        g = fluid.gamma
        area = self.effective_throat_area
        choked = mdot >= self.throat_capacity(inlet, fluid)
        if not choked:
            try:
                V = solve_vm_from_continuity(inlet.P0, inlet.T0, 0.0, area, mdot, fluid)
            except (
                Choked
            ):  # the numeric bracket and the analytic capacity disagree at the knife edge
                choked = True
        if choked:
            T_sonic = inlet.T0 * 2.0 / (g + 1.0)
            V = fluid.speed_of_sound(T_sonic)

        T = inlet.T0 - V * V / (2.0 * fluid.cp)
        P = inlet.P0 * (T / inlet.T0) ** (g / (g - 1.0))
        return GalvasThroatState(
            V=V,
            T=T,
            P=P,
            P0=inlet.P0,
            T0=inlet.T0,
            mach=V / fluid.speed_of_sound(T),
            area=area,
            choked=choked,
        )

    def cp_recovery(self, throat: GalvasThroatState) -> float:
        """``Cp**`` at this throat: the table, or **exactly zero when the throat is choked**.

        *"The vertical portions of the speed lines are approximated through the assumption of
        ZERO STATIC PRESSURE RECOVERY in the vaned diffuser for the cases of vaned diffuser
        choke."* -- Galvas, TN D-7487, printed p.8. Published, parameter-free, and stated as an
        approximation by its own author.

        Otherwise :func:`~turbodesign.centrifugal.galvas_tables.cp_star_star`, whose
        :class:`GalvasRangeError` is allowed to propagate untouched. **This method must never
        catch it and never clamp to a table edge** -- outside the published axes there is no
        prediction, only an error (``docs/DO-NOT-FIT.md`` rule 7).
        """
        if throat.choked:
            return 0.0
        return cp_star_star(throat.mach, self.throat_blockage, self.area_ratio)

    def _exit_state(
        self,
        inlet: FlowState,
        throat: GalvasThroatState,
        mdot: float,
        fluid: Air,
        cp_recovery: float,
    ) -> FlowState:
        """Station 6 from the recovered static pressure plus 1-D continuity. No angle model."""
        g = fluid.gamma
        # Ambiguity (A): Cp = (p6 - p5)/(p5' - p5), the standard channel-diffuser definition.
        P6 = throat.P + cp_recovery * (throat.P0 - throat.P)
        V6 = _v_from_static_continuity(P6, inlet.T0, self.exit_area, mdot, fluid)
        T6 = inlet.T0 - V6 * V6 / (2.0 * fluid.cp)
        rho6 = P6 / (fluid.R * T6)
        Vm6 = mdot / (rho6 * self.annulus_area)
        if Vm6 > V6 * (1.0 + 1e-9):
            raise ValueError(
                f"{self.name}: the channel exit area A6 = {self.exit_area:.6f} m2 exceeds the "
                f"exit annulus {self.annulus_area:.6f} m2, so continuity demands a meridional "
                f"velocity ({Vm6:.2f} m/s) larger than the channel velocity ({V6:.2f} m/s). "
                f"The two areas describe the same station and cannot disagree like this -- see "
                f"ambiguity (C) in this module's docstring: `area_ratio` is A6/A5 with A6 the "
                f"CHANNEL exit area, not the exit annulus."
            )
        Vt6 = math.sqrt(max(V6 * V6 - Vm6 * Vm6, 0.0))
        P06 = P6 * (inlet.T0 / T6) ** (g / (g - 1.0))
        return state_from_totals(P06, inlet.T0, Vm6, Vt6, self.r4, self.b, fluid, s=0.0)

    def _loss_from_states(
        self,
        inlet: FlowState,
        throat: GalvasThroatState,
        exit_state: FlowState,
        fluid: Air,
    ) -> float:
        """Δh_VD = c_p·T3′·[(p6/p6′)^((γ−1)/γ) − (p6/p5′)^((γ−1)/γ)], J/kg.

        Galvas, NASA TN D-7487, printed **p.7**, **UNNUMBERED in the source** (it carries no
        equation number on the page). Written here exactly as printed, term for term, rather
        than in the algebraically equivalent ``c_p·(T6 − T6,is)`` form -- so that the code and
        the scan can be compared line by line. The identity is asserted by a test instead.

        ``T3′`` is the impeller-exit total temperature; every row between there and station 6 is
        stationary, so ``T3′ = inlet.T0`` exactly (docs/PHYSICS-RULES.md rule 2).
        """
        k = (fluid.gamma - 1.0) / fluid.gamma
        return (
            fluid.cp
            * inlet.T0
            * ((exit_state.P / exit_state.P0) ** k - (exit_state.P / throat.P0) ** k)
        )

    def loss(self, inlet: FlowState, mdot: float, fluid: Air) -> float:
        """Δh_VD in J/kg at this operating point. A DIAGNOSTIC: D1's exit state is fully
        determined by the table and continuity, so the loss is an output, never an input."""
        throat = self.throat_state(inlet, mdot, fluid)
        exit_state = self._exit_state(
            inlet, throat, mdot, fluid, cp_recovery=self.cp_recovery(throat)
        )
        return self._loss_from_states(inlet, throat, exit_state, fluid)

    def solve(self, inlet: FlowState, mdot: float, fluid: Air) -> FlowState:
        """The :class:`~turbodesign.centrifugal.diffusion.StationaryComponent` contract.

        T0 is conserved exactly (U = 0, no work) and the loss appears in P0 only.

        Above the throat's 1-D capacity this raises :class:`Choked`, the SAME decision the
        control takes at the same criterion (``findings/30`` §3 -- the choke test is held common
        so the bake-off contests the recovery law alone).
        ⚠️ **This is where D1 departs from Galvas's own use of ``Cp := 0``.** He does not stop at
        the choke point: he draws the vertical portion of the speed line THROUGH it by setting
        the recovery to zero. Our solver instead classifies the point as CHOKED and produces no
        state. ``Cp := 0`` is still implemented and still reachable
        (:meth:`cp_recovery` on a choked :meth:`throat_state`), but it does not currently draw a
        vertical speed line. **Declared, not hidden -- E2 may want the other behaviour.**
        """
        capacity = self.throat_capacity(inlet, fluid)
        if mdot > capacity:
            raise Choked(
                f"vaned diffuser GEOMETRIC THROAT, Galvas p.8 / Dixon Eq. (7.60) "
                f"(A5={self.throat_area:.6f} m2, B5={self.throat_blockage:.4f})",
                mdot,
                mdot_choke=capacity,
            )

        throat = self.throat_state(inlet, mdot, fluid)
        # GalvasRangeError propagates from here by design -- see cp_recovery's docstring.
        out = self._exit_state(inlet, throat, mdot, fluid, cp_recovery=self.cp_recovery(throat))

        if out.P0 > inlet.P0 * (1.0 + 1e-9):
            raise ValueError(
                f"{self.name} raised the absolute total pressure from {inlet.P0:.1f} to "
                f"{out.P0:.1f} Pa, i.e. Δh_VD < 0 and entropy fell. A stationary row cannot do "
                f"that. It means Cp** and the exit area are mutually inconsistent at this point "
                f"(Cp** -> 1 recovers to stagnation only at zero exit velocity). Reported, not "
                f"clamped."
            )
        return _with_entropy(out, inlet, fluid)


@dataclass(frozen=True)
class VanedDiffuserGalvasChoke(VanedDiffuser):
    """**D-GAL** — the control's vaned diffuser, but its CHOKE fed a Galvas throat blockage.

    A BAKE-OFF CANDIDATE for W3d (``plans/30``). Unlike **D1** (:class:`VanedDiffuserGalvas`,
    which rebuilds the whole recovery law and carries no exit angle), D-GAL is a **thin subclass
    of the control** that changes exactly ONE thing: the throat area that continuity and the
    Aungier choke-onset loss see. Every other loss (incidence, friction, loading), the Carter
    exit angle, the two cascade views and the whole of :meth:`VanedDiffuser.solve` are inherited
    BYTE-FOR-BYTE from the frozen control. The contest against D0 is therefore isolated to the
    choke mechanism alone.

    THE MODEL, in one line (Galvas 1973, NASA TN D-7487, printed **p.8**): reduce the effective
    throat area to ``A5·(1 − B5)`` and feed THAT to both the 1-D continuity capacity and the
    onset loss. Galvas states vaned-diffuser choke is predicted *"from one-dimensional continuity
    using the computed values of weight flow, total temperature, total pressure, AERODYNAMIC
    BLOCKAGE, and the geometric throat area"* (printed p.7-8). The control omits the blockage
    (``Cd = 1``); D-GAL restores Galvas's own blockage term.

    ``B5`` is Galvas's 1/7-power endwall displacement-thickness blockage, computed by
    :func:`galvas_throat_blockage` from the LIVE vaneless-space exit state (Galvas station 4 =
    this row's inlet) and the impeller exit radius ``r2`` (where the endwall boundary layer
    starts). It is **DERIVED, never chosen**: recomputed at every operating point from that
    point's own ``rho``, ``V``, ``alpha`` and ``T`` — so it adds **zero adjustable degrees of
    freedom** (``model-bakeoff`` §0, category 2). Its two flat-plate constants
    (``plate_c = 0.37``, ``re_exponent = 0.2``) live in ``coefficients.CANDIDATES`` (never
    ``FROZEN``) and are ``# UNVERIFIED`` — Galvas states the method but prints neither number.

    STATED VALIDITY (``galvas_throat_blockage``'s own docstring): the displacement-thickness law
    is a turbulent flat-plate development; Galvas's published ``BARR`` blockage axis runs
    0.02-0.12. A B5 outside that range is a stated-limit failure, reported as one (it is a
    property of the recovery table, not of this choke term, so nothing here raises on it — the
    caller checks and reports).

    ⚠️ **``r2`` is REQUIRED to derive B5.** It defaults to ``None`` only so this frozen subclass
    can extend the control's own defaulted-field tail; :meth:`galvas_blockage` raises if it was
    not supplied, rather than silently reducing to the control.
    """

    # Impeller exit radius, m -- where the vaneless-space endwall boundary layer starts, so
    # x = (r3 - r2)/cos(alpha) is the spiral path length B5 integrates over. REQUIRED for B5;
    # None only to satisfy the frozen-dataclass defaulted-tail rule (see class docstring).
    r2: Optional[float] = None
    name: str = "VanedDiffuserGalvasChoke"

    def galvas_blockage(self, inlet: FlowState, fluid: Air) -> float:
        """Galvas's throat blockage ``B5`` at this operating point (:func:`galvas_throat_blockage`).

        Derived from the LIVE inlet state (= Galvas station 4, the vane leading edge) and ``r2``.
        Never pinned -- see the module's ambiguity (D) and :func:`galvas_throat_blockage`.
        """
        if self.r2 is None:
            raise ValueError(
                "VanedDiffuserGalvasChoke needs r2 (impeller exit radius, m) to derive Galvas's "
                "throat blockage B5; it was not supplied."
            )
        return galvas_throat_blockage(inlet, self.r2, fluid)

    def effective_throat_area(self, inlet: FlowState, fluid: Air) -> Optional[float]:
        """``A5·(1 − B5)`` — the blocked throat continuity and the onset loss actually see.

        Galvas p.8 (see the class docstring for the notation ambiguity resolved in D1's favour:
        ``B5`` is a blockage FRACTION, so the effective area is ``A5·(1 − B5)``). ``None`` when
        no throat area is supplied (exactly as the control's :meth:`throat_capacity` returns
        ``None`` then)."""
        if self.throat_area is None:
            return None
        return self.throat_area * (1.0 - self.galvas_blockage(inlet, fluid))

    def throat_capacity(self, inlet: FlowState, fluid: Air) -> Optional[float]:
        """The control's :meth:`VanedDiffuser.throat_capacity`, but on the BLOCKED throat area.

            ṁ_max = A5·(1−B5)·ρ0·a0·[2/(γ+1)]^((γ+1)/(2(γ−1)))

        Galvas, TN D-7487 printed p.8 / Dixon & Hall Eq. (7.60) with a blocked area. A smaller
        effective area lowers the capacity, so the model chokes at a LOWER flow than the control
        -- choke advances, which is the whole point of the candidate. Same stagnation state and
        same 1-D criterion as the control; only the area differs."""
        A_eff = self.effective_throat_area(inlet, fluid)
        if A_eff is None:
            return None
        g = fluid.gamma
        rho0 = inlet.P0 / (fluid.R * inlet.T0)
        a0 = fluid.speed_of_sound(inlet.T0)
        return A_eff * rho0 * a0 * (2.0 / (g + 1.0)) ** ((g + 1.0) / (2.0 * (g - 1.0)))

    def _choke_loss(self, inlet: FlowState, mdot: float, fluid: Air) -> float:
        """The control's Aungier onset loss, but with the BLOCKED throat area in the ratio.

            Δh_ch = V_in²·(0.05·x + x⁷)/2,   x = onset_scale·(threshold − A5·(1−B5)/A*)

        Term-for-term identical to :meth:`VanedDiffuser._choke_loss` (same published Aungier
        coefficients) except that the geometric ``A_th`` is replaced by the effective
        ``A5·(1−B5)``. Because the onset is a 7th power, a small blockage that pushes
        ``A_eff/A*`` from ~1.08 down through 1.0 detonates the loss -- the mechanism W3d tests."""
        A_eff = self.effective_throat_area(inlet, fluid)
        if A_eff is None:
            return 0.0
        g = fluid.gamma
        rho0 = inlet.P0 / (fluid.R * inlet.T0)
        a0 = fluid.speed_of_sound(inlet.T0)
        A_star = (mdot / (rho0 * a0)) * ((g + 1.0) / 2.0) ** ((g + 1.0) / (2.0 * (g - 1.0)))
        x = self.choke_onset_scale * (self.choke_onset_threshold - A_eff / A_star)
        if x <= 0.0:
            return 0.0
        return inlet.V**2 * (self.choke_k_low * x + x**self.choke_high_power) / 2.0
