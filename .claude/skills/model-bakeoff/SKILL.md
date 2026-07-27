---
name: model-bakeoff
description: Validate a component by COMPARING published candidate models against a measured component-level quantity, then testing the winner on held-out machines. Use when asked to validate or improve a loss model, choose between correlations or published laws, fix a component the model gets wrong, or when a first-shot model is falsified and the question is "what actually works best". Also use when asked which correlation to use, whether a change counts as tuning or selection, whether a result is overfitting, or what to do once a winner has been picked.
---

# Model bake-off — validation by selection, not by scoring one guess

**Scoring a single first-shot model tells you the first shot was wrong. That is not validation, it
is a null result you already expected.** Validating an engineering model means: run the published
alternatives against a measurement, find which works, then show the choice survives on machines and
settings that did not pick it.

This skill exists because the project's anti-overfitting doctrine was being applied so broadly that
it forbade **model selection** as well as **coefficient tuning** — and those are not the same act.

---

## 0. FIRST: classify what you are about to change. Three categories, never conflated.

| # | category | example | permitted? |
|---|---|---|---|
| **1** | **DEFECT** — the code does not implement what it claims | continuity bracketed on an exit annulus 4.11× larger than the geometric throat, while `throat_area` sits populated and unread | **YES, freely.** Not model selection. No coefficient involved. Fix it, snapshot before/after. |
| **2** | **SELECTION among PUBLISHED models** — swapping one closed-form, fully-published model for another | Lieblein `Df` cascade → Galvas `Cp**`(M_th, blockage, AR) table | **YES, under §2–§6 below.** Adds ZERO free parameters. |
| **3** | **COEFFICIENT TUNING** — moving a number to close a residual | raising `f_inc` until the 70 % line droops | **NO. `docs/DO-NOT-FIT.md`.** |

> **The test that separates 2 from 3:** *does the candidate add an adjustable degree of freedom?* A
> published model with published coefficients adds none — you are choosing between fixed objects, not
> sliding a knob. If you find yourself picking a *value*, you are in category 3. Stop.

**A category-1 defect is not a licence to also do category 3 in the same commit.** One commit, one
category.

**Before classifying something as a DEFECT, check whether the fix is a PUBLISHED LAW.** A category-1
fix writes *some* formula into the code; ask where that formula comes from before calling the change
novel or mechanical. If it has a source, the code owes it a citation — and if a published
*alternative* to your fix exists, choosing between them is category-2 selection and owes §2–§6.
→ `references/worked-cases.md` for the case where this was missed and a candidate silently collapsed
into the incumbent.

---

## 1. Enumerate the candidates BEFORE running anything

**OPEN EVERY SOURCE FIRST. Holding a paper is not reading it, and a title is not a method.** Freeze
the table only after each source has been read to the point where you could implement it. **Expect
the table to SHRINK** — opening the papers is what removes candidates, and that is the honest state
arriving early rather than late.

A candidate qualifies only if the source supplies **all four**:

1. **the equation or table**, transcribed from a source that has been *opened*;
2. **its coefficients, published**, with author/year/equation or listing page;
3. **a stated validity range** — and whether our operating point is inside it. Outside is an ERROR,
   not an extrapolation, and must be declared, not quietly crossed;
4. **something reproducible as a test** — a worked example, a tabulated case, or an analytic limit.

A candidate failing any of the four is **reported as blocked, with the reason**, and does not
silently vanish from the table. (e.g. *"Gong 2014 Eq. 29 — `C_3S` is never defined in the paper; not
implementable as published."*)

**Always include the incumbent as a candidate.** It is the control. Without it you cannot say the
change helped.

### 1a. TWO COLUMNS: models to run, and predictions to test

A source with **no equation** cannot be a candidate — but it is not therefore worthless. If it makes
a **falsifiable qualitative claim**, it belongs in a second column and gets tested on data, never
scored on the numeric metric.

**Keep the columns apart.** A prediction scored on the model metric becomes a model nobody
implemented; a model tested only qualitatively escapes the metric it was supposed to face.
→ `references/worked-cases.md` for a paper that supplied no equations and still decided the question.

### 1b. When a transcribed digit is disputed, THE SCAN DECIDES

Tabulated coefficients get read off scans and OCR mangles them. Resolving the ambiguity with a
plausibility argument — monotonicity, smoothness, a uniform step — is fitting, performed where no
reviewer looks. Render the page, magnify, read the glyph; if the scan disagrees with the argument,
the scan wins, and the anomaly gets documented rather than smoothed.
→ Full procedure and worked case: `references/transcribing-coefficients.md`.

---

## 2. Declare the selection metric BEFORE you look at any result

Write it down, with the reason. Two rules:

- **Select on the COMPONENT-LEVEL measurement, not the stage-level one.** A stage number is
  contaminated by every component upstream, so selecting on it picks the candidate that best
  *cancels other errors*. That is fitting through a side channel.
- **State the band, and state it against the data's own reproducibility.** If the measured channel's
  campaign-to-campaign spread is 4.9 %, a 3 % agreement means nothing. **A band chosen after seeing
  the scatter is not a band.**

---

## 3. Implement each candidate as a SEPARATE, NAMED object

Follow the existing pattern in `turbodesign/centrifugal/candidates.py`:

- a new class per candidate, **never an edit to the frozen incumbent**;
- its constants declared in `coefficients.CANDIDATES`, kept separate from `FROZEN`;
- a test per candidate reproducing **its own source's** worked example or analytic limit;
- a docstring citing author, year, equation/page, **and the stated validity range**.

The incumbent stays byte-identical. If it changes, the control is gone.

(Implementing one correlation correctly — internal vs parasitic, citation, range guard — is the
`add-loss-model` skill. This section covers only what selection adds on top.)

---

## 4. Run ALL candidates. Report ALL candidates.

```
uv run python my_scripts/map_tracker.py --append --note "<candidate name>"
```

- **Every candidate gets a row in the results table, including the losers.** "Tried four, reported
  the best one" is silent multiple comparison — it is how a bake-off decays into fitting. The count
  of candidates tried is part of the result.
- **Report the metric you declared in §2**, not one chosen afterwards because it looks better.
- **Snapshot the map before and after** so the movement is visible and dated.

---

## 5. Selection CONSUMES the data it selected on

This is the step that makes the answer mean something, and it is not optional.

- Whatever case you selected on becomes **training data, permanently.** Declare it.
- The claim must then be re-tested on data that **did not participate in the choice**: other speed
  lines, other builds/configurations, and **other machines**.
- **Same coefficient set everywhere. No per-machine retuning.** A candidate that wins on one machine
  and needs different numbers on the next is a per-machine fit; say so in those words and report it
  as a failure of transfer, not as a success with a caveat.
- If the held-out test fails, **the winner does not get promoted.** Report the split.

---

## 6. Write it up so the selection is visible

The write-up must contain, explicitly:

- the **full candidate list**, winners and losers and blocked-with-reason;
- the **metric and band, declared in advance**, and the date/commit at which they were;
- **which data selected the winner** and which data tested it;
- the **before/after map snapshots**;
- anything the measurement **cannot** do (e.g. a pressure-only station is not an energy balance;
  dense-tap scatter is distortion a meanline cannot reproduce by construction, never model error).

**A null is a result.** "All four candidates fail, and no published law covers this operating range"
is publishable and is the honest outcome when it is the true one.

---

## Checklist

- [ ] Classified the change: defect / published-model selection / coefficient tuning
- [ ] Checked whether the "defect fix" writes a published law that owes a citation
- [ ] Candidate list written down **before** running, incumbent included as control
- [ ] Each candidate has equation + published coefficients + stated range + a test
- [ ] Blocked candidates recorded with the reason
- [ ] Selection metric + band declared **in advance**, component-level, vs data reproducibility
- [ ] Each candidate a new named object; incumbent byte-identical
- [ ] All candidates run; **all** reported, including losers
- [ ] Map snapshot before and after
- [ ] Training data declared; winner re-tested on held-out speed lines / builds / machines
- [ ] One coefficient set across all machines — no per-machine retuning
- [ ] Repo hygiene gates in CLAUDE.md cleared (`git diff --stat turbodesign/` empty; ruff scoped)
