"""W3c §9 -- `frozen_scalar()` is a TYPE FIX that is also a REAL GUARD.

THE HOLE IT CLOSES. `coefficients.Coefficient` is
``Union[float, Tuple[Tuple[float, float], ...]]`` -- the union exists because a few entries
genuinely ARE tables (the real-gas ``cp(T)`` pairs). So every scalar dataclass field
defaulted straight from ``FROZEN[...]`` was statically a ``Coefficient``, not a ``float``:

    Cf: float = FROZEN["diffuser.egv.cf"]   # Coefficient is not assignable to float

Runtime was always correct, so this was a typing hole rather than a bug. Reported by the
maintainer from a Pylance diagnostic on ``ExitGuideVanes.Cf``.

WHY IT IS MORE THAN A CAST. Before this, wiring a scalar field to the ``cp(T)`` table would
have sailed through the annotation and produced nonsense somewhere far downstream, where it
would have been attributed to physics. Now it raises at the point of use, naming the key.
That is the test below that actually matters.

WHY IT LANDED WHEN IT DID. ``diffusion.py`` holds **D0, the W3c bake-off CONTROL**, which had
to stay byte-identical while D0 was being scored against D1. The fix was queued as
``plans/32`` §9 and applied only after the bake-off was adjudicated. Silencing an annotation
is never worth invalidating a controlled comparison.
"""

from __future__ import annotations

import pytest

from turbodesign.centrifugal.coefficients import FROZEN, frozen, frozen_scalar


def _tabulated_keys() -> list[str]:
    """Keys whose value is a TABLE, not a number. These are what the guard must reject."""
    return [k for k, v in FROZEN.items() if not isinstance(v, float)]


def test_it_returns_a_real_float_for_every_scalar_key():
    """The whole point: the returned type is `float`, not `Coefficient`."""
    scalars = [k for k, v in FROZEN.items() if isinstance(v, float)]
    assert scalars, "FROZEN has no scalar entries -- the ledger has changed shape"
    for key in scalars:
        value = frozen_scalar(key)
        assert type(value) is float
        assert value == FROZEN[key], f"{key}: frozen_scalar must not transform the value"


def test_it_refuses_a_tabulated_coefficient():
    """THE GUARD. A table wired into a scalar field must fail HERE, naming the key -- not
    silently downstream where the resulting nonsense looks like physics."""
    tables = _tabulated_keys()
    if not tables:
        pytest.skip("no tabulated entries in FROZEN at present")
    for key in tables:
        with pytest.raises(TypeError, match="TABLE"):
            frozen_scalar(key)


def test_a_typo_still_names_the_ledger():
    """`frozen_scalar` must not swallow `frozen`'s own error, which exists so a bad key points
    the reader at data/coefficients.md rather than at a bare KeyError."""
    with pytest.raises(KeyError, match="coefficients.md"):
        frozen_scalar("diffuser.vaned.this_key_does_not_exist")


def test_it_changes_no_value_anywhere_in_the_module():
    """§9 is a CATEGORY-1 TYPE FIX: no coefficient may move. Every key must return exactly
    what `frozen()` returns, bit for bit."""
    for key, value in FROZEN.items():
        if isinstance(value, float):
            assert frozen_scalar(key) == frozen(key) == value


def test_diffusion_no_longer_indexes_FROZEN_directly():
    """Structural: the module that triggered the diagnostic must route through the accessor,
    so a future edit cannot quietly reintroduce the untyped form."""
    from pathlib import Path

    src = Path(__file__).resolve().parents[2] / "turbodesign" / "centrifugal" / "diffusion.py"
    text = src.read_text()
    assert 'FROZEN["' not in text, (
        "diffusion.py indexes FROZEN directly again. Use frozen_scalar() so the field is "
        "typed float AND a tabulated entry fails loudly."
    )
    assert "frozen_scalar(" in text
