# The NASA HECC Data Archive — what arrived, what we did, and what still needs checking

**Date opened:** 2026-07-17 · **Last reconciled:** 2026-07-18 (end of P4)
**Branch:** `feat/nasa-hecc` (the research branch — drivers, preregs, coefficient ledger,
`docs/paper/CURRENT-NUMBERS.md`).
**Location:** `data/NASA-HECC-Data-Archive/` — 226 files, 180 MB. **Tracked: NO** (`.git/info/exclude`,
pattern `data/`). The *derived* numbers reach the paper; the archive itself never does.

> **Newcomer, start here:** read this section, then §5 (where we stand: done vs open), then the two
> result docs `11-p3-baseline-result.md` and `13-p4-er13c-result.md`. Everything else is support.

---

## 1. What this is

**This archive is the answer to an email we sent** (`docs/centrifugal/08-email-nasa-hecc-archive-sent.md`):
we asked NASA GRC for the **as-manufactured impeller coordinates** and the **vaneless diffuser data
set**, because the only way to validate the impeller *in isolation* is the vaneless build (same
impeller, diffuser swapped). Both arrived. That reasoning governs this directory.

## 2. The one-line summary

> **This is not the fourth machine. It cannot de-confound the paper.** It *localises* the residual to
> the **vaned diffuser** (P3: O1), and it converts three plot-readings into instrument readings — which
> makes every test **harder**, not easier. P4 adds the **vaned-vs-vaneless differential** (E-R13c): the
> model gets the delta wrong **in the diffuser-shaped direction** with the impeller right — the same
> O1, independently.

Breaking the confound still needs a **fourth machine we do not hold** (`02-what-it-cannot-do.md`). The
archive is *more HECC*: not one confounded variable (machine class, Mach, loading, Aungier's range)
moves.

## 3. The phase map — P0 → P6

Named phases from `06-campaign-design.md`, strictly sequential. Status as of 2026-07-18:

| phase | what | status | result doc |
|---|---|---|---|
| **P0 PROVENANCE** | anchor is MEASURED; DI-vs-AM geometry is a real cross-thermal-state CFD effect ≈ 2.3 % of stage PR | ✅ **done — G0 closed AGAINST us; falsification leg SUSPENDED** | `05-phase0-geometry-verdict.md` |
| **P1 INPUTS** | the four input upgrades, decided as a block, on physics | ✅ **done — verdict: the block makes us look worse, adopted anyway** | `07-p1-inputs-verdict.md` |
| **P2 INSTRUMENT** | fix the driver, account convergence; found + fixed the flow-convention bug | ✅ **done — 574/574 converge** | `08-design-space.md`, `09-p2a-plan.md` |
| **P3 BASELINE** | first shot, as-is; anchor k-σ; decomposition; clearance slope | ✅ **done — anchor falsified −2.05 % (12.8 σ); O1; D3** | `10-`, `11-p3-baseline-result.md` |
| **P4 VANELESS** | 90° bend model → vaneless stage runnable → E-R13c differential | ✅ **done — bend built+validated; 574/574; delta ×1.4, O1 corroborated** | `13-p4-er13c-result.md` |
| **P5 STUDIES** | clearance sweep write-up (E-R13d), seal-ΔP, TD00-vs-TD01 inlet, "how every config was modelled" table (`IDEAS.md` I1) | ⏳ **open** | — |
| **P6 VERDICT** | fold into the second paper; withdraw the sign-split to whatever survives | ⏳ **open** | `04-paper-outline.md` |

## 4. The documents

| file | what it is | status |
|---|---|---|
| `00-what-arrived.md` | Inventory: the sweeps, the channel dictionary, the traps. | drafted |
| `01-integrity-findings.md` | What the archive says about work we shipped. **F2 CLOSED — anchor MEASURED.** | drafted |
| `02-what-it-cannot-do.md` | The confound, the overfitting surface, the pre-refutation. | drafted |
| `03-prereg-r13.md` | **The pre-registration — SIGNED 2026-07-17.** E-R13a/b/c/d. | **signed** |
| `04-paper-outline.md` | The short second paper: assumed / now / changed / impact. | skeleton (P6) |
| `05-phase0-geometry-verdict.md` | **G0.** DI-vs-AM is cross-thermal-state; ~81 % genuine ≈ 2.3 % of PR. | **RESOLVED** |
| `06-campaign-design.md` | The campaign + scorecard design; the P0→P6 phase names. | approved |
| `07-p1-inputs-verdict.md` | **P1.** The input block — adopted; it makes the model look worse. | done |
| `08-design-space.md` | 574 rows, 511 physical points; the steady-state / campaign-segmentation rule. | done |
| `09-p2a-plan.md` | P2a case matrix + driver plan. | done |
| `10-p3-validation-plan.md` | P3 plan (what P3 would score). | done |
| `11-p3-baseline-result.md` | **P3 RESULT.** Anchor −2.05 % (12.8 σ); O1 diffuser; D3 clearance. | **result** |
| `12-station-map.md` | Rig stations ↔ model stations; the inlet-scaling convention. | done |
| `13-p4-er13c-result.md` | **P4 RESULT.** Bend model; vaneless runnable; E-R13c delta ×1.4, O1. | **result** |
| `IDEAS.md` | Forward backlog (I1: the "how every config was modelled" table, for P5/P6). | living |
| `appendix-*.md` | Specialist reports, verbatim. **Raw — not all correct** (two findings were refuted on a second pass). Treat unconfirmed appendix findings as provisional. | verbatim |

## 5. Where we stand — DONE vs OPEN

**DONE (P0–P4):** the anchor is measured and the model is **falsified** at it (−2.05 %→−1.94 % after the
P4 bend, still ~12 σ); the residual is **localised to the vaned diffuser** (O1), corroborated twice (P3
decomposition + P4 differential); clearance sensitivity is ~half measured (D3); the 90° bend model
exists, is sourced and independently validated; the vaneless stage is runnable and **574/574 archive
cases converge** for every build.

**OPEN — what a newcomer should still check:**

- **(a) TTR channels have a definitional −1.0 offset — CONFIRMED, not yet fixed.** The archive `TTR70`
  is a temperature **rise** ratio (≈0.55); the model reports the full ratio `T07/T00` (≈1.55). The
  one-line fix is to report `T0_exit/T0_in − 1` in `scorecard_data.py::_model_ttr30/_model_ttr70`. It
  is **diagnostic-only** (TTR carries no band and is never scored), so it does not touch any result —
  but the scorecard's TTR panel is meaningless until fixed. **Deferred to P5.**
- **(b) E-R13a map extraction still flagged.** `data/hecc/map_vaned.csv` (20 digitised rows) has **5
  `my_scripts` consumers** — the prereg's premise "zero code reads it" is **false**, so a mechanical
  replace risks breaking them. Needs a **compatibility pass** before swapping. Not rushed
  (`03-prereg-r13.md` E-R13a, `11-p3-baseline-result.md` §5).
- **(c) `docs/DO-NOT-FIT.md` — RESOLVED.** It **exists and is tracked** (written during P0–P3; the
  CLAUDE.md/P4-prompt claim that it "never existed" is **stale**). P4 appended rule 8 (the bend
  curvature loss). `docs/SOURCES.md`'s citation is now honest.
- **(d) Cross-section absolute pressures are rig-inlet-scaled — by design, note it.** Under the
  corrected convention the model runs at standard-day inlet while the rig ran at its own reduced
  plenum, so absolute P03/P07 are shown as `P00_rig × (model PR)` (exact, convention-agnostic; ratios
  need no scaling). This is a **display convention, not an error** (`12-station-map.md`,
  `scorecard_data.py` `_p_scale`).
- **(e) P4's own open edges.** The E-R13c delta **magnitude** is sensitive to the bend arc length
  (×1.0–1.7 over the plausible range; direction robust) — reported as a limit, not a k-σ. The bend's
  **curvature/secondary-flow loss is omitted** (un-held Aungier 1993) — friction-only lower bound. The
  **transition-duct (TD00/TD01) inlet is not modelled** (S-duct upstream of the impeller eye); tduct
  configs reuse the shared downstream chain, a documented limitation (`13-p4-er13c-result.md` §3–5).

## 6. The rule that governs this directory

**One coefficient set. All machines. No per-machine retuning.** Predictions and thresholds are
committed **before** the solve (`03-prereg-r13.md`, signed). Failures are **reported, never tuned
away** — the falsification is the result. The full register of what must never be fitted is
`docs/DO-NOT-FIT.md`. **HECC's falsification leg remains SUSPENDED** (G0, input-side): P0–P4 localise
and corroborate; they do not re-open the sign-split claim.
