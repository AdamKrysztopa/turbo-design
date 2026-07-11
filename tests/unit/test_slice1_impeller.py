"""Slice 1 -- tracer bullet: a rothalpy-consistent isentropic impeller.

The whole diagnosis, proved or refuted, in one slice.

turbodesign's compressor path assumes P0R2,ideal = P0R1 (compressor_math.py:246), which
is true ONLY when U1 == U2 -- i.e. for an axial machine. For HECC that discards a factor
of ~2.78 in relative total pressure and collapses the impeller pressure ratio.

Geometry is NASA's own, from Appendix C of NASA/CR-2014-218114/REV1 (Design-Intent Hot).
Targets are derived from those coordinates, not guessed.
"""

import math

import pytest

from turbodesign.centrifugal import Air, Impeller, InletState, MeridionalPath, Stage

# NASA HECC, Medic et al. Table 2 (SI)
R2 = 0.21581  # impeller exit radius, m
B2_NASA = 0.01547  # exit blade height, m (0.609 in)
RPM = 21789.0
MDOT = 4.9269  # inlet corrected, kg/s (Table A.4a design point)
BETA2B = -37.5  # backsweep, deg (negative = backswept)
N_BLADES = 15


@pytest.fixture(scope="module")
def path(data_dir):
    return MeridionalPath.from_csv(
        data_dir / "hecc" / "flowpath_hub.csv",
        data_dir / "hecc" / "flowpath_shroud.csv",
    )


@pytest.fixture(scope="module")
def op(path):
    """Isentropic impeller: NO slip, NO losses. The thinnest possible whole machine."""
    stage = Stage(
        path=path,
        impeller=Impeller(n_blades=N_BLADES, backsweep_deg=BETA2B, r_te=R2),
        diffuser=None,
        slip=None,
        losses=None,
        fluid=Air(),
    )
    return stage.solve(mdot=MDOT, rpm=RPM, inlet=InletState(P0=101325.0, T0=288.15))


# ---------------------------------------------------------------- the tracer bullet


def test_isentropic_impeller_recovers_the_rothalpy_consistent_pressure_rise(op):
    """THE test. turbodesign returns PR ~1.90 here; correct physics gives ~6.73.

    Same work input either way. The difference is entirely the discarded P0R term.
    """
    assert op.PR == pytest.approx(6.726, rel=0.02)
    assert op.PR > 5.0, "if PR is ~1.9, the P0R2,is = P0R1 bug is still present"


def test_the_discarded_pressure_term_is_recovered(op):
    """P0R2,is / P0R1 must NOT be 1.0. turbodesign assumes exactly 1.0."""
    ratio = op.stations.impeller_te.P0R_is / op.stations.impeller_le.P0R
    assert ratio == pytest.approx(2.778, rel=0.01)
    assert ratio > 2.0


# ---------------------------------------------------------------- geometry guards
# These would have caught the original b2 = 0 bug on day one.


def test_impeller_exit_area_equals_2_pi_r_b(path):
    """area = 2*pi*r*b -- ONE formula, valid at any meridional inclination.

    The original geometry encoded 1.63e-4 m^2 here: 129x too small, because hub and
    shroud were forced to the same x, setting b2 = 0.
    """
    area = path.station_at_radius(R2).area
    assert area == pytest.approx(2 * math.pi * R2 * B2_NASA, rel=0.02)


def test_exit_blade_height_is_measured_along_x(path):
    """At a RADIAL station, b2 spans x -- not r. Hub and shroud share the radius."""
    st = path.station_at_radius(R2)
    assert st.b == pytest.approx(B2_NASA, abs=0.001)
    assert abs(st.r_hub - st.r_shroud) < 0.001, "hub and shroud must share the radius"
    assert abs(st.x_hub - st.x_shroud) == pytest.approx(B2_NASA, abs=0.001)


def test_area_is_positive_when_the_cut_has_decreasing_x(path):
    """The natural radial-exit ordering (shroud at smaller x than hub).

    flow_math.compute_streamline_areas returns a NEGATIVE area for this case.
    """
    st = path.station_at_radius(R2)
    assert st.x_shroud < st.x_hub, "shroud sits upstream of hub at a radial exit"
    assert st.area > 0


def test_meridional_inclination_is_radial_at_the_exit(path):
    """phi = 90 deg at the impeller exit. Upstream fakes this with a 1e6 curvature hack."""
    assert math.degrees(path.station_at_radius(R2).phi) == pytest.approx(90.0, abs=15.0)


# ---------------------------------------------------------------- physics invariants


def test_rothalpy_is_conserved_across_the_impeller(op):
    """I = h + W^2/2 - U^2/2. The -U^2/2 term vanishes only when U is constant."""
    le, te = op.stations.impeller_le, op.stations.impeller_te
    assert te.rothalpy == pytest.approx(le.rothalpy, rel=1e-9)


def test_blade_speed_differs_between_inlet_and_exit(op):
    """U1 != U2 is the whole point. If these are equal the case is degenerate."""
    le, te = op.stations.impeller_le, op.stations.impeller_te
    assert te.U == pytest.approx(492.4, abs=1.0)
    assert te.U / le.U > 2.0


def test_meridional_velocity_decomposition(op):
    """Vm^2 == Vx^2 + Vr^2.

    compressor_math.py:261 uses Vr = W*sin(phi) instead of Vm*sin(phi), so V
    double-counts the tangential component. Invisible at phi=0; catastrophic at phi=90.
    """
    for st in op.stations:
        assert st.Vm**2 == pytest.approx(st.Vx**2 + st.Vr**2, rel=1e-9)


def test_exit_flow_coefficient_is_physical(op):
    """Cm2/U2 ~ 0.15-0.30. With b2 = 0 this would need Cm2 = 11,042 m/s."""
    te = op.stations.impeller_te
    assert 0.15 < te.Vm / te.U < 0.30


def test_no_slip_means_the_work_factor_is_too_high(op):
    """Perfect blade guidance -> psi = 0.865. Physically impossible; NASA measures 0.81.

    Slice 2 adds slip and brings this down. This test pins the BEFORE state so the
    slip cycle has something to move.
    """
    assert op.psi == pytest.approx(0.8645, rel=0.02)


def test_entropy_does_not_decrease(op):
    """Isentropic here, so it must not RISE either."""
    le, te = op.stations.impeller_le, op.stations.impeller_te
    assert te.s == pytest.approx(le.s, abs=1e-6)
