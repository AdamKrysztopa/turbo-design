"""THE FREEZE. The coefficient set is closed, and this test is what closes it.

**One coefficient set. All machines. No per-machine retuning.** (``docs/PHYSICS-RULES.md``.)
A meanline code with ~10 loss correlations plus a slip model has enough free parameters to hit
*any single design point* by tuning. The freeze -- not the fit -- is what makes the multi-machine
result in ``docs/centrifugal/21-prereg.md`` mean anything. After the commit that lands this file,
a coefficient change FAILS CI and INVALIDATES the pre-registration.

*** THIS TEST CONTAINS NO COEFFICIENT VALUES OF ITS OWN. ***

That is the whole design. It PARSES the values out of ``data/coefficients.md`` §10 and IMPORTS
them from ``turbodesign.centrifugal.coefficients``, then compares the two. If it carried its own
copy of the numbers it would be asserting that a copy equals a copy, and it would go on passing
while the thing it guards drifted underneath it. **This project has already shipped exactly that
bug**: a regression guard that duplicated the driver configuration it guarded was found passing at
``rel=1e-12`` while guarding a machine that no longer existed (``docs/paper/00-INDEX.md`` §6.3).
*Never duplicate configuration into a test -- import it.*

FOUR GUARDS, and each one can fail for a different reason:

1. ``test_every_ledger_value_matches_the_code`` -- the ledger and the code agree, byte-for-byte
   (``repr``-exact, not ``approx``: a coefficient is a documented decision, not a measurement).
2. ``test_no_undocumented_coefficient_exists_in_the_code`` -- every frozen key has a ledger row.
   **No undocumented knobs.** Eleven coefficients failed this the first time it was run -- the
   entire vaned-diffuser/EGV cascade, including Carter's ``m`` which sets the diffuser exit flow
   angle. They are documented now (``data/coefficients.md`` §3.5, §6b).
3. ``test_no_phantom_ledger_row_exists`` -- every ledger row has a live consumer in the code. A
   coefficient documented but not wired is dead weight with a citation.
4. ``test_no_unregistered_numeric_literal_in_the_physics_modules`` -- an AST sweep. A NEW empirical
   constant cannot be smuggled into a formula as a bare literal: it must be declared in ``FROZEN``
   and it must earn a ledger row before this suite goes green again.

WHAT GUARD 4 CANNOT CATCH, stated because a guard whose limits are unstated is a false comfort:
it allowlists the *structural* numbers (the 2 in ``2*pi*r``, the 0.5 in an arithmetic mean) and the
solver tolerances **by value**. A new coefficient that happens to equal one of those exact values --
say a fresh ``0.5`` -- would slip through. The allowlist is kept deliberately small so that hole
stays small. It is not a proof; it is a tripwire.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from turbodesign.centrifugal.coefficients import FROZEN

REPO = Path(__file__).resolve().parents[2]
LEDGER = REPO / "data" / "coefficients.md"
CENTRIFUGAL = REPO / "turbodesign" / "centrifugal"

# The modules that carry physics. A coefficient may not live anywhere else.
#
# ``candidates.py`` carries physics too (the R2 loss-channel experiment's candidate loss sets,
# docs/centrifugal/25-prereg-r2.md) and previously sat OUTSIDE this tuple -- neither this guard's
# AST literal sweep nor its ledger-parity guards could see Coppage's k=0.02 or the mixing probe's
# z_reference=25.0 (docs/paper/03-phase-b-findings.md §8b). Both constants now live in
# ``turbodesign.centrifugal.coefficients.CANDIDATES`` (a mapping kept separate from ``FROZEN``,
# so this file's ledger-parity guards below -- which only ever look at ``FROZEN`` -- are
# untouched); adding this path only extends the AST sweep (guard 4) to cover them.
PHYSICS_MODULES = (
    CENTRIFUGAL / "losses.py",
    CENTRIFUGAL / "slip.py",
    CENTRIFUGAL / "diffusion.py",
    CENTRIFUGAL / "state.py",
    CENTRIFUGAL / "candidates.py",
    # ``diffusion_candidates.py`` -- the W3c vaned-diffuser bake-off candidates (`plans/32` E1b).
    # D1 (Galvas 1973) declares NO coefficient of its own: every number it uses is either a
    # per-machine geometry input the caller supplies or one of the 120 values Galvas printed,
    # which live in ``galvas_tables.py``. Listing the path here is what MAKES that checkable --
    # guard 4 below now fails the moment a bare empirical literal appears in a candidate diffuser.
    CENTRIFUGAL / "diffusion_candidates.py",
)

# The machine-readable block in the ledger. Everything between these markers is the frozen set.
BEGIN = "<!-- BEGIN FROZEN SET -->"
END = "<!-- END FROZEN SET -->"


def _ledger_frozen_set() -> "dict[str, tuple[object, str]]":
    """Parse ``data/coefficients.md`` §10 -> {key: (value, the literal text as written)}.

    The text is kept alongside the value so the comparison can be byte-for-byte. ``0.004`` and
    ``4e-3`` are the same float and a DIFFERENT ledger entry; a ledger a reader cannot trust to
    say what the code says is not a ledger.
    """
    text = LEDGER.read_text()
    try:
        block = text.split(BEGIN, 1)[1].split(END, 1)[0]
    except IndexError:  # pragma: no cover - a missing block is a hard failure, not a skip
        raise AssertionError(
            f"{LEDGER} has no frozen-set block. The freeze is defined by that block; "
            f"without it there is nothing to freeze against."
        ) from None

    entries: "dict[str, tuple[object, str]]" = {}
    for raw in block.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "`", "<!--")):
            continue
        key, _, literal = line.partition(" = ")
        key, literal = key.strip(), literal.strip()
        if not key or not literal:
            raise AssertionError(f"{LEDGER} §10: cannot parse frozen-set line: {raw!r}")
        if key in entries:
            raise AssertionError(f"{LEDGER} §10: duplicate key {key!r}")
        entries[key] = (ast.literal_eval(literal), literal)
    if not entries:
        raise AssertionError(f"{LEDGER} §10: the frozen-set block is empty.")
    return entries


LEDGER_SET = _ledger_frozen_set()


@pytest.mark.parametrize("key", sorted(LEDGER_SET))
def test_every_ledger_value_matches_the_code(key: str) -> None:
    """The ledger says X; the code must say X, to the last bit and the last character."""
    value, literal = LEDGER_SET[key]
    assert key in FROZEN, (
        f"data/coefficients.md documents {key!r}, but turbodesign/centrifugal/coefficients.py "
        f"does not declare it. A ledger row with no code behind it documents nothing."
    )
    assert FROZEN[key] == value, (
        f"COEFFICIENT DRIFT on {key!r}: the ledger says {value!r}, the code says {FROZEN[key]!r}.\n"
        f"After the freeze, a coefficient change is a CI failure BY CONSTRUCTION and it "
        f"INVALIDATES the pre-registration in docs/centrifugal/21-prereg.md.\n"
        f"Failures are REPORTED, never tuned away. If this value genuinely must move, the "
        f"pre-registration must be re-declared -- it is not a test to be re-pinned."
    )
    assert repr(FROZEN[key]) == literal, (
        f"{key!r} is the same NUMBER in the ledger ({literal}) and the code "
        f"({FROZEN[key]!r}), but not the same TEXT. Write them identically -- a reader must be "
        f"able to diff the ledger against the code by eye."
    )


def test_no_undocumented_coefficient_exists_in_the_code() -> None:
    """NO UNDOCUMENTED KNOBS. Every frozen coefficient has a ledger row.

    This guard has already earned its keep: on its first run it found ELEVEN coefficients with no
    ledger row at all -- the vaned diffuser's and EGV's friction and incidence coefficients, the
    diffuser's reuse of Aungier's choke constants at a different station, the real-gas cp table,
    Sutherland's constants, and **Carter's m = 0.26, which sets the diffuser exit flow angle**.
    The rule "every empirical coefficient cites its source" was being enforced on the impeller and
    not on the diffuser, and nothing could see the difference.
    """
    undocumented = sorted(set(FROZEN) - set(LEDGER_SET))
    assert not undocumented, (
        "These coefficients exist in the code with NO ROW IN data/coefficients.md:\n  "
        + "\n  ".join(undocumented)
        + "\n\nNo magic numbers. Every empirical coefficient cites its source (author, year, "
        "equation), or is marked # UNVERIFIED. Add the row -- with its provenance -- before "
        "adding the number."
    )


def test_no_phantom_ledger_row_exists() -> None:
    """Every documented coefficient is actually declared in the code.

    A coefficient the ledger documents but the code does not carry is not conservative -- it is a
    citation with nothing behind it, and it makes the ledger a work of fiction in exactly the place
    a reader would trust it most.
    """
    phantom = sorted(set(LEDGER_SET) - set(FROZEN))
    assert not phantom, (
        "data/coefficients.md documents coefficients that the code does not declare:\n  "
        + "\n  ".join(phantom)
    )


@pytest.mark.parametrize("key", sorted(FROZEN))
def test_every_frozen_coefficient_has_a_consumer(key: str) -> None:
    """A frozen coefficient that nothing reads is dead weight with a citation.

    ``data/coefficients.md`` calls this a PHANTOM: a coefficient that *cannot affect the answer at
    all* because its driving term is identically zero. This project has found EIGHT bugs of the
    class "a term that cannot fire cannot be caught being wrong". This guard is weaker -- it only
    proves the key is *referenced* -- but a key referenced nowhere is a phantom for certain.
    """
    referenced = any(
        repr(key) in path.read_text() or f'"{key}"' in path.read_text() for path in PHYSICS_MODULES
    )
    assert referenced, (
        f"{key!r} is frozen and documented, but NOTHING IN THE PHYSICS MODULES READS IT. "
        f"Either wire it or retire it -- a coefficient with no consumer cannot be validated, "
        f"and cannot be caught being wrong."
    )


# --------------------------------------------------------------------------------------------
# Guard 4: nothing sneaks in as a bare literal.

# Structural numbers -- ALGEBRA, NOT PHYSICS. The 2 in 2*pi*r, the 0.5 in an arithmetic mean, the
# 4 in D/4, the exponents of exact identities, a percent conversion. Citing these would be noise.
#
# 8 is here for ONE reason, and it is the reason this whole guard exists: it is the DENOMINATOR of
# Oh, Yoon & Chung (1997) Table 6's skin-friction velocity average,
# W_bar = (V_1t + V_2 + W_1t + 2*W_1h + 3*W_2)/8 -- and 1+1+1+2+3 = 8 EXACTLY. It is the sum of the
# weights above it, i.e. the NORMALISER, which is algebra, not physics. (The form it replaced,
# Kovar et al. 2021 Eq. (33), summed its weights to 2 over a denominator of 4 and was therefore not
# a mean at all. If this number ever stops equalling the sum of the weights beside it, the loss is
# broken again -- see docs/centrifugal/45-jansen-skinfriction-fix.md.)
_STRUCTURAL = {0, 1, 2, 3, 4, 8, 0.5, 100.0}

# Solver tolerances and iteration counts -- they set how PRECISELY the model answers, not WHAT it
# answers (data/coefficients.md §7: "Numerics, not physics ... No tunable coefficient lives here").
_NUMERICS = {1e-12, 1e-10, 1e-9, 1e-8, 1e-6, 1.05, 50, 64, 200, 300}

# Per-machine geometry defaults a caller is expected to populate -- they vary by machine BY
# CONSTRUCTION, which is the opposite of a frozen coefficient.
_GEOMETRY_DEFAULTS = {90.0}

_ALLOWED = _STRUCTURAL | _NUMERICS | _GEOMETRY_DEFAULTS


@pytest.mark.parametrize("path", PHYSICS_MODULES, ids=lambda p: p.name)
def test_no_unregistered_numeric_literal_in_the_physics_modules(path: Path) -> None:
    """An empirical constant may not enter a formula as a bare literal.

    It must be declared in ``FROZEN`` (which forces a key) and documented in the ledger (which
    forces a source). That is the entire chain of custody, and this is the link that makes it
    unavoidable rather than merely conventional.
    """
    tree = ast.parse(path.read_text(), filename=str(path))
    offenders = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant):
            continue
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            continue
        if node.value in _ALLOWED:
            continue
        offenders.append((node.lineno, node.value))

    assert not offenders, (
        f"Unregistered numeric literal(s) in {path.name}:\n  "
        + "\n  ".join(f"line {ln}: {v!r}" for ln, v in offenders)
        + "\n\nIf it is an EMPIRICAL COEFFICIENT: declare it in "
        "turbodesign/centrifugal/coefficients.py and give it a row in data/coefficients.md "
        "(author, year, equation -- or `# UNVERIFIED`).\n"
        "If it is STRUCTURAL (algebra) or a SOLVER TOLERANCE: add it to this test's allowlist, "
        "with the one-line justification the other entries carry.\n"
        "There is no third option. A number in a formula with no source is the defect this "
        "project exists to stop shipping."
    )
