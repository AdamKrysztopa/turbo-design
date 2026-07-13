# Eckardt — Rotor O is PRIMARY-SOURCED. Rotor A is UNVERIFIED / PAYWALLED.

> ## 🛑 THIS FILE'S HEADER USED TO READ *"UNVERIFIED. SECONDARY LITERATURE ONLY."* FOR BOTH ROTORS.
> **That is STALE for ROTOR O, and has been for some time.** (E-R8, `docs/centrifugal/36-r8-result.md` §5.)
>
> **`research/papers/eckardt_1978_NASA-TM-75232_jet-wake-dissertation.pdf` — Eckardt's own dissertation,
> NASA TM-75232 — IS HELD IN THIS REPO, in full text**, and it is the source of **both** Rotor O's
> geometry **and** its measured data:
>
> | Rotor O quantity | value | where, in the HELD primary |
> |---|---|---|
> | D₂ | 400 mm | *"centrifugal impeller studied with a diameter of 400 mm"* |
> | b₂ | 26.7 mm | Fig. 4.2 caption |
> | Z | 20 blades, **no splitters** | Fig. 4.1 caption |
> | β₂b | 90° (radial) | Fig. 4.1 caption |
> | U₂ | 377 m/s @ 18 000 rpm | Table 4.1 |
> | **measured Π_t,30** | **1.529 / 2.218 / 2.219 / 2.209 / 3.449** | **Table 6.1** — caption ends *"…MEASURED"* |
> | **measuring station** | **R/R₂ = 1.017** | Table 6.1 column head: *"Impeller outlet, (R/R₂ = 1.017)"* |
>
> **Rotor O's geometry is NO LONGER "secondary-literature-only." Do not label it so.**
>
> ⚠️ **ROTOR A IS STILL UNVERIFIED AND STILL BLOCKED** — its measured data lives in the paywalled
> 1979/80 ASME papers below, and **no measured PR, η or map for Rotor A exists in ANY held source.**
> See `docs/BLOCKED.md` §1. Everything in the rest of this file applies to **Rotor A**.

## ⚠️ ROTOR A: READ THIS BEFORE USING ANYTHING IN THIS DIRECTORY

**Both Eckardt ASME originals are paywalled.** Neither was accessible in this
session or in the prior research pass (`research/notes/03-validation-cases.md`):

- Eckardt, D. (1976), "Detailed Flow Investigations Within a High-Speed Centrifugal
  Compressor Impeller", *ASME J. Fluids Engineering* 98(3), 390.
  https://asmedigitalcollection.asme.org/fluidsengineering/article/98/3/390/442105
- Eckardt, D. (1980), "Flow Field Analysis of Radial and Backswept Centrifugal Compressor
  Impellers, Part 1: Flow Measurements Using a Laser Velocimeter", ASME.

**There is no single authoritative open-access source for the Eckardt geometry.** Every
number circulating in the field — including every number in `rotor_O.yaml` and
`rotor_A.yaml` — comes from secondary literature: ResearchGate figure/table reproductions,
theses, and CFD-validation papers that themselves cite Eckardt without reproducing his
original tables verbatim. `research/notes/03-validation-cases.md` (compiled by a prior
research pass) surveyed this and explicitly could not verify a complete geometry table
from a citable open source. This session repeated a targeted web search (2026-07-11) and
independently confirmed that finding — see "What was searched this session" below.

**Every value in both YAML files carries `unverified: true`.** Treat this whole directory
as a *plausibility-range* reference, not ground truth.

## Intended use — slip-model A/B isolation ONLY

Rotor O (0° backsweep) and Rotor A (30° backsweep) are the classic slip-factor isolation
pair: same base geometry family, same design speed, backsweep as the sole design variable.
**Use this pair ONLY to check that a slip model responds correctly to a backsweep change
in the right direction and rough magnitude** (the *relative* O-vs-A behavior is more
robust than either rotor's *absolute* geometry, because secondary sources at least agree
on the O/A pairing and backsweep values even where they disagree on everything else).

**NEVER use this directory for absolute compressor-map validation.** No public digital
map/speedline data exists for Eckardt; everything would have to be digitized from 1970s
plots, and even the geometry feeding a meanline model is unverified.

## Files

- `rotor_O.yaml` — 0° backsweep, `unverified: true` throughout.
- `rotor_A.yaml` — 30° backsweep, `unverified: true` throughout.

## Provenance

Primary source used: `research/notes/03-validation-cases.md`, Section 3 ("Eckardt Rotors
A / O (and B)"), which lists these as "commonly-cited values, UNVERIFIED — do not enter
these into a validation script without confirming against a primary source":

- Impeller exit diameter D2 ≈ 400 mm (R2 ≈ 200 mm)
- Exit blade height b2 ≈ 26 mm
- 20 full blades (no splitters)
- Design speed 14,000 rpm (the note flags this as "corroborated across sources" — i.e.
  the single least-uncertain number of the set, still not primary)
- Rotor O design mass flow ≈ 5.31 kg/s; Rotor A ≈ 4.54 kg/s
- Backsweep: O = 0°, A = 30°
- Pressure ratio ≈ 2.1 (O), ≈ 2.0 (A)
- U2 ≈ 293 m/s (cross-case summary table in the same note)

### What was searched this session (2026-07-11), and why it didn't change the picture

1. Web search for a citable secondary source with a full Eckardt A/O geometry table —
   surfaced only ResearchGate figure/table thumbnails (not fetchable as text), a Wiley
   optimization paper, and general Eckardt citations. No usable numeric table found.
2. Fetched NASA TM-4481 (`ntrs.nasa.gov/api/citations/19940012913`) — this paper *cites*
   Eckardt (1976) but describes a *different* impeller (55° backsweep, its own design), not
   Eckardt's rotors. Not usable.
3. Fetched a Ural Federal University CFD-validation paper (CEUR-WS Vol. 2298, paper 14,
   "Validation of a CFD Model of a Single Stage Centrifugal Compressor") which explicitly
   validates against Eckardt data — but its geometry table is an unlabeled figure image
   ("Fig. 1c — Main dimensions ... in mm"), not extractable text, and the paper does not
   distinguish Rotor O vs Rotor A in its body text as searched.
4. A web-search AI summary surfaced a differing figure for "an Eckardt-A type impeller"
   (mdot 4.52 kg/s, PR 1.92) from an unidentified source — NOT adopted into `rotor_A.yaml`,
   but recorded there as evidence that even casual secondary citations disagree with each
   other on Eckardt-A's basic design point.

No new authoritative source was found. The directory remains built entirely on the
prior survey note's secondary-literature values.

## MISSING — must be sourced or derived (do not fabricate)

For BOTH rotors:
- `r_le_hub_m`, `r_le_shroud_m` — inducer geometry, not in any source located.
- `inducer_tip_blade_angle_deg` — not in any source located.
- `tip_clearance_mm` — not in any source located.
- `eta` (efficiency) at the design point — not in any source located.
- Inlet stagnation conditions `P0_Pa`, `T0_K` — not in any source located.
- Any tabulated speedline/map data — none exists publicly; would require digitizing 1970s
  plots from the (paywalled) original papers, explicitly out of scope here.

## Units

SI throughout (meters, degrees, kg/s, m/s, rpm) to match the other two data directories,
even though the underlying numbers are themselves of low confidence. No unit-conversion
uncertainty is being added on top of the geometry uncertainty — all secondary sources
already reported values in, or trivially convertible to, SI.
