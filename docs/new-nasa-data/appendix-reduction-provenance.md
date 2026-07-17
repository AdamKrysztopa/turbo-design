# Station-30 reduction provenance — TD00 allClearance vs 12MilExitClearance

Status: IN PROGRESS. All numbers below computed this session via ctx_execute; none hand-typed.

## 0. Task
Two transition-duct CSVs share RDGs but disagree on 7 station-30 columns
(A03, RHO03, GAMMA03, H03, TTR30, ETA30, ETAPOLY30 per census — TO BE VERIFIED).
Deliverables: (1) verify overlap + column diffs incl. TPR30; (2) physical size vs
d(TTR70) ≈ −1.16 % clearance slope; (3) authority per Read-Me; (4) systemic check
across all archive pairs; (5) recommendation.

## 1. Overlap verification — census CONFIRMED, and TPR30 agrees bit-for-bit

Six data files parsed (rows x cols): vaned12 147x475; bmi12 50x420; td00_12 64x396;
td00_12_CLSDP0 54x396; td00_all 193x396; td01_12 66x396.

**Only ONE pair shares any RDGs across the whole archive:**
`HECCtductData_TD00_12MilExitClearance.csv` vs `HECCtductData_TD00_allClearance.csv`
— **63 shared RDGs** (range 202..460). All other pairs (vaned vs vaneless, TD00 vs TD01,
_CLSDP0 vs base, BMI): **zero shared RDGs**. → Deliverable 4: **ISOLATED**, not systemic.

Per-column diff over 63 shared readings (396 common columns; exactly 7 differ, all 63/63 rows):

| col | units | max abs diff | max rel diff |
|---|---|---|---|
| A03 | ft/s | 0.160926 | 1.156e-4 |
| RHO03 | lbm/ft^3 | 4.443e-5 | 2.383e-4 |
| GAMMA03 | - | 1.069e-5 | 7.670e-6 |
| H03 | BTU/lbm | 0.047032 | 2.377e-4 |
| TTR30 | - (rise ratio) | 3.859e-4 | 7.077e-4 |
| ETA30 | - | 6.319e-4 | 7.132e-4 |
| ETAPOLY30 | - | 5.480e-4 | 6.081e-4 |

**`TPR30` string-identical 63/63.** Also identical: TPR70, TTR70, ETA70, NC, TCEX1,
TCEXSET, CLSDP (all 63/63). → The PRESSURE reduction is stable; only the station-30
thermodynamic/work reduction differs. Shared rows are all ~12 mil (TCEX1 11.72-11.83 mil),
seal ~0.495-0.499 PSID — the 12-mil/sealed points duplicated into the clearance-sweep file.

## 2. Physical size

Channel dictionary (`HECCtduct_metaData.csv`): TTR30 = "Impeller total temperature RISE
ratio (measured from vaned diffuser LE)"; TTR70 = "(T07-T00)/T00". So rel-diff on the
rise is the right basis, same definition family as the -1.16 % clearance slope on TTR70.

- TTR30 (allClearance - 12Mil): mean = -9.408e-5, range -3.859e-4 .. +2.590e-4 [-]
- Relative to the rise (TTR30 = 0.3420..0.6819): mean -0.01918 %, extremes
  -0.07077 % .. +0.04109 %. Sign mixed: 52 neg / 11 pos — NOT a constant offset,
  a genuinely different reduction per point.
- vs the measured clearance work slope d(TTR70) ~ -1.16 % over 12->30 mil:
  max |rel dTTR30| = 6.10 % of the slope; mean = 1.65 % of the slope.
- |dETA30|: mean 2.15e-4, max 6.32e-4 (absolute, on eta ~ 0.9 scale).

**Verdict: not 1e-6 bookkeeping, but second-order vs the clearance signal (<= 6 % of it).**
Load-bearing only for claims resolving TTR30/ETA30 at the few-e-4 level; the -1.16 % slope
itself is ~16x the worst-case reduction ambiguity.

## 2b. Localisation check (deliverable 5 cross-check) — CONSISTENT

With the rise-ratio identity eta = K(TPR,gamma)/TTR, predicted
dETA = -eta*dTTR30/TTR30 reproduces the observed dETA30 to **max residual 7.49e-6**
(mean 2.32e-6). Since TPR30 is bit-identical, the ENTIRE ETA30 disagreement enters
through TTR30. GAMMA03/H03/RHO03/A03 shifts are the same state-recomputation.
The ambiguity localises precisely to the station-30 TEMPERATURE (work) reduction.

Clue: ETAPOLY30 is described as "Impeller isentropic efficiency calculated with DRY AIR"
(vs ETA30 plain "isentropic efficiency") — i.e. one humid/real-gas, one dry-air variant
exists by design; matches the Read-Me Sec 4.4 humidity-corrected REFPROP theme.

## 3. Authority per sources
File mtimes (WEAK evidence): TD00_12Mil, TD00_12Mil_CLSDP0, TD01_12Mil all 2023-05-30;
**TD00_allClearance 2024-01-24**; metaData 2024-07-18. Read-Me PDF file dated 2025-03-04.

Read-Me (NASA/TM-20240003692/REV1, Revision Date March 4 2025, Harrison; 23 pp, read in full):

- **Revision history (p.3)**: March 2023 initial publication incl. "transition duct data at
  design tip clearance" (= the 12Mil files). **February 2024: "Added tip clearance data to the
  archive and Read-Me"** (= allClearance; matches its 2024-01-24 mtime). **October 2024B:
  "Updates made to the humidity correction procedures for the HECC VANED Diffuser Data Set
  (Section 6)"** — explicitly the VANED set, not tduct, and it postdates both tduct files.
  Sec 4.4 adds: the Oct-2024B fix used Cleveland Hopkins airport weather data, "primarily
  impacts the corrected speed calculations"; "the performance metrics of the stage are
  unchanged". So the ONE documented re-reduction does not cover this pair.
- **Sec 7.3.2 (p.20)**: design-clearance data "are provided in HECCtductData_TD00_12MilExitClearance.csv
  and ...TD01...". **Sec 7.4 (p.20)**: "The steady-state [tip-clearance] data are contained in
  the HECCtductData_TD00_allClearance.csv file." → the Read-Me directs users to BOTH files for
  different purposes, never acknowledges the 63-RDG overlap, never states two station-30
  reductions exist, and contains no erratum on TTR30/ETA30.
- Sec 4.4: all performance metrics use humidity-accounting real-gas REFPROP per Berdanier 2015
  / Lou & Key 2014 — a shared method statement, not a file-by-file discriminator.

**VERDICT: NOT DEFINED IN SOURCES.** No source says which station-30 thermodynamic reduction
is current. Timestamp ordering (allClearance is 11 months newer) is the ONLY thing separating
them, and per task rules that is weak evidence, not provenance.

## 3b. What changed and what did not (narrows the mechanism, still unattributed)
- Humidity INPUTS identical 63/63: RH0 [%], AMFH20 [mole fraction]. P03 identical (not in
  diff set). DFLAG/TDFLAG/CFLAG identical. So: same reading, same raw pressures, same
  humidity — only the derived station-3 STAGNATION STATE (A03,RHO03,GAMMA03,H03) and the
  temperature-rise/efficiency chain (TTR30,ETA30,ETAPOLY30) were recomputed differently.
  No TT03 column exists, so the changed T03 processing itself is invisible in the files.
- Direction not uniform: 52/63 readings have lower TTR30 in allClearance, 11/63 higher.
- One RDG (385) exists in the 12Mil file but NOT in allClearance — the newer file also
  silently dropped a design-clearance reading.

## 4. Systemic? NO — isolated
All 15 pairs among the 6 data files checked. Only td00_12Mil vs td00_allClearance share
RDGs. vaned/BMI/TD01/_CLSDP0: zero overlap with anything. Matrix keying is threatened
only at TD00 12-mil.

## 5. Recommendation (argued from provenance)
1. **Key the case matrix by `(source_file, RDG)`** — the census suggestion stands. A bare
   RDG key is ambiguous for 63 readings and would silently mix two reductions.
2. For the CLEARANCE SWEEP use `TD00_allClearance` alone (it is the only file holding
   18/24/30 mil, so within-sweep consistency is automatic and Read-Me Sec 7.4 names it for
   exactly this purpose). For DESIGN-CLEARANCE tduct work the Read-Me (Sec 7.3.2) names the
   12Mil file. Following the Read-Me's own file-purpose assignments is the only
   provenance-based selection available; it is NOT a statement about which reduction is right.
3. **Mark the 7 differing columns `# UNVERIFIED` on the 63 shared RDGs** and exclude them
   from any claim that needs TTR30/ETA30 finer than ~7e-4 relative. The clearance work
   slope (-1.16 %) is ~16x the worst-case ambiguity, so slope-level work-channel claims
   survive; absolute-level station-30 efficiency claims at the 1e-4..1e-3 level do not.
4. Do NOT prefer a file merely for being newer; do NOT average the two reductions.
   TPR30 and all station-70 quantities are overlap-stable and need no flag.
5. Open question for NASA (herbert.harrison@nasa.gov per Read-Me): which station-30
   temperature reduction is current, and why was RDG 385 dropped from allClearance.

DONE.
