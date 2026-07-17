# The NASA HECC Data Archive — what arrived, and what we may do with it

**Date opened:** 2026-07-17
**Branch:** `feat/nasa-hecc` (the research branch — it holds the drivers, the preregs, the
coefficient ledger and `docs/paper/CURRENT-NUMBERS.md`. The archive work does **not** belong on
`feat/centrifugal-meanline`, which is the curated PR branch and has none of them.)
**Location:** `data/NASA-HECC-Data-Archive/` — 226 files, 180 MB.
**Tracked:** **NO.** Excluded via `.git/info/exclude` (pattern `data/`). It will never be committed.
The *derived* numbers reach the paper; the archive itself does not.

---

## 1. What this is

**This archive is the answer to an email we sent.** `docs/centrifugal/08-email-nasa-hecc-archive-sent.md`
asked NASA GRC for two specific items, because the download link published in
NASA/TM-20240003692/REV1 was dead (`NoSuchBucket`, verified twice):

1. **As-Manufactured Impeller Coordinates (Hot, With Fillets)** — because "validating measured
   performance against Design-Intent geometry means comparing two different machines."
2. **HECC Vaneless Diffuser Data Set** — because "the impeller is unchanged between the vaneless and
   vaned configurations, [so] this is the only way to validate the impeller *in isolation*. Without
   it, agreement at the stage level could be two compensating errors, and I would have no way to tell."

**Both arrived, and a great deal more.** The reasoning in that email is the reasoning that governs
this directory. We asked for a way to test the impeller alone. We got one. That is the whole story.

## 2. The one-line summary

> **This is not the fourth machine. It cannot de-confound the paper. It can *localise* the residual,
> and it turns three of our plot-readings into measurements.**

`docs/centrifugal/STATUS.md` states the standing result: a three-machine falsification on one frozen
coefficient set, errors not sharing a sign, residual **structural**. Breaking that confound needs a
**fourth machine — splitter-free-and-high-PR, or splittered-and-low-PR — that is not held.**

**The archive is more HECC.** Machine class, Mach number, loading and Aungier's validity range are
properties of *the impeller and its duty*. The vaneless build swaps the *diffuser*; the transition
duct is a *boundary condition*; clearance was never in the confound. **Not one confounded variable
moves.** Anyone who reads the 147-row map as a de-confounding has drifted — see `02-what-it-cannot-do.md`.

## 3. The documents

| file | what it is | status |
|---|---|---|
| `00-what-arrived.md` | Inventory: the sweeps that genuinely exist, the channel dictionary, the traps. | drafted |
| `01-integrity-findings.md` | What the archive says about work we already shipped. **Read this first.** | drafted; **F2 CLOSED — the anchor is MEASURED** |
| `02-what-it-cannot-do.md` | The confound, the overfitting surface, the pre-refutation. | drafted |
| `03-prereg-r13.md` | **The pre-registration. Nothing runs until this is committed.** | drafted, unsigned |
| `04-paper-outline.md` | The short second paper: assumed / now / changed / impact. | skeleton; **§4 stays blank by construction** |
| **`05-phase0-geometry-verdict.md`** | **⭐ THE RESULT SO FAR.** NASA's DI-vs-AM comparison is cross-thermal-state; ~18 % artefact, **~81 % genuine ≈ 2.3 % of stage PR**. **HECC's falsification leg is SUSPENDED.** Contains a **retraction** (§5.0) of the "1D at 3D-RANS parity" claim. | **RESOLVED — G0 closed** |
| **`06-campaign-design.md`** | **The campaign + scorecard design.** Named phases **P0 PROVENANCE → P1 INPUTS → P2 INSTRUMENT → P3 BASELINE → P4 VANELESS → P5 STUDIES → P6 VERDICT**, strictly sequential. | approved (shape) |
| `appendix-*.md` | The seven specialist reports **in full, verbatim** — inventory, audit, physics, geometry, sources, arbiter-A, arbiter-B. | verbatim |

> ⚠️ **The appendices are raw specialist output and are NOT all correct.** Two single-specialist
> findings were **refuted** by a second pass on the same question: the "1D at 3D-RANS parity" reading
> (`05` §5.0) and the `num_blades = 15` defect (`06` §7 item 2). **Treat any appendix finding that has
> not been independently confirmed as provisional** — `appendix-physics.md`'s decomposition numbers in
> particular have had no second pass.

## 4. The rule that governs this directory

`docs/centrifugal/37-hecc-vaneless-acquisition.md` — written **before** the data arrived, in genuine
ignorance — ends:

> **NOTHING IS ADOPTED. NOTHING IS TUNED. NO MODEL HAS BEEN RUN AGAINST ANY NUMBER IN THIS DOCUMENT.**

That still holds. **No model has been run against this archive.** The order of work is:

1. Verify the anchor (`01`) — it may already be wrong, and everything rests on it.
2. Pre-register (`03`) — predictions and thresholds committed **before** the first solve.
3. Run.
4. Report, including against ourselves.

**The physically-correct changes available here point at the zero crossing.** HECC's model PR is
**high**; as-manufactured geometry, real clearance and real blockage all push PR **down**. A change
whose sign you can predict before you turn the knob is not exonerated by having a physical
justification. That is why `03` exists and why it is signed before, not after.
