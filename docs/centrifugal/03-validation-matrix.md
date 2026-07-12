# Validation Matrix — Known Designs, Multiple Operating Points

**Date:** 2026-07-11
**Status:** Proposed
**Companion to:** `02-tdd-plan.md` (this document supplies the acceptance gates for its slices)

---

## 0. DATA REALITY (established in Slice 0, 2026-07-11) — read before anything else

The extraction changed the plan. **Three of my earlier recommendations were wrong.**

| Case | Geometry | Design point | Measured map |
|---|---|---|---|
| **HECC** | ✅ **full** — 350 hub + 310 shroud pts (Medic App. C) | ✅ **measured**: PR 4.685, η_tt 82.17%, η_poly 85.53%, 4.9269 kg/s | ✅ **20 measured pts @ 100% Nc** (Table A.4a) |
| **CC3** | ⚠️ missing `r_le_hub`, inducer blade angle, **all** vaned-diffuser geometry | ⚠️ **design intent, NOT measured** | ❌ **plots only** (Figs. 2/8 — no tabulated numbers exist) |
| **SRV2** | ✅ best (only case publishing the inducer tip angle, 26.5°) | ✅ (η absolute missing) | ❌ plots only |
| **Eckardt O/A** | ❌ **no inlet radii** — the inducer cannot be computed. **UNRUNNABLE.** | ⚠️ every field `unverified` | ❌ |

**Corrections to the earlier plan:**

1. **HECC is the FIRST case, not CC3.** CC3 was recommended on survey advice, but it has no
   measured map and incomplete geometry. You cannot validate against *design intent* — that is
   checking the code against another model, not against a machine.
2. **The Eckardt slip stop-gate is DELETED — it cannot run.** Slip is instead validated by
   (a) unit-testing each model against the **published σ** in its source paper, and
   (b) HECC's **measured work factor ψ = 0.81** as the in-situ check. ψ is a direct consequence
   of slip, so it validates it in place.
3. **Only Design-Intent HOT coordinates exist.** There is no As-Manufactured table, contrary to
   the earlier instruction. ⚠️ **We therefore validate a *measured* map against *design-intent*
   geometry, which conflates two error sources.** Record this in every HECC result. Do not
   silently absorb it into a coefficient.

**Resolved (was open in `VALIDATION_PLAN.md` Step 2.2):** HECC PR is measured **impeller inlet
(Station 1) → EGV exit (Station 4)** — full stage, downstream of both diffuser and EGV.

**Traps found and avoided:**
- HECC Appendix A Tables A.3/A.16/A.17 span 85–105% Nc but are **CFD, not measured** — and they
  over-predict (PR 4.83 / η 86% vs the measured 4.68 / 82.2%). Calibrating against them would
  have tuned our code to a CFD error.
- **HECC's vaneless config was never physically tested** — it is a recommendation for future
  work. There is no measured HECC vaneless data. (This kills the old T1.3.)
- **CC3's rig runs a suppressed inlet at 85,360 Pa**, not 101,325. The CFD in the same paper used
  ambient. Mixing them shifts every result.
- HECC also runs a **suppressed inlet (p₀ ≈ 11 psia)**. PR/η are preserved under corrected
  scaling, but physical mass flow is not.

---

## 1. The governing rule

> **One coefficient set. All machines. No per-machine retuning.**

This is the whole point of a matrix. A meanline code with ~10 loss correlations and a slip
model has enough free parameters to hit *any single design point* by tuning. Hitting one
point proves nothing — and the previous HECC effort is the cautionary example: the loss
coefficients were being tuned toward a target while the real defect (a 2.87× discarded
pressure term) sat untouched.

Validation is therefore defined as:

1. Fix **one** slip model and **one** loss set (Oh–Yoon–Chung 1997 default).
2. Freeze the coefficients.
3. Run **every machine at every operating point** in the matrix.
4. Report all of it — including the failures.

A coefficient set whose CC3 miss is smaller than its HECC miss has told us something true about the
physics — **CC3 can only FAIL or be INCONCLUSIVE, never PASS**: its uncertainty band is SCALED from
HECC, and `docs/paper/01-uncertainty.md` rule 2 forbids a SCALED band from ever buying a pass, only
from judging whether a miss is significant. A coefficient set retuned per machine has told us
nothing.

**Corollary — the "no silent tuning" rule:** any coefficient that is changed from its
published value must be recorded in `data/coefficients.md` with a justification and the set
of cases it was validated against. No magic numbers.

---

## 2. The machines

Five known designs, ranked by validation value. Details and sources in
`research/notes/03-validation-cases.md`.

| Case | PR | ṁ (kg/s) | RPM | U₂ (m/s) | r₂ (mm) | b₂ (mm) | Blades | Backsweep | Geometry | Map |
|---|---|---|---|---|---|---|---|---|---|---|
| **CC3** | 4.0 | 4.54 | 21,789 | 492 | 215.5 | 17 | 15+15 | 50° | ✅ public | ✅ |
| **HECC** | 4.68 | 4.92 | 21,789 | 492 | 215.8 | 15.5 | 15+15 | 32–42° | ✅ public | ✅ |
| **Eckardt O / A** | ~2.1 | ~5.3 / 4.5 | 14,000 | 293 | 200 | 26 | 20 | **0° / 30°** | ⚠ secondary | ⚠ digitize |
| **SRV2** (Krain) | 6.2 | 2.55 | 50,000 | 586 | 112 | 8.7 | 13+13 | 52° | ✅ public | ⚠ digitize |
| **RadiVer** | — | — | — | — | — | — | 15 | backswept | 🔒 license | 🔒 license |

### Why this specific set — each one buys a different thing

- **CC3** — the field's reference case, and NASA's own explicit baseline for HECC. Well-behaved
  for a meanline model: *constant* 50° backsweep, no exotic lean, work factor 0.60 (inside the
  range where the standard slip/loss correlations were fitted). Crucially it has **both a
  vaneless and a vaned config**, which lets error be localised to a component — validate the
  impeller *alone* before the diffuser exists. **If the code can't do CC3, nothing downstream
  is trustworthy.**

- **HECC** — same tip speed (492 m/s), same corrected speed (21,789 rpm), nearly the same exit
  radius (215.8 vs 215.5 mm) — but work factor **0.81 vs 0.60**. HECC was built as a
  same-tip-speed, higher-work, more-compact replacement for CC3. **This is a controlled
  experiment, not two arbitrary cases.** The only major variable is loading. If the code
  tracks CC3 and misses HECC, the delta names the correlation that breaks at high work factor.

- **Eckardt Rotor O and Rotor A** — the same rig with **0° and 30° backsweep**. Low Mach, no
  splitters, no shock. This is the canonical **slip-factor isolation** case: β₂b is the only
  thing that changes, so slip is not confounded by shock or clearance loss. Two designs for
  the price of one. *(Geometry provenance is weak — see Risks.)*

- **SRV2** — the transonic stress test. PR 6.2, U₂ 586 m/s, M_rel > 1 at the inducer. Exercises
  the shock/choke path and the supersonic Mach branch. It is also the only case that publishes
  the **inducer tip blade angle** (26.5°) outright.

- **RadiVer** — purpose-built for impeller–diffuser interaction. License is free but requires a
  signed agreement with a days-to-weeks turnaround. **Start the request in Slice 0** so it
  lands when Slice 6 needs it. Zero cost to asking early.

---

## 3. The operating points

Not one point per machine — a grid. This is what a matrix means.

### Tier 1 — Design point (5 machines, 6 configs)

The minimum bar. Each machine at its published design condition.

| ID | Case | Config | Condition | Check |
|---|---|---|---|---|
| T1.1 | CC3 | **vaneless** | 100% N, 4.54 kg/s | PR, η_tt, exit swirl |
| T1.2 | CC3 | **vaned** | 100% N, 4.54 kg/s | PR, η_tt |
| T1.3 | HECC | **vaneless** | 100% N, 11 lbm/s (PR 4.55, η 83.8%) | PR, η_tt |
| T1.4 | HECC | **vaned** | 100% N, 10.85 lbm/s (PR 4.68, η 82.2%) | PR, η_tt, ψ |
| T1.5 | Eckardt **O** | vaneless | 14,000 rpm design | **σ**, work factor |
| T1.6 | Eckardt **A** | vaneless | 14,000 rpm design | **σ**, work factor |
| T1.7 | SRV2 | vaneless | 50,000 rpm, 2.55 kg/s | PR, η, M_rel,inducer |

**Acceptance:** PR ±0.15 · η_poly ±2 pts · ψ ±0.03 — with the **frozen** coefficient set.

### Tier 2 — Speedline (multiple mass flows at 100% N)

Tests the *shape* of the characteristic, not a single point. This is where a fudged model
falls apart: it can be tuned to one point but cannot reproduce a slope.

| ID | Case | Points | Range |
|---|---|---|---|
| T2.1 | CC3 vaneless | ≥6 | surge → choke, 100% N |
| T2.2 | CC3 vaned | ≥6 | surge → choke, 100% N |
| T2.3 | HECC vaned | ≥6 | surge → choke, 100% N (Medic Appendix A, tabulated) |

**Acceptance:** RMS PR error < 0.15 along the line; **choke flow ±3%**; **surge flow ±8%**;
and the sign of dPR/dṁ correct everywhere (no false positive-slope region).

### Tier 3 — Full map (multiple speeds)

| ID | Case | Speeds |
|---|---|---|
| T3.1 | HECC vaned | **70, 80, 90, 100, 105% Nc** (Braunscheidel Fig. 8 / Harrison Fig. 11; numbers in Medic App. A) |
| T3.2 | CC3 | published speedlines |
| T3.3 | SRV2 | **100, 80, 60% Nc** (50,000 / 40,000 / 30,000 rpm) |

**Acceptance:** η peaks **near design speed**. *(The current code's η falls monotonically with
speed — 60.3% at 70% N down to 54.5% at 105% N. The existing validation sheet already flags
this as "likely an artifact". It is. This test exists to catch exactly that class of failure.)*

### Tier 4 — Station-level (the strongest test available)

Map-endpoint agreement can hide compensating errors — an over-predicted impeller cancelling an
under-predicted diffuser. Station data catches that.

| ID | Case | Data |
|---|---|---|
| T4.1 | CC3 | spanwise exit rake at R/R_TE = 1.18 — total pressure + swirl |
| T4.2 | HECC | impeller-exit surveys (vaneless config): spanwise P₀, swirl angle |
| T4.3 | HECC | stage inlet surveys (cobra 3-hole): spanwise P₀, flow angle |

**Acceptance:** impeller-exit swirl angle ±3°, exit P₀ ±3%.

*Note:* HECC measured exit swirl **34.3°** against a design intent of **14°** — a 20° miss. Any
model that "predicts" 14° is matching the intent, not the machine. T4.2 is the test that
distinguishes those two.

---

## 4. Progressive gating

The matrix is not run all at once. **Validation is not a phase at the end — it is how you know
a slice is done.** Each slice of `02-tdd-plan.md` unlocks a tier:

| After slice | Unlocks | Why |
|---|---|---|
| **1** (tracer: rothalpy core) | Isentropic check: impeller PR ≈ 5.35 at ψ = 0.75, zero losses | Proves the 2.87× P0R term is restored |
| **2** (slip) | **T1.5, T1.6** (Eckardt O/A) | Slip isolated, nothing else can confound it |
| **5** (full loss set) | **T1.1, T1.3** (CC3 + HECC vaneless — impeller only) | Impeller validated before any diffuser exists |
| **6–7** (diffusers) | **T1.2, T1.4, T4.1–T4.3** | Full stage + station data |
| **8–9** (solver, speedline) | **T2.1–T2.3** | Needs a real outlet BC to sweep back-pressure |
| **10–11** (choke/surge, map) | **T3.1–T3.3**, **T1.7** (SRV2) | Needs choke/surge detection |

**Stop-gates.** Do not proceed past:

- **Slice 2** until Eckardt O *and* A both give σ within ±0.02 of published. Slip is the one
  piece of physics with no fallback — if it's wrong, everything downstream is compensating.
- **Slice 5** until CC3 vaneless passes T1.1. If the impeller is wrong, a passing full-stage
  number is two errors cancelling. ⭐ **This is also the hard review-with-user gate.**

---

## 5. Reporting

A single generated `docs/centrifugal/VALIDATION_RESULTS.md`, regenerated by
`pytest --validation`, containing for every matrix cell: predicted, measured, error, pass/fail,
and **the coefficient set used** (which must be identical across all rows).

Failures are reported, not tuned away. Specifically:

> **HECC is expected to be the hardest case and may not pass.** Its work factor (0.81) sits
> outside the range where the published slip and loss correlations were fitted, and **its own
> design CFD missed measured efficiency by 2.7 points.** **CC3 can only FAIL or be INCONCLUSIVE,
> never PASS** (`docs/paper/01-uncertainty.md` rule 2: its band is SCALED from HECC and may only
> judge whether a miss is significant, never buy a pass). If CC3's miss is smaller than HECC's,
> that is a physics-regime finding worth publishing — not a bug to be coefficient-fitted into
> submission.

---

## 6. Risks

| Risk | Mitigation |
|---|---|
| **Eckardt geometry provenance is weak** — both originals are paywalled; every circulating table is secondary literature | Flag all Eckardt inputs as UNVERIFIED. Use it *only* for the slip A/B (where the *relative* O-vs-A difference is robust even if absolute geometry is uncertain). Never as map validation. |
| CC3 coordinate report is a **scanned PDF** (no text layer) | Not blocking. Kulkarni Table 1 gives every meanline input except inducer blade angle. Derive that from the velocity triangle, or cross-check against SRV2's published 26.5°. OCR only if station-level work demands it. |
| HECC Data Archive returns **HTTP 403** anonymously | Geometry + map are in the NTRS PDFs already downloaded. Email `herbert.harrison@nasa.gov` for the experimental CSVs (needed for T4.2/T4.3). Start in Slice 0. |
| SRV2 / Eckardt maps must be **digitized from plots** | Budget a digitizing session (WebPlotDigitizer). Record the digitized points as CSV with a provenance note; treat as ±3% data, not exact. |
| RadiVer license round-trip is slow | Request in Slice 0, in parallel. It is needed only at Slice 6. |
| Design-Intent vs As-Manufactured geometry differ | HECC publishes both. **Use As-Manufactured Hot** for map validation — validating against a measured map with design-intent geometry conflates two errors. (The previous effort left this decision blank in `VALIDATION_PLAN.md` Step 0.2.) |
