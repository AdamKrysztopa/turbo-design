# PHASE F — paste-ready prompt. **THE PAPER. WAVE 2, THE COLLECTOR, THE REVIEWERS.**

Project: `/Users/adamkrysztopa/projects/aviation/turbo-design`, branch `feat/nasa-hecc`.

---

## ⛔ VERIFY THE STATE YOURSELF. **DO NOT TRUST THIS BRIEF — IT WILL GO STALE TOO.**

```bash
git log -1 --format='%h'                 # -> 8e99290 (or later)
git status --short                       # -> EMPTY
uv run pytest -q                         # -> 368 passed, 4 xfailed, 0 SKIPPED
uv run pytest tests/validation/ -q       # -> 145 passed
git hash-object data/coefficients.md     # -> 71c3521ac434d95c73935fb5b3924981ccf66932
grep -c newcommand docs/paper/tex/generated/numbers.tex   # -> 80
```

**IF ANY GUARD IS RED OR ANY TEST IS *SKIPPED*, STOP.** *A guard that does not run is not a
guard — this project has now made that mistake twice, once in the freeze guard on its own
first run, and once by me, in the provenance guard I wrote to prevent it.*

---

## ⛔ READ FIRST, IN THIS ORDER

```
docs/paper/tex/BRIEFING.md              <- THE CONTRACT. Binding on every agent.
docs/paper/CURRENT-NUMBERS.md           <- GENERATED + GUARDED. THE ONLY CANONICAL NUMBERS.
docs/paper/tex/generated/numbers.tex    <- THE MACROS. The paper's numbers ARE these.
docs/SOURCES.md                         <- GENERATED + GUARDED. HELD / NOT HELD. It cannot lie.
docs/ASSUMPTIONS-AND-CORRELATIONS.md    <- the correlation audit (S3's backbone)
docs/paper/02-experiment-register.md    <- 72 experiments. Everything tried and KILLED.
docs/PHYSICS-RULES.md                   <- rule 6 is non-negotiable
docs/centrifugal/42-r11-result.md       <- READ S7, S8, S9. THREE CORRECTIONS TO EARLIER CLAIMS.
```

## 🛑 THE TWO ABSOLUTE RULES

1. **NEVER TYPE A NUMBER.** Write `\PRHecc`, never `+5.50\%`. **If a number has no macro, that
   is a FINDING — report it, do NOT type it, do NOT round one you found in prose.**
   *A hand-typed number has gone stale in this project at least NINE times — including inside
   `CURRENT-NUMBERS.md`, the file built to prevent stale numbers, and inside a blocking gate
   that re-solved every machine and then scored itself against three transcribed constants.*
2. **NEVER CITE A SOURCE YOU HAVE NOT OPENED.** *A SHELF IS NOT A SEARCH.*

---

## WHERE THE PAPER STANDS

**Scaffold (E7) — DONE and GREEN.** `docs/paper/tex/`: `main.tex` (arXiv, `physics.flu-dyn`),
nine disjoint `sections/*.tex`, `refs.bib` (20 entries, each carrying its held/not-held status
**and the caveat that matters**), `BRIEFING.md`, and **`generated/numbers.tex` — 80 macros,
re-solved from the model on every run.**

**Three guards, all live, none skipped:**

| guard | protects |
|---|---|
| `data/coefficients.md` + `test_frozen_coefficients.py` | the model's **INPUTS** |
| `CURRENT-NUMBERS.md` + `test_current_numbers.py` | the model's **OUTPUTS** |
| `numbers.tex` + `test_paper_numbers_tex.py` | **the paper's numbers** — *and it asserts the SIGNS STILL DISAGREE. That is H_doctrine as a unit test.* |
| `docs/SOURCES.md` + `test_sources_manifest.py` | the model's **PROVENANCE** |
| `test_paper_numbers.py` | **the paper == the canonical document** |

**Wave 1 (§1–§5) — WRITTEN, ~14 700 words.** §1 literature · §2 experiments summary ·
§3 correlations *(the central section)* · §4 geometries & BCs · §5 the centrifugal addon.

---

## YOUR TASK — PHASE F. IN THIS ORDER.

### F1. ⭐ **ADD THE MISSING MACROS FIRST. WAVE 2 CANNOT BE WRITTEN WITHOUT THEM.**

Wave 1's agents each reported the numbers they needed and **did not have**. They wrote around
them with adjectives rather than typing a digit — **which is the rule working, and also a list
of what the paper currently CANNOT STATE.** Some of it is load-bearing:

- ⭐ **the REQUIRED-INTERNAL-LOSS gaps** per machine — **THE SURVIVING RESULT OF THE PROJECT,
  and the paper cannot currently print it.**
- ⭐ **the PARASITIC GATE**: ΔPR and Δψ when 90 % of parasitic work is deleted — **the
  measurement that FORBIDS the α₂ mechanism.** §3 had to write *"essentially unmoved"*: an
  adjective, exactly where the house style demands a number.
- ⭐ **HECC's IMPELLER-ONLY error (E-R9)** — the cleanest same-measurand result in the paper.
- the measuring stations (`r₃/r₂`), the `Cd` we did **NOT** fit, `D_f` / `ε/b₂` / `Re_df` /
  `Z_main` per machine, the geometry-gate spreads, the `f_c`-vs-flow variation.

Add them to `my_scripts/paper_numbers_tex.py`, **re-solved, never transcribed.** Then
`uv run python my_scripts/paper_numbers_tex.py` and confirm the guard is green.

> ### 🛑 AND DISAMBIGUATE THE TWO NINES.
> `\NHonestSourcingAway` = *"nine times honest sourcing moved the model AWAY from the
> measurement."* `BRIEFING.md` rule 1 separately says *"a hand-typed number has gone stale nine
> times."* **THESE ARE NOT THE SAME NINE.** The collector **will** conflate them in the
> abstract. Fix it before it does.

### F2. WAVE 2 — §6, §7, §8. **ONE OPUS AGENT EACH. LAUNCH IN PARALLEL.**

Every agent gets the same pack: `BRIEFING.md`, `CURRENT-NUMBERS.md`, `numbers.tex`,
`SOURCES.md`, `ASSUMPTIONS-AND-CORRELATIONS.md`, `02-experiment-register.md`. **Each edits
ONLY its own `sections/NN-*.tex`.**

- **§6 — Modelling and validation against test.** The three machines, the frozen set as a
  CONTROL, the adoption (three primary-sourced corrections, **zero free parameters added, two
  of which make the model WORSE — adopted anyway**), and the validation protocol: **one
  coefficient set, all machines, no per-machine retuning.**
- **§7 — Results analysis.** The signed errors; **the errors do not share a sign, so there is
  no bias to calibrate out**; the gates (geometry, Mach, parasitic, diffusion-system); the
  speedline and choke — ⚠️ **ONE DEFECT, TWO SIGNATURES. Do NOT double-count choke as a second
  falsification.** ⚠️ **ONLY PR is falsified beyond its instrument (`\KPR`); η is INSIDE its
  band; ψ is at `\KPsi`. THE CENTRAL CLAIM RESTS ON PR ALONE AND THE PAPER MUST SAY SO.**
- **§8 — ⭐ WHAT WE MISSED, AND WHY. THIS IS THE CONTRIBUTION. Write it LAST of the three.**
  **`\NWithPublishedRange` of `\NCorrelations` correlations published a validity range.**
  Aungier's is the only one — and **φ does not discriminate (all three machines are inside
  it); the violation is on PRESSURE RATIO ALONE.** **The one machine inside the only published
  range is the one carrying the negative sign.** Coppage's disowned expression is now the
  largest internal loss on all three. **`\NMechanismsProposed` mechanisms proposed,
  `\NMechanismsRefuted` refuted — the pressure mechanism REMAINS UNIDENTIFIED, and now stands
  against a model given every correction its own sources publish.**

### F3. THE COLLECTOR — **ONE OPUS AGENT.**
Writes **§9 (summary & recommendations)** and **the abstract** — *after* reading all eight
finished sections. Harmonises voice, kills duplication, fixes cross-references. **A summary
written in parallel with what it summarises is fiction.**

### F4. THE TWO REVIEWERS — **DIFFERENT LENSES. NOT TWO GENERIC PASSES.**
- **A — ADVERSARIAL PHYSICS.** Try to **REFUTE** every claim. Rule-6 violations, frame errors,
  out-of-range use, double-counting. **The GALVAS/shock argument WILL be re-proposed — kill it
  again.**
- **B — PROVENANCE AUDITOR.** Every citation → **HELD / NOT HELD / SECONDARY**. Every number →
  **which script emitted it.** ***THIS IS THE ONE THAT CATCHES FABRICATIONS. WE HAVE HAD FOUR.***

### F5. BUILD IT. `cd docs/paper/tex && latexmk -pdf main.tex`. Fix until it compiles clean.

---

## 🛑 WHAT THE PAPER MUST **NOT** CLAIM — every one of these was tried and killed

- ❌ **That the pressure mechanism is identified. IT IS NOT.**
- ❌ **THE GALVAS/SHOCK ARGUMENT.** It looks compelling and it is **REJECTED**: his caveat needs
  relative Mach *"appreciably in excess of unity"*; ours are `\MwisEck` / `\MwisHecc` /
  `\MwisCthree`, **all subsonic.** And the **Mach gate** killed it — at **matched** Mach
  (`\MachGateMwisEck` vs `\MwisHecc`) the errors have **OPPOSITE SIGNS** (`\MachGatePREck` vs
  `\PRHecc`). A missing shock loss pushes **BOTH** high. **It did not.**
  ⚠️ **Use `\MachGate*` for this argument — NOT `\MwisEck`, which is a DIFFERENT operating point.**
- ❌ **That Oh's out-of-range α₂ explains the pressure error.** **Rule 6 forbids it**, and it
  was measured. It is PARASITIC. **It corrupts ψ and η. IT CANNOT MOVE PRESSURE.**
- ❌ **That Aungier's calibration set had no splitters.** **HE NEVER SAYS.** The honest — and
  **stronger** — claim: **he never published the information that would tell you.**
- ❌ **That choke is a second, independent falsification.** **ONE DEFECT, TWO SIGNATURES.**
- ❌ **CC3 as a PASS.** Structurally impossible: its band is **SCALED**. It can only FAIL or be
  INCONCLUSIVE.
- ⚠️ **Quote Coppage PRECISELY.** He disowns **the expressions for TWO losses** — *"too meager
  to be of much assistance … can only be regarded as hypotheses"* — **NOT "his coefficients"
  as a class**, and he **defends disk and skin friction as "already well-established."**
  Blade loading **is** one of the two he names, **so the claim stands** — but over-quoting him
  is a misattribution, and this project has already had four citation defects.

---

## STANDING RULES — **EVERY ONE HAS BEEN VIOLATED AT LEAST ONCE**

- **Failures are REPORTED, never tuned away.** Nothing is tuned. **Two of the three adopted
  corrections make the model WORSE. That is the point.**
- **Pre-register BEFORE the counterfactual. COMMIT IT FIRST. NEVER edit a locked prereg —
  supersede it.**
- **NEVER cite an equation number to a paper you have not opened.** *(It happened — R8.)*
- **NEVER duplicate configuration into a test, a figure, or a section — IMPORT it.**
- **A model that returns zero is not conservative — it is UNTESTABLE.** *(Twelve terms that
  cannot fire. One is in the published canon. One we wrote ourselves.)*
- **NEVER bare `ruff format .`** — scope it:
  `uv run ruff format turbodesign/centrifugal/ tests/ my_scripts/`
- **Do NOT `git add -A` blindly. Do NOT squash. ONE COMMIT PER LOGICAL UNIT.**
- **Numbers over adjectives.**

---

## AND THE THING THIS PROJECT KEEPS RE-LEARNING

> ### **A GUARD THAT DOES NOT RUN IS NOT A GUARD.**
> ### **A TERM THAT CANNOT FIRE CANNOT BE CAUGHT BEING WRONG.**
> ### **A SHELF IS NOT A SEARCH.**
> ### **AND A PARSER THAT MANGLES THE SOURCE OF TRUTH TURNS A GUARD INTO A RANDOM NUMBER GENERATOR.**
>
> *The last one is mine, from this week. I wrote a guard, applied its TeX rules to markdown,
> deleted everything after the first `%` on every line of the canonical file, and made it
> report genuinely canonical numbers as invented. **It caught me on the next run.***
>
> **Assume you will do something like this. Build so that it is caught.**
