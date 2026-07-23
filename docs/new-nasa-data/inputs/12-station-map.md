# 12 — The station map: rig test stations ↔ model stations

**What this is.** Every spatial location the HECC rig instruments, mapped to the station the meanline
model produces, so we know exactly which measured channel each model quantity can be validated against.
Generated from the archive `*_metaData.csv` channel dictionaries and the model's own station list
(`solver.py` `stations.{impeller_le,impeller_te}` + `stage_states[0..2]`).

**Read it as:** a *test station* is a plane where the rig has taps; a *model station* is where the
meanline solve produces a station-averaged state (`P` static, `P0` total, `T0`, `M`, angles). A meanline
model has **no intermediate passage stations** — it gives one averaged state per named plane, so the
dense within-passage tap arrays (impeller shroud profile, ~96 diffuser statics) validate the model's
*endpoint* states, not a continuous profile.

---

## The map

| # | test station (rig) | radius | measured channels (rig) | **model station** | model quantity | wired? |
|---|---|---|---|---|---|---|
| **0** | Inlet / plenum | — | `P00` (+cobra `INLETPT`), `T00`, 42 hub+shroud statics, `MDOT`/`MDOTC` | `InletState` (BC) | `P0`, `T0` imposed | BC only |
| **1** | Inducer / impeller inlet | r₁ | inlet static field, `TCIN1`/`TCKN1` clearance | `stations.impeller_le` | `P`,`P0`,`P0R`,`T`,`T0`,`U`,`Vm`,`Vt`,`W`,`M` | no |
| **2** | Impeller passage | r₁→r₂ | 22 shroud statics (loading profile), 10 backplate statics, backface metal T | *(meanline — none)* | — | — |
| **2** | Impeller trailing edge | r₂≈8.50″ | **7 TE shroud statics `P2400–06`** (static), `TCEX1` | `stations.impeller_te` | **`P` (static)** ↔ `P2400–06` | **no — available** |
| **2** | Impeller EXIT (vaneless build) | r₂ | **`P3011–3024`,`PMV101–205` = exit TOTAL P** | `stations.impeller_te` | **`P0` (total), `P0R` (rel.)** | **no — the big one** |
| **3** | Vaneless exit / diffuser LE | 9.108″ | **`P03` (total → `TPR30`)**, `M3`, 11 statics, MV rakes *(T03 derived)* | `stage_states[0]` (VanelessSpace exit) | `P0` → `TPR30`, `P`, `T`, `M` | **TPR30** |
| 3→4 | Vaned diffuser passage | r₃→r₄ | **~96 hub+shroud statics** (recovery profile), metal T throat/mid/TE | *(meanline — none)* | — | — |
| **4** | Vaned diffuser TE | 11.20″ | (part of the diffuser static array) | `stage_states[1]` (VanedDiffuser exit) | `P0`, `P`, `T`, `M` | no — available |
| 4→6 | Bend | — | 18 statics | *(folded into geometry — no solve station)* | — | — |
| **6** | EGV leading edge | ≈11.2″ | **`P06` = EGV-LE total**, `PEV` rakes, ~90 EGV statics | `stage_states[1]` (≈ EGV LE) | **`P0`** ↔ `P06` | **no — splits O1** |
| **7** | Stage exit | 12.056″ | **`P07`(+`P07WR`) total, 36-tap survey, `T07` + 24-tap temp survey** | `stage_states[2]` (EGV exit) | `P0` → `TPR70`, `T0` → `TTR70` | **TPR70** |

Per-station reduced thermo the rig also ships (validate-able against model equivalents): speed of sound
`A00/A03/A07`, γ `GAMMA0x`, enthalpy `H0x`, density `RHO0x`, viscosity `MU0x` at stations 0/3/7.

---

## What is wired vs available

- **Wired today (2 planes):** `TPR30` (station 3, `stage_states[0].P0`/inlet) and `TPR70` (station 7,
  `stage_states[2].P0`/inlet). Plus the BCs at station 0.
- **Available, not wired — ranked:**
  1. **Impeller-exit total** — model `impeller_te.P0` vs vaneless `P3011–3024`/`PMV`. Validates the
     impeller *in isolation at r₂*, not lumped with the vaneless space (what `TPR30` does).
  2. **`P06` — EGV-LE total** — model `stage_states[1].P0` vs rig `P06`. **Splits Bucket B**: separates
     {vaned diffuser + bend} from {EGV}, sharpening the O1 result (diffuser vs EGV).
  3. **Vaned-diffuser static array** — model `stage_states[0].P` and `stage_states[1].P` vs the ~96-tap
     recovery profile: localises *where* in the diffuser the O1 residual originates.
  4. **Impeller TE static** — model `impeller_te.P` vs `P2400–06`.
  5. **Station-7 full surveys** — spanwise/circumferential distortion vs the single area-averaged `P07`.

## Caveats (do not paper over)

- **T03 is derived** — no station-3 temperature tap; `TTR30`/`ETA30` inherit that. Station-3 validation
  is a *pressure* validation only.
- **Impeller exit TOTAL exists only on the vaneless build**; the vaned build has TE *static* only. The
  clean impeller-isolation check therefore lives on the vaneless config.
- **The model is meanline** — one averaged state per plane. The dense tap arrays validate endpoints, and
  their *scatter* is a distortion measurement the meanline cannot reproduce by construction, not an error.
- **`stage_states[1]` doubles as diffuser-TE and EGV-LE** (the bend has no solve station); when validating
  `P06`, state that the model plane is the diffuser exit taken as the EGV inlet.
- **Station-7 pressure is TOTAL, and it is an area-average of a fixed KIEL rake, not a swirl-probed
  survey.** `P07` = *"Stage exit total pressure … simple area average"* of 12 circumferential rakes ×
  3 Kiel total-pressure heads (Medic 2017 Fig. 68; 36 P0 + 24 T0 taps). The rakes are **yawed 15° from
  axial** to the design-intent swirl, **acceptance >±20°, no yaw correction** (Braunscheidel 2015
  NASA/TM-2015-218455 §4.2.6). Measured exit swirl is **34.3° vs 14–15° intent** (Table 5) — ≈19° off
  the rake, inside the Kiel cone, so the total reading is faithful *despite* the residual swirl.
  `P07WR` applies a circumferential reconstruction cited to **Lou et al. (2021)** — a source NOT in our
  `Publications/` folder; on the 70% line `P07WR−P07` is <0.08%, so the averaging method is immaterial.
- **Station-7 flow ANGLE is INFERRED, never probed.** No angle head exists at station 7; 3-hole cobras
  sit only at Station 3 (impeller exit, actuated) and Station 6 (bend exit, fixed) — Harrison 2023.
  The archive "exit swirl" is back-solved by iterating α until `M_ax = M_exit·cos α` reproduces the
  measured weight flow (Medic 2017 §8.2.1.3, eqs. 16–18, p.104). **It therefore shares assumptions with
  the meanline and is NOT an independent check** — a mis-set exit area/blockage would masquerade as a
  swirl change. Treat like the derived `T03`.
