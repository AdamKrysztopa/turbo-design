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

The HECC model was failing because of **nine defects in the library** — not loss tuning, not
geometry precision, not streamline count.

> **CORRECTION: "all eight are invisible on an axial machine" was WRONG, and the corollary
> "fixing them carries no regression risk" is FALSE.** Verified 2026-07-11:
> - **A** vanishes iff `r₂ == r₁` **per streamline**, not iff `φ == 0`. Axial compressors contract
>   their annulus ⇒ U₁ ≠ U₂ off the meanline. On NASA's own
>   `examples/mattingly-axial-compressor/example9.2.py` the fix moves P0R **+1.57% (hub) /
>   −1.92% (shroud).**
> - **F**'s guard keys on `dx`, not `φ` ⇒ any sloped endwall hits the buggy branch. And
>   `flow_math.compute_streamline_areas` is shared with `turbine_math.py` / `turbine_spool.py` ⇒
>   **fixing it changes AXIAL TURBINE results — the library's primary use case.**
> - **I** (new, below) affects every caller.
>
> An upstream PR touching A, F or I must ship axial regression baselines. There is no free fix.

| | Before | Now | NASA measured |
|---|---|---|---|
| P0R₂,is / P0R₁ | **1.000** ← the bug | **2.793** | — |
| Impeller PR (lossless) | ~1.90 | **6.817** | — |
| Work factor ψ | **0.955** | within **0.3%** | **0.81** |
| Stage PR | 2.99 | within **3.8%** | 4.685 |
| Stage η | 55.1% | within **1.7%** | 85.5% |
| Entropy, lossless | — | −3.6e-14 | 0 |
| **Speedline SHAPE** | — | 🔴 **WRONG — see §5** | — |

*(design-point numbers are at NASA's prose backsweep, with the full diffusion system in place)*

---

## 2. The nine defects

| | Defect | Our module | Upstream |
|---|---|---|---|
| **A** | `P0R₂,ideal = P0R₁` (`compressor_math.py:246`) — true only when U₁=U₂. Discards a **2.79× pressure term**. THE 54% efficiency hole. | ✅ Avoided | 🔴 **still broken** |
| **B** | Impeller exit b₂ = 0 (hub/shroud forced to same x). Exit area **129× too small**. *(a setup error, not a library bug)* | ✅ Avoided | n/a |
| **C** | **No slip factor exists anywhere.** ψ = 0.955 vs 0.81. | ✅ Avoided | 🔴 **absent** |
| **D** | All **16** OTAC centrifugal loss models declare `LossType.Enthalpy`, silently dropped to `Yp = 0` — a loss-free impeller, no error, no warning. **4 of the 16 are PARASITIC** (disc friction, both recirculations, leakage) — wiring all 16 to `Yp` is NOT the fix; it violates rule 6. | ✅ Avoided | 🔴 **still broken** |
| **E** | `Vr = W·sin(φ)` should be `Vm·sin(φ)`. Zero error at φ=0; catastrophic at φ=90°. | ✅ Avoided | 🔴 **still broken** |
| **F** | Band-area formula adds **m³ to m²**; negative area on a decreasing-x cut. Error **−16.5% @ 2 streamlines / −8.3% @ 3 / −4.2% @ 5** (the earlier "2.2%" was ~9 streamlines and understated it ~8×). **NOT axial-safe — shared with `turbine_math.py` / `turbine_spool.py`.** | ✅ Avoided | 🔴 **still broken** |
| **G** | Exit Mach capped at 1.0 — transonic impeller inexpressible. | ✅ Avoided | 🔴 **still broken** |
| **H** | Outlet BC inert — 450 kPa and 480 kPa gave **bit-identical** PR. | ⬜ Slice 8 | 🔴 **still broken** |
| **I** | **`solve()` is NON-IDEMPOTENT.** PR walks **1.302 → 2.009 → 2.029** on repeated calls. Carrier: `P0_ratio`, written as an OUTPUT at `flow_math.py:132` and read back as an INPUT. ⇒ `solve_massflow_for_pressure_ratio` runs `solve()` inside `minimize_scalar` and **has been optimising against a drifting model.** | ✅ Avoided | 🔴 **still broken** |

### Prior conclusions, refuted

- ❌ *"Geometry is 90% of the problem"* — it was ~3%, sitting beside a 54% hole.
- ❌ *"Single streamline underestimates PR by 30–35%"* — **not a real effect.** Unsourced; the
  entire prior recovery plan rested on it.
- ❌ *"Hub and shroud MUST be at the same x"* — **inverted.** That is what set b₂ = 0.
- ❌ *"All the defects are axial-invisible ⇒ no regression risk"* — **false for A, F and I.** See §1.
- ❌ *"`turbine_math.py:73-74` already handles the Enthalpy branch, mirror it"* — **it does not.**
  That is a docstring in a post-processing function that never calls the loss function. The real
  dispatch is `turbine_spool.py:626-645`, and its **currency differs** (efficiency or ΔT₀ in K vs
  OTAC's Δh in J/kg, 10³–10⁴). Mirroring it literally would create a **new** silent bug.
- ❌ *"`backsweep_deg = -37.5` is defensible"* — **unsourced.** See §8.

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
| 5 | Full Oh 1997 + Aungier loss set | ✅ |
| **5a** | **B1 — Reynolds / real test condition** | 🔴 queued |
| **5c** | **C1 — Japikse two-zone (jet/wake)** | 🔴 queued |
| **5e** | **Incidence loss resurrected** | ✅ (was "structurally dead") |
| 5d | As-Manufactured geom + impeller-alone | 🔒 archive |
| **6–7** | **Vaneless space → vaned diffuser + EGV** | ✅ **the diffusion system now EXISTS** |
| **—** | **Throat station / choke** | 🔴 **does not exist. Blocks the map.** |
| 8–12 | Solver, map, close-out, upstream PR | ⬜ |

---

## 5. What is NOT proven — read before quoting any number

**The design point lands. The speedline does not.**

At NASA's prose backsweep, with the full diffusion system, the model sits within
**0.3% on ψ / 3.8% on PR / 1.7% on η**. That is the design point only.

- 🔴 **THE SPEEDLINE SHAPE IS WRONG.** Model η **RISES** toward choke; NASA's measured η
  **COLLAPSES ~20 points** there. The model is not slightly off — it has the **wrong sign of
  slope** on the entire high-flow half of the speedline.
  **[SUPERSEDED 2026-07-11 — throat station now BUILT; see below.] Cause: there was no throat station, so the model COULD NOT CHOKE.** No throat ⇒ no throat blockage,
  no shock, no choke-side loss growth ⇒ loss keeps falling as incidence improves and η rises
  forever. **A map produced now would be qualitatively wrong**, no matter how good the design point
  looks. This is the single blocking item.
- **89.5% of all parasitic work is one correlation** — Oh's recirculation, a `sinh(α₂)³` form that
  grows *exponentially* with exit swirl angle. **Drop it and ψ = 0.7693 — a clear fail.** This is
  also the exact model upstream's OTAC got wrong (double `np.radians`, zeroing it).
- **The design-point pass is not backsweep-robust.** ψ moves **0.0066 per degree** of backsweep;
  NASA's own 32–42° band spans **Δψ = 0.069** against a gate half-width of **0.030**. The pass is
  a statement about one angle, not about the model. See §8.

**Honest framing:** *the design point closes.* The **map does not**, and we know why.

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

Both fixes live in the **locked** HECC Data Archive → `08-email-nasa-hecc-archive-sent.md`.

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

Four times now a plausible free parameter has appeared that could silently absorb a real error:

| | Knob | Fate |
|---|---|---|
| 1 | `blockage = 0.05` — justified by citing an area that already contained the 5% (circular). Tests could not see it: 0.00/0.05/0.08 → PR 6.82/6.73/6.68, **all passing**. | **Killed → 0.0** |
| 2 | `Z_eff` — 22.5 would land ψ *exactly* on the measured 0.81. | **Cited model used.** See correction below. |
| 3 | **`backsweep_deg = -37.5`** — **unsourced**; the midpoint of NASA's *prose* 32–42° band. ψ is a one-parameter family in it (**0.0066/deg**; the band spans **Δψ = 0.069** vs a **0.030** gate half-width). **The Slice-5 pass existed ONLY at this value.** | **Killed → DERIVED from NASA Appendix C coordinates** (`data/hecc/blade_angles.csv`, span-avg TE **32.95°**). ⚠️ the ~5° gap to NASA's prose band is **UNRESOLVED and reported, not tuned away.** |
| 4 | Oh recirculation — carries 89.5% of parasitic work | ⚠️ **live risk** |

> **CORRECTION on `Z_eff`.** This doc, `02-tdd-plan.md`, and the Slice-2 test all called **22.5**
> a "documented trap" / the value the cited model gives as **25.31**. Both framings are sloppy:
> **22.5 is never computed by anything.** It is the arithmetic of "15 + 15/2". The cited
> length-weighted model returns **25.31** with the old meridional-length proxy and **25.405** with
> true meridional lengths integrated from NASA's Appendix C coordinates. There was no trap in the
> code — only in the prose.

> **This is the main way the project could still fool itself.**

---

## 9. Open decisions

| | |
|---|---|
| **Send the NASA email** | `08-email-nasa-hecc-archive-sent.md`. ⚠️ **Verify the contact is current** — the TM is from Dec 2024 and people move. Consider cc'ing Paht Juangphanich (he maintains the repo and the defect is his code) or the co-authors still at GRC. |
| **Launch the machine-database hunt** | Gating item for the transfer-function idea (`07-calibration-research-plan.md`). 3 usable machines today; needs 10–15. |
| ~~**Fix 5e (incidence) before the map**~~ | ✅ **Done** — incidence loss is resurrected. |
| **Build a throat station** | ✅ **DONE.** Throat areas derived from NASA Appendix C by minimum-distance between adjacent blade/vane surfaces: inducer 0.020525 m² (15 passages), vaned diffuser 0.005983 m² (20 passages). **The DIFFUSER limits** and chokes at 5.18 kg/s vs 5.24 measured (−1%); the inducer rotates, so its capacity is a back-pressure-independent ceiling at 5.92 and it cannot be the limiter. Splitters block NEITHER throat (verified geometrically). The old `A_th := A1` overstated the inducer throat by 53%. **The map now has a shape**: η peaks at 5.3 then rolls over, PR collapses 4.91 → 2.92 — displaced ~7% in mass flow because the impeller over-delivers (4% excess work), inflating P0₂ and hence the diffuser's choke capacity. |
| **Resolve the ~5° backsweep gap** | Derived TE angle **32.95°** vs NASA's prose band **32–42°**. Unexplained. Do NOT close it by picking a value that validates better. |


---

## UPDATE 2026-07-11 (later): the throat is built, and it found a bug in OUR code

**Debt D5 is closed.** Throat areas are now derived from NASA's Appendix C coordinates
(`my_scripts/extract_hecc_throat_areas.py` → `data/hecc/throat_areas.csv`), and the model
chokes.

**And wiring it exposed a DIMENSIONAL BUG in our own choke loss** (`docs/PHYSICS-RULES.md` rule 1):

```python
dh = W1xi * (0.05*x + x**7) / 2.0     # ImpellerChokeAungier, as shipped
```

`W` is a velocity (m/s), the bracket is dimensionless — this returns **m/s, not J/kg**.
Every other loss in the module is ½·V². **The square was missing.**

It survived for **exactly the reason the upstream defects survived**: it was structurally
zero (`A_th := A1` ⇒ x < 0 always), so it never produced a number anyone could
dimension-check. *A loss that cannot fire cannot be wrong.* The moment a real throat was
wired it returned 367 J/kg where ~18,000 is needed — 50× low and dimensionally impossible.

**This is the third time this project has been bitten by the same failure mode.** A model
that returns zero is not "conservative", it is **untestable**. That is the single most
transferable lesson here, and it applies to the upstream PR as much as to this module.

### The map now has a shape

| mdot | PR model | η model | NASA |
|---|---|---|---|
| 4.700 | 4.908 | 0.8575 | 4.824 / 0.8608 |
| 5.200 | 4.810 | 0.8828 | 4.204 / 0.8050 |
| 5.300 | 4.767 | **0.8838** ← η peaks | — |
| 5.600 | 3.790 | 0.7686 ← collapse | — |
| 5.650 | 2.924 | 0.6208 | — |

η peaks and rolls over; PR collapses. Neither was reproducible at ANY coefficient value
before today. Incidence gives the surge side, the throat gives the choke side.

Displaced ~7% in mass flow, and the displacement is **explained**: the impeller
over-delivers (4% excess work, ~1.7 η points of missing loss), so P0₂ is high, which
inflates the diffuser's choke capacity. The same root error, surfacing a third time.
