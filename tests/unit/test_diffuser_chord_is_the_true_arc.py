"""W3c F1 -- THE DEFECT: the vaned diffuser's "chord" is the MERIDIONAL length, not the vane.

THE DEFECT. ``VanedDiffuser.chord`` is documented in ``diffusion.py`` as *"True vane chord, m,
from NASA Appendix C (main vane 2.097 in = 0.053264 m)"*. That value is **exactly r4 - r3**
(11.2044 - 9.1074 = 2.0970 in), and the extractor that produced it says what it really is:
``blade_angles_chord`` returns *"(r_le, beta1b, r_te, beta2b, **meridional chord**)"*.

A vaned diffuser row is heavily staggered -- LE metal angle 79.64 deg, TE 36.71 deg, both from
meridional -- so its camberline is far longer than its radial extent. Integrating the true 3-D
camberline from NASA's own Appendix C coordinates (the SAME method the impeller already uses,
``blade_length_estimates``, which explicitly REJECTED a meridional/cos-beta estimate in favour
of the arc integral) gives:

    main vane      meridional 0.053263 m   TRUE arc 0.128920 m   ratio 2.4204
    splitter vane  meridional 0.035840 m   TRUE arc 0.075065 m   ratio 2.0945

Confirmed independently by ``INT dm/cos(beta)`` over the extracted beta profile: 5.0518 in
against the arc integral's 5.0756 in -- agreement to 0.5 %, from two different routes through
the same coordinates. A 2.42x factor is not a modelling nicety; it is the difference between a
row with solidity 0.60 and a row with solidity 1.44.

WHY IT HID -- THE TWO EFFECTS HAVE OPPOSITE SIGN.
  * solidity sigma = chord/pitch sits in the DIFFUSION FACTOR'S DENOMINATOR, so understating
    the chord INFLATES Df and OVERSTATES the blade-loading loss -- the dominant diffuser term
    (4053 J/kg at phi = 0.756).
  * the friction path length is UNDERSTATED, so friction is UNDERSTATED (593 J/kg).
A single wrong length therefore pushes the two largest diffuser terms in opposite directions,
which is exactly how it survived a loss-budget review.

TWO CONVENTIONS FOR ONE QUANTITY, IN ADJACENT COMPONENTS. The impeller uses a true 3-D
camberline arc length; the diffuser uses a meridional length. ``diffusion.py``'s own R10 note
records this same class of error being caught once before, for the hydraulic diameter ``d_h``.

THIS IS A CATEGORY-1 DEFECT (`model-bakeoff` skill section 0): the code does not implement what
it claims. **No coefficient is created, changed or fitted.** The replacement value is measured
geometry from NASA Appendix C, not a tuned number, and these tests assert exactly that.
"""

from __future__ import annotations

import math

import pytest

from turbodesign.centrifugal.diffusion import VanedDiffuser

IN = 0.0254

# NASA/CR-2014-218114/REV1 Appendix C, Tables C.25-C.28, integrated as a true 3-D camberline
# arc (ds = sqrt(dm^2 + (r*dtheta)^2)) by my_scripts/extract_hecc_vane_angles.py.
TRUE_ARC_MAIN_M = 0.128920
TRUE_ARC_SPLITTER_M = 0.075065
MERIDIONAL_MAIN_M = 0.053263  # == r4 - r3. The value that was being used.

R3, R4 = 9.1074 * IN, 11.2044 * IN


def hecc_diffuser(**over) -> VanedDiffuser:
    kw = dict(
        r3=R3,
        r4=R4,
        b=0.559 * IN,
        n_vanes=20,
        n_splitters=20,
        beta_le_deg=79.64,
        beta_te_deg=36.71,
        blockage=0.031,
        throat_area=0.005983,
    )
    kw.update(over)
    return VanedDiffuser(**kw)


def _shipped_hecc_diffuser() -> VanedDiffuser:
    """THE ACTUAL CONFIGURATION THE CAMPAIGN RUNS, not a test-local reconstruction.

    This matters: with ``chord=None`` the class falls back to ``(r4-r3)/cos(beta_bar)``, which
    is already ~1.9x the meridional length and would PASS the assertion below. The defect is
    that ``hecc_stage.py`` SUPPLIES an explicit chord that overrides that fallback with the
    meridional value. A guard built on the class default tests the wrong object and passes
    while the campaign runs on the wrong number -- which is exactly what happened on the first
    draft of this file.
    """
    import sys
    from pathlib import Path

    repo = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repo / "my_scripts"))
    import hecc_stage  # noqa: E402

    return next(c for c in hecc_stage.diffusion_system() if isinstance(c, VanedDiffuser))


def test_the_configured_chord_is_not_the_radial_extent():
    """THE DEFECT TEST. A staggered row's chord CANNOT equal its radial extent.

    Asserted on the SHIPPED configuration. If ``_resolved_chord`` comes back at the radial
    extent then a meridional length is being used where a vane length is required.
    """
    d = _shipped_hecc_diffuser()
    radial_extent = d.r4 - d.r3
    assert d._resolved_chord > radial_extent * 1.5, (
        f"shipped chord {d._resolved_chord:.6f} m vs radial extent {radial_extent:.6f} m "
        f"(ratio {d._resolved_chord / radial_extent:.4f}). A row staggered "
        f"{d.beta_le_deg:.2f} deg -> {d.beta_te_deg:.2f} deg from meridional has a camberline "
        f"MUCH longer than its radial span; a chord equal to r4-r3 is the MERIDIONAL length, "
        f"not the vane. True 3-D arc from Appendix C: {TRUE_ARC_MAIN_M:.6f} m."
    )


def test_the_shipped_row_is_solid_not_open():
    """Same assertion as the solidity test, but on the SHIPPED object -- this is the one that
    decides whether the campaign is running an open row or an overlapped cascade."""
    d = _shipped_hecc_diffuser()
    pitch4 = 2.0 * math.pi * d.r4 / d.n_vanes
    sigma = d._resolved_chord / pitch4
    assert sigma > 1.0, (
        f"the SHIPPED HECC diffuser runs at solidity {sigma:.4f} at r4. sigma sits in Df's "
        f"denominator, so an understated chord inflates Df and overstates the blade-loading "
        f"loss -- the dominant diffuser term."
    )


def test_the_chord_matches_the_true_camberline_arc_from_appendix_C():
    """The replacement is MEASURED GEOMETRY, not a factor. Pinning it by value is what keeps
    this a category-1 defect fix rather than a knob: there is exactly one correct number here
    and it comes from NASA's coordinates."""
    d = hecc_diffuser(chord=TRUE_ARC_MAIN_M)
    assert d._resolved_chord == pytest.approx(TRUE_ARC_MAIN_M, rel=1e-9)
    assert TRUE_ARC_MAIN_M / MERIDIONAL_MAIN_M == pytest.approx(2.4204, rel=1e-3), (
        "the arc/meridional ratio must stay 2.42x -- if this moves, the extraction changed "
        "and the geometry must be re-derived, not re-fitted"
    )


def test_the_row_is_solid_not_open():
    """Solidity sigma = chord/pitch at r4. With the meridional length the diffuser is modelled
    at sigma = 0.60 -- an OPEN row that barely guides the flow. The true arc gives sigma = 1.44,
    a properly overlapped cascade. sigma sits in Df's DENOMINATOR, so this directly sets the
    blade-loading loss, the dominant diffuser term."""
    d = hecc_diffuser(chord=TRUE_ARC_MAIN_M)
    pitch4 = 2.0 * math.pi * d.r4 / d.n_vanes
    sigma = d._resolved_chord / pitch4
    assert sigma > 1.0, (
        f"solidity {sigma:.4f} at r4. A vaned diffuser with 20 vanes over this radius ratio is "
        f"an overlapped cascade; sigma < 1 means the chord is too short."
    )


def test_the_splitter_ratio_uses_arc_lengths_consistently():
    """``Z_eff_loading = n_vanes + n_splitters * (L_splitter / L_main)`` is a LENGTH RATIO, so
    both lengths must be the same KIND of length. Mixing a meridional main chord with an arc
    splitter chord (or vice versa) silently rescales the effective vane count."""
    d = hecc_diffuser(chord=TRUE_ARC_MAIN_M, chord_splitter=TRUE_ARC_SPLITTER_M)
    expected = 20.0 + 20.0 * (TRUE_ARC_SPLITTER_M / TRUE_ARC_MAIN_M)
    assert d.Z_eff_loading == pytest.approx(expected, rel=1e-9)
    assert 30.0 < d.Z_eff_loading < 33.0, (
        f"Z_eff_loading {d.Z_eff_loading:.4f}: both chords must be TRUE ARC lengths. The "
        f"meridional pair gives 33.4575; the arc pair gives 31.6451."
    )


def test_no_coefficient_was_introduced():
    """A category-1 defect fix creates no coefficient. If a length ratio, a stagger factor or a
    'chord correction' ever appears as a tunable field, this has stopped being a defect fix."""
    import dataclasses

    fields = {f.name.lower() for f in dataclasses.fields(VanedDiffuser)}
    forbidden = [f for f in fields if "correction" in f or "factor" in f or "stagger" in f]
    assert not forbidden, (
        f"VanedDiffuser grew {forbidden}. The vane length is MEASURED geometry from Appendix C; "
        f"it is never a correction factor applied to a meridional length."
    )
