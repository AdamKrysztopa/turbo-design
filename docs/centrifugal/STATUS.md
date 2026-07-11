# Status Report — Centrifugal Compressor Support

**Date:** 2026-07-11
**Branch:** `feat/nasa-hecc`
**Tests:** 39 green (Slice 2 in flight)

---

## 1. The headline

The HECC model was failing because of **eight defects in the upstream library**, not because of
loss tuning, geometry precision, or streamline count. Five are now closed, in a new module, with
the upstream axial code untouched.

| | HECC model, before | Now (Slice 1, no losses yet) | NASA measured |
|---|---|---|---|
| P0R₂,is / P0R₁ | **1.000** ← the bug | **2.793** | — |
| Impeller PR | ~1.90 | **6.817** | — |
| Stage PR | 2.99 | *(needs losses)* | **4.685** |
| η_poly | 55.1% | *(needs losses)* | **85.5%** |
| Work factor ψ | 0.955 | 0.872 (no slip yet) | **0.81** |
| Entropy, lossless | — | **−3.6e-14** | 0 |

---

## 2. What was actually wrong

All eight defects share one property: **they are invisible on an axial machine.** The library was
never wrong for its intended use. The HECC work was the first attempt to drive it somewhere its
assumptions do not hold.

| | Defect | Status |
|---|---|---|
| **A** | `P0R₂,ideal = P0R₁` (`compressor_math.py:246`) — true only when U₁=U₂. Discards a **2.79× pressure term**. THE 54% efficiency hole. | ✅ Closed |
| **B** | Impeller exit b₂ = 0 — hub/shroud forced to the same x. Exit area **129× too small**. | ✅ Closed |
| **E** | `Vr = W·sin(φ)` should be `Vm·sin(φ)`. Zero error at φ=0; catastrophic at φ=90°. | ✅ Closed |
| **F** | Band-area formula adds **m³ to m²**. Negative area on a decreasing-x cut. | ✅ Closed |
| **G** | Exit Mach capped at 1.0 — a transonic impeller was inexpressible. | ✅ Closed (M₂=1.080 now solves) |
| **C** | **No slip factor exists anywhere.** ψ = 0.955 vs 0.81. | 🟡 Slice 2, in flight |
| **D** | All **16** OTAC centrifugal loss models declare `LossType.Enthalpy`, which the compressor solver silently drops to `Yp = 0` — a loss-free impeller, no error, no warning. | ⬜ Slice 3 |
| **H** | Outlet BC is inert. 450 kPa and 480 kPa gave **bit-identical** PR. | ⬜ Slice 8 |

### Three prior conclusions that were refuted

- ❌ *"Geometry is 90% of the problem"* — it was ~3%, sitting next to a 54% hole.
- ❌ *"Single streamline underestimates PR by 30–35%"* — **not a real effect.** Unsourced;
  reverse-engineered to close the gap. The entire prior recovery plan rested on it.
- ❌ *"Hub and shroud MUST be at the same x"* — **inverted.** That is what set b₂ = 0. NASA's own
  coordinates put them at the **same radius, separated in x by exactly b₂**.

---

## 3. Independent confirmation

**The b₂ stop-gate cleared against NASA's own published coordinates:**

| | |
|---|---|
| Hub crosses r₂ = 215.81 mm at | x = 133.73 mm |
| Shroud crosses r₂ at | x = 118.19 mm |
| **Separation in x** | **15.540 mm** |
| NASA's published b₂ | **15.47 mm** |
| **Error** | **+0.07 mm (0.45%)** |

Confirmed by two independent methods (interpolation, and cross-check against the impeller-blade
coordinate table). The diagnosis holds at the source.

**A frozen oracle** (independent meanline calc, not using `turbodesign`) reaches PR 4.14 /
η_poly 83.2% / ψ 0.751 with *un-tuned* losses, where `turbodesign` returns 2.99 / 55.1% / 0.955.
The physics closes; the library was broken.

---

## 4. Validation data — all real, nothing invented

| | Status |
|---|---|
| HECC geometry | ✅ 350 hub + 310 shroud pts (NASA Appendix C) |
| HECC measured design point | ✅ PR 4.685, η_tt 82.17%, η_poly 85.53% |
| HECC measured 100% Nc | ✅ 20 tabulated pts |
| **HECC map, all 7 speeds** | ✅ **121 pts, vector-digitized, cross-validated to RMS 0.0007 (0.019% of full scale)** |
| CC3 geometry + speedline | ✅ (hub radius & inducer angle **derived**, cross-checked, flagged) |
| SRV2 geometry + 3 speeds | ✅ (raster, ±2%, PR only) |
| Eckardt | ❌ Unobtainable — slip gate deleted and **replaced** |

### Traps avoided
- HECC's 85–105% Nc tables are **CFD, not measured**, and over-predict (PR 4.83/η 86% vs measured
  4.68/82.2%). Calibrating to them would have tuned the code to someone else's error.
- HECC's **vaneless config was never physically tested** — it is a recommendation for future work.
- CC3's rig runs a **suppressed inlet at 85,360 Pa**, not 101,325.
- The digitizer excluded the "Design Intent" marker, distinguished adiabatic from polytropic
  symbols (and *proved* it), and rejected SRV2 Figs. 14/15 as **CFD-vs-CFD**.

---

## 5. The recurring risk: free knobs

Twice now, a plausible-looking free parameter has appeared that could silently absorb a real
error and make the model look calibrated while being wrong.

**`blockage = 0.05`** — justified by citing an exit area that already contained the 5%
(circular). The tests could not see it: blockage 0.00/0.05/0.08 → PR 6.817/6.734/6.679, **all
passing**. Slip would have absorbed the error. **Killed: set to 0.0.**

**`Z_eff`** (splitter-effective blade count) — HECC has 15 main + 15 splitter:

| Z_eff | σ | ψ_euler | +parasitic |
|---|---|---|---|
| 15 | 0.866 | 0.738 | 0.79 |
| **22.5** | 0.899 | 0.771 | **0.81** ← lands *exactly* on the measured value |
| 30 | 0.918 | 0.790 | 0.83 |

All defensible; the middle hits NASA dead on. **Z_eff must come from a cited model, never from
whichever value makes ψ land.** This is now an explicit constraint in the Slice 2 spec.

> **This is the main way the project could still fool itself.** Watch every remaining slice for it.

---

## 6. Open items

| | Impact |
|---|---|
| **HECC measurement uncertainties not extracted** | 🔴 The Tier-C bands (PR ±0.15, η ±2 pts) are **engineering judgement, not traceable to the rig.** You cannot validate tighter than the instrument measures. Load-bearing at the Slice 5 gate. |
| Only **Design-Intent Hot** coordinates exist | ⚠️ We validate *measured* data against *design-intent* geometry — conflates two error sources. Standing caveat on every HECC result. |
| HECC has **no vaneless config** | ⚠️ The impeller cannot be validated *alone*. A Slice 5 pass could in principle be two errors cancelling. Mitigate by checking intermediate stations, not just stage PR. |
| HECC Data Archive (spanwise surveys) | ⬜ Locked (403). Not needed for slices 1–11. Worth an email to NASA *only if* the gate passes. |

---

## 7. What happens next

**Slices 3 → 4 → 5 run autonomously. Then I stop.**

At the gate, the question is binary: **does the fixed physics reproduce HECC's measured
performance?** — PR 4.685 ±0.15, η_poly 85.5% ±2 pts, ψ 0.81 ±0.03, **all three simultaneously**.

- **Pass** → diagnosis confirmed end-to-end. Slices 6–12 become extension, not discovery.
- **Fail** → stop and re-diagnose. Do **not** reach for coefficients.

**HECC is expected to be hard.** Its work factor (0.81) sits outside the range the published
slip/loss correlations were fitted to, and **its own design CFD missed measured efficiency by
2.7 points.** A miss may be a physics-regime finding, not a bug.
