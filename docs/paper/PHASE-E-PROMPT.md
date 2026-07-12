# PHASE E — paste-ready prompt

Project: `/Users/adamkrysztopa/projects/aviation/turbo-design`, branch `feat/nasa-hecc`.

## ⛔ READ FIRST, IN ORDER (binding)

```
docs/paper/CURRENT-NUMBERS.md      <- GENERATED + GUARDED. THE ONLY CANONICAL NUMBERS.
docs/PHYSICS-RULES.md
docs/BLOCKED.md                    <- what we CANNOT do. ⚠️ NOW STALE — Phase E fixes it.
docs/PAPERS-TO-GET.md              <- what we NOW HOLD. Read this before claiming anything is unheld.
docs/paper/02-experiment-register.md   <- everything already tried and KILLED. Your map.
docs/centrifugal/32-r6-result.md   (choke)      36-r8-result.md  (exit BC)
docs/centrifugal/34-r7-result.md   (blade count) 39-r9-result.md ⭐ (HECC impeller-only)
docs/centrifugal/37-hecc-vaneless-acquisition.md
```

## *** NEVER READ A NUMBER OUT OF A PROSE DOCUMENT. ***

`CURRENT-NUMBERS.md` is **GENERATED** by `my_scripts/current_numbers.py` and **GUARDED** by
`tests/validation/test_current_numbers.py`, which re-solves every machine and fails if one digit has
drifted. **Every prose document in this repo has been stale at least once** — including the
pre-registration written to catch the plan being wrong, and the blocking geometry gate, which
re-solved every machine and then scored its verdict against three transcribed constants.

**VERIFY THE STATE YOURSELF. DO NOT TRUST THIS BRIEF — IT WILL GO STALE TOO.**

```
git status --short                          -> MUST be empty
uv run pytest -q                            -> 347 passed, 4 xfailed
uv run pytest tests/validation/ -q          -> 124 passed  (FREEZE GUARD + OUTPUT GUARD)
git hash-object data/coefficients.md        -> 47a5a94f9512825e05e2796f2d39e727ad8b8279
git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'  -> MUST be empty
```

**IF EITHER GUARD GOES RED, A CONTROL IS CONTAMINATED — STOP.**

---

## WHERE THE PROJECT STANDS (Phase D closed all of this)

**H_doctrine SURVIVED everything.** One frozen coefficient set, three machines, PR errors of **opposite
sign** — so there is no bias to calibrate out. Nothing is tuned. The freeze predates both out-of-sample
machines.

**Phase D's five results, all pre-registered before the counterfactual:**

- **E-R6 (choke):** the model chokes on the wrong component (the diffuser's **exit annulus**; two throat
  areas sit populated and **unread by continuity**). But wiring the throat in moves choke only
  **5.80 → 5.78 kg/s**. **WHY it failed is the result:** the model's diffuser-inlet **P₀ is +11.9 % too
  high**, and since `mdot_choke ∝ P₀` that **IS** the +10.7 % choke error. **NOT a second, independent
  falsification — ONE DEFECT, TWO SIGNATURES.** Retracted from `CURRENT-NUMBERS.md`.
- **E-R7 (blade count):** **E-R2b's Z-sweep ran in the ONLY DIRECTION THAT COULD NOT FIRE** (raising Z
  drives `D_eq` down, deeper into the unstalled branch where Z drops out **by construction**). Z is
  **dormant, not dead** — worth **2.01 pp** on a stalled point.
- **E-R8 (exit BC):** the model is **CONFIGURATION-BLIND** — delete the entire downstream flow path and
  the impeller is **bit-identical**. Eckardt's rig was **deliberately built** to make that true (a
  throttle ring **choked by design**: *"downstream disturbances cannot react on the bladeless
  diffuser"*); HECC's and CC3's were not. **A LEAD, NOT A MECHANISM. Not claimed as one.**
- ⭐ **E-R9 (THE BIG ONE):** **HECC IS FALSIFIED AS AN IMPELLER-ONLY MEASURAND, +4.40 %**, against NASA's
  own **measured** impeller PR (CR Table A.5(b)), at a **verified-identical rating plane (r/r₂ = 1.0719)**.
  **THE STAGE CONFOUND IS NOT LOAD-BEARING.** The clean opposite-sign pair is now
  **Eckardt(−4.51 %) vs HECC-impeller(+4.40 %)** — both impeller-only, both measured. **CC3 IS DEMOTED
  FROM LOAD-BEARING TO CORROBORATING; the central claim NO LONGER RESTS ON THE MACHINE THAT CAN NEVER
  PASS.** *(Methodology finding: the 7.168 % loss cap we cite in three documents is the LAST COLUMN OF
  THE SAME ROW whose THIRD column is that impeller-only target. **We read one column and never looked at
  its neighbour.**)*
- **The error GROWS WITH FLOW in BOTH channels** (+2.80→+5.89 % impeller; +5.30→+11.9 % pressure). Every
  experiment in the register scores a **scalar at ONE operating point**, so **not one of them can see it.**

### 🛑 AND THE ACQUISITION CHANGED EVERYTHING. ~10 PAPERS ARRIVED.

**`docs/BLOCKED.md` IS NOW STALE AND SAYS "NOT HELD" ABOUT PAPERS SITTING IN `research/papers/`.**
**FIXING IT IS TASK E5. Read `docs/PAPERS-TO-GET.md` FIRST.**

**Newly held: Aungier 1995 (UNOPENED), Oh 1997, Wiesner 1967, Daily & Nece 1960, Coppage 1956,
Lieblein RM E53D01 + RM E57A28, Carter 1950, Pampreen 1981, Rodgers 1964, Kosuge 1982, Meroni 2018.**

**And they already say this, from the PRIMARIES:**

| the model uses… | fitted to… | our machines |
|---|---|---|
| **Oh's loss set** (`OhLossSet` — OURS) | **FOUR impellers. THREE are Eckardt's** + KIMM. Subsonic (M_w1s≈0.65), PR≈2.2, **NO SPLITTERS** | HECC/CC3: **splittered, PR 4–4.7** |
| **Aungier's terms** | his own abstract: *"pressure ratios up to about **3.5**"* | HECC **4.68**, CC3 **~4.0** — **OUTSIDE** |
| **Coppage's 0.05** — **the LARGEST internal loss** | *"can only be regarded as **HYPOTHESES**"* — **his own words**, WADC TR 55-257 p.11 | — |
| **Lieblein's `D_eq = 2`** | *"stall was **TAKEN** to occur at 2.0 … **considerably larger values** [occur]"* | Eckardt sits **0.07 %** from it |
| **Wiesner slip** (the DEFAULT) | a fit to **Busemann's 1928 INVISCID, 2-D, NO-SPLITTER** theory | splittered ⇒ **no defined Z** |
| **exit BC** | **DOES NOT EXIST IN THE MODEL** | — |

> ## THE ONE MACHINE INSIDE EVERY SOURCE'S STATED RANGE IS THE ONE MACHINE WITH THE NEGATIVE SIGN.

**THE CONTRIBUTION IS NO LONGER *"the mechanism is unidentified."*** It is:
**these correlations were never shown a machine of this class, MOST NEVER PUBLISHED A RANGE AT ALL, and
therefore NOBODY USING THEM CAN KNOW THEY ARE EXTRAPOLATING.**

---

## YOUR TASK — PHASE E. IN THIS ORDER.

### E1. ⭐ OPEN AUNGIER 1995. **THE PROCEDURE IS BINDING.**

`research/papers/AUNGIER_1995_DO-NOT-OPEN-BEFORE-READING-28-AND-29-PREREG.pdf` **(the filename IS the
guard).**

> 🛑 **READ `docs/centrifugal/28-prereg-aungier.md` AND `29-prereg-aungier-secondary.md` IN FULL,
> BEFORE OPENING THE PDF. THEY LOCK Q1–Q5 *AGAINST ACQUIRING THE PRIMARY*. IF YOU OPEN IT FIRST,
> BOTH EXPERIMENTS ARE VOID.** *(`28-prereg` is **STILL OPEN, NOT DISCHARGED**. Do NOT edit it —
> a pre-registration is a historical record. Supersede it.)*

**Then answer, from the primary, and write `docs/centrifugal/40-aungier-primary-result.md`:**
1. **Q1–Q5 of `28-prereg`** — discharge them.
2. **The mixing-loss ALGEBRAIC FORM.** Three secondaries give a **meridional** difference, two give a
   **relative** one. **They are NOT algebraically equal.** Which did Aungier write? **And which
   STATION is the tangential at** — Kovář prints **1** and is the sole outlier against four sources.
3. ⭐ **DID HIS ~100-STAGE CALIBRATION SET CONTAIN SPLITTERS OR TRANSONIC INDUCERS AT ALL?** *(This is
   the question the whole correlations review turns on.)* Confirm **φ = 0.009–0.15, PR ≤ 3.5**.
4. **The LEAKAGE loss's missing factor** — `ImpellerLeakageAungier` is **dimensionally broken (m/s, not
   J/kg)** and we refused to guess. **Aungier settles it.**

### E2. MINE OH 1997 — `research/papers/oh_yoon_chung_1997_loss_model_set.pdf`

**It is the source of `OhLossSet`. It states its own validation base: three Eckardt impellers (O, A, B)
+ KIMM.** Extract, into E3's document:
- **The KIMM impeller's specs (Table 1): splitters? PR? tip Mach? backsweep?**
- **ANY stated α₂ bound** for `8e-5·sinh(3.5·α₂³)`. **Our 70° guard is OUR OWN INVENTION** — the ledger
  says so verbatim: *"A TRIPWIRE, NOT PHYSICS… Do not cite it as Oh's."* **We run at 76.4° / 78.2°.**
- Whether Oh's own set contains **choke** and **entrance-diffusion** losses. *(It does NOT — we ADDED
  Aungier's. **So the frozen set is a HYBRID THAT NO PUBLISHED PAPER EVER VALIDATED AS A SET.**)*

### E3. ⭐ WRITE `docs/ASSUMPTIONS-AND-CORRELATIONS.md`

**Four layers. This becomes a section of the paper directly.**

- **A — MODEL ASSUMPTIONS (not correlations).** ~19 exist. For each: *stated? tested? what would falsify
  it?* Load-bearing ones: **no exit BC; no transonic/shock path; no impeller↔diffuser matching
  iteration (stationary rows solve one-way, no upstream feedback); parasitic heat assumed generated
  OUTSIDE the passage; no volute; no prewhirl; single streamline.**
- **B — CORRELATION AUDIT**, one row each: **PHYSICS or FIT?** · source experiment · **fitted range** ·
  our three machines' values · **IN / OUT / UNKNOWN**.
  **Of ~20 correlations, exactly FOUR carry a written validity range.** Everything else: **NO RANGE
  STATED.** *(Now re-check every "unknown" against the newly-held primaries.)*
- **C — THE OUT-OF-RANGE REGISTER.** Where we **must** fail.
- **D — WHAT IS MISSING** — physics with **no term at all**.

> **THE TRAP, AND IT IS THE WHOLE DIFFICULTY:** the out-of-range correlations we can *see*
> (Oh's α₂ = 76–78°) are **PARASITIC**, and **by rule 6 they CANNOT move pressure** — D2/G7 measured it:
> deleting the entire term (90 % of parasitic work) moves PR **−0.20 %** against a +5.30 % error.
> **It corrupts ψ and η. IT IS NOT THE PRESSURE MECHANISM. Do not re-propose it as one.**

> ### 🛑 THE GALVAS/SHOCK ARGUMENT IS **REJECTED**. IT WILL LOOK COMPELLING. IT IS WRONG.
> **A Phase-D research agent proposed it and it was thrown out. It will be proposed again — kill it
> again.** Galvas (TN D-7487/D-6729, **held**) writes that neglecting inducer shock losses makes
> predicted PR *"**greater than that attainable experimentally**"* — **which is our exact sign.** It is
> a **pattern-match, not an inference:**
> - **Galvas's caveat is conditioned on relative Mach numbers *"appreciably in excess of unity."*
>   OURS ARE M_w1s = 0.65 / 0.84 / 0.83 — ALL SUBSONIC. THE CONDITION IS NOT MET.**
> - **The Mach gate ALREADY KILLED IT:** at **matched** M_w1s ≈ 0.85, Eckardt is **−6.99 %** and HECC
>   **+5.30 %**. **A missing shock loss would have pushed BOTH HIGH. It did not. H_Mach IS DEAD.**
> - Re-verified against the primary this session: **"no contradiction"** — the rejection stands.
>
> *(Galvas's OTHER two caveats do NOT depend on inducer Mach and remain live — the channel-diffuser
> data being "valid only in the subsonic flow regime" (that is the **DIFFUSER THROAT**, not the
> inducer), and the impeller-limited-flow warning. **They are separate arguments and NEITHER rescues
> the shock hypothesis.**)*
>
> **THE HARD, PUBLISHED, NUMERICAL RANGE VIOLATION IS AUNGIER'S PR ≤ 3.5 — WHICH IS MACH-INDEPENDENT,
> AND WHICH HECC (4.68) AND CC3 (~4.0) BOTH BREACH WHILE ECKARDT (2.22) DOES NOT.**

### E4. THE CODE UPDATE. **PRE-REGISTER IT. IT MOVES EVERY NUMBER.**

**Two defects were left broken FOR ONE STATED REASON: *"do not guess the missing factor — wait for the
primary."* THE PRIMARY IS NOW HELD.** We **cannot** publish a model we know carries a typo while
holding the paper that resolves it.

Write `docs/centrifugal/41-prereg-adoption.md`, **COMMIT IT**, then run:
1. **The mixing-loss station** (E-R5: correcting it makes HECC **+5.30 % → +7.21 %** — *worse*, and the
   **8th** time honest sourcing moved the model AWAY from the measurement).
2. **The leakage dimension fix.**

**Predict, and lock:** **H_doctrine SURVIVES** (E-R5 measured **−1.68 / +7.21 / +20.86** — signs intact).
**IF ANY SIGN FLIPS, H_doctrine IS DEAD AND THAT IS THE HEADLINE.**

**ADOPTION REQUIRES: the pre-registration, the PI's sign-off, a NEW LEDGER BLOB, and a full
`CURRENT-NUMBERS.md` regeneration.** Every prose doc citing a moved number must then be updated.
**Report BOTH the frozen-set and corrected-set results. The frozen set remains the CONTROL.**

### E5. PROVENANCE SWEEP — `BLOCKED.md` IS LYING NOW

- **Retire every "NOT HELD" entry for a paper now in `research/papers/`.** Promote *"X via Y"* to a
  **direct** citation wherever the primary is now held.
- **`data/coefficients.md`: downgrade `D_eq = 2` from *"Lieblein stall threshold (VERIFIED)"*** — the
  attribution is right, **the CHARACTERISATION is wrong.** It is a **CALCULATION CHOICE**, and its
  author says larger values occur **without stall**. His data is a **low-speed 2-D AXIAL cascade at
  Re = 2–4.5×10⁵**, applied here to a **RADIAL impeller's mixing loss**.
- 🛑 **FIX THE JANSEN CITATION. IT IS NOT IN NASA SP-304.** It is IMechE, *Internal Aerodynamics*, 1970,
  pp. 133–146 (**LCCN 72180515**, no DOI). SP-304's only Jansen paper is a **blade-design** method.
- 🛑 **"Aungier and Cassin (2003)" (cited by Harrison 2020) APPEARS TO BE A CORRUPT CITATION** —
  **Crossref has ZERO authors named Cassin on any compressor work.** Harrison 2020 **is held**: read
  what he actually printed. **Do not propagate it.**
- **OCR Coppage** (image-only) — the *"can only be regarded as **hypotheses**"* sentence **must be
  quoted exactly**; it concerns the **largest internal loss in the model**.
- **Strike *"real inducers run 2–8 % blockage"*** from `02-experiment-register.md:282`,
  `STATUS.md:131`, `11-blade-angle-discrepancy.md:167` — **UNCITED FOLKLORE**, found while searching
  for a source *for it*.

### E6. UPDATE THE REGISTER — `02-experiment-register.md`

Add **E-R6, E-R7, E-R8, E-R9** (+ E4's adoption). **The register is the paper's appendix and it saves
the next person weeks.** Also update `24-the-map.md` and `01-uncertainty.md` *(new debt: on a
**splittered** machine, a **stalled** point carries a **~2 pp Z-convention uncertainty** that the budget
has no line for)*.

### E7. THE LaTeX SKELETON + ⭐ THE NUMBERS GUARD. **BUILD THE GUARD FIRST.**

arXiv-first, LaTeX, `docs/paper/`, **physics.flu-dyn**.

> ## 🛑 BUILD THE NUMBERS GUARD BEFORE ANY AGENT WRITES A WORD OF PROSE.
> **Every number in the `.tex` must resolve to `CURRENT-NUMBERS.md` or a named script, and a test must
> FAIL if it drifts.** **EIGHT** stale/invented numbers have reached a document in this project —
> including **the blocking geometry gate, which re-solved every machine and then scored itself against
> three transcribed constants.** **A nine-agent fan-out without this guard is a NINE-FOLD MULTIPLIER ON
> OUR SINGLE WORST FAILURE MODE.**

**Sections:**
1. Literature & experiments review
2. Experiments summary *(← the register)*
3. **Correlations & physics available and analysed** *(← E3)*
4. Analysed geometries & boundary conditions *(← E-R8: all three rigs sourced — stations, throttles,
   and Eckardt's deliberately **choked** throttle ring)*
5. Aero model update — the centrifugal addon *(S0–S8, R1–R13)*
6. Modelling & validation vs test *(← E-R9 makes this much stronger)*
7. Results analysis
8. **What we missed — and why** *(← THE CONTRIBUTION)*
9. Summary & recommendations

### E8. THE FAN-OUT

- **One Opus agent per section.** *(If an agent must RUN something, it may delegate execution.)*
- **Every agent gets the same briefing pack:** `CURRENT-NUMBERS.md` (**THE ONLY SOURCE OF NUMBERS**),
  `BLOCKED.md`, `PAPERS-TO-GET.md`, `PHYSICS-RULES.md`, `02-experiment-register.md`.
- **One Opus collector** assembles.
- **TWO reviewers, DIFFERENT LENSES — not two generic passes:**
  - **A — ADVERSARIAL PHYSICS:** try to **refute** every claim. Rule-6 violations, frame errors,
    out-of-range use.
  - **B — PROVENANCE AUDITOR:** every citation → **HELD / NOT HELD / SECONDARY**; every number → **which
    script produced it**. ***This is the one that catches fabrications. WE HAVE HAD THREE.***

---

## THE PAPER'S SPINE — lead with it

1. **One frozen coefficient set cannot span three centrifugal machines** — the errors **do not share a
   sign**, so **there is no bias to calibrate out.**
2. **The falsification is quantified and robust:** geometry gate (no sign flips), Mach gate, parasitic
   gate — **and now E-R9: it survives stripping the ENTIRE diffusion system.**
3. ⭐ **AND WE NOW KNOW WHY.** **The correlations were never shown a machine of this class.** Oh's set:
   **four impellers, three of them Eckardt's, subsonic, PR 2.2, no splitters.** Aungier: **PR ≤ 3.5.**
   Coppage's dominant coefficient: **"a hypothesis," in his own words.** Lieblein's threshold: **"taken"
   to be 2.0.** Wiesner: **a fit to inviscid 1928 theory with no splitters.**
   **MOST OF THESE CORRELATIONS NEVER PUBLISHED A RANGE AT ALL — SO NOBODY USING THEM CAN KNOW THEY ARE
   EXTRAPOLATING.**
4. **Only PR is falsified beyond its instrument** (33.5×). η is INSIDE its band; ψ is at 1.3σ. **The
   central claim rests on PR ALONE, and the paper must say so.**
5. **The methodology findings are the second half:**
   - **"BYTE-FAITHFUL TO A PUBLISHED TYPO"** — transcription discipline cannot catch a wrong source.
     **Only a second source can.**
   - **"A SWEEP THAT ONLY GOES ONE WAY IS A TEST THAT CANNOT FIRE"** (E-R7) — *and the extremity
     (Z = 10⁶) LOOKED like thoroughness. It was in the safe direction.*
   - **"A COLUMN NOBODY READS IS A MEASUREMENT NOBODY USES"** (E-R9) — we built an elaborate defence of
     a confound we did not have, and **the refutation was one column to the left, in a file we had
     already parsed.**
   - **"A term that cannot fire cannot be caught being wrong"** — **eleven instances.**
   - **"A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS"** — three figure defects, **all found by
     a human looking at a plot.**
   - **"Honest sourcing moved the model AWAY from the measurement"** — **eight times.**
   - **FIVE mechanisms invented and refuted, TWO of them by the documents written to catch the first.**
     **And in Phase D, BOTH pre-registrations named the right number and the WRONG REASON.**

---

## STANDING RULES — NON-NEGOTIABLE. EVERY ONE HAS BEEN VIOLATED AT LEAST ONCE.

- **Failures are REPORTED, never tuned away. NOTHING IS TUNED. The frozen set is a CONTROL.**
- **Pre-register BEFORE the counterfactual. COMMIT IT FIRST.** A prereg corrected after seeing the
  answer is not a prereg. **NEVER edit a locked one — supersede it.**
- **NEVER cite an equation number to a paper you have not opened.** *(It happened — R8.)*
- **NEVER duplicate configuration into a test or a figure — IMPORT it.**
- **A model that returns zero is not conservative — it is UNTESTABLE.** A test that cannot fire catches
  nothing.
- **Score against a PHYSICAL tolerance, never `== 0.0`.** *(The test written to catch exactly this
  printed CONFIRMED against a term that evaluates to 1e-28.)*
- **NEVER bare `ruff format .`** — scope it: `uv run ruff format turbodesign/centrifugal/ tests/ my_scripts/`
- **Do NOT `git add -A`. Do NOT squash. ONE COMMIT PER LOGICAL UNIT.**
- **Numbers over adjectives.**
