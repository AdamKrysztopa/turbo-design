"""GUARD: the IoU envelope metric.

    my_scripts/figures/_figv2_style.py :: polygon_area, polygon_intersection_area,
                                          iou, normalise_to_bbox, hull_iou

IoU is the scalar error the W3c envelope figure reports for a measured-vs-model hull
pair. It is worth having BECAUSE it punishes both failure directions at once:

  * UNDER-COVERAGE -- the model hull is smaller than the measured one, i.e. the model
    refuses operating points the rig actually reached; and
  * OVER-REACH -- the model hull extends into a region the rig never visited.

An area RATIO cannot see either one: a model hull of exactly the right area sitting in
entirely the wrong place scores 1.00 on an area ratio and 0.00 here. That is the whole
reason the metric is IoU and not a droop-deficit column.

Every case below is ANALYTIC -- the expected value is derived by hand from unit squares,
not read off a previous run. A test whose expectation came from the code it tests guards
nothing.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts" / "figures"))

from _figv2_style import (  # noqa: E402
    convex_hull,
    hull_iou,
    iou,
    normalise_to_bbox,
    polygon_area,
    polygon_intersection_area,
)

UNIT = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]


def _shift(poly, dx, dy):
    return [(x + dx, y + dy) for x, y in poly]


def _scale(poly, sx, sy):
    return [(x * sx, y * sy) for x, y in poly]


# ----------------------------------------------------------------- areas


def test_polygon_area_unit_square():
    assert polygon_area(UNIT) == pytest.approx(1.0)


def test_polygon_area_is_orientation_blind():
    """A hull handed over clockwise is the same region as one handed over anticlockwise."""
    assert polygon_area(list(reversed(UNIT))) == pytest.approx(1.0)


def test_polygon_area_triangle():
    assert polygon_area([(0.0, 0.0), (2.0, 0.0), (0.0, 3.0)]) == pytest.approx(3.0)


# ----------------------------------------------------------------- intersection


def test_intersection_of_identical_squares_is_the_square():
    assert polygon_intersection_area(UNIT, UNIT) == pytest.approx(1.0)


def test_intersection_of_disjoint_squares_is_zero():
    assert polygon_intersection_area(UNIT, _shift(UNIT, 5.0, 0.0)) == pytest.approx(0.0)


def test_intersection_half_overlap():
    """Square vs the same square shifted half its width: overlap is 1/2 by hand."""
    assert polygon_intersection_area(UNIT, _shift(UNIT, 0.5, 0.0)) == pytest.approx(0.5)


# ----------------------------------------------------------------- IoU, analytic


def test_iou_identical_is_exactly_one():
    assert iou(UNIT, UNIT) == pytest.approx(1.0, abs=1e-12)


def test_iou_disjoint_is_zero():
    assert iou(UNIT, _shift(UNIT, 3.0, 3.0)) == 0.0


def test_iou_half_shifted_square_is_one_third():
    """Intersection 1/2, union 2 - 1/2 = 3/2, so IoU = 1/3 EXACTLY."""
    assert iou(UNIT, _shift(UNIT, 0.5, 0.0)) == pytest.approx(1.0 / 3.0, abs=1e-12)


def test_iou_nested_squares_is_one_quarter():
    """Side 1 fully inside side 2: intersection 1, union 4, IoU = 1/4 EXACTLY."""
    big = _scale(UNIT, 2.0, 2.0)
    small = _shift(UNIT, 0.5, 0.5)
    assert iou(big, small) == pytest.approx(0.25, abs=1e-12)


def test_iou_is_symmetric():
    a = [(0.0, 0.0), (3.0, 0.2), (2.4, 2.0), (0.3, 1.7)]
    b = [(1.0, 0.5), (4.0, 0.4), (3.5, 2.6), (0.9, 2.2)]
    assert iou(a, b) == pytest.approx(iou(b, a), abs=1e-12)


def test_iou_equal_area_wrong_place_scores_badly():
    """THE POINT OF THE METRIC. An area ratio would call this a perfect match."""
    displaced = _shift(UNIT, 0.9, 0.0)
    assert polygon_area(displaced) == pytest.approx(polygon_area(UNIT))
    assert iou(UNIT, displaced) < 0.10


# ----------------------------------------------------------------- invariance


def test_iou_invariant_under_uniform_scaling_of_both():
    a = [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)]
    b = _shift(a, 0.7, 0.3)
    base = iou(a, b)
    assert iou(_scale(a, 10.0, 10.0), _scale(b, 10.0, 10.0)) == pytest.approx(base, abs=1e-12)


def test_iou_invariant_under_single_axis_scaling_of_both():
    """THE AXIS TRAP, tested directly: kg/s -> lbm/s rescales x for BOTH hulls.

    Areas -- intersection and union alike -- pick up the same factor, so the ratio is
    untouched. This is the property that makes the reported number reproducible by a
    reader working in the other unit system.
    """
    a = [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)]
    b = _shift(a, 0.7, 0.3)
    base = iou(a, b)
    assert iou(_scale(a, 2.20462, 1.0), _scale(b, 2.20462, 1.0)) == pytest.approx(base, abs=1e-12)


def test_hull_iou_invariant_under_single_axis_scaling_of_both():
    """Same trap, through the figure's own entry point (hull + bbox normalisation)."""
    meas = [(1.0, 2.0), (2.0, 2.1), (2.0, 2.6), (1.2, 2.5), (1.5, 2.3)]
    mod = [(1.3, 2.05), (2.2, 2.2), (2.1, 2.55), (1.4, 2.45)]
    base = hull_iou(meas, mod)
    assert base > 0.0
    scaled = hull_iou(_scale(meas, 2.20462, 1.0), _scale(mod, 2.20462, 1.0))
    assert scaled == pytest.approx(base, abs=1e-12)


def test_normalise_to_bbox_maps_the_reference_onto_the_unit_square():
    meas = [(1.0, 2.0), (3.0, 2.0), (3.0, 2.5), (1.0, 2.5)]
    out = normalise_to_bbox(meas, meas)
    xs = [p[0] for p in out]
    ys = [p[1] for p in out]
    assert (min(xs), max(xs), min(ys), max(ys)) == pytest.approx((0.0, 1.0, 0.0, 1.0))


def test_normalisation_does_not_change_the_value_it_only_fixes_the_frame():
    """Honest statement of what the normalisation buys.

    IoU is already invariant under any common affine map, so normalising both hulls into
    the MEASURED hull's bounding box cannot move the number. It is a reproducibility and
    presentation guarantee -- the frame is pinned to the data, not to the plotting units
    -- NOT a correction. If this ever fails, the normalisation has stopped being common
    to both polygons, which would be a bug.
    """
    meas = [(1.0, 2.0), (2.0, 2.1), (2.0, 2.6), (1.2, 2.5)]
    mod = [(1.3, 2.05), (2.2, 2.2), (2.1, 2.55), (1.4, 2.45)]
    raw = iou(convex_hull(meas), convex_hull(mod))
    assert hull_iou(meas, mod) == pytest.approx(raw, abs=1e-12)


# ----------------------------------------------------------------- degeneracy


def test_collinear_input_does_not_crash():
    line = [(0.0, 0.0), (1.0, 1.0), (2.0, 2.0)]
    assert polygon_area(line) == pytest.approx(0.0)
    assert iou(line, line) == 0.0
    assert iou(UNIT, line) == 0.0
    assert hull_iou(line, line) == 0.0


def test_single_point_and_empty_input_do_not_crash():
    assert iou([], []) == 0.0
    assert iou([(1.0, 1.0)], [(1.0, 1.0)]) == 0.0
    assert hull_iou([(1.0, 1.0)], UNIT) == 0.0
    assert polygon_intersection_area([], UNIT) == 0.0


def test_hull_iou_with_a_degenerate_measured_frame_does_not_crash():
    """A speedline whose measured points share one TPR gives a zero-height bbox."""
    flat = [(1.0, 2.0), (2.0, 2.0), (3.0, 2.0)]
    mod = [(1.0, 2.0), (2.0, 2.1), (3.0, 2.0)]
    assert hull_iou(flat, mod) == 0.0


def test_iou_is_bounded():
    a = [(0.0, 0.0), (4.0, 0.0), (4.0, 3.0), (0.0, 3.0)]
    b = [(1.0, 1.0), (9.0, 0.5), (7.0, 4.0), (0.5, 2.0)]
    v = iou(a, b)
    assert 0.0 <= v <= 1.0
