# M5 — The Validation Campaign: match the model to real data, one impeller at a time

**Status: PLAN — not started. Grounded 2026-07-23.** The next programme step after M4 (✅ executed,
terminal ceiling). M4 asked *"can a fourth machine break the confound?"* and answered *"not
accessible."* M5 asks the humbler, more useful question: **against every real dataset we can
actually run, where does the frozen model stand — and can a published model beat it?**

> **The mentor's rule: _data is always humbling._** You can model anything; the test verifies you.
> So the campaign's **first act is always the baseline** — the FROZEN model against the measurement,
> no candidates, no tuning — rendered as a scorecard per impeller. Only after that humbling snapshot
> is on the table do we run the bake-off. A candidate that cannot beat the frozen baseline on
> *component* data does not get adopted, and a null is a result.

This plan is fired from a **clean session** (fire-prompt at the tail). It builds entirely on the
consolidated store `data/experiments/` and reuses the machinery already proven on the HECC vaned
diffuser (the C4 companion **is** the first, finished instance of Part 3).

---

## 0. Principles (carried, non-negotiable — CLAUDE.md / docs/DO-NOT-FIT.md)

- **Baseline before candidates.** The frozen incumbent is scored *first and always* — the control.
- **One coefficient set, all machines. No per-machine retuning.** A candidate that needs different
  numbers on the next impeller is a per-machine fit — reported as a **failure of transfer**.
- **Select on the COMPONENT measurement, never a stage number** (`model-bakeoff` §2). A stage PR is
  contaminated by every component upstream; selecting on it fits through a side channel.
- **Pre-register signed, blind, before each solve.** Leave-one-out: the case a winner is selected on
  becomes training data permanently; fitting on a test stage removes it from the test set.
- **`turbodesign/` is untouched.** Candidates are *separate objects* in
  `turbodesign/centrifugal/diffusion_candidates.py`; the frozen build stays byte-identical
  (`git diff --stat turbodesign/` empty). Drivers are read-only/exploratory.
- **Never type a number.** Every figure comes from a generated macro / a solve. **A null is a
  publishable result.**

---

## The parts (as commissioned) — acquisition first, then the three

> **Why Part 0 exists.** The genuinely *new* data this programme surfaced is **not yet in hand**:
> only MIT/Deniz is open, and it still needs digitising; every new *machine* (Hayami, Yoshinaga,
> Kang, Creare 8:1, Khoshkalam) is paywalled, unlocated, or band-less. If the campaign started by
> re-solving the three held impellers it would just re-grind the machines we already had. **The held
> three are the CONTROL, not the payoff.** So acquisition is the gate: what we can acquire decides
> what is actually new to run.

### PART 0 — ACQUIRE the new data (the gate; do this FIRST)

Split by who can get it. **A fetched source becomes a runnable test only if it clears G/B/M/U**
(measured Cp or PR + traceable geometry + a stated band). "Fetched but no band" stays a documented
lead, not a scored point — no gate is lowered to force it through.

**A · Agent-doable in-session (no external access needed):**
- **MIT/Deniz Cp(α)** — digitise the open thesis (`38094729.pdf`, dspace) into a machine-readable
  `data/experiments/datasets/mit_deniz_cp_alpha.csv` (Cp vs momentum-averaged inlet angle + the
  α_crit band). *This is the selection target — the highest-value single acquisition.*
- **Creare 8:1 aero volume** — NTRS full-text hunt on contract **NAS3-17860** (Dolan/Runstadler 8:1
  *performance*), to resolve the provenance trap (CR-134782 = design, CR-134781 = LDV; the aero
  volume is unlocated). Either it surfaces with measured PR/η + a band, or it is logged as unfound.
- **Khoshkalam refs [36,37]** — identify and, if open, fetch the primary measured map + its band for
  the Q_B turbocharger.
- **Runstadler–Dean** — extract the Cp(M_t, blockage) values reachable secondhand (Dumitrescu 2025
  review / Japikse), each **labelled secondhand** until the primary is obtained.

**B · Needs your access (paywalled — request in parallel; I cannot download these):**
- **Hayami, Senoo & Utsunomiya 1990** (ASME J. Turbomach.) — the transonic vaned-vs-vaneless Cp(α);
  the strongest non-US test. On fetch, confirm the geometry table + a band.
- **Yoshinaga 1980** (ASME J. Fluids Eng.) — the 16-diffuser throat-area/choke set.
- **Senoo, Hayami & Ueki 1983** (ASME 83-GT-3) — the tandem-cascade Cp + stall limit.
- **Kang, Cho & Kang 2002** (KSME Int. J.) — three channel diffusers; confirm the Kline–McClintock band.

**Deliverable of Part 0:** an updated `data/experiments/index.yaml` (each item flipped from *lead* to
*acquired*/*unfound*/*fetched-no-band*), the MIT Cp(α) CSV in hand, and a short acquisition-status
note. **Only then** does Part 1 run — and it runs on the *new* data as the headline, with the held
three as the control.

### PART 1 — First-cut baseline + a scorecard per impeller

**The first cut.** Solve every real, settled, scoreable row of each dataset through the **frozen**
model (D0). No candidates. Score model-vs-measured against the *measured band* (or, where there is
no band, report the residual as diagnostic, never as a pass/fail). This is the humbling snapshot:
it says, per impeller, how far the frozen model is and in which direction — *before* anyone tries to
improve it.

**The scorecard, per impeller.** Reuse and generalise the HECC scorecard pipeline — today it is
HECC-only:

```
driver → my_scripts/outputs/results.jsonl
       → my_scripts/scorecard_data.py   (reads results + archive, derives the view-model; NEVER solves, NEVER emits HTML)
       → my_scripts/scorecard_bundle.py (inlines JSON+CSS+JS → one self-contained scorecard-<machine>.html)
```

The view-model is *"the scorecard IS THE MACHINE"*: hardware filter → measured-vs-model maps
(solid vs dashed envelopes, so a small model hull inside a big rig hull reads as a **shape**, not a
percentage) → mission point → impeller meridional x-section with BC callouts → cycle panel →
honesty flags (scoreable/band; a non-converged point shows the **solver exception**, never a blank).

- **Generalise `scorecard_data.py`** to take a `--machine {eckardt_O, hecc_vaned, hecc_vaneless,
  cc3, mit_deniz}` selector and read that machine's flowpath + results, instead of assuming HECC's
  builds. Keep the honesty contract identical.
- **Simplify** where a machine is thinner: Eckardt/CC3 are one/few speed lines, one measurand — the
  card collapses to a single map + the x-section + the band. TPR70 panels that don't exist show a
  label, never a blank (the existing "not applicable" pattern).
- **Component scorecard for MIT/Deniz** is different in kind: the abscissa is **diffuser-inlet flow
  angle**, the ordinate is **Cp**, the "machine" panel is the vaned-diffuser channel. This is the
  card the bake-off selects on.
- **Output:** `docs/new-nasa-data/scorecard/` gains one `scorecard-<machine>.html` per impeller plus
  an `index.html` gallery. (The existing HECC card is `scorecard-hecc_vaned`.)

**Roster of impellers/tests** (from `data/experiments/index.yaml`), in run order:

| # | impeller / test | measurand (baseline scores D0 against) | data | band? | scorecard |
|---|---|---|---|---|---|
| 1 | **Eckardt Rotor O** | impeller-only PR (Πt,30) at the 5 measured points | held | ✓ (±, no coverage factor) | new |
| 2 | **NASA CC3** vaneless | impeller-only PR_tt, design speed | held (digitized) | ✗ (scaled) — inconclusive-only | new |
| 3 | **NASA HECC vaned** | stage TPR70 (band, design pt) + impeller TPR30 (diagnostic) | held (archive) | ✓ / diag | **exists** |
| 4 | **NASA HECC vaneless** | vaned−vaneless differential (E-R13c) | held (archive) | diag | new |
| 5 | **MIT/Deniz component** | **Cp = f(inlet angle)** — the selection target | needs digitising from the open thesis | ✓ (α_crit ±0.5°) | new (component) |
| 6+ | acquirables (Hayami 1990, Yoshinaga 1980, Kang 2002, Creare 8:1, Khoshkalam) | as their gates clear | fetch first | varies | staged |

### PART 2 — Execution per impeller

**One driver per impeller**, mirroring the existing `my_scripts/eckardt_stage.py` /
`hecc_stage.py` / `cc3_stage.py` and the read-only bake-off driver `hecc_w3d_bakeoff.py`:

1. **Baseline solve (D0).** Solve every settled scoreable row through the frozen build; append rows
   to `results.jsonl` (the scorecard's input); print the baseline score vs the band.
2. **Pre-register** (signed, blind) *before* the candidate solve — mirror
   `docs/plans/_executed/03-prereg-r13.md`: what D0 predicts, what each candidate outcome would
   *mean*. Leave-one-out declared.
3. **Bake-off candidates.** Solve the same rows through each candidate (a *separate object* in
   `diffusion_candidates.py`), never mutating D0. The candidate set for the vaned-diffuser leg is
   already enumerated in **`data/experiments/BAKEOFF-PLAN.md` §1** (D0 control; D1 Runstadler–Dean
   Cp(M_t,B); D2 Aungier; D3 Klausner revised-Aungier; D4 MIT angle-collapse Cp(α)) plus the
   prediction column (MIT collapse, Kurz choke, Dumitrescu/Klausner). Emit a per-candidate JSON
   summary + before/after map snapshot to `my_scripts/outputs/`.
4. **Defect checks first** (`BAKEOFF-PLAN.md` §0, own commit): D-1 does the diffuser bracket
   continuity on its *own throat* (Dixon 7.60 / Galvas), D-2 is Cp referenced to the diffuser-inlet
   state. A published-law fix is not a knob; a coefficient move is (forbidden).

Per-impeller pre-registrations live in `docs/plans/prereg/M5-<machine>.md`; results in
`docs/new-nasa-data/findings/` (the established home).

### PART 3 — Conclusion collection per test (C4-style companions)

**C4 is the template and the first finished instance.** Its structure (see
`docs/paper/v3/tex/companions/C4-diffuser/main.tex`): *how to read every figure → the whole
investigation on one page (the scorecard summary) → a subsection per candidate (control, each
published model, the held-out corroboration, the closure we cannot obtain) → what a fix requires,
and the shortcut we refuse.* Numbers come **only** from a generated macro file
(`c4_numbers_tex.py` → `c4-numbers.tex`, guarded by `tests/validation/test_c4_numbers_tex.py` and
the `test_paper_numbers` guard).

- **One companion per test, collected under `docs/paper/v3/tex/companions/`:**
  - **C4 — the vaned diffuser** *(done)* — HECC vaned, the W3d bake-off.
  - **C2 — the experiments/data store** *(done this session)* — the roster the campaign runs on.
  - **New per-impeller conclusions:** a companion (or a C4 subsection) each for Eckardt O, CC3, the
    HECC vaned−vaneless differential, and the **MIT/Deniz component** selection. Each mirrors the
    C4 shape and pulls numbers from its own generated `<machine>-numbers.tex`.
  - **A master scoreboard companion — "The Validation" (proposed C5):** collects every impeller's
    baseline residual + the bake-off verdict into one humbling table: machine, measurand, D0
    residual vs band, winning candidate (or *none*), transfer verdict. This is the campaign's
    headline result — the model-vs-data scoreboard the mentor asked for.

- **Generator per companion** mirrors `c4_numbers_tex.py`: re-solve → emit `<name>-numbers.tex` →
  guarded by a `test_<name>_numbers_tex.py`. No hand-typed number survives.

---

## 4. Sequencing — the order to fire

**Step 0 comes first and gates everything: ACQUIRE (Part 0).** Nothing new runs until the data is
in hand. Then, per impeller/test: pre-register → baseline solve → scorecard → (defect checks) →
bake-off candidates → score on the component target → transfer-test held-out → conclusion companion.

0. **ACQUIRE (Part 0).** Agent-doable first (MIT Cp(α) digitise; Creare-8:1 NTRS hunt; Khoshkalam
   refs; Runstadler–Dean secondhand); you fetch the paywalled ASME/KSME in parallel. Update
   `index.yaml`: lead → acquired / unfound / fetched-no-band. **This decides what is actually new to run.**
1. **MIT/Deniz component** — the *new* headline and the **selection** target: score D0 vs the digitised
   Cp(α), render the component scorecard, run the bake-off candidates, pick the winner on this
   component measurement. *(This is the point of the whole search — it leads, not the held stages.)*
2. **New acquired machines**, each a pure **held-out transfer test** of the winner (frozen set
   unchanged): Hayami 1990 (transonic vaned-vs-vaneless) → Yoshinaga (throat/choke) → Kang →
   Creare 8:1 / Khoshkalam — *in the order their gates clear in Part 0.*
3. **The held three as CONTROL** — Eckardt O, CC3, HECC vaned, HECC vaneless: **one** baseline
   scorecard each (their residuals are already known) so the winner has stages to transfer onto.
   These are run *once* as the control, not iterated — no re-grinding.

**Leave-one-out is the spine:** the MIT component case trains; every stage is a test. If the winner
needs different numbers per machine, that is reported as a failure of transfer, not a success.

---

## 5. Deliverables & done-definition (per impeller, then campaign)

Per impeller: a pre-registration; a driver appending to `results.jsonl`; a
`scorecard-<machine>.html`; a candidate JSON + before/after snapshot; a findings result doc; a
conclusion companion (or C4/C5 subsection) with generated numbers. **Campaign done** = every held
impeller has a baseline scorecard + a scored bake-off verdict, folded into the C5 scoreboard, under
one frozen coefficient set — *or* the honest report that no published model transfers. Gates:
`git diff --stat turbodesign/` empty; `uv run pytest -q` green; the numbers guards green;
`ruff` scoped to `my_scripts tests`.

---

## 6. Relationship to the other plans

- `data/experiments/BAKEOFF-PLAN.md` — the **model-selection detail** for the vaned-diffuser leg
  (candidate list, metric, held-out set). M5 is the **campaign** that wraps it and generalises the
  baseline+scorecard+conclusion loop to every impeller.
- M4 (`_executed/`) — the de-confounding-machine search, terminal. M5 does **not** reopen it; it
  makes progress with the **component** data M4's re-search surfaced.
- The v2/v3 papers — M5's C5 scoreboard is the validation result the modelling paper reports.

---

## Fire-prompt — paste into a CLEAN session to launch the whole campaign

```
Continue the centrifugal programme on branch feat/nasa-hecc. M4 (the fourth-machine search) is
EXECUTED and archived (docs/plans/_executed/M4-fourth-machine.md); its terminal finding is the
de-confounding ceiling, and its acquirable leads + the vaned-diffuser data are captured in the
consolidated store data/experiments/. Now run M5 — the VALIDATION CAMPAIGN.

Read first, in order:
  1. docs/plans/M5-validation-campaign.md         (this campaign; the 3 parts + sequencing)
  2. data/experiments/README.md and index.yaml    (the impeller/dataset roster + gates)
  3. data/experiments/BAKEOFF-PLAN.md             (the vaned-diffuser candidate list + metric)
  4. docs/paper/v3/tex/companions/C4-diffuser/main.tex  (the conclusion-companion TEMPLATE)
  5. my_scripts/scorecard_data.py + scorecard_bundle.py + hecc_w3d_bakeoff.py (the machinery)

The mentor's rule: DATA IS ALWAYS HUMBLING. The point of this campaign is the NEW data, not the
three held impellers (those are the CONTROL). So do PART 0 FIRST, then the loop.

STEP 0 — ACQUIRE (gate; do before anything runs). Agent-doable now: (i) digitise MIT/Deniz Cp(alpha)
from the open thesis (dspace 38094729.pdf) into data/experiments/datasets/mit_deniz_cp_alpha.csv;
(ii) NTRS full-text hunt for the Creare 8:1 AERO-performance volume on contract NAS3-17860 (resolve
the CR-134781=LDV / CR-134782=design provenance trap); (iii) identify+fetch Khoshkalam refs [36,37]
for the Q_B band; (iv) pull Runstadler-Dean Cp(M_t,B) secondhand, labelled secondhand. Then LIST the
paywalled ASME/KSME the USER must obtain (Hayami 1990, Yoshinaga 1980, Senoo 1983, Kang 2002) — you
cannot download these. Update data/experiments/index.yaml: each lead -> acquired / unfound /
fetched-no-band. A source becomes runnable ONLY if it clears G/B/M/U — no gate lowered. STOP and show
me the acquisition status + the MIT CSV before running anything.

THEN, in this order — MIT/Deniz component (the NEW headline + the selection target), then each
ACQUIRED new machine as a held-out transfer test (Hayami/Yoshinaga/Kang/Creare/Khoshkalam, as their
gates cleared), then the held three (Eckardt O, CC3, HECC vaned, HECC vaneless) ONCE as the control:
  (a) BASELINE FIRST: solve every settled, scoreable row through the FROZEN model (D0), no
      candidates, score vs the measured band, and render a scorecard-<machine>.html by generalising
      scorecard_data.py (add a --machine selector; keep the honesty contract; simplify thin cards;
      the MIT card is Cp vs inlet-angle). The humbling snapshot BEFORE any candidate.
  (b) PRE-REGISTER signed+blind (mirror docs/plans/_executed/03-prereg-r13.md), then run the bake-off
      candidates from BAKEOFF-PLAN.md §1 as SEPARATE objects in
      turbodesign/centrifugal/diffusion_candidates.py — D0 stays byte-identical. Select on the MIT
      COMPONENT Cp(alpha), never a stage number. Do the §0 defect checks (D-1 throat continuity, D-2
      Cp inlet frame) in their own commits first.
  (c) CONCLUDE: a C4-style companion (or C4/C5 subsection) per test, numbers from a generated
      <machine>-numbers.tex (mirror c4_numbers_tex.py) guarded by a test; collect all verdicts into
      a master "C5 — The Validation" scoreboard companion (machine, D0 residual vs band, winning
      candidate or NONE, transfer verdict).

HARD RULES (CLAUDE.md / docs/DO-NOT-FIT.md): one coefficient set, no per-machine retuning; baseline
before candidates; select on the component measurement; pre-register blind; leave-one-out (the MIT
case trains, every stage tests); NEVER fit to close a gap; a null is a result; never un-falsify
(HECC leg SUSPENDED); never type a number (generated macros only); don't touch turbodesign/ outside
diffusion_candidates.py — keep the frozen build byte-identical and `git diff --stat turbodesign/`
empty; scope ruff to `my_scripts tests`; R12 refuted slip — do not relitigate. Acquirable machines
(Hayami/Yoshinaga/Kang/Creare-8:1/Khoshkalam) are scored ONLY after their paper is fetched and its
gate clears — until then they are staged, not run.

START WITH STEP 0 (ACQUIRE): do the agent-doable acquisitions, list the paywalled papers I must
obtain, update index.yaml, and STOP — show me the acquisition status + the MIT Cp(alpha) CSV before
running any baseline. Do NOT re-grind the held impellers as the headline; they are the control.
Nothing committed/pushed/outward-facing without my approval. At the end of each step, emit the
next-step fire-prompt (continuity rule).
```
