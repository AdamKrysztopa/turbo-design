# The NASA HECC Data Archive — what arrived, what we did, and what still needs checking

**Date opened:** 2026-07-17 · **Last reconciled:** 2026-07-18 (end of P4)
**Branch:** `feat/nasa-hecc` (the research branch — drivers, preregs, coefficient ledger,
`docs/paper/CURRENT-NUMBERS.md`).
**Location:** `data/NASA-HECC-Data-Archive/` — 226 files, 180 MB. **Tracked: NO** (`.git/info/exclude`,
pattern `data/`). The *derived* numbers reach the paper; the archive itself never does.

> **Newcomer, start here:** read this section, then §5 (where we stand: done vs open), then the two
> result docs `findings/11-p3-baseline-result.md` and `findings/13-p4-er13c-result.md`. Everything
> else is support.

> **Folder layout (added 2026-07-18).** The 32 support docs are bucketed into three subfolders:
> **`inputs/`** — what arrived + the raw material (inventory, design space, station map, geometry,
> sources, the P1-input probes); **`findings/`** — verdicts and results (integrity, G0/P1 verdicts,
> P3/P4 results, the arbiters, the audit); **`plans/`** — the pre-registration, campaign design,
> phase plans, paper outline, and the backlog. `README.md`, `scorecard.html`, and the `scorecard/`
> front-end stay at root (the scorecard's output path is hardcoded in `scorecard_bundle.py`).
> Cross-references are cited **by filename** throughout, so a bare `` `13-p4-er13c-result.md` `` still
> resolves — the tables below give each file's bucket.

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
| **P0 PROVENANCE** | anchor is MEASURED; DI-vs-AM geometry is a real cross-thermal-state CFD effect ≈ 2.3 % of stage PR | ✅ **done — G0 closed AGAINST us; falsification leg SUSPENDED** | `findings/05-phase0-geometry-verdict.md` |
| **P1 INPUTS** | the four input upgrades, decided as a block, on physics | ✅ **done — verdict: the block makes us look worse, adopted anyway** | `findings/07-p1-inputs-verdict.md` |
| **P2 INSTRUMENT** | fix the driver, account convergence; found + fixed the flow-convention bug | ✅ **done — 574/574 converge** | `inputs/08-design-space.md`, `plans/_executed/09-p2a-plan.md` |
| **P3 BASELINE** | first shot, as-is; anchor k-σ; decomposition; clearance slope | ✅ **done — anchor falsified −2.05 % (12.8 σ); O1; D3** | `plans/_executed/10-p3-validation-plan.md`, `findings/11-p3-baseline-result.md` |
| **P4 VANELESS** | 90° bend model → vaneless stage runnable → E-R13c differential | ✅ **done — bend built+validated; 574/574; delta ×1.4, O1 corroborated** | `findings/13-p4-er13c-result.md` |
| **P5 STUDIES** | clearance sweep (E-R13d), seal-ΔP, TD00-vs-TD01 inlet, "how every config was modelled" table | ✅ **done — E-R13d D3 (sign blind-confirmed, slope ~0.54× measured); seal-ΔP & inlet located and held out; I1 table built** | `findings/17`,`18`,`19`,`20`; decisions `findings/14` |
| **P6 VERDICT** | fold into the second paper; withdraw the sign-split to whatever survives | ✅ **done — paper §4 filled (O1); verdict folded; falsification leg stays SUSPENDED** | `plans/_executed/04-paper-outline.md` §4 |

## 4. The documents

Grouped by bucket. The numeric `NN-` prefixes still encode the P0→P6 phase order across buckets.

### `inputs/` — what arrived and the raw material

| file | what it is | status |
|---|---|---|
| `inputs/00-what-arrived.md` | Inventory: the sweeps, the channel dictionary, the traps. | drafted |
| `inputs/08-design-space.md` | 574 rows, 511 physical points; the steady-state / campaign-segmentation rule. | done |
| `inputs/12-station-map.md` | Rig stations ↔ model stations; the inlet-scaling convention. | done |
| `inputs/appendix-inventory.md` | Full inventory working — every number computed in-session. | verbatim |
| `inputs/appendix-design-space.md` | The 574-row census, complete. | verbatim |
| `inputs/appendix-sources.md` | Source review, page/section cited per number. | verbatim |
| `inputs/appendix-geometry.md` | HECC geometry: design-intent vs as-manufactured. | verbatim |
| `inputs/appendix-physics.md` | Physics assessment of what the archive can/cannot decide. | verbatim |
| `inputs/appendix-meanline-definition.md` | Literature definition of the meanline; RMS vs 50 % span. | verbatim |
| `inputs/appendix-reduction-provenance.md` | Station-30 reduction provenance (TD00 clearance variants). | verbatim |
| `inputs/appendix-tduct-runnable.md` | P2 probe: is the tduct build impeller-only runnable? | verbatim |
| `inputs/appendix-solve-cost.md` | P2 prerequisite: solve cost + driver shape. | verbatim |
| `inputs/appendix-p1-partition.md` | P1 Task A — work vs loss partition of ΔTPR ≈ 0.109. | verbatim |
| `inputs/appendix-p1-angles.md` | P1 Task B — splitter LE metal angles + backsweep conflict. | verbatim |
| `inputs/appendix-p1-bcs.md` | P1 Task C — test-day boundary conditions (inlet P0/T0). | verbatim |
| `inputs/appendix-p1-clearance.md` | P1 Task D — clearance, Gate G3. | verbatim |
| `inputs/appendix-p1-station.md` | P1 Task E — splitter-LE station design. | verbatim |

### `findings/` — verdicts and results

| file | what it is | status |
|---|---|---|
| `findings/01-integrity-findings.md` | What the archive says about work we shipped. **F2 CLOSED — anchor MEASURED.** | drafted |
| `findings/02-what-it-cannot-do.md` | The confound, the overfitting surface, the pre-refutation. | drafted |
| `findings/05-phase0-geometry-verdict.md` | **G0.** DI-vs-AM is cross-thermal-state; ~81 % genuine ≈ 2.3 % of PR. | **RESOLVED** |
| `findings/07-p1-inputs-verdict.md` | **P1.** The input block — adopted; it makes the model look worse. | done |
| `findings/11-p3-baseline-result.md` | **P3 RESULT.** Anchor −2.05 % (12.8 σ); O1 diffuser; D3 clearance. | **result** |
| `findings/13-p4-er13c-result.md` | **P4 RESULT.** Bend model; vaneless runnable; E-R13c delta ×1.4, O1. | **result** |
| `findings/14-p5-decisions.md` | **P5 DECISIONS.** Bend curvature friction-only FINAL; TD00/TD01 S-duct inlet = documented limitation. | decision |
| `findings/15-er13a-compat.md` | **P5.** E-R13a map-swap compat pass — RISKY, 6 consumers; swap deferred. | audit |
| `findings/16-steady-audit.md` | **P5.** Steady-state segmentation audit — settled-tail confirmed; benign campaign-seg gap noted. | audit |
| `findings/17-er13d-result.md` | **P5 RESULT.** E-R13d clearance slope — blind sign confirmed; magnitude **D3** (too shallow). | **result** |
| `findings/18-seal-dp-study.md` | **P5.** Seal-ΔP located — no resolvable PR effect; held out, not adopted. | study |
| `findings/19-td-inlet-study.md` | **P5.** TD00-vs-TD01 — measured Δ inside the inlet-not-modelled limitation. | study |
| `findings/20-config-provenance.md` | **P6.** I1 "how every config was modelled" provenance table. | table |
| `findings/appendix-arbiter-A.md` | G0 arbiter A — the DI-vs-AM ~2.2 % geometry figure, sourced. | verbatim |
| `findings/appendix-arbiter-B.md` | G0 arbiter B — independent, different model, same brief. | verbatim |
| `findings/appendix-audit.md` | Adversarial audit of the archive against the falsified-on-the-map result. | verbatim |

### `plans/` — pre-registrations, campaign design, phase plans, backlog

| file | what it is | status |
|---|---|---|
| `plans/_executed/03-prereg-r13.md` | **The pre-registration — SIGNED 2026-07-17.** E-R13a/b/c/d. | **signed** |
| `plans/_executed/04-paper-outline.md` | The short second paper: assumed / now / changed / impact. **§4 filled (O1); §1–3 unchanged.** | §4 done |
| `plans/06-campaign-design.md` | The campaign + scorecard design; the P0→P6 phase names. | approved |
| `plans/_executed/09-p2a-plan.md` | P2a case matrix + driver plan. | done |
| `plans/_executed/10-p3-validation-plan.md` | P3 plan (what P3 would score). | done |
| `plans/IDEAS.md` | Forward backlog (I1 built → `findings/20-config-provenance.md`). | living |

> **Appendices are raw.** The `appendix-*.md` files are specialist reports, verbatim — **not all
> correct** (two findings were refuted on a second pass). Treat unconfirmed appendix findings as
> provisional.

### root

| file | what it is |
|---|---|
| `README.md` | This map. |
| `scorecard.html` | Generated, self-contained validation scorecard (open by double-click). |
| `scorecard/` | The scorecard front-end source (`index.html`, `style.css`, `app.js`). |

## 5. Where we stand — DONE vs OPEN

**DONE (P0–P6):** the anchor is measured and the model is **falsified** at it (−2.05 %→−1.94 % after the
P4 bend, still ~12 σ); the residual is **localised to the vaned diffuser** (O1), corroborated **three
times** (P3 decomposition + P4 differential + P5 clearance slope); the 90° bend model exists, is sourced
and independently validated; the vaneless stage is runnable and **574/574 archive cases converge** for
every build. **P5** ran the pre-registered clearance sweep (**E-R13d → D3**: blind sign confirmed,
slope ~0.54× measured), located and **held out** the seal-ΔP and TD00/TD01-inlet effects (adopted
nothing), and built the I1 provenance table. **P6** folded the verdict into the paper's §4: HECC **did
not cross zero**, so the residual localises again (O1) and **the falsification leg stays SUSPENDED**.

**OPEN — what a newcomer should still check:**

- **(a) TTR channels −1.0 offset — FIXED (P5).** `scorecard_data.py::_model_ttr30/_model_ttr70` now
  report `T0_exit/T0_in − 1` to match the archive's temperature-**rise** ratio (≈0.55). Physics-approved,
  **diagnostic-only** (TTR carries no band, is never scored → no result changes); scorecard TTR panel
  regenerated.
- **(b) E-R13a map extraction — COMPAT PASS DONE (P5), swap deferred.** The pass found **6** consumers
  (not 5 — `current_numbers.py` was missed) and that a naive 147-row/7-speed swap silently corrupts the
  test-guarded paper choke number and KeyErrors three drivers. **RISKY → swap not performed**; the
  migration checklist + invariants are recorded (`findings/15-er13a-compat.md`).
- **(c) `docs/DO-NOT-FIT.md` — RESOLVED.** It **exists and is tracked** (written during P0–P3; the
  CLAUDE.md/P4-prompt claim that it "never existed" is **stale**). P4 appended rule 8 (the bend
  curvature loss). `docs/SOURCES.md`'s citation is now honest.
- **(d) Cross-section absolute pressures are rig-inlet-scaled — by design, note it.** Under the
  corrected convention the model runs at standard-day inlet while the rig ran at its own reduced
  plenum, so absolute P03/P07 are shown as `P00_rig × (model PR)` (exact, convention-agnostic; ratios
  need no scaling). This is a **display convention, not an error** (`12-station-map.md`,
  `scorecard_data.py` `_p_scale`).
- **(e) P4's open edges — DECIDED (P5).** The E-R13c delta **magnitude** is still bend-arc-sensitive
  (×1.0–1.7; direction robust) — reported as a limit, not a k-σ. The bend's curvature/secondary-flow
  loss is now **formally accepted as OMITTED — friction-only is FINAL** (the law is in the un-held
  Aungier 1993; re-opening requires holding *and* independently validating it; DO-NOT-FIT rule 8). The
  **TD00/TD01 S-duct inlet stays a documented limitation** (not modelled; tduct configs reuse the shared
  downstream chain). Both decisions recorded in `findings/14-p5-decisions.md`.

## 6. The rule that governs this directory

**One coefficient set. All machines. No per-machine retuning.** Predictions and thresholds are
committed **before** the solve (`03-prereg-r13.md`, signed). Failures are **reported, never tuned
away** — the falsification is the result. The full register of what must never be fitted is
`docs/DO-NOT-FIT.md`. **HECC's falsification leg remains SUSPENDED** (G0, input-side): P0–P4 localise
and corroborate; they do not re-open the sign-split claim.
