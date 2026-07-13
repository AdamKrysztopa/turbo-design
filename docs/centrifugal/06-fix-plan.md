# Fix Plan — everything that stands between us and the measurements

**Date:** 2026-07-11
**Status:** Active
**Companion to:** `02-tdd-plan.md` (these become slices 5a–5d, inserted before the gate)

---

## The framing

**The original disaster was wrong equations. The remaining gap is configuration, plus the honest
limits of a 1D method on a deliberately hard machine.** Those are different problems and need
different responses.

| Category | Nature | Response |
|---|---|---|
| **A** — wrong equations / broken code | **9** defects (was 8; **I — non-idempotent `solve()`** added), 8 in the library, 1 in the setup | ⚠️ **AVOIDED, not fixed** — our module routes around them; upstream is untouched. H at Slice 8; I is new. |
| **B** — wrong configuration | We are solving the wrong problem | 🔧 **Fix these. Highest value.** |
| **C** — method limits | 1D cannot represent a 3D effect | 📋 Some are fixable. Some are not. Be honest about which. |
| **D** — implementation debt | Known approximations we chose | 🔧 Pay before they bite |

---

## ⚠️ CORRECTION — two things I previously reported wrong

**1. HECC's vaneless configuration WAS tested.** I reported it was never physically run (Medic's
2017 report lists it as future work). But the **HECC Data Archive** (Harrison TM
NASA/TM-20240003692/REV1, §7, published 2023–24) contains a full **HECC Vaneless Diffuser Data
Set** — experimental data, impeller-exit surveys, tip-clearance data — and states *"the impeller
is unchanged"* from the vaned configuration.

> **Consequence: the impeller CAN be validated alone.** That is the clean, error-isolating check I
> said was unavailable. It removes the biggest known weakness of the Slice 7 gate (that a
> full-stage pass could be two errors cancelling).

**2. We are currently comparing two different machines.** All HECC experimental data is for the
**As-Manufactured** geometry. We are using **Design-Intent**. Robles Vega et al. found the
manufactured impeller differs from design intent in **splitter LE metal angle, impeller exit
radius, and blade thickness** — *"too large to be hot-to-cold transformation error."*

> This is not the 1.5% area nit I first called it. Validating a measured map against
> design-intent geometry compares two different machines.

**Both fixes live in the locked HECC Data Archive.** I previously advised skipping the email to
NASA. **That was wrong.** It is now the highest-value unblocked action in the project.

---

## B — Configuration fixes (do these before the gate)

### B1 — Solve at the ACTUAL test condition (Reynolds) 🔧 **Ours. Do now.**

HECC ran with a **suppressed inlet at ~11 psia (75,842 Pa)**. We solve at 101,325 Pa with the
*corrected* mass flow.

Corrected scaling preserves PR and η for **inviscid** flow. **Reynolds number is not a corrected
quantity.**

| | Standard day (ours) | HECC rig |
|---|---|---|
| P₀ | 101,325 Pa | **75,842 Pa** |
| ṁ physical | 4.927 kg/s | **3.688 kg/s** |
| ρ | 1.225 | 0.917 kg/m³ |
| **Re (exit)** | 1.03×10⁶ | **7.72×10⁵ — 25% lower** |
| **⇒ skin friction Cf** | — | **+6% higher on the real rig** |

We are computing losses at a Reynolds number the rig never ran at. Skin friction is one of the
largest internal losses.

**Fix:** solve at `P0 = 75_842, mdot = 3.688`. **Test:** the two conditions must give the *same*
PR for an inviscid (lossless) run, and *different* PR once viscous losses are on. That difference
IS the Reynolds effect, and it must be non-zero.

### B2 — Use the As-Manufactured (Hot) geometry 🔒 **Blocked on the archive**

All experimental data is As-Manufactured. We have Design-Intent. See the correction above.

**Fix:** obtain `HECC As-Manufactured Impeller Coordinates (Hot, With Fillets)` — Harrison TM
§6.1.3, in the Data Archive.
**Interim:** the known scalar deltas (exit radius 215.8 → 215.4 mm; b₂ 0.609 → 0.600 in) can be
applied as a sensitivity study, and the result reported as a *band*, not a point.

### B3 — Validate the impeller ALONE against the vaneless data 🔒 **Blocked on the archive**

Newly available (see correction). This is the error-isolating check that makes a full-stage pass
trustworthy instead of merely plausible.

**Also try:** Harrison, McNichols & Blaha — *"a review of the vaneless diffuser performance"* — may
be on NTRS and public. **Chase this first; it may unblock B3 without the archive.**

### B4 — Tip clearance is a schedule, not a number 🔧 **Ours**

We pass a single `tip_clearance = 0.012 in`. Real clearance varies LE → knee → TE (CC3's measured
schedule is 0.006 / 0.024 / 0.008 in — a **4× variation**). Jansen's clearance loss is linear in
clearance, so a single value is a meaningful approximation error.

**Fix:** accept a clearance *schedule*; use the loss-relevant (TE) value where the correlation
demands it. The archive has HECC's measured clearance data.

---

## C — Method limits. Some are fixable. Say honestly which.

| | Effect | Fixable at meanline? |
|---|---|---|
| **C1 — jet/wake exit flow** | Real impeller exits are strongly non-uniform (low-momentum wake + clean jet). We assume mixed-out uniform. | ✅ **YES.** The **Japikse two-zone model** is a published meanline method for exactly this. Not implemented. **This is the biggest fixable item in category C.** |
| **C2 — spanwise backsweep 32–42°** | We collapse it to a single −37.5°. | ❌ **SUPERSEDED — see below. "Defensible" was wrong; −37.5° was never sourced.** |
| **C3 — −29° TE blade lean** | Entirely unmodelled. | ❌ **No.** No meanline correlation exists. State it as a limit. |
| **C4 — correlations fitted at ψ ≈ 0.6** | HECC runs at ψ = **0.81** — we are extrapolating. | ⚠️ **Partly.** Try Kovář et al. 2021's set No. 2137 (brute-forced over 4608 combinations). It is a *cited alternative*, not tuning. |
| **C5 — 1D vs 3D** | Secondary flows, shock structure. | ❌ **No.** This is what meanline *is*. |

> **Calibration point:** HECC's own **3D CFD missed measured efficiency by 2.7 points.** If a full
> RANS calculation misses by that much, a 1D meanline landing inside ±2 points would be
> *suspiciously good*, and I would want to know why before believing it.

### ⚠️ C2 SUPERSEDED — `backsweep_deg = -37.5` was an unsourced free knob

The row above called the mass-averaged −37.5° "defensible". **It was not.** −37.5° is the midpoint
of NASA's *prose* band (32–42°) and appears in **no** source. An overfitting audit showed that
**ψ is a one-parameter family in backsweep**: slope **0.0066 per degree**, so NASA's own 10° band
spans **Δψ = 0.069** against a validation gate half-width of **0.030**. The band is 2.3× wider than
the gate. **The Slice-5 pass (ψ = 0.8132) existed only at that one unsourced value** — it was the
knob doing the work, exactly like `blockage` and `Z_eff` before it.

**Replacement:** blade metal angles are now **DERIVED from NASA's Appendix C blade coordinates**
(NASA/CR-2014-218114/REV1) → `data/hecc/blade_angles.csv`. **Span-averaged TE angle: 32.95°.**

**⚠️ UNRESOLVED:** the derived 32.95° sits ~5° from the middle of NASA's prose 32–42° band and at
its very edge. **We do not know why.** Candidate explanations (blade-angle convention, hot vs cold,
metal vs camber-line at TE) are untested. **This discrepancy is reported, not tuned away.** Do not
pick a value inside the band because it validates better.

---

## D — Implementation debt

| | Issue | Bites at |
|---|---|---|
| **D1** | `QiuSlip` is a **reduced implementation** — lacks `dβ/dm` and `d(ρb)/dm`; uses `tan(β₂b)` as an UNVERIFIED proxy. Qiu was chosen as default *because* it varies with operating point; a proxy weakens exactly that claim. | **Slice 9** (speedlines) |
| **D2** | Wiesner's limiting radius-ratio constants (8.16, exp 3) — **UNVERIFIED**. ✅ **ACQUIRED (Phase E) — see `docs/SOURCES.md`.** *Wiesner (1967) is HELD; these constants must now be checked against it.* | Near the limiting radius ratio |
| **D3** | Qiu F-factor: factor-of-2 discrepancy between the paper's body and appendix | Same |
| **D4** | `BusemannSlip` delegates to Wiesner (Busemann is chart-only in the literature) | Cosmetic — but say so |

---

## The plan — new TDD slices, inserted before the gate

| Slice | Fix | Blocked? |
|---|---|---|
| **5a** | **B1 — Reynolds / actual test condition.** RED: an inviscid run must give identical PR at both inlet conditions; a *viscous* run must give different PR. GREEN: solve at 75,842 Pa / 3.688 kg/s. | 🔧 No — **do now** |
| **5b** | **B4 — tip-clearance schedule** (LE/knee/TE), not a scalar. | 🔧 No |
| **5c** | **C1 — Japikse two-zone (jet/wake) model.** The largest fixable physics gap. | 🔧 No |
| **5d** | **B2 + B3 — As-Manufactured geometry + impeller-alone validation.** | 🔒 **Archive** |
| **9a** | **D1 — full Qiu slip** with real blade-camber geometry. | 🔧 No (before Slice 9) |

**Fallbacks if the archive stays locked:**
- **B2** → sensitivity study on the known scalar deltas; report a *band*, not a point.
- **B3** → chase the **Harrison/McNichols/Blaha** vaneless-performance paper on NTRS first.

---

## Action for the human

**Email `herbert.harrison@nasa.gov`** and request the HECC Data Archive. This is now the highest-
value unblocked action in the project. Specifically needed:

1. **As-Manufactured Impeller Coordinates (Hot, With Fillets)** — §6.1.3. Without these we are
   validating against a different machine than the one that was measured.
2. **Vaneless Diffuser Data Set** — §7. Enables impeller-alone validation, which is the only way
   to prove a full-stage pass is not two errors cancelling.
3. **Tip-clearance data** — §6.2.1 / §7.4.
4. **Impeller exit surveys** — §7.5. Station-level validation.

The archive URL in the TM (`storage.googleapis.com/hecc-data/…`) returns **HTTP 403** to anonymous
requests, and the GCS bucket denies anonymous listing. The TM directs users to contact Harrison.
