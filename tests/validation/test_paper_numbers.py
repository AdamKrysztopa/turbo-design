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
    # -- BRIEF: task prompts / plans handed to agents. Not paper text; never quoted in the
    #    paper. PAPERS-V2-PLAN.md is the v2 rewrite plan (git-excluded, on disk only); its
    #    numbers are references to values the plan asks a generator to emit, not model claims.
    #    (The PHASE-{C,D,E,F}-PROMPT.md briefs were archived to docs/paper/v1/ on 2026-07-18;
    #    ROLES only classifies TOP-LEVEL docs/paper/*.md, so their entries were removed here to
    #    keep test_every_paper_source_is_classified honest -- a subdir file is never globbed.)
    "PAPERS-V2-PLAN.md": BRIEF,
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
    # Journal VOLUME number in a citation, not a measurement: Ziegler, Puetz & Gallus,
    # "The Impact of the Vaned Diffuser..." ASME J. Turbomach. **125**(1), 2003, Parts I-II.
    125: "Ziegler et al. 2003, ASME J. Turbomach. vol. 125(1) -- journal volume, not a result",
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
    # ======================================================================================
    # COMPANION C1 -- "The Equations". Published correlation constants and the air model.
    # Every one is an INPUT to the model, transcribed from a primary source; none is an output.
    # ======================================================================================
    8.16: "Wiesner (1967), ASME J. Basic Eng. 89(4):558 -- limiting-radius-ratio exponent "
    "(paywalled, not held; carried as UNVERIFIED in data/coefficients.md)",
    0.63: "Stanitz (1952), NACA TN 2421 -- slip constant 0.63*pi/Z (cited-only; primary not held)",
    0.102: "Daily & Nece (1960), ASME J. Basic Eng. 82(1):217 -- turbulent disc-friction "
    "coefficient, via Kovar et al. 2021 Eqs. 52-53",
    0.0127: "Daily & Nece (1960) -- lower end of their TESTED axial-gap ratio G (0.0127-0.217); "
    "see data/coefficients.md 3.4",
    0.217: "Daily & Nece (1960) -- upper end of their tested axial-gap ratio G",
    0.816: "Aungier (1995), ASME J. Turbomach. 117(3):360 Eq. (10) -- leakage discharge "
    "coefficient, = sqrt(2/3); confirmed by Oh et al. 1997 Table 6",
    0.023: "Gambini & Vellini (2021), Turbomachinery Ch. 6 -- axial-length closure c1 (paywalled; "
    "UNVERIFIED in data/coefficients.md; fallback path, never reached)",
    1.58: "Gambini & Vellini (2021), Turbomachinery Ch. 6 -- axial-length closure c2 (as above)",
    7.0: "Aungier (2000), Centrifugal Compressors -- choke-loss high-power exponent, via "
    "Kovar et al. 2021 Eqs. 19-21",
    # ---- The twelve entries below were RESOLVING BY COINCIDENCE against the OLD canonical
    #      values in CURRENT-NUMBERS.md, and the skin-friction (W-bar) fix moved those values
    #      out from under them (docs/centrifugal/45-jansen-skinfriction-fix.md). NOT ONE of
    #      them is a model output -- they are published constants, quoted source text, and in
    #      two cases a REPORT NUMBER the tokenizer reads as an integer. They are pinned to their
    #      sources here, which is where they always belonged: a number that only passed because
    #      an unrelated model output happened to round to it was never actually guarded.
    10.0: "Aungier (2000), Centrifugal Compressors -- choke-loss onset_scale, via Kovar et al. "
    "2021 Eqs. 19-21 (FROZEN impeller.choke.onset_scale / diffuser.choke.onset_scale = 10.0)",
    3.014: "Eckardt, NASA TM-75232 Table 4.1 -- Pi_t,02 = 3.014. A DESIGN table ('DESIGN DATA ... "
    "ACCORDING TO [4.1]', the 1969 Daimler-Benz design-code report, eight years before the "
    "machine was measured), NOT a measurement. Explicitly NEVER scored (C2-experiments).",
    4.96: "NASA CC3 -- Kulkarni, Beach & Skoch 2014, Table A.5(b): PR_tt 4.96-5.23 rated at the "
    "diffuser leading edge",
    1.077: "NASA HECC -- Braunscheidel et al. 2014, Table A.5 header radii: r3/r2 = 18.309 in "
    "over 16.988-16.998 in = 1.077",
    0.041: "NASA HECC -- r_1h = 0.041 m. DERIVED (not tabulated), but confirmed by three "
    "independent routes agreeing to <1 %; Braunscheidel et al. 2014 geometry, see "
    "data/coefficients.md and my_scripts/flowpath_builder.py",
    0.610: "NASA HECC -- Braunscheidel et al. 2014: running tip-clearance schedule, 0.610 mm at "
    "the knee (0.152 mm LE / 0.203 mm TE)",
    23.1: "NASA HECC -- Braunscheidel et al. 2014: rake element span stations, 23.1/55.9/88.9 % span",
    8.3: "Kulkarni, Beach & Skoch 2014 -- QUOTED: the refined k-epsilon result is '8.3 points "
    "lower in efficiency and 8 % lower in total pressure ratio'; ALSO the band-area error at 3 "
    "streamlines (-8.3 %, docs/centrifugal/00-root-cause-analysis.md defect F)",
    61.0: "docs/centrifugal/00-root-cause-analysis.md -- the Z_le blockage bug: dh_inc 2 -> 61 J/kg",
    58.0: "Kovar et al. 2021, Energies 14(24):8545 -- the published per-machine coefficient sets "
    "span 1.8x to 58x (58x on f_rc), genetic-algorithm-fitted per impeller",
    55.0: "NOT A QUANTITY -- it is the REPORT NUMBER 'WADC TR 55-257' (Coppage et al. 1956), "
    "which the tokenizer reads as the integer 55. Cited in 4 places; our copy is a truncated "
    "image-only scan (see C3-limitations S).",
    287.0: "air.R -- standard dry-air gas constant, J/(kg K); data/coefficients.md 6.1",
    1.81: "ISA at 288.15 K (ISO 2533:1975) -- dynamic viscosity 1.81e-5 Pa s (air.mu)",
    288.15: "ISA sea-level standard temperature (ISO 2533:1975); ALSO CC3's assumed inlet T0 "
    "— Kulkarni, Beach & Skoch 2014 (AIAA 2014-3232) S IV",
    1.716: "Sutherland (1893); White, Viscous Fluid Flow 3rd ed. Eq. (1-36) -- mu_ref 1.716e-5 Pa s",
    273.15: "Sutherland (1893); White Eq. (1-36) -- reference temperature T_ref, K",
    110.4: "Sutherland (1893); White Eq. (1-36) -- Sutherland constant S, K",
    250.0: "Cengel & Boles (2015), Thermodynamics 8th ed., Table A-2b -- lower bound of the "
    "tabulated cp(T) range (data/coefficients.md 6.2)",
    1.9: "docs/centrifugal/00-root-cause-analysis.md (defect A) -- impeller PR the upstream "
    "assumption produces (1.90, against 6.82 correct); ALSO data/coefficients.md 3.2's stale "
    "`HECC DP: 1.9 J/kg' for the broken leakage closure, quoted verbatim in C1",
    936.0: "data/coefficients.md 3.2 -- the LEDGER'S OWN figure for the repaired leakage closure "
    "at the HECC design point, quoted verbatim in C1 to show the ledger contradicting itself",
    # ======================================================================================
    # COMPANION C2 -- "The Experiments". PUBLISHED GEOMETRY AND MEASURED VALUES.
    # These are what the reports print. They are not ours and may never be re-solved.
    # ======================================================================================
    # ---- Eckardt Rotor O. NASA TM-75232 (Eckardt 1978) + Eckardt (1976), DFVLR.
    1.039: "Eckardt, NASA TM-75232 Fig. 4.1 -- unsteady traverse plane II, R/R2",
    1.089: "Eckardt, NASA TM-75232 Fig. 4.1 -- unsteady traverse plane III, R/R2",
    1.151: "Eckardt, NASA TM-75232 Fig. 4.1 -- unsteady traverse plane IV, R/R2",
    1.687: "Eckardt, NASA TM-75232 Fig. 4.1 -- station 4 (direct T_t measurement), R/R2",
    1.91: "Eckardt, NASA TM-75232 Fig. 4.1 -- annular throttle ring, R/R2",
    1.017: "Eckardt, NASA TM-75232 -- the RATING RADIUS of the scored channel, R/R2 (3.4 mm past "
    "the trailing edge); the station of p_t3, p_3, alpha_3, c_3, w_3",
    0.43: "Eckardt (1976), DFVLR -- L2F measuring area II, x/s_m",
    0.87: "Eckardt (1976), DFVLR -- L2F measuring area IV, x/s_m",
    1.01: "Eckardt (1976), DFVLR -- L2F measuring area V, x/s_m",
    26.7: "Eckardt, NASA TM-75232 Fig. 4.2 -- b2 as printed, 26.7 mm (conflicts with Kovar et al. "
    "2021 Table 1's 26 mm; reported, not averaged)",
    27000.0: "Eckardt, NASA TM-75232 Fig. 4.3 legend -- usable rig speed, rpm",
    22000.0: "Eckardt, NASA TM-75232 S4.2 -- speed above which the closed circuit is required, rpm",
    800.0: "Eckardt, NASA TM-75232 S4.2 -- NW 800 intake line nominal width",
    1.0133: "Eckardt, NASA TM-75232 Table 4.1 footnote -- reference inlet total pressure, bar",
    288.1: "Eckardt, NASA TM-75232 Table 4.1 footnote -- reference inlet total temperature, K",
    377.0: "Eckardt, NASA TM-75232 Table 4.1 -- U2 at 18 000 rpm, m/s",
    293.0: "Eckardt, NASA TM-75232 Table 4.1 -- U2 at 14 000 rpm, m/s (derived from r2)",
    31.0: "Eckardt, NASA TM-75232 -- Rotor O hub inlet blade angle, 31.7 deg; ALSO the count of "
    "digitized SRV2 PR_tt points held (Bareiss et al., GT2011-46505 Fig. 4)",
    0.13: "Eckardt, NASA TM-75232 -- Rotor O axial length, 0.130 m",
    2.683: "Eckardt, NASA TM-75232 Table 4.1 -- DESIGN (not measured) Pi_t,05",
    0.91: "Eckardt, NASA TM-75232 Table 4.1 -- DESIGN (not measured) eta_i,02",
    676.0: "Kovar et al. 2021, Energies 14(24):8545 Table 1 -- D3 = 676 mm (Eckardt's station 4)",
    # ---- Eckardt Table 6.1, "OPERATING POINTS MEASURED", transcribed verbatim.
    0.944: "Eckardt, NASA TM-75232 Table 6.1 -- eta_t,s at 10 000 rpm / 3.81 kg/s",
    0.904: "Eckardt, NASA TM-75232 Table 6.1 -- eta_s at 10 000 rpm / 3.81 kg/s",
    0.907: "Eckardt, NASA TM-75232 Table 6.1 -- eta_p at 10 000 rpm / 3.81 kg/s",
    0.552: "Eckardt, NASA TM-75232 Table 6.1 -- M_c3 at 10 000 rpm / 3.81 kg/s",
    27.6: "Eckardt, NASA TM-75232 Table 6.1 -- alpha_3 [deg] at 10 000 rpm / 3.81 kg/s",
    0.962: "Eckardt, NASA TM-75232 Table 6.1 -- eta_t,s at 14 000 rpm / 6.07 kg/s",
    0.926: "Eckardt, NASA TM-75232 Table 6.1 -- eta_s at 14 000 rpm / 6.07 kg/s (also M_c3 at "
    "18 000 rpm / 7.40 kg/s)",
    0.931: "Eckardt, NASA TM-75232 Table 6.1 -- eta_p at 14 000 rpm / 6.07 kg/s",
    0.776: "Eckardt, NASA TM-75232 Table 6.1 -- M_c3 at 14 000 rpm / 6.07 kg/s",
    29.3: "Eckardt, NASA TM-75232 Table 6.1 -- alpha_3 [deg] at 14 000 rpm / 6.07 kg/s",
    0.954: "Eckardt, NASA TM-75232 Table 6.1 -- eta_t,s at the SCORED point (14 000 rpm/5.31 kg/s)",
    0.925: "Eckardt, NASA TM-75232 Table 6.1 -- eta_p at the scored point (also eta_s at 18 000 rpm)",
    25.3: "Eckardt, NASA TM-75232 Table 6.1 -- alpha_3 [deg] at the scored point",
    0.936: "Eckardt, NASA TM-75232 Table 6.1 -- eta_t,s at 14 000 rpm / 4.53 kg/s",
    0.881: "Eckardt, NASA TM-75232 Table 6.1 -- eta_s at 14 000 rpm / 4.53 kg/s",
    0.888: "Eckardt, NASA TM-75232 Table 6.1 -- eta_p at 14 000 rpm / 4.53 kg/s",
    0.729: "Eckardt, NASA TM-75232 Table 6.1 -- M_c3 at 14 000 rpm / 4.53 kg/s",
    21.5: "Eckardt, NASA TM-75232 Table 6.1 -- alpha_3 [deg] at 14 000 rpm / 4.53 kg/s",
    0.949: "Eckardt, NASA TM-75232 Table 6.1 -- eta_t,s at 18 000 rpm / 7.40 kg/s",
    0.932: "Eckardt, NASA TM-75232 Table 6.1 -- eta_p at 18 000 rpm / 7.40 kg/s",
    22.9: "Eckardt, NASA TM-75232 Table 6.1 -- alpha_3 [deg] at 18 000 rpm / 7.40 kg/s",
    # ---- Eckardt Rotor A (never run; geometry from Kovar's table only).
    0.06: "Kovar et al. 2021, Energies 14(24):8545 Table 1, Rotor-A column -- r_1h, m",
    0.1077: "Kovar et al. 2021 Table 1, Rotor-A column -- r_1xi, m; ALSO HECC's r_1s "
    "(Braunscheidel et al. 2014 Table 2: 8.479 in shroud inlet diameter)",
    3.78: "Kovar et al. 2021 -- lower end of the Rotor-A speedline he calibrated against, kg/s",
    6.75: "Kovar et al. 2021 -- upper end of the Rotor-A speedline he calibrated against, kg/s",
    1.92: "data/eckardt/rotor_A.yaml -- a CONFLICTING secondary PR figure recorded as "
    "`unverified: true`; ALSO the shroud-side shift of defect A on NASA's axial example "
    "(docs/centrifugal/00-root-cause-analysis.md: -1.92 % at the shroud)",
    # ---- NASA HECC. Braunscheidel et al. 2014 (NASA/TM-2014-218114) Tables 2 and 5;
    #      Medic et al. 2014 (NASA/CR-2014-218114/REV1).
    3.19: "Braunscheidel et al. 2014, Table 2 -- impeller blade inlet diameter, hub [in]",
    8.479: "Braunscheidel et al. 2014, Table 2 -- impeller blade inlet diameter, shroud [in]",
    9.474: "Braunscheidel et al. 2014, Table 2 -- splitter inlet diameter, shroud [in]",
    16.988: "Braunscheidel et al. 2014, Table 2 -- impeller exit diameter, hub [in]",
    16.998: "Braunscheidel et al. 2014, Table 2 -- impeller exit diameter, shroud [in]",
    0.609: "Braunscheidel et al. 2014, Table 2 -- impeller exit blade height b2 [in]",
    18.309: "Braunscheidel et al. 2014, Table 2 -- diffuser vane inlet diameter [in]",
    22.398: "Braunscheidel et al. 2014, Table 2 -- diffuser vane exit diameter [in]",
    0.559: "Braunscheidel et al. 2014, Table 2 -- diffuser channel height [in]",
    0.012: "Braunscheidel et al. 2014, Table 2 -- HECC tip clearance [in] (TE); the measured "
    "schedule is flat",
    0.0125: "Braunscheidel et al. 2014 -- measured HECC tip clearance at the knee [in]",
    0.0405: "Braunscheidel et al. 2014, Table 2 -- r_1h in SI, converted from 3.19 in [m]",
    0.21581: "Braunscheidel et al. 2014, Table 2 -- r2 in SI, converted from 16.988/16.998 in [m]",
    0.2158: "Braunscheidel et al. 2014, Table 2 -- r2 [m], as printed in the cross-machine table",
    0.01547: "Braunscheidel et al. 2014, Table 2 -- b2 in SI, converted from 0.609 in [m]",
    0.305: "Braunscheidel et al. 2014, Table 2 -- tip clearance in SI, from 0.012 in [mm]",
    492.0: "Braunscheidel et al. 2014, Table 2 -- U2 = 1615 ft/s = 492 m/s (HECC and CC3 alike)",
    60000.0: "Medic et al. 2014, NASA/CR-2014-218114/REV1 Fig. 101 -- CE-18 facility envelope, rpm",
    60.0: "Medic et al. 2014, Fig. 101 -- CE-18 facility envelope, 60 lbm/s inlet flow; ALSO "
    "HECC's 60 EGV cascade airfoils (Braunscheidel et al. 2014 Table 2)",
    75842.0: "Medic et al. 2014, S8.1/S9.2 -- HECC suppressed-inlet p_0,0 at 100 % Nc, Pa (11 psia)",
    0.95: "Medic et al. 2014, Fig. 106 -- inlet suppression P_01/P_atm at 70 % Nc",
    14.7: "Medic et al. 2014 / McKain & Holbrook 1997 -- the 14.7 psia DESIGN-TABLE value that is "
    "NOT the test condition (the trap this section exists to name)",
    10.85: "Braunscheidel et al. 2014, Table 5 -- inlet corrected mass flow, lbm/s, on which the "
    "+-0.1 lbm/s orifice band is quoted",
    10.862: "Medic et al. 2014, Table A.4(a) -- HECC design-point corrected mass flow, lbm/s",
    4.9269: "Medic et al. 2014, Table A.4(a) -- HECC design-point corrected mass flow, kg/s",
    0.8217: "Medic et al. 2014, Table 5 -- HECC measured stage eta_tt at the design point",
    0.18: "Medic et al. 2014, Table 5 -- HECC measured exit Mach number",
    34.0: "Medic et al. 2014, Table 5 -- HECC measured exit swirl, 34.3 deg",
    34.3: "Medic et al. 2014, Table 5 / Braunscheidel & Welch 2015, TM-2015-218455 -- HECC "
    "measured station-7 exit swirl, deg (quoted in the C4 vaned-diffuser companion)",
    7.5: "Medic et al. 2014, Table 5 -- HECC stall margin, %",
    4.687: "Medic et al. 2014, Table A.4(a) -- first measured flow of the 100 % Nc speedline, kg/s",
    5.239: "Medic et al. 2014, Table A.4(a) -- last measured flow of the 100 % Nc speedline, kg/s",
    5.23: "Medic et al. 2014, Table A.4(a) -- start of the measured choke plateau, kg/s; ALSO the "
    "top of the measured impeller-only PR_tt range in Table A.5(b)",
    4.832: "Medic et al. 2014, Table A.4(a) -- highest measured stage PR_tt on the speedline",
    3.411: "Medic et al. 2014, Table A.4(a) -- lowest measured stage PR_tt (choked)",
    4.1: "Medic et al. 2014, Table A.4(a) -- PR at the start of the choke collapse",
    87.3: "Medic et al. 2014, Table A.5(b) -- bottom of the measured impeller-only eta_tt range, %",
    121.0: "data/hecc/ -- count of measured map points digitized from Braunscheidel et al. 2014 "
    "Figs. 9-10 (see data/DIGITIZED_README.md)",
    0.0007: "data/DIGITIZED_README.md -- RMS PR residual of the digitized HECC map against the "
    "tabulated map (the digitization cross-check)",
    350.0: "Medic et al. 2014, Table C.1 -- number of hub flow-path coordinate points",
    310.0: "Medic et al. 2014, Table C.2 -- number of shroud flow-path coordinate points",
    1.047: "Braunscheidel et al. 2014, S III -- Station 2.2 (impeller exit) rating radius r/r2",
    1.368: "Braunscheidel et al. 2014, S III -- Station 2.7 (diffuser exit) rating radius r/r2",
    75.0: "Braunscheidel et al. 2014 -- a measured speedline, % Nc (7 speeds: 70-105)",
    85.0: "Braunscheidel et al. 2014 -- a measured speedline, % Nc",
    90.0: "Braunscheidel et al. 2014 -- a measured speedline, % Nc",
    70.0: "Braunscheidel et al. 2014 -- the lowest measured speedline, % Nc; ALSO "
    "data/coefficients.md 4.2 -- impeller.recirculation.alpha2_warn_deg (this project's own "
    "engineering-judgement tripwire, emitted as the macro \\OhAlphaWarn)",
    105.0: "Braunscheidel et al. 2014 -- the highest measured speedline, % Nc",
    70.5: "Deniz, Greitzer & Cumpsty 2000, J. Turbomach. 122(1):11-21 -- straight-channel "
    "diffuser rotating-stall limit, deg from radial (quoted in the C4 vaned-diffuser companion)",
    4.99: "Harrison et al. 2023 -- HECC vaneless build, measured flow 11 lbm/s = 4.990 kg/s",
    4.55: "Harrison et al. 2023 -- HECC vaneless build, measured PR_tt; ALSO CC3's digitized "
    "design-point flow (Kulkarni, Beach & Skoch 2014 Fig. 2), 4.55 kg/s",
    83.8: "Harrison et al. 2023 -- HECC vaneless build, measured eta_is with the metal inlet, %",
    82.6: "Harrison et al. 2023 -- HECC vaneless build, measured eta_is with the plastic inlet, %",
    0.78: "Harrison et al. 2023 -- stated mass-flow uncertainty band of the vaneless build, %",
    4.83: "Medic et al. 2014, Table A.16(d) -- CFD (not measured) stage PR at 100 % Nc",
    86.3: "Medic et al. 2014, Table A.16(d) -- CFD (not measured) stage eta_tt at 100 % Nc, %",
    # ---- NASA CC3. Kulkarni, Beach & Skoch 2014 (AIAA 2014-3232) Table 1; McKain & Holbrook
    #      1997 (NASA CR-204134).
    1.658: "McKain & Holbrook 1997, printed p. 2 -- the 404-III engine compressor flow CC3 scales "
    "up from, kg/s",
    4.54: "Kulkarni, Beach & Skoch 2014, Table 1 -- CC3 design corrected flow, kg/s",
    16.306: "McKain & Holbrook 1997, printed p. 2 -- true-scale diffuser exit radius, in",
    14.3: "McKain & Holbrook 1997, printed p. 2 -- the diffuser exit radius as built, in",
    85360.0: "Kulkarni, Beach & Skoch 2014, S IV -- CC3 plenum pressure the data are normalized "
    "by, Pa",
    86000.0: "Kulkarni, Beach & Skoch 2014 -- the same plenum pressure, rounded in the same paper",
    85500.0: "Kulkarni, Beach & Skoch 2014 -- and rounded a third way in the same paper",
    101325.0: "Kulkarni, Beach & Skoch 2014 -- the CFD reference pressure (NOT the test "
    "condition), Pa",
    0.105: "Kulkarni, Beach & Skoch 2014, Table 1 -- CC3 r_1s, m",
    0.064: "Kulkarni, Beach & Skoch 2014, Table 1 -- CC3 inlet blade height, m",
    0.2155: "Kulkarni, Beach & Skoch 2014, Table 1 -- CC3 r2, m",
    0.017: "Kulkarni, Beach & Skoch 2014, Table 1 -- CC3 b2, m",
    0.152: "Kulkarni, Beach & Skoch 2014 -- CC3 measured minimum tip clearance at the LE, mm",
    0.203: "Kulkarni, Beach & Skoch 2014 -- CC3 measured minimum tip clearance at the TE, mm",
    0.2543: "Kulkarni, Beach & Skoch 2014, Fig. 3 -- CC3 vaneless exit rating radius, m",
    1.0778: "McKain & Holbrook 1997 -- config-B wedge-vane LE at r/r2 (1982 design intent)",
    2.54: "Kulkarni, Beach & Skoch 2014 -- inlet total-pressure probe, cm upstream of the LE",
    19.2: "Kulkarni, Beach & Skoch 2014 -- exit total-pressure rake element, % span",
    43.4: "Kulkarni, Beach & Skoch 2014 -- exit total-pressure rake element, % span",
    68.2: "Kulkarni, Beach & Skoch 2014 -- exit total-pressure rake element, % span",
    93.1: "Kulkarni, Beach & Skoch 2014 -- exit total-pressure rake element, % span",
    55.9: "Kulkarni, Beach & Skoch 2014 -- exit total-temperature rake element, % span",
    88.9: "Kulkarni, Beach & Skoch 2014 -- exit total-temperature rake element, % span",
    0.8664: "Kulkarni, Beach & Skoch 2014, Fig. 8 -- CC3 measured (digitized) eta_tt at the "
    "near-peak-efficiency point",
    29.0: "data/cc3/ -- count of digitized CC3 points held (Kulkarni Fig. 8 + Fig. 2; see "
    "data/DIGITIZED_README.md)",
    1.18: "Kulkarni, Beach & Skoch 2014, Fig. 3 -- CC3's rating station r/r2, to 2 dp",
    # ---- NASA LSCC. Hathaway, Wood & Wasserbauer, NASA TM-103710 (1991), Tables 1 and 4.
    0.762: "NASA LSCC, TM-103710 Table 1 -- r2, m",
    0.1374: "NASA LSCC, TM-103710 Table 1 -- b2, m",
    153.2: "NASA LSCC, TM-103710 Table 1 -- U2, m/s",
    0.31: "NASA LSCC, TM-103710 Table 1 -- inlet tip relative Mach number",
    1.166: "NASA LSCC, TM-103710 Table 1 -- stage PR, labelled ESTIMATED by the source",
    1.173: "NASA LSCC, TM-103710 Table 1 -- rotor PR, labelled ESTIMATED by the source",
    0.9: "NASA LSCC, TM-103710 Table 1 -- stage eta, labelled ESTIMATED; ALSO Eckardt O's work "
    "factor psi ~0.90, DERIVED by the authors from TM-75232's design point",
    0.934: "NASA LSCC, TM-103710 Table 1 -- rotor eta, labelled ESTIMATED by the source",
    1.13: "NASA LSCC, TM-103710 Table 4 -- the NOMINAL PR the +-0.042 % band is quoted against",
    2.4: "NASA LSCC, TM-103710 Fig. 1 -- the scale dimension of the facility drawing, m",
    # ---- DLR SRV2. Bareiss et al., ASME GT2011-46505, Table 1.
    0.112: "DLR SRV2, GT2011-46505 Table 1 -- r2, m",
    0.0087: "DLR SRV2, GT2011-46505 Table 1 -- b2, m",
    50000.0: "DLR SRV2, GT2011-46505 Table 1 -- design speed, rpm",
    2.55: "DLR SRV2, GT2011-46505 Table 1 -- design mass flow, kg/s",
    586.0: "DLR SRV2, GT2011-46505 Table 1 -- U2, m/s",
    6.2: "DLR SRV2, GT2011-46505 Table 1 -- ROTOR pressure ratio (6.2:1)",
    5.7: "DLR SRV2, GT2011-46505 Fig. 4 -- digitized STAGE PR_tt peak at 100 % speed",
    # ---- Derived by the authors from a published design point, and labelled DERIVED in the
    #      table itself. No source publishes a specific speed or these work factors.
    0.68: "C2 Table `tab:cross' -- specific speed Ns of Eckardt O at 14 000 rpm, DERIVED by the "
    "authors from TM-75232 Table 6.1's measured point (no source publishes an Ns)",
    0.82: "C2 Table `tab:cross' -- specific speed Ns of NASA LSCC, DERIVED from TM-103710 Table "
    "1's ESTIMATED PR (and flagged as such in the cell)",
    0.62: "C2 Table `tab:cross' -- work factor psi of NASA LSCC, DERIVED from TM-103710 Table 1's "
    "ESTIMATED PR (and flagged as such in the cell)",
    0.85: "Braunscheidel et al. 2014 / Eckardt TM-75232 -- inducer tip relative Mach numbers "
    "(HECC ~0.83-0.84 measured; Eckardt O 0.85 design); ALSO the lower end of the published "
    "slip-factor range sigma ~ 0.85-0.92 (docs/centrifugal/00-root-cause-analysis.md, defect C)",
    0.83: "Braunscheidel et al. 2014 -- HECC inducer tip relative Mach number",
    0.84: "Braunscheidel et al. 2014 / Kulkarni 2014 -- CC3 inducer tip relative Mach number",
    32.0: "Braunscheidel et al. 2014, Table 2 -- HECC backsweep at one end of the span, deg",
    # ======================================================================================
    # COMPANION C3 -- "The Limitations". THE UPSTREAM DEFECT MAGNITUDES.
    #
    # ⚠️ These describe the UPSTREAM (axial-core) code. They are NOT outputs of the frozen
    # centrifugal model and cannot be re-solved by it -- the buggy code they measure is the
    # thing being reported. They are quoted from the project documents that diagnosed them,
    # and C3's own table caption says so, in the document, where a reader sees it.
    # ======================================================================================
    2.87: "docs/centrifugal/00-root-cause-analysis.md (defect A) -- the relative-total-pressure "
    "factor the upstream solver discards on HECC (1.352^3.5 = 2.873)",
    6.82: "docs/centrifugal/00-root-cause-analysis.md (defect A) -- impeller PR with the correct "
    "P0R2,is, against 1.90 with the upstream assumption",
    54.0: "docs/centrifugal/00-root-cause-analysis.md (defect A) -- the efficiency hole defect A "
    "opens, in points",
    1.57: "docs/centrifugal/00-root-cause-analysis.md (defect A, axial-visibility note) -- "
    "+1.57 % at the hub on examples/mattingly-axial-compressor/example9.2.py",
    129.0: "docs/centrifugal/00-root-cause-analysis.md (defect B) -- the exit-area error when hub "
    "and shroud are forced to the same x at a radial station",
    0.955: "docs/centrifugal/00-root-cause-analysis.md (defect C) -- the work factor the upstream "
    "code produces with perfect blade guidance (no slip model exists there)",
    799.0: "docs/centrifugal/00-root-cause-analysis.md (defect D) -- lines of radial loss "
    "correlation in turbodesign/loss/compressor/otac.py that no code path can reach",
    16.5: "docs/centrifugal/00-root-cause-analysis.md (defect F) -- band-area bias at 2 "
    "streamlines, %",
    450.0: "docs/centrifugal/00-root-cause-analysis.md (defect H) -- one of the two back "
    "pressures that give BIT-IDENTICAL PR, kPa",
    1.302: "docs/centrifugal/00-root-cause-analysis.md (defect I) -- first PR of the "
    "non-idempotent solve() walk",
    2.009: "docs/centrifugal/00-root-cause-analysis.md (defect I) -- second PR of the walk",
    2.029: "docs/centrifugal/00-root-cause-analysis.md (defect I) -- third PR of the walk",
    21.1: "docs/centrifugal/STATUS.md (defect J) -- inlet blockage with the splitter-aware Z_eff",
    12.3: "docs/centrifugal/STATUS.md (defect J) -- inlet blockage with the blades that exist at "
    "the LE",
    3.62: "docs/centrifugal/STATUS.md (defect J) -- design incidence with Z = 15, deg",
    # ---- What the LITERATURE reports about itself (C3 S7). Published, not ours.
    144.0: "Oh et al. (1997), IMechE Part A 211:331 -- the size of his internal-loss-set search "
    "(144 internal x 8 parasitic combinations)",
    21.2: "Kovar et al. 2021, Energies 14(24):8545, abstract -- his compromise set No. 2137 is "
    "'21.2 % better in relative error than the recent Zhang set'",
    0.0143: "Kovar et al. 2021, Fig. 8 -- E_norm of the compromise set 2137 on Eckardt O",
    0.0104: "Kovar et al. 2021, Fig. 8 -- E_norm of the per-machine winner 1759 on Eckardt O",
    0.0323: "Kovar et al. 2021, Fig. 8 -- E_norm of the compromise set 2137 on Eckardt A",
    0.0278: "Kovar et al. 2021, Fig. 8 -- E_norm of the per-machine winner 2042 on Eckardt A",
    5.6: "Yang, Liu & Zhao (2023), Table 4 -- one of the published per-machine multiplier spreads",
    40.0: "Yang, Liu & Zhao (2023), Table 4 -- one of the published per-machine multiplier spreads",
    5.216: "Medic et al. 2014, NASA/CR-2014-218114/REV1 S11.0, p. 143 -- HECC MEASURED choke "
    "flow, kg/s (11.5 lbm/s)",
    0.0938: "Yang, Liu & Zhao (2023) -- Eckardt O pressure-ratio error BEFORE their nine-parameter "
    "per-machine GA fit",
    0.000254: "Yang, Liu & Zhao (2023) -- Eckardt O pressure-ratio error AFTER the fit (the point "
    "being that four-decimal agreement from nine free parameters proves nothing)",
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
    re.compile(r"\d*\.?\d+\s*\\(?:text|line|column|page|par)(?:width|height)"),  # p{0.38\textwidth}
    re.compile(r"\\(?:label|ref|eqref|cite[a-z]*|input|include)\s*\{[^}]*\}"),  # \label{tab:3}
    re.compile(r"\bHTTP\s*\d{3}\b"),  # "an HTTP 403 archive" -- a status code
    re.compile(r"\bReport\s+\d+/\d+"),  # "Cost Study Report 314/69" -- a report designation
    re.compile(r"\b\d+-(?:I{1,3}|IV|V|VI{0,3}|IX|X)\b"),  # "404-III" -- a hardware mark
    # "Eq.~(33)", "Eq.~21", "Eqs. 3-5" -- A SOURCE'S OWN NUMBERING, not a quantity.
    re.compile(r"Eqs?\.?~?\s*\(?\d+[a-z]?(?:\s*[-–]\s*\d+)?\)?", re.I),
    re.compile(r"Table~?\s*\d+|Tab\.~?\s*\d+|p\.~?\s*\d+", re.I),  # Table 6, p.11
    re.compile(r"Figs?\.?~\s*\d[\w.]*(?:\s*[-–]{1,2}\s*\d+)?", re.I),  # Fig.~4.2, Figs.~9--10
    re.compile(r"\\S\s*\d[\w.]*"),  # \S8.1 -- a SECTION of a source
    re.compile(r"\bSta(?:tion)?\.?\\?\s*~?\s*\d[\w.]*"),  # "Sta.\ 2.2" -- a station LABEL
    re.compile(r"\d+\s*(?:\\degree|\^\\circ|\\,\^\\circ)"),  # 90\degree -- a geometric angle
    re.compile(r"\\begin\{[^}]*\}|\\end\{[^}]*\}"),
    re.compile(r"\\[a-zA-Z]+\d+"),  # a macro whose NAME ends in a digit
]


# LAYOUT DIRECTIVES. `\fontsize{7.5}{8.7}` is not a claim about a compressor, and the guard has
# no business reading it. Each entry strips ONLY THE ARGUMENTS OF A FORMATTING COMMAND (or a
# column/colour spec) -- never prose, never maths, never the body of a table cell.
#
# ⚠️ THE RULE FOR ADDING TO THIS LIST. A pattern here must be anchored on a command whose
# arguments are DIMENSIONS OF THE PAGE (a length, a font size, a float counter, a colour, a
# column width). If a number can reach it while describing a COMPRESSOR, the pattern is wrong.
# When in doubt, ALLOWLIST the number with its source instead: a wrong allowlist entry is one
# visible number, a wrong pattern here is a BLIND SPOT of unknown size.
TEX_LAYOUT_COMMANDS = (
    r"fontsize|selectfont|vspace|hspace|vskip|hskip|setlength|addtolength|setcounter|geometry|"
    r"includegraphics|adjustbox|captionsetup|setlist|rule|emergencystretch|columnsep|"
    r"bibsep|parskip|parindent|baselineskip|linespread|definecolor|scalebox|resizebox|raisebox|"
    r"@startsection|arrayrulewidth|tabcolsep|extrarowheight|minipage|parbox|fbox"
)
TEX_LAYOUT = [
    # \fontsize{7.5}{8.7}, \setlength{\bibsep}{0.5pt}, \vspace{-3.4em}, \rule{\textwidth}{0.4pt},
    # \includegraphics[width=0.432\textwidth]{...}, \adjustbox{max width=\linewidth}{%
    re.compile(rf"\\(?:{TEX_LAYOUT_COMMANDS})\b\*?(?:\s*\[[^\]]*\]|\s*\{{[^{{}}]*\}})*"),
    # \emergencystretch=2em, \parindent=0pt
    re.compile(rf"\\(?:{TEX_LAYOUT_COMMANDS})\s*=\s*-?[\d.]+\s*[a-z]*"),
    # \renewcommand{\topfraction}{0.9} -- a LAYOUT length, not a model constant.
    re.compile(
        r"\\renewcommand\s*\{?\s*\\(?:top|bottom|text|floatpage|dbltop|dblfloatpage)fraction\s*\}?"
        r"\s*\{[^}]*\}"
    ),
    # \renewcommand{\arraystretch}{1.25} -- table row-height layout, not a model constant.
    # Anchored on KNOWN layout lengths only (never generic \renewcommand, which could hide a
    # compressor number in a macro definition -- see the rule above TEX_LAYOUT_COMMANDS).
    re.compile(
        r"\\renewcommand\s*\{?\s*\\(?:arraystretch|arrayrulewidth|tabcolsep|extrarowheight)\s*\}?"
        r"\s*\{[^}]*\}"
    ),
    # [leftmargin=1.4em,itemsep=1pt], [width=\linewidth], [max width=...] -- option lists.
    re.compile(
        r"\[[^\]]*(?:leftmargin|itemsep|topsep|parsep|labelsep|width=|height=|scale=|trim=|clip|"
        r"skip=|font=|max width|max totalheight)[^\]]*\]"
    ),
    # Column specs: L{3.4cm}, p{0.38\textwidth}, C{1.9cm}. A page width, not a passage width.
    re.compile(r"(?<![A-Za-z])[LCRplbm]\{\s*-?[\d.]+\s*(?:cm|mm|in|pt|em|ex|\\[a-zA-Z]+)\s*\}"),
    # Colour specs: [HTML]{1B7837}, \color[rgb]{0.1,0.2,0.3}
    re.compile(r"\[(?:HTML|RGB|rgb|cmyk|gray)\]\s*\{[^}]*\}"),
]

# A TeX thousands separator: 21{,}789 and 21\,789 are ONE number, not two. Without this the
# tokenizer reads "21" and "789" -- two numbers that are each meaningless, and neither of which
# can be sourced. Normalised to the digit-group separator the NUMBER regex already understands.
TEX_THOUSANDS = re.compile(r"(?<=\d)(?:\{,\}|\\,)(?=\d{3}\b)")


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
        line = TEX_THOUSANDS.sub(" ", line)
        for pattern in TEX_LAYOUT:
            line = pattern.sub(" ", line)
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
    # 4.78 = the LIVE canonical HECC stage PR (4.780524...). It was 4.94 until the skin-friction
    # (W-bar) fix -- docs/centrifugal/45-jansen-skinfriction-fix.md. This literal must track the
    # canonical document; that it had to be updated is the guard proving it is not inert.
    # W3c F1 (2026-07-22): the canonical HECC stage PR moved 4.7758 -> 4.8062 when the vaned
    # diffuser chord was corrected from the meridional length to the true camberline arc.
    # This is the guard's own VACUITY PROBE -- it must track the canonical value, or the guard
    # silently stops proving that `resolves()` can succeed at all.
    assert resolves("4.81", canon), "The canonical HECC stage PR (4.8062) failed to resolve."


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
