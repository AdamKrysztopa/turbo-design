# `docs/plans/` — the centrifugal programme planning tracker

**Scope: the whole `feat/nasa-hecc` centrifugal extension**, not just the HECC data campaign. This
directory is the project-wide plan of record for `turbodesign/centrifugal/` — every
pre-registration, experiment matrix and forward roadmap across every track below. It was promoted
from `new-nasa-data/plans/` to `docs/` root on 2026-07-23 because the planning now spans more than
the NASA data intake (bake-offs, papers, validation).

**Convention.** A plan that has been executed moves to `_executed/`; its *results* live in the
relevant `findings/` (HECC: `../new-nasa-data/findings/`), **never typed here** (CLAUDE.md "NEVER
TYPE A NUMBER"). Plans are referenced project-wide by their plain name — e.g. `plans/32` — whether
or not they sit in `_executed/`.

## Programme map — the tracks and where each stands

| Track | What it covers | Plan(s) | Status |
|---|---|---|---|
| **HECC data campaign** | P0–P6 on the NASA HECC rig: provenance → inputs → instrument → validation → studies → verdict | `06-campaign-design.md`, `_executed/03,04,09,10` | ✅ P0–P6 closed |
| **W3 diffuser / choke waves** | vaned-diffuser high-flow rolloff: bake-offs W3a–W3d (recovery, throat blockage, reachability) | `_executed/27,29,30,32` | ✅ executed → paper companion **C4** |
| **W3b slip** | slip-factor selection (Qiu vs the rest) | `28-w3b-slip-recommendation.md` | ▶ open — prereg unsigned |
| **M4 fourth machine** | break the three-machine stage-PR sign-split confound | `_executed/M4-fourth-machine.md` | ✅ executed — terminal ceiling (findings 21–23); 2026-07-23 re-search re-confirmed; acquirable leads in `data/experiments/` |
| **M5 validation campaign** | baseline first-cut → scorecard per impeller → bake-off → C4-style conclusion, all machines, one frozen set | `M5-validation-campaign.md` (+ `data/experiments/BAKEOFF-PLAN.md`) | ▶ planned — fire-prompt ready; run from a clean session |
| **Papers** | v1 archive · v2 two-paper set · v3 companions (C4 = the vaned diffuser) | `../paper/…` | ▶ v3 in progress |
| **Backlog** | forward ideas not yet promoted to a plan | `IDEAS.md` | — |

The rest of this file is the **HECC data-campaign tracker** (P5/P6), kept as the campaign's live
checklist. Other tracks carry their own plan files above.

---

## HECC campaign tracker (P5 / P6)

**Update 2026-07-18 — P5 and P6 are DONE** (all items below ticked). The programme now continues in
the final section **"Beyond P6 — the next programme"**, in strict order: **(1) finish validation via
M4 → (2) archive v1 → (3) write v2 (two papers)**.

> ### What "closed / ready to go" means
> 1. Every pre-registered **E-R13** leg is **scored** — not merely runnable (`03-prereg-r13.md`).
> 2. The remaining **P5 studies** (clearance sweep, seal-ΔP, TD00-vs-TD01 inlet) have reported under
>    the **train/test separation declared in advance** (`06-campaign-design.md` §4, §6.2).
> 3. The **"how every config was modelled" provenance table (I1)** exists and is auditable (`IDEAS.md`).
> 4. The short paper's **§4** is filled from those results, and §1–3 are untouched by it
>    (`04-paper-outline.md`).
> 5. All of the above under the standing rule: **one coefficient set, all machines, no per-machine
>    retuning** — failures reported, never tuned away.

---

## The single headline

- [x] **[P5] Run and score E-R13d — the clearance sweep.** → SCORED, outcome **D3** (`../new-nasa-data/findings/17-er13d-result.md`). This is the **only pre-registered
  experimental leg still genuinely blind** (`03-prereg-r13.md` STATUS + §E-R13d). The sign is
  committed blind: `d(PR)/d(clearance) < 0`; the **falsifiable quantity is the slope magnitude**
  (ΔPR per mil), model vs measured, on the `TD00_allClearance` sweep at **matched corrected flow and
  speed**. Caveat locked in the prereg: clearance and seal-ΔP cannot be separated, so E-R13d tests
  the **sum** and must be written up as such (`03-prereg-r13.md` §E-R13d, `02-what-it-cannot-do.md` §3).

Everything below is either a prerequisite for that, a second-order study, or the write-up that
consumes the results.

---

## 1. Model / code updates

- [x] **TTR channel −1.0 offset.** ✅ `_model_ttr30/70` now report `T0_exit/T0_in − 1` (physics-approved, diagnostic-only). The archive `TTR30`/`TTR70` are temperature-**rise** ratios; the
  model reports the full `T0_exit/T0_in`. Fix `scorecard_data.py::_model_ttr30/_model_ttr70` to report
  `T0_exit/T0_in − 1`. **Diagnostic-only** (TTR carries no band, is never scored) — it changes no
  result, but the scorecard's TTR panel is meaningless until fixed (`../new-nasa-data/README.md` §5a).
- [x] **Bend curvature / secondary-flow loss — DECIDE, do not drift.** → DECIDED: friction-only is FINAL (`../new-nasa-data/findings/14-p5-decisions.md` D1). The 90° bend is **friction-only**
  (a *lower bound*); the dedicated curvature law is in the **un-held Aungier 1993** and is omitted
  (`../new-nasa-data/findings/13-p4-er13c-result.md`, `../DO-NOT-FIT.md` rule 8). Two admissible closes, pick one:
  - [ ] acquire Aungier 1993, add the curvature term as a **sourced, independently validated** model
    (its own worked-example test), then re-run E-R13c; **or**
  - [x] formally accept friction-only as final and record it as a stated limitation. → `../new-nasa-data/findings/14-p5-decisions.md`
  - 🛑 **Forbidden:** shortening the bend arc or inventing a curvature term **to close the E-R13c delta**
    (`../DO-NOT-FIT.md` rule 8). The delta is reported with its bend-length sensitivity as a *limit*.
- [x] **TD00/TD01 S-duct inlet — DECIDE.** → DECIDED: keep as documented limitation (`../new-nasa-data/findings/14-p5-decisions.md` D2). The transition-duct **inlet** (upstream of the impeller eye)
  is not modelled; tduct configs reuse the shared downstream chain (`../new-nasa-data/findings/13-p4-er13c-result.md`
  §3–5, `IDEAS.md` I1). Either model the S-duct inlet **or** keep it a documented limitation and say so
  wherever TD00/TD01 absolute levels are shown.

## 2. Validation

- [x] **[P5] E-R13d clearance-slope** → D3, sign confirmed / magnitude too shallow (`../new-nasa-data/findings/17-er13d-result.md`). — the headline above. Compute the slope at matched conditions
  (not the mixed-speed reading the prereg explicitly excludes) and score against the blind sign +
  the pre-committed outcome table (`03-prereg-r13.md` §E-R13d).
- [x] **[P5] Seal-ΔP (`CLSDP`) study.** → located, no resolvable PR effect; PROPOSE(weak)/HOLD-OUT/not-adopted (`../new-nasa-data/findings/18-seal-dp-study.md`). Currently "not modelled" (`06-campaign-design.md` §2, §5).
  Locate its effect using the `CLSDP0` vs `CLSDP0.5` files; **propose/validate/hold out**, never adopt.
- [x] **[P5] TD00-vs-TD01 inlet study.** → measured ~0.3–0.5% η delta sits inside the inlet-not-modelled limitation (`../new-nasa-data/findings/19-td-inlet-study.md`). The two transition-duct inlets at matched clearance — what
  moves, and does it sit inside the inlet-not-modelled limitation above (`06-campaign-design.md` §4).
- [x] **E-R13a map-swap compatibility pass.** → DONE: RISKY, 6 consumers, migration checklist recorded; swap deferred, NOT performed (`../new-nasa-data/findings/15-er13a-compat.md`). `data/hecc/map_vaned.csv` (20 digitised rows) has **5
  `my_scripts` consumers** — the prereg premise "zero code reads it" is **false**, so a mechanical
  replace risks breaking them. Do the compat pass **before** swapping digitised → instrument readings
  (`03-prereg-r13.md` §E-R13a, `../new-nasa-data/findings/11-p3-baseline-result.md` §5, `../new-nasa-data/README.md` §5b).
- [x] **Steady-state segmentation is enforced.** → settled-tail (DFLAG=1) confirmed, UFLAG unused; benign campaign-seg gap noted (`../new-nasa-data/findings/16-steady-audit.md`). Confirm only the **settled tail** of each speed's
  dwell is scored, segmented **per continuous test session** (the vaned map is two campaigns 18 months
  apart) — and that `UFLAG` is **not** used as the settling flag (CLAUDE.md rule 7b,
  `../new-nasa-data/inputs/08-design-space.md`).
- [x] **Aungier validity-range guard is live.** → warn-only PR>3.5 guard in `solver.py` (byte-identical output verified). HECC is outside Aungier's published `PR ≤ ~3.5` on one
  machine; confirm the code **warns/guards** rather than silently extrapolating (CLAUDE.md Conventions).
- [x] **Overfitting audit before any "closed" claim.** → CLEAN: no coefficient moved, frozen set intact, upstream untouched. Run the `validation-auditor` pass: verify **no
  coefficient was changed to fit**, and that any change that did happen is logged in `data/coefficients.md`
  with its justification and the cases it was validated against.

## 3. Write-up & verdict (P6)

- [x] **[P6] Build the I1 "how every config was modelled" table.** → `../new-nasa-data/findings/20-config-provenance.md`. Consolidate the four configs
  (`vaned`, `vaneless-BMI`, `vaneless-TD00`, `vaneless-TD01`) — component chain, per-config geometry,
  rating plane, runnable/blocked — as one auditable provenance table. The seed is in `IDEAS.md` I1.
  **Do not start until the results it consolidates exist.**
- [x] **[P6] Fill paper §4** → filled, outcome O1 (`04-paper-outline.md` §4); §1–3 unchanged. (`04-paper-outline.md`) — **BLANK BY CONSTRUCTION until E-R13 has run**,
  and **not one word before P5 reports** (`06-campaign-design.md` §4). §4 must never edit §1–3; if it
  needs to, that is itself a finding.
- [x] **[P6] Fold the verdict in.** → folded into `04-paper-outline.md` §4: falsification leg stays SUSPENDED (G0). Withdraw the sign-split to whatever survives, per the pre-committed
  withdrawal wording (`04-paper-outline.md`, `03-prereg-r13.md` §4). HECC's falsification leg stays
  **SUSPENDED** (G0, input-side) — P0–P4 localise and corroborate; they do not re-open the sign claim.

## 4. Release hygiene (do before calling it done)

- [x] Regenerate `docs/paper/CURRENT-NUMBERS.md` and the figures; `test_paper_numbers` green. → CURRENT-NUMBERS regenerated (no change), `test_paper_numbers` green in the full suite; paper figures unaffected by P5/P6 (diagnostic/doc-only).
- [x] `git diff --stat turbodesign/` is **empty** (upstream untouched — verified; only `turbodesign/centrifugal/solver.py` changed, which is ours).
- [x] Full suite green (`uv run pytest -q`) → **460 passed, 2 skipped, 6 xfailed**; `scorecard.html` regenerated from the current model.

---

## Note on E-R13 leg status (why E-R13d is the whole game)

| leg | what | status |
|---|---|---|
| **E-R13a** | replace the digitised map | housekeeping, **not an experiment** — needs the compat pass (§2) |
| **E-R13b** | decomposition: where the residual lives | **COMPUTED** (O1, vaned diffuser) — recorded as computed, not blind |
| **E-R13c** | vaned-vs-vaneless differential | **SCORED in P4** (delta wrong in the diffuser direction, O1 again) |
| **E-R13d** | clearance sweep `d(PR)/d(clearance)` | **SCORED (P5) → D3** — blind sign confirmed, magnitude too shallow (`../new-nasa-data/findings/17-er13d-result.md`) |
| **E-R13e** | flow convention | **RETRACTED** — was an instrument bug, now fixed |

Source: `03-prereg-r13.md` (signed 2026-07-17). Statuses here are pointers; the authoritative record
is the prereg and the `../new-nasa-data/findings/` result docs.

---

## Beyond P6 — the next programme (master sequence, set 2026-07-18)

P5/P6 close the HECC archive campaign. The programme now continues, **fired in clean sessions, strictly
in this order**. Two plan docs govern it: **`_executed/M4-fourth-machine.md`** (validation — ✅ executed,
terminal ceiling; leads in `data/experiments/`) and
**`../paper/PAPERS-V2-PLAN.md`** (the papers; that file lives in the locally git-excluded
`docs/paper/`, so it is on disk only — consistent with that folder's policy).

Standing rules carry throughout: **one coefficient set / no per-machine retuning**, **never
un-falsify**, **macro-only numbers**, failures reported not tuned, and **nothing outward-facing (a
submission or push) without explicit approval**.

> **Continuity protocol (context-restart hand-off).** Each step is fired in a fresh session, so **at
> the end of every step, before stopping, emit a fenced copy-paste prompt for the next step** — enough
> to orient a context-free session (branch, what finished + where recorded, doc to read, exact next
> action, hard rules). The ready-to-paste **fire-prompts live at the tail of each plan doc**:
> `_executed/M4-fourth-machine.md` (M4 — ✅ executed; its tail fire-prompt hands off to v2) and `../paper/PAPERS-V2-PLAN.md` (start v2
> Steps 2–3; finalize). Keep them current — if an outcome changes the next action, update that doc's
> prompt as part of finishing the step.

### Step 1 · ✅ EXECUTED — M4, the fourth machine (`_executed/M4-fourth-machine.md`)

Break the sign-split confound (**class ↔ PR/Mach/Aungier-range**, which separates Eckardt from
{HECC, CC3}). **Terminal state reached via the STOP branch:** the *"de-confounding machine not
accessible"* ceiling — the legitimate terminal outcome, no gate lowered. R12 already refuted slip.
The 2026-07-23 re-search (vaned-diffuser-centred, non-US) re-confirmed the ceiling and captured
acquirable leads + the component-data pivot into `data/experiments/`.

- [x] **M4-0** acceptance gate — `docs/new-nasa-data/findings/21-m4-acceptance-gate.md`.
- [x] **M4-1** literature search — `findings/22-m4-candidate-search.md` (+ 2026-07-23 vaned-diffuser /
  non-US re-search → `data/experiments/`).
- [x] **M4-2** DO-NOT-FIT triage → **STOP** (ceiling confirmed) — `findings/23-m4-terminal-ceiling.md`.
- [—] **M4-3/4/5** correctly **not run** — the STOP condition fired (no candidate cleared the gates).
  Acquirable leads (Creare 8:1, Khoshkalam, Hayami/Yoshinaga/Senoo) are logged in
  `data/experiments/index.yaml` for a future, separately-gated pursuit.

### Step 2 · Archive v1 documentation (`../paper/PAPERS-V2-PLAN.md` §3)

- [x] **DONE 2026-07-18 (commit `c2d32ef`).** v1 frozen at `docs/paper/v1/` (standalone-buildable
  snapshot); live pipeline + guard tests + historical `.md` left in place; the three guard tests stay
  green (14 passed). Note: a pre-existing red baseline (the git-excluded `PAPERS-V2-PLAN.md` tripping
  the number guard) was fixed by classifying it `BRIEF` in `test_paper_numbers.py` ROLES.

### Step 3 · Organize & write v2 — the documentation / papers update (`../paper/PAPERS-V2-PLAN.md`)

**Gated:** does not begin until Step 1 (M4) reaches its terminal state — v2 reports the *complete*
validation, **M4 included**. Base = the **updated `docs/paper/tex` machinery** (regenerated numbers,
reusable companions) **+ two new papers**.

- [x] **DONE (commit `3d9f493`).** E-R13c vaned-vs-vaneless macros computed live in
  `paper_numbers_tex.py` (`\ERcDeltaRatio` etc.). E-R13d slope + seal-ΔP null left as `\TODOnum`
  (their drivers read untracked `results.jsonl` / an uncommitted script — see `PAPERS-V2-PLAN.md`
  §4 and `docs/paper/v2/tex/FACT-BASE.md` §7b). Guard tests green.
- [x] **Paper A DONE (commit `177c0b1`)** — `docs/paper/v2/tex/paperA/` (main.tex + 7 sections);
  compiles (pdflatex, 0 undefined refs), macro-only.
- [x] **Paper B DONE (commit `177c0b1`)** — `docs/paper/v2/tex/paperB/`; leads with the honest
  envelope; real-API worked design; compiles.
- [x] **Adversarial review DONE.** physics-reviewer CLEAN; integrity/no-un-falsify auditor CLEAN on
  all six axes; stale-number guard green (14 passed). Additional fixes: `\DfHecc` mis-attribution,
  `\NOutOfRangeOnAllSix` phrase-macro misuse, a compile-blocking unescaped underscore.
  **Remaining before submission (maintainer):** fill `\TODOnum`/`[affiliation TBD]`; choose venues
  (Paper A → arXiv physics.flu-dyn; Paper B → TBD); nothing pushed/submitted without approval.

**Obsolescence note:** the current `docs/paper/` manuscript predates the archive — its punchline
("mechanism unidentified", "reconstructed flowpath / vacuous gates", stage-only confound) is reversed
by P0–P6 (O1, as-manufactured geometry, the vaneless build). See `PAPERS-V2-PLAN.md` §1–2 for the full
obsolete-vs-reusable inventory.
