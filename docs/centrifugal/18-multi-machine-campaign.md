# Multi-machine validation campaign — breaking the three-way confound

**SUPERSEDES `14-multi-machine-validation.md`.** That document treated the campaign as one
decisive experiment (Eckardt O) with CC3 as a conditional follow-up. It was right about Eckardt
being the prime target; it was wrong to plan around a single arbiter, because the four machines
we can actually run form a **2×2 factorial in loading × Mach** — and the factorial, not any one
machine, is what separates "high loading" from "high Mach / compressibility" as the
out-of-range variable. That distinction **corrects the project's standing narrative**, which
assumed ψ = 0.81 was the out-of-range variable. `15-experiments-prereg.md` E6 is absorbed here
unchanged; its branch map is extended, not replaced.

**Binding doctrine** (`docs/PHYSICS-RULES.md`, Validation doctrine): *One coefficient set. All
machines. No per-machine retuning. Failures are reported, not tuned away.*

**The scientific situation** (from `13-literature-review.md` §3). The model is falsified on
HECC: stage PR_tt sits at **+5.67 %** against a rig 2σ of **±0.16 %** — **32×** the
instrument's ability to be wrong — and it got *worse*, not better, as each of six sourced fixes
landed. Five independent falsifications agree that no coefficient, blade count, slip model, or
blockage in its defensible range can supply the missing **≈6–7 kJ/kg** of internal loss. Three
hypotheses remain, perfectly confounded on one machine:

- **H1 — our physics is wrong.** A loss mechanism we do not model. Leading candidate:
  **unsteady jet-wake losses**, which every steady correlation in our literature base omits and
  which NASA's own unsteady CFD shows are present (separated diffuser-TE flow, negative splitter
  loading, ±5° instantaneous incidence swings).
- **H2 — our HECC geometry sourcing is wrong.** Remaining suspect: the spanwise backsweep
  ambiguity (Fig. 18 span-weighting, ≲2 % on work).
- **H3 — HECC's rig carries a bias.** Only stage PR is falsified beyond the rig's stated 2σ.
  η_tt is *inside* its ±1.1-point band. ψ and η_poly have **no stated uncertainty at all**. And
  the impeller/diffuser split rests on NASA's two weakest stations: **2.2** (NASA's own verdict:
  qualitative use only) and **2.4** (Kiel heads read outside their calibrated Mach range,
  M₃ = 0.868 vs calibration ceiling 0.75).

No amount of further HECC analysis separates these. More machines is the only way.

---

## 0. What changed since `14` — and what was verified this session (2026-07-11)

Three things make this plan different from `14`:

1. **Eckardt's geometry is now citable, not quarantined.** `data/eckardt/rotor_{O,A}.yaml`
   remain **UNUSABLE** — self-labelled "UNVERIFIED. SECONDARY LITERATURE ONLY. DO NOT USE FOR
   MAP VALIDATION", every field `unverified: true`. They stay quarantined. But **Kovář, Tater,
   Mačák & Vampola, *Energies* 2021, 14(24):8545 (open access, CC-BY,
   `research/papers/kovar_2021_energies-14-8545_loss-model-set.pdf` — filename is a legacy misnomer,
   the paper is Kovář et al. 2021), Table 1** carries a complete,
   citable meanline geometry table for both rotors. **Verified against the PDF by `pdftotext`
   this session** — reproduced in §2.1 below, including two corrections to this campaign's own
   brief.
2. **Eckardt's rig uncertainty is now held and verified.** `research/papers/
   eckardt_1978_NASA-TM-75232_jet-wake-dissertation.pdf` (+ OCR `.txt`), Eckardt's own DFVLR
   report, §5.6 + Table 5.1 —
   **verified this session** (§2.1). It states instrument uncertainties **on the exact quantity
   in question** (impeller-exit total pressure), **measured diffuser-free, on an independent
   rig**. No other candidate has that.
3. **The factorial.** Eckardt O has **high loading but low Mach** (radial blades, U₂ = 293 m/s,
   PR ≈ 2.1, subsonic). HECC has **high loading and high Mach**. CC3 has **conventional loading
   and high Mach**. Eckardt A fills the fourth cell. Four machines, two axes — that is a 2×2,
   and it must be exploited as one (§1).

### Session verification record

| claim | verified against | result |
|---|---|---|
| Kovář et al. Table 1 is a complete meanline geometry for O and A | `pdftotext -layout`, p. 13 ("Table 1. Algorithm input parameters") | **CONFIRMED** — full table in §2.1. Two corrections: **204.8 mm is the blade camber-line length L̃; the meridional lengths L_m are 173.9 mm (O) / 169.3 mm (A)**. And Table 1 gives inducer *blade angles at three spans* (h/ξ/s), LE inclinations χ and curvatures κ — richer than the brief assumed. |
| TM-75232 states instrument uncertainties at the impeller-exit plane | OCR text, §5.6 (report p. 99–103) + Table 5.1 (report p. 72) | **CONFIRMED.** §5.6: speed **±0.03 %**; Venturi mass flow **"less than approximately ±1 %"**. Table 5.1 (at n = 14 000 rpm, ṁ = 5.31 kg/s, **R/R₂ = 1.017**): **p_t3 ±0.5…1.5 %** (example value 2.25 bar), p₃ ±0.5…1 %, T_t3 ±0.5…1.5 % (via Euler-moment Eq. 5.8), c₃ up to ±3.5 %, flow direction α₃ up to ±8 (the direction measurement is the weak channel — velocities inherit it; pressures do not). |
| Kovář et al. validated the loss-set lineage we implement on Eckardt O and A | Kovář et al. 2021 §6–7 | **CONFIRMED** — 4608 loss-set combinations scored against Eckardt's measured maps at 14 000 rpm, N = 6 mass-flow points per rotor, ṁ ∈ [4.3, 6.09] (O) / [3.78, 6.75] (A) kg/s. Kovář et al. quote Eckardt's map-measurement errors as "guaranteed to be less than 1 %". Maps: **Figs. 9 (O) and 10 (A)** at 14 000 rpm (η left, PR right); Figs. 11–12 all speeds. |
| CC3 shares the HECC rig | `data/cc3/design_point.yaml` vs `data/hecc/design_point.csv` | **CONFIRMED** — same NASA GRC CE-18 cell, same design speed **21 789 rpm**, same exit corrected flow **1.36 kg/s** (shared downstream hardware). CC3 **cannot arbitrate H3.** |

One caveat the verification sharpened: **Kovář et al.'s Table 1 has no throat area** and no inlet
stagnation conditions (Eckardt's station 0 is ambient atmosphere; TM-75232 works in
corrected-to-standard-atmosphere quantities — nomenclature subscript "N = standard atmosphere
condition", "corrected mass flow from Venturi tube measurements"). Both are extraction/derivation
items and are costed honestly in §2.

---

## 1. The 2×2 — loading × Mach, with the rig as the third axis

Compressibility proxy: U₂ and design PR. Loading: measured ψ where a measurement exists,
Wiesner-derived estimate where it does not (flagged — ψ has **no stated uncertainty on any
machine**, `13-literature-review.md` §2.6, so it is a *placement* variable here, never a gate).

|  | **low Mach** (U₂ ≈ 293 m/s, PR ≈ 2) | **high Mach** (U₂ ≈ 492 m/s, PR 4–4.7) |
|---|---|---|
| **high loading** | **Eckardt O** — β₂b = 0° (radial), ψ ≈ σ_Wiesner = 0.877 (ESTIMATE, not measured) | **HECC** — ψ = 0.81 (measured, no stated uncertainty), PR 4.6847 |
| **conventional loading** | **Eckardt A** — β₂b = 30°, ψ ≈ 0.72–0.78 (Wiesner σ = 0.886 minus backsweep term at φ₂ ≈ 0.25–0.30; ESTIMATE) | **CC3** — ψ = 0.60 (Medic Table 1), PR 4.0 |

Off the grid: **SRV2** (U₂ = 586 m/s, PR 6.2, transonic inducer) — a third Mach column we
cannot yet read (§1.2). **RadiVer** — license-gated, cannot be done.

Rig axis: **HECC and CC3 share the NASA GRC CE-18 cell and rig hardware. Eckardt O and A share
the DLR Cologne rig** (with each other, but not with GRC). Two rig families, not four rigs.

### 1.1 What each machine can and cannot test

| machine | CAN test | CANNOT test — and why |
|---|---|---|
| **Eckardt O** | H1 at high loading / low Mach, on frozen coefficients, against a **stated** instrument band, **diffuser-free** (p_t3 at R/R₂ = 1.017 bypasses every weak HECC station and every diffuser model). H3: it is the independent rig. | The high-Mach regime — subsonic throughout, so a compressibility-dependent defect (including a Mach-scaled jet-wake loss) can hide from it. |
| **Eckardt A** | The backsweep/loading axis at fixed rig, fixed Mach, fixed reconstruction method (O vs A differ *only* in blade shape — the cleanest single-variable pair we hold). The σ(φ₂) trend test (E5). | H3 independently of O (same DLR rig). Impeller-exit pressure — A's exit survey is unobtainable (§7); A is gated on the Kovář et al.-digitized stage map only, a weaker band. |
| **CC3** | The loading axis at high Mach: conventional ψ = 0.60 on the same rig family as HECC. H2-by-contrast: CC3's geometry sourcing is independent of HECC's Appendix C pipeline. | **H3. Same NASA GRC CE-18 test cell, shared rig hardware, as HECC — a rig-family bias affects both identically, so CC3 agreeing/disagreeing with HECC says nothing about the rig.** Also: **NO stated measurement uncertainty exists for CC3** — it can give direction and shape, never a quantitative verdict. |
| **HECC** | Nothing new. It is the falsifying observation. Its baseline is frozen; it is never re-run with changed coefficients. | — |
| **SRV2** | (reserved) the extreme-Mach column, *after* a shock/choke path exists and is validated elsewhere. | Everything, today: PR 6.2 with a transonic inducer and **no validated shock-loss path** means a miss is uninterpretable — missing shock model vs the residual under test. **It would confound, not discriminate.** Plus: no inlet P₀/T₀ and no absolute η in any held source (§7). |

### 1.2 SRV2 — stress case, not arbiter (the honest assessment)

SRV2 is tempting: the best open geometry table of the batch (GT2011-46505 Table 1 hands over
the inducer tip blade angle **directly** — 26.5° — the only case with no station-choice knob),
a genuinely independent DLR rig, 32 digitized speedline points already in
`data/srv2/speedline_digitized.csv`. It is still excluded from the decision campaign, for three
independent reasons, any one of which is sufficient:

1. **Confound.** M_rel > 1 at the inducer tip. Our loss set has no validated shock path; Kovář et al.
   explicitly *excluded* shock loss by restricting to Eckardt's subsonic machines. An SRV2 miss
   could be the missing shock model rather than the HECC residual — zero discriminating power.
2. **No boundary conditions.** Inlet P₀/T₀ appear nowhere in GT2011-46505; the DLR primaries
   (Krain & Hofmann 1998, Eisenlohr et al. 2002) are paywalled. Running it means inventing the
   inlet state.
3. **No error bar and no absolute η.** Raster-digitized plots (±3–5 %), relative efficiency
   deltas only.

**Reserved role:** once (and only if) the subsonic campaign lands in a branch where a
compressibility-dependent defect is the survivor, SRV2 becomes the qualitative stress case —
does the miss *grow* along the Mach axis (Eckardt → HECC/CC3 → SRV2)? Direction only, never a
gate.

---

## 2. Machine dossiers and ranked sequence

Ranking rule (inherited from `14`, unchanged): **uncertainty availability first.** A machine
with a beautiful map and no error bar is a weaker arbiter than one with a modest map and a real
uncertainty.

| rank | machine | primary quantity | stated uncertainty | cost | why this rank |
|---|---|---|---|---|---|
| **1** | **Eckardt O** | impeller-exit p_t3/p_t0 at R/R₂ = 1.017, 14 000 rpm line | **±0.5–1.5 %** (TM-75232 Table 5.1 — the ONLY stated error bar on the exact quantity in question, diffuser-free, independent rig) | **1.5–2.5 days** | can falsify alone |
| 2 | Eckardt A | stage (vaneless) PR at 14 000 rpm, Kovář et al. Fig. 10 + σ(φ₂) trend | none primary; composed digitization band ≈ ±4 % (§5) | +0.5–1 day | near-free marginal cost; completes the loading axis at low Mach |
| 3 | CC3 (vaneless config) | speedline PR/η *shape*, Kulkarni Fig. 8 (already digitized, 30 pts) | **NONE STATED** — direction/shape only | ~1 day (+1–3 days ONLY IF the sensitivity gate demands CR-204134 OCR) | conditional discriminator; cannot touch H3 |
| — | SRV2 | (reserved) | NONE STATED | out of scope | would confound (§1.2) |
| — | RadiVer | — | — | **cannot be done** | license-gated |

**The smallest step that produces a real result is rank 1 alone: Eckardt O, impeller + vaneless
space, three operating points on the 14 000 rpm line, compared at R/R₂ = 1.017.** No matrix is
needed first. Everything after rank 1 refines *which* branch fired, not *whether* one fired.

### 2.1 Eckardt O and A — geometry source of record

**Kovář et al. 2021, Table 1 ("Algorithm input parameters"), verbatim as verified this session:**

| Parameter | rpm | ṁ kg/s | D₁h mm | D₁ξ mm | D₁s mm | χ₁h ° | χ₁ξ ° | χ₁s ° | κ₁h m⁻¹ | κ₁ξ m⁻¹ | κ₁s m⁻¹ | z |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Type O** | 14 000 | 5.31 | 90 | 208 | 280 | 5.6 | 2.1 | 0 | 0.0071 | 0.0027 | 0 | 20 |
| **Type A** | 14 000 | 4.54 | 120 | 215.4 | 280 | 12.4 | 5 | 0 | 0.0071 | 0.0029 | 0 | 20 |

| Parameter | β̃₁h ° | β̃₁ξ ° | β̃₁s ° | β̃₂ ° | t₁ mm | e mm | D₂ mm | b₂ mm | L_z mm | L_m mm | L̃ mm | D₃ mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Type O** | 31.7 | 55 | 62.6 | **0** | 2.7 | 0.5 | 400 | 26 | 130 | 173.9 | 204.8 | 676 |
| **Type A** | 39.3 | 56 | 62.6 | **30** | 3.4 | 0.5 | 400 | 26 | 130 | 169.3 | 204.8 | 676 |

Both rotors: z = 20, **no splitters** — which matters twice: (a) Wiesner is *inside* its fitted
population here (unlike HECC), and (b) the Galvas splitter bracket (E4's K_BL question) never
fires. Vaneless diffuser to r₃ = 338 mm (D₃ = 676 mm, Kovář et al. body text and Table 1 agree).
**Kovář et al. hard-wire K_BL = 0.75 because neither validation machine has splitters** — on Eckardt
our coefficient set is exercised exactly where its transcription lineage was fitted.

Measured performance:

- **Primary gate (O only):** TM-75232's impeller-exit total pressure at R/R₂ = 1.017 (Table 5.1
  example: p_t3 = 2.25 bar at design ⇒ impeller PR_t ≈ 2.2 on an ambient inlet). Instrument
  band **±0.5–1.5 % stated**. The measurement plane is 1.7 % of radius behind the TE —
  modelled as impeller + `VanelessSpace(r3 = 1.017·R2)`, no diffuser model in the loop.
- **Secondary (O and A):** stage-to-r₃ maps, Kovář et al. Figs. 9–10 (14 000 rpm, η and PR), Figs.
  11–12 (all speeds) — digitizable (MDPI PDFs are vector; method per
  `data/DIGITIZED_README.md`, `method` column mandatory). This is a **secondary digitization**
  (Eckardt's plot → Kovář et al.'s re-plot → our extraction); its composed uncertainty is quantified
  in §5 and reported wherever the numbers appear.

What must be **extracted or derived** (vs tabulated), each with its honest cost:

| item | status | cost / risk |
|---|---|---|
| meridional interior contour (hub + shroud curves) | **RECONSTRUCTED** from Table 1 dimensions + the arc radii dimensioned in Kovář et al. Fig. 4's sketch (inducer/hub arcs are legible; the OCR shows R85/R141/R160/R200-class arcs) | ~½ day. **Carries the mandatory sensitivity gate (§3.3).** If the gate fails, Eckardt O reports "reconstruction inadequate", not a number. |
| inlet stagnation state | ambient atmosphere at station 0; TM-75232 reports corrected-to-standard-atmosphere quantities (subscript N; "corrected mass flow from Venturi") | ~2 h to verify the correction convention in TM-75232 §5 and pin P₀/T₀ = standard atmosphere **with the section cite**. Until pinned: UNVERIFIED. |
| throat area A_th | **NOT in Kovář et al. Table 1.** Derivable from the reconstructed blade (β̃₁ at 3 spans, t₁, z) | ~½ day, and it is a knob: the entrance-diffusion (E2) and choke terms key off it. Perturbed in the sensitivity gate. If A_th cannot be pinned to <±5 %, Δh_edf is reported with that band attached (at Eckardt's subsonic loading it is a small term; the band must prove that, not assume it). |
| blade camber length L̃ | **TABULATED** (204.8 mm) — no `_camberline_length` estimator, no E1-class bug possible | free. Feeds Jansen skin friction directly. |
| speedline points | digitize Kovář et al. Figs. 9–10 | ~½ day, method + per-point `method` column per `data/DIGITIZED_README.md` |

### 2.2 CC3 — dossier

- **Geometry:** `data/cc3/geometry.yaml`, **verified against Kulkarni/Beach/Skoch 2014 Table 1
  by pdftotext (2026-07-11)**. 15 + 15 blades, 50° backsweep, r_TE = 215.5 mm, b₂ = 17 mm,
  U₂ = 492 m/s, 21 789 rpm. r_le_hub = 41 mm (DERIVED, two independent sources agree to
  0.05 mm). **Inducer tip blade angle: DERIVED, 56.6° ± ~2°** (velocity-triangle closure with an
  assumed incidence 0–4° — a knob, and it feeds the incidence loss and inducer M_rel directly).
  The only primary source for the true angle is **McKain & Holbrook CR-204134 — an 82-page
  SCANNED PDF with no text layer.** OCR/manual transcription: 1–3 days with verification,
  undertaken **only if** the sensitivity gate shows the ±2° band moving the primary quantity by
  more than a third of any decision band.
- **Measured data:** `data/cc3/speedline_digitized.csv` — 30 points, vector-extracted from
  Kulkarni Figs. 8/2 (±2–3 % worst-case per `data/DIGITIZED_README.md`). Absolute design-point
  η_tt: **not published** (Kulkarni gives CFD-vs-data deltas only). **Measurement uncertainty:
  NONE STATED in any held source.**
- **Verdict class:** direction and shape only. A CC3 "hit" or "miss" is a qualitative
  discriminator between HECC-specific and rig-family/compressibility explanations — never a
  quantitative gate, and never an H3 test (shared rig).
- **Cost:** ~1 day (flowpath build from geometry.yaml + driver + comparison), given §3's
  infrastructure.

### 2.3 HECC — frozen baseline, no further runs with model changes

`my_scripts/hecc_stage.py` is the driver template for everything below. HECC's role in the
campaign is to sit still: measured ψ 0.81 · PR_tt 4.6847 · η_poly 0.8553; model baseline
**+5.67 % on stage PR** (the exact baseline row and the git hash of `data/coefficients.md` are
pinned in the prereg commit, §6). Any model change that moves the HECC number after the freeze
invalidates the campaign's pre-registration (§6).

---

## 3. Infrastructure — minimal, and where each piece lives

The real blocker is infrastructure, not data: **`MeridionalPath.from_csv`
(`turbodesign/centrifugal/geometry.py`) is the ONLY geometry entry point** and needs
`flowpath_hub.csv` / `flowpath_shroud.csv` (`x_m,r_m` columns). None of CC3/SRV2/Eckardt have
those — they have YAML meanline tables. There is no YAML loader anywhere in
`turbodesign/centrifugal/`.

### 3.1 Decision: a flowpath **builder script**, not a YAML loader

**Build scripts in `my_scripts/` that emit hub/shroud CSVs from the YAML meanline table + arc
reconstruction. No YAML loader in the library.** Four reasons:

1. **The commit-order protocol (§6) requires the geometry commit to be data-only and
   inspectable.** Emitted CSVs are diffable artifacts committed under `data/<machine>/`; a
   loader would defer reconstruction to import time, where nothing lands in history.
2. **`from_csv` stays the single entry point.** Every driver — HECC included — builds geometry
   the same way; no second code path in the library to validate, no new API surface.
3. **Reconstruction assumptions are machine-specific and belong next to their sensitivity
   check** (arc radii read off a 1978 drawing, an LE-position choice, a fillet ignored). Baking
   them into library code makes them silent library behavior — exactly the
   plausible-numbers-no-warning failure class this project exists to kill.
4. **Precedent:** `my_scripts/extract_hecc_*.py` already work this way; HECC's geometry took
   substantial extraction work and none of it lives in the library.

Module boundary, restated as binding: **centrifugal work stays in `turbodesign/centrifugal/`;
`my_scripts/` holds drivers, extractors, and builders; the axial core stays byte-identical to
`main`.** The campaign adds **zero lines** to `turbodesign/` (the model is frozen — that is the
point).

Deliverables:

- `my_scripts/build_eckardt_flowpath.py` → `data/eckardt/flowpath_{hub,shroud}_{O,A}.csv`
  (+ a machine-readable sensitivity report, §3.3)
- `my_scripts/build_cc3_flowpath.py` → `data/cc3/flowpath_{hub,shroud}.csv`
- new geometry-of-record files `data/eckardt/zhang_table1_{O,A}.yaml` (every value cited to
  Kovář et al. Table 1 / Fig. 4 / TM-75232 by table and page; the quarantined `rotor_{O,A}.yaml` are
  left in place with their warning — they are the record of what *not* to use)

### 3.2 The shared comparison harness

`my_scripts/compare_harness.py` — one function, used by every driver, that prints:

```
quantity        | model   | measured | rig 2σ        | error/uncertainty
----------------|---------|----------|---------------|------------------
p_t3/p_t0 @1.017| 2.31    | 2.25     | ±0.034 (1.5%) | 1.8x
eta_tt          | 0.83    | 0.82     | NOT STATED    | --  (not gateable)
```

Rules it enforces mechanically: a quantity with no stated uncertainty prints **`NOT STATED`**
and no ratio (it cannot be passed or failed, only reported); digitized measurements print their
`method` and composed band; every number is printed **raw before any interpretation line**.

### 3.3 The sensitivity gate — mandatory for every reconstructed contour

For a reconstructed (not tabulated) meridional contour, the build script **must** carry a
sensitivity check, and the check is a **gate**, not a footnote:

- Perturb every reconstruction input over its honest legibility/derivation band — arc radii
  ±5 %, LE/eye axial position ± the drawing's line width (≈ ±2 mm at Eckardt's scale), b₂
  ±0.5 mm, derived A_th ±5 %, CC3's derived inducer tip angle ±2°.
- Re-emit the CSVs, re-solve the *driver's primary quantity* for each perturbation
  (one-at-a-time + the worst-case corner).
- **Assert: the primary quantity moves by less than ⅓ of that machine's decision threshold**
  (Eckardt O: < 1 % against the ±3 % decision band, §5).
- **If it does not, the reconstruction is inadequate and the machine's report says exactly
  that** — "the geometry cannot support the conclusion" — instead of a number. That outcome is
  pre-registered as REFUTES-the-experiment (it is E6's stated refutation condition, carried
  over verbatim from `15-experiments-prereg.md`).

The perturbation table is committed with the geometry (same commit — it is data about the
data), so the claim "geometry contributes < 1 %" is in history *before* the first model run.

### 3.4 The frozen-coefficients test

`tests/validation/test_frozen_coefficients.py` (the directory exists and is empty): asserts
every numeric coefficient in `OhLossSet`, `WiesnerSlip`, the diffusion components, and the
`Impeller`/driver constants recorded in `data/coefficients.md` — **byte-for-byte** against that
ledger. Any drift fails CI until the ledger documents the change — and any documented change
after the prereg commit **invalidates the pre-registration** (§6).

---

## 4. Pre-registered branch maps — committed before any driver exists

### 4.1 Machine-level: Eckardt O (carried over from E6, unchanged)

ε = model p_t3/p_t0 ÷ measured − 1, at matched corrected flow ±1 %, three points on the
14 000 rpm line. Decision threshold **±3 %** (instrument ±1.5 % worst case ⊕ digitization ⊕
contour allowance ≤ 1 %, §3.3). HECC's impeller-level residual — **hypothesis-grade**, resting
on stations 2.2/2.4 (`13-literature-review.md` §0.2) — is +4.3–5.1 %: resolvable with margin.

| branch | outcome | conclusion | refuted by |
|---|---|---|---|
| **A** | ε ≥ +3 % (same sign/magnitude as HECC) | **Our impeller physics is wrong (H1).** HECC's rig (H3) and our HECC geometry (H2) are exonerated as *sole* causes. The unsteady jet-wake candidate survives — notably, Eckardt O is the machine on which jet-wake flow was characterized (TM-75232's entire subject), so a steady-correlation deficit *should* show here if it is loading-driven. | any \|ε\| < 3 % |
| **B** | \|ε\| ≤ 1.5 % (inside Eckardt's own band) | Model correct where the correlations were fitted. **Caution, pre-registered: this is the *expected* outcome by construction** — Kovář et al. *selected* this loss-set lineage because it fit Eckardt O/A. A hit here is weak confirmation; it does NOT prove the physics generalizes. Remaining: HECC out-of-range (which axis? → §4.3) vs H2 vs H3. → run ranks 2–3. | — |
| **C** | ε ≤ −3 % (opposite direction) | **The loss set is machine-dependent ⇒ falsifies the one-coefficient-set doctrine itself.** Headline, never buried (§4.4). | — |
| — | 1.5 % < \|ε\| < 3 % | **Underpowered.** Escalate to Eckardt A + the Fig. 9 speedline *slope* before concluding anything. | — |
| — | sensitivity gate fails (§3.3) | "Reconstruction inadequate" is the reported result. No ε is quoted. | — |

### 4.2 Machine-level: Eckardt A and CC3

**Eckardt A** (composed band ±4 %, §5 — so only large effects speak):

- ε_A within ±4 % while O sits in branch A ⇒ the defect is **loading-dependent at fixed Mach
  and fixed rig** — ψ re-enters as the discriminating variable (partially restoring the old
  narrative, now with evidence).
- ε_A and ε_O both high ⇒ loading-independent at low Mach ⇒ points at a core steady-model
  defect (H1, not regime-limited).
- Additionally, pre-registered from E5: across the 14 000 rpm line, measured σ **rises** with
  φ₂ on the S-shaped/backswept family. The Qiu-proxy trend test runs here at zero marginal
  cost. REFUTED IF dσ/dφ₂ ≤ 0 with the real dβ/dm.

**CC3** (shape only — NO stated uncertainty exists):

- CC3 tracks the measured speedline shape while HECC misses ⇒ **HECC-specific** (H2 or H3;
  those two remain confounded — CC3 cannot separate them, shared rig). The HECC spanwise
  backsweep ambiguity becomes prime suspect — **to be bounded, not tuned.**
- CC3 misses in HECC's direction ⇒ **GRC-rig-family bias OR a compressibility-dependent defect**
  that Eckardt's subsonic regime cannot excite; the O/A verdicts say which is still standing
  (§4.3).

### 4.3 Campaign-level: the sign-pattern table (the factorial payoff)

"miss" = outside that machine's decision band, same sign as HECC's +; "hit" = inside.
Machines ordered (O, A | HECC, CC3) = (low-Mach pair | high-Mach pair).

| pattern | O | A | HECC | CC3 | reading |
|---|---|---|---|---|---|
| P1 | miss | miss | miss | miss | **H1, global:** a loss mechanism missing everywhere. Doctrine intact; the *set* is incomplete. Candidate ranking: jet-wake/mixing family first (present on every machine, largest where loading is highest). |
| P2 | hit | hit | miss | miss | **The out-of-range variable is Mach/compressibility, not ψ** — the correction to the standing narrative this campaign was built to test. (GRC-family rig bias remains the alternative; it cannot be separated from compressibility inside this pattern — said plainly. SRV2's reserved stress-case role, §1.2, is the only lead left.) |
| P3 | hit | hit | miss | hit | **HECC-specific: H2 vs H3.** Geometry re-derivation (backsweep bounding) before any rig claim. |
| P4 | miss | hit | miss | hit | **Loading (ψ) is the variable after all** — high-ψ machines miss on both rigs, both Mach regimes. The original narrative, resurrected with evidence. |
| P5 | **misses in a different direction than HECC** (any machine) | | | | **Falsifies the one-coefficient-set doctrine itself** — no single frozen set describes these machines. **This is the most consequential possible result and is reported as the headline, not buried** (§4.4). |
| P6 | hit | hit | hit | hit | Impossible without a coefficient change — HECC is *already* falsified at +5.67 %/32×. If this appears, an offsetting error has been introduced and the burden is on us to find it (`15-experiments-prereg.md`, closing warning). |

### 4.4 The outcome nobody expects — pre-registered as the headline

If the model misses different machines in **different directions** (P5), the finding is not
"machine X disagrees" — it is that **a single frozen coefficient set cannot describe centrifugal
compressors across this range, i.e. the one-coefficient-set doctrine itself is falsified for
this loss-model family.** That result invalidates the campaign's own acceptance framework
(§5), which presumes a correct model misses consistently. It is reported first, as the
headline of whatever document carries the results, with the per-machine signs in the first
table — and explicitly NOT "fixed" by introducing machine-class-dependent coefficients, which
would be tuning by another name. What it licenses is a *hypothesis* about which physical
regime variable the coefficients secretly depend on — to be tested on a machine not used to
form it.

---

## 5. Acceptance criteria — traced to each rig's resolving power, not to judgement

Context that keeps the bands honest: **NASA's own design CFD missed HECC's measured efficiency
by 2.7 points.** A meanline model claiming ±1 % on efficiency would be claiming to beat NASA's
CFD — which should provoke suspicion, not confidence. And **ψ has NO stated uncertainty on any
candidate machine** (HECC, CC3, Eckardt, SRV2 — confirmed absent across all held sources), so
ψ is not a primary validation target anywhere; it is printed as a secondary consistency line
only.

| machine / quantity | rig uncertainty (2σ unless noted) | band used | justification |
|---|---|---|---|
| HECC stage PR_tt | **±0.16 %** ([BR] Table 5; `data/hecc/UNCERTAINTY.md`) | report raw; "consistent" ≤ ±2 % | rig floor 0.16 %, but model-form error dominates (CFD-misses-by-2.7-points argument above) |
| HECC η_tt | ±1.1 pts | ±2 pts | rig floor ⊕ model allowance |
| HECC ψ, η_poly | **NOT STATED** | **not a gate** | untraceable; secondary print only |
| **Eckardt O p_t3/p_t0 @ R/R₂ = 1.017** | **±0.5–1.5 %** (TM-75232 Table 5.1, verified §0) | **±1.5 % consistent; ±3 % decision** | instrument 1.5 % worst case ⊕ our reading of Eckardt's plotted/tabulated values ⊕ contour allowance ≤ 1 % (enforced by §3.3 gate) |
| Eckardt ṁ (matching) | ±1 % (Venturi, §5.6) | match corrected flow within ±1 % | stated |
| Eckardt N | ±0.03 % | exact | stated; negligible |
| Eckardt O/A stage map (Kovář et al. Figs. 9–10) | composed: Eckardt map "< 1 %" (Kovář et al.'s statement) ⊕ Kovář et al. re-plot fidelity **UNVERIFIED** ⊕ our vector digitization ±2–3 % | **±4 % decision; secondary to the p_t3 gate** | a secondary digitization cannot outrank a stated instrument band; the added uncertainty is quantified and printed wherever these numbers appear |
| Eckardt T_t3, c₃, α₃ | ±0.5–1.5 % / ±3.5 % / up to ±8 (Table 5.1) | consistency prints only | the direction channel is the weak one; velocities inherit it — never gate on c₃ or α₃ |
| CC3 (all quantities) | **NOT STATED** | **direction/shape only — never a quantitative gate** | no error bar exists to gate against |
| SRV2 (all quantities) | **NOT STATED** | reserved stress case (§1.2) | no error bar, no inlet state, no shock path |

---

## 6. The anti-tuning protocol — mechanical, enforced by commit order

A second machine is exactly the kind of thing that becomes a retuning opportunity. Enforcement
is commit order, not good intentions — the numbers land in history before the interpretations
do:

1. **Commit 1 — the freeze (before any campaign file exists).**
   `tests/validation/test_frozen_coefficients.py` (§3.4) + `docs/centrifugal/19-campaign-prereg.md`
   containing: this document's branch maps (§4) verbatim, the exact command line per driver,
   the HECC baseline row (**+5.67 %** stage PR) pasted verbatim, and the **git hash of
   `data/coefficients.md`**. Predictions are thereby committed before any new machine's driver
   is written.
2. **Commit 2 — geometry, data only.** `zhang_table1_{O,A}.yaml`, the build script, the emitted
   flowpath CSVs, and the sensitivity-gate report (§3.3). **No model contact** — nothing in
   this commit imports the solver except the sensitivity harness, whose output is committed
   with it.
3. **Commit 3 — the driver.** `my_scripts/eckardt_impeller.py` (patterned on
   `my_scripts/hecc_stage.py`), plus the shared `compare_harness.py`. Still no results.
4. **Commit 4 — the result, verbatim.** First-run output pasted unedited into
   `docs/centrifugal/20-eckardt-result.md`, **in the same commit as any interpretation.** The
   same rule for every subsequent machine (CC3 → its own numbered result doc, same-commit
   interpretation).

Hard rules:

- **Any coefficient change after Commit 1 fails CI** (the frozen test) until
  `data/coefficients.md` documents it — **and it invalidates the pre-registration.** The prereg
  doc must then be amended to say, in its header, that it was invalidated, by which commit, and
  why; the campaign restarts from Commit 1 with a new freeze. There is no "small" coefficient
  change during a campaign.
- **HECC is never re-run with changed coefficients** as part of this campaign.
- The `validation-auditor` agent reviews Commits 2–4 for each machine (its charter: enforce
  one-coefficient-set, flag sudden agreement).
- Per `15-experiments-prereg.md`'s standing warning: results that *improve* agreement
  unexpectedly get the same scrutiny as misses — an offsetting-error pair is the historical
  failure mode of this model family.

---

## 7. What cannot be done with the data in hand — stated plainly

| limitation | consequence |
|---|---|
| **Eckardt's 1976/1980 ASME primaries are paywalled.** | The stage map with primary provenance is unobtainable. The map comes via Kovář et al.'s CC-BY figures — a **secondary digitization** whose added uncertainty is quantified (§5: ±4 % composed, Kovář et al.'s re-plot fidelity UNVERIFIED) and printed wherever used. The *primary* gate therefore rests on TM-75232's impeller-exit p_t3, which we hold. |
| **Eckardt A's impeller-exit survey is unobtainable.** | TM-75232's Table 5.1 plane exists for O only. A is gated on the ±4 % digitized stage map — it can only ever be a coarse discriminator. |
| **CR-204134 (CC3 coordinates) is an 82-page scan with no text layer.** | CC3's inducer tip blade angle stays DERIVED (56.6° ± ~2°, incidence-assumption knob) unless a 1–3 day OCR/manual transcription is paid — undertaken only if the §3.3 gate demands it. |
| **RadiVer is license-gated.** | Cannot be done. Not planned. |
| **SRV2 has no inlet P₀/T₀ and no absolute η in any held source; DLR primaries paywalled; transonic inducer with no validated shock path.** | Excluded from the decision campaign (§1.2). Reserved qualitative stress case only. |
| **ψ has no stated measurement uncertainty on any machine.** | ψ is never a primary gate anywhere in this campaign. Secondary print only. |
| **η_poly: uncertainty stated nowhere** (HECC included). | Same treatment as ψ. |
| **CC3 and HECC share one rig; Eckardt O and A share another.** | H3 (rig bias) is only ever tested *between* rig families, never within one. If the campaign ends with the two families disagreeing and everything else consistent, "which rig is biased" is **undecidable with the data in hand** — a third rig family (RadiVer being license-gated) would be required, and that is reported as the open end, not resolved by preference. |
| **HECC Data Archive URL returns 403.** | The Harrison/Lou work-input-based slip data (the one empirical lead pointing our way, `13-literature-review.md` §1.3) remains an outstanding acquisition. |
| **`data/eckardt/rotor_{O,A}.yaml` are unusable and stay quarantined.** | The campaign builds new geometry-of-record files from Kovář et al. Table 1 (§3.1); the quarantined files are kept as the documented warning, never read by any driver. |
| **Eckardt test-day ambient conditions are not tabulated in Kovář et al..** | The corrected-to-standard-atmosphere convention must be pinned from TM-75232 (§2.1) before the driver runs; until then the inlet state is UNVERIFIED and the driver does not run. |

---

## 8. Sequencing — smallest decisive step first

| # | step | cost | produces |
|---|---|---|---|
| 0 | **Commit 1: freeze** — frozen-coefficients test + `19-campaign-prereg.md` (branch maps, command lines, coefficients-ledger hash, HECC baseline verbatim) | ½ day | the campaign becomes falsifiable |
| 1 | Eckardt geometry-of-record YAMLs + flowpath builder + **sensitivity gate** (Commit 2) | 1 day | either committed CSVs with a passing gate, or "reconstruction inadequate" — itself a reportable result |
| 2 | `compare_harness.py` + Eckardt O driver (Commit 3); digitize Kovář et al. Fig. 9 | ½–1 day | — |
| 3 | **Run Eckardt O, 3 points, 14 000 rpm; report whichever branch fires** (Commit 4) | ½ day | **the campaign's first real result — this alone can falsify** |
| 4 | Eckardt A (Fig. 10 digitization + driver reuse) + σ(φ₂) trend test | +½–1 day | loading axis at low Mach |
| 5 | CC3 flowpath build + driver (its speedline is already digitized) | ~1 day | loading axis at high Mach; shape only |
| 6 | Campaign sign-pattern verdict (§4.3) — one document, headline rule §4.4 | ½ day | the H1/H2/H3 separation, or the doctrine falsification |
| — | *explicitly not planned:* SRV2 run, RadiVer, CR-204134 OCR (unless gate-forced), any HECC re-run with changed coefficients | — | — |

Worst-case total: ~5–6 working days. The first decision-grade number arrives at step 3, after
~2–3 days — everything later refines *which* branch fired, not *whether* one did.
