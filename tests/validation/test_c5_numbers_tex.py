"""Guard for the C5 (v3) "The Validation" companion's generated numbers.

Mirrors ``test_c4_numbers_tex.py``: the committed
``docs/paper/v3/tex/generated/c5-numbers.tex`` must equal a fresh regeneration from
``my_scripts/c5_numbers_tex.py`` (a LIVE re-solve of the M5 MIT leg). If the bake-off or transfer
result changes, or someone hand-edits the macro file, this fails -- so the companion can never quote
a stale number and can never type a raw literal.
"""

from __future__ import annotations

import importlib.util
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GEN = REPO / "my_scripts" / "c5_numbers_tex.py"
OUT = REPO / "docs" / "paper" / "v3" / "tex" / "generated" / "c5-numbers.tex"


def _load_generator():
    sys.path.insert(0, str(REPO / "my_scripts"))
    spec = importlib.util.spec_from_file_location("c5_numbers_tex", GEN)
    mod = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        spec.loader.exec_module(mod)
    return mod


def test_committed_c5_numbers_match_a_fresh_regeneration():
    mod = _load_generator()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fresh = mod.build()
    committed = OUT.read_text()
    assert committed == fresh, (
        "docs/paper/v3/tex/generated/c5-numbers.tex is stale or hand-edited. "
        "Regenerate: uv run python my_scripts/c5_numbers_tex.py"
    )


def test_every_macro_is_a_newcommand_no_bare_digit_leaks():
    for line in OUT.read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("%"):
            continue
        assert s.startswith("\\newcommand{"), f"unexpected non-macro line in c5-numbers.tex: {s!r}"
