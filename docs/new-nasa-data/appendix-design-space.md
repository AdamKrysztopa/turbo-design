# P2 · The Complete Design Space — HECC Archive

READ-ONLY census. Every number computed this session.

## Status — ALL COMPLETE
- [x] D1 matrix counted · [x] D2 channels · [x] D3 runnable/blocked
- [x] D4 surveys · [x] D5 conventions · [x] D6 manifest spec · [x] D7 slopes

## Verdicts on inherited claims

| claim | verdict |
|---|---|
| vaned map 147 rows / 7 speeds | ✅ CONFIRMED (14/13/23/27/24/29/17) |
| "…69–103 % Nc" | ❌ range is **69.81–104.99 %** — 105 % line exists |
| "197/197 vaned+vaneless-BMI rows" (3.000 mil) | ✅ CONFIRMED exactly |
| "377/377 tduct rows" | ❌ **DOUBLE-COUNTS** — union is **314**; 63 RDG dup'd |
| clearance sweep 12/18/24/30 mil / 193 pts | ✅ 193 rows; but only **100 % Nc has all 4** |
| seal-ΔP set ~54 pts | ✅ **54** exactly |
| 73 survey files | ✅ **73** (33 exitFlowAngle, 26 exitTt, 14 inletFlowAngle) |
| TTR30≡TTR70 on 147/147 vaned → ETA30 derived | ✅ CONFIRMED (diff 0.0; ETA30 reproduced to 2.4e-4) |
| ETA30 absent from vaneless BLM | ✅ CONFIRMED (TTR30 also absent; TPR30 present) |
| TPR30/ETA30 have no stated band; TPR70 ±0.16 % 2-σ | ✅ BOTH CONFIRMED (0.0074/4.68 = 0.158 %) |
| vaned "12 mil" = mean 10.5; tduct = ~12.0; 14 % apart | ✅ 10.552 vs 12.010 = **13.8 %** |
| survey `TPR` filename = TPR30 not TPR70 | ✅ surveys sit at **R=9.108 in** = the TPR30 plane |
| vaneless shroud 12.182 vs vaned 12.305 in | ✅ CONFIRMED exactly |
| clearance slope −3.20 %±0.13, −0.179 %/mil, R²=0.997 | ⚠️ **DIRECTION YES, DIGITS NO** — −3.08 %, −0.173 %/mil, R²=0.994; **band far too tight** |
| "NCRPM drifts up to 28 % within a low-speed line" | ❌ **REFUTED** — NCRPM ≤0.35 %; the 28 % is **P00 on the 85 % line** |
| BMI "12 mil" lumped with vaned at 10.5 | ❌ **INCOMPLETE** — BMI is **10.821**, a third value |

## D1 CENSUS (computed)

82 non-coordinate CSVs = 3 metaData dicts + 6 map files + 73 survey files.

| file | data rows | cols |
|---|---|---|
| vaned 12mil | 147 | 475 |
| vaneless BMI 12mil | 50 | 420 |
| tduct TD00 12mil | 64 | 396 |
| tduct TD00 12mil CLSDP0 | 54 | 396 |
| tduct TD00 allClearance | 193 | 396 |
| tduct TD01 12mil | 66 | 396 |
| **sum** | **574** | |

### ⛔ "377/377 tduct rows" DOUBLE-COUNTS — REFUTED
td00_12 ∩ td00_all = **63 shared RDG**. 377 is the naive sum.
**Union of tduct RDG = 314.** True total unique = 147 + 50 + 314 = **511**.
RDG 385 is in td00_12 but NOT td00_all (the only non-shared one).

### ⚠️ The 63 shared rows are NOT bit-identical
Same RDG, same raw channels, but **7 derived cols differ**:
`A03, RHO03, GAMMA03, H03, TTR30, ETA30, ETAPOLY30` (max rel diff 7.1e-4 on ETA30).
=> the station-30 reduction was **reprocessed** between files. Independent evidence
that ETA30/TTR30 are DERIVED, not measured. **Manifest must pin source file, not just RDG.**

## D2 CHANNELS (computed)

All 6 map files carry: TPR70 ETA70 TTR70 ETAPOLY70 TPR30 P00 T00 NCRPM NC MDOT MDOTC TCEXSET TCEX1 CLSDP — 100% populated, no gaps.
- **TTR30/ETA30 ABSENT from BMI** (50 rows) — confirms rake failure. TPR30 IS present.
- ETAPOLY30 absent from vaned; present in tduct.
- Flow channels are `MDOT`/`MDOTC` (LBM/S), speed `NCRPM` (RPM) + `NC` (percent, **units field wrongly says RPM**).

### ✅ CONFIRMED: TTR30 ≡ TTR70 bit-identically, 147/147 vaned (max diff 0.0)
But **NOT** in tduct: max |TTR30−TTR70| = 0.0108–0.0137 across all 4 tduct files.
=> tduct has a **genuine independent TTR30** (impeller-exit Tt rake); vaned does not.

### ✅ CONFIRMED: vaned ETA30 is DERIVED
Inverting k from ETA70 (k=0.2827..0.2852, γ=1.3941..1.3990) and applying to TPR30
reproduces ETA30 to **max abs err 2.4e-4** over 147/147 rows.
=> vaned ETA30 carries **no information beyond TPR30 + stage TTR70**. Scoring both = double-count.
**TTR is a RISE ratio (T07−T00)/T00, not T07/T00** (metaData). Convention trap.

## D5 CONVENTIONS (computed) — mean gap = (TCEXSET+TCEX1)/2

TCEXSET−TCEX1 = **3.0000 exactly** on vaned(147) + BMI(50) = 197/197. **0.0000** on all 377 tduct rows.

| group | label | **MEAN GAP** |
|---|---|---|
| vaned | "12 mil" | **10.5523 mil** |
| BMI | "12 mil" | **10.8210 mil** ⚠️ |
| tduct TD00 | "12 mil" | **12.0098 mil** |
| tduct TD01 | "12 mil" | 11.9881 mil |
| tduct | "18 mil" | 18.0136 mil (n=63) |
| tduct | "24 mil" | 23.9952 mil (n=52) |
| tduct | "30 mil" | 29.9667 mil (n=13) |

- vaned vs tduct "12 mil": 12.0098/10.5523 = **13.8 % apart, identical label**. P1's "14 %" ✅.
- 🆕 **P1 §5.1 IS INCOMPLETE: BMI "12 mil" = 10.821, a THIRD value**, not 10.5 and not 12.0.
  P1 lumped BMI with vaned at 10.5. It is 2.5 % higher than vaned. Three conventions, one label.

## D4 SURVEYS — 73 files (33 exitFlowAngle, 26 exitTt, 14 inletFlowAngle)

### ✅ HYPOTHESIS CONFIRMED: row 1 == 'MEAN' in **73/73** files.
One row = **one immersion** of a traversing probe. One file = one operating point.

### ⭐ THE CRUX: the MEAN row is an **ARITHMETIC** mean. Not area. Not mass.
Tested every numeric cell of all 73 files against the NaN-excluding arithmetic mean
of the immersion rows: **634 of 636 columns match to <1e-9** (best case 1.1e-13).
The only 2 exceptions are `PAC02`/`PAC04` — *the traverse coordinate itself*
(“Modular vane actuator percent immersion”), off by ~1e-6. NASA averaged the
immersion positions along with the data.

**=> The MEAN is an unweighted arithmetic mean of traverse points, and it is NOT
comparable to a mass-averaged meanline state.**

### Why the arithmetic mean is biased (not just mislabelled)
Immersions are **NOT equally spaced**: 2.5 % steps near BOTH endwalls, 5 % mid-passage;
coverage **12.5 % → 105 % span** — never reaches 0 %, overshoots 100 %, duplicate row at 105 %.
So the arithmetic mean **over-weights the endwalls** — exactly where tip leakage and
boundary layers live.

Arithmetic − span-trapezoid, over all 26 Tt surveys (MV1TT, deg R):
**mean +0.48 °R, range −0.88 .. +1.31 °R, SIGN NOT CONSTANT (not all positive).**
=> the bias is point-dependent: **it does not cancel in a level, and it does not cancel in a slope.**

### Station
`MV1SPAN`/`MV2SPAN`/`MV1TT` all carry **R = 9.108 in** in the dictionary — the impeller
exit surveys sit on **the same plane as TPR30**, i.e. r₃/r₂ = 1.072, NOT the impeller TE.

## Speed census (computed)

| group | n | speeds (%Nc, rounded) |
|---|---|---|
| vaned | 147 | 70:14 75:13 85:23 90:27 95:24 100:29 105:17 = **7 speeds** ✅ |
| BMI | 50 | 85:10 90:11 95:15 100:14 = 4 |
| td00_12 | 64 | 75:13 85:13 90:12 95:14 100:12 = 5 |
| td00_dp0 | 54 | 85:13 90:13 95:15 100:13 = 4 |
| td00_all | 193 | 75:25 85:39 90:36 95:41 100:52 = 5 |
| td01_12 | 66 | 75:13 85:13 90:12 95:14 100:14 = 5 |

**"147 rows / 7 speeds" ✅ CONFIRMED. But "69–103 % Nc" is WRONG on the top end:
actual NC range = 69.81 .. 104.99 %.**

### ⛔ REFUTED: "NCRPM drifts up to 28 % within a low-speed line"
Within-speedline NCRPM spread is **≤ 0.348 %** (max, vaned 75 % line). The 28 % belongs to
**P00, on the vaned 85 % line** (10.020 → 13.280 psia = 28.26 %). Not NCRPM, and not a
low-speed line. BCs still MUST be read per row — but the channel named is the wrong one.
Within-line P00 spread: 70 %:22.8, 75 %:22.8, **85 %:28.3**, 90 %:2.4, 95 %:7.2, 100 %:7.2, 105 %:1.5.

## D7 SLOPES — measured side only (no model run)

### Clearance slope, 100 % Nc, td00_all, matched on MDOTC (common window 9.649–12.408 lbm/s)
Only **100 % Nc has all 4 clearances**. 85/90/95 % have 3 (12/18/24); 75 % has 2 (12/18).

| channel | 12→30 mil total | SD | %/mil | R² |
|---|---|---|---|---|
| **TPR30** | **−3.084 %** | 0.354 | **−0.1731** | **0.9943** |
| TPR70 | −2.745 % | 0.340 | −0.1545 | 0.9899 |
| **TTR70 (work)** | **−1.158 %** | 0.292 | −0.0671 | 0.9405 |
| TTR30 | −0.470 % | 0.231 | −0.0285 | 0.7334 |
| ETA70 | −0.814 % | 0.363 | −0.0457 | 0.9047 |
| ETA30 | −1.637 % | 0.281 | −0.0916 | 0.9979 |

- **P1's −3.20 % / −0.179 %/mil / R²=0.997: DIRECTIONALLY CONFIRMED, digits not reproduced.**
  I get −3.08 % / −0.173 %/mil / R²=0.994. Converges to −3.13 % / −0.175 as sampling density rises.
  Insensitive to nominal-vs-measured gap (<0.2 % on slope).
- ⚠️ **P1's "± 0.13 %" IS TOO TIGHT.** It is a within-fit statistic, not method uncertainty.
  My SD across mass flows = 0.245–0.481 %. **Anchoring at peak-ETA70 instead gives −2.585 %
  (−0.1425 %/mil)** — 0.6 pp from P1's central value, **4.6× P1's stated band.**
  The slope is real; **the third digit is a method artefact.**
- ✅ **"work FALLS" CONFIRMED**: TTR70 = −1.158 % ± 0.292 (mine) vs P1's −1.20 % ± 0.26. Agrees.

### Other derivatives this space supports
- `d(PR)/d(mdot)` along **every** speedline: 26 speedlines total (vaned 7, BMI 4, td00_12 5,
  td00_dp0 4, td01_12 5 + td00_all's 15 (NC×clearance) groups), 10–29 pts each.
- `d(TPR30)/d(clearance)` also at **85/90/95 % Nc** (3 clearances each: 12/18/24) and
  **75 % Nc** (2 clearances only — a 2-point "slope", no R² meaningful).
- `d(·)/d(seal ΔP)`: td00_dp0 (54 pts, CLSDP≈0.0) vs td00_12 (64 pts, CLSDP≈0.5), **disjoint RDG**,
  4 shared speeds (85/90/95/100).
- `d(·)/d(inlet hardware)`: TD00 (64) vs TD01 (66), disjoint RDG, same 5 speeds.

## D3 RUNNABLE vs BLOCKED (from code inspection)

`turbodesign/centrifugal/diffusion.py` has `VanelessSpace` (:163), `VanedDiffuser` (:424),
`ExitGuideVanes` (:758). **There is NO 90° bend / crossover / elbow / return / volute /
collector model anywhere** in `turbodesign/`, `my_scripts/` or `tests/`.
`sources_manifest.py:199` states outright: *"this code has no volute model"*.

- **VANED STAGE (TPR70/ETA70)** — ✅ RUNNABLE. Chain = Impeller → VanelessSpace(r3=9.1074 in)
  → VanedDiffuser → ExitGuideVanes (`my_scripts/hecc_stage.py:163-200`).
- **IMPELLER-ONLY (TPR30 @ r3/r2=1.0719)** — ✅ RUNNABLE, already done
  (`my_scripts/hecc_impeller_only.py:71-78`). Propagation r2→r3 is `VanelessSpace.solve`
  (diffusion.py:202-243) — **the only r2→r3 path in the codebase**.
  ⚠️ **So TPR30 cannot be scored without injecting the vaneless diffusion model under test.**
- **VANELESS IMPELLER-ONLY** — ✅ RUNNABLE. r=9.108 in is still in the radial run
  (shroud φ ≈ 79–89° there); the bend starts beyond r≈10.5 in.
- **VANELESS STAGE (TPR70)** — 🛑 **BLOCKED.** Two independent blockers:
  1. **No bend model.** The vaneless flowpath turns from φ=88.7° (x=4.886, r=10.55 in) back to
     **φ=0.00° at x=7.45, r=12.1818 in** — a full 90° bend into a constant-radius axial exit
     duct. Nothing models it.
  2. `VanelessSpace.solve` **raises if `r3 <= inlet.r`** (diffusion.py:204) — it structurally
     **cannot** represent an axial-turning passage, only outward radial diffusion.

### 🆕 The tduct geometry gap (worse than P1 stated)
- Archive has vaneless coordinates **ONLY for Baseline Metal Inlet**; `notes.txt` says merely
  *"See vaned configuration for impeller coordinates."*
- **There is NO flowpath for the Transition Duct Inlet at all** — and tduct is **377 of the
  574 rows**, incl. the ENTIRE clearance sweep and the ENTIRE seal-ΔP set.
- P1's shroud finding ✅ CONFIRMED exactly: vaneless **12.1818** vs vaned **12.3050 in**.
  Hub is shared (max delta 5e-6 in = rounding). Shrouds agree to x≈4 in, then a constant
  **−0.1232 in (−1.01 %)** offset through the whole exit region.
- **The shipped `data/hecc/flowpath_shroud.csv` IS the vaned part: 310/310 exact match to the
  archive vaned shroud; 1/350 vs vaneless.** Reusing it for a vaneless run is silent — both
  curves are valid monotone flowpaths.

## D2b SCOREABLE FLAGS — the uncertainty band, sourced

✅ **"±0.16 %, 2-sigma" CONFIRMED and traced.** Braunscheidel 2015 Table:
*"Pressure ratio, p0,3/p0,0 = **4.68 ± 0.0074**"* → 0.0074/4.68 = **0.1581 %**.
Coverage factor stated in the same paper's instrumentation section:
*"Uncertainties were based on **2-sigma, 95 percent confidence level**."*
⚠️ **Scope limit**: quoted for **ONE point** (the measured design point) on **stage PR only** —
it is NOT a per-row band. Mass flow: ±0.1 lbm/s on 10.85 = **0.92 %**.

🛑 **CONFIRMED: NO stated band exists for TPR30 / ETA30 / TTR30** in the Read-Me or any of the
6 publications. Impeller-only channels are **diagnostic-only**.

Instrument specs only (not derived stage-metric bands): Harrison 2024 Part 3 — transducers
0.15 % (Netscanner) / 0.04 % (Druck UNIK 5000), temperature ±4 °F, mass flow ±1 %, speed
±0.013 % of setpoint. Braunscheidel 2015 — pressure ±0.07 % FS (inlet ±0.011 psi, exit rakes
±0.06 psi), temperature ±2.3 R inlet / ±2.5 R exit.

### (group × channel) cell matrix

| group | TPR70 | ETA70 | TTR70 | TPR30 | ETA30 | TTR30 |
|---|---|---|---|---|---|---|
| vaned (147) | M/**S** | D/diag | M/diag | M/diag | **D**/diag | **≡TTR70** |
| BMI (50) | M/**S** | D/diag | M/diag | M/diag | **ABSENT** | **ABSENT** |
| tduct ×4 (377) | M/**S** | D/diag | M/diag | M/diag | D/diag | **M**/diag |

M = measured · D = derived · S = scoreable (source-stated band) · diag = diagnostic-only.
ETA70 is derived from (TPR70, TTR70) but is the channel the ±0.16 % band attaches to via TPR70.

## D6 MANIFEST SPEC (schema only — file NOT written)

One record = one **(config, sweep, RDG)** test point.

**READ STRAIGHT FROM ARCHIVE** (no convention can hide):
- `rdg` — `RDG` column. ⚠️ **NOT globally unique**: 63 RDGs appear in BOTH td00_12 and
  td00_all with **different derived values**. Key must be `(source_file, rdg)`.
- `source_file`, `source_row_index`
- `P00` (PSIA), `T00` (DEG R), `NCRPM` (RPM), `NC` (pct), `MDOT`/`MDOTC` (LBM/S)
- `TCEXSET`, `TCEX1` (MIL), `CLSDP` (PSID)
- targets: `TPR70 ETA70 TTR70 ETAPOLY70 TPR30 ETA30 TTR30 ETAPOLY30` (presence per D2b)

**COMPUTED BY US** (each a place a convention hides — enumerate and test):
- `case_id` — stable: `{config}/{inlet}/{sweep}/{rdg}`
- `config` ∈ {vaned, vaneless-BMI, vaneless-TD00, vaneless-TD01}
- `sweep_membership` — set, not scalar: a row can be in speed AND clearance AND seal-ΔP
- `mean_clearance_mil = (TCEXSET + TCEX1)/2` ⚠️ **THE convention landmine** — 10.55 (vaned) /
  10.82 (BMI) / 12.01 (tduct) for the identical "12 mil" label
- `speed_label = round(NC)` — bucketing rule
- `clearance_label = round(TCEXSET/6)*6` — bucketing rule
- `geometry_ref` — vaned→archive vaned shroud; BMI→archive vaneless shroud;
  **TD00/TD01→NO FLOWPATH EXISTS** (must be `None`, never defaulted)
- `bc_SI` — unit conversion PSIA→Pa, DEG R→K **at the I/O boundary only**
- `targets_scoreable` — per D2b
- `runnable` / `blocked_reason`

**Every blocked point stays in the matrix with its reason.**

## FINAL CENSUS

| group | rows | runnable | blocked | reason |
|---|---|---|---|---|
| vaned stage | 147 | ✅ 147 | 0 | — |
| vaned impeller-only (TPR30) | 147 | ⚠️ 147 | 0 | needs VanelessSpace = model under test |
| vaneless-BMI impeller-only | 50 | ✅ 50 | 0 | — |
| vaneless-BMI **stage** | 50 | 0 | 🛑 50 | **no 90° bend model** |
| tduct TD00 12mil | 64 | 0 | 🛑 64 | no bend model + **no tduct flowpath** |
| tduct TD00 CLSDP0 | 54 | 0 | 🛑 54 | idem |
| tduct TD00 allClearance | 193 | 0 | 🛑 193 | idem (63 dup RDG w/ td00_12) |
| tduct TD01 12mil | 66 | 0 | 🛑 66 | idem |
| surveys | 73 files | ⚠️ MEAN row only | — | arithmetic ≠ mass-average |

**Unique test points = 147 + 50 + 314 = 511** (not 574 — tduct union, not sum).

