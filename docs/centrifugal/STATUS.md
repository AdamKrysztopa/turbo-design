# Status Report — Centrifugal Compressor Support

**Date:** 2026-07-11
**Branch:** `feat/nasa-hecc` (16 commits ahead of origin)
**Tests:** **136 green**
**Upstream `turbodesign/`:** **untouched — zero lines changed**

---

## ⚠️ Read this first: "avoided" is not "fixed"

**Zero lines of NASA's `turbodesign/` have been modified.** `compressor_math.py:246` still reads:

```python
P0R_local = upstream.P0R - row.Yp * (upstream.P0R - upstream.P)
```

— the defect, in place, exactly as written.

We **avoid** all eight defects by construction in a new `turbodesign/centrifugal/` module that
routes around `compressor_math.py` entirely. **The upstream fixes are not written yet** (they are
PR 1 in `05-upstream-pr-plan.md`).

> **Never tell NASA these are "fixed."** They can open the file and see otherwise. The correct
> claim is: *diagnosed, demonstrated by a working module, fixes proposed.*

---

## 1. The headline

The HECC model was failing because of **eight defects in the library** — not loss tuning, not
geometry precision, not streamline count. All eight are **invisible on an axial machine**. The
library was never wrong for its intended use; this was the first attempt to drive it somewhere its
assumptions do not hold.

| | Before | Now | NASA measured |
|---|---|---|---|
| P0R₂,is / P0R₁ | **1.000** ← the bug | **2.793** | — |
| Impeller PR (lossless) | ~1.90 | **6.817** | — |
| Work factor ψ | **0.955** | **0.8132** | **0.81** ✅ |
| η_poly (impeller) | 55.1% | 0.9106 | *(stage: 85.5%)* |
| Stage PR | 2.99 | *(needs diffuser — Slice 7)* | 4.685 |
| Entropy, lossless | — | −3.6e-14 | 0 |

---

## 2. The eight defects

| | Defect | Our module | Upstream |
|---|---|---|---|
| **A** | `P0R₂,ideal = P0R₁` (`compressor_math.py:246`) — true only when U₁=U₂. Discards a **2.79× pressure term**. THE 54% efficiency hole. | ✅ Avoided | 🔴 **still broken** |
| **B** | Impeller exit b₂ = 0 (hub/shroud forced to same x). Exit area **129× too small**. *(a setup error, not a library bug)* | ✅ Avoided | n/a |
| **C** | **No slip factor exists anywhere.** ψ = 0.955 vs 0.81. | ✅ Avoided | 🔴 **absent** |
| **D** | All **16** OTAC centrifugal loss models declare `LossType.Enthalpy`, silently dropped to `Yp = 0` — a loss-free impeller, no error, no warning. | ✅ Avoided | 🔴 **still broken** |
| **E** | `Vr = W·sin(φ)` should be `Vm·sin(φ)`. Zero error at φ=0; catastrophic at φ=90°. | ✅ Avoided | 🔴 **still broken** |
| **F** | Band-area formula adds **m³ to m²**; negative area on a decreasing-x cut. | ✅ Avoided | 🔴 **still broken** |
| **G** | Exit Mach capped at 1.0 — transonic impeller inexpressible. | ✅ Avoided (M₂=1.080 solves) | 🔴 **still broken** |
| **H** | Outlet BC inert — 450 kPa and 480 kPa gave **bit-identical** PR. | ⬜ Slice 8 | 🔴 **still broken** |

### Three prior conclusions, refuted

- ❌ *"Geometry is 90% of the problem"* — it was ~3%, sitting beside a 54% hole.
- ❌ *"Single streamline underestimates PR by 30–35%"* — **not a real effect.** Unsourced; the
  entire prior recovery plan rested on it.
- ❌ *"Hub and shroud MUST be at the same x"* — **inverted.** That is what set b₂ = 0.

---

## 3. Independent confirmation

**Stop-gate cleared against NASA's own coordinates:** hub and shroud cross r₂ = 215.81 mm at
x = 133.73 and 118.19 mm — **separated in x by 15.540 mm** against a published b₂ of **15.47 mm**.
**Error: +0.07 mm (0.45%).** Two independent methods agreed.

**A frozen oracle** (independent meanline calc, not using `turbodesign`) reaches PR 4.14 /
η_poly 83.2% / ψ 0.751 with *un-tuned* losses, where `turbodesign` returns 2.99 / 55.1% / 0.955.

---

## 4. Slices

| # | Slice | Status |
|---|---|---|
| 0 | Ground truth (5 rigs) | ✅ |
| 1 | Rothalpy-consistent impeller | ✅ |
| 2 | Slip (Wiesner/Stanitz/Busemann/Qiu) | ✅ |
| 3+4 | Internal/parasitic split | ✅ |
| 5 | Full Oh 1997 + Aungier loss set | ✅ **ψ = 0.8132 vs 0.81, zero tuning** |
| **5a** | **B1 — Reynolds / real test condition** | 🔴 queued |
| **5c** | **C1 — Japikse two-zone (jet/wake)** | 🔴 queued |
| **5e** | **Incidence loss is structurally dead** | 🔴 **blocks the map** |
| 5d | As-Manufactured geom + impeller-alone | 🔒 archive |
| 6–7 | Vaneless space → vaned diffuser + EGV | ⬜ ⛔ **GATE** |
| 8–12 | Solver, map, close-out, upstream PR | ⬜ |

---

## 5. What is NOT proven — read before quoting any number

**ψ = 0.8132 passes, but the pass is fragile.**

- **89.5% of all parasitic work is one correlation** — Oh's recirculation, a `sinh(α₂)³` form that
  grows *exponentially* with exit swirl angle. **Drop it and ψ = 0.7693 — a clear fail.** This is
  also the exact model upstream's OTAC got wrong (double `np.radians`, zeroing it).
- **Incidence loss is structurally zero — always.** No inducer blade-metal-angle field exists, so
  Conrad's term collapses to 0 even off-design. **Incidence loss is what makes efficiency roll over
  on a speedline.** Slices 9–11 cannot produce a correct map until this is fixed. *This is defect D
  reborn in our own code.*
- **PR and η cannot be judged yet.** HECC's measured PR = 4.685 is a **stage** value (Station 1 →
  EGV exit); we have no diffuser until Slices 6–7. The gate is at **Slice 7**, not 5.

**Honest framing:** *the physics is closing.* It is **not** *validated*.

---

## 6. Two corrections to earlier reporting

**HECC's vaneless config WAS tested.** I previously reported it was never run (Medic's 2017 report
lists it as future work). The **HECC Data Archive** (Harrison TM §7, published 2023–24) contains a
full vaneless dataset — experimental data, impeller-exit surveys, tip clearance — and states *"the
impeller is unchanged."* **⇒ the impeller CAN be validated alone**, which removes the biggest known
weakness of the Slice 7 gate.

**We are comparing two different machines.** All HECC experimental data is **As-Manufactured**; we
use **Design-Intent**. Robles Vega et al. found the differences (splitter LE metal angle, exit
radius, blade thickness) *"too large to be hot-to-cold transformation error."*

Both fixes live in the **locked** HECC Data Archive → `08-email-nasa-hecc-archive.md`.

---

## 7. Measurement uncertainty (extracted — Braunscheidel 2014, Table 5)

| Quantity | Rig uncertainty | Our band | Ratio |
|---|---|---|---|
| **PR_tt** | **±0.0074** (±0.16%) | ±0.15 | **20× looser** |
| **η_tt** | **±1.1 pts** (2σ) | ±2 pts | 1.8× — well matched |
| η_poly | **not stated** | ±2 pts | no traceable floor |
| ψ | **not stated** | ±0.03 | no traceable floor |

**The rig resolves PR 20× tighter than we validate to — so a PR miss is a real model miss, not
measurement noise.** There is nowhere to hide. The η_poly and ψ gaps are **flagged, not filled**.

---

## 8. The recurring risk: free knobs

Three times now a plausible free parameter has appeared that could silently absorb a real error:

| | Knob | Fate |
|---|---|---|
| 1 | `blockage = 0.05` — justified by citing an area that already contained the 5% (circular). Tests could not see it: 0.00/0.05/0.08 → PR 6.82/6.73/6.68, **all passing**. | **Killed → 0.0** |
| 2 | `Z_eff` — 22.5 lands ψ *exactly* on the measured 0.81. The **cited** model gives 25.31. | **Cited model used** |
| 3 | Oh recirculation — now carries 89.5% of parasitic work | ⚠️ **live risk** |

> **This is the main way the project could still fool itself.**

---

## 9. Open decisions

| | |
|---|---|
| **Send the NASA email** | `08-email-nasa-hecc-archive.md`. ⚠️ **Verify the contact is current** — the TM is from Dec 2024 and people move. Consider cc'ing Paht Juangphanich (he maintains the repo and the defect is his code) or the co-authors still at GRC. |
| **Launch the machine-database hunt** | Gating item for the transfer-function idea (`07-calibration-research-plan.md`). 3 usable machines today; needs 10–15. |
| **Fix 5e (incidence) before the map** | Not optional if slices 9–11 are to mean anything. |
