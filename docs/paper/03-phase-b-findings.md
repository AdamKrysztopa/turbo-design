# Phase B — the deep review, reconciled

> ## 🛑 CANONICAL NUMBERS LIVE IN `docs/paper/CURRENT-NUMBERS.md`
> That file is **GENERATED** by `my_scripts/current_numbers.py` from a full re-solve, and
> `tests/validation/test_current_numbers.py` **fails if it drifts by a single digit**.
> **This document is a DATED LOG.** Every finding below records what was measured **when the audit
> ran** — they are **the historical record, not a status report**, and they are deliberately NOT
> rewritten when the model moves. **Never quote a number from here as current. Cite the generated
> file.** (Enforced by `tests/validation/test_paper_numbers.py`.)

Four audits, dispatched in parallel on models fixed by the PI: **B1 physics** (Fable), **B2 adversarial
refutation** (Fable), **B3 overfitting/doctrine** (Opus), **B4 provenance** (Sonnet). Every finding below
was **re-verified by the PI against the source or the running code** — a subagent's report is evidence,
not a result. Findings that did not survive verification are not listed.

**The headline: the review killed the project's own "surviving result." That is the review working.**

---

## 1. 🛑 THE b1 INVERSION IS A TAUTOLOGY — RETRACTED AS AN INDEPENDENT RESULT

`docs/paper/02-experiment-register.md` §H and `docs/centrifugal/24-the-map.md` present the
required-internal-loss inversion (HECC **+6431**, Eckardt **−4359**, CC3 **+21690** J/kg) as
**"THE SURVIVING RESULT"**, ✅ **SOLID**, which *"independently reproduces the long-standing 6–7 kJ/kg
missing on HECC … without being told to."*

**It is an exact identity of the PR error:**

    gap  ≡  R · T₂,model · ln( PR_model / PR_measured )

**Verified.** Solving the identity for the T₂ that reproduces each published gap gives

| machine | implied T₂ | is that the exit static temperature? |
|---|---|---|
| HECC | **398.2 K** | yes (T₀₂ ≈ 481 K, M₂ ≈ 1.08 ⇒ T₂ ≈ 390 K) |
| Eckardt O | **324.7 K** | yes |
| CC3 | **397.6 K** | yes |

The inversion holds every other ratio at the model's own converged value, so the downstream and
frame-change ratios **cancel identically**. What remains is a Denton entropy relation: the PR error,
re-expressed in J/kg. **Its "opposite signs" were arithmetically guaranteed the moment the PR errors
had opposite signs.** It carries **no information beyond Claim 1.**

**Consequences, binding:**
- The words **"independently reproduces"**, **"SOLID"**, and **"THE SURVIVING RESULT"** are **RETRACTED**.
- **There is ONE result (H_doctrine), not two.** Any draft presenting b1 as corroboration is wrong.
- The 6–7 kJ/kg figure it "reproduces" descends from the **same measured PR through the same model**.
  Reproducing it is reproducing our own arithmetic — the *"agreeing with your own estimate is not
  validation"* rule (R4), which `25-prereg-r2.md` §4 **states explicitly** and which was then violated.
- b1 remains **useful** as a unit conversion into loss-space. It is not evidence.

*Found independently by B2 and B3.*

## 2. 🛑 THE D_eq = 2 "KNIFE-EDGE" IS NOT A DISCONTINUITY — RETRACTED

`24-the-map.md` (line 94) warns that Eckardt (D_eq = 1.997) sits *"0.15 % from a discontinuity"*, that
crossing it makes `W_sep` **"jump"**, and that *"a validation case balanced on a discontinuity is not a
validated case."*

**The branch is C0-continuous.** `W_sep = W₂·D_eq/2` evaluates to **exactly W₂** at D_eq = 2 — the two
branches meet. Only the *slope* changes, which is Aungier's published representation of Lieblein
separation onset (modelled physics, not a coding artefact). Forcing Eckardt onto the stalled branch
outright moves its PR error **−4.57 % → −4.58 %**: **0.01 pp.**

**The knife-edge is real only for the Z-inertness argument** (which side you sit on decides whether Z
appears at all), **not for PR.** This retraction runs *in the project's favour*, which is exactly why it
had to be made.

*Found independently by B1 and B2.*

## 3. 🛑 A FABRICATED AUTHOR ON ~111 CITATIONS — INCLUDING THE BIBLIOGRAPHY

`research/papers/kovar_2021_energies-14-8545_loss-model-set.pdf` **is not by Zhang.** Verified by opening the
title page:

> **Kovář, P.; Tater, A.; Mačák, P.; Vampola, T.**, *Energies* **2021, 14(24) 8545**,
> doi:10.3390/en14248545, Czech Technical University in Prague.

"Zhang" is a **reference inside** that paper (ref. [17], an unheld 2019 paper) — the rival loss set
Kovář et al. benchmark **against**. The cataloguer took the paper's **subject** for its **authorship**.
Root cause: `research/notes/00-sources.md` filed the correct PDF and DOI under the invented string
*"Zhang, Hu, Šnábl, et al., 2021"*.

**This is the R8 class, escalated.** R8 cited a paper *nobody opened*. Here the paper **was** opened and
read correctly — every equation number checks out — **and the authors were invented anyway.**
**Getting the physics right is not evidence that the provenance is right.**

Corrected across the tree; the frozen ledger's blob was **re-pinned deliberately**
(`2ddced1b…` → `90573fa…`) with proof that **no coefficient value moved** (120/120 freeze assertions
green; all three drivers bit-identical).

*Found by B4.*

---

## 4. TWO CONFIRMED PHYSICS DEFECTS — REPORTED, **NOT** FIXED

Both were found by B1 and **independently re-verified by the PI**. Both move published numbers.
**Neither may be quietly edited into the frozen set** — each requires a newly pre-registered experiment
with a new ledger blob (`21-prereg.md` §0, §7).

### 4a. `ImpellerSkinFrictionJansen` — a factor 2 that the source does not have

`losses.py:583`:

    term1 = cos_b2 / (Z/π + 2.0 * D2 * cos_b2 / b2)      # <-- the 2.0

**Kovář Eq. (29)'s first denominator is `z/π + D₂·cos(β̃₂)/b₂` — no 2.** The adjacent `term2` (the inlet
counterpart) carries no such factor either, so **the code is inconsistent with itself.** The ledger row
declares this transcription **"VERBATIM"**. It is not.

**Measured (PI, full re-solve):** HECC stage PR **4.9558 → 4.9691**, error **+5.79 % → +6.06 %**.

**⚠️ THIS IS THE SEVENTH TIME HONEST SOURCING HAS MOVED THE MODEL *AWAY* FROM THE MEASUREMENT.**
That is a paper result, not a bug to tidy away.

*Caveat, stated against our own interest:* Jansen (1967) is **NOT HELD**. It is conceivable Jansen
carries the 2 and Kovář dropped it. But the **declared source of record is Kovář**, the ledger claims
VERBATIM against it, and the code contradicts its own declared source. That is the defect, whatever
Jansen says.

### 4b. `VanelessSpace` — the two friction ODEs disagree by exactly 2

`diffusion.py:220-221`:

    d_rVt = -Cf * r * V * Vt / (b * Vm)          # torque
    dP0   = -Cf * rho * V**3 / (2.0 * b * Vm)    # dissipation

Both must descend from the **same wall shear**. With τ = C_f·ρV²/2 on two walls:

    d(rVt)/dr = -Cf·V·Vt·r / (Vm·b)     <- matches the code.  CORRECT.
    dP0/dr    = -Cf·ρ·V³   / (Vm·b)     <- the code has an extra 1/2.

**The ratio of the two ODEs is `ρV²/(r·Vt)` and is INDEPENDENT of the C_f convention.** The code's ratio
is exactly **half** that. **No definition of C_f can make both lines right.** The dissipation line applies
half the friction the swirl-decay line applies.

**Measured (B1, full re-solve; direction PI-verified):** HECC PR **−0.729 %** (error +5.79 % → ≈+5.02 %);
CC3 **−1.63 %**; Eckardt **−0.05 %** (it has only a 3.4 mm vaneless gap).

**It moves HECC and CC3 TOWARD NASA and leaves Eckardt alone — so it does NOT close the sign split.
H_doctrine survives it.** Note this would be the *first* correction to improve agreement since S5.

---

## 5. THE ONE LEAD ON THE UNIDENTIFIED PRESSURE MECHANISM

**Found independently by B1 and B2, from different directions. That convergence is the strongest signal
in this review.**

`ImpellerMixingAungier`, `losses.py:850`:

    Wu1xi = state.U1                                        # the INLET tangential
    W_out = hypot(Cm2 * A2 / (π*D2*b2), Wu1xi)

**The code is BYTE-FAITHFUL to Kovář Eq. (45)**, which literally prints `W²_u1ξ`. **This is not our bug.**
But it puts an **inlet**-frame tangential velocity into an **exit** mixed-out state — and the term is
**Eckardt's largest internal loss** (2766 J/kg, ≈50 % of its internal budget; HECC 1725, CC3 1189).

**All three candidate readings are pathological:**

| reading | consequence |
|---|---|
| `W_u1ξ = U₁` (as published, as shipped) | charges a "mixing loss" where its own kinematics say the flow **accelerates** (W_out > W_sep on all 3 machines) |
| `W_u2 = U₂ − Vt₂` (exit frame) | at zero blockage `A₂ = πD₂b₂` exactly ⇒ `W_out ≡ W₂ ≡ W_sep` ⇒ **the term is IDENTICALLY ZERO** — a **ninth** "term that cannot fire" |
| Aungier's own book (meridional-only difference) | a **third** form, with no tangential term at all |

**Counterfactual (exit frame):** Eckardt **−4.57 % → −1.74 %** (into the noise band); HECC → **+7.7 %**;
CC3 → **+22.6 %**. **The sign split SURVIVES even this** — Eckardt stays negative at all 5 points.

> ### ⚠️ THOSE THREE COUNTERFACTUALS ARE PRE-E-R3 AND ARE **STALE**.
> Re-solved post-E-R3 by `my_scripts/figures/fig05_mixing_lead.py` (which defines the exit-frame
> reading as a probe in its own script, never in `turbodesign/`):
>
> | reading | Eckardt O | HECC | CC3 |
> |---|---|---|---|
> | **A** — `W_u1ξ = U₁`, as published, as shipped | **−4.51 %** | **+5.30 %** | **+19.24 %** |
> | **B** — exit frame *(UNTESTED HYPOTHESIS, not a result)* | **−1.68 %** | **+7.21 %** | **+20.86 %** |
> | **C** — Aungier's *book* form | **?** | **?** | **?** — **the 2000 BOOK is still NOT HELD.** ⚠️ But the **1995 PAPER is HELD and OPENED (E-R10)**: it prints the **RELATIVE** form, refuting reading C. |
>
> **The conclusion is unchanged: the sign split survives reading B.** Only the digits moved.
>
> Also **measured, not assumed**: reading B is *not* identically zero on Eckardt (2.5 J/kg) despite
> its zero blockage — removing the loss walks the converged solution across the D_eq = 2 stall
> threshold, so `W_sep` switches on. That is **exactly the on-switch `28-prereg-aungier.md` §2
> predicted.** On CC3 it is **0.0 exactly**.
>
> The numbers above are kept **as written** because `28-prereg-aungier.md` §2 quotes them and **a
> pre-registration is not edited after the fact.**

**Adjudicating requires Aungier (2000), which is NOT HELD.**

> ### ⚠️ IF AUNGIER (2000) IS ACQUIRED: PRE-REGISTER BEFORE OPENING THE PDF.
> The three resolutions move the three machines in **different directions**. Deciding after looking is
> exactly how this project has invented and retracted **four** mechanisms already.

---

## 6. "ONE COEFFICIENT SET" IS NOT "ONE MODEL" — AND NO DOCUMENT SAYS SO

The doctrine is honoured **at the coefficient level, and harder than the docs claim**: the freeze commit
`7274989` **predates** both out-of-sample machines (Eckardt `594326f`, CC3 `61c1017`), and
`git diff 7274989 HEAD` over the physics modules and the ledger is **empty**. Every driver instantiates
`OhLossSet()` / `WiesnerSlip()` / `Air()` with **zero constructor overrides**. **No per-machine tuned knob
exists.** *(B3, PI-verified.)*

**But the three machines do not run the same model:**

| term | HECC | Eckardt O | CC3 |
|---|---|---|---|
| `ImpellerEntranceDiffusionAungier` | **248.3 J/kg** | **0.0 — structurally zero** (no published throat) | **0.0 — structurally zero** |
| `ImpellerChokeAungier` | 0.0 (inert) | 0.0 | 0.0 |
| exit metal blockage | 0.015837 | **0.0** (not published) | **0.0** (not published) |

**This is the project's own signature defect class — "a term that cannot fire" — live on two of three
validation machines, and named in no document.**

**Every omission works AGAINST the model** (adding entrance diffusion to Eckardt would push its PR
*further* negative; both absent terms *inflate* CC3's +20.94 %), so the finding survives. **But the paper
must carry this table**, and the claim must read *"one coefficient set; **not** one model."*

## 7. THE STRONGEST SURVIVING ATTACK ON H_doctrine

**HECC is a STAGE measurand; Eckardt and CC3 are IMPELLER-ONLY.** HECC's stage number is routed through a
vaned diffuser running at **D_f = 1.14 — outside every fitted range**, which by this project's own rule
is *"an error, not an extrapolation."* To zero HECC's error with a perfect impeller, the diffusion system
would have to lose **1.67×** the modelled P₀ (7.53 % → 12.59 %).

**The clean, same-measurand opposite-sign pair is Eckardt(−) vs CC3(+) — and CC3 can never PASS**
(SCALED band, `01-uncertainty.md` rule 2). **The paper must state this in the abstract, not bury it.**

**Bounding argument that keeps HECC in:** NASA **measured** the diffusion system's own P₀ loss at
**7.168 %** (CR-2014-218114/REV1 Table A.5). The model sits at 6.843 %. Pushing the entire stationary model
to NASA's own measured cap moves HECC only **+5.79 % → +5.42 %** — the whole unsourced diffuser model can
absorb at most **0.37 pt of the 5.79 pt error**. The ceiling is *instrumented*, not correlated. HECC's
error is impeller-side. *(B3; the bound is measurement-backed and should be in the paper.)*

---

## 8. PROVENANCE AND HOUSEKEEPING — blocking before submission

| # | finding | status |
|---|---|---|
| 8a | **`MixingBoundedLossSet` is missing its mandatory `# UNVERIFIED — THIS PROJECT'S OWN` label** in `data/coefficients.md` and in **two register tables** (F5, G8). `25-prereg-r2.md` §3 makes it mandatory *in every table it ever appears in*. It is a **diagnostic probe**, never a model. | ✅ **CLOSED** — labelled in `data/coefficients.md` §11, `24-the-map.md`, and register rows F5/G8 (`3938e87`) |
| 8b | **`candidates.py` is outside the freeze guard's `PHYSICS_MODULES`** — `k = 0.02` and `z_reference = 25.0` have **no chain of custody**, and neither candidate set has a ledger row (`25-prereg-r2.md` §4 requires them). | ✅ **CLOSED** — both constants moved to a new `CANDIDATES` mapping in `coefficients.py` (kept separate from `FROZEN`), `candidates.py` added to `PHYSICS_MODULES`, ledger rows added at `data/coefficients.md` §12; freeze guard 121/121 green throughout (`659c9d0`) |
| 8c | **The paper's headline table is STALE.** `00-INDEX.md` / `01-uncertainty.md` print PR **4.9502** / ψ **0.8190** / η **0.8678**; the frozen truth is **4.955847012745787** / **0.8192631815566565** / **0.8681262704965542**. Both files were written *before* R9/R10/S7 landed the same evening. | ✅ **CLOSED** — and superseded again by E-R3 in the same pass: current values PR **4.932766316914807**, ψ **0.8202614768286391**, η **0.8647596926867122** (`36650f5`) |
| 8d | **ψ's k-ratio is 1.16×, not the 1.4× the docs print.** 0.0093/0.0080 = 1.16. The document's own two numbers do not yield its own ratio. | ✅ **CLOSED** — recomputed from the current (post-E-R3) ψ: **1.28×**. `docs/centrifugal/21-prereg.md`'s own "1.4×" is left untouched as a historical pre-registration record (`36650f5`) |
| 8e | `00-INDEX.md` §6.1 still says **"Seven"** bugs; the true count is **8** (R1 is "the EIGHTH instance"). It also still says `190 passed, 3 xfailed`; the suite is now **343 passed, 4 xfailed**. | ✅ **CLOSED** — "Eight", pytest count updated, and three new methodology findings from this session added (`36650f5`) |
| 8f | **Five tables/figures have NO regeneration script**: D4 blockage lever, D5 D_f envelope, D6 free slip factor, `00-INDEX` §4 six-corrections table, and the PDF→CSV digitization pipeline. | **OPEN — blocking** (not addressed this session — out of scope, no regeneration scripts written) |
| 8g | `docs/PHYSICS-RULES.md:120` still contemplates *"a **CC3-pass**"*, which `01-uncertainty.md` rule 2 makes **structurally impossible**. | ✅ **CLOSED** — reworded in `PHYSICS-RULES.md`, `02-tdd-plan.md`, `03-validation-matrix.md` (two sites), `04-acceptance-criteria.md`: CC3 can only FAIL or be INCONCLUSIVE (`1ecbaac`) |
| 8h | **Eckardt Table 6.1 is genuinely MEASURED** (caption verified: *"…MEASURED"*), and Braunscheidel's four uncertainty numbers are **source-confirmed**, including a non-obvious °R→K conversion. **The two known source-traps were navigated correctly.** | ✅ **CLEAN** |

---

## 9. THE NEW METHODOLOGY FINDING — and a human found it

The HECC meridional passage in `my_scripts/nasa-hecc.py` **self-intersected**: hub outboard of shroud
from x = 0.341–0.361, exit area **23× too small**, b₂ encoded as **0.115 mm** beside a comment claiming
**15.47 mm** — `docs/PHYSICS-RULES.md` **rule 4 exactly inverted**.

It survived **340 tests, 63 registered experiments, a root-cause analysis that NAMED this very defect
(A2), and four audit passes.** The PI found it in **two seconds, by looking at the plot.**

> ### A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS.

This is the visual twin of the project's two standing lessons — *"a term that cannot fire cannot be
caught being wrong"* (8 instances) and *"a test that cannot fire catches nothing"* (3) — and it is the
**first one a human found rather than a probe.** The 23× error was **numerically invisible and
geometrically obvious.**

Fixed by **deleting the duplicated geometry and importing the committed flowpath** (one source of truth),
with three guards **proven to fire on the old control points before being trusted**
(`tests/unit/test_hecc_passage_geometry.py`). **No published number moved.**

**It is why Phase C leads with the figure pack.**

---

## 10. Also caught: the invariants themselves

- `git grep -il <tooling-token>` **MUST** return nothing. It went **RED** on the Phase-A register — and
  **Phase A's own completion note recorded "all invariants verified."** Both cannot be true.
- It went red a **second** time on the Phase-C prompt, which tripped the guard **by quoting it**. The
  invariant forbids a token appearing in the record, so **the invariant cannot be stated in the record it
  protects.**

**Twice in one session, both times on a file written to document the guard. It keeps catching what review
does not. That is the argument for keeping it.**
