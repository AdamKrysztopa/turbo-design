"""THE NUMBERS GUARD. Every number in the paper must resolve to a canonical source.

    uv run pytest tests/validation/test_paper_numbers.py -q -m validation

WHY
----------------------------------------------------------------------------------------
This project's single most-repeated defect is A NUMBER THAT WAS TRANSCRIBED INSTEAD OF
COMPUTED. It has now happened at least EIGHT times, including:

  * a BLOCKING geometry gate that re-solved every machine and then scored its verdict
    against three hand-transcribed constants;
  * `CURRENT-NUMBERS.md`'s OWN GENERATOR hard-coding three pressure numbers as prose, so
    the output guard could not see them go stale -- the defect class, inside the thing
    built to prevent it;
  * a prediction scored CONFIRMED from a proxy instead of the stated quantity;
  * `f_c` values read off the WRONG OPERATING POINT of a multi-point solve.

`tests/validation/test_current_numbers.py` guards the CANONICAL DOCUMENT: it re-solves
every machine and fails if `docs/paper/CURRENT-NUMBERS.md` drifted by a digit. But nothing
guarded THE PROSE THAT QUOTES IT. A paper written by nine agents fanning out over these
documents is a NINE-FOLD MULTIPLIER on exactly that failure.

    test_current_numbers.py:  the canonical document == a fresh re-solve.
    test_paper_numbers.py:    the paper == the canonical document.

HOW
----------------------------------------------------------------------------------------
Every numeric literal in a GUARDED paper source must resolve to one of:

  1. a number present in `docs/paper/CURRENT-NUMBERS.md` (rounding-aware: the paper may
     quote 4.94 where the canonical file carries 4.94243084970581); or
  2. an explicit entry in ALLOWLIST below -- which EVERY entry must justify with a real
     source (author/year/table/equation, a report number, or the script that emits it).
     `test_allowlist_entries_cite_a_source` fails on an unsourced entry: an allowlist
     without provenance is the defect this file exists to catch, wearing a badge.

Numbers that are structurally not quantities -- code line references, section numbers,
report designations (TM-75232), years, git hashes -- are stripped by the tokenizer, not
allowlisted.

HISTORY IS NOT STALENESS
----------------------------------------------------------------------------------------
A dated record of what an experiment measured AT THE TIME is not a stale number; it is the
record, and rewriting it to today's value would destroy it. Two mechanisms keep that
distinction honest and VISIBLE IN THE DOCUMENT (so a paper-writing agent sees it too):

  * whole-file ROLES (below): a RECORD is an append-only log, not a status report, and
    must SAY SO in a banner that this test checks for;
  * `<!-- numbers:exempt START -- reason -->` ... `<!-- numbers:exempt END -->`
    regions inside a GUARDED document, for a section that narrates superseded values.

DEFAULT IS GUARDED. A new file dropped into `docs/paper/` -- including every `.tex`
section of the paper itself -- is guarded until somebody classifies it otherwise.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

# ⚠️ DELIBERATELY **NOT** `pytestmark = pytest.mark.validation`.
#
# `tests/conftest.py` SKIPS every `validation`-marked test unless `-m validation` is passed.
# Marking this guard therefore makes it VANISH from `uv run pytest` AND from
# `uv run pytest tests/validation/` -- it reports green by never running. That is precisely the
# bug conftest's own docstring records ("A guard that does not run is not a guard"), and it is
# this project's signature defect class one level up: A TEST THAT CANNOT FIRE CANNOT CATCH
# ANYTHING BEING WRONG.
#
# Verified empirically: with the marker, `pytest tests/validation/` reported
# `SKIPPED [7] tests/validation/test_paper_numbers.py`. Without it, the 7 tests run.
# The two sibling guards -- `test_current_numbers.py` (the output guard) and
# `test_frozen_coefficients.py` (the ledger guard) -- carry no marker for exactly this reason.
# This test is fast (pure text; it re-solves nothing), so there is no cost to always running it.
#
# ⚠️ `tests/validation/test_sources_manifest.py` IS marked, and IS being silently skipped (11
# tests). It should lose its marker too.

REPO = Path(__file__).resolve().parents[2]
PAPER_DIR = REPO / "docs" / "paper"
CANONICAL = PAPER_DIR / "CURRENT-NUMBERS.md"

# ----------------------------------------------------------------------------------------
# ROLES -- what each paper source IS. Default (an unlisted file, and every .tex) = GUARDED.
# ----------------------------------------------------------------------------------------
GUARDED = "guarded"  # paper text. Every number must resolve.
RECORD = "record"  # append-only dated log. Numbers are what was measured THEN.
BRIEF = "brief"  # an agent task brief. Not paper text; never quoted in the paper.

ROLES: dict[str, str] = {
    # -- GUARDED: these are read as statements about the CURRENT model.
    "00-INDEX.md": GUARDED,
    "01-uncertainty.md": GUARDED,
    # -- RECORD: one row per experiment, written when it ran. Rewriting a row to today's
    #    value would destroy the record. They must declare themselves non-canonical.
    "02-experiment-register.md": RECORD,
    "03-phase-b-findings.md": RECORD,
    # -- BRIEF: task prompts handed to agents. Superseded by their own result documents.
    "PHASE-C-PROMPT.md": BRIEF,
    "PHASE-D-PROMPT.md": BRIEF,
    "PHASE-E-PROMPT.md": BRIEF,
    "PHASE-F-PROMPT.md": BRIEF,
}

# A RECORD must carry this, verbatim, so no reader (human or agent) mistakes it for status.
RECORD_BANNER = "the historical record, not a status report"

# ----------------------------------------------------------------------------------------
# ALLOWLIST -- numbers that are legitimately NOT model outputs.
#
# value -> SOURCE. The source is MANDATORY and is checked (see
# test_allowlist_entries_cite_a_source). "because the test failed" is not a source.
# ----------------------------------------------------------------------------------------
ALLOWLIST: dict[float, str] = {
    # ---- HECC, as measured. Braunscheidel, Welch, Skoch, Medic & Sharma (2014),
    #      NASA/TM-2014-218114 -- Table 5 (uncertainties) and the design point.
    4.6847: "Braunscheidel et al. 2014, Table 5 -- HECC measured stage PR_tt",
    0.0074: "Braunscheidel et al. 2014, Table 5 -- 2s band on stage PR_tt (abs)",
    0.16: "Braunscheidel et al. 2014, Table 5 -- 2s band on stage PR_tt (%)",
    1.1: "Braunscheidel et al. 2014, Table 5 -- 2s band on eta_tt (points)",
    0.92: "Braunscheidel et al. 2014, Table 5 -- 2s band on inlet corrected mdot (%)",
    1.28: "Braunscheidel et al. 2014, Table 5 -- 2s band on inlet T0 (K)",
    1.39: "Braunscheidel et al. 2014, Table 5 -- 2s band on exit T0 (K)",
    17.0: "Braunscheidel et al. 2014, Table 5 -- 2s band on shaft speed (rpm)",
    0.078: "Braunscheidel et al. 2014, Table 5 -- 2s band on shaft speed (%)",
    21789.0: "Braunscheidel et al. 2014 -- HECC design shaft speed (rpm)",
    0.8553: "Braunscheidel et al. 2014 -- HECC measured eta_poly at the design point",
    0.81: "Braunscheidel et al. 2014 -- HECC measured work factor psi (derived, 01-uncertainty S2)",
    0.008: "01-uncertainty.md S2 -- psi's 2s band, DERIVED from Braunscheidel's stated T0 bands",
    1.89: "01-uncertainty.md S2 -- sigma(dT0) = sqrt(1.28^2 + 1.39^2) = 1.89 K (2s), DERIVED "
    "from Braunscheidel et al. 2014 Table 5's two stated T0 bands",
    0.99: "01-uncertainty.md S2 -- rel sigma(psi) = 0.99 % (2s), DERIVED (the propagation block)",
    2.7: "Braunscheidel et al. 2014 -- NASA's own design CFD missed measured eta by 2.7 points",
    # ---- Eckardt Rotor O. NASA TM-75232 (translation of Eckardt's DFVLR report).
    0.5: "Eckardt, NASA TM-75232 Table 5.1 -- p_t3 band, lower end (%); also Aungier (1995) "
    "ASME J. Turbomach. 117(3):360 Eq. (26) -- the mixing-loss coefficient 0.5 (VERBATIM)",
    1.5: "Eckardt, NASA TM-75232 Table 5.1 -- p_t3 band, upper end (%)",
    3.5: "Eckardt, NASA TM-75232 Table 5.1 -- velocity band (%); also Aungier (1995)'s and "
    "Oh et al. (1997)'s diffusion exponent 3.5",
    0.03: "Eckardt, NASA TM-75232 Table 5.1 -- speed band (%); also the RETIRED +-0.03 psi gate "
    "(01-uncertainty.md S2 -- engineering judgement, named there in order to retire it)",
    2.1: "Kovar et al. 2021, Energies 14(24):8545 -- Eckardt O at 14 000 rpm, PR ~2.1",
    2.68: "Eckardt dissertation (1977) -- Rotor O at 18 000 rpm, PR 2.68 (the rpm conflict)",
    # ---- NASA LSCC. TM-103710 Table 4.
    0.042: "NASA LSCC, TM-103710 Table 4 -- stated PR band (%)",
    0.3: "NASA LSCC, TM-103710 Table 4 -- stated mdot band (%)",
    # ---- LUT. ETC2023-109.
    0.7: "LUT, ETC2023-109 -- stated PR_tt band (%)",
    0.75: "LUT, ETC2023-109 -- stated eta_poly band (%); also Coppage's no-splitter K_BL",
    # ---- Published correlation constants (primary sources; see data/coefficients.md).
    0.009: "Aungier (2000), Centrifugal Compressors -- skin-friction / mixing coefficient",
    0.15: "Aungier (2000), Centrifugal Compressors -- entrance-diffusion limit",
    4.2: "Aungier (2000), Centrifugal Compressors -- clearance-loss coefficient",
    2.0: "Lieblein, Schwenk & Broderick (1953), NACA RM E53D01 -- blade-stall limit D_eq = 2, "
    "adopted for impellers by Aungier (1995) Eq. (26); see data/coefficients.md 3.3",
    8e-5: "Oh et al. (1997), IMechE Part A 211:331 -- recirculation-loss coefficient",
    0.05: "Coppage et al. (1956), WADC TR 55-257 -- blade-loading coefficient; "
    "also Wiesner (1967)'s +-0.05 slip band",
    0.6: "Galvas, NASA TN D-7487 (1973), B59 + FORTRAN CONST1 -- K_BL for splittered impellers",
    52.0: "Harrison (2020), Purdue dissertation -- Wiesner captures only 52 % of data within +-0.05",
    # ---- Statistical / metrological conventions.
    95.0: "ISO/IEC Guide 98-3:2008 (GUM) -- a 95 % coverage interval is the 2-sigma band",
    # ---- Repository facts, produced by the named command, not by a model.
    347.0: "`uv run pytest -q` -- passing test count (the reproduce block in 00-INDEX)",
    4.0: "`uv run pytest -q` -- xfailed test count (the reproduce block in 00-INDEX)",
    57.0: "data/coefficients.md + tests/validation/test_frozen_coefficients.py -- named coefficients",
    120.0: "tests/validation/test_frozen_coefficients.py -- assertion count in the freeze guard",
}

# ----------------------------------------------------------------------------------------
# Tokenizer.
# ----------------------------------------------------------------------------------------
FENCE = re.compile(r"^\s*```")
INLINE_CODE = re.compile(r"`[^`]*`")
MD_LINK = re.compile(r"\[[^\]]*\]\([^)]*\)")

EXEMPT_START = re.compile(r"<!--\s*numbers:exempt\s+START\s*(?:--|—)\s*(?P<reason>.+?)\s*-->")
EXEMPT_END = re.compile(r"<!--\s*numbers:exempt\s+END\s*-->")

# An exempt region must say WHERE its numbers live. A bare "history" is not a source.
EXEMPT_REASON_CITES_A_SOURCE = re.compile(
    r"\.md\b|\bE-R\d+|\b[SFABC]\d+\b|\bmy_scripts/|\bdata/|\bdocs/|\b[0-9a-f]{7,40}\b"
)

# Structural references -- not quantities. Stripped, never allowlisted.
NOT_A_QUANTITY = [
    re.compile(r"^\s*#+\s*\d+[a-z]?\."),  # markdown heading numbers: "## 9. Key sources"
    re.compile(r"^\s*\d+[a-z]?\.\s"),  # ordered-list markers: "5. The pre-registration ..."
    re.compile(r"\b(?:NASA/)?(?:TM|CR|TP|SP|RP|TN|TR|WADC)[-/\s]?[\w\-/.]*\d[\w\-/.]*", re.I),
    re.compile(r"\b(?:GT|ETC|ASME|AIAA|IMECE|ISABE)[-\s]?\d[\w\-.]*", re.I),
    re.compile(r"§+\s*\d[\w.]*"),
    re.compile(
        r"\b(?:Table|Fig\.?|Figure|Eqs?\.?|Equations?|Appendix|App\.|rule|Rule|p\.|pp\.|"
        r"Chapter|Ch\.|line|lines|Sec\.|Section|item|step|Step|Phase|slice|Slice|ref\.)"
        r"\s*[A-Z]?[-\s(]?\d[\w.\-–)]*",
        re.I,
    ),
    re.compile(r"\b\d+\(\d+\):\s?[\d\-–]+"),  # bibliographic volume(issue):pages
    re.compile(r"\b\d+:\d[\d\-–]*"),  # bibliographic volume:pages
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),  # ISO dates
    re.compile(r"\b(?:19|20)\d{2}[a-z]?\b"),  # years
    re.compile(r"\b[A-Z]-?R?\d+[a-z]?\b"),  # experiment ids: E-R3, S1, F7, A6, B1, C1
    re.compile(r"\b\d+-[a-z][\w\-]*\.md\b"),  # doc refs: 27-r3-result.md
    re.compile(r"\b[0-9a-f]{7,40}\b"),  # git sha / ledger blob
    re.compile(r"#\d+"),  # issue / fix numbers
]

NUMBER = re.compile(
    r"(?<![\w.:/-])[-+±−]?\d{1,3}(?:[   ]\d{3})*(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w.]*[\w])"
)


def _value(token: str) -> float:
    """|token| as a float. Sign is dropped: '-2.02 %' and '+2.02 %' are the same magnitude,
    and the paper writes the minus with U+2212 as often as with ASCII."""
    return abs(float(token.replace("−", "-").replace("±", "").replace(" ", "").lstrip("+")))


def _decimals(token: str) -> int:
    body = token.split("e")[0].split("E")[0]
    return len(body.split(".")[1]) if "." in body else 0


# LaTeX SYNTAX that contains digits but asserts NOTHING about the model. Stripped before
# the number-hunt, or the guard cries wolf on `p{0.38\textwidth}` and gets suppressed --
# and a guard that gets suppressed guards nothing.
#
# ⚠️ Each entry is TYPOGRAPHY or a CROSS-REFERENCE. None of them is a physical quantity.
# Do NOT add a pattern here to silence a real number. That is the one way to defeat this file.
TEX_NOT_A_QUANTITY = [
    re.compile(r"%.*$"),  # a TeX comment. Not paper text.
    re.compile(r"\d*\.?\d+\s*\\(?:text|line|column|page|par)width"),  # p{0.38\textwidth}
    re.compile(r"\\(?:label|ref|eqref|cite[a-z]*|input|include)\s*\{[^}]*\}"),  # \label{tab:3}
    # "Eq.~(33)", "Eq.~21", "Eqs. 3-5" -- A SOURCE'S OWN NUMBERING, not a quantity.
    re.compile(r"Eqs?\.?~?\s*\(?\d+[a-z]?(?:\s*[-–]\s*\d+)?\)?", re.I),
    re.compile(r"Table~?\s*\d+|Tab\.~?\s*\d+|p\.~?\s*\d+", re.I),  # Table 6, p.11
    re.compile(r"\d+\s*(?:\\degree|\^\\circ|\\,\^\\circ)"),  # 90\degree -- a geometric angle
    re.compile(r"\\begin\{[^}]*\}|\\end\{[^}]*\}"),
    re.compile(r"\\[a-zA-Z]+\d+"),  # a macro whose NAME ends in a digit
]


def _strip(line: str, *, tex: bool = False) -> str:
    """Remove syntax that carries digits but asserts nothing.

    *** `tex=` IS LOAD-BEARING. *** The TeX rules must NOT be applied to markdown: `%` is a
    COMMENT in TeX and a PERCENT SIGN in prose. Applying the TeX comment-stripper to
    `CURRENT-NUMBERS.md` deleted everything after the first `%` on every line -- silently
    truncating the CANONICAL SET, so that genuinely canonical numbers stopped resolving and
    the guard reported them as invented. I did exactly that, and the guard caught it.

    A parser that mangles the source of truth turns a guard into a random number generator.
    """
    line = MD_LINK.sub(" ", line)
    line = INLINE_CODE.sub(" ", line)
    if tex:
        for pattern in TEX_NOT_A_QUANTITY:
            line = pattern.sub(" ", line)
    for pattern in NOT_A_QUANTITY:
        line = pattern.sub(" ", line)
    return line


def numeric_literals(path: Path) -> list[tuple[int, str, str]]:
    """(line number, token, raw line) for every quantity-shaped literal in the prose.

    Fenced code, inline code, markdown links, structural references and declared
    `numbers:exempt` regions are excluded.
    """
    out: list[tuple[int, str, str]] = []
    in_fence = False
    exempt: str | None = None
    for lineno, raw in enumerate(path.read_text().splitlines(), 1):
        if FENCE.match(raw):
            in_fence = not in_fence
            continue
        start = EXEMPT_START.search(raw)
        if start:
            reason = start.group("reason").strip()
            if not EXEMPT_REASON_CITES_A_SOURCE.search(reason):
                raise AssertionError(
                    f"{path.name}:{lineno}: `numbers:exempt START` reason {reason!r} names no "
                    "source. An exempt region must say WHERE its numbers live -- a document "
                    "(`docs/....md`), an experiment id (E-R7, S3), a commit, or a script."
                )
            exempt = reason
            continue
        if EXEMPT_END.search(raw):
            exempt = None
            continue
        if in_fence or exempt is not None:
            continue
        for match in NUMBER.finditer(_strip(raw, tex=path.suffix == ".tex")):
            out.append((lineno, match.group(0), raw.strip()))
    if in_fence or exempt is not None:
        raise AssertionError(f"{path.name}: unterminated code fence or numbers:exempt region")
    return out


# ----------------------------------------------------------------------------------------
# Resolution.
# ----------------------------------------------------------------------------------------
def canonical_values() -> list[float]:
    return sorted({_value(tok) for _, tok, _ in numeric_literals(CANONICAL)})


def resolves(token: str, canon: list[float]) -> bool:
    """A token resolves if it is a rounding of a canonical value, or is allowlisted.

    Rounding-aware BOTH ways, and scale-aware: the paper may quote `+5.50 %` where the
    canonical file carries the same quantity as `0.055`, and `4.94` where it carries
    `4.94243084970581`.
    """
    value = _value(token)
    tol = 0.5 * 10 ** (-_decimals(token))
    for allowed in ALLOWLIST:
        if abs(abs(allowed) - value) <= tol:
            return True
    for c in canon:
        if abs(c - value) <= tol or abs(c * 100 - value) <= tol or abs(c / 100 - value) <= tol:
            return True
    return False


def guarded_sources() -> list[Path]:
    files = sorted(PAPER_DIR.glob("*.md")) + sorted(PAPER_DIR.rglob("*.tex"))
    return [
        f
        for f in files
        if f != CANONICAL
        # `tex/generated/` is the OTHER canonical source: numbers.tex is emitted by
        # my_scripts/paper_numbers_tex.py from a live re-solve, and is what the paper's
        # macros resolve TO. Guarding it against itself is circular -- and it is separately
        # guarded, against the MODEL, by tests/validation/test_paper_numbers_tex.py.
        and "generated" not in f.parts
        # BRIEFING.md is an agent contract, not paper text. It is never quoted in the paper;
        # the numbers in it are macro NAMES being demonstrated.
        and f.name != "BRIEFING.md"
        and ROLES.get(f.name, GUARDED) == GUARDED
    ]


# ----------------------------------------------------------------------------------------
# Tests.
# ----------------------------------------------------------------------------------------
def test_canonical_document_exists() -> None:
    assert CANONICAL.exists(), (
        "docs/paper/CURRENT-NUMBERS.md is missing -- there is no canonical source to resolve "
        "against. Regenerate: uv run python my_scripts/current_numbers.py"
    )
    assert canonical_values(), (
        "CURRENT-NUMBERS.md parsed to ZERO numbers -- the tokenizer is broken."
    )


def test_every_paper_source_is_classified() -> None:
    """ROLES must not name a file that no longer exists -- a stale exemption is a hole."""
    on_disk = {p.name for p in PAPER_DIR.glob("*.md")}
    for name in ROLES:
        assert name in on_disk, (
            f"ROLES exempts '{name}', which does not exist in docs/paper/. Remove the entry: "
            "a role for a deleted file silently exempts a future file that reuses the name."
        )


def test_record_documents_declare_themselves_non_canonical() -> None:
    """A RECORD is exempt from the number check ONLY because it says, in the document, that
    its numbers are history. If it stops saying so, it stops being exempt."""
    for name, role in ROLES.items():
        if role != RECORD:
            continue
        text = (PAPER_DIR / name).read_text()
        assert RECORD_BANNER in text, (
            f"docs/paper/{name} is classified RECORD (its numbers are exempt from the canonical "
            f"check because they are a dated log), but it does not carry the banner declaring "
            f"that. Add a header containing: '{RECORD_BANNER}'. An exempt document that does not "
            "announce its exemption WILL be quoted as if it were current -- that is defect 8c."
        )
        assert "CURRENT-NUMBERS.md" in text, (
            f"docs/paper/{name} is a RECORD but never points at the canonical source."
        )


def test_allowlist_has_no_silently_dropped_duplicate_keys() -> None:
    """A repeated key in a dict literal SILENTLY DISCARDS the first entry -- and with it, that
    entry's source. That is this project's defect class (a value that cannot be seen going
    wrong), living in the guard against it. Count the keys in the SOURCE, not in the dict."""
    tree = ast.parse(Path(__file__).read_text())
    for node in ast.walk(tree):
        # ALLOWLIST is annotated (`ALLOWLIST: dict[float, str] = {...}`) -> AnnAssign, not Assign.
        if isinstance(node, ast.AnnAssign):
            targets = [node.target]
        elif isinstance(node, ast.Assign):
            targets = node.targets
        else:
            continue
        if not any(getattr(t, "id", None) == "ALLOWLIST" for t in targets):
            continue
        assert isinstance(node.value, ast.Dict)
        literal_keys = len(node.value.keys)
        assert literal_keys == len(ALLOWLIST), (
            f"ALLOWLIST has {literal_keys} entries in the source but only {len(ALLOWLIST)} "
            "survive as dict keys -- a duplicate key silently overwrote another entry, and "
            "its SOURCE went with it. Merge the two sources into one entry."
        )
        return
    pytest.fail("ALLOWLIST assignment not found -- this self-check is inert.")


def test_allowlist_entries_cite_a_source() -> None:
    """An allowlist entry without provenance is the very defect this guard exists to catch."""
    citation = re.compile(
        r"(?:1[89]|20)\d{2}|TM-|CR-|TN |TR |ETC|GT2|ISO|my_scripts/|tests/|data/|\.md\b|`uv run"
    )
    for value, source in ALLOWLIST.items():
        assert source.strip(), f"ALLOWLIST[{value}] has an EMPTY source."
        assert citation.search(source), (
            f"ALLOWLIST[{value}] = {source!r} names no source. Every entry must cite a primary "
            "source (author + year + table/equation/page), a report number, or the script/command "
            "that produces it. 'It made the test pass' is not a source."
        )


def test_guard_is_not_vacuous() -> None:
    """PROOF THAT THIS TEST ACTUALLY RUNS AND CAN ACTUALLY FAIL.

    `tests/conftest.py` documents a historical bug in which the `validation` marker matched
    the DIRECTORY NAME, so every test in tests/validation/ was silently skipped. A guard that
    cannot fire cannot catch anything -- this project's signature defect class, one level up.
    So: assert we found real sources, real numbers, and that a fabricated number is REJECTED.
    """
    sources = guarded_sources()
    assert sources, "No GUARDED paper sources found -- the guard is scanning nothing."
    total = sum(len(numeric_literals(p)) for p in sources)
    assert total > 50, (
        f"Only {total} numbers extracted from {len(sources)} sources -- tokenizer broke."
    )

    canon = canonical_values()
    assert not resolves("1234.5678", canon), "A fabricated number RESOLVED. The guard is inert."
    assert resolves("4.94", canon), "The canonical HECC stage PR (4.9424) failed to resolve."


def test_every_number_in_the_paper_resolves_to_a_canonical_source() -> None:
    """THE GUARD. A number in the paper is either model output or a published constant."""
    canon = canonical_values()
    offenders: list[str] = []
    for path in guarded_sources():
        for lineno, token, raw in numeric_literals(path):
            if not resolves(token, canon):
                offenders.append(
                    f"  {path.relative_to(REPO)}:{lineno}  ->  {token}\n      {raw[:110]}"
                )

    if offenders:
        pytest.fail(
            f"*** {len(offenders)} NUMBER(S) IN THE PAPER DO NOT RESOLVE TO ANY CANONICAL SOURCE. ***\n\n"
            "For EACH number below, exactly one of these is true:\n"
            "  (a) it is MODEL OUTPUT -- then regenerate the canonical document and cite it:\n"
            "          uv run python my_scripts/current_numbers.py\n"
            "      and quote the value from docs/paper/CURRENT-NUMBERS.md. Do NOT retype it.\n"
            "  (b) it is a PUBLISHED CONSTANT from a primary source -- then add it to ALLOWLIST\n"
            "      in this file WITH ITS SOURCE (author, year, table/equation/page).\n"
            "  (c) it is a SUPERSEDED value being narrated as history -- then wrap the passage in\n"
            "          <!-- numbers:exempt START -- why this is history -->\n"
            "          <!-- numbers:exempt END -->\n"
            "      so the staleness is declared IN THE DOCUMENT, where a reader will see it.\n"
            "  (d) none of the above -- then it was INVENTED, and that is the finding.\n\n"
            + "\n".join(offenders)
        )
