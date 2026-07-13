# Review fixes — R1–R8

**Input:** adversarial review of slices S0–S6 (commits `86e2ee0..27d2b8c`). The headline result
survives — *the model got worse on PR, as pre-registered* — but the review found **one real physics
defect, one wrong mechanism recorded three times, and a layer of docstrings that assert, at HEAD,
three claims this same session retracted.**

> **The reviewer's closing line, and it is correct:**
> *"The project is fixing its physics faster than it is fixing its own documentation — and in this
> codebase the documentation IS the provenance system."*

**Baseline to preserve:** ψ 0.8189773721629675 · stage PR 4.950241381101276 · 190 passed, 3 xfailed.
**R2–R8 must be OUTPUT-INVARIANT.** Only **R1** may move a number, and it moves ψ *away* from NASA.

---

## R1 — 🔴 `ImpellerLeakageAungier` is dimensionally impossible. **The eighth bug of the same class.**

`turbodesign/centrifugal/losses.py`, `ImpellerLeakageAungier.delta_h`:

```python
dh = mdot_cl * Ucl / (2.0 * state.mdot)     # [kg/s · m/s] / [kg/s]  =  m/s
```

**It returns a VELOCITY where J/kg = m²/s² is required.** `PHYSICS-RULES` rule 1. Identical to the
choke loss's missing square — which survived for the same reason: **the term was too small for anyone
to dimension-check it** (1.9 J/kg against disc friction's 1260 and recirculation's 10 470).

**And the citation is fabricated.** `research/notes/02-loss-models-catalog.md` §10a sources this to
"Aungier via Kovář et al. 2021 §3.1.6". **Kovář et al. §3.1.6 contains no leakage equation at all** — its Eqs.
(38)–(41) are the *clearance* loss (`Δh_cl = ṁ_cl·ΔP_cl/(ṁ·ρ)`); the word "leak" does not appear.
The same catalog note flags the *other* Aungier variant (§10b) as dimensionally broken — **and then
presents this one, equally broken, unchecked.**

### The fix — and what NOT to do

**DO NOT GUESS THE MISSING FACTOR.** A `·U₂` would give ~950 J/kg and move ψ **up ~0.5 pt — further
from NASA**, so nobody can claim it was suppressed for the answer; it was simply never checked. But
inventing a factor to restore dimensions is exactly the magic-number failure this project exists to
avoid.

1. Mark the current form **`# BROKEN — dimensionally m/s, not J/kg. DO NOT TRUST.`**
2. **Correct the citation**: Kovář et al. §3.1.6 does **not** contain it. Mark the source **UNVERIFIED /
   NOT FOUND**.
3. Add a **strict xfail** test asserting the dimensional identity, so the defect is visible and
   un-ignorable rather than silently returning 1.9.
4. **Obtain Aungier (2000) §leakage** before repairing the formula. Until then the model **carries a
   known-broken parasitic term, reported as such.**
5. Ledger: leakage row → **BROKEN**, debt **D6 re-opened** (it was closed as "inert"; *inert because
   dimensionally wrong* is not the same as inert).

**Effect:** none today (the value is unchanged; only its status changes). **Do not repair the physics
in this slice.**

---

## R2 — The S4 ψ mechanism is wrong, and it is in the permanent record three times

The 3× prereg overshoot (ψ −0.85 pt vs a predicted −0.27) is attributed — in
`tests/unit/test_ledger_truth.py`, in `data/coefficients.md`, and in commit `4cb610e` — to *"the
mixing loss's larger A₂-driven Δh feeding the coupled continuity solve's Cm₂."*

**Measured decomposition refutes it:**

| | ψ error |
|---|---|
| blockage in the velocity-triangle area **alone** (old, unblocked mixing) | +1.96 % → **+1.09 %** (**−0.87 pt — essentially all of it**) |
| the mixing-A₂ fix **on top** | +1.09 % → +1.11 % (**+0.018 pt, OPPOSITE sign, negligible**) |

**The mechanism this section originally proposed — ~~the prereg's −0.27 pt is the correct first-order
chain (`ΔCm₂ = Cm₂·B → ΔVt₂ = ΔCm₂·tan 36° → Δψ ≈ −0.28 pt`), and the internal-loss/continuity
feedback in `te_residual` then amplifies `ΔCm₂` by ~2.5× through every internal loss's state
response~~ — is itself ⚠️ REFUTED.** Measured while executing this very fix:

- ΔCm₂ = **1.511 m/s** against a naive `Cm₂·B` = 1.436 m/s — **1.05×**, not 2.5×.
- With the internal-loss/continuity coupling switched **off entirely** (`losses=None` ⇒
  `_internal_losses_at` returns `{}`, `te_residual` is pure continuity): ΔCm₂ = **1.485 m/s** (1.02×)
  and Δψ = **−0.271 pt**. The prereg's chain reproduces almost exactly **with no loss feedback at all.**

**The mechanism of record** (`ψ = (work_euler + parasitic_total)/U₂²`, exactly — both channels verified
to sum to the total):

| channel | Δψ | |
|---|---|---|
| Euler (`U₂·Vt₂`) | **−0.275 pt** | the prereg's first-order chain. **It was RIGHT, and essentially un-amplified.** |
| **PARASITIC** | **−0.592 pt** | **the entire overshoot** — `ImpellerRecirculationOh`'s `sinh(3.5·α₂³)`, EXPONENTIAL in the exit swirl angle, responding to the shifted Cm₂/Vt₂ |

Blockage therefore reaches ψ **mainly through a PARASITIC channel** — which by rule 6 adds *work, not
pressure*, and so is nearly invisible to PR. That independently explains **falsification #4** (ψ needs
B ≈ 0.09, PR needs B ≈ 0.18 — different physics, so no single B satisfies both) and agrees with the
**parasitic probe** (deleting 90 % of parasitic work moves PR by 0.2 %).

**Fix (done):** `data/coefficients.md` §3.1b is the correction of record; `tests/unit/test_ledger_truth.py`
carries the same decomposition. Commit `4cb610e`'s stated mechanism is **wrong and cannot be edited** —
it is named as wrong in both.

> **⚠️ THE META-FINDING, and it is the point.** The S4 mechanism has now been written down wrong
> **twice**: once in commit `4cb610e`, and once **here — in this project's own review document, written
> the same day, whose entire purpose was to catch the first error.** Both times the *number* was honest
> and the *explanation* was invented. ***Verify against the source, not against our own summary*** — and
> the summary was ours, again. An explanation is part of the provenance system: a wrong one propagates
> into the next reader's reasoning exactly like a wrong coefficient would.

---

## R3 — `losses.py` still asserts what commit `4fdb518` retracted

The retraction touched only the two docs. **At HEAD the code still says:**

- *"Verified at the HECC design point: Wth = 217.4 m/s … the throat is matched to 0.3 %."*
  **Actual: W_th = 202.3, W₁ξ = 230.06, ratio = 1.079 — NOT matched.**
- *"The design point is UNCHANGED … clamped to zero … an OFF-DESIGN loss: ~150 J/kg at 90 % flow."*
  **Actual: 248.3 J/kg AT DESIGN; 666/1155/1709 off-design.**

**The shipped docstring contradicts its own test suite** (`test_inducer_throat.py` has the right
numbers). Rewrite both to the retracted values.

---

## R4 — `components.py` documents the REJECTED derivation as canon

`Impeller.l_blade_m`'s docstring (written in `e960979`, never updated by `29ff008`) still says:

> *"DERIVED for HECC: `l_main_m / mean(cos(beta1b_deg))` = 0.292394 m"* … *"Cross-checked, **NOT
> adopted**: direct numerical integration … 0.2379 m"* … and, verbatim, *"**used because it reproduces
> the value this project's prior research sessions already validated the S1 prediction against**"*.

That is **the rejected method, the sixth-cross-station-bug value, and the derivation-fitted-to-
prediction anti-pattern — enshrined in the library's public API documentation.** The driver ships
**0.237875** with the *opposite* rationale.

**Fix:** invert it. Measured 3-D camber arc **ADOPTED**; LE-angle projection **REJECTED**, with the
reason (a one-station quantity applied to the whole blade) and the guarding test named. Also stale:
`losses.py` quotes "~0.2925 m" as the value in use — **twice**.

---

## R5 — The driver prints a retracted claim on every run

`my_scripts/hecc_stage.py`: *"At Df ≥ 1 Lieblein's wake-thickness law contains ln(1 − Df) and is
UNDEFINED"* — **retracted as UNVERIFIED in S0** (`2a1028f` fixed `diffusion.py`, not the driver).
Same block: **"Df = 1.07"** (post-S5 it is **1.136**) and **"chokes ~8 % high"** (the driver's own
output says **+11.1 %**).

**And `docs/centrifugal/12-model-as-implemented.md` — a BINDING doc — still asserts the ln(1−Df)
claim as fact.** Fix all three.

---

## R6 — Qiu's docstring asserts a Z the solver does not feed it

The S6 docstring: *"Z here is the EXIT blade count (30 for HECC) … it is an exit quantity
throughout."* **The only production caller passes `Z = Z_eff = 25.4048.`**

σ_qiu(Z_eff, real dβ/dm) = **0.9265**, not the 0.9361 the docstring and ledger quote (computed at
Z=30). S6's new `s₂ = 2πr₂/Z` therefore **overstates the exit pitch by 18 %** under the actual wiring.
Output-invariant today (Wiesner is default) — **it fires the moment Qiu is adopted for the speedline.**

**Fix:** either the docstring states "Z as wired is Z_eff — knob #6", **or** the solver threads an
explicit slip-Z. **Decide and document; do not leave the two disagreeing.**

---

## R7 — The choke loss drops a square root, and cannot fire anywhere on HECC

Kovář et al. 2021 Eq. (21), **verified in the held PDF**: `Cr = √(A₁·sin β₁ξ / A_th)`.
Code: `Cr = A1*sin(beta_1xi)/A_th` — **no √** — under a docstring claiming *"every published NUMBER
is unchanged."*

**And it is numerically inert:** swept 3.45 → 5.82 kg/s, `Δh_choke = 0.0 at every point`, including
the model's own choke flow (the **diffuser** throat chokes first). Combined with S3's sign guard, the
band **5.44 → 5.82 kg/s carries zero inducer loss of any kind** — *not* a double count (verified: the
guard and the choke term never overlap), but a **dead band documented nowhere.**

**Fix:** restore the √ with a source note; record in the ledger that the term is **inert on HECC at
every achievable flow** — *a term that never fires still cannot be caught being wrong.*

---

## R8 — A load-bearing citation to a paper we do not hold

S3's `throat_relative_velocity` cites **"Meroni et al. (2018), *Applied Energy* 232:139–156, Eqs.
(3)–(5)"** with specific equation numbers. **`research/papers/` contains no Meroni; `research/notes/`
never mentions it.** The same docstring scrupulously marked Kosuge *"PAYWALLED and NOT HELD"* — ✅ **it is NOW HELD** (`docs/SOURCES.md`) — and
then cites Kosuge **via** the equally-unheld Meroni.

The physics is elementary and independently verified by the test's own solve. **This is a provenance
defect, not a physics one** — but by this repo's own rule: **acquire the paper, or mark the equation
numbers UNVERIFIED.**

---

## R9 — ✅ FIXED. The SEVENTH cross-station instance. `Z_eff` at the exit, where 30 blades exist.

**This was a suspicion. It has been FIXED** — `ImpellerClearanceJansen.delta_h` and
`ImpellerMixingAungier.delta_h` (`turbodesign/centrifugal/losses.py`) now read
`state.Z_exit` (falling back to `state.Z` when `None`, the same pattern
`_diffusion_factor` already used for S2), threaded from the `Z_exit` field
`Stage.solve` already populated at both `ImpellerLossState` construction sites. No new
field, no new solver plumbing — only the two `delta_h` bodies changed.

`ImpellerClearanceJansen` and `ImpellerMixingAungier` both consume `Z = Z_eff = 25.4048` at the
**IMPELLER EXIT** — where **30 physical blades exist**. `Z_eff` is a **wetted-length construct**
(Aungier's splitter treatment, for hydraulic diameter and wetted area). Jansen's clearance and
Aungier's mixing both specify a **blade COUNT**.

**By S2's own reasoning, the exit models want Z = 30.** S2 deliberately deferred this to keep its
effects separable — process-sound at the time, **but the physics position is not defensible.**

**Quantified — PRE-REGISTERED, then MEASURED:**

| | Z_eff = 25.4048 (before) | **Z_exit = 30 (after)** | predicted | measured |
|---|---|---|---|---|
| Jansen clearance (∝ √(1/Z)) | 947.0726 J/kg | **871.6625 J/kg** | −8 % | **−7.96 %** ✅ |
| Aungier mixing ΔW = 2πD₂Cu₂/(Z·L̃) | 1722.5463 J/kg | **1725.3591 J/kg** | ×0.847 (−15.3%) | **+0.16 %** ❌ |

The mixing prediction did NOT hold: `dW` itself does scale ~1/Z, but at this operating
point `D_eq = W_max/W2 > 2`, so `Δh_mix = 0.5*(W2·D_eq/2 − W_out)²` depends on `dW` only
through `W_max = (W1xi+W2+dW)/2` — a small perturbation on a sum dominated by `W1xi+W2`.
An 18 % swing in `dW` moves the squared difference by only +0.16 %. The pre-registered
mechanism (linear-in-Z scaling of the whole loss) was wrong for this term; the measured
value is reported, not adjusted to match the prereg.

**Both are still INTERNAL losses, and both moved (or stayed) in the loss-REDUCING
direction.** Less internal loss ⇒ **PR rises** ⇒ **agreement gets WORSE again**, exactly
as pre-registered in direction — but by less magnitude than predicted, because the
mixing term barely moved:

**Pre-registered: PR +5.67 % → ~+5.9 %. Measured: PR +5.67 % → +5.75 %** (stage PR
4.950241 → 4.954036; psi +1.108 % → +1.144 %, 0.818977 → 0.819263). The undershoot
against the prereg is itself the finding — see the mixing-loss note above.

`Z_eff` remains correct for **exactly one thing**: the skin-friction **hydraulic diameter** `d_h` —
a genuinely wetted-length quantity. **And it remains the slip model's Z (knob #6), retained and
reported, NOT turned.**

**Its own commit. Separate from R1–R8.**

---

## R10 — ✅ APPLIED (own commit). The diffuser's friction count. Opposite conventions, one component apart.

The diffuser's friction `d_h` keeps **40** vanes while the impeller's `d_h` uses **fractional
Z_eff** — **opposite conventions for the same quantity class.** And *both* S5 choices happen to be
the **loss-increasing** option, which is the direction that flatters us.

**Fix:** pick one convention, justify it from what `d_h` physically is (a wetted-perimeter quantity ⇒
count the passages that actually exist over the chord), apply it consistently, and **report the
effect whichever way it goes.** Second-order against the 7.17 % cap, but the asymmetry is exactly the
kind that hides.

**APPLIED.** `VanedDiffuser.solve`'s friction `d_h` now reads `cas_load.n_vanes` (`Z_eff_loading`
= 33.4575) instead of `cas.n_vanes` (40) — the same wetted-perimeter convention the impeller's
own friction `d_h` already used. Measured against the current (post-R9) baseline: stage PR
4.954036341841492 → 4.955847012745787 (+0.0018107, further from NASA); ψ bit-identical
(0.8192631815566565); the diffuser's own P0-loss metric falls 6.8774% → 6.8434% (uses LESS of
NASA's 7.168% headroom — does NOT trip the hard cap). Full derivation and the pre-R9 vs post-R9
reconciliation: `data/coefficients.md` §3.4a. **This is the SIXTH time honest sourcing has moved
this model further from NASA.**

---

## R11 — Downgrade "REFUTED" to "convention-sensitive". The S3 claim is too strong.

The S3 null **holds** under a mean-radius blade-speed convention (raw 9 J/kg → net **0**) and **fails**
under RMS (309 → **248.3**). **The right convention was kept** — RMS is what every sibling loss reads
as `state.U1`, and nothing was bent to fit. **But the 200 J/kg refutation bar sits INSIDE the
convention band (0–309).**

**The honest statement, and it must replace "REFUTED" in `13`, `15` and the commit record:**

> *The design-point observable is **convention-sensitive**. The **off-design** behaviour
> (666 / 1155 / 1709 J/kg at 90/80/70 % flow) is the **robust** part, and it is what makes the term
> load-bearing.*

Also: commit `4fdb518` and `test_ledger_truth.py` give **two different root causes** (bad brief
velocities vs convention mismatch). **They are the same fact — say so once, in one place.**

---

## R12 — `dbeta_dm_te`: use the band, not the point.

**−4.8255** sits at the **extreme end** of its own window-sensitivity band (**−4.01 … −4.82** across
six fillet-clear windows) and **7 % above** the independent secant estimate (−4.478). The **sign** is
verified correct against Qiu's primary — and the sign is what matters.

**Fix:** record the **band** in the ledger, not just the point. **If Qiu is ever adopted, propagate
the band.** A point estimate at the edge of its own uncertainty is a knob waiting to happen.

---

## R13 — Reconcile the choke-flow numbers.

Ledger says the diffuser chokes at **5.86 kg/s**; the driver prints **5.82**. **Say which is grid
resolution and fix the other.** Two numbers for one quantity is how a ledger stops being a ledger.

---

## Verified clean — the reviewer looked and found nothing

- **Module boundary** empty. **No tests that cannot fail** (all seven new files import the driver's
  config; none duplicate it).
- **The 7.17 % diffuser cap IS apples-to-apples** — the thing most likely to have silently licensed an
  overshoot. NASA's Station 2 P₀ is measured **at the diffuser vane leading edge** (CR §8.2.1), exactly
  where the model's metric starts. **S5 did not overshoot** (6.876 % < 7.168 %). *The impeller-TE
  alternative (7.563 %) would have flipped it — and is not what NASA measured.*
- **S4 blockage: no double-count.** **Throat solve: subsonic root guaranteed, rothalpy correct.**
  **Rules 2/4/5/6/7 hold.** Qiu's Appendix carries the leading 2. Galvas's 0.6-for-splitters confirmed.

---

## Order

| # | fix | output-invariant? |
|---|---|---|
| **R1** | Leakage → **BROKEN**, citation corrected, strict-xfail added | ✅ (status only) |
| R2 | The S4 mechanism, corrected in test + ledger | ✅ |
| R3 | `losses.py` throat docstrings → the retracted numbers | ✅ |
| R4 | `components.py` → measured arc ADOPTED, projection REJECTED | ✅ |
| R5 | Driver + doc 12 → drop the retracted ln(1−Df); refresh Df and choke | ✅ |
| R6 | Qiu's Z — reconcile docstring with wiring | ✅ |
| R7 | Choke `Cr` √ restored; inertness recorded | ⚠️ verify: still 0 on HECC |
| R8 | Meroni — acquire or mark UNVERIFIED | ✅ |
| **R9** | **`Z_eff` → 30 at the exit (clearance + mixing).** The seventh instance. | ❌ **PR ~+5.67 → ~+5.9 % (WORSE)** |
| R10 | Diffuser friction count — one convention, applied consistently | ❌ **APPLIED, own commit: stage PR 4.954036→4.955847 (+0.0018107, further from NASA, post-R9 baseline); ψ bit-identical; diffuser P0 loss 6.877%→6.843% (does not trip the 7.168% cap). See `data/coefficients.md` §3.4a.** |
| R11 | "REFUTED" → "convention-sensitive"; one root cause, stated once | ✅ |
| R12 | `dbeta_dm_te` — record the band, not the point | ✅ |
| R13 | Choke flow: 5.86 vs 5.82 — reconcile | ✅ |

**R9 gets its own commit.** It is the only fix here that moves a number, and — for the **fifth**
time — sourcing something honestly is expected to move the model **further from NASA**.

**Then, and only then:** freeze the coefficients, commit the predictions, and run the machines.
