# The design space — 574 manifest rows, 511 physical points, counted

**Date:** 2026-07-17. **Status: ENUMERATED.** Full working: `appendix-design-space.md`,
`appendix-tduct-runnable.md`, `appendix-reduction-provenance.md`, `appendix-solve-cost.md`,
`appendix-meanline-definition.md`.
**No model was run against the archive.** Benchmarks used existing cases only.

**The design space = every test point in the archive, each paired with a model run:
`(config, sweep, RDG) → (measured, model, Δ)`.** This is what the driver iterates and the scorecard
renders.

---

## 1. The census — **511 unique points**

82 non-coordinate CSVs = 3 channel dictionaries + **6 map files** + **73 surveys**.

| group | rows | runnable? |
|---|---|---|
| vaned | **147** (7 speeds) | ✅ stage **and** impeller-only |
| vaneless-BMI | **50** | ✅ impeller-only |
| tduct (TD00 12mil / TD00 all / TD00 CLSDP0 / TD01) | 64 / 193 / 54 / 66 → **union 314** | ✅ **impeller-only** · ❌ stage |
| **TOTAL UNIQUE** | **511** | **511 impeller-only · 147 stage** |
| surveys | 73 files | ❌ **not meanline-comparable** (§4) |

### 1.1 🛑 "377 tduct rows" DOUBLE-COUNTS — and the duplicates disagree

`td00_all` ∩ `td00_12` = **63 shared RDGs** (202–460). Naive sum 377; **union 314**.

**They are not identical.** Of 396 common columns, exactly **7 differ, on 63/63 rows** — all
temperature-derived: `A03, RHO03, GAMMA03, H03, TTR30, ETA30, ETAPOLY30`. **Same reading, two
station-30 reductions.**

> ### ⇒ **The manifest key is `(source_file, RDG)`. NEVER `RDG` alone.**

**`TPR30` is string-identical 63/63** — as are `TPR70`, `TTR70`, `ETA70`, `NC`, `TCEX1`, `CLSDP`,
`P03`, and the humidity inputs. **The ambiguity localises entirely to `TTR30`**: the `ETA30`
disagreement reproduces from ΔTTR30 alone (dη = −η·dTTR/TTR) to a **max residual 7.5e-6**.

**Size:** TTR30 differs by mean **−0.019 %**, extremes −0.0708 %/+0.0411 %, **mixed sign** (52 neg /
11 pos — a per-point re-reduction, not an offset). Against the **−1.16 %** clearance work slope:
mean **1.7 %**, worst **6.1 %**. ⇒ **slope-level work claims survive (~16× margin); absolute
station-30 efficiency claims at the few-e-4 level do not.**

**Authority: NOT DEFINED IN SOURCES.** The Read-Me (REV1, 2025-03-04, read in full) directs users to
**both** files — §7.3.2 → 12Mil for design clearance, §7.4 → allClearance for the sweep — **never
acknowledges the overlap**, and carries no station-30 erratum. The only documented re-reduction
(Oct 2024B, §4.4 humidity/REFPROP) applies to the **vaned** set, says stage metrics were unchanged,
and **postdates both tduct files**. File mtimes (12Mil 2023-05-30; allClearance 2024-01-24) are **weak
evidence — they may date the zip, not the reduction. Do not prefer by newness.**

**Resolution** (self-executing): **allClearance alone holds 18/24/30 mil**, so the sweep must use it
regardless. Use 12Mil for the design point per §7.3.2. Flag those 7 columns `# UNVERIFIED` on the 63
shared RDGs for any sub-7e-4 work claim. **Never average them.**

**Isolated, not systemic:** all 15 pairs of the 6 map files checked — **no other pair shares an RDG**.

**For a future NASA query:** **RDG 385 exists in 12Mil and was *dropped* from allClearance.** A reading
that survived one reduction and not the other is a question only Harrison can answer
(`docs/centrifugal/08-email-nasa-hecc-archive-sent.md` has the channel).

### 1.2 Corrections to earlier claims

- **Top speed is 104.99 %**, not 103 %.
- **"NCRPM drifts 28 % within a low-speed line" — REFUTED.** NCRPM within-line spread is **≤0.35 %**.
  The 28 % is **`P00`, on the 85 % line** (10.020 → 13.280 psia). Two different channels were conflated.
- **A THIRD "12 mil" convention:** vaned mean **10.552** · **BMI 10.821** · tduct **≈12.0** mil.
  `07` §5.1 lumped BMI with vaned. **13.8 % apart in real gap, identical labels.**

## 2. ⭐ tduct is RUNNABLE impeller-only — the "blocked" verdict was a stage/impeller conflation

**This decides P2's scope: the clearance sweep — where `07` §5 put the falsification — has a model
side.**

`diffusion.py:204` is `if self.r3 <= inlet.r`. Probed read-only, three ways:

| probe | result |
|---|---|
| `components=()` | **runs** — `solver.py:287`: *"Empty means the model stops at the impeller TE."* |
| `components=[VanelessSpace(r3=9.1074*IN)]` | **runs**, r₃/r₂ = 1.0719 |
| `components=[VanelessSpace(r3=8.0*IN)]` | raises |

**The guard fires only for r₃ ≤ r₂ = 8.4965 in.** The TPR30 plane is **r = 9.108 in**, confirmed from
the archive itself (`HECCtduct_metaData.csv`: PMV101-105 *"Impeller exit modular vane total pressure"*,
R = 9.108, spans 10/30/50/70/90 %). **r₃ > r₂ ⇒ passes.** The census's *"structurally cannot turn
axial"* describes the **stage** plane (station 7, r → 12.18 in, φ → 0°), which TPR30 never reaches.
**Refuted for TPR30; stands for TPR70.**

**The "missing tduct flowpath" is neither needed nor missing.** `self.path` is read at exactly two
sites — `solver.py:313-315` (LE) and `solver.py:370` (TE). Nothing upstream, nothing downstream. Our
flowpath matches the archive **vaneless** one over LE..TE to **max |Δr| = 4.3e-4 in**; the census's
*"1/350"* was an exact-row-**string** count — a **310-vs-350 resampling artefact, not geometry.**
Archive `Coordinates/notes.txt`, in full: *"See vaned configuration for impeller coordinates."*
Harrison 2023: *"the impeller leading edge geometry is unchanged by the inlet configuration."* All 193
sweep rows are TDFLAG=0 = TD00 = *"the additively manufactured plastic replication of the baseline
inlet"* — whose flowpath the archive **does** ship.

**One real config difference:** b₃ at the TPR30 plane is **0.480 in** (vaneless), not the vaned
**0.559 in** pinch — independently confirmed to 5 dp from the PMV 10 %/90 % span probes. Worth
**−0.0114 %**.

**No swirl — and for a sad reason.** Harrison 2023 p.6: *"Additional configurations featuring inlet
guide vanes and rotating inlet rakes were planned prior to the Covid-19 pandemic, but the scheduled
testing was not completed."* Both tested ducts are **axisymmetric swirl-free contractions**. Uniform
axial inflow is **right in kind**.

**Verdict: (b) runnable with measured BCs and two stated assumptions** — (1) lossless duct,
P₀(LE) = `P00` plenum (**already baked into the vaned anchor; not new**); (2) no swirl (**correct**).

### 2.1 Bias-immunity — established, not asserted

`d ln TPR30/dε = d ln PR_imp/dε + d ln(1−ω)/dε`. **ω cancels iff ω ≠ f(ε).** The duct hardware is
identical across all 193 rows and sits **upstream of the LE**; BCs do not drift (CLSDP 0.491–0.518
psid, RH0 34.8–43.4 %, P00 10.06–11.49 psia). There are **13 rows at EACH clearance at 100 % Nc** with
overlapping corrected flow (ṁc 9.47–12.49) ⇒ **at matched (ṁc, Nc), ω cancels exactly.**

**The one ε-varying confound, honestly bounded.** Harrison 2024 Part 3 §2: clearance is set by a
stepper that *"axially traverses the impeller"*, producing *"a variable forward facing step between the
vaneless diffuser hub surface and the impeller hub at the trailing edge… **the impact of the step is
not considered**."* It is real, unmodelled, inside the r₂→r₃ path, and **collinear with ε** — but
Borda-Carnot bounds it at **~0.03 % over 12→30 mil, ~100× below the −3.20 % signal.**
**PLAUSIBLE, not rigorous** (a step can trip separation); the 100× margin survives a 10× underestimate.

### 2.2 ⚠️ Two things that must be settled before the WORK slope carries a claim

1. **Harrison 2024 Part 3 §3 puts the impeller TTR change across the sweep INSIDE the <1 %
   uncertainty** — against our **−1.20 % ± 0.26 % (~9× SD)**. Different measurands (station 3 vs
   station 7), so both can be true. **Reconcile, or we claim a signal NASA calls noise.**
2. **Our clearance input is ONE scalar** (`hecc_stage.py:56`). The rig's stepper moves **both** gaps:
   the **inducer 9.3→13.0 mil** while the exducer goes 12→30. **We would model one of two changes.**
3. **NASA matches points by LOADING FACTOR, not mass flow.** Any point-matching we do must say which.

## 3. Cost — the driver is a dumb loop

**0.0154–0.0157 s/case** (median, 30 reps, two fresh processes); a 51-point speedline in **0.813 s**;
**no hard-case tail** (slowest converged 1.12× fastest; the choke path is *cheaper*). **574 cases ≈ 9 s
serial.** **Bit-for-bit deterministic** across processes; no globals, caches, RNG or writes.

⇒ **No parallelism. No resume machinery. Re-solving is cheaper than caching.** ~2.4 KB/record ⇒
**~1.2 MB** for the full space. Ledger **once per file + hash per record** (embedding the 132 KB blob
per record ⇒ ~79 MB).

## 4. 🛑 The surveys are NOT meanline-comparable

Row 1 is `MEAN` in **73/73**. **634 of 636 columns match the *unweighted arithmetic* mean to <1e-9**
(best 1.1e-13); the only exceptions are `PAC02/PAC04` — **the traverse coordinate itself.**
**Not area-averaged. Not mass-averaged.**

**And it is biased, not merely mislabelled:** immersions cluster at 2.5 % steps near **both endwalls**
(5 % mid-passage), spanning **12.5 % → 105 %** — never reaching the hub, overshooting the shroud.
Arithmetic − span-trapezoid over 26 Tt surveys: **mean +0.48 °R, range −0.88…+1.31 °R, sign NOT
constant.** ⇒ **it cancels neither in a level nor in a slope.**

**Independently, from the other direction:** our meanline state sits at **RMS**, and **RMS *is* the
mass-averaged station** — identically, for uniform axial velocity: r² − r_h² = (r_t² − r_h²)/2 ⇒
r = √((r_h²+r_t²)/2). *(Dixon & Hall 7th ed. Ch. 4 pp. 134-135: "**To be precise, the mean radius should
be the radius that divides the annulus into two equal areas**"; Kovář 2021 — the source our incidence
loss cites — specifies "the blade thickness **at the root mean square diameter**"; Galvas NASA
TN D-6729 likewise.)* **At HECC's rh/rt = 0.375, RMS and an arithmetic mean are ~10 % apart in
radius.** Two routes, one conclusion.

⇒ **The 73 surveys enter the matrix as `NOT COMPARABLE — arithmetic mean vs mass-averaged state`.**
They are not scored. They are not silently dropped.

## 5. What is scoreable — thinner than it looks

| channel | scoreable? | why |
|---|---|---|
| stage `TPR70` **at the design point** | ✅ | 4.6847 ± 0.0074 = **0.158 %, 2σ, coverage factor STATED** (Braunscheidel 2015 §4.2 p.6) |
| stage `TPR70` **on the other 146 rows** | ⚠️ **NO BAND** | the band is quoted **for one design point, not per row** |
| impeller `TPR30` | ⚠️ diagnostic only | no stated band anywhere |
| `ETA30` | ❌ **derived** | reproduced to **2.4e-4** from `TPR30` + `TTR70`. Scoring it beside `TPR30` **double-counts.** |
| vaneless η | ❌ | ±5–10 %, plus a 1.2-pt BLM/BLP spread NASA attributes to **heat transfer** |
| survey `MEAN` rows | ❌ | §4 |
| **slopes** | ✅ **the good one** | bias-immune (§2.1) |

**⚠️ Quote the slope, never its third digit.** ±0.13 % is a **within-fit** statistic, not method
uncertainty: anchoring at peak efficiency instead of by clearance gives **−2.585 %** — 0.6 pp away,
**4.6× the quoted band**. Direction and magnitude are robust (−3.08 %, −0.173 %/mil, R² = 0.994);
the third digit is a method artefact.

## 6. The manifest schema

One record per case. Key: **`(source_file, RDG)`**.

| field | source |
|---|---|
| `case_id`, `source_file`, `row_index`, `RDG` | **read** |
| `config` (vaned / BMI / TD00 / TD01), `sweep` membership | **read** (`TDFLAG`, filename — via the decoder table, never inline) |
| `P00`, `T00`, `NCRPM`, `RH0` | **read, per reading** |
| `clearance_mean_mil` | **computed** = (`TCEX1` + `TCEXSET`)/2 — ⚠️ **three conventions; record which** |
| `CLSDP` | **read** |
| `geometry_ref` (definition + thermal state), `b3_in` | **computed** — ⚠️ vaned 0.559 vs vaneless 0.480 |
| measured targets + `scoreable?` + band + coverage-factor-stated flag | **read + computed** (§5) |
| `status` ∈ {converged, choked, not_converged, error} | **computed** (§2a of `06`) |
| model state, per-loss internal/parasitic split, σ, residual | **computed** |

**Every computed field is a place a convention can hide.** The three clearance conventions, the two
station-30 reductions, and the `TPR`-means-`TPR30` filename trap are all *computed-field* hazards.
