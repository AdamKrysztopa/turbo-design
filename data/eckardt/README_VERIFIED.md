# Eckardt Rotor O — VERIFIED geometry and measured performance

This file documents the sources actually used by `my_scripts/eckardt_stage.py`. It does
**not** modify, retract, or supersede `README.md`, `rotor_O.yaml` or `rotor_A.yaml` in
this directory — those remain self-labelled `UNVERIFIED, SECONDARY LITERATURE ONLY, DO
NOT USE FOR MAP VALIDATION`, and `eckardt_stage.py` does not read them.

## What changed since `README.md` was written

`README.md` (2026-07-11, earlier the same day) records that "no single authoritative
open-access source" for Eckardt's geometry or measured performance could be located. A
later research pass the same day (`research/notes/07-eckardt-operating-point.md`,
committed after `README.md`) resolved that:

- **Geometry**: Kovář, P.; Tater, A.; Mačák, P.; Vampola, T. (2021), "Searching for the Most
  Suitable Loss Model Set for Subsonic Centrifugal Compressors Using an Improved Method for
  Off-Design Performance Prediction," *Energies* 14(24), 8545, Table 1 ("Algorithm input
  parameters"), p. 13/22 — an open MDPI journal article, held in
  `research/papers/kovar_2021_energies-14-8545_loss-model-set.pdf` (filename is a legacy misnomer —
  the paper is Kovář et al. 2021; there is no Kovář et al. among its authors).
  This is a **primary, citable, open-access, numeric table** (D1h, D1s, D2, b2, Lz, Lm,
  Le, blade angles, blade count, thicknesses, clearance) — not a figure, not a
  digitization, and not paywalled, unlike Eckardt's own two ASME papers.
- **Measured performance**: NASA TM-75232 — Eckardt, D. (1978), "Investigation of the
  Jet-Wake Flow of a Highly-Loaded Centrifugal Compressor Impeller" (the NASA-sponsored
  English translation of his 1977 RWTH Aachen dissertation), held as OCR text in
  `research/papers/eckardt_1978_NASA-TM-75232_jet-wake-dissertation.txt`. **Table 6.1**
  tabulates measured, total-to-total, impeller-only pressure ratios and efficiencies at
  5 operating points — a NUMBER, not a curve, not a digitization.

Both are held primary sources with a citable, checkable table. `README.md`'s "no usable
numeric table found" conclusion predates this pass; it was correct when written and is
retained here for its own historical accuracy, not deleted.

## Geometry actually used (Kovář et al. 2021 Table 1, Rotor O column; cross-checked vs TM-75232)

| quantity | value | cross-check |
|---|---|---|
| r1h (inducer hub radius) | 0.045 m (D1h=90mm) | — |
| r1s (inducer shroud radius) | 0.140 m (D1s=280mm) | — |
| r1_xi (Kovář et al.'s "mean" streamline) | 0.104 m (D1xi=208mm) | **reproduced by r1_rms = sqrt(0.5*(r1h²+r1s²)) = 0.10398 m to 4 s.f.** — Eckardt's mean streamline IS this codebase's RMS streamline for this machine (see `eckardt_stage.py` module docstring) |
| r2 (impeller exit radius) | 0.200 m (D2=400mm) | TM-75232 Table 4.1: U2=377.0 m/s @ 18,000 rpm ⇒ r2 = U2/ω = 0.20000 m, exact |
| b2 (exit passage width) | 0.026 m | TM-75232 Fig. 4.2 caption gives 26.7 mm (2.6% higher, unresolved definition gap, `research/notes/07-eckardt-operating-point.md` §5) — Kovář et al.'s value used, unmodified |
| Lz (axial length) | 0.130 m | — |
| Lm (meridional channel length, published) | 0.1739 m | reconstruction check: `flowpath_builder.eckardt_rotor_o_lm_check()` reproduces this to +0.56% at shape=2.0, lz_refers_to="hub" |
| Le (blade camberline length) | 0.2048 m | — |
| z (full blades) | 20, **no splitters** | TM-75232: "20 radially ending blades" |
| backsweep β2b | 0° (radial blades) | TM-75232: βs2 = 90° from tangential = 0° from meridional |
| inlet blade angles h/mean/shroud | 31.7° / 55.0° / 62.6° | mean value used as `inducer_blade_angle_deg` — see r1_rms note above |
| t1 (inlet blade thickness) | 0.0027 m | — |
| e (tip clearance) | 0.0005 m | — |
| Pt0, Tt0 (standard inlet state) | 101330 Pa, 288.1 K | TM-75232 Table 4.1 footnote / Sec. 4.4 |

## Measured performance actually used (TM-75232 Table 6.1, full transcription)

**The scored quantity is Π_t,30 — an IMPELLER-ONLY, total-to-total pressure ratio,
station 0 → 3, where station 3 is at R/R2 = 1.017 (3.4 mm past the blade trailing
edge)** — NOT Kovář et al.'s D3 = 676 mm (Eckardt's station 4, downstream of the whole vaneless
diffuser). See `eckardt_stage.py` module docstring for why this station discipline is
the single highest-risk error available in this validation case.

| n [rpm] | ṁ [kg/s] | Π_t,30 (MEASURED) | η_t,s (NOT SCORED — Tt3 is Euler-derived) |
|---|---|---|---|
| 10,000 | 3.81 | 1.529 | 0.944 |
| 14,000 | 6.07 | 2.218 | 0.962 |
| **14,000** | **5.31** | **2.219** | **0.954** — THE DECISIVE POINT |
| 14,000 | 4.53 | 2.209 | 0.936 |
| 18,000 | 7.40 | 3.449 | 0.949 |

Uncertainty (TM-75232 Table 5.1): pressures ±0.5–1.5% (the driver uses the wider end,
1.5%, as the 2-sigma band). Velocities/angles ±3.5%/±8° — never gated on.

`data/eckardt/rotor_O.yaml`'s `design_point: 14000` label remains wrong even by its own
admitted uncertainty: TM-75232 Table 4.1's design point is 18,000 rpm / 7.16 kg/s /
Π_t,05 = 2.683, and that number is itself a 1969 Daimler-Benz **design-code output**, not
a measurement (ref. [4.1] therein) — printed once by `eckardt_stage.py`, labelled
`DESIGN INTENT`, and never scored.

## Full detail

`research/notes/07-eckardt-operating-point.md`, particularly Section 5 (geometry table),
Section 6 (uncertainty table), and Section 8 (full Table 6.1 transcription and station
discipline discussion) — read in full by `my_scripts/eckardt_stage.py`'s author before
writing the driver.
