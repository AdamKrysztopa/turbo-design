# M4 — The Fourth Machine: breaking the sign-split confound

> ## ✅ EXECUTED — TERMINAL (archived 2026-07-23)
>
> **M4 reached its documented terminal state via the STOP branch (M4-2): the de-confounding
> machine is not accessible with adequate provenance.** The three execution steps are recorded in
> `docs/new-nasa-data/findings/`: **21** (M4-0 acceptance gate), **22** (M4-1 candidate search),
> **23** (M4-2 triage → STOP / terminal ceiling). M4-3/4/5 were correctly *not* run — the STOP
> condition fired. The outcome is folded into the v2 C2 companion (§"The fourth machine").
>
> **2026-07-23 re-search (this archive).** A broader sweep — re-centred on the **vaned-diffuser
> matching** failure and explicitly non-US — **re-confirmed the ceiling** (no new machine clears all
> four gates in an empty quadrant) and captured what it *did* find into the consolidated store
> `data/experiments/` (roster `index.yaml`, notes `datasets/`, plan `BAKEOFF-PLAN.md`):
> - **Acquirable leads** (not license-gated) now recorded, none yet clearing the gates: Q_A **Creare
>   8:1** (aero-performance volume unlocated — provenance trap), Q_B **Khoshkalam turbocharger**
>   (no uncertainty band), and the **Japanese Kyushu/Hitachi** vaned-diffuser tradition
>   (Hayami 1990, Yoshinaga 1980, Senoo 1983).
> - **The pivot that supersedes "wait for a fourth machine":** the open MIT/Deniz **component-level**
>   diffuser data (`Cp = f(inlet angle)`, with a band) lets the matching model be repaired and tested
>   *directly*, without a de-confounding machine. That work is tracked in `data/experiments/BAKEOFF-PLAN.md`.
>
> The leads live in `data/experiments/`, so archiving this plan buries nothing. The **integrity
> verdict is unchanged**: the class↔PR/Mach confound cannot be broken with data obtainable under this
> programme's rules — a declared limit, not a failure to tune away.
>
> *Original plan text preserved below for the record.*

**Status: PLAN — not started (SUPERSEDED — see terminal banner above).** This is the one outstanding
*validation* leg of the centrifugal programme (the "can we actually improve the result?" track).
Grounded 2026-07-18 against the current tree. It is written to be executed from **a clean session**
with no other context.

> **Read first:** "improving the results" is downstream of *attribution*. The model is FALSIFIED on
> the map under one coefficient set, and that is the result. You cannot honestly improve agreement
> until you can attribute the residual to a mechanism — and you cannot attribute it without breaking
> the confound below. Breaking the confound needs a **fourth machine we do not hold.** Everything
> here is that search. It may terminate in "not found", which is a legitimate, publishable outcome —
> **not** a licence to lower the gates until a candidate squeezes through.

---

## Master sequence — M4 is step 1 of 3 (set 2026-07-18)

The programme now runs strictly in this order:

1. **Finish all studies & validation → execute M4 (this doc)** to its **terminal state**: either a
   de-confounding *scored* result, or the documented *"de-confounding machine not accessible"*
   finding. Validation is not "finished" until M4 concludes one way or the other.
2. **Archive v1 documentation** — freeze the current `docs/paper/` manuscript as `docs/paper/v1/`
   (`docs/paper/PAPERS-V2-PLAN.md` §3).
3. **Organize & write v2** — the **updated base** (`docs/paper/tex` machinery + regenerated numbers)
   plus the **two new papers** (A: modelling + validation; B: design tutorial), with the completed
   validation **including M4's outcome** folded in.

**v2 does not begin until M4 reaches its terminal state.** Each step is fired in a **clean session**
from its plan doc.

---

## 0. The signed errors (established; cite, do not re-type as a "result")

One coefficient set, all machines, no per-machine retuning. Current signed stage-PR errors
(sources: `docs/centrifugal/46-r12-result.md`, `docs/paper/CURRENT-NUMBERS.md` — **regenerate, never
recall**):

| machine | signed stage-PR error |
|---|---|
| Eckardt Rotor O | **−2.73 %** |
| NASA HECC | **+2.59 %** (post-W3c-F1 vaned chord; was +1.94 % post-P4 bend, +2.05 % before that) |
| NASA CC3 | **+15.52 %** (and CC3 **can only fail or be inconclusive — never pass**, `docs/DO-NOT-FIT.md` §1c) |

They do not share a sign or a magnitude. The residual is **structural**. `R12`
(`docs/centrifugal/46-r12-result.md`) already **refuted slip** as the cause — 3-for-3 sign flip
present, but on Eckardt it dies inside its own ±0.0316 band and no admissible slip model beats the
frozen one. **Do not relitigate slip.**

## 1. The design space (the confound)

The three machines lock **blade class** and **PR / Mach / Aungier-validity-range** together —
they never vary independently:

| machine | class | PR | Mach / Aungier range | loading ψ |
|---|---|---|---|---|
| Eckardt Rotor O | splitter-free (20 blades) | ~2.1 | low / **inside** PR≤3.5 | low |
| NASA HECC | splittered 15+15 | 4.68 | high / **outside** | 0.81 |
| NASA CC3 | splittered 15+15 | 4.0 | high / **outside** | 0.60 |

Sources: `CLAUDE.md:132–136`, `docs/centrifugal/STATUS.md:42–44`, the validation-matrix content now
in `docs/paper/v1/tex/companions/C2-experiments/`. Note HECC vs CC3 already isolate **loading**
(same tip speed 492 m/s, same rpm, same r₂; only ψ differs). The remaining **locked cut** is
**class ↔ PR/Mach/range**: Eckardt (splitter-free / low-PR / low-Mach / in-range) sits alone against
{HECC, CC3} (splittered / high-PR / out-of-range) on *every* axis at once.

**The two empty cells that break the cut** (fill EITHER):

- **Q_A = splitter-free AND high-PR** (out-of-range), or
- **Q_B = splittered AND low-PR** (in-range).

Filling either isolates class from compressibility — it tells you whether the residual tracks
*blades/splitters* or *PR/Mach/Aungier-range*.

## 2. Candidate roster — and why none held today fits

Verbatim causes from `docs/DO-NOT-FIT.md` §1f (`:83–89`).

| machine | why it "cannot run" today | acquirable vs structural | quadrant / verdict |
|---|---|---|---|
| **LSCC** | design table only; "no measured value exists to score against" (would need TM-105339 or Wood/Adam/Buggele 1983) | **DATA-ACQUIRABLE** | splitter-free + very-low-PR (~1.13) — **Eckardt's own quadrant**; varies no new axis |
| **Eckardt Rotor A** | "no measured PR, η or map in any held source" — data is in a paywalled 1979/80 ASME paper | **DATA-ACQUIRABLE** | same rig as Rotor O with 30° backsweep — isolates **loading/backsweep only**; still splitter-free/low-PR/in-range |
| **LUT** | headline is total-to-STATIC past a volute (no volute model in code); the TT value "is physically taken and NEVER PRINTED"; six geometry inputs would be invented | **STRUCTURAL today** (unprinted data + missing model capability) | not scoreable today |
| **SRV2 (Krain)** | no stated uncertainty; no inlet P₀/T₀ in any held source; transonic inducer with no validated shock/choke path; source verdict: **"would confound, not discriminate"** | **MIXED / mostly STRUCTURAL** | splittered + PR 6.2 + transonic — moves class/PR/Mach all at once, further out |

**Conclusion:** the de-confounding machine (Q_A or Q_B) is **not among the known candidates**. LSCC and
Eckardt Rotor A reinforce Eckardt's leg; SRV2 confounds further and lacks a code path; LUT is
unscoreable today. So M4 is genuinely a **search**, not a "run the next fixture" task.

## 3. The plan

- **M4-0 · Specify the target.** Write the acceptance gate: sits in Q_A or Q_B; **measured** total-to-
  total PR *and* η (not a design table — the LSCC trap); **traceable** geometry (blade angles, radii,
  clearance — not invented, the SRV2/LUT trap); a **real uncertainty band** (not scaled — the CC3
  trap); **inside code capability** (no volute-only measurement; a validated path for its Mach regime).
- **M4-1 · Literature search** (deep, sourced; the `deep-research` skill fits). Sweep for a centrifugal
  stage in Q_A or Q_B with measured integral performance + geometry + uncertainty. Pools: the NASA TM
  series (HECC/CC3/LSCC lineage), Eckardt family, Krain/SRV, university rigs (Aachen, Whittle, …),
  ERCOFTAC / open ASME/IGTI datasets. Deliverable: a ranked candidate table with each machine's
  4-axis coordinates and data-availability.
- **M4-2 · DO-NOT-FIT triage → pick one, or STOP.** Run every candidate through the §1/§2 gates
  (measured? traceable? scoreable? in-capability?). Pick the single best that needs **no new model
  capability**. **STOP condition:** if nothing clears the gates, the deliverable is the finding
  *"the de-confounding machine is not accessible with adequate provenance"* — the sign-split ceiling
  is confirmed structural and unbreakable with available data. Terminal and publishable. **Do not
  lower the gates.**
- **M4-3 · Acquire + provision** (only if M4-2 selects one). Obtain the data (request / ILL /
  purchase the paywalled paper). Build a driver mirroring `my_scripts/eckardt_stage.py` /
  `hecc_stage.py`; SI at the I/O boundary; geometry cited to source; an independent oracle
  cross-check. Any capability the machine needs (a **sourced** volute model, a **validated** shock/
  choke path) is its **own** sub-project with its own worked-example test — never a knob added to
  close a gap.
- **M4-4 · Pre-register the prediction** (signed, *before* the solve; mirror
  `docs/plans/_executed/03-prereg-r13.md`). Commit, in ignorance, what the **frozen** set predicts,
  and what each outcome *means*: if the new machine's error groups with **same-class** machines
  regardless of PR → residual is a **blade-class/splitter** effect; if it groups with **same-PR/Mach**
  machines regardless of class → residual is a **compressibility / validity-range** effect. Declare
  **leave-one-out train/test** up front: this is a **pure test point**; the frozen set stays frozen;
  if anyone fits to it, it leaves the test set. Lock an outcome table.
- **M4-5 · Run once, score, fold into the verdict.** Update the sign-split to whatever survives;
  report failure if it fails.

## 4. Integrity rules (carried, non-negotiable)

One coefficient set, all machines, no per-machine retuning (`CLAUDE.md`, `data/coefficients.md` §10).
Train/test declared in advance — **leave-one-out**; fitting on a machine removes it from the test set
(`docs/plans/06-campaign-design.md` §6 rule 2). Never fit to close a gap; **measured-
only, traceable-only, scoreable-only** (`docs/DO-NOT-FIT.md`). A correlation outside its fitted range
is an error, not an extrapolation. Slip is settled (R12). Nothing outward-facing ships without
explicit approval.

## 5. Relationship to the papers

Paper A (v2) cites M4 as **declared future work** — the named gap that would test the falsification
further. **M4 is a separate campaign; do not start it inside the paper-writing effort.** This document
is how that gap actually gets closed — or confirmed unclosable.

---

## Fire-prompts (continuity across context restarts)

**Continuity rule.** Every step in the programme is run in a fresh session. So **at the end of each
step, before you stop, emit a fenced copy-paste prompt for the *next* step** — one that orients a
context-free session: the branch, what just finished and *where its result is recorded*, which plan
doc to read, the exact next action, and the standing hard rules. **If a step's outcome changes the
next action, update the relevant fire-prompt below as part of finishing the step.**

### ▶ Start / resume Step 1 (M4) — paste into a clean session

```
Continue the centrifugal programme on branch feat/nasa-hecc. The HECC archive campaign (P0–P6)
is closed and committed. Work the "next programme".

Read first, in order:
  1. docs/plans/README.md  → "Beyond P6 — the next programme" (master sequence).
  2. docs/plans/M4-fourth-machine.md  → the step to execute.

Execute STEP 1 ONLY: M4, the fourth machine. Do NOT touch the v2 papers (gated on M4 finishing).
Begin at M4-0 (write the acceptance gate: quadrant Q_A splitter-free+high-PR OR Q_B splittered+
low-PR; measured/traceable/scoreable/in-capability) and M4-1 (literature search for a machine in
that empty quadrant; use the deep-research skill). Deliver a ranked candidate table (each machine's
class/PR/Mach/Aungier-range coordinates + data availability), then STOP and show me before M4-2.

Hard rules (CLAUDE.md / docs/DO-NOT-FIT.md): one coefficient set, no per-machine retuning; never fit
to close a gap; never un-falsify (HECC leg SUSPENDED); measured/traceable/scoreable-only; a
correlation outside its range is an error; never type a number; don't touch upstream turbodesign/
outside centrifugal/; scope ruff to `my_scripts tests`; R12 already refuted slip. Pre-register any
prediction (signed, blind); leave-one-out train/test. Nothing committed/pushed/outward-facing without
my approval. "not found" at M4-2 is a legitimate terminal result — do not lower the gates.

At the end of this step, emit the next-step fire-prompt per the continuity rule.
```

### ▶ When M4 reaches its terminal state → hand off to v2

M4 is done when M4-2 selects a machine and M4-3..5 score it, **or** M4-2 concludes the ceiling
("no accessible fourth machine"). Record the outcome in a new `../new-nasa-data/findings/` result doc. Then **emit
the v2 kickoff fire-prompt**, which lives at the tail of **`../paper/PAPERS-V2-PLAN.md`**
("Fire-prompts"). v2 must fold M4's recorded outcome in.
