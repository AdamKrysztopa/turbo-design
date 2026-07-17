# PRE-REGISTRATION — E-R13: the HECC archive campaign

> ## 🛑 STATUS: **DRAFT. UNSIGNED. NOT RUN.**
> **No model has been run against any number in the archive.** This document must be **committed
> before** the first solve. Its purpose is to spend our ignorance while we still have it: every
> prediction below is written by people who do not know the answer, and that is the only condition
> under which a prediction is worth anything.
>
> **Gate status as of 2026-07-17 — two closed in our favour, one closed against us, one open:**
> - **G1 — F2** ✅ **CLOSED. The anchor is MEASURED.** Braunscheidel Table 5 prints design intent
>   (4.85/4.80) and measured (4.68) in **different columns**. `docs/centrifugal/37…md` §2 is **wrong**
>   and needs correcting.
> - **G2 — F3** ✅ **CLOSED. The archive states no uncertainty at all**, so it cannot state a wider
>   one. Our ±0.16 % survives — and HECC remains the **only** machine in our set whose source states
>   its coverage factor.
> - **G0 — geometry** 🛑 **CLOSED AGAINST US.** NASA's DI-vs-AM figure is a **real CFD result across
>   two thermal states**; ≈18 % artefact, **≈81 % genuine ≈ 2.3 % of stage PR — commensurate with our
>   +2.05 % residual.** → **`05-phase0-geometry-verdict.md`**
> - **G3 — F4** ⬜ **OPEN.** `TCEXSET − TCEX1 = +3.000 mil`. Is a vaned "12 mil" line really ~9 mil?
>
> ### 🛑 G0 CHANGES THIS DOCUMENT'S PREMISE.
> E-R13 was drafted to **localise** a residual assumed real. **HECC's falsification leg is now
> SUSPENDED** — an unexcluded, published, CFD-priced input effect of the residual's own size sits in
> our inputs. **P1 · INPUTS must run first.** E-R13b/c/d are downstream of an input correction that
> has not happened, and their predictions below were written against the pre-G0 premise.
>
> **This document is superseded in ordering, not in discipline.** Its §3 rules and §4 pre-commitments
> stand and were **vindicated** by G0: §4 predicted the dangerous outcome in ignorance, and the
> dangerous outcome arrived.

---

## 1. Prior work — do not re-run it

`docs/centrifugal/37-hecc-vaneless-acquisition.md` pre-registered the vaneless differential test
(**E-R9**) *before* the archive existed on disk, when the vaneless data was HTTP-403'd. `38-prereg-r9.md`
and `39-r9-result.md` exist. **E-R13 must be scoped against what E-R9 already settled, and must not
repeat it.**

<!-- PENDING: physics review in flight — establishing exactly what E-R9 pre-registered, what it ran,
     what it concluded, and what it explicitly deferred pending the archive. This section is a
     placeholder and E-R13 CANNOT be signed until it is filled from 38/39, not from memory. -->

What doc 37 flagged as blocked on the archive, and is now unblocked:

| doc 37 said | archive status |
|---|---|
| "The impeller-only vaneless PR (≈ 5.1) is currently only readable **from a PLOT**." | **Closed** — `TPR30` measured on every row |
| "The exact speedline is in the 403'd archive." | **Closed** — 147 vaned rows, 7 speeds |
| "What is in hand: an exact design point, a stated PR band, and **digitizable plots**." | **Superseded** — plots → measurements |

**This is the archive's real contribution: it converts our plot-readings into instrument readings.
That makes every test HARDER, not easier. It is the opposite of fitting.**

---

## 2. The experiments

### E-R13a — Replace the digitised map (housekeeping, not an experiment)

Replace `data/hecc/map_vaned.csv` (20 digitised rows, no provenance) with a mechanical extraction
from the archive (147 rows, 7 speeds, provenance header, guarded by a test).

**Not pre-registered, because it is not a decision:** no coefficient moves, no result depends on the
file (`01` F1 — zero repo code reads it). **Constraint: it is a mechanical extraction. If anyone finds
themselves choosing rows, stop — that is fitting, and it belongs in a prereg.**

### E-R13b — The decomposition: where does the +2.05 % live?

**The question.** The stage residual sums impeller error and diffuser error. `TPR30` measures the
impeller alone, on the same rig with the same instrumentation. Does the residual live in the impeller,
the diffuser, or both?

<!-- PENDING: physics review is assessing whether this is CIRCULAR. The measurement plane R = 9.108 in
     is NOT the impeller TE: r3/r2 = 1.072 (doc 37), model r_te = 0.21572 m. ~7% of vaneless-space
     swirl decay sits between the model's station 2 and the measurement plane, and propagating across
     it injects the very diffusion model under test. E-R8 measured a station shift as worth 3.60 pp on
     CC3 — NOT negligible. If the propagation is circular, E-R13b is unscoreable as written and must
     be redesigned or dropped. DO NOT SIGN THIS SECTION UNTIL THAT IS ANSWERED. -->

**Predictions — to be committed before the run, once the circularity question is settled:**

| outcome | what it would mean | does it change the paper? |
|---|---|---|
| **O1** — residual concentrated in the **diffuser**; impeller within band | corroborates E-R6's finding that the model "behaves like a machine with no vaned diffuser at all" (doc 37 §4). The residual is **localised** for the first time. | **Strengthens.** "Structural but unlocalised" → "structural, and it lives in the diffuser." |
| **O2** — residual concentrated in the **impeller** | contradicts E-R6's read; the impeller is the problem and the diffuser is incidental | **Changes the story.** Would need reconciling with E-R6 and R12. |
| **O3** — residual **split** across both | no localisation; consistent with "missing physics, not a better number" | **Neutral.** Reported as a null. |
| **O4** — propagation uncertainty **exceeds** the effect | the test is unscoreable | **Reported as a null.** Not retried with a friendlier propagation. |

**O4 is a real outcome, not a failure.** Pre-committing to it is what stops us from tuning the
propagation until the answer appears.

### E-R13c — The differential test (E-R9's descendant)

**The prize, per doc 37:** the *same impeller* behind two diffusers — vaned stage PR **4.6847**,
vaneless stage PR **4.55** (measured; ±0.55 % PR per GT2023-103128). **The model must predict the
delta.**

> A model whose impeller is right and whose diffuser is wrong will get the *delta* wrong in a
> diagnosable way; one whose impeller is wrong will miss both.

**Doc 37's own warnings, which E-R13c inherits and must not paper over:**
- The two "stage" exits are **DIFFERENT HARDWARE** (vaned → bend → EGV → station 3; vaneless → bend
  → station 7). **This is NOT clean common-mode cancellation and must not be sold as one.**
- Design flows differ (10.85 vs 11 lbm/s).
- The vaneless rating plane is a **third, different radius** (r₃/r₂ = 1.072), between Eckardt (1.017)
  and CC3 (1.18). "Same measurand" is **still not exactly true** and **must be quantified, not asserted.**

**Requires:** a vaneless configuration to be runnable at all.
<!-- PENDING: physics review is checking turbodesign/centrifugal/diffusion.py + components.py. If the
     vaneless space is NOT implemented, E-R13c is a CODE task first (log-spiral angular-momentum decay
     + wall friction), and that code needs its own TDD + validation before it can score anything.
     New code written to make a test pass is not evidence. -->

### E-R13d — The clearance sweep

12/18/24/30 mil, 193 points, **vaneless only** (no vaned clearance sweep exists). A within-machine
test of the clearance loss model: **d(PR)/d(clearance)** is a falsifiable prediction with the machine
held fixed and no confound.

**Hard limit, stated up front:** clearance moves **both** an internal loss **and** leakage (parasitic).
CLAUDE.md rule 6 says these are different physics — and **with no torque channel, this sweep cannot
separate them** (`02` §3). E-R13d therefore tests the **sum**, and may not be written up as a
validation of either mechanism alone.

**Blocked on G3** (F4): if "12 mil" is really ~9 mil, the abscissa is wrong.

---

## 3. The rules for this campaign

1. **One coefficient set. All machines. No per-machine retuning.** Unchanged. The archive does not
   buy an exemption; it is one machine.
2. **The four input upgrades are a BLOCK** (`02` §2.1) — adopted or rejected together, on physics
   alone, decided in writing before the block runs. **Never one at a time.**
3. **If HECC crosses zero, we report it.** A falsification that dies to better inputs was an input
   error, and we would rather know.
4. **Efficiency is not a validation channel here** — ±5–10 % plus a 1.2-point heat-transfer bias.
5. **Every number regenerated, never recalled.** `uv run python my_scripts/current_numbers.py`.
   STATUS.md: *"the pre-adoption figures were 14.4 % / 9.8 % / +6.5 %. Two of the three had drifted;
   the verdict did not. This is why the number is re-run and never recalled."*
6. **A null is a result.** O3 and O4 get written up with the same weight as O1.

---

## 4. What we predict, in advance, for the campaign as a whole

**Signed prediction, before any run:** the residual is structural (STATUS.md: a 400-sample
Monte-Carlo over the physically-admissible published parameter box found **no point** reproducing the
measured speedline; the best sample still missed PR by **15.4 % RMS**). **We therefore predict the
archive will LOCALISE the residual and will NOT remove it.** Specifically: **O1**, and E-R13c's delta
missed in the diffuser-shaped direction.

**The dangerous outcome is the good one.** If the block of input upgrades brings HECC inside its band
and the model suddenly looks right, the temptation to quietly un-falsify will be at its maximum. So,
committed now, in ignorance:

> **A model that matches after four input changes, each of whose sign we could predict in advance, has
> not been validated. It has been fitted through a side channel.** If that happens, the honest write-up
> is: *the falsification was contingent on inputs we had assumed rather than measured* — which is a
> retraction of the claim's strength, not a vindication of the model. **It must be reported that way,
> in those words, and the sign-split claim withdrawn to whatever survives.**
