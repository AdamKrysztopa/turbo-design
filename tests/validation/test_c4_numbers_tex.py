"""Guard for the C4 (v3) companion's generated numbers.

Mirrors ``test_paper_numbers_tex.py``: the committed
``docs/paper/v3/tex/generated/c4-numbers.tex`` must equal a fresh regeneration from
``my_scripts/c4_numbers_tex.py``. If the W3d bake-off record changes, or someone hand-edits the
macro file, this fails -- so the companion can never quote a stale number and can never type a raw
literal (every figure in C4 is one of these macros).
"""

from __future__ import annotations

import importlib.util
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GEN = REPO / "my_scripts" / "c4_numbers_tex.py"
OUT = REPO / "docs" / "paper" / "v3" / "tex" / "generated" / "c4-numbers.tex"


def _load_generator():
    sys.path.insert(0, str(REPO / "my_scripts"))
    spec = importlib.util.spec_from_file_location("c4_numbers_tex", GEN)
    mod = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        spec.loader.exec_module(mod)
    return mod


def test_committed_c4_numbers_match_a_fresh_regeneration():
    mod = _load_generator()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fresh = mod.build()
    committed = OUT.read_text()
    assert committed == fresh, (
        "docs/paper/v3/tex/generated/c4-numbers.tex is stale or hand-edited. "
        "Regenerate: uv run python my_scripts/c4_numbers_tex.py"
    )


def test_every_macro_is_a_newcommand_no_bare_digit_leaks():
    """Structural: the file is only comments and \\newcommand lines -- no stray text a companion
    could accidentally rely on as a typed number."""
    for line in OUT.read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("%"):
            continue
        assert s.startswith("\\newcommand{"), f"unexpected non-macro line in c4-numbers.tex: {s!r}"
