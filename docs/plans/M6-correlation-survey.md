# M6 — The Correlation Survey: which published law best matches each hardware, and *why*

**Status: PLAN — not started. Grounded 2026-07-23.** The next programme step after M5 (the MIT
vaned-diffuser leg, which returned a **double null**: no single published recovery law both reaches
the MIT component band and transfers to the HECC stage — because component and stage demand opposite
corrections). M5 asked *"does one correlation fit all?"* and answered *no*. **M6 asks the inverted,
more useful question: let each machine choose its own best-matching published set — then look at
what the winners share as a function of hardware and as-tested conditions, understand why, and write
the recommendation.**

> **The reframe, stated once.** The one-coefficient-set doctrine is what we *test against*, not what
> we assume. M6 deliberately lets the selection be per-machine — which **is** fitting-through-
> selection — and then earns it back (or does not) at the cross-machine step. The per-machine best
> fit is the DIAGNOSTIC; the shared structure across winners is the RESULT and the recommendation.
> If nothing is shared, that is the null and we say so.

Home: the papers. The v2 master already carries `03-correlations-and-physics` and
`09-summary-and-recommendations`; v3 carries the C2/C4/C5 companions. M6 produces **C6 — The
Recommendation** and feeds those master sections.

---

## 0. Principles carried (CLAUDE.md / docs/DO-NOT-FIT.md / `model-bakeoff`)

- **Selection among PUBLISHED models is category-2** (`model-bakeoff` §0): zero free parameters. We
  choose between fixed, published objects with their published coefficients — never tune a number.
  Picking a *value* is category-3 and forbidden.
- **Open every source first** (`model-bakeoff` §1). A correlation qualifies only with equation +
  published coefficients + a stated validity range + a reproducible test. Blocked → recorded with
  the reason, never dropped. **Expect the shelf to shrink** — that shrinks the search for free.
- **Select on the COMPONENT measurement where one exists** (§2); a stage number is
  impeller-contaminated. Report the metric against the data's own reproducibility band.
- **Report ALL candidates, winners and losers** (§4): the count tried is part of the result.
  Reporting only the winner is silent multiple comparison — how a survey decays into fitting.
- **Leave-one-out across machines** (§5): a correlation that wins on machine A is re-tested on
  machine B; a winner that needs a different set per machine is a per-machine fit — reported as a
  failure of transfer. **A null is a result.**
- **`turbodesign/` frozen except new candidate objects** — every candidate is a separate named
  object (the `VanedDiffuserGalvas` pattern), constants in `coefficients.CANDIDATES` (never
  `FROZEN`). `git diff --stat turbodesign/` shows only the candidate files. **Never type a number**
  (generated macros). R12 refuted slip — not relitigated.

---

## 1. The machines and the confound they must break

The held, scoreable set (their scorecards exist as of M5):

| machine | class | diffuser | Aungier range | band | measurand |
|---------|-------|----------|---------------|------|-----------|
| **Eckardt O** | splitter-free, 0° backsweep | vaneless | inside (PR≤3.5) | ✓ (±1.5%, no k) | impeller PR |
| **HECC vaned** | splittered 15+15 | vaned | outside | ✓ (design pt) | stage TPR70 |
| **HECC vaneless** | splittered 15+15 | vaneless | outside | diag | vaned−vaneless Δ |
| **CC3** | splittered 15+15 | vaneless | outside | ✗ (scaled) | impeller PR (diagnostic only) |
| **MIT component** | vaned-diffuser rig | vaned | — | ✓ (α_crit ±0.5°) | component Cp(α) |

The confound M5 named: **class × Mach × loading × Aungier-range are all tangled** across these. M6
does not pretend to break it with the held set alone — it maps what the winners share *given* the
confound, and states which axis the recommendation is (and is not) resolved on. A fourth de-confounding
machine remains an acquisition (M4's terminal finding); M6 is what we do with what we hold.

---

## 2. The correlation library (the literature survey)

One shelf per loss element; each holds the published alternatives, surveyed under §0 discipline
(open the source, blocked-with-reason). **Illustrative, not final — the survey freezes the shelf,
and it will shrink.** The incumbent (D0's choice) is always the control on each shelf.

| element | incumbent (D0) | published alternatives to survey | note |
|---------|----------------|-----------------------------------|------|
| slip | Wiesner | Stanitz, Qiu, Busemann/Aungier | R12 refuted slip as the *residual's* cause; still a shelf |
| impeller incidence | (current) | Aungier, Conrad, Galvas | |
| blade loading | Lieblein Df | Coppage, Aungier | dominant diffuser term too |
| skin friction | (current) | Aungier, Jansen | |
| tip clearance | Jansen | Aungier, Pampreen | parasitic-adjacent |
| disk friction | (current) | Daily–Nece, Aungier | parasitic |
| recirculation | (current) | Oh/Coppage, Aungier | parasitic (already in CANDIDATES) |
| vaneless diffuser | (current) | Stanitz, Aungier 1993 | |
| **vaned recovery** | annulus (D0) | **Galvas Cp\*\*** (built), Aungier, Runstadler–Dean | M5's locus; D-GAL already implemented |
| vaned/throat choke | Aungier-onset | Galvas throat (built), Dixon | choke test held common |

**Deliverable of the survey:** `data/experiments/CORRELATION-LIBRARY.md` — per element, each
candidate's status (implementable-held / blocked-with-reason), its equation source, published
coefficients, validity range, and the reproducing test. This is the model-bakeoff §1 table, per
element, done once.

---

## 3. The search — A-spine ordered by C (per machine)

For each machine `M`, against `M`'s own measured data + as-tested conditions:

1. **Sensitivity rank (C).** Perturb each element (incumbent → each of its candidates, or a bracket)
   and rank elements by how much they move `M`'s residual. Freeze the insensitive ones; they cannot
   earn a place in the recommendation for `M`. (We already know the vaned diffuser dominates HECC.)
2. **Greedy sweep (A).** From the frozen incumbent, sweep each *sensitive* element's candidates one
   at a time. **Record every candidate's marginal effect** (Δ residual vs band), not just the best.
   Pick the best per element.
3. **Assemble + interaction check.** Build `M`'s winning set. Verify it end-to-end. Then a *targeted*
   full-grid over only the 2–3 elements that individually mattered (B, but tiny) to catch interaction
   the greedy pass missed. Record the assembled set + its residual + the count of sets tried.

Output per machine: a ranked marginal table (every candidate), the winning set, and the honest
residual against the band — or "no candidate beats the incumbent within the band" (a per-machine
null).

---

## 4. The payoff — cross-machine clustering, then *why*

1. **Cluster.** Lay the winning sets side by side: Eckardt→X, HECC→Y, CC3→Z, MIT→W. Do the winners
   cluster by a hardware/condition variable (class, diffuser type, throat Mach, Aungier-range)?
2. **Leave-one-out.** A correlation that wins on `M_A` is applied to `M_B` of the *same* putative
   class, frozen. It clusters only if it transfers.
3. **Understand why.** For each surviving winner, tie the win to its **derivation**: the regime it was
   fitted for, its published validity range, and where `M`'s hardware + conditions sit relative to it
   (e.g. "Galvas Cp\*\* wins where throat Mach and AR sit inside its square-throat fit; the annulus
   model ignores the channel AR"). The clustering variable is the recommendation's index.
4. **Recommend, or null.** Either an **architecture→correlation map** with a stated validity envelope,
   or the honest report that winners share no structure (per-machine overfitting, no transferable
   recommendation) — which is itself a publishable result and a bound on what the held set can decide.

---

## 5. Mechanics (reuse the proven M5 pattern)

- **Candidate registry per element.** Extend the `diffusion_candidates.py` / `VanedDiffuserGalvas`
  pattern: new `*_candidates.py` per element (e.g. `slip_candidates.py`, `impeller_candidates.py`),
  **one named object per correlation**, constants in `coefficients.CANDIDATES`, **one test per
  candidate reproducing its own source's worked example** (`add-loss-model` discipline). Incumbents
  stay byte-identical.
- **Drivers** (read-only/exploratory, `my_scripts/`): a per-machine search driver
  (`correlation_search.py --machine M`: sensitivity → greedy → assemble → JSON) and a cross-machine
  analysis driver (`correlation_cluster.py`). Honesty contract identical to M5 (non-converged shows
  the solver exception; no-band machines are diagnostic-only).
- **Generated numbers → C6.** `c6_numbers_tex.py` → `c6-numbers.tex`, guarded by
  `test_c6_numbers_tex.py` and the paper-numbers guard. No hand-typed number.
- **`turbodesign/` frozen** except the new candidate objects (`git diff --stat turbodesign/` shows
  only `*_candidates.py` / `coefficients.py`).

---

## 6. Deliverable & done-definition

**C6 — The Recommendation** (`docs/paper/v3/tex/companions/C6-recommendation/`), mirroring C4/C5:
the per-machine winning sets (every candidate reported), the cross-machine clustering, each winner's
physical justification and validity envelope, and the architecture→correlation map — or the null.
Feeds the v2 master `03-correlations-and-physics` + `09-summary-and-recommendations`.

**Campaign done** = every held machine has a pre-registered per-machine search with all candidates
reported; the cross-machine clustering scored under leave-one-out; the winners explained from their
derivations; and the C6 recommendation (map or null) written with generated numbers. Gates:
`git diff --stat turbodesign/` shows only candidate files; `uv run pytest -q` green; numbers guards
green; `ruff` scoped to `my_scripts tests`. Nothing outward-facing without approval.

---

## 7. Sequencing — the order to fire

0. **SURVEY (Phase 0).** Build `CORRELATION-LIBRARY.md`: open every source per element, mark
   implementable-held / blocked-with-reason, transcribe equation + coefficients + range + a test.
   This decides the actual search space. **Pre-register** the library + search order before any run.
1. **PER-MACHINE SEARCH (Phase 1).** Start with the machine + element we have proven machinery for —
   the **vaned diffuser** (HECC vaned, MIT component; D-GAL already built) — then Eckardt O, CC3,
   HECC vaneless. Sensitivity → greedy → assemble; report all candidates.
2. **CROSS-MACHINE (Phase 2).** Cluster the winning sets; leave-one-out within class; explain the
   winners from their derivations.
3. **RECOMMEND (Phase 3).** Write C6 (map or null), generated numbers guarded; feed the master.

Leave-one-out is the spine: a set wins on its machine, and must transfer within its class to become a
recommendation. If it does not, that is reported as a per-machine fit.

---

## 8. Relationship to the other plans

- **M5** (`docs/plans/M5-validation-campaign.md`) — the vaned-diffuser leg whose double null motivates
  M6. M6 reuses M5's drivers, candidate objects (D-GAL) and companion pattern (C5→C6).
- **M4** (`_executed/`) — the de-confounding-machine search, terminal. M6 does not reopen it; it maps
  what the held set can decide *given* the confound M4 could not break.
- **The v2/v3 papers** — M6's C6 is the recommendation the modelling paper reports; it populates the
  master's correlations-and-physics and summary-and-recommendations sections.

---

## Fire-prompt — paste into a CLEAN session to launch M6

```
Continue the centrifugal programme on branch feat/nasa-hecc. M5 (the MIT vaned-diffuser leg) is
EXECUTED: it returned a DOUBLE NULL (findings 36-39, companion C5) -- no single published recovery
law both reaches the MIT component band and transfers to the HECC stage; component and stage demand
OPPOSITE corrections. Now run M6 -- THE CORRELATION SURVEY.

Read first: docs/plans/M6-correlation-survey.md (this plan); docs/paper/v3/tex/companions/C5-validation
(the double null); turbodesign/centrifugal/diffusion_candidates.py + coefficients.CANDIDATES (the
candidate-object pattern); my_scripts/mit_deniz_bakeoff.py + mit_deniz_transfer.py (the search/transfer
machinery to reuse).

The job: for each held machine, let it choose its BEST-matching published correlation set (analyze the
literature correlations, match hardware + as-tested conditions, find the best test-model match), then
look at what the winners SHARE vs hardware, UNDERSTAND WHY, and write the recommendation. Per-machine
best-fit is the DIAGNOSTIC; the cross-machine clustering is the RESULT.

STEP 0 -- SURVEY (gate). Build data/experiments/CORRELATION-LIBRARY.md: per loss element, every
published alternative with equation + coefficients + validity range + a reproducing test, marked
implementable-held / blocked-with-reason (model-bakeoff §1 -- open every source, expect the shelf to
shrink). Pre-register the library + search order (signed, blind) before any run. STOP and show me the
library before searching.

THEN: (1) per-machine search A-spine-ordered-by-C -- sensitivity rank -> greedy sweep each sensitive
element's candidates (report EVERY candidate's marginal effect, not just winners) -> assemble + a tiny
interaction grid; start with the vaned diffuser (HECC vaned, MIT), then Eckardt O, CC3, HECC vaneless.
(2) Cross-machine: cluster the winning sets, leave-one-out within class, explain winners from their
derivations. (3) C6 companion (map or null), numbers from a generated c6-numbers.tex guarded by a test.

HARD RULES: category-2 selection only (published models, zero free params -- NO coefficient tuning);
open every source, blocked-with-reason; report ALL candidates (count tried is the result); select on
the component measurement where it exists; CC3 diagnostic-only (no band); leave-one-out across machines;
a null is a result; never fit to close a gap; turbodesign/ frozen except new *_candidates.py; never
type a number (generated macros); scope ruff to my_scripts tests; R12 refuted slip. Nothing committed/
pushed/outward-facing without approval. Emit the next-step fire-prompt at each step's end.
```
