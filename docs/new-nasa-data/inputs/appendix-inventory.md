# NASA HECC Data Archive — Data Inventory

Archive root: `/Users/adamkrysztopa/projects/aviation/turbo-design/data/NASA-HECC-Data-Archive` (read-only)
Review date: 2026-07-17. Every number below was computed in-session by parsing the files.
Nothing here is quoted from memory or from a publication.

---

## 0. Top-level file census

| ext | count |
|---|---|
| csv | 180 |
| txt | 33 |
| pdf | 9 |
| stp | 2 |
| STEP | 1 |
| lnk | 1 |

Three configurations:

- **HECC Vaned Configuration** — `Data/` (1 map CSV + 1 metaData + 14 Stage Inlet Surveys), `Coordinates/`, `Models/`
- **HECC Vaneless Configuration / Data - Baseline Metal Inlet** — 1 map CSV + 1 metaData
- **HECC Vaneless Configuration / Data - Transition Duct Inlet** — 4 map CSVs + 1 metaData + 59 Impeller Exit Surveys

`HECC Vaneless Configuration/Coordinates/notes.txt` reads, in full:
`See vaned configuration for impeller coordinates.`

**There is NO separate data-flag key file.** `CFLAG`, `DFLAG`, `TDFLAG`, `UFLAG` descriptions all say
"see read me file / data flag key file for interpretation", and the only such artifact in the archive is
`HECC Data Read-Me.pdf`. Flag semantics are therefore **not resolvable from the CSVs alone.**

---

## 1. What is one row?

### 1a. Operating-point map CSVs — **one row = one steady-state reading (operating point)**

Each row carries the full ~400-channel instrument record for one `RDG` (reading number).

| file | data rows | cols |
|---|---|---|
| `HECC Vaned Configuration/Data/HECCvanedData_12MilExitClearance.csv` | **147** | 475 |
| `.../Data - Baseline Metal Inlet/HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv` | **50** | 420 |
| `.../Data - Transition Duct Inlet/HECCtductData_TD00_12MilExitClearance_CLSDP0.csv` | **54** | 396 |
| `.../Data - Transition Duct Inlet/HECCtductData_TD00_12MilExitClearance.csv` | **64** | 396 |
| `.../Data - Transition Duct Inlet/HECCtductData_TD00_allClearance.csv` | **193** | 396 |
| `.../Data - Transition Duct Inlet/HECCtductData_TD01_12MilExitClearance.csv` | **66** | 396 |

### 1b. Survey CSVs — **one row = one probe immersion, at a fixed operating point**

Same ~400-channel record repeated per probe position. **The first data row of every survey file is
labelled `MEAN`** (an aggregate over the traverse), not an immersion — it must be dropped before
treating rows as spanwise samples.

| group | files | data rows/file (excl. MEAN) | cols |
|---|---|---|---|
| Stage Inlet Surveys (vaned) | 14 | 42–47 | 477 |
| Impeller Exit Surveys / Flow Angle (tduct) | 33 | 27–29 | 416 |
| Impeller Exit Surveys / Total Temperature (tduct) | 26 | 25–27 | 410 |

Note the Tt-survey header's first column name is **empty string** (holds RDG / `MEAN`), unlike the other
two groups which name it `RDG`.

### 1c. Coordinate files — one row = one geometry point

- As-manufactured impeller/vane sections (CSV): columns `X, R*THETA, R`, 400 rows/section, 15 sections
  main + 15 splitter (hot, with fillets); cold set adds vaned-diffuser main/splitter/EGV (12 sections each).
- Design-intent (hot, no fillets) `.txt`: columns `X R*THETA R`, 201 points × 11 sections main +
  11 splitter; flowpath hub 350 pts / shroud 310 pts (2 cols `X R`).
- As-manufactured cold flowpath CSV: hub 744 rows, shroud 538 rows, cols `X, R`.

---

## 2. metaData.csv decode — the channel dictionary

Three dictionaries, **with different column ORDER** (a parser must go by name, not position):

- vaned: `CN, DESCRIPTION, UNITS, CAT, SCAT, R, THETA, Z, SPAN, DPITCH, EGVPITCH` — **477 channels**
- vaneless BMI: `CN, DESCRIPTION, CAT, SCAT, UNITS, R, THETA, Z, SPAN, SETTINGANGLE` — **422 channels**
- tduct: `CN, CAT, SCAT, UNITS, R, THETA, Z, SPAN, SETTINGANGLE, DESCRIPTION, DPITCH, EGVPITCH` — **416 channels**

### Categories (CAT)

| CAT | vaned | BMI | tduct |
|---|---|---|---|
| AERO | 415 | 383 | 363 |
| CALC | 60 | 37 | 51 |
| FLAG | 2 | 2 | 2 |

### Sub-categories (SCAT), AERO only

| SCAT | meaning | vaned | BMI | tduct |
|---|---|---|---|---|
| PS | wall static pressure | 302 | 316 | 270 |
| PT | total pressure | 62 | 34 | 34 |
| TT | total temperature | 28 | 10 | 24 |
| TM | metal temperature | 15 | 14 | 14 |
| DP | differential pressure | 3 | 3 | 3 |
| TC | tip clearance | 3 | 3 | 3 |
| PROBE | traverse probe raw | – | – | 12 |
| RPM / MISC / RH | – | 1/1/0 | 1/1/1 | 1/1/1 |

### UNITS — US customary, as expected

Vaned: `PSIA` 374, `DEG R` 31, `DEG F` 17, `PSID` 3, `RPM` 3, `MIL` 3, `FT/S` 3, `BTU/LBM` 3,
`LBM/FT-S` 3, `LBM/FT^3` 3, `LBM/S` 2, `PCT` 2, `IN` 1, `mil` 1, `DATETIME` 1, blank 27.
tduct additionally has `DEG` 8 (probe angles). **Note `MIL` vs `mil` are both used** — case-insensitive
matching required. **27–37 channels have blank UNITS**, including several `CALC` ratios (dimensionless,
fine) but also, in tduct, `CLSDP` and `PBAROM` whose units are blank though they are PSID/PSIA elsewhere.

### The channels you asked for

| quantity | channel | units | notes |
|---|---|---|---|
| physical mass flow | `MDOT` | LBM/S | CALC |
| **corrected mass flow** | `MDOTC` | LBM/S | CALC, corrected to station 0 |
| shaft speed (physical) | `NMECH` | RPM | AERO |
| **percent corrected speed** | `NC` | (labelled RPM — **mislabelled; it is a percent**) | CALC |
| corrected speed (absolute) | `NCRPM` | RPM | CALC |
| inlet total pressure | `P0001`,`P0002` (AERO, PSIA); `P00` (CALC) | PSIA | station 0 |
| inlet total temperature | `T00` (CALC); plenum TT AERO channels | DEG R | station 0 |
| **diffuser-LE total pressure** | `P03` | PSIA | station 3, area-averaged, r = 9.108 in |
| **stage exit total pressure** | `P07`, plus `P07WR` (circumferential reconstruction, Lou et al. 2021) | PSIA | station 7 |
| stage exit total temperature | `T07`, `T07WR` | DEG R | station 7 |
| static pressures | 270–316 `PS` channels per config | PSIA | see plane table below |
| **torque** | **ABSENT** | — | no torque channel in any of the three dictionaries |
| tip clearance | `TCIN1` (inducer), `TCKN1` (knee), `TCEX1` (trailing edge) | MIL/mil | AERO, measured |
| clearance setpoint | `TCEXSET` | mil | CALC, "details in read-me" |
| **seal differential pressure** | `CLSDP` — backface labyrinth seal ΔP | PSID | AERO |
| derived performance | `TPR30`, `TPR70`, `TTR30`, `TTR70`, `ETA30`, `ETA70`, `ETAPOLY70`, `ETAPOLY30` | – | CALC |
| useful geometry | `B2` = impeller exit blade height | IN | **constant 0.6090 in across all 147 vaned rows** |
| useful nondim | `MACHU2` (machine Mach), `M3` (diffuser LE Mach) | – | CALC |

### R / THETA / Z / SPAN — yes, these locate the probes

They are populated for the large majority of channels and are the *measurement plane* key:

| config | with R | with THETA | with Z | with SPAN | of total |
|---|---|---|---|---|---|
| vaned | 387 | 378 | 366 | 373 | 477 |
| BMI | 341 | 341 | 299 | 341 | 422 |
| tduct | 325 | 325 | 309 | 307 | 416 |

Units are **inches** for R and Z, **degrees** for THETA, **percent** for SPAN (0 = hub, 100 = shroud).
Non-located channels are the CALC/FLAG rows and plenum/orifice/barometric instruments — as expected.

**Measurement planes recoverable from R/Z/SPAN (vaned config):**

| family | n | R (in) | Z (in) | SPAN | distinct THETA |
|---|---|---|---|---|---|
| Inlet hub static | 20 | 1.58–3.50 | −12.73…−1.59 | 0 | 2 |
| Inlet shroud static | 22 | 4.21–8.51 | −11.18…−0.10 | 100 | 4 |
| Impeller shroud static | 22 | 4.27–8.42 | 0.15–4.64 | 100 | 2 |
| Impeller backplate static | 10 | 4.25–7.64 | – | – | 2 |
| **Impeller TE shroud static** | 7 | **8.50** | 4.65 | 100 | 7 |
| **Vaneless space static** | 4 hub / 7 shroud | **8.80** | 5.27 / 4.69 | 0 / 100 | 4 / 7 |
| **Modular vane (diffuser LE) rake PT** | 14 | **9.10** | 4.78–5.20 | 12.5–87.5 | 2 |
| Modular vane hub/shroud static | 2 / 2 | 9.10 | 5.27 / 4.71 | 0 / 100 | 2 / 2 |
| Diffuser hub/shroud static | 44 / 52 | 9.01–11.27 | 5.26–5.36 / 4.41–4.79 | 0 / 100 | 44 / 52 |
| Bend hub/shroud static | 9 / 9 | 11.50–12.28 | 4.84–6.13 | 0 / 100 | 9 / 9 |
| EGV hub/shroud static | 31 / 59 | 11.83–12.30 | 6.46–9.25 | 0 / 100 | 31 / 45 |
| Instrumented EGV PT (EGV LE) | 9 | 11.95–12.18 | – | 25–75 | – |
| **Stage exit PT** | 36 | 11.91–12.27 | **9.25** | 9.61–91.99 | **12** |
| Stage exit TT (12 rakes × 2 elements) | 24 | 12.00–12.19 | 9.25 | 30.21 / 73.68 | 1 each |

Key implications for a meanline model:
- Impeller TE static is at **R = 8.50 in**; the diffuser-LE (station 3) plane is at **R = 9.108 in**
  (stated explicitly in the tduct `P03` description). The vaneless-space taps sit between, at R = 8.80 in.
- Impeller exit **b₂ = 0.6090 in** is given directly as channel `B2` — no need to infer it.
- Stage exit (station 7) is **Z = 9.25 in** in the vaned config but **Z = 8.00 in** in both vaneless
  configs (R 11.91–12.14). **The two configurations do not share an exit plane.**
- Vaneless configs have **impeller-exit PT and TT rakes at R = 9.11 in, SPAN 10–90%** (9–14 channels)
  that the vaned config does not have. Vaned config instead has the modular-vane rake at R = 9.10 in.

---

## 3. The operating-point maps — what sweeps genuinely exist

`TCEXSET` bins cleanly to 12 / 18 / 24 / 30 mil. `NC` bins to 70/75/85/90/95/100/105 %.

### 3.1 VANED, 12-mil exit clearance — `HECCvanedData_12MilExitClearance.csv` — 147 pts

| Nc % | n | MDOTC (lbm/s) | TPR70 | ETA70 |
|---|---|---|---|---|
| 70 | 14 | 4.788–6.334 | 1.902–2.373 | 0.6318–0.8354 |
| 75 | 13 | 5.577–7.051 | 2.077–2.676 | 0.6242–0.8350 |
| 85 | 23 | 7.435–8.638 | 2.425–3.380 | 0.6041–0.8366 |
| 90 | 27 | 8.276–9.537 | 2.736–3.809 | 0.6233–0.8333 |
| 95 | 24 | 9.306–10.516 | 3.053–4.299 | 0.6292–0.8316 |
| 100 | 29 | 10.301–11.560 | 3.394–4.822 | 0.6337–0.8268 |
| 105 | 17 | 11.486–12.523 | 3.759–5.370 | 0.6315–0.8178 |

Overall: MDOTC 4.788–12.523 lbm/s (2.1720–5.6804 kg/s), TPR70 1.902–5.370, TPR30 2.447–5.954,
ETA70 0.6041–0.8366, ETA30 0.8685–0.9182, NC 69.81–104.99, NCRPM 15211–22876, MACHU2 1.011–1.520.

**Speedlines run from surge to hard choke.** On the 100 % line, MDOTC saturates near 11.5 lbm/s while
TPR70 collapses 4.82 → 3.39 and ETA70 0.827 → 0.634. The low-efficiency tail is the choke branch, not
bad data. **7 speeds, ONE clearance (12 mil), ONE seal setting (CLSDP ≈ 0.42–0.56 PSID).**
There is **no clearance sweep and no seal sweep in the vaned configuration.**

### 3.2 VANELESS, Baseline Metal Inlet, 12-mil — 50 pts

| Nc % | n | MDOTC | TPR70 | ETA70 |
|---|---|---|---|---|
| 85 | 10 | 6.895–9.116 | 3.146–3.281 | 0.8161–0.8506 |
| 90 | 11 | 7.724–9.817 | 3.530–3.695 | 0.8195–0.8454 |
| 95 | 15 | 8.211–10.754 | 3.964–4.188 | 0.8156–0.8441 |
| 100 | 14 | 8.989–11.673 | 4.400–4.757 | 0.8158–0.8381 |

`CFLAG = 8.0` for all 50 rows (vaned map has `CFLAG = 1`). `ETA30` is **absent** from this file.

### 3.3 VANELESS, Transition Duct Inlet — 4 files

| file | rows | TDFLAG | CLSDP (PSID) | speeds | clearances |
|---|---|---|---|---|---|
| `TD00_12MilExitClearance.csv` | 64 | 0 | 0.4948–0.5091 | 75,85,90,95,100 | 12 |
| `TD00_allClearance.csv` | 193 | 0 | 0.4912–0.5213 | 75,85,90,95,100 | **12,18,24,30** |
| `TD00_12MilExitClearance_CLSDP0.csv` | 54 | 0 | **−0.0011–0.0075** | 85,90,95,100 | 12 |
| `TD01_12MilExitClearance.csv` | 66 | **1** | 0.4964–0.5123 | 75,85,90,95,100 | 12 |

`TD00_allClearance.csv` Nc × TCEXSET matrix (points per cell):

| Nc % | 12 mil | 18 mil | 24 mil | 30 mil |
|---|---|---|---|---|
| 75 | 13 | 12 | – | – |
| 85 | 13 | 13 | 13 | – |
| 90 | 12 | 12 | 12 | – |
| 95 | 14 | 13 | 14 | – |
| 100 | 13 | 13 | 13 | 13 |

The clearance effect is clean and monotonic — at 100 % Nc, peak ETA70 falls 0.8270 → 0.8249 → 0.8220 →
0.8178 for 12 → 18 → 24 → 30 mil, and max TPR70 falls 4.725 → 4.690 → 4.648 → 4.601.

**Redundancy check (computed):** `TD00_12MilExitClearance.csv` is essentially the 12-mil slice of
`TD00_allClearance.csv`. 63 of its 64 `RDG`s appear in `allClearance`; RDG 385 is **only** in the
12-mil file. Headers are identical. All 63 shared readings differ **only** in the station-3 derived
columns (`A03`, `RHO03`, `GAMMA03`, `H03`, `TTR30`, `ETA30`, `ETAPOLY30`) at ~1e-4 relative — i.e. the
two files were post-processed in separate passes. Raw AERO channels are identical.

`CLSDP0` (RDG 481–555) and `TD01` (RDG 2697–2762) share **zero** RDGs with `TD00_allClearance`
(RDG 202–460) — they are genuinely separate test entries.

### 3.4 Genuinely independent sweeps — enumerated

| # | sweep | levels | evidence |
|---|---|---|---|
| 1 | **Corrected speed** | 70,75,85,90,95,100,105 (vaned); 75–100 (tduct); 85–100 (BMI) | `NC` |
| 2 | **Throttle (surge→choke) along each speedline** | 10–29 pts/line | `MDOTC`/`TPR70` |
| 3 | **Exit tip clearance** | 12/18/24/30 mil — **tduct/vaneless only** | `TD00_allClearance` |
| 4 | **Backface labyrinth seal ΔP** | ~0.5 PSID vs ~0.0 PSID — **tduct, 12 mil only** | `CLSDP0` file, 54 pts |
| 5 | **Diffuser type** | vaned vs vaneless | separate configs |
| 6 | **Inlet hardware** | baseline metal inlet vs transition duct | BMI vs tduct |
| 7 | **Transition duct config** | TD00 vs TD01 (`TDFLAG` 0/1) | 64 vs 66 pts |

Sweeps 3, 4 and 7 are **confounded with diffuser type** — they exist only vaneless. There is no vaned
clearance sweep. Conversely sweep 1's 70 and 105 % lines exist only vaned.

### 3.5 ⚠️ `TCEXSET` is not `TCEX1`, and the offset is not consistent across files

Computed exactly:

- vaned map, vaneless-BMI map, and **all 14 inlet-survey files**: `TCEXSET − TCEX1 = +3.000000 mil`, every row.
- all tduct files: `TCEXSET − TCEX1 = 0.000000`, every row.

So in the vaned and BMI datasets the *measured* trailing-edge clearance on a "12 mil" speedline is
actually **8.50–9.49 mil**, and the label 12 comes from `TCEXSET`. In the tduct files the "12 mil" label
matches the measurement (11.72–12.37 mil). **Anyone comparing vaned-12mil to tduct-12mil is comparing
~9 mil of real clearance against ~12 mil.** The `TCEXSET` description says "Details in read-me file" —
the Read-Me PDF must be read before this offset is used or explained. **Flagged as unresolved.**

---

## 4. The surveys

### 4.1 Filename convention — DECODED, with one trap

Pattern: `[TD<n>_]<NNN>Nc_<CC>exitTC_<S.S>labSeal_<M.MM>mdot_<P.PP>TPR`

| token | maps to | verification |
|---|---|---|
| `NNN Nc` | `NC`, **floored** to integer | `069`→NC 69.71; `084`→84.61; `099`→99.70 |
| `CC exitTC` | `TCEXSET`, **rounded** | `16`→15.95; `13`→12.84; `12`→12.49 |
| `S.S labSeal` | `CLSDP` in PSID | `0.5`→0.501–0.536; `0.0`→~0.00 |
| `M.MM mdot` | **`MDOTC`** (lbm/s), traverse mean | matches to ±0.005 on all 73 files |
| **`P.PP TPR`** | **`TPR30` — the IMPELLER pressure ratio, NOT stage `TPR70`** | see below |
| `TD<n>` | `TDFLAG` | only on impeller-exit surveys, all `TD0` |

**The `TPR` token is `TPR30`, not `TPR70`.** Verified on every survey file. Examples:

| file | filename TPR | actual TPR70 | actual TPR30 |
|---|---|---|---|
| `inletFlowAngleSurvey_069Nc_16exitTC_0.5labSeal_5.88mdot_2.48TPR` | 2.48 | **2.261** | **2.485** |
| `inletFlowAngleSurvey_084Nc_13exitTC_0.5labSeal_8.58mdot_3.53TPR` | 3.53 | **2.793** | **3.531** |
| `inletFlowAngleSurvey_099Nc_13exitTC_0.5labSeal_11.45mdot_5.02TPR` | 5.02 | **3.986** | **5.024** |
| `impellerExitTtSurvey_TD0_090Nc_12exitTC_0.5labSeal_7.98mdot_4.15TPR` | 4.15 | **3.719** | **4.154** |

The discrepancy is up to **26 %** (2.793 vs 3.531). Treating the filename TPR as stage PR is a silent,
plausible-looking error of exactly the kind this project's rules warn about.

### 4.2 Stage Inlet Surveys — vaned config, 14 files

Measured: 3-hole cobra probe traversed across the inlet passage at **Z = −1.0 in**.
Derived channels `PROBESPAN` (PCT, "hub 0 % / shroud 100 %") and `INLETPT` (PSIA, "Total pressure
calculated from inlet survey 3-hole cobra probe"). Each row is one immersion; each file also carries the
full 477-channel machine state, so the operating point is fully specified per row.

Condition matrix (files per cell), all `labSeal = 0.5`:

| Nc | 12 mil | 13 mil | 14 mil | 15 mil | 16 mil | total |
|---|---|---|---|---|---|---|
| 69 | – | – | – | – | 1 | 1 |
| 74 | – | – | – | 1 | 1 | 2 |
| 84 | 1 | 1 | 1 | – | – | 3 |
| 89 | 2 | 1 | – | – | – | 3 |
| 94 | 1 | 2 | – | – | – | 3 |
| 99 | – | 2 | – | – | – | 2 |

MDOTC 5.88–11.45 lbm/s; TPR30 2.48–5.14.

Traverse coverage is **not uniform** — two distinct grids appear:
`2.39 → 100.33 % span` (9 files) and `3.57 → 101.14 % span` (4 files).

> **⚠️ `inletFlowAngleSurvey_069Nc_16exitTC_0.5labSeal_5.88mdot_2.48TPR.csv` is anomalous.**
> Its 46 immersions span `PROBESPAN` **100.85–101.77 %** only — 18 distinct positions crammed above
> 100 % span, i.e. at/outside the shroud. This is not a passage traverse. Either the probe did not
> deploy or `PROBESPAN` is mis-derived for this reading. **Do not use this file as a spanwise inlet
> profile without resolving it against the Read-Me.** Ambiguous — not guessing.
>
> Note also that all other files reach ≥100.33 %, i.e. `PROBESPAN` legitimately exceeds 100 % at the
> shroud end. The 0–100 % normalisation is not a hard bound.

Note the "exitTC" spread 12–16 mil here is **incidental drift, not a designed clearance sweep** — the
14 surveys were taken at whatever clearance the rig held. Combined with the +3.000 mil `TCEXSET` offset
(§3.5), the real TE clearance across these surveys is ~9–14 mil.

### 4.3 Impeller Exit Surveys — transition-duct/vaneless config only

**There is no "Total Pressure" subfolder.** The two subfolders are `Flow Angle` (33 files) and
`Total Temperature` (26 files). **Total pressure is nonetheless present** — it lives inside the
Flow Angle files as `MV1PT`/`MV2PT` ("Total pressure calculated from modular vane N 3-hole cobra probe").

Two independent traversing cobra probes, **modular vane 1 and modular vane 2, both at R = 9.108 in**
(the diffuser-LE / station-3 plane), at two different THETA. Channels:

| channel | units | meaning |
|---|---|---|
| `MV1SPAN`/`MV2SPAN` | PCT | probe location, **hub = 0 %, shroud = 100 %** |
| `MV1PANGLE`/`MV2PANGLE` | DEG | flow angle relative to the probe, +ve to the left ULD |
| `MV1ALPHA`/`MV2ALPHA` | DEG | **absolute flow angle from the RADIAL direction** = `PACnn − MVnPANGLE` |
| `MV1PT`/`MV2PT` | PSIA | total pressure from the 3-hole probe |
| `MV1TT`/`MV2TT` | DEG R | total temperature probe |
| `MV1CC/CL/CR` | PSIA | raw 3-hole centre / left / right pressures |

Sample traverse grid (`085Nc_12exitTC_..._10.16mdot`), 28 distinct `MV1SPAN` values:
7.5, 10, 12.5, 15, 17.5, 20, 25, 30, 35, 40, 45, 50, 55, 60, 61, 65, 70, 75, 80, 82.5, 85, 87.5, 90,
92.5, 95, 97.5, 100, 105 % span. Measured ranges on that file: `MV1ALPHA` 61.85–94.66°,
`MV2ALPHA` 62.88–102.13°, `MV1PT` 25.56–41.94 PSIA. The Tt survey grid starts at 12.5 % span (25 values).

> **⚠️ In the Flow Angle files, `MV1TT` is the constant sentinel `−18000.0000` on every row** —
> the TT element is not populated there. Temperature must come from the Total Temperature files.
> (In those, `MV1TT` 736.18–768.19 °R and `MV2TT` 740.88–773.50 °R on the 085Nc/10.17mdot case.)

Condition matrices (files per cell), all `TD0`:

**Flow Angle (33 files)** — 32 at `0.5labSeal`, **1 at `0.0labSeal`** (`100Nc_12exitTC_..._11.03mdot_5.11TPR`)

| Nc | 12 mil | 18 mil | 24 mil | 30 mil | total |
|---|---|---|---|---|---|
| 85 | 3 | 1 | 1 | – | 5 |
| 90 | 3 | 1 | 1 | – | 5 |
| 95 | 3 | 1 | 1 | – | 5 |
| 100 | 9 | 3 | 3 | 3 | 18 |

**Total Temperature (26 files)** — 25 at `0.5labSeal`, **1 at `0.0labSeal`**

| Nc | 12 mil | 18 mil | 24 mil | 30 mil | total |
|---|---|---|---|---|---|
| 85 | 3 | – | – | – | 3 |
| 90 | 3 | – | – | – | 3 |
| 95 | 3 | – | – | – | 3 |
| 100 | 9 | 3 | 3 | 2 | 17 |

mdot 7.24–12.51 lbm/s; TPR30 token 3.30–5.34.

The **clearance sweep at the impeller exit plane is essentially a 100 %-Nc experiment**: only at 100 % Nc
do all four clearances have ≥2 throttle points each. At 85/90/95 % the 18/24 mil cells hold a single
near-peak-efficiency point apiece, and Tt is not surveyed off 12 mil at all.

---

## 5. Cross-reference with the repo's existing `data/hecc/`

### 5.1 `flowpath_hub.csv` / `flowpath_shroud.csv` — **EXACT match. Provably from this archive.**

Against `HECC Vaned Configuration/Coordinates/HECC Design-Intent Stage Coordinates (Hot, No Fillets)/HECCvanedCoordinates_flowpathCoordinates_{hub,shroud}.txt`,
converting archive inches × 0.0254:

| | archive rows | repo rows | exact coordinate matches (7 dp) |
|---|---|---|---|
| hub | 350 | 350 | **350 / 350** |
| shroud | 310 | 310 | **310 / 310** |

Ranges agree exactly: hub x −0.127000–0.297158 m, r 0.037959–0.301464 m; shroud x −0.127000–0.297157 m,
r 0.106938–0.312547 m. The repo files are a clean unit conversion of the **design-intent hot, no-fillet**
flowpath — **not** the as-manufactured cold set also present in the archive.

### 5.2 `blade_angles.csv` — consistent, structurally traceable

11 span rows (0–100 by 10) with `n_points = 201` each — matching the archive's 11 design-intent
`impeller_main_blade_section_NN.txt` files at 201 points apiece. `r_te_m` ≈ 0.215685–0.215749 m
= 8.492–8.494 in, consistent with the archive's impeller-TE static tap radius of **8.50 in** and with
`B2` at that station. Not bit-for-bit verified (angles are derived, not raw coordinates), but the
provenance chain is coherent.

`vane_angles.csv` carries its own generated-by header citing NASA/CR-2014-218114/REV1 Appendix C
Tables C.25–C.30 — **a different source from this archive.** The archive's vaned-diffuser/EGV
coordinates (cold, with fillets; and design-intent hot txt) could now supersede or check it.

### 5.3 🛑 `map_vaned.csv` — **NOT from this archive. Consistent in trend, but reproduces nothing.**

`data/hecc/map_vaned.csv`: 20 rows, all `speed_pct = 100`, all `rpm = 21789`,
mdot 4.68697–5.23945 kg/s, `PR_tt` 3.4105–4.8323, `eta_tt` 0.634308–0.828254.

The archive's vaned 100 % speedline (29 pts, 12 mil) covers MDOTC 10.301–11.560 lbm/s
= 4.6724–5.2436 kg/s, TPR70 3.394–4.822, ETA70 0.6337–0.8268. **The same physical speedline.**

But it is **not the same numbers**:

| test | result |
|---|---|
| repo rows exactly reproducible from archive (tol 1e-6 on mdot, PR, eta) | **0 / 20** |
| distinct archive `RDG`s claimed as nearest neighbour by the 20 repo rows | **16** — RDG 3303 and RDG 5098 are each claimed by **3 different repo rows** |
| max abs nearest-neighbour residual, corrected mass flow | **0.619 %** |
| max abs nearest-neighbour residual, total pressure ratio | **0.722 %** |
| max abs residual, isentropic efficiency | **0.00289** |
| max abs residual, polytropic efficiency | **0.00246** |
| repo `rpm` = 21789 (constant) vs archive `NCRPM` on that line | archive **21747.0–21787.2**, mean 21766.0 — **never reaches 21789**; repo constant is **+23.0 rpm** above the archive mean |
| archive `NMECH` (physical) on that line | 21302.3–22116.7 — repo's constant matches neither |

Three separate repo rows collapsing onto one archive reading, at 0–0.7 % scatter, with a hand-round
constant rpm that no archive row attains, is the signature of a **map digitised from a published
figure**, not extracted from these CSVs. Supporting evidence:

- `map_vaned.csv` carries **no provenance header**, unlike `vane_angles.csv` which does.
- `grep` finds **zero references to `map_vaned` anywhere in the repo** (`*.py`, `*.md`, `*.toml`) —
  it is not read by any driver or test.
- `grep` finds **zero occurrences of `21789`** anywhere else in the repo.
- Its only git history is `63d9a15 fix(centrifugal): rehome flowpath_builder and hecc_stage out of my_scripts`.

**Verdict: consistent with the archive to well under 1 %, but a subset of it in no sense.**
Its 20 points are a hand-derived approximation of 16 of the archive's 29 measured 100 %-Nc points.
The archive supersedes it outright.

### 5.4 What the archive adds over `data/hecc/`

| | repo today | archive |
|---|---|---|
| vaned map points | 20 | **147** |
| vaned speeds | 1 (100 %) | **7** (70,75,85,90,95,100,105) |
| vaneless map points | 0 | **50 + 193 + 54 + 66** |
| clearance levels | 0 | **4** (12/18/24/30 mil, vaneless) |
| seal ΔP levels | 0 | **2** (~0.5 / ~0.0 PSID, vaneless 12 mil) |
| impeller-only PR/eta (`TPR30`/`ETA30`) | none | **on every map row** — splits impeller from diffuser loss |
| spanwise surveys | none | **73 files** (14 inlet, 33 exit angle+PT, 26 exit Tt) |
| exit blade height `B2` | inferred | **stated: 0.6090 in** |

`TPR30`/`ETA30` are the single most decision-relevant addition: the project's falsification result is
stated on **stage** PR, where impeller and diffuser errors are summed. The archive lets the residual be
split at R = 9.108 in for **all 147 vaned points**, on the same rig, same instrumentation.

---

## 6. Caveats and unresolved items

1. **`TCEXSET − TCEX1 = +3.000 mil exactly** in the vaned and vaneless-BMI datasets, `0.000` in tduct.
   Unresolved without the Read-Me PDF. Blocks any vaned-vs-vaneless clearance comparison.
2. **Filename `TPR` = `TPR30` (impeller), not `TPR70` (stage).** Up to 26 % apart. Verified on all 73 files.
3. **Flag semantics (`CFLAG`, `DFLAG`, `TDFLAG`, `UFLAG`) are undocumented in the CSVs.** Only
   `HECC Data Read-Me.pdf` has the key. Observed: vaned `CFLAG=1`, BMI `CFLAG=8.0`, tduct `CFLAG=0.0`;
   `DFLAG=1` everywhere; `TDFLAG` 0 or 1.
4. **First data row of every survey file is `MEAN`**, not an immersion.
5. **`MV1TT = −18000` sentinel** throughout the Flow Angle survey files.
6. **`inletFlowAngleSurvey_069Nc_16exitTC_...`** traverses only 100.85–101.77 % span. Anomalous; unexplained.
7. **`NC` is declared `UNITS = RPM`** in all three metaData files but is a **percent** (values 69.8–105.0).
   The dictionary is wrong here.
8. **`MIL` and `mil`** both occur as unit strings; `PSIA`/`PSID`/blank inconsistently applied to `CLSDP`
   across configs. Parse unit strings case-insensitively and do not trust blanks.
9. **No torque channel exists.** Work input can only be had thermodynamically (`TTR70`/`TTR30`), which
   means **parasitic work cannot be separated from internal loss by measurement** — the archive does not
   break that confound.
10. **`TD00_12MilExitClearance.csv` vs `TD00_allClearance.csv`**: 63/64 RDGs shared, differing only in
    station-3 derived columns at ~1e-4. Pick one; do not pool them as independent points. RDG 385 exists
    only in the 12-mil file.
11. The archive holds **both** as-manufactured (cold and hot, with fillets) and design-intent (hot, no
    fillets) geometry. The repo currently uses design-intent hot. As-manufactured is a genuinely
    different input and is now available for a geometry-sensitivity check.
