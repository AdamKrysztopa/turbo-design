# ADVERSARIAL AUDIT — the NASA HECC Data Archive against a FALSIFIED-ON-THE-MAP result

**Date: 2026-07-17.** Branch: `feat/centrifugal-meanline`. Task: READ-ONLY. Nothing was modified.
Archive: `/Users/adamkrysztopa/projects/aviation/turbo-design/data/NASA-HECC-Data-Archive` (226 files, read-only mode `dr-xr-xr-x`, git-excluded via `.git/info/exclude:24`).

> ## PROVENANCE OF EVERY NUMBER IN THIS DOCUMENT
> - Numbers describing **the archive** were computed by scripts run during this audit; each is
>   labelled `[computed]` with the command shown. They are re-derivable, not remembered.
> - Numbers describing **the baseline** are quoted from `git show feat/nasa-hecc:docs/centrifugal/46-r12-result.md`
>   and are labelled `[R12]`. **They are a RECORDED result, not a live generator read** — see §0.
> - **Nothing here is typed from memory.** Where I could not regenerate, I say so rather than recall.

---

## 0. ⛔ BLOCKING PROCESS FINDING — READ THIS BEFORE ANYTHING ELSE

**This branch cannot regenerate its own baseline. The audit apparatus is not here.**

`[computed]` `ls my_scripts/` on `feat/centrifugal-meanline` returns **`__pycache__`, `outputs`** — and nothing else.

| artefact CLAUDE.md declares authoritative | on `feat/centrifugal-meanline` |
|---|---|
| `docs/paper/CURRENT-NUMBERS.md` ("the generated source of truth", "a test guards it") | **DOES NOT EXIST** `[computed]` |
| `my_scripts/current_numbers.py` (the generator CLAUDE.md tells you to run) | **DOES NOT EXIST** |
| `my_scripts/nasa-hecc.py` (the HECC validation driver CLAUDE.md tells you to run) | **DOES NOT EXIST** |
| `data/coefficients.md` (the ledger — "if a coefficient is changed it goes in `data/coefficients.md`") | **DOES NOT EXIST** |
| `docs/centrifugal/` pre-registrations + R12 | **ABSENT** (2 unrelated files only). All live on `feat/nasa-hecc`. |
| `docs/DO-NOT-FIT.md` | **HAS NEVER EXISTED ON ANY BRANCH** `[computed]`, as CLAUDE.md itself warns |

**Consequence, stated plainly: the rule "NEVER TYPE A NUMBER — quote the generator" is
currently unenforceable on this branch, because the generator is not on it.** Anyone who runs
the model against this archive from here will have no baseline to diff against, no coefficient
ledger to record a change in, and no prereg corpus to be bound by. **They will be able to change
a coefficient and leave no trace.** The three controls that make "no per-machine retuning"
auditable are all on a different branch.

> ### **RECOMMENDATION (blocking): no run against this archive on this branch. Do the work on
> `feat/nasa-hecc`, where the generator, the ledger and the prereg corpus exist — or merge them
> here FIRST. This is not bureaucracy: the entire defence against per-machine retuning is the
> ledger + the generated baseline, and neither is present.**

Also note `data/` is git-excluded, so the archive itself cannot be version-pinned in-tree. Any
prereg must pin it by **content hash**, not by path (§3.0).

---

## 1. THE CONFOUND — **VERDICT: NO. The archive does NOT break it.**

### 1.1 The claim, and my ruling

Your claim: *"this archive is MORE HECC, therefore it does NOT break the Eckardt/{HECC,CC3}
confound, and it is NOT the fourth machine."*

> ## **RULING: YOUR CLAIM IS CORRECT. The confound stands, wholly intact. The archive is not the
> fourth machine and cannot be made into one.**

But I am obliged to tell you that **one clause of your framing is too strong, and the place where
it is too strong is the most dangerous part of the archive.** "It is more HECC, therefore it moves
nothing" does not survive scrutiny. It moves *one* thing, badly, and that partial movement is
exactly what a motivated reader will seize on. I set it out in §1.3 so it cannot be discovered
later and mistaken for a de-confounding.

### 1.2 The confound, restated from the primary

`[R12]` §7.2 / `45a-…` §11, binding and quoted:

> *"machine class, Mach number, loading **and Aungier's PR ≤ 3.5 validity range** are **ALL
> confounded** across these three machines — every one of them separates {Eckardt} from
> {HECC, CC3}, and **the IN-RANGE machine is the one carrying the negative sign.** Breaking it
> needs a **fourth machine** (splitter-free AND high-PR, or splittered AND low-PR)."*

**Now take each new thing the archive offers and ask what it does to that design matrix.**

| archive element | machine class | Mach | loading ψ | Aungier validity | **moves a confounded variable?** |
|---|---|---|---|---|---|
| **Vaned config, more points** | splittered | high | high | out | **NO** — same cell as before |
| **Vaneless config** (same impeller, no diffuser vanes) | **splittered — UNCHANGED** | **unchanged** (same impeller, same U₂) | **unchanged** (same work) | see §1.4 trap | **NO** |
| **Transition-duct inlet** (TD00/TD01) | unchanged | unchanged | ~unchanged | unchanged | **NO** — it is a **boundary condition**, not a machine |
| **Clearance sweep** (12→30 mil `[computed]`) | unchanged | unchanged | unchanged | unchanged | **NO** — clearance was never *in* the confound, so it cannot break it |
| **As-manufactured geometry** | unchanged | unchanged | unchanged | unchanged | **NO** — it is a **more accurate description of the same machine** |
| **Impeller-exit surveys** | unchanged | unchanged | unchanged | unchanged | **NO** — a new *measurand*, not a new machine |

**A vaneless diffuser is a different *stage* and the same *impeller*. You asked precisely the
right question, and the answer is: it moves NOTHING in the confound.** Every confounded variable
in the list is a property of **the impeller and its duty** — splitter count is impeller hardware;
Mach and ψ are set by U₂ and the impeller's work; Aungier's range is a statement about impeller
loss correlations. **Removing the diffuser vanes changes what happens to the air *after* the
impeller has already done all the confounded things.** The impeller is bit-for-bit the same part.

### 1.3 ⭐ THE ONE PLACE YOUR CLAIM IS TOO STRONG — and it is a trap, not a gift

**`[computed]` We currently hold ONE speed line. The archive holds twenty-one.**

```
data/hecc/map_vaned.csv                              : 20 rows, speed_pct = {100}   ← ALL WE HOLD
archive HECCvanedData_12MilExitClearance.csv         : 147 rows, %Nc = {69,70,73,76,83,84,85,86,
                                                       88,89,90,91,93,94,95,98,99,100,101,102,103}
archive inletFlowAngleSurvey_069Nc_..._2.48TPR.csv   : stage TPR = 2.48 at 69% Nc
```

**At 69% Nc, HECC's stage pressure ratio is ≈ 2.48 — which is BELOW Aungier's PR ≤ 3.5 limit.**
That point is **splittered AND low-PR AND inside Aungier's range**. CLAUDE.md's own words for one
of the two acceptable fourth-machine profiles are **"splittered AND low-PR."** A motivated reader
*will* find this and say the archive supplies the missing cell. **It does not, and here is why —
five reasons, any one of which is sufficient:**

1. **A speed line is not a machine; it is one machine's duty cycle.** The confound lives in a
   **between-machine** design matrix whose rows are *design-point PR errors, machine vs machine*.
   A speed line adds **within-machine** rows on **one** machine. The comparison is not of the same
   kind, and the paper's leg (a) — the **sign split across machines** — cannot be tested by it.
2. **It does not resolve the confound into its factors; at best it splits 4 factors into 2 blocs.**
   Along a speed line, **PR, Mach and loading all fall together**, monotonically, by construction.
   The most a speed line can separate is `{machine class / hardware}` from
   `{PR, Mach, loading, validity}` **as an undifferentiated bloc**. **The four members of that
   bloc remain perfectly confounded with one another.** If HECC's error went negative at 69% Nc
   you would learn "it tracks regime, not hardware" — and you would **still not know which of PR,
   Mach, loading or validity range** carries it. That is a 1-vs-3 cut, not a break.
3. **It buys the cut by introducing TWO new uncontrolled variables.** **Reynolds number** falls
   with speed and was **never in the confound list** — `docs/centrifugal/08-reynolds-and-test-condition.md`
   exists on `feat/nasa-hecc` precisely because Re is already a live concern. And **off-design
   activates model terms that are dormant at the design point** — incidence loss above all. **A
   69% Nc error is a compound of regime error AND incidence-model error, and nothing in the data
   separates them.** You trade a clean 4-way between-machine confound for a dirtier 6-way
   within-machine one.
4. **The axis exists on ONE machine.** We hold no matched speed line for Eckardt or CC3
   `[computed: data/eckardt/ contains rotor_A.yaml only]`. So if HECC's error trends with speed,
   **there is no control that distinguishes "the regime does this to every machine" from "HECC's
   off-design behaviour does this."** An uncontrolled trend on a single machine is a lead.
5. **It cannot produce a sign split, which is what the falsification rests on.** Leg (a) is
   *Eckardt negative, {HECC, CC3} positive*. One machine cannot exhibit a between-machine sign
   split with itself.

> ### **SO: the low-speed HECC line is a genuine DIAGNOSTIC LEAD and it is NOT a de-confounding.
> And it is simultaneously the single largest fitting surface in the archive (§2.1). The same
> rows serve both uses, and only a pre-registration written before the run can tell which one
> happened.**

### 1.4 ⚠️ THE BOOKKEEPING TRAP — the argument I expect someone to make, pre-refuted

Someone will notice `[computed]` that the vaneless/tduct filenames carry **TPR up to 5.34**
while the vaned stage map tops out at **PR_tt = 4.8323** `[computed: data/hecc/map_vaned.csv]`,
and that the vaneless config's *stage* PR is lower than the vaned config's. From that they will
argue: **"the vaneless config's stage PR drops below 3.5 at low speed ⇒ it is inside Aungier's
validity range ⇒ new cell in the confound."**

> ### **REJECT THIS. Aungier's PR ≤ 3.5 is a statement about the range over which his IMPELLER
> LOSS CORRELATIONS were fitted. It tracks the IMPELLER'S DUTY, not the stage's bookkeeping.**
> Deleting the diffuser vanes lowers the *number you divide by at the end*. It does not lower the
> impeller's pressure ratio, its Mach number, or its work — **`[computed]` the archive's own
> instrumentation proves it: `P3011–P3015` are "Impeller exit total pressure" and the tduct
> filenames record impeller-station TPR ≈ 5.2 at 100% Nc, ABOVE the vaned stage's 4.68.** The
> impeller is *more* out of Aungier's range in the vaneless config, not less. **Claiming
> Aungier-validity from a vaneless stage PR would be moving a machine into a correlation's range
> by changing an accounting convention. It is the purest form of fitting via a side channel, and
> it would be invisible in a diff.**

### 1.5 ⭐ THE MEASURAND ASYMMETRY — the archive's real prize, and its real danger

**`[R12]` §1, the baseline table — read the middle column, which nobody has been reading:**

| machine | **measurand** | signed PR error |
|---|---|---|
| Eckardt O | **impeller-only**, MEASURED | **−2.73 %** |
| NASA HECC | **STAGE**, MEASURED | **+2.05 %** |
| NASA CC3 | **impeller-only**, DIGITIZED | **+15.52 %** |

> ## **THE THREE SIGNED ERRORS THAT CARRY THE FALSIFICATION ARE NOT THE SAME MEASURAND.**
> **HECC's +2.05 % includes a diffuser and an EGV. Eckardt's −2.73 % and CC3's +15.52 % do not.**
> The 18.25 pp spread `[R12]` is a spread over **two different quantities**.

**Is this a confound? No — and I checked before saying so.** Measurand does **not** align with the
sign split: Eckardt and CC3 **share** the measurand (impeller-only) and carry **opposite signs**.
So the measurand cannot be what separates {Eckardt} from {HECC, CC3}. **Leg (a) survives this
observation intact.** It is a **nuisance variable**, not a confound.

**But it is a nuisance variable the archive can remove — and removing it is the strongest
legitimate scientific act available here (§4), AND the fastest route to destroying the paper (§2.1).**
Those are the same operation. That is the finding I would most want you to take away.

---

## 2. THE OVERFITTING SURFACE

### 2.1 🛑 THE SINGLE MOST DANGEROUS THING IN THIS ARCHIVE

**Not the clearance sweep. Not slip. This:**

> ### **HECC's signed error is +2.05 % `[R12]` — the SMALLEST of the three, and the closest to
> zero. Leg (a) of the falsification is the SIGN SPLIT. Any change worth ≈2 pp on HECC alone
> flips its sign, and leg (a) collapses onto CC3 — the DIGITIZED machine which, by
> `01-uncertainty.md` rule 2 (`[R12]` §8), "can never buy a PASS."**

Play it out. Post-flip the table reads: Eckardt **−2.73**, HECC **−x**, CC3 **+15.52**. The sign
split is now `{Eckardt, HECC}` vs `{CC3}` — **and the only machine on the far side is the one the
project's own rules forbid from carrying evidence.** The falsification would be reduced to *"one
twice-digitized machine disagrees with two measured ones."* **The paper's central result would be
gone, destroyed by an archive that contains no new machine and no new physics — only a more
accurate description of a machine we already had.**

**Now the part that makes this acute rather than hypothetical:**

1. **The archive offers at least four independent ≈2-pp-capable knobs on HECC, and every one of
   them is individually defensible on physical grounds** — as-manufactured geometry, measured
   inlet swirl, as-manufactured clearance, impeller-only re-measurand.
2. **The direction of each is PREDICTABLE BEFORE YOU TURN IT.** The model is **+2.05 % HIGH** on
   HECC. As-manufactured geometry brings **fillets, real blade angles, real tip clearance,
   real blockage** — every one of which **adds loss and blockage and pushes predicted PR DOWN.**
   **The single most physically-defensible change in the archive points HECC's error directly at
   the zero crossing.** It does not have to be chosen dishonestly to do the damage.
3. **Therefore "I had a physical justification" is NOT a defence here.** When you can predict the
   sign of a change's effect on the result before making it, physical justification and motivated
   reasoning are observationally identical **unless the prediction was written down first.**
4. **`[computed]` There is a known, unresolved blade-angle discrepancy already**
   (`docs/centrifugal/11-blade-angle-discrepancy.md` on `feat/nasa-hecc`), and our held geometry
   `data/hecc/blade_angles.csv` records **`beta2b_deg` ≈ +28.6 to +30.3** (span 0→20%) while
   `[R12]` scores HECC's slip at **β₂b = −36°**. **I am not adjudicating that here — it is out of
   scope and I did not open it — but a live sign/convention discrepancy on the exit blade angle
   is EXACTLY the kind of thing an as-manufactured geometry swap will silently "resolve" in
   whichever direction improves agreement.** Flagging it as a hazard, not a finding.

> ### **MITIGATION — and it is the only one that works: the impeller-only HECC re-measurand and
> the geometry swap MUST be pre-registered with the sign-flip outcome ACCEPTED IN ADVANCE, IN
> WRITING, BOTH WAYS.** `44-…` §9a is the template: the project has already once committed to
> withdrawing argument (b) before it knew the number, and then honoured it `[R12]` §6. **The
> prereg must say: "if HECC's error crosses zero, leg (a) is narrowed/withdrawn to `{measured
> machines only}` and we report that the sign split did not survive an improvement in HECC's
> geometry." If that sentence is not written before the run, the run is void.**

### 2.2 The surface, enumerated — legitimate vs illegitimate

| # | the move | **LEGITIMATE use** | **ILLEGITIMATE use** | how you tell |
|---|---|---|---|---|
| **A** | **Clearance sweep** (12/18/24/30 mil, `[computed]`) | **Freeze the clearance coefficient at its published value. Predict `dη/dτ` and `dPR/dτ` — the SLOPES — in advance. Compare.** A slope is a far harder target than a level; it is a genuine falsification test. **And per my brief: if the model's `dPR/dτ` is FLAT against a measured non-zero slope, that is a SILENT-WRONG defect — a disconnected input — NOT a tuning opportunity. Escalate it.** | **Fitting the clearance coefficient to the sweep.** This is textbook per-machine retuning: it is one machine, and the coefficient would thereafter be HECC's coefficient wearing a published citation. | Was the coefficient value **written down before** the sweep was read? Is it in `data/coefficients.md` (which **does not exist on this branch**, §0)? |
| **A′** | **Clearance sweep — the config trap** | — | **`[computed]` The 12/18/24/30 mil sweep exists ONLY in the VANELESS/transition-duct config. The VANED config has `12MilExitClearance` and nothing else.** Tuning `k_clearance` on the vaneless sweep and then "validating" the vaned map with it is a **cross-configuration transfer sold as a within-machine check.** | Does the prereg name the config the sweep was taken in, and state that the vaned case is a **transfer**, with its own prediction? |
| **B** | **Slip vs measured T₀₂** | `[R12]` already resolved HECC's slip error by **inversion** (−0.0116, **1.49× band**). A **direct** measurement of α₂ (§4.2) would confirm it **independently** — turning a semi-measured quantity into a measured one. **That is real and it is worth doing.** | **Tuning σ, or selecting a slip model, to match measured T₀₂.** `44-…` §8, binding: **"A MODEL CHOSEN BECAUSE IT FITS IS NOT EVIDENCE. IT IS THE FIT."** R12 already declined to do this when Stanitz fit Eckardt best. | Was the slip model **frozen** (`WiesnerSlip`, the shipped default, `[R12]` §8) before the survey was opened? |
| **B′** | **Slip — the reach trap** | — | **Measured α₂ separates slip from parasitic work ON HECC. It does NOT rescue argument (b), which needs ECKARDT** — and Eckardt has no such survey and never will. **A HECC-only slip resolution cannot revive a claim that died on Eckardt's ±0.0316 band `[R12]` §4.** | Does anyone try to argue leg (b) back into the paper from HECC data? If so, refuse. |
| **C** | **Vaneless config** | Validate the impeller **as its own case**, with the vaneless config's **own** BCs, its own inlet, its own measurand. A self-consistent, honest second case on the same hardware. | **"Calibrate" the vaneless-space model on the vaneless config, then declare the vaned agreement a success.** The vaned agreement would then be **partly a fit**, and the vaneless data would have been spent buying it. **You cannot both calibrate on a config and count its sibling as independent evidence.** | Is any coefficient **shared** between the two configs and **set** using one of them? If yes, the other is no longer evidence. |
| **D** | **As-manufactured vs design-intent geometry** | **See §2.3 — this needs its own treatment.** | | |
| **E** | **Stage Inlet Surveys** (`[computed]`: 69–99% Nc, vaned config) | **Measured inlet flow angle is a BOUNDARY CONDITION.** The model assumes no inlet swirl. If measured swirl ≠ 0, correcting the BC is **mandatory physics**, not fitting. | **Choosing to apply the inlet-swirl BC because it improves agreement**, or applying it on HECC and not on Eckardt/CC3. **A BC correction applied to one machine of three IS per-machine retuning**, whatever it is called. | Is the BC applied **uniformly** across the matrix (including "we cannot, on Eckardt, and here is what that costs")? Was it applied **before** its effect was known? |
| **F** | **Publications (5 PDFs)** | Read them for **method, station definitions, uncertainty**. | **Mining them for a number that reconciles a disagreement.** And per CLAUDE.md: **"A shelf is not a search."** `[R12]` §2.1 sets the standard — Braunscheidel Table 5 was read from a **160-dpi rendered page image, not OCR**, and it **cost the project a claim**. | Was the page **opened and rendered**, or was the equation number recalled? |
| **G** | **Sheer point count** | — | **`[computed]` 147 vaned + 193 tduct + ~70 survey points ≈ 40× the operating points we currently hold on HECC (20).** With ~10 loss correlations + slip, **HECC alone could now be fit almost arbitrarily well** — and the result would look like a triumph. **The number of HECC points is now large enough that HECC agreement means LESS than it did, not more.** | Does anyone report "we now match HECC across the map" as a success? That is the failure mode, not the result. |

### 2.3 ⭐ D — THE GEOMETRY CHOICE. How to tell physics from fitting-by-side-channel.

**You identified the hard one. Switching design-intent → as-manufactured is defensible on physical
grounds; choosing it BECAUSE it improves agreement is fitting. In practice they are
indistinguishable AFTER the fact — the diff looks identical.** So the test cannot be applied after
the fact. **Six tests, all of which must be applied BEFORE:**

1. **THE ORDERING TEST (the only one that really works).** Commit to the geometry **before**
   solving with it. Write down which geometry, why, and — **critically — the predicted direction
   and rough magnitude of its effect on HECC's signed error.** As-manufactured adds fillets,
   blockage and real clearance ⇒ **predict PR DOWN.** Then run. **If the prereg predicted the
   direction and the run confirms it, the change is physics. If the geometry was chosen after
   seeing both numbers, it is a fit — regardless of how good the physics story is.**
2. **THE UNIVERSALITY TEST.** **Is as-manufactured geometry applied to EVERY machine that has it,
   or only to HECC?** If only HECC — because only HECC has it — **then the geometry fidelity is
   now confounded with machine identity**, and you have manufactured a NEW confound while trying
   to break an old one. **The honest move is to state that HECC is now described more accurately
   than Eckardt and CC3, and that this ALONE could produce a signed-error shift on HECC and
   nothing else.** That is a real, and I think underappreciated, hazard.
3. **THE COMMITMENT TEST.** **You must keep the result either way.** If as-manufactured makes HECC
   *worse* (error grows past +2.05 %), do you keep it? **If the answer is not an unhesitating yes
   written down in advance, the choice is a fit.** This is the `44-…` §9a mechanism exactly.
4. **THE ONE-SHOT TEST.** As-manufactured geometry is not one knob; it is many (blade angle, b₂,
   fillets, clearance, blockage, tip profile). **Adopt it as an ATOMIC BLOC or not at all.**
   Cherry-picking "as-manufactured β₂b but design-intent b₂" is fitting with a geometry-shaped
   vocabulary. **`[computed]` The archive makes this temptation concrete: it ships Hot-With-Fillets
   as-manufactured impeller coords, Cold-With-Fillets as-manufactured stage coords, AND
   Hot-No-Fillets design-intent — three combinations of {hot/cold} × {fillets/none} × {as-mfg/intent}.
   That is a menu. Pick the physically-correct cell (HOT, as-manufactured, with fillets — the
   running machine) and say so before you look.**
5. **THE MEASURAND-CONSISTENCY TEST.** Validating an as-manufactured geometry against a measured
   map is right. Validating a **design-intent** geometry against a **measured** map conflates two
   errors — which is why the swap is *a priori* correct. **Say that BEFORE the run, on those
   grounds alone.** The strongest evidence that the swap is physics is that **it is justified
   without reference to whether it helps.**
6. **THE LEDGER TEST.** It goes in `data/coefficients.md` with justification and the cases it was
   validated against. **Which does not exist on this branch (§0).**

> ### **THE HONEST SUMMARY OF D: the as-manufactured swap is almost certainly CORRECT PHYSICS and
> SHOULD be made. It is also the single most likely thing to destroy the paper's result (§2.1),
> because it pushes the anchor machine's +2.05 % toward zero. Both of those are true at once.
> Make the swap. Predict the direction first. Accept the outcome. And if HECC crosses zero, report
> that leg (a) did not survive a geometry improvement — that is a real finding, and burying it
> would be far worse than losing the claim.**

---

## 3. PRE-REGISTRATION — what MUST be committed before anyone runs

### 3.0 House format, learned from the corpus

Read: `git show feat/nasa-hecc:docs/centrifugal/45a-prereg-slip-restated.md` and `:46-r12-result.md`.
**The standard is genuinely high and I am holding the new work to it, not inventing one.** Its
load-bearing features:

- **The prereg contains NO results and is written in a file that the result does not touch.**
  Result goes in a **separate, later-numbered** file. *"If you are reading this in a diff that also
  contains a number produced by the probe, the experiment is void."*
- **A superseded prereg is REPLACED, NEVER EDITED.** `44-…` stands "wrong baseline and all."
- **Criteria are stated as RULES that mechanically produce numbers, not as numbers.** `X = spread/2`.
  When the baseline moved, X was **re-derived (10.6 → 9.13) and got HARDER**, and `45a` §7b
  documents *why that is not moving the goalposts* in a side-by-side table. **Copy this exactly.**
- **Named falsifiers F1…Fn, with the predicted-to-fire one marked.**
- **Named outcomes O1…On including an explicit H_null**, which `44-…` §3 says it *"works hardest
  to make visible, because it is the outcome a result-shaped narrative would quietly discard."*
- **A "WHAT IS NOT PERMITTED" section**, and a *"the defects the probe found in the prereg"*
  section — `45a` §D found **four** defects in its own predecessor **before the run**, and
  `46-…` notes: *"a pre-registration that survives contact with its own implementation unchanged
  has probably not been implemented carefully."*
- **Hard gates in code.** `slip_experiment.py::PREREG_SIGMA`, mismatch ⇒ **exit 1**.
- **Quantities that are functions of the model under test may NOT be hard gates** (D1).
- **Semi-measured quantities are pinned to the CONTROL, and the circularity is PRINTED, not
  eliminated** (D4).

### 3.1 ⛔ THE GATE — five items, all BEFORE any prereg is written

1. **§0 resolved.** Generator, ledger, prereg corpus present on the working branch. **Otherwise
   there is no baseline to diff and no ledger to record in. BLOCKING.**
2. **Baseline regenerated from `my_scripts/current_numbers.py`, ledger blob hash recorded**
   (the corpus does this every time: `f6ab39cd…`). **The baseline in §1.5 above is `[R12]`-recorded,
   NOT generator-read. It MUST be re-read, not copied from R12 or from this audit.**
3. **`docs/DO-NOT-FIT.md` written or struck from the generator.** CLAUDE.md: *"the list of things
   that must never be fitted is nowhere."* **This archive is the exact circumstance that file
   exists for. Write it first, and put the §2.1 sign-flip commitment in it.**
4. **The archive pinned by CONTENT HASH** (`data/` is git-excluded; a path is not a pin). Per-file
   SHA-256 manifest of every CSV the experiment reads, committed in the prereg.
5. **Station geometry adjudicated in writing — see §3.2, which is a defect I found and which
   blocks the station-2 experiment entirely.**

### 3.2 🛑 A BLOCKING DEFECT I FOUND — THE STATION-2 COMPARISON IS NOT WHAT IT LOOKS LIKE

**`[computed]`:**

```
our model station-2 (impeller TE)   : r_te = 0.21568 m   [data/hecc/blade_angles.csv, span 0]
                                      span-avg 0.21572 m
archive impeller-exit survey station: R = 9.108 in = 0.23134 m
                                      [HECCtduct_metaData.csv: P3011-P3015, T3011-T3015, MV1C*]
                                      ------------------------------------------------
                                      RATIO r_survey / r_te = 1.0724
```

> ## **THE "IMPELLER EXIT" SURVEY IS NOT AT THE IMPELLER EXIT. IT IS 7.2 % DOWNSTREAM IN THE
> VANELESS SPACE.**
>
> Between the model's station 2 and the probe there is **7 % of vaneless-space diffusion, mixing,
> and free-vortex swirl decay.** Under `Vθ·r ≈ const` the tangential velocity alone falls by
> ~7 % across that gap — **which is comparable to, or larger than, the entire effect anyone would
> be measuring.** `[R12]`'s HECC slip discrepancy is **σ_inv − σ_W = −0.0116**, i.e. **~1.3 %
> of σ. The station gap is a ~7 % effect on Vθ. It is FIVE TIMES the signal.**
>
> **Comparing the model's station-2 output to this survey WITHOUT propagating the model from
> r₂ to 1.0724·r₂ does not measure the impeller. It measures the impeller PLUS the vaneless-space
> model — and it would attribute the whole difference to the impeller.** That is my audit brief's
> item 5 (*"Is the measurement station the same one the model reports?"*) and the answer is **NO.**
>
> **This is exactly the shape of the "34.3° measured vs 14° design-intent" hazard in my brief: a
> swirl angle quoted without its radius is not a number.** `[computed]` The tduct metadata's only
> DEG-united angle channels at this station are **`PAC01`/`PAC03`, "Modular vane probe angle from
> radial direction"** — reading ≈ **76.1–77.4° from radial** at 100% Nc / 12 mil across four
> readings, i.e. ≈ **12.6–13.9° from tangential**. **`PAC01` and `PAC03` are bit-identical to all
> printed digits in every file I checked — two nominally independent probes agreeing exactly is
> the signature of a SETPOINT or a shared derived channel, not two measurements.** ⚠️ **I am NOT
> asserting these are the swirl angle, and no experiment may treat them as such until someone
> opens the Read-Me and Harrison et al. (2024) Parts 1–3 and establishes what they are, at what
> radius, in what convention, nulled or commanded.** **Per CLAUDE.md: a shelf is not a search. I
> have not read those PDFs. Neither has anyone else.**

**MANDATORY PREREG ITEMS ARISING:**
- **P1.** State the survey radius (**0.23134 m**), the model station radius (**0.21572 m**), and the
  **ratio 1.0724**. State **which model station is compared**, and if it is r₂, **the experiment is
  void**.
- **P2.** The model **must be propagated** r₂ → 1.0724·r₂ through the vaneless-space model before
  comparison. **⚠️ AND THIS IS ITSELF A CONFOUND, WHICH MUST BE DECLARED:** the comparison now tests
  **impeller ⊕ vaneless-space model jointly**, and **cannot localize between them.** A "station-2
  impeller validation" that silently includes the vaneless-space model **is not an impeller
  validation.** Say so in the prereg, before the run.
- **P3.** Angle convention (from radial / from tangential / from meridional), sign, and the
  channel's identity, **from the Read-Me and the publications, read as rendered pages, quoted with
  page numbers** — `[R12]` §2.1's standard, which exists because this project has been burned by
  exactly this.
- **P4.** `[computed]` **The VANED config has NO total-pressure, total-temperature or flow-angle
  instrumentation at impeller exit — only `P3101–P3107`, "Vaneless space shroud STATIC pressure",
  at R = 8.804 in (r/r₂ = 1.0801… wait: 8.804 in = 0.22362 m ⇒ r/r₂ = 1.0367).** The full exit
  state exists **only in the vaneless/tduct config, at a DIFFERENT radius (9.108 in)**. ⇒
  **The impeller/diffuser decomposition on the VANED machine is NOT AVAILABLE. See §4.**

### 3.3 PREREG — STATION-2 (impeller-exit) COMPARISON

**Purpose:** does the impeller model reproduce the measured impeller-exit state on the one machine
where that state is measured — **with every coefficient frozen at the value the map was falsified
with?**

**Frozen:** all loss coefficients; `WiesnerSlip` (`[R12]` §8); one coefficient set, all machines.
**Free:** nothing. **This experiment adopts nothing and may adopt nothing.**

**Case:** vaneless / transition-duct TD00, 100% Nc, 12 mil exit clearance, 0.5 lab seal, matched
`(Nc, ṁ_corr)` to a named survey file, pinned by SHA-256 (§3.1.4).

**Predictions — committed in advance, per span (10/30/50/70/90%) and mass-averaged:**

| # | quantity | prediction | falsifier |
|---|---|---|---|
| **S1** | `T₀₂` mass-avg, at the survey radius | model within **±2σ of the measured band**, band taken from the survey's own repeat readings — **NOT asserted.** `[R12]` §2.1 / OPEN item 2 both burned on asserted bands. | `T₀₂` outside ⇒ **the work is wrong at station 2**, and given `[R12]`'s ψ = **1.48× its band**, we **PREDICT THIS FIRES.** |
| **S2** | `P₀₂` mass-avg | direction stated in advance: model **HIGH** (consistent with HECC's **+2.05 %** stage error `[R12]`) | model **LOW** ⇒ the stage error does **not** originate in the impeller ⇒ **localizes to the diffusion system.** A real, pre-registered discriminator. |
| **S3** | `α₂` mass-avg, propagated to the survey radius (§3.2 P2) | **stated in advance, in a declared convention, from the frozen model** | if the model matches **design intent (≈14°)** and the measurement says otherwise, **the model is matching the INTENT, not the MACHINE** — my brief's item 5. **Report, never reconcile.** |
| **S4** | **spanwise profile shape** | **NO PREDICTION IS MADE, AND THAT IS DELIBERATE.** A meanline model has **one** spanwise point. **Comparing a meanline to a 5-span profile is a category error.** Only the **mass-average** may be scored. | anyone scoring the profile shape ⇒ **the experiment is void.** |
| **S5** | ⭐ **σ measured DIRECTLY** (§4.2), from measured `Vθ₂` — **NOT inverted from work, therefore NOT requiring `Δh_par`** | **PRE-REGISTER: `σ_direct` will agree with `[R12]`'s `σ_inv(HECC) = 0.8950 ± 0.0078`** to within the combined band. | **disagreement ⇒ `[R12]`'s inversion is wrong on the anchor**, and R12's HECC finding needs revisiting. **Agreement ⇒ the inversion is independently CONFIRMED, and the slip/parasitic non-separability that produced H_null is broken — ON HECC ONLY, NOT ON ECKARDT (§2.2 B′).** |

**NOT PERMITTED:** adopting anything; touching a coefficient; scoring profile shape; treating
`PAC01` as an angle before §3.2 P3; using S1–S5 to justify a coefficient change; **using HECC
agreement to argue leg (b) back into the paper.**

**Outcomes, committed:** **O1** impeller matches, stage does not ⇒ **residual localizes to the
diffusion system** (§5.2 — the one genuinely new claim available). **O2** impeller does not match
⇒ residual is in the impeller ⇒ leg (a) unaffected, localization achieved on one machine. **O3**
both match ⇒ **the vaned stage error is NOT reproduced in the vaneless config ⇒ the two configs
are not comparable and the decomposition is void** (§4.1). **O4 (H_null)** the station gap (§3.2),
config gap (§4.1) and inlet gap (§4.1) are each larger than the effect ⇒ **the decomposition is
not resolvable on this archive.** **`44-…` §3 standard: O4 is the outcome a result-shaped
narrative would discard. Name it, and predict it, because on my reading it is LIKELY.**

### 3.4 PREREG — CLEARANCE SWEEP

**This is the best-designed experiment in the archive: `[computed]` τ ∈ {12, 18, 24, 30} mil with
the same hardware, same inlet, same speed. One variable moves. That is a controlled experiment,
and they are rare.**

**Frozen:** the clearance coefficient, **at its published value, cited (author, year, equation),
recorded BEFORE the sweep is read.** **Free:** nothing.

> ### **SCORE THE SLOPE, NOT THE LEVEL. This is the whole design and it must be stated as such.**
> **The level can be hit by any of ~10 coefficients. The SLOPE `d(η)/d(τ/b₂)` is a property of the
> clearance model ALONE.** A model can be tuned to a level; **tuning a slope across four
> clearances with one coefficient requires the physics to be right.**

| # | quantity | prediction | falsifier |
|---|---|---|---|
| **C1** | `dη_tt/d(τ/b₂)` over 12→30 mil, at 100% Nc, TD00, sign and magnitude | **committed in advance from the frozen model** | measured slope outside the predicted band ⇒ **the clearance model is wrong** ⇒ **REPORTED, NOT TUNED.** |
| **C2** | `dPR_tt/d(τ/b₂)` | committed in advance, **sign stated** | wrong **sign** ⇒ structural defect. |
| **C3** | ⭐ **SENSITIVITY — THE BUG-SIGNATURE GATE** | **`\|dPR/dτ\|` and `\|dη/dτ\|` are STRICTLY NON-ZERO and monotone across 12→30 mil.** | **🛑 IF THE MODEL'S PR OR η IS FLAT (or bit-identical) ACROSS A 2.5× CLEARANCE CHANGE, THAT IS NOT A TUNING PROBLEM — IT IS A DISCONNECTED INPUT.** CLAUDE.md: *"PR moved 0.001 across a 3° backsweep change; that was the tell."* My brief: two runs at 450 vs 480 kPa once gave **bit-identical PR = 2.9869270806803803.** **ESCALATE IMMEDIATELY. This gate is checked FIRST, before any agreement is assessed, and it fires on the MODEL ALONE — no measured data needed.** |
| **C4** | **η rollover / peak-near-design** | committed | **η falling monotonically across the speed range is an artefact** (the old code: 60.3% → 54.5% from 70% to 105% N). **And `[R12]`/CLAUDE.md rule 6: lumping parasitic into internal makes the rollover unreproducible AT ANY COEFFICIENT VALUE — so if it will not reproduce, check the SPLIT before touching a coefficient.** |
| **C5** | **PR, η AND ψ simultaneously** | all three, at every clearance | **matching one by breaking another is not a pass.** `[R12]`: ψ is at **1.48× its band** and **ψ MAY NEVER BE CITED AS EVIDENCE** (`21-prereg.md` §2 rule 2) — **so ψ is REPORTED at every clearance and scored at none.** |

**NOT PERMITTED:** fitting the clearance coefficient to the sweep (**this is the whole point**);
transferring a vaneless-fitted coefficient to the vaned case without declaring it a transfer
(§2.2 A′); reporting only the clearances that agree.

**Outcome, committed:** **if the slope is wrong, the clearance model is wrong, and we say so.
`[R12]` §5's standard: F1 fired, no model improved on the shipped one, and that was reported as
the headline. A clearance-model miss is reported the same way.**

---

## 4. THE HONEST UPSIDE — is the station-2 decomposition sound?

### 4.1 **Partly. And the archive is built in a way that specifically obstructs the clean version.**

Your instinct is right in principle: **a decomposition of the stage residual into impeller-vs-diffuser
is a DIAGNOSTIC axis, it does not require a fourth machine, and it cannot be reached by tuning
(because it changes the QUESTION rather than the FIT).** I agree with that framing. **But the
clean version is not available, and I want to be precise about why, because the unclean version
looks identical and will be reached for.**

**`[computed]` — the obstruction, from the archive's own metadata:**

| | vaned config (**the stage validation case**) | vaneless / TD config (**where the surveys are**) |
|---|---|---|
| impeller-exit **total pressure** | ❌ **NONE** | ✅ `P3011–P3015` @ R = 9.108 in |
| impeller-exit **total temperature** | ❌ **NONE** | ✅ `T3011–T3015` @ R = 9.108 in |
| impeller-exit **flow angle** | ❌ **NONE** | ✅ cobra probe `MV1C*/MV2C*` @ R = 9.108 in |
| available at impeller exit | ⚠️ **`P3101–P3107` — shroud STATIC pressure ONLY, @ R = 8.804 in** | ✅ full state |
| clearance levels | **12 mil only** | **12 / 18 / 24 / 30 mil** |
| inlet | baseline metal | **transition duct (TD00/TD01)** |

> ### **THE CLEAN DECOMPOSITION — measure impeller exit and stage exit ON THE SAME MACHINE, IN THE
> SAME RUN — IS NOT IN THIS ARCHIVE.** The vaned stage has **no total-state instrumentation at
> impeller exit.** You cannot form an impeller-only `PR_tt` for the vaned machine. **A static
> pressure alone cannot give you `P₀₂` without a velocity — and the only velocity available is the
> MODEL'S OWN OUTPUT, which makes the "measurement" a function of the model under test. That is
> circular, it is `45a` D1's exact defect, and it must be refused.**

**So any decomposition is CROSS-CONFIGURATION, and it crosses THREE gaps at once:**
1. **Different diffuser** (vaned vs vaneless) ⇒ different impeller backpressure ⇒ **the impeller
   is not at the same state**, even at matched `(Nc, ṁ)`.
2. **Different inlet** (baseline metal vs transition duct) ⇒ different inlet profile/swirl ⇒
   different work. *(The archive does supply the bracket: **vaneless + baseline-metal-inlet data
   exists**, and **TD00 vs TD01** are two duct configs on the same impeller. `[computed]` **The
   inlet effect can therefore be BOUNDED from the archive itself — that is a real and usable
   control, and it should be the first thing measured.**)*
3. **Different radius** (8.804 vs 9.108 in) ⇒ **you cannot even compare the two configs' static
   pressures at impeller exit without propagating one of them.**

### 4.2 ⭐ WHEN IT COUNTS AS EVIDENCE, AND WHEN IT DEGRADES INTO FITTING

**It counts as evidence iff ALL of:**
1. **Coefficients frozen at the values the map was falsified with.** No exceptions. The moment one
   moves, the decomposition is a fit and the paper's result is gone.
2. **The model is propagated to the survey radius (§3.2 P2), and the resulting impeller ⊕
   vaneless-space entanglement is DECLARED, not hidden.**
3. **Matched `(Nc, ṁ_corr, τ, lab seal)`, named file, hashed.**
4. **The three cross-configuration gaps (§4.1) are BOUNDED — from the archive's own controls
   (baseline-metal vs TD00 vs TD01) — and each bound is compared to the effect size. If any gap
   is larger than the effect, the decomposition is UNRESOLVABLE and that is the finding (O4).**
   **`[R12]` §4 is the template: Eckardt's ±0.0316 band was the same size as the effect, and the
   project reported "this machine cannot answer the question we asked it" rather than answering
   it anyway. That was the right call and this needs the same one.**
5. **The prediction is written first, with direction, and the adverse outcome accepted (§2.1).**
6. **Mass-average only; profile shape is a category error for a meanline (§3.3 S4).**

**It degrades into fitting the moment any of:**
- a coefficient moves to improve station-2 agreement;
- the vaneless-space model is calibrated on the survey and the vaned stage is then called a success
  (§2.2 C);
- the config/inlet/radius gaps go undeclared and the difference is attributed to "the diffuser";
- the decomposition is used to argue leg (b) back in from HECC (§2.2 B′);
- the impeller-only re-measurand is adopted **because** it improves the map (§2.1).

### 4.3 ⭐ THE STRONGEST LEGITIMATE SCIENTIFIC USE OF THIS ARCHIVE

**Not the decomposition. This — and it follows from §1.5:**

> ## **MAKE THE THREE-MACHINE COMPARISON LIKE-FOR-LIKE FOR THE FIRST TIME.**
>
> `[R12]`'s spread is a spread over **two different measurands**: Eckardt **impeller-only**, CC3
> **impeller-only**, HECC **STAGE**. **The archive's vaneless config supplies, for the first time,
> a MEASURED IMPELLER-ONLY HECC state** (`P3011–P3015`, `T3011–T3015`) — **which is exactly the
> measurand Eckardt and CC3 are already scored on.**
>
> **This removes a nuisance variable from the falsification's central table.** It is not fitting —
> **it makes the comparison HARDER and more honest, and its outcome is genuinely unknown in
> advance.** It requires no new machine. **It cannot be reached by tuning, because it changes what
> is being compared rather than how well it agrees.** And it is squarely within "one coefficient
> set, all machines": **no coefficient moves.**
>
> ### **AND IT IS THE SAME OPERATION AS §2.1's DOOMSDAY.** Re-measuranding HECC to impeller-only
> **will move HECC's +2.05 %**, possibly through zero, possibly collapsing leg (a) onto the
> digitized machine. **The best available science and the biggest available threat to the paper are
> the SAME ACT.** That is precisely why it must be pre-registered with the outcome accepted both
> ways, in writing, before the run — and why doing it *without* a prereg would be the worst
> possible course: the project would get the number and then have to decide what it meant.

**Ranked, the legitimate uses:**
1. **The like-for-like measurand fix** (above) — highest value, highest risk, requires §2.1's commitment.
2. **The clearance sweep as a SLOPE test** (§3.4) — a real controlled experiment, cheap, and its
   **C3 sensitivity gate fires on the model alone with no measured data at all.** **Do C3 first,
   today: it needs no prereg against measurement, only the model, and it would catch a
   disconnected-input defect before anyone spends the data.**
3. **Direct σ from measured α₂** (§3.3 S5) — independently confirms/refutes `[R12]`'s inversion on
   the anchor **without needing `Δh_par`**, breaking the slip/parasitic entanglement **on HECC**.
   Does **not** rescue leg (b) (needs Eckardt).
4. **Inlet swirl as a BC** (§2.2 E) — mandatory physics, **applied uniformly or not at all.**
5. **The as-manufactured geometry** (§2.3) — correct, and dangerous; ordering test mandatory.
6. **The low-speed line as a DIAGNOSTIC LEAD** (§1.3) — explicitly **not** a de-confounding.
7. **The impeller/diffuser decomposition** (§4.1) — **weakest**, because of three cross-config gaps.

---

## 5. THE PAPER

### 5.1 Does the data change what the paper can claim?

| claim | effect | why |
|---|---|---|
| **Leg (a) — the sign split across 3 machines** | **UNTOUCHED as evidence. ⚠️ AT RISK as a fact.** | No new machine ⇒ the sign split is still 3 rows, still confounded 4 ways. **But HECC's +2.05 % is the smallest magnitude, and at least four defensible archive-driven changes could flip it (§2.1).** The archive **cannot strengthen leg (a)** and **can destroy it.** **This asymmetry is the whole risk profile of the archive, and it should be stated in the paper's own risk terms.** |
| **Leg (b) — narrowed to the loss set by `[R12]` §7.1** | **UNTOUCHED.** | Leg (b) died on **Eckardt's ±0.0316 band**. **Eckardt is not in this archive and never will be. No amount of HECC data resolves a claim that failed on Eckardt (§2.2 B′).** |
| **"the residual is structural"** | **UNTOUCHED.** | Structurality is a between-machine statement. |
| **"we cannot localize it"** | ⭐ **THIS IS THE ONE THAT CAN MOVE — conditionally, and less than it appears.** | §5.2. |
| **The confound / "fourth machine required"** | **UNTOUCHED — and now better evidenced.** | **The archive is the strongest possible demonstration of the claim: 180 MB, 226 files, ~40× the HECC points, and it moves NOT ONE confounded variable (§1.2).** |
| **Model quality on HECC** | **Will get better-characterized, and probably worse-looking.** | `[R12]`: ψ already at **1.48× its band**. Station-2 `T₀₂` (S1) is **predicted to fire.** |

### 5.2 Could it turn "structural but unlocalized" into "structural AND it lives in component X"?

> ### **PARTLY, AND MUCH LESS THAN IT LOOKS. The honest answer is: it could localize HECC'S OWN
> residual — and HECC's own residual is not the paper's finding.**

**The paper's finding is a BETWEEN-MACHINE residual: the signed errors don't share a sign or a
magnitude.** Localizing that requires the decomposition **on every machine**.

**`[computed]` And here is the thing that closes the door:** **Eckardt and CC3 are ALREADY
impeller-only** (`[R12]` §1). **They have no diffuser in their comparison at all.** So:

- **If HECC's residual localized entirely to its diffusion system, that would say NOTHING about
  Eckardt's −2.73 % or CC3's +15.52 %, which contain no diffuser.** The between-machine residual
  would be **completely unexplained** by the localization.
- **Worse — it would mean HECC's error and the others' errors have DIFFERENT CAUSES**, which does
  not localize the structural residual. **It DISSOLVES the three-machine comparison** by showing
  one of its rows was measuring something the other two weren't. **That would be a real finding —
  and it would COST the paper leg (a), not strengthen it.** Symmetrically: **if HECC's residual
  localizes to the IMPELLER, the three rows become comparable and leg (a) is CORROBORATED.**

**So what it CAN support, honestly:**

> **"The residual is structural. On the one machine where the impeller exit is instrumented, it
> localizes to the [impeller / diffusion system] — and because the other two machines are scored
> impeller-only, this [makes the three rows comparable and corroborates the sign split /
> shows one row was not measuring the same thing as the other two]. Which of those it is, is
> decided by a pre-registered test whose outcome we accepted in advance."**

**What it CANNOT support:** *"the residual lives in component X"* as a claim about the
between-machine structural residual. **That needs the decomposition on ≥2 machines with opposite
signs — i.e. on Eckardt. Eckardt is not here.**

**Requirements for even the narrow claim (all of):** §3.1 gate; §3.2's station gap resolved and
declared; §4.2's six conditions; the three cross-config gaps **bounded from the archive's own
controls** and each smaller than the effect; frozen coefficients; and **the adverse outcome
accepted in advance.** **If the gaps are not smaller than the effect, the answer is O4 —
unresolvable — and `[R12]` §4 has already shown this project can report that and be stronger for
it.**

---

## 6. VERDICTS

| # | question | **verdict** |
|---|---|---|
| **1** | Does the archive break the confound? | **NO.** Not one confounded variable moves (§1.2). Vaneless = different **stage**, same **impeller**; every confounded variable is a property of the impeller and its duty (§1.2). It is **not** the fourth machine. ⚠️ **One qualification: the 69–103% Nc line (we hold 100% only, `[computed]`) is a partial, single-machine, Reynolds- and incidence-contaminated cut of {hardware} vs {regime}. A DIAGNOSTIC LEAD, NOT A DE-CONFOUNDING (§1.3).** |
| **2** | Biggest corruption risk | **HECC's +2.05 % is the smallest signed error; ≥4 defensible archive-driven changes each ≈2 pp can flip its sign; leg (a) then rests on CC3, which "can never buy a PASS." The most physically-CORRECT change (as-manufactured geometry) points at the zero crossing (§2.1).** |
| **3** | Prereg required? | **YES, and BLOCKED first by §0** (no generator, no ledger, no prereg corpus on this branch) **and §3.2** (the survey is at **r/r₂ = 1.0724**, not at the impeller exit). |
| **4** | Is the decomposition sound? | **Partly. The clean version does not exist** — the vaned stage has **no total-state instrumentation at impeller exit** (§4.1). **The stronger use is the like-for-like measurand fix (§4.3).** |
| **5** | Does the paper change? | **Leg (a): untouched as evidence, AT RISK as fact. Leg (b): untouched (Eckardt is not here). The confound claim: strengthened by demonstration. Localization: partial, single-machine, and it may DISSOLVE the comparison rather than localize it (§5.2).** |

### 6.1 The bottom line, in the terms of my brief

> **The evidence currently supports "the physics is right" for NOTHING, and the paper does not
> claim otherwise — it claims falsification, which is a stronger and better-supported claim.
> This archive cannot improve that claim. It can only (a) characterize HECC better, (b) test
> sensitivity honestly, and (c) destroy leg (a) via a side channel.**
>
> **A CC3-pass / HECC-miss is a legitimate physics-regime finding. `[R12]` already demonstrates
> this project reports its failures rather than fitting them — F1 fired, F4 fired, H_null was the
> headline, `45-…` §5.1 was retracted at cost, and an accusation against Daily's `0.25` was
> withdrawn with the words "the accusation was ours, and it was wrong." That is a genuinely high
> standard and I found no evidence of coefficient-fitting anywhere in the corpus I read.**
>
> **The threat is not that someone will cheat. It is that the most physically-correct action
> available — adopting as-manufactured geometry and an impeller-only measurand on HECC — points
> HECC's signed error directly at zero, and doing the right thing without a pre-registration
> would leave the project unable to prove, even to itself, that it had not fitted.**
>
> **Do the right thing. Predict the direction first. Accept the outcome. Write `DO-NOT-FIT.md`
> before you open another CSV.**
