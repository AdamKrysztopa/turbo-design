# PHASE D — paste-ready prompt

Project: /Users/adamkrysztopa/projects/aviation/turbo-design, branch feat/nasa-hecc.

## ⛔ READ FIRST, IN ORDER (binding)

```
docs/paper/CURRENT-NUMBERS.md          <- GENERATED + GUARDED. THE ONLY CANONICAL NUMBERS.
docs/PHYSICS-RULES.md
docs/paper/02-experiment-register.md   <- everything already tried and KILLED. Your map.
docs/paper/03-phase-b-findings.md      <- the deep review. IT RETRACTED OUR OWN HEADLINE.
docs/centrifugal/24-the-map.md         <- CONTAINS RETRACTIONS. They are the point.
docs/centrifugal/29-prereg-aungier-secondary.md + 30-r5-result.md   <- THE LAST EXPERIMENT.
docs/centrifugal/28-prereg-aungier.md  <- LOCKED, STILL OPEN, NOT DISCHARGED. DO NOT EDIT IT.
docs/paper/01-uncertainty.md
data/coefficients.md (sections 3.5, 6b, 10, 11, 12)
```

## *** NEVER READ A NUMBER OUT OF A PROSE DOCUMENT. ***

`docs/paper/CURRENT-NUMBERS.md` is **GENERATED** by `my_scripts/current_numbers.py` and **GUARDED**
by `tests/validation/test_current_numbers.py`, which re-solves every machine and **fails if one digit
has drifted**. Every prose document in this repo has been stale at least once — including the
pre-registration written to catch the plan being wrong, the synthesis written to state the mechanism
(it stated the wrong one, TWICE), and **the blocking geometry gate, which re-solved every machine and
then scored its verdict against three constants transcribed from a document.**

**VERIFY THE STATE YOURSELF. RUN THE COMMANDS. DO NOT TRUST THIS BRIEF — it will go stale too.**

```
HEAD = b432852.  git status --short          -> MUST be empty
uv run pytest -q                             -> 347 passed, 4 xfailed
uv run pytest tests/validation/ -q           -> 124 passed   (FREEZE GUARD + OUTPUT GUARD)
git hash-object data/coefficients.md         -> 47a5a94f9512825e05e2796f2d39e727ad8b8279
git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'   -> MUST be empty
```

**IF EITHER GUARD GOES RED, A CONTROL IS CONTAMINATED — STOP.** The output guard going red means the
model MOVED. **Do not regenerate and move on.** Find out *why*, pre-register it if it is a physics
change, and only then regenerate.

---

## WHERE THE PROJECT STANDS

**H_doctrine is the result, and it SURVIVED everything thrown at it.** One frozen coefficient set,
three machines, PR errors of **opposite sign** — so there is no bias to calibrate out. It survived the
geometry gate (no sign flips), the Mach gate (all three machines sit inside M_w1s = 0.826–0.857 with
signs +, −, +), the parasitic gate, E-R3, and now E-R5. **Nothing is tuned. The freeze commit predates
both out-of-sample machines.**

**THE PRESSURE MECHANISM IS UNIDENTIFIED, AND THE LAST OPEN LEAD IS NOW CLOSED — NOT SOLVED.**
E-R5 killed the mixing-station candidate: correcting it makes HECC **worse** and leaves every sign
intact. **Five mechanisms have now been invented and refuted here, two of them by the documents
written to catch the first.** Say so in the abstract.

### E-R5, the headline you must not lose

**Kovář et al. (2021) Eq. (45) is a TYPO, and our code reproduces it faithfully.** Four independent
SECONDARY restatements of Aungier's mixing loss (Güllü 2015 MSc METU — *which cites the book*; Sanz
2016 MSc KTH; Gong & Chen 2014, HELD; Harrison 2020 PhD Purdue Table 2.10 p.57, HELD) **all** place
the tangential at **station 2**. Kovář prints station 1 and is the **sole outlier** — and **Harrison
prints Kovář's equation term-for-term with that ONE subscript different.**

> ## BEING BYTE-FAITHFUL TO A PUBLISHED SOURCE IS NOT THE SAME AS BEING RIGHT.
> No amount of transcription discipline catches this. **Only a second source does.**

**And correcting it ANNIHILATES the term.** At zero blockage on an attached impeller,
`W_sep = W₂ = hypot(Cm₂, W_u2)`, so the corrected loss is **analytically zero**:
Δh_mix falls **2769 / 1735 / 1198 → ≈0 J/kg**. It can fire ONLY through exit blockage or the
`D_eq > 2` stall branch. **A TENTH "term that cannot fire" — and this one is IN THE CANON, not in our
code.** H_doctrine survives (signs unchanged); HECC's gap **WIDENS** +5.30 → +7.21 % — the **EIGHTH**
time honest sourcing moved the model *away* from the measurement.

**NOTHING WAS ADOPTED.** `turbodesign/` carries a docstring-only warning. The ledger blob is unchanged.

---

## YOUR TASK — PHASE D. FOUR TRACKS, IN THIS ORDER.

### D1. ⭐ E-R6 — THE CHOKE EXPERIMENT. **PRE-REGISTER BEFORE YOU PROBE.**

**The finding (F7, `CURRENT-NUMBERS.md` §3):** the HECC model chokes at **5.80 kg/s**; NASA chokes at
**5.24**. **The model passes +10.7 % more flow than the rig**, and the measured speedline goes
*vertical* into choke while the model stays *flat*. **The speedline has the wrong SHAPE, not merely
the wrong design point.**

**Every experiment in the register scores a SCALAR at ONE operating point. Not one of them can see
this.** It was found by plotting the line.

> ### A SPEEDLINE NOTHING PLOTS IS A SPEEDLINE NOTHING CHECKS.

**THE LEAD, and it is strong:** `ImpellerChokeAungier` is **STRUCTURALLY ZERO ON ALL THREE MACHINES**
(`CURRENT-NUMBERS.md` §7). **The choke-loss term literally cannot fire — and the choke flow is 11 %
wrong.** *A term that cannot fire cannot be caught being wrong*, and **this is the bill arriving.**

**Pre-register, in a new `31-prereg-choke.md`, BEFORE you instrument anything:**
- **WHERE** does `Stage.solve` actually raise `Choked`? Which station, which Mach? (`PHYSICS-RULES`
  rule 5: choke is on the **MERIDIONAL** Mach, never `|V|`. Verify the code obeys its own rule.)
- **WHY is `ImpellerChokeAungier` inert on HECC**, which *does* publish a throat area
  (`my_scripts/extract_hecc_throat_areas.py`)? Is `x` never > 0? Is it wired to the wrong area?
- **Predict**, with numbers, what closing the throat/blockage does to the choke flow **and** to the
  design-point PR — *then* run it.
- **Falsifier:** if fixing the choke term moves the design-point PR error materially, this is not a
  separate defect — it is a **candidate for the unidentified pressure mechanism**, and that rewrites
  the paper. **If so, say so; do not bury it because the falsification is the story already drafted.**

**Report it whichever way it lands. Nothing is adopted without a new pre-registration and a new blob.**

### D2. THE PI'S TWO DECISIONS — carry them out, do not re-litigate

1. **`28-prereg-aungier.md`: LEAVE IT BYTE-UNTOUCHED.** A pre-registration is a historical record; you
   supersede it, you never edit it. `29-prereg` already declares it **NOT DISCHARGED** (it locked
   Q1–Q5 against *acquiring the primary*, and the primary was not acquired). It stays **OPEN** and
   still needs the book. **Its stale counterfactuals are flagged in `03-phase-b-findings.md` §5,
   which is where flagging is allowed.**
2. **The choke finding IS a registered experiment.** That is D1.

### D3. ACQUIRE AUNGIER — it is now cheap and it closes two things at once

**Aungier, R.H. (1995), *ASME J. Turbomach.* 117(3):360–366, doi:10.1115/1.2835669 — ~$25 from ASME.**
(Or the 2000 book, ISBN 0-7918-0093-8, by interlibrary loan; every online mirror 403s.)

**READ `28-prereg-aungier.md` AND `29-prereg-aungier-secondary.md` BEFORE OPENING THE PDF. If you open
it first, BOTH experiments are void.** It settles:
- **`28`'s Q1–Q5** (currently NOT discharged), and
- **the algebraic-form split** (`29` §1b): three sources give a **meridional** difference (including
  the only one citing the book), two give a **relative** difference. **They are not algebraically
  equal. We do not get to declare a winner from a head-count.** *(It is moot for PR — both collapse to
  zero — but the paper must state which one Aungier actually wrote.)*

### D4. C1b — THE LITERATURE REVIEW → `docs/paper/04-literature.md`

`13-literature-review.md` is **STALE and RETRACTED IN PLACE — REBUILD, do not extend.**
Two halves, exactly as `PHASE-C-PROMPT.md` §C1b specifies. **The E-R5 sweep already did a third of the
work for you — USE IT** (`29-prereg` §1, `30-r5-result` §2):

**Author lists VERIFIED FROM TITLE PAGES this session — do not re-invent them:**
| the file | the ACTUAL authors |
|---|---|
| `zhang-2021-energies-loss-model-set.pdf` | **Kovář, P.; Tater, A.; Mačák, P.; Vampola, T.** — *not Zhang* |
| `li-2023-machines-loss-models-splitter.pdf` | **Yang, X.; Liu, Y.; Zhao, G.** — *not "Li, Zheng"* |
| `ccsenet-total-pressure-loss-mechanism-centrifugal.pdf` | **Gong, X. & Chen, R. (2014)** — verified for the FIRST time |
| `harrison-2020-purdue-dissertation-slip-work-input.pdf` | **Harrison, H.M. III (2020)**, PhD Purdue |

**NEW sources, found online, NOT HELD locally — mark them so:** Güllü, E. (2015) MSc METU;
Sanz Solaesa, S. (2016) MSc KTH.

**The `USED?` column is the one that matters** — `ADOPTED-INERT` is where *"one coefficient set is NOT
one model"* stops being a caveat and becomes something a reader can point at. **It now has a
headline entry:** `ImpellerChokeAungier` — **inert on ALL THREE machines, and the choke flow is 11 %
wrong.**

**PROVENANCE, NON-NEGOTIABLE:** mark every source HELD / NOT HELD / PAYWALLED (`ls research/papers/`
defines "held"). **NEVER cite an equation number to a paper you have not opened.** Oh 1997, Aungier
2000/1995, Coppage 1956, Jansen 1967, Wiesner 1967 are **ALL NOT HELD** — cite *"X via Y"*, never a
bare *"X"*. **VERIFY EVERY AUTHOR LIST AGAINST THE TITLE PAGE. Getting the physics right is not
evidence that the provenance is right — three fabricated attributions were found on papers that HAD
been read correctly.**

### D5. C3 — THE LAST BLOCKING HOUSEKEEPING ITEM (8f)

**Five tables/figures still have NO regeneration script**: D4 blockage lever, D5 D_f envelope, D6 free
slip factor, `00-INDEX` §4 six-corrections table, and the PDF→CSV digitization pipeline.
**EITHER SCRIPT THEM OR CUT THEM FROM THE PAPER.** (8a–8e, 8g are CLOSED.)

### D6. C2 — THE PAPER. **Only after the PI signs off on the figures.**

arXiv-first, LaTeX, `docs/paper/`, physics.flu-dyn. **The contribution is METHODOLOGICAL AND NEGATIVE.
LEAD WITH IT.**

1. **One frozen coefficient set cannot span three centrifugal machines** — the errors do not share a
   sign, **so there is no bias to calibrate out.**
2. The falsification is **quantified and robust**: geometry gate (no sign flips), Mach gate (three
   machines, one 0.031-wide Mach band, signs +, −, +), parasitic gate.
3. **THE MECHANISM IS UNIDENTIFIED. SAY IT IN THE ABSTRACT.** *Five* mechanisms invented and refuted —
   **two of them by the documents written to catch the first.** That is the most transferable thing here.
4. **STATE THE CONFOUND IN THE ABSTRACT, DO NOT BURY IT.** HECC is a **STAGE** measurand whose vaned
   diffuser runs at D_f = 1.14 — outside every fitted range, which by our own rule is an **error, not
   an extrapolation**. The clean same-measurand opposite-sign pair is **Eckardt(−) vs CC3(+)**, and
   **CC3 can NEVER PASS** (SCALED band, `01-uncertainty.md` rule 2). *The bounding argument that keeps
   HECC in: NASA MEASURED the diffusion system's own P₀ loss at 7.168 % (CR-2014-218114 Table A.5);
   the model sits at 6.84 %. Pushing the entire stationary model to NASA's own measured cap absorbs
   only ~0.37 pt. **The ceiling is INSTRUMENTED, not correlated. HECC's error is impeller-side.***
5. **Only PR is falsified beyond its instrument** (33.5×). η is INSIDE its band; ψ is at 1.3σ.
   **The paper's central claim rests on PR ALONE, and it must say so.**
6. **The methodology findings are the second half:**
   - **"BYTE-FAITHFUL TO A PUBLISHED TYPO"** *(NEW, E-R5 — the sharpest one. Transcription discipline
     cannot catch a wrong source. Only a second source can.)*
   - "a term that cannot fire cannot be caught being wrong" — **now TEN instances**, and the choke
     term is inert on all three machines while the choke flow is 11 % wrong
   - "a test that cannot fire catches nothing" — including **the test written to catch exactly this**
     (P1 scored `== 0.0`; the term is analytically zero but evaluates to 1e-28)
   - **"A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS"** — **THREE figure defects, all found
     by a HUMAN LOOKING AT A PLOT** (the self-intersecting passage; F3's connecting line, which
     asserted the very M_w1s function the figure refutes; F5's callout, which covered a bar).
     **In all three, no number was ever wrong. The automated checks cannot see any of them.**
   - **"A COEFFICIENT LEDGER GUARDS THE NUMBERS YOU THOUGHT TO NAME"** — it stayed 120/120 green
     through both E-R3 defects (factors of two hiding in the *algebra*), which is why
     `CURRENT-NUMBERS.md` + its guard now exist to guard the **outputs**
   - "honest sourcing moved the model AWAY from the measurement" — **now EIGHT times**
   - "verify against the source, not our own summary" — 5 machines, 3 fabricated authors, **and the
     blocking geometry gate scoring itself against a document**
7. **The register (`02-experiment-register.md`) as an appendix.** It saves the next person weeks.

**RE-RUN EVERY NUMBER AND CITE THE SCRIPT THAT PRODUCED IT.**

---

## STANDING RULES — NON-NEGOTIABLE. EVERY ONE HAS BEEN VIOLATED AT LEAST ONCE.

- **Failures are REPORTED, never tuned away. NOTHING IS TUNED. The frozen set is a CONTROL.**
- **NEVER duplicate configuration into a test or a figure — IMPORT it.** (The self-intersecting
  passage WAS a hand-typed copy of a geometry that already existed in a CSV.)
- **A model that returns zero is not conservative — it is UNTESTABLE.** A test that cannot fire catches
  nothing. A geometry nothing plots is a geometry nothing checks. **A bar nothing shows is a bar
  nobody checks.** A ledger guards only what it names.
- **An explanation is part of the provenance system:** a wrong one propagates exactly like a wrong
  coefficient. **FIVE have been invented and refuted here.**
- **NEVER bare `ruff format .`** — scope it: `uv run ruff format turbodesign/centrifugal/ tests/ my_scripts/`
- **Do NOT `git add -A`. Do NOT squash. ONE COMMIT PER LOGICAL UNIT.**
- Numbers over adjectives.
