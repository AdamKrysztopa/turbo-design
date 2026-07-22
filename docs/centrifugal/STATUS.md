# Status — Centrifugal Compressor Support

**Date:** 2026-07-11
**Branch:** `feat/nasa-hecc`
**Tests:** **415 passed, 2 skipped, 6 xfailed** (every xfail is a real, documented defect; `strict=True`)
**Upstream `turbodesign/`:** **untouched — zero lines changed** (verified)

---

## The headline, without euphemism

**This is a THREE-MACHINE FALSIFICATION, on one frozen coefficient set, and the errors do not
share a sign** (`docs/paper/CURRENT-NUMBERS.md` §1):

| machine | signed PR error |
|---|---|
| **Eckardt Rotor O** (decisive point) | **-2.73 %** |
| **NASA HECC** (design point) | **+2.59 %** |
| **NASA CC3** (ṁ_corr = 4.563 kg/s) | **+15.52 %** |

**There is no bias to calibrate out.** The single splitter-free machine (Eckardt) is low; both
splittered machines (HECC, CC3) are high. That sign split is the spine of the current paper.

On HECC specifically, a 400-sample Monte-Carlo over the physically-admissible parameter box —
every bound a *published* range, none widened — finds **no point that reproduces NASA's measured
speedline**. The best sample still misses PR by **15.4 % RMS**, η by **9.8 %**, and choke flow by
**+7.6 %**, against a 2 % tolerance. **The residual is STRUCTURAL: no coefficient anywhere in its
published range can rescue this model — it is missing physics, not a better number.**
Re-run post-adoption on 2026-07-13: `uv run python my_scripts/hecc_identifiability.py`.
⚠️ **Those four MC figures are PRE-F1** (2026-07-13, meridional diffuser chord). W3c F1
(`f0c8618`) corrected the vaned chord to the true camberline arc, so the driver's geometry
changed; the sweep has **not** been re-run. Treat 15.4 % / 9.8 % / +7.6 % as superseded
magnitudes — the *verdict* (no admissible point reproduces the speedline) is untested since.

> ⚠️ The pre-adoption figures were **14.4 % / 9.8 % / +6.5 %**. Two of the three had drifted; the
> verdict did not. **This is why the number is re-run and never recalled.**

**R12 tested the obvious counter-hypothesis — that the sign split is a slip-factor artefact — and
refuted it** (`docs/centrifugal/46-r12-result.md`, outcome **O2 / H_null**). The slip-inversion
sign flip predicted by Harrison, Lou & Key IS present in the data, on all three machines, 3 for 3
(Eckardt **+0.0117**, HECC **−0.0116**, CC3 **−0.1118**) — but on Eckardt, the only machine that
could confirm a repair, the effect is **0.37×** its own **±0.0316** measurement band, and **no
implemented slip model closes the spread**: the best admissible spread across Wiesner/Busemann/Qiu
is the control's own **18.25 pp**, and Stanitz — the one model that helps most on Eckardt — is
inadmissible on CC3 and cannot legally be scored. **The residual is STRUCTURAL.** Breaking the
confound (machine class / Mach number / loading / validity range all separate {Eckardt} from
{HECC, CC3} together) needs a **fourth machine — splitter-free-and-high-PR, or
splittered-and-low-PR — that is not held.**

**What "done" means here.** It cannot mean "the model matches" — it does not. It means: the physics
is implemented correctly and completely enough that **the disagreement is trustworthy**; every free
parameter is closed or named; and every remaining gap is localised, bounded, and attributed. See
§6.

---

## 1. Design point — on the one geometry NASA published a plot of

This section is the HECC design point in detail; see the three-machine table in the headline above
for Eckardt and CC3. `backsweep = −36.0°` (NASA Fig 18 — the killed, unsourced `−37.5°` alternative
is tracked in §4 item 3). No coefficient tuned. η is **real-gas**.

| quantity | model | measured | error | verdict |
|---|---|---|---|---|
| stage PR_tt | 4.806220575239092 | 4.6847 ± 0.0074 | **+2.59 %** (16.4× the 2σ band) | **FALSIFIED beyond the instrument** |
| ψ = ΔH₀/U₂² (work factor, real-gas) | 0.8191204325778865 | 0.807313 ± 0.008 (band derived by us; NASA prints 0.81 to 2 s.f.) | 1.48× the band | **outside** its band, but 9× less far than PR |
| stage η_poly (real-gas) | 0.8569181093370178 | 0.8553 | 0.15× the band | INSIDE its band — not evidence |
| choke flow (100 % speedline) | 5.60 kg/s | 5.24 kg/s | **+6.9 %** | — |

(`docs/paper/CURRENT-NUMBERS.md` §2–§3.)

> ### 🛑 The ψ gate does NOT pass. An earlier version of this document said it did — that was wrong.
> `docs/centrifugal/46-r12-result.md` §2.1 retracts the "ψ crossed into its band" claim: it compared
> a constant-cp model ψ against NASA's real-gas `ΔH₀/U₂²`, which understated the work error.
> Scored like-for-like (model ΔT₀ = 196.09 K vs measured ΔT₀ = 193.30 ± 1.89 K), the **work error is
> +1.44 % against a ±0.98 % (2σ) band — 1.48× it, i.e. OUTSIDE.** ψ is not evidence in either
> direction for the falsification (PR carries it — it is the only channel with a source-stated
> band), but it is not a passing gate either.

---

## 2. What the speedline shows (`my_scripts/outputs/hecc_speedline.png`)

The model **does** roll over and choke — neither was reproducible at *any* coefficient value before
the throat station existed. Incidence gives the surge side; the throat gives the choke side.

- **The choke-flow (capacity) error is +6.9 %** (model 5.60 kg/s vs NASA 5.24 kg/s;
  `docs/paper/CURRENT-NUMBERS.md` §3). Choke flow depends only on throat area, `P02/√T02` and γ —
  **no loss coefficient appears in it.** It cannot be tuned away.
- **E-R6 (pre-adoption, CONTROL set) found the choke error and the design-point pressure error were
  the SAME number, not two independent ones**: the diffuser throat needed 475.0 kPa to pass NASA's
  measured choke flow; NASA's own measured choke-onset PR independently implied 474.3 kPa
  (agreeing to 0.14 %, by a different route); the model delivered 531.5 kPa — **+11.9 % too high** —
  which mapped ~1:1 onto the choke-flow error. `docs/paper/CURRENT-NUMBERS.md` §3 is explicit that
  **these three pressure figures are CONTROL-era (pre-C1/C2/C3) and have not been re-measured
  against the adopted set** — re-verifying the identity is a pre-registered follow-up (E-R6b), not
  a regeneration. **Cite 475.0/474.3/531.5 kPa and +11.9 % as CONTROL-era only; do not present them
  beside the live +6.9 % choke-flow number as though measured together. OPEN — see §6.**

---

## 3. The bug that wiring a real `t₁` exposed

`Stage.solve` passed `Z = Z_eff = 25.4` (the **splitter-aware** effective blade count) into every
loss state, and `ImpellerIncidenceConrad` used it to block the **INLET**. HECC's splitter LE is at
r = 0.0675 m; the inducer eye is at r_hub = 0.0380 m. **The splitters are not there.**

| | `Z_eff` = 25.4 (as shipped) | `Z` = 15 (blades that exist at the LE) |
|---|---|---|
| inlet blockage | 21.1 % | **12.3 %** |
| Conrad β_opt | 52.17° | **49.19°** |
| design incidence | **+0.64°** | **+3.62°** |
| Δh_incidence | 2 J/kg | **61 J/kg** |
| incidence minimum | **exactly on the design point** | **+10.6 % above it** |

> **The bug manufactured its own validation.** With `Z_eff` the impeller came out *shockless at its
> design point*, and the long-standing "incidence minimum sits 22 % above design" anomaly appeared
> **resolved** — a result that would have been written up as a triumph. It was an artefact of
> counting blades that do not exist at that station.
>
> The anomaly is **not** resolved. A real `t₁` reduces it from **+22 % → +10.6 %**. The rest is
> open.

Fixed with an explicit `Z_le` (main blades only). **Fifth instance of the same failure mode:**
`t₁ = 0` made `β_opt ≡ β_1b`, so the `Z` in the blockage expression multiplied a zero and nobody
could see *which blade count it used*. It became detectable the moment — and only the moment — the
term could fire.

---

## 4. The recurring risk: free knobs. Five found; five closed or named.

| | Knob | Fate |
|---|---|---|
| 1 | `blockage = 0.05` — justified by citing an area that already contained the 5 % (circular). Tests could not see it: 0.00/0.05/0.08 → PR 6.82/6.73/6.68, **all passing**. | **Killed → 0.0** |
| 2 | `Z_eff` — 22.5 would land ψ *exactly* on the measured 0.81 | **Cited model used** (25.405, from true camberline lengths) |
| 3 | `backsweep = −37.5` — **unsourced**; the ONLY value at which the ψ gate passed | **Killed → −36.0, from NASA Fig 18** |
| 4 | `le_blade_thickness` — NASA's blade tapers to a POINT at the LE, so t₁ is a **station choice**, not a measurement; 4.3× lever on the incidence loss, invisible in ψ (0.0008) and PR (0.1 %) | **Pinned to the inducer throat** — re-derivable |
| 5 | Oh recirculation — dominant parasitic term on all three machines: **0.560 % (Eckardt) / 3.661 % (HECC) / 6.265 % (CC3)** of ΔH_Euler, against parasitic totals of **1.35 % / 4.56 % / 7.10 %** (`docs/paper/CURRENT-NUMBERS.md` §7) | ⚠️ **LIVE RISK.** Guard exists and **FAILS** (strict xfail, debt D7) |

**D7 has NO known resolution in hand.** An earlier note claimed the Japikse two-zone model (item 5c)
would resolve it. **That is physically wrong** and has been corrected: two-zone mixing is
**INTERNAL**, recirculation is **PARASITIC** — different *kinds*, entering η in different places
(rule 6). An internal model cannot substitute for a parasitic one **at any coefficient value**.
`docs/centrifugal/10-two-zone.md`'s verdict is *do not implement* (unsourceable; would add 2–5
per-machine-calibrated free parameters).

---

## 5. Negative results — the spine

Every "missing loss" suspect was eliminated **quantitatively**, not by assertion:

| Item | Hypothesis | Verdict |
|---|---|---|
| 5a | Reynolds / real test condition | **REFUTED** — standard-day + corrected mdot is correct (`08-reynolds-and-test-condition.md`) |
| 5b | Tip-clearance schedule | **REFUTED** — HECC's measured schedule is FLAT; the 4× schedule belongs to CC3 (`09-tip-clearance.md`) |
| 5c | Japikse two-zone | **DO NOT IMPLEMENT** — unsourceable; wrong loss *kind* anyway (`10-two-zone.md`) |
| — | Inlet blockage explains the incidence offset | **REFUTED** — needs **24.1 %**. *(The old comparator "real inducers run 2–8 %" was **UNCITED FOLKLORE** and is **STRUCK**; no sourced figure replaces it.)* |
| — | Vane metal blockage explains the η gap | **REFUTED** — geometric blockage is 3.1 % |
| — | NASA used a different angle convention | **REFUTED** by Fig 18 — our LE angles agree to ~1°; a convention change would have moved the LE too |

**And then half the deficit turned out to be γ.** η is *defined* through the polytropic exponent,
and the gas was frozen at 288 K. **A documented approximation is still an error when the
measurement you compare against didn't make it.**

---

## 6. What is still OPEN — read before quoting any number

| | Gap | Bounded? | Can tuning hide it? |
|---|---|---|---|
| **A** | **The model over-delivers PRESSURE: PR +2.59 %, and choke +6.9 % follows from it** | ✅ **now localised — see below** | **NO** |
| B | Work (ψ) is outside its band — 1.48× it, work error +1.44 %. **A SEPARATE error from A** — see below | ✅ bounded | ⚠️ it is the parasitic budget |
| C | Oh recirculation dominates the parasitic budget on all three machines (0.560 % / 3.661 % / 6.265 % of ΔH_Euler for Eckardt/HECC/CC3, vs parasitic totals 1.35 % / 4.56 % / 7.10 %; `CURRENT-NUMBERS.md` §7) (debt D7) | ✅ named | ⚠️ it *is* the ψ result |
| D | Incidence minimum still **+10.6 %** above design | ✅ bounded | unexplained |
| E | `Air` uses constant cp in the internal solve (~1.5 K on T₀₂). Reported η **is** real-gas corrected | ✅ bounded | — |

### The capacity error is NOT independent — and the parasitic budget CANNOT explain the pressure

**The diffuser throat is CORRECT.** Verified from NASA's coordinates: the splitter vane LE sits at
r = 0.2488 m, *downstream* of the main-to-main throat cut at r = 0.2416 m, with 0.54 in of
clearance and **zero** crossings of the minimum-distance segment. The splitters do **not** block it;
`throat_area = 0.005983` (20 passages) stands.

⚠️ **The quantitative throat-choke identity below is CONTROL-era (pre-C1/C2/C3) and has not been
re-measured against the adopted set** (`docs/paper/CURRENT-NUMBERS.md` §3, which forbids citing it
beside the live +6.9 % choke number as though measured together — re-verifying it is pre-registered
as E-R6b, not a regeneration). Pre-adoption, at the CONTROL choke-onset `P02` (474 kPa) the throat
passed 5.18 kg/s — 1 % below NASA's 5.24 — and the model chokes high only because its own `P02` is
high (choke flow ∝ `A_th·P02/√T02`). **The live version of that pressure/choke identity is: the
diffuser throat needed 475.0 kPa to pass NASA's measured choke flow; NASA's own measured
choke-onset PR independently implies 474.3 kPa; the model delivers 531.5 kPa (+11.9 %,
CONTROL-era) — see §2.** The mechanism (capacity error is the pressure error, observed downstream)
is not a fifth independent failure; it is CONTROL-era pending E-R6b's re-run on the adopted set.

**And the pressure error is not expected to be parasitic, by construction (rule 6):** parasitic
losses add work and destroy no P₀, so no amount of recirculation-coefficient scaling can move PR.

⚠️ **The specific sensitivity sweep that used to be quoted here (recirc scale × ψ/PR/η/choke,
`my_scripts/hecc_which_loss_is_missing.py`) was run pre-adoption, on the CONTROL coefficient set,
and has not been regenerated against the current C1+C2+C3 set. Its numbers are STALE and have been
removed rather than carried forward uncorrected.** The qualitative argument still holds
structurally — rule 6 says parasitic scaling moves work, not pressure — but the specific
ψ/PR/η/choke movement per recirc-scale value needs a regenerated experiment before it is re-quoted.

**This result exists only because internal and parasitic losses are kept separate.** Lumped into a
single `Yp` — as upstream does — it would have been undiagnosable. Rule 6 is not bookkeeping.

⚠️ **A caveat on the Monte-Carlo, stated against our own interest.** Its box contains no
recirculation coefficient — Oh (1997) publishes a single value with **no range**, so there was
nothing legitimate to sample. The falsification therefore holds over *the parameters that have
published ranges*. It does **not** prove that no value of the un-ranged dominant term could fit.
*(The recirc-scale sensitivity that used to support "it cannot move PR at all" here has been
removed as stale, per the note above — rule 6 predicts the same qualitative conclusion, but the
specific sweep needs to be rerun against the current coefficient set before it is re-quoted.)*

---

## 7. Scope of this branch: **the centrifugal extension, and nothing else**

**Zero lines of NASA's existing `turbodesign/` have been modified on this branch.** The centrifugal
work lives entirely in `turbodesign/centrifugal/`, which imports nothing from the existing core. We
*avoid* the core's modelling assumptions by construction rather than by patching them.

> The defects in NASA's **existing compressor path** were a separate piece of work. They were split
> out onto their own branch (`fix/axial-compressor-core`), **shipped upstream, and are out of scope
> here.** They are not discussed in this tree. See `record/axial-upstream` for that record.

The one consequence that still touches *us*: every `otac.py` model declares `LossType.Enthalpy`, so
upstream's centrifugal loss suite contributes `Yp = 0` and is **dead code** in the library as it
stands today. That is the gap `turbodesign/centrifugal/` fills.

---

## 8. The transferable lesson

**A model that returns zero is not conservative — it is untestable.** That single pattern hid
*four* real bugs in this project: an identically-zero incidence loss, a dimensionally-wrong choke
loss missing its square, a `Z_eff` measured from the shaft centerline, and a blade count that
counted splitters where no splitters exist. Each became visible **the moment, and only the moment,
its term could fire.**

Upstream's 16 centrifugal loss models are in exactly that state right now.
