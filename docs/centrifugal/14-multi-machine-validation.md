# Multi-machine validation — the experiment that breaks the degeneracy

**The problem.** Every conclusion this project has drawn rests on **one machine**. Five independent
falsifications (`13-literature-review.md`) agree that the residual is structural — but a structural
residual found on one machine cannot distinguish three hypotheses:

1. **our physics is wrong** (a loss mechanism we do not model),
2. **our HECC geometry sourcing is wrong**,
3. **HECC's measurements carry a bias.**

**These are perfectly confounded on a single machine.** No amount of further HECC analysis separates
them. Only an **independent rig — independent instruments, independent team, independent decade** —
can, because it will not share a bias with NASA's.

---

## 1. What the rig can actually resolve — the floor under every claim

From `data/hecc/UNCERTAINTY.md` (Braunscheidel et al. 2014, the *test* paper — the only HECC source
carrying a measurement-uncertainty analysis; Medic's CR has **CFD** uncertainty only, do not
conflate).

| quantity | rig uncertainty (2σ) | our error | ratio | verdict |
|---|---|---|---|---|
| **stage PR_tt** | **±0.0074 abs (±0.16 %)** | +0.2375 abs | **32×** | **falsified — real** |
| η_tt | ±1.1 points | +0.56 points | 0.5× | **inside the error bars** |
| η_poly | **NOT STATED** | — | — | no floor exists |
| **ψ (work factor)** | **NOT STATED** | — | — | **not instrument-traceable** |

> **Only stage PR_tt is falsified beyond the rig's ability to be wrong.** The ψ gate this project has
> been passing and failing against is **engineering judgement**. The η "agreement" of +0.7 % is
> evidence of nothing, in either direction.

**Consequence for this plan: the second machine must reproduce a quantity with a STATED
uncertainty.** A machine with a beautiful map and no error bar is worth less, as an arbiter, than
one with a modest map and a traceable one.

---

## 2. Candidate ranking — by uncertainty availability FIRST

| # | Machine | Geometry (citable) | Measured data + **stated uncertainty** | Held? | Cost |
|---|---|---|---|---|---|
| **1** | **Eckardt rotor O** | **Kovář et al. 2021 Table 1** (complete meanline geometry) + TM-75232 Fig. 4.1 | **TM-75232 §5.6 / Table 5.1: p_t3 ±0.5–1.5 %** at R/R₂ = 1.017; ṁ ±1 % (Venturi); N ±0.03 %. **The only candidate with an instrument-traceable error bar on the exact quantity in question** — impeller-exit total pressure, *diffuser-free* | ✅ **both** | **1–2 days** |
| 2 | Eckardt rotor A | same | map only (Kovář et al. Fig. 10); no stated uncertainty | ✅ | +0.5 day |
| 3 | CC3 (vaneless) | Kulkarni Table 1; full coords in McKain & Holbrook CR-204134 (**scanned, no text layer**) | `data/cc3/speedline_digitized.csv`. **NO stated uncertainty.** ⚠️ **Same NASA GRC CE-18 test cell, sharing rig hardware, as HECC** ⇒ **cannot arbitrate hypothesis 3** | ✅ PDFs | ~1 day |
| 4 | SRV2 | GT2011-46505 Table 1 | plots only; no uncertainty; **transonic inducer, PR 6.2 — needs a validated shock path we do not have.** Would confound, not discriminate | ✅ | out of scope |
| 5 | RadiVer | license-gated | license-gated | ❌ | **cannot be done** |

**Stated plainly, what cannot be done:** Eckardt's original 1976/1980 ASME papers are paywalled — the
stage map with primary provenance is unobtainable; we go through Kovář et al.'s CC-BY figures (a *secondary*
digitization, whose added uncertainty must be quantified and reported). Eckardt A's impeller-exit
survey is unobtainable. The HECC Data Archive URL returns 403.

### Why Eckardt O is decisive — and why CC3 is not

|  | ψ | Mach regime | rig |
|---|---|---|---|
| **HECC** | 0.81 (high) | high (PR 4.68) | GRC CE-18 |
| **Eckardt O** | **also high** (radial blades, β₂b = 0) | **low** (PR ≈ 2.1, subsonic) | **DLR, 1970s — fully independent** |
| CC3 | **0.60 (conventional)** | high (PR 4.0) | **GRC CE-18 — same cell, shared hardware** |

**This corrects the project's standing narrative.** Eckardt O's work factor is *also* high (no
backsweep), so if the model hits Eckardt O and misses HECC, **the discriminating variable is the
Mach/compressibility regime, not ψ per se.** That is sharper — and different — from the current
"ψ = 0.81 is out of the correlations' fitted range" story.

And the clincher: **Kovář et al. 2021 validated the very loss-set lineage we implement against
Eckardt O and A.** A miss there, with published coefficients, is **unambiguously our defect.**

---

## 3. The decisive experiment

**Configuration.** Eckardt O, 14 000 rpm, ṁ = 5.31 kg/s. Impeller + `VanelessSpace` only, evaluated
at **R/R₂ = 1.017** — Eckardt's own measurement plane. **No vaned diffuser, no EGV** — which also
bypasses every weak HECC station and tests the impeller *in isolation*, exactly where the live
question lives.

**Compare:** model `p_t3/p_t0` against TM-75232's measured impeller-exit total pressure, at three
operating points on the 14 000 rpm line.

**Resolving power.** Eckardt's instrument band ±1.5 % (worst case) ⊕ digitization ⊕
contour-reconstruction allowance ⇒ **decision threshold ±3 %**. HECC's impeller-level residual, if
structural, is +4.3–5.1 % — **resolvable with margin.**

### Pre-registered branch map — committed to git BEFORE the driver exists

Let `ε = model/measured − 1`, at matched corrected flow ±1 %.

| branch | outcome | conclusion |
|---|---|---|
| **A** | **ε ≥ +3 %** (same sign, similar magnitude as HECC) | **The defect is in OUR IMPELLER PHYSICS.** HECC's rig and our HECC geometry are **exonerated**. *Refuted by any \|ε\| < 3 %.* |
| **B** | **\|ε\| ≤ 1.5 %** (inside Eckardt's own band) | Model is correct **where the correlations were fitted**. Remaining: HECC out-of-range (Mach × ψ) **vs** HECC rig bias **vs** HECC geometry error. → **run the third discriminator** (below) |
| **C** | **ε ≤ −3 %** (opposite direction) | **The loss set is MACHINE-DEPENDENT** ⇒ falsifies the **one-coefficient-set doctrine itself.** The most consequential outcome. Reported as the headline, never buried. |
| — | 1.5 % < \|ε\| < 3 % | **underpowered.** Escalate to Eckardt A (backsweep response) and the Fig. 9 speedline *slope* before concluding anything. |

**The third discriminator (Branch B only):** CC3 vaneless — same rig family as HECC, **conventional
ψ = 0.60**, high Mach.
- **CC3 hits** ⇒ the problem is **HECC-specific** (range or geometry). The spanwise backsweep
  ambiguity becomes the prime suspect — **to be bounded, not tuned.**
- **CC3 misses in the same direction** ⇒ either a **GRC-rig-family bias** or a
  **compressibility-dependent physics defect** that Eckardt's subsonic regime cannot excite.

---

## 4. Acceptance criteria — traced to resolving power, not to judgement

| machine / quantity | rig uncertainty | band | justification |
|---|---|---|---|
| HECC PR_tt | ±0.16 % | report raw; "consistent" ≤ ±2 % | rig floor is 0.16 %, but **model-form** error dominates. NASA's own design CFD missed HECC's η by **2.7 points** — a meanline model claiming ±1 % would be claiming to **beat NASA's CFD**. That should provoke suspicion, not confidence. |
| HECC η_tt | ±1.1 pts | ±2 pts | rig floor ⊕ model allowance |
| **HECC ψ, η_poly** | **NOT STATED** | **NOT a primary gate** | untraceable. Keep as a secondary consistency print only. |
| **Eckardt O p_t3/p_t0** | **±0.5–1.5 %** | ±2 % consistent; **±3 % decision** | 1.5 % instrument ⊕ ~0.5–1 % digitization ⊕ contour allowance |
| Eckardt ṁ | ±1 % | match within ±1 % | stated |
| CC3 PR_tt | **NOT STATED** | **direction/shape only — never a quantitative gate** | no error bar exists to gate against |

---

## 5. The anti-tuning protocol — enforced by commit order, not by good intentions

A second machine is exactly the kind of thing that becomes a retuning opportunity. The enforcement is
**mechanical**:

1. **Commit 1 (before any Eckardt file exists):** `tests/validation/test_frozen_coefficients.py` —
   asserts every numeric coefficient in `OhLossSet`, `WiesnerSlip` and the diffusion components
   equals the value recorded in `data/coefficients.md`, **byte for byte**. Plus
   `docs/centrifugal/15-eckardt-prereg.md` — the branch map above, the exact command line, and the
   **git hash of the coefficient file**.
2. **Commit 2:** geometry build script + CSVs. **Data only — no model contact.**
3. **Commit 3:** the driver.
4. **Commit 4:** the first run's output, pasted **verbatim**, into `16-eckardt-result.md` — **in the
   same commit as any interpretation.** *The number lands in history before the interpretation does.*

**Any coefficient change after Commit 1 fails CI** until `data/coefficients.md` documents it — **and
invalidates the pre-registration.** The prereg doc must say so explicitly. The `validation-auditor`
agent reviews commits 2–4.

---

## 6. Sequencing — the smallest step that produces a real result

| # | step | cost | note |
|---|---|---|---|
| **0** | ✅ **DONE** — TM-75232 moved to `research/papers/eckardt_1978_NASA-TM-75232_jet-wake-dissertation.pdf` | — | *Was in an ephemeral scratchpad. Most time-critical action in the plan.* |
| 0b | Commit the frozen-coefficients test + prereg doc | ½ day | **before anything else touches the model** |
| **1** | **Eckardt O geometry + driver; run 3 points; report whichever branch fires** | **1–2 days** | **This alone can falsify. No 5-machine matrix needed first.** |
| 2 | Eckardt A (backsweep response) | +½ day | near-free marginal cost |
| 3 | **Conditional on Branch B only:** CC3 vaneless | ~1 day | OCR CR-204134 only if the contour sensitivity check demands it |

**Explicitly NOT planned:** SRV2 (no validated shock/choke path — would confound), RadiVer
(license-gated), and **any re-run of HECC with changed coefficients.**

### The one honest caveat on Eckardt

Its meridional **interior contour** must be reconstructed from drawing arcs — Kovář et al. Table 1 gives the
meanline dimensions (D₁h 90 mm, D₁s 280 mm, D₂ 400 mm, b₂ 26 mm, L_z 130 mm, camber length 204.8 mm,
Z = 20, **no splitters**, β₂b = 0° for O / 30° for A), not a coordinate table. The build script must
therefore carry a **sensitivity check**: perturb the reconstructed arcs and assert the station
quantities move **≪ the decision threshold**. **If they do not, the reconstruction is inadequate and
we say so** — rather than reporting a result the geometry cannot support.
