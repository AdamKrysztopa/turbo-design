# Papers v2 — plan for the rewrite (execute in a clean session)

**Status: EXECUTED 2026-07-18.** Steps 2–3 complete (commits `c2d32ef`, `3d9f493`, `177c0b1`):
v1 archived, v2 base + macros extended, Paper A + Paper B first drafts written, reviewed (physics +
integrity CLEAN), and compiling (0 undefined refs). Guards green (14 passed); `turbodesign/`
untouched. **Remaining = maintainer:** fill `\TODOnum`/affiliation, pick venues, submit/push (none
done — awaiting approval). See the finalize fire-prompt at the tail. Original plan text kept below.

> ### ⛔ Order (set 2026-07-18): validation first, then v1 archive, then v2.
> **M4 has finished** (✅ executed — terminal ceiling; archived at `../plans/_executed/M4-fourth-machine.md`;
> 2026-07-23 re-search re-confirmed it, leads in `data/experiments/`). The master sequence is
> **(1) finish all studies & validation — M4 to its terminal state [DONE]; (2) archive v1; (3) write v2.** v2 must be written with the *complete* validation in
> hand, **including M4's outcome** (even if that outcome is the "de-confounding machine not accessible"
> ceiling). Writing before M4 concludes would report an incomplete validation.

The whole current `docs/paper/` manuscript **predates the NASA HECC archive and the P0–P6 campaign**
and is obsolete at the conclusion level. This plan freezes it as **v1** and writes **two v2 papers**.
The v2 **base is the updated `docs/paper/tex` machinery** (shared preamble, `refs.bib`, the regenerated
numbers pipeline, the reusable companions) **plus the two new papers** below. Execute from this doc in
a clean session (a persisted workflow script exists — see §8).

## 0. The two papers

- **Paper A — "Meanline modelling and validation of centrifugal compressors: a falsification study."**
  **arXiv (physics.flu-dyn)**, reusing the v1 tex machinery. IMRAD. The science paper: model + loss
  suite + slip, the one-coefficient-set discipline, three-machine validation, and the HECC archive
  campaign that moved HECC from *"structural but unlocalised"* to *"structural, and it lives in the
  vaned diffuser (O1)"*, corroborated three ways; E-R13d clearance **D3**; falsification leg
  **SUSPENDED**; the M4 fourth machine as declared future work.
- **Paper B — "Design your own centrifugal compressor with turbo-design."** **Full tutorial /
  engineering guide** (practitioner audience). Walks the library end-to-end with one worked machine.
  **Must lead with the honest validation envelope, not marketing** — it describes a model that is
  falsified on the map.

## 1. Why v1 is obsolete (the tells — verbatim)

The register tops out at E-R11/E-R12; there is no E-R13, no P0–P6, no vaneless build, no bend, no
E-R13d, no O1. Smoking guns:
- "We could not identify the mechanism" (§00), "The mechanism remains unidentified" (§08) — the
  archive's **O1 localisation** reverses this.
- "two of the three geometries required an unpublished internal flow path to be reconstructed … the
  gates we built proved vacuous" / "no as-manufactured [coordinates]" (§04) — the archive supplies
  **as-manufactured geometry**.
- "its tabulated speedline sits behind an HTTP 403 archive … we quote no value from it" (C2) — that is
  exactly the archive that landed; the **vaneless build** removes the stage-only confound (§06).

## 2. Obsolete vs reusable inventory

| document | verdict |
|---|---|
| `tex/main.tex` abstract, `sections/04,08,09`, C3 punchline | **OBSOLETE** (mechanism-unidentified / reconstructed-flowpath / vacuous-gates) |
| `sections/06` (stage-only confound), `07` (mechanism line), `00`,`02` | **PARTIAL** (method survives; conclusions die) |
| `sections/01,03,05` (lit review, correlation audit, aero model) | **CURRENT / REUSABLE** |
| `01-uncertainty.md` (STATED/DERIVED/SCALED + SCALED-band policy) | **CURRENT / REUSABLE** (add a clearance-band line) |
| `02-experiment-register.md` | **PARTIAL** — format reusable; extend with E-R13d/seal-ΔP/vaneless/SUSPENDED |
| `C1-equations` companion | **CURRENT / REUSABLE** — the single most reusable asset |
| `C2-experiments`, `C3-limitations` companions | **PARTIAL** — rig descriptions + methodology survive; conclusion layer dies |
| `CURRENT-NUMBERS.md`, `tex/generated/numbers.tex` | **PARTIAL** — right artifact, regenerate against archive-fed drivers |
| `PHASE-C/D/E/F-PROMPT.md`, `fig05_mixing_lead`, `fig07_hecc_speedline` | **DISCARD** (spent / stale) |

**Carry forward:** C1 equations; `01-uncertainty`; the register format + pre-registration-as-finding;
C2 rig descriptions; sections 01/03/05; surviving figures (fig01/02/04/06 + rig figures); the
macro-only numbers pipeline. **Discard/rewrite:** every mechanism-unidentified/unlocalised
conclusion; the reconstructed-flowpath/vacuous-gate apparatus; the stage-only-confound framing; the
PHASE prompts; the pre-archive anchor numbers.

## 3. The v1/v2 restructure — minimal-breakage (EXACT steps)

`docs/paper/` **is git-tracked** (57 files). The two number generators
(`my_scripts/current_numbers.py` → `docs/paper/CURRENT-NUMBERS.md`; `my_scripts/paper_numbers_tex.py`
→ `docs/paper/tex/generated/numbers.tex`) and the three guard tests
(`tests/validation/test_current_numbers.py`, `test_paper_numbers.py`, `test_paper_numbers_tex.py`)
**hardcode `docs/paper` paths**; the prose scanner reads
`docs/paper/{00-INDEX.md, CURRENT-NUMBERS.md, 02-experiment-register.md, 03-phase-b-findings.md}`.
So move **only untested files**:

**`git mv` into `docs/paper/v1/`:** `tex/main.tex`, `tex/sections/`, `tex/companions/`,
`tex/build-all.sh`, `PHASE-{C,D,E,F}-PROMPT.md`. **Copy (not move)** `tex/refs.bib`, `tex/shared/`,
`tex/generated/` into `v1/tex/` so v1 stays standalone-buildable; add `v1/README.md` ("pre-archive
paper, frozen 2026-07-18; superseded by ../v2; numbers are a frozen snapshot").

**LEAVE IN PLACE** (shared / pipeline / historical, do NOT move or edit): `tex/generated/`,
`tex/refs.bib`, `tex/shared/`, `CURRENT-NUMBERS.md`, `00-INDEX.md`, `01-uncertainty.md`,
`02-experiment-register.md`, `03-phase-b-findings.md`, `figures/`, the generators, the tests.

**Scaffold** `docs/paper/v2/{tex/paperA/sections, tex/paperB/sections, tex/shared, tex/figures}`; copy
`preamble.tex` + `refs.bib` in.

**VERIFY** the three guard tests stay green:
`uv run pytest -q tests/validation/test_current_numbers.py tests/validation/test_paper_numbers.py tests/validation/test_paper_numbers_tex.py`.
If any goes red, the move broke a path — **revert** and reconsider (do not "fix" by editing tests).

## 4. Numbers discipline (macro-only — non-negotiable)

Every number in prose is a `\`-macro from `tex/generated/numbers.tex` or `CURRENT-NUMBERS.md` — never
a typed digit (a hand-typed number has gone stale 9+ times here). **Extend `paper_numbers_tex.py`**
with macros for the P5/P6 results (E-R13d model/measured slopes + the 0.54× ratio; the vaned/vaneless
×1.40 delta; the seal-ΔP null; per-machine signed errors if not already present) — each **computed
from a driver**, never literal. Regenerate; keep the guard tests green. A needed-but-missing number →
`\TODOnum{describe}` placeholder, **never** a raw digit.

## 5. Paper A structure (arXiv IMRAD)

Abstract · Introduction (falsification programme, one-coefficient-set, why the HECC archive) ·
Methods (meanline state chain, slip, internal-vs-parasitic losses, uncertainty tiers) · Machines &
data (Eckardt/HECC/CC3 + archive + as-manufactured geometry) · Validation campaign (P0–P6,
pre-registration discipline) · Results (three-machine signed errors, O1, E-R13d D3, seal-ΔP, TD) ·
Discussion (what survives, SUSPENDED leg, the confound, the M4 fourth machine) · Conclusion.

## 6. Paper B structure (full tutorial)

Abstract · Motivation & scope (**lead with the honest envelope**) · The method taught (state chain,
slip, losses from C1) · Setting up a design (geometry inputs, BCs, the coefficient set) · A worked
design end-to-end with `turbo-design` (with code) · Off-design & the map · Validation envelope &
limitations (falsified-on-map honesty; C3) · Reproducibility (running it, the tests, the numbers
pipeline).

## 7. Integrity guardrails (mandatory for the drafting agents)

- **Never un-falsify.** The model is falsified on the map; HECC's leg is **SUSPENDED** (G0,
  input-side); the residual is structural + localised (O1); one coefficient set, no retuning. The
  paper must not claim the model matches the rig.
- **Never type a number** (macro-only, §4).
- **The structure is the pre-registration** — do not fit prose to a hoped conclusion.
- **M4 is declared future work, not executed here.**
- Nothing submitted or pushed without explicit approval.

## 8. Execution (clean session)

A workflow script for this exact pipeline is persisted at
`~/.claude/projects/.../workflows/scripts/papers-v2-wf_b26b62bf-204.js` (regenerate from this plan if
absent). Phases, all high-tier (**opus**), using the `scientific-paper-writing-skills` skill for
journal-target → IMRAD → abstract-first → pre-submission checklist:

**P0** restructure (§3, verify-or-revert) → **P1** miner (write a shared `v2/tex/FACT-BASE.md`) →
**P2** assets (extend number macros §4; regenerate figures) → **P3** outlines (abstract + figure list
+ paragraph outline per paper) → **P4** drafters (one opus agent per section, macro-only) → **P5**
review (physics-reviewer + validation-auditor/no-un-falsify + paper-writing-checklist + stale-number
scan) → **P6** assemble main.tex per paper, compile if a LaTeX toolchain exists, guard tests green.

Deliverable: reviewable first-draft `.tex` for both papers + PDFs (if toolchain present). **No
submission, no push without approval.**

---

## Fire-prompts (continuity across context restarts)

**Continuity rule.** At the end of each step, before stopping, emit a fenced copy-paste prompt for the
next step (branch, what just finished + where recorded, doc to read, exact next action, hard rules).
Update these prompts if an outcome changes the next action.

### ▶ Start Steps 2–3 (v2) — paste into a clean session, once M4 has concluded

```
Continue the centrifugal programme on branch feat/nasa-hecc. M4 (the fourth-machine validation) has
concluded — its outcome is recorded in docs/new-nasa-data/findings/ (find the M4 result doc). Now do
the documentation/papers update: Steps 2–3 of the master sequence.

Read first:
  1. docs/paper/PAPERS-V2-PLAN.md   (the full v1->v2 plan; on disk but git-excluded — read directly).
  2. docs/plans/README.md → "Beyond P6 — the next programme" (Steps 2–3).

Execute:
  • Step 2 — archive v1: minimal-breakage git mv of the obsolete manuscript ONLY (tex/main.tex,
    tex/sections/, tex/companions/, tex/build-all.sh, PHASE-* prompts) into docs/paper/v1/; LEAVE the
    number pipeline + guard tests + historical .md in place; verify the 3 guard tests green or revert
    (§3).
  • Step 3 — write v2: updated docs/paper/tex base (regenerate numbers; extend paper_numbers_tex.py
    macros for the P5/P6 + M4 results, computed not typed) + two new papers — Paper A (arXiv
    modelling+validation, IMRAD) and Paper B ("Design your own centrifugal compressor with
    turbo-design", full tutorial). Fold in M4's outcome. Use the scientific-paper-writing-skills skill.
    A persisted workflow script may exist (§8) — reuse or regenerate from this plan.

Hard rules: never un-falsify (model falsified on the map, HECC leg SUSPENDED); NEVER type a number
(macro-only; \TODOnum placeholders otherwise); one coefficient set / no retuning; don't touch upstream
turbodesign/ outside centrifugal/; scope ruff to `my_scripts tests`; Paper B leads with the honest
validation envelope, not marketing. Adversarial review before "done": physics + integrity(no-un-
falsify) + paper-writing checklist + stale-number scan. Nothing submitted/pushed without my approval.

At the end, emit the finalize fire-prompt per the continuity rule.
```

### ▶ When v2 drafts are complete → finalize

```
v2 draft complete on branch feat/nasa-hecc. Finalize:
  1. Re-run the review gate (docs/paper/PAPERS-V2-PLAN.md §7): physics + no-un-falsify +
     paper-writing checklist + stale-number scan. Fix mandatory (integrity/number) findings.
  2. Compile both papers; the 3 guard tests green; figures regenerated.
  3. Show me the PDFs + a diff summary and propose submission targets (Paper A -> arXiv;
     Paper B -> venue TBD). NOTHING submitted or pushed without my explicit approval.
```
