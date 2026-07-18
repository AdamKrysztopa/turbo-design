# Inventory — what is actually in the archive

**Source:** computed against `data/NASA-HECC-Data-Archive/` on 2026-07-17. Full working:
`appendix-inventory.md`. **Every number here was computed this session, not recalled.**

226 files, 180 MB, read-only, untracked (`.git/info/exclude`, pattern `data/`).

---

## 1. The shape of it

```
HECC Vaned Configuration/       Data (map + stage inlet surveys), Coordinates x3, STEP models
HECC Vaneless Configuration/    Data - Baseline Metal Inlet, Data - Transition Duct Inlet
                                (incl. Impeller Exit Surveys), Coordinates, STEP models
Inspection Reports/             blade inspection, vaned diffuser inspection
Publications/                   6 PDFs (Robles Vega 2024 Parts 1-2, Harrison 2024 Part 3,
                                Harrison 2023, Medic 2017, Braunscheidel 2015)
HECC Data Read-Me.pdf
```

Three channel dictionaries (`*_metaData.csv`, 417–478 channels each) carry `CN / DESCRIPTION / UNITS
/ CAT / SCAT / R / THETA / Z / SPAN` — i.e. **the physical location of every probe**, which is what
lets us map channels onto meanline stations at all.

## 2. The sweeps that genuinely exist

| # | sweep | extent | confounded with |
|---|---|---|---|
| 1 | **Speed** | 70/75/85/90/95/100/105 % Nc — **147 vaned points**; tduct 75–100; BMI 85–100 | — (70 and 105 % exist **vaned only**) |
| 2 | **Throttle** | surge → hard choke, 10–29 pts/line | — |
| 3 | **Exit clearance** | **12/18/24/30 mil, 193 pts** | ⚠️ **VANELESS ONLY** — no vaned clearance sweep exists, so clearance is confounded with diffuser type |
| 4 | **Seal ΔP** | ~0.5 vs ~0.0 PSID, 54 pts | tduct / 12 mil only |
| 5 | **Diffuser type** | vaned vs vaneless, **same impeller** | inlet hardware differs too |
| 6 | **Inlet hardware** | baseline metal (BMI) vs transition duct (TD) | — |
| 7 | **TD00 vs TD01** | — | — |

**Sweeps 3, 4 and 7 are confounded with diffuser type.** That is a real limitation, not a
presentational one: there is no vaned clearance sweep, so no clearance result transfers to the
configuration our anchor is measured on.

## 3. ⭐ The decomposition channels

**Every one of the 147 vaned rows carries BOTH:**

- `TPR70` / `ETA70` — **stage** (what the paper scores today)
- `TPR30` / `ETA30` — **impeller-only**, split at **R = 9.108 in**

Same rig. Same instrumentation. Same run. **This retires the paper's stage-vs-impeller-only
confound on HECC** (doc 37 §5: *"the confound the paper has to argue around"*) — and it does so on
the full map, not at a handful of survey points.

⚠️ **R = 9.108 in is NOT the impeller trailing edge.** r₃/r₂ = 9.108/8.497 = **1.072** (doc 37 §5.1);
our model's `r_te` = 0.21572 m. **~7 % of vaneless-space swirl decay sits between the model's station
2 and this plane**, and E-R8 measured a station shift as worth **3.60 pp on CC3**. Whether the model
can be propagated across that gap without injecting the diffusion model under test is **the open
question** that decides if E-R13b is scoreable at all (`03` §2, E-R13b).

`B2 = 0.6090 in` is stated directly — so the b₂ rule (CLAUDE.md rule 4) stops being a derivation we
could get backwards.

## 4. The traps

| trap | evidence | consequence |
|---|---|---|
| Survey filename `TPR` = impeller **`TPR30`**, not stage `TPR70` | verified across **all 73** survey files | up to **26 %** wrong (2.793 vs 3.531) |
| `TCEXSET − TCEX1 = +3.000 mil exactly` (vaned, vaneless-BMI); **0.000** in tduct | computed | a vaned "12 mil" line may really be **~9 mil**. **Unresolved — needs the Read-Me** (`01` F4) |
| **Row 1 of every survey file is `MEAN`** | computed | corrupts any survey integration |
| **No torque channel** in any of the three dictionaries | computed | **parasitic work cannot be separated from internal loss.** Permanent limit (`02` §3) |

## 5. Against what we already held

| our file | verdict |
|---|---|
| `data/hecc/flowpath_hub.csv`, `flowpath_shroud.csv` | **EXACT match** to the archive's design-intent hot flowpath — **350/350** and **310/310** coordinates at **7 dp**. Provenance clean. |
| `data/hecc/map_vaned.csv` | **Plot digitisation.** 0 of 20 rows reproducible; `rpm = 21789` attained by no archive row (real: 21747.0–21787.2, mean 21766.0); no provenance header; read by no repo code. **Superseded 147:20.** See `01` F1. |

**The geometry was sourced. The map was drawn.** That contrast is the finding.
