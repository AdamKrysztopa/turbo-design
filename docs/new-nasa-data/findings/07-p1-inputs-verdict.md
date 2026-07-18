# P1 · INPUTS — VERDICT: the block is one line long, and it makes us look worse

**Date:** 2026-07-17. **Status: CLOSED.** Gates **G3 CLOSED**, **G5 CLOSED**.
**Method:** five independent subagents, parallel, each told which prior findings were single-source.
Full working: `appendix-p1-*.md`.
**No model was run against the archive. Nothing was implemented.** Source, coordinate and code
forensics only — the block is decided here, in writing, **before** anything runs.

---

## 1. The block — four proposed, one adopted

`02-what-it-cannot-do.md` §2.1 required the input upgrades be adopted or rejected **as a block, on
physics, before the block runs**, because all four were ~2 pp and all four pushed **down** — toward the
zero crossing that would kill the sign split.

**Measured, that premise was false. Three of the four are not effects at all.**

| # | proposed input | verdict | evidence |
|---|---|---|---|
| 1 | test-day BCs (rig at 10.3–10.9 psia vs our standard day) | ❌ **NON-ISSUE** | corrected normalisation already absorbs P₀. `docs/centrifugal/08-reynolds-and-test-condition.md` §2.3 proved impeller PR invariant **to 6 decimals**; the archive **confirms** doc 08. The "CC3 right / HECC wrong" framing is **false** — CC3 de-corrects to physical 85 360 Pa (`cc3_stage.py:272-276`), HECC solves the corrected pair at reference. **Equivalent parameterisations.** |
| 2 | backsweep 30° vs 36° | ❌ **NON-ISSUE** | **"30°" is a nominal design-family LABEL, not a measurement** — Read-Me prints `Backsweep 30 30 deg` with no span and no convention; Fig 18's caption says "final 30° backsweep impeller". It is ≈ the **hub** value. Our **−36.0°** is the span-average of that same figure's measured band (31.3/32.9/35.2/38.2/42.5° across span). Independent DI-hot coordinate extraction **brackets** it (32.9° near-TE, biased low by doc 11's rounded-TE artefact; 38.7° fillet-clear) and **excludes 30° as a span-mean.** `docs/centrifugal/11-blade-angle-discrepancy.md` **confirmed.** |
| 3 | splitter LE metal angle | ⚠️ **REAL, MEASURED — AND UNUSABLE.** See §3. | at the splitter's own RMS streamline: **DI 25.03°, AM 15.31°, AM−DI = −9.72°.** AM is *less wrapped* ⇒ ~+9.7° more positive splitter incidence — **NASA's Part 2 §5.5 mechanism, confirmed from coordinates.** Pipeline verified commensurable with `inducer_blade_angle_deg = 45.46` (reproduces it as 45.45). |
| 4 | **clearance: mean vs circumferential max** | ✅ **ADOPT — 10.5 mil, not 12** | §2 |

### 1.1 ⭐ THE ADOPTED BLOCK, IN FULL

> **Feed `ImpellerClearanceJansen` and `ImpellerLeakageAungier` the CIRCUMFERENTIAL MEAN gap
> (10.5 mil at the vaned "12 mil" condition), not the maximum.**
>
> Plus one wiring defect, unrelated to the archive: **`state.py:75`'s Sutherland `viscosity(T)` has
> no callers** — doc 08's patch P2 was never wired, so disc friction evaluates **μ(288 K) at a ~400 K
> station** (`losses.py:1529`, `coefficients.py:183`).

**That is the whole block.** Every other proposed input measured out to nothing or to something the
method cannot carry.

## 2. G3 — CLOSED. The 3.000 mil was never a mystery.

**Read-Me §6.2.1 p.14 defines it, with a worked example:** `TCEXSET := TCEX1 + 0.003 in`, **by
arithmetic**. The dictionary clinches it — `TCEX1` is `CAT=AERO` (the instrument: a **single** exducer
capacitance probe), `TCEXSET` is `CAT=CALC`. NASA's own words:

> *"if the intended value is 0.012 in., the impeller would be translated axially until `TCEX1` was
> equal to 0.009 in."*

Verified: **3.000000 on 197/197** vaned + vaneless-BMI rows; **0.000000 on 377/377** tduct rows (§7.3.1
— the eccentricity was improved there, so the channels coincide).

> ### 🛑 `01-integrity-findings.md` F4's framing is WRONG and is retracted.
> A vaned "12 mil" line is **not** "really ~9 mil". It is **max 12.0, min 9.0, MEAN 10.5.**
> **The 3 mil IS the eccentricity.** The feared bias does not exist.

### 2.1 Mean vs max — decided on physics, and the argument is stronger than a preference

`ImpellerClearanceJansen` (`losses.py:936`) contains `eps` **exactly once**, in the prefactor `eps/b2`;
the radicand is ε-free. **It is a LINEAR functional.** For a linear functional the average of the
function **is** the function of the average — so the circumferential mean is **the exact integral**,
not a weighting choice, and it **introduces no free parameter**. For a rigid-body eccentricity,
mean = (max+min)/2 = **10.5 mil exactly**. `ImpellerLeakageAungier` is linear in ε too, so one decision
covers both. **Feeding the max overstates clearance loss by 14.3 %.**

> ### ⚠️ FULL DISCLOSURE, PER `02` §2.1
> `docs/centrifugal/09-tip-clearance.md` **already recorded that this change worsens agreement.** We
> cannot claim blindness. **We adopt it anyway**, because the argument above is independent of the
> outcome: a linear functional's exact integral is not a matter of taste.
>
> **And the sign is against us.** Less clearance loss ⇒ **higher** predicted PR ⇒ our **+2.05 %
> over-prediction WIDENS.** **The only legitimate input correction P1 found pushes AGAINST the
> "it was all input error" hypothesis.**

## 3. The splitter LE: measured, and still unusable

**The angle is in hand (−9.72° at RMS). The station to use it cannot be built honestly.**

**(a) The machinery does not exist.** `05` §5.1(ii) claimed it did. Run read-only:

```
station_at_radius(0.0675) -> ValueError: target 0.0675 outside curve range
                             [0.1069377084, 0.3125468476]
```

The shroud's **minimum** radius is 0.10694 m; `splitter_le_r = 0.0675` (`hecc_stage.py:54`) is a **hub**
radius — **no constant-radius cut exists there.** `station_at_x` is not a substitute: the splitter LE
sits at **φ = 31.35°, mid-bend**, between both constructors' limits (eye φ = −0.85°, TE φ = 86.48°), and
an x = const disc **overstates the flow-normal area by 14.6 %** — straight into Cm → W → Δh ∝ W².
**`Station.area` keeps rule 4's promise; the constructors do not.** A third primitive (`station_at_m`)
is required first.

**(b) 🛑 It needs a 65× knob that no test can see.** The station requires `t_s`, the splitter LE
tangential thickness. **This project already met its twin** (`my_scripts/hecc_stage.py:76-97`, verbatim):

> *"is not a measurement — it is a CHOICE OF STATION… it moves the incidence loss **65×**
> (260 → 4 J/kg) while moving psi by 0.001 and eta by 0.0006. **NO TEST CAN SEE IT.**"*

At the main LE it was pinned to the inducer throat. **At the splitter LE there is no independently
located throat to pin it to.** A 65× lever, invisible to every test, introduced to explain a residual,
**will explain that residual whichever way the truth lies.**

**(c) The angle would not move with flow.** Under the model's own perfect-guidance branch
(`solver.py:390-391`), β_flow,s ≡ β_b,main(r_s) identically ⇒ splitter incidence is a **geometric
constant**. It cannot produce rollover — **and rollover is what a speedline tests.** Making it move
needs a mid-passage deviation model **rule 7 forbids**.

**(d) No loss distribution exists.** Every model in `losses.py` returns one lumped Δh.

**(e) The two-station assumption is not where `05` said.** Not `StationSeries` — **`ImpellerLossState`**,
a hard two-station struct read by **14** models and built at **two** sites whose own comments call
missing one *"the exact bug class this project keeps finding."*

**RECOMMENDATION: DO NOT BUILD IT.** Report the geometric delta (−9.72°, measured) and the method's
ceiling **as the result**. Alternatives (b) area-weighted angle and (c) blockage-only are rejected on
stronger grounds than `05` gave: (b) reintroduces the `Z_le` defect (`losses.py:141`); (c)
double-counts TE metal blockage **and carries no angle**, so it cannot test an incidence hypothesis —
**only absorb the residual.**

**Precedent, honestly:** no paper containing a meanline splitter-incidence term has been opened, and
none is cited. In this repo, `otac.py:228-235,460-473` folds `splitter_le` into an effective blade
count; **nowhere a splitter station.**

## 4. The ceiling — measured, and it discharges `05` §5.1

**`05` said "do not assert the partition before measuring it." It is measured.**

The unlock is **Part 1 Table 3 p.6** — the AM CFD **absolutes** (TPR 4.631, TTR 1.648, η 84.09 %), which
Part 2's deltas need to close the algebra. **γ = 1.3962**, pinned by inverting NASA's own Eq. (2)
against their published triple (not assumed; reproduces their triple to 4 s.f.). **ΔTPR = 0.1336**, not
"approximately 0.1" — three component/share pairs agree to 4 s.f. **ΔTTR = +0.0071**, cross-checked
against a Fig 3.B digitisation (≈0.007).

On the genuine **0.1091** (TE-radius artefact removed — `05` §3's number, reproduced independently):

| | ΔTPR | share | reachable? |
|---|---|---|---|
| **WORK** | 0.0396 | **≈36 %** | 🛑 **NO — structurally** |
| **LOSS** | 0.0695 | ≈64 % | ✅ in principle |

**Both `05` readings were too strong. The station is neither futile nor sufficient.**

**And 64 % is an upper bound, not a target.** Part 2 §5 p.8 defines its metric on **total pressure rise
only** — **per-component work is NOT PUBLISHED.** The 64 % is the *whole stage's* loss delta; a
splitter-LE station reaches only the *splitter's* share. **Hard ceiling ≤ 0.0614 = 1.35 % of stage PR,
and truly lower.**

⚠️ **Weak link:** Δη is published to **1 s.f.** The work share spans **68 % → 5 %** as Δη spans
0.5 % → 1.5 %. The central 36/64 rests on the Fig 3.B digitisation for its **precision** — though not
for its **sign**.

### 4.1 NASA's mechanism, in NASA's words — and why no meanline can carry it

**We inferred slip-mediation. NASA never says "slip."** Part 1 §7 p.11, verbatim:

> *"acceleration of the flow around the splitter blade leading edge caused a **localized reduction in
> work input on the main blade**."*

**That is chordwise loading redistribution.** A meanline method has **no dimension in which to
represent it** — not merely no correlation for it. This is sharper than `05` §5.1's framing and it is
the honest statement of the limit.

Corroborated from our own solver: `w = U2·Vt2` (`solver.py:523,584`);
`work_actual = work_euler + parasitic_total` (`solver.py:715`); *"internal loss adds no work term,
ever"* — **guarded by test** (`solver.py:419-423`). `Vt2 = σ·U₂ + Cm₂·tan β₂b`. **σ is refuted (R12);
β₂b is unchanged (−0.35°, inside the model's own ±1.5°).** Every channel is closed.

## 5. ⭐ THE RESULT P1 DID NOT GO LOOKING FOR: the clearance slope is bias-immune

**HECC's anchor is contaminated by the geometry question (`05` §6) and we cannot decontaminate it.
The SLOPE is not.**

A slope test **cancels bias**. Our absolute PR may be wrong because we model design-intent geometry —
but `d(TPR30)/d(clearance)`, on **one machine, one rig, one instrument**, does not care.

| | measured | model | |
|---|---|---|---|
| d(TPR30), 12→30 mil, 100 % Nc | **−3.20 % ± 0.13 %** (−0.179 %/mil, **R² = 0.997**) | **−1.77 %** | **1.81× gain shortfall** |
| d(TTR70) (work) | **−1.20 % ± 0.26 %** (~9× its SD) — work **FALLS** | **wrong sign** | see below |

**The functional form is already right — this is a pure gain error.** And the work sign is worse than
a gain error: **the model has no mechanism at all.** Slip has **no clearance dependence** (the
`eps_lim` tokens in `slip.py` are Wiesner's limiting **radius ratio**, not a gap), and the only
ε-driven work term is **parasitic — which ADDS work.** **The rig shows work falling as clearance opens;
the model can only make it rise.**

### 5.1 What the slope CANNOT do — stated before anyone uses it

- **It cannot separate internal from parasitic.** With **no torque channel**, the two are **perfectly
  collinear in ε**. The sweep tests **the sum**. **No sweep breaks a collinearity.** It must never be
  written up as validating either mechanism alone. *(This retracts `appendix-physics.md`'s
  "localises to `ImpellerClearanceJansen`".)*
- **It is vaneless-only.** No vaned clearance sweep exists, so nothing transfers to the vaned anchor
  by construction.
- **⚠️ The two "12 mil" labels are different conventions:** vaned-12mil is **mean 10.5**; tduct-12mil is
  **mean ≈12.0**. **14 % apart in real gap, identical labels.** Any cross-configuration clearance
  comparison must reconcile this first.

## 6. What P1 does to the paper

**HECC's anchor stays SUSPENDED.** P1 cannot excise NASA's ≈2.3 % geometry effect: the splitter part is
real and measured, and the vehicle to model it costs a 65× invisible knob. **We can bound it. We cannot
exclude it.** `05` §6 stands.

**But the falsification is not denominated in the anchor any more.**

> ### The claim moves from **"our PR is 12.9× the band"** — which the geometry question reaches —
> ### to **"our clearance sensitivity is 1.81× short and our work moves the wrong way"** — which it
> ### cannot reach.
>
> **Within-machine. One rig. One instrument. R² = 0.997. No geometry adjudication. No confound.
> No coefficient in its published range fixes a missing mechanism.**

**Two structural gaps are now on the table, and neither is a coefficient:**

1. **Chordwise loading redistribution** (splitter) — a meanline method **has no dimension for it**.
   NASA's words, our solver's guard, same conclusion.
2. **Clearance→work coupling** — the rig has it, the model **has no term for it**, and its only
   ε-work term has the **opposite sign**.

**This is the paper `04-paper-outline.md` §5 said was worth writing whichever way it came out.** It
came out differently from the first paper's claim, and **better**: not "a residual we cannot explain",
but **two named mechanisms the method structurally cannot represent, one confirmed against NASA's own
CFD and one against a measured slope at R² = 0.997.**

## 7. Retractions — three of mine, in one session

Recorded because deleting them would hide the failure mode.

| claim | source | status |
|---|---|---|
| "1D at 3D-RANS parity" (+1.90 % ≈ +2.05 %) | sources review | **REFUTED** — geometry-mismatched; NASA's +1.90 % is AM-**cold**; on DI they miss by ≈+4.9 % (`05` §5.0) |
| `num_blades = 15` while the exit sees 30 | geometry review | **REFUTED** — `Z_le=15`, `Z_exit=30`, `Z_eff=25.4048` already correct (`06` §7) |
| standard-day BCs; "CC3 right, HECC wrong" | sources review | **REFUTED** — equivalent parameterisations; corrected flow absorbs P₀ (§1) |
| "the machinery exists (`station_at_radius`)" | **this doc's author** | **REFUTED** — `ValueError`; wrong curve entirely (§3a) |
| F4: a vaned "12 mil" line is "really ~9 mil" | inventory review | **REFUTED** — max 12.0 / min 9.0 / **mean 10.5**; the 3 mil is the eccentricity (§2) |
| "work is flat across the clearance sweep" | physics review | **REFUTED** — TTR70 falls **−1.20 % ± 0.26 %** (§5) |
| "the slope localises to Jansen" | physics review | **REFUTED** — perfectly collinear in ε; the sweep tests the sum (§5.1) |

> **Every one was specific, plausible, confidently stated, and produced by a single specialist.
> Every one was caught by a second pass on the same question.** This is why `06` §8 routes
> adjudication to independent parallel agents, and why the README marks unconfirmed appendix findings
> provisional. **A single reviewer reading a paper is not evidence.**

## 8. Gate status after P1

| gate | status |
|---|---|
| G0 geometry | 🛑 closed **against us** — ≈2.3 % genuine, unexcludable by our method |
| G1 anchor measured | ✅ closed in our favour |
| G2 archive band | ✅ closed in our favour |
| **G3 clearance / 3.000 mil** | ✅ **CLOSED** — defined in Read-Me §6.2.1; mean is 10.5 |
| G4 `4.6847` untraceable digits | ⬜ **OPEN** — matches neither Table 5's `4.68` nor any CSV row (nearest `4.662645`). Must be sourced or marked `# UNVERIFIED` before P6. |
| **G5 backsweep 30° vs 36°** | ✅ **CLOSED** — −36.0° stands; "30°" is a nominal label ≈ the hub value |
