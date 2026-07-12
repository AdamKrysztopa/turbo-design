# PHASE C — paste-ready prompt

Project: /Users/adamkrysztopa/projects/aviation/turbo-design, branch feat/nasa-hecc.

READ FIRST, IN ORDER (binding): docs/PHYSICS-RULES.md; docs/paper/02-experiment-register.md
(THE REGISTER -- your map of everything already tried and killed); docs/centrifugal/24-the-map.md
(CONTAINS RETRACTIONS -- they are the point); docs/centrifugal/25-prereg-r2.md; 21-prereg.md;
data/coefficients.md §3.5, §6b, §10; docs/paper/01-uncertainty.md; docs/paper/03-phase-b-findings.md
(THE PHASE-B REVIEW -- four audits, and it RETRACTED THE HEADLINE RESULT).

## STATE

HEAD = <FILL>. `uv run pytest -q` -> 343 passed, 4 xfailed. Tree clean.
FROZEN COEFFICIENT SET: data/coefficients.md, blob 7cb80c15c237a02013916731c1ca87dd45c19bcc
(RE-PINNED TWICE, both times DELIBERATELY and with proof: once for the fabricated-author fix
(values provably untouched), once for E-R3 (values DID move -- see below)). tests/validation/test_frozen_coefficients.py
enforces ledger==code BOTH ways. IF IT GOES RED, A CONTROL IS CONTAMINATED -- STOP.
INVARIANTS, permanently: `git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'` MUST be
empty. The assistant-tooling grep guard (see the session brief for the literal command; the token is
deliberately NOT written into a tracked file, because writing it here would itself trip the guard --
that is not a joke, it happened) MUST return nothing. It has been RED ONCE. Run it; do not assume.
NEVER run bare `ruff format .` -- scope it. Do NOT `git add -A`. Do NOT squash.

## WHAT PHASE B CHANGED, AND YOU MUST NOT WRITE THE OLD STORY

*** THE "SURVIVING RESULT" DID NOT SURVIVE. *** The required-internal-loss inversion (b1:
HECC +6431 / Eckardt -4359 / CC3 +21690 J/kg) is an EXACT TAUTOLOGY of the PR error:
    gap  ==  R * T2_model * ln(PR_model / PR_measured)
verified to 1e-11 J/kg, with implied T2 = 398.2 / 324.7 / 397.6 K (the correct exit static
temperatures). Its "opposite signs" were ARITHMETICALLY GUARANTEED by the PR errors' opposite
signs. It is an honest unit conversion into loss-space and NOTHING MORE. The words
"independently reproduces the 6-7 kJ/kg", "SOLID", and "THE SURVIVING RESULT" are RETRACTED.
**There is ONE result (H_doctrine), not two.** Any draft that presents b1 as independent
corroboration is wrong and will be rejected.

Also retracted: the D_eq=2 "knife-edge". W_sep = W2*D_eq/2 equals W2 EXACTLY at D_eq=2 -- the
branch is C0-CONTINUOUS, worth 0.01 pp. "W_sep jumps" / "balanced on a discontinuity" is FALSE.

Also corrected: ~111 citations to "Zhang et al. 2021" are a FABRICATED ATTRIBUTION. The paper is
Kovar, P.; Tater, A.; Macak, P.; Vampola, T., Energies 2021, 14(24) 8545, doi:10.3390/en14248545.
Verify the bibliography against the PDF title page YOURSELF before submission.

## WHAT SURVIVES, AND IS THE PAPER

**H_doctrine.** ONE frozen coefficient set, THREE machines, PR errors of OPPOSITE SIGN.
*** USE THE POST-E-R3 NUMBERS. THE PRE-E-R3 ONES ARE SUPERSEDED (26/27-prereg-r3): ***
  Eckardt O  -4.51%  (impeller-only, decisive; was -4.57%)
  HECC       +5.30%  (STAGE;          was +5.79%; PR 4.932766316914807)
  CC3       +19.24%  (impeller-only, digitized, contaminated; was +20.94%)
  psi 0.8202614768286391 | eta_poly 0.8647596926867122
H_doctrine SURVIVED E-R3 -- the one experiment that could have killed it (P2). The opposite signs
are NOT an artefact of the two transcription defects. NOT Mach (same-Mach opposite signs).
NOT geometry (my_scripts/geometry_sensitivity.py: 3.59x / 7.38x / 5.27x the RSS band; no sign flips).
Nothing was tuned; the freeze commit PREDATES both out-of-sample machines.

**STATE THE CONFOUND HONESTLY, IN THE ABSTRACT:** HECC is a STAGE measurand whose vaned diffuser
runs at D_f = 1.14 -- OUTSIDE EVERY FITTED RANGE, which by our own rule is an ERROR, not an
extrapolation. The clean impeller-only opposite-sign pair is Eckardt(-) vs CC3(+), and CC3 CAN NEVER
PASS (SCALED band, docs/paper/01-uncertainty.md rule 2). Say this. Do not bury it.

**"ONE COEFFICIENT SET" IS NOT "ONE MODEL".** ImpellerEntranceDiffusionAungier and
ImpellerChokeAungier are STRUCTURALLY ZERO on Eckardt and CC3 (no published throat area); exit metal
blockage is 0.0 there. Every omission works AGAINST the model, so the finding survives -- but the
paper MUST carry this table. It is the project's own signature defect class, live on two of three
validation machines, and no document has ever disclosed it.

**THE OPEN MECHANISM -- and the one lead.** Two mechanisms were proposed and BOTH refuted by their own
probes (recirculation: parasitic, cannot move pressure; mixing's 1/Z collapse: structurally inert).
The pressure mechanism is UNIDENTIFIED -- SAY SO. The single strongest lead, found INDEPENDENTLY by
two Phase-B auditors: ImpellerMixingAungier's W_out (losses.py:850) uses the INLET-frame tangential
velocity (W_u1xi = U1) in an EXIT mixed-out state. The code is BYTE-FAITHFUL to Kovar Eq. (45) -- this
is NOT our bug -- but it is Eckardt's LARGEST internal loss (2766 J/kg, ~50% of its internal budget),
and the exit-frame reading moves Eckardt -4.57% -> -1.74%. All three readings are pathological
(exit-frame => the term is IDENTICALLY ZERO at zero blockage; Aungier's book reportedly uses a
meridional-only difference). ADJUDICATING NEEDS AUNGIER (2000), WHICH IS NOT HELD.
*** THE PRE-REGISTRATION IS ALREADY WRITTEN AND COMMITTED: docs/centrifugal/28-prereg-aungier.md. ***
READ IT BEFORE ACQUIRING THE BOOK. If you open Aungier (2000) first, THE EXPERIMENT IS VOID.
It locks Q1-Q5, including the one that matters: Q4 -- if the corrected form CLOSES the HECC gap, the
paper's central claim CHANGES from a falsification to a MECHANISM, and that must not be suppressed
because the falsification is the story already drafted. BOTH OUTCOMES ARE PUBLISHABLE.

## YOUR TASK -- PHASE C: FIGURES FIRST, THEN THE PAPER. ARXIV-FIRST.

*** THE COMMISSIONING FINDING OF PHASE B: A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS. ***
The HECC passage SELF-INTERSECTED -- hub outboard of shroud, negative area, exit area 23x too small.
It survived 340 tests, 63 registered experiments, a root-cause analysis that NAMED the defect, and
four audit passes. The PI found it in two seconds BY LOOKING AT THE PLOT. Every figure below exists
so that a human can do that again. THE FIGURES ARE NOT DECORATION; THEY ARE THE INSTRUMENT.

### C1. THE FIGURE PACK (do this FIRST, before one line of LaTeX)

One committed script per figure, under my_scripts/figures/, each writing a PDF **and** a PNG to
docs/paper/figures/, each re-runnable from a clean tree, each with the command in its docstring.
NO FIGURE MAY CARRY A NUMBER THAT NO COMMITTED SCRIPT PRODUCES.

**F1 -- GEOMETRY, ALL THREE MACHINES, SIDE BY SIDE.** Meridional hub/shroud for HECC, Eckardt O, CC3
on a common (x, r) axis, from the SAME data the solver reads (MeridionalPath), with: the impeller
LE/TE stations marked; b2 drawn AS AN ARROW ALONG X (rule 4, made visible); the passage span plotted
BENEATH each machine as span(m) vs meridional distance, with a ZERO LINE. If any span touches zero,
the figure must SHOW it. Overlay each machine's published/parametrised geometry where the source
gives one (Eckardt: Kovar Table 1 / TM-75232; CC3: Kulkarni/McKain; HECC: NASA App. C) so the reader
sees model-vs-source, not just the model. *** THIS FIGURE IS THE ONE THAT WOULD HAVE CAUGHT A2. ***

**F2 -- THE MAP.** Signed PR error vs machine, one frozen set, with each machine's 2-sigma
measurement band AND its RSS geometric band (1.61 / 0.62 / 3.98 pp). Zero line. The opposite signs
must be visible at a glance. Mark HECC as STAGE and Eckardt/CC3 as IMPELLER-ONLY -- different markers,
and say why in the caption.

**F3 -- NOT MACH.** PR error vs M_w1s, showing HECC (0.840, +5.79%) and Eckardt@18k (0.857, -7.07%)
at the same Mach with opposite signs. This one figure kills the compressibility escape.

**F4 -- THE LOSS BUDGET, NORMALISED BY U2^2**, stacked bars per machine, INTERNAL vs PARASITIC
separated by rule 6 (parasitic hatched). Mark the terms that are STRUCTURALLY ZERO on each machine
(entrance diffusion, choke on Eckardt/CC3) -- the reader must SEE that it is not one model.

**F5 -- THE MIXING-TERM LEAD.** W_sep vs W_out per machine under the three readings of Eq. (45)
(inlet-frame as shipped; exit-frame; meridional-only), and the resulting PR error. Label the shipped
one AS PUBLISHED, and label the others AS UNTESTED HYPOTHESES, NOT RESULTS.

**F6 -- GEOMETRY SENSITIVITY.** Tornado plot per machine: each input's contribution to the PR band,
against the reported error. Shows no sign can be flipped. (my_scripts/geometry_sensitivity.py already
computes this -- make it plot.)

**F7 -- THE SPEEDLINE.** HECC model vs measured, with the measurement band. Regenerate; the existing
one predates S0-S7.

RULES FOR EVERY FIGURE: colourblind-safe; readable at one column; NO chartjunk; units on every axis;
the measurement band drawn wherever a measurement exists; and the caption states the SOURCE of every
measured number. Publish the pack as an Artifact for the PI to review BEFORE the LaTeX starts.

### C1b. THE LITERATURE REVIEW -- TWO HALVES, AND THE THEORY HALF IS A TABLE

An existing draft lives at docs/centrifugal/13-literature-review.md. IT IS STALE AND IT HAS BEEN
RETRACTED IN PLACE AT LEAST ONCE. Do not extend it -- REBUILD it as docs/paper/04-literature.md.

**HALF ONE -- THEORY. ONE TABLE, EVERY EQUATION, AND WHETHER WE USE IT.**
The centrifugal meanline loss canon is a CATALOG, and the paper's whole argument is about which
members of it we invoke. So enumerate it. ONE ROW PER CORRELATION. Columns, exactly:

  | # | loss / model | the EQUATION (LaTeX, as published) | author, year | source HELD? | INTERNAL or PARASITIC (rule 6) | USED? | value/coefficient as shipped | where it lives (file:line) | notes / caveats |

  USED? must be one of, and be HONEST about it:
    ADOPTED        -- wired into OhLossSet, fires on at least one machine
    ADOPTED-INERT  -- wired in, but STRUCTURALLY ZERO on some/all machines. NAME WHICH MACHINES.
                      (ImpellerChokeAungier is inert on HECC at every reachable flow;
                       ImpellerEntranceDiffusionAungier is structurally ZERO on Eckardt and CC3
                       because they publish no throat area. THIS IS THE "one coefficient set is NOT
                       one model" FINDING -- the table is where it becomes visible.)
    CANDIDATE      -- in candidates.py, tested, NOT adopted (Coppage recirculation; MixingBounded)
    REJECTED       -- considered and rejected, WITH THE REASON AND THE NUMBER
                      (Johnston & Dean two-zone: needs a jet/wake split this code cannot supply;
                       Qiu slip: computed, not adopted; the LE-projection blade length; etc.)
    NOT IMPLEMENTED-- exists in the canon, we do not have it. Say so. Do not hide the gaps.

  Cover, at minimum: incidence (Stanitz / Conrad / Aungier / Gravdahl), choke (Aungier), entrance
  diffusion (Aungier + the Kosuge stall branch -- WHICH WE DO NOT IMPLEMENT, say so), blade loading
  (Coppage / Aungier), skin friction (Coppage / Jansen / Aungier), clearance (Jansen / Rodgers /
  Krylov-Spunde / Aungier), mixing (Johnston & Dean / Aungier), recirculation (Coppage / Rodgers /
  Oh / Aungier), disc friction (Shepherd / Daily & Nece / Aungier / Boyce), leakage (Aungier),
  vaneless diffuser (Stanitz / Coppage / the 1-D ODE system), vaned diffuser + EGV (Aungier, Carter's
  rule), and SLIP (Busemann / Stanitz / Wiesner / Qiu). A SECOND, SHORTER TABLE for slip is fine.

  A companion table for the DIFFUSION SYSTEM (vaneless / vaned / EGV) and one for the SLIP models.

**HALF TWO -- EXPERIMENTS. What has actually been MEASURED, and what the number really is.**
One row per candidate validation machine -- INCLUDING THE ONES WE CANCELLED, because the cancellations
are a result. Columns: machine | rig | source | what is PUBLISHED | MEASURED or DESIGN-INTENT? |
measurand + rating station | stated uncertainty | USED / CANCELLED, and WHY.

  *** THIS HALF IS WHERE THE PROJECT'S SHARPEST METHODOLOGY FINDING LIVES. *** FIVE times, a number
  this project called "measured" was NOT: LSCC's PR is labelled "Estimated"; Eckardt's Table 4.1 is a
  1969 Daimler-Benz DESIGN-CODE output (Table 6.1 is the measured one); LUT's headline is
  total-to-STATIC past a VOLUTE; CC3's "4.0 / 0.60 / >=86%" sit under a caption reading "TABLE 1.--
  DESIGN REQUIREMENTS" and the efficiency cell literally reads ">=86" (you cannot MEASURE ">=86%");
  Eckardt Rotor A has no measured data in any held source. EVERY ONE was caught ONLY by opening the
  source and reading the CAPTION. Put the caption text in the table, verbatim, in quotes.

  Cover: HECC, Eckardt O, CC3 (the three RUN); LSCC, LUT, Eckardt A, SRV2 (the CANCELLED).

**PROVENANCE RULES FOR BOTH HALVES -- NON-NEGOTIABLE:**
  - Mark EVERY source HELD / NOT HELD / PAYWALLED. `ls research/papers/` DEFINES "held".
  - *** DO NOT CITE AN EQUATION NUMBER TO A PAPER YOU HAVE NOT OPENED. *** This project has ONE
    recorded defect of exactly that (R8, Meroni 2018) -- and then found THREE FABRICATED AUTHOR
    ATTRIBUTIONS on papers it HAD opened and read correctly (Kovar-not-"Zhang";
    Yang/Liu/Zhao-not-"Li,Zheng"; Agromayor/Muller/Nord -- "Anand" and "Pini" were INVENTED).
    *** GETTING THE PHYSICS RIGHT IS NOT EVIDENCE THAT THE PROVENANCE IS RIGHT. ***
    VERIFY EVERY AUTHOR LIST AGAINST THE PDF'S TITLE PAGE. Yes, all of them. Again.
  - Where a correlation is known only through a SECONDARY transcription (Oh 1997, Aungier 2000,
    Coppage 1956, Jansen 1967, Wiesner 1967 are ALL not held), SAY SO IN THE ROW. The equation is
    cited "X via Y", never bare "X".

### C2. THE PAPER (only after the PI signs off on the figures)

arXiv-first, LaTeX, in docs/paper/. Target: physics.flu-dyn or eess.SY.
Structure: the contribution is METHODOLOGICAL AND NEGATIVE. Lead with it.
  1. A meanline loss set with one frozen coefficient set cannot span three centrifugal machines --
     the errors do not share a sign, so there is no bias to calibrate out.
  2. The falsification is quantified and robust (geometry gate, Mach gate, parasitic gate).
  3. The MECHANISM IS UNIDENTIFIED. Say it in the abstract. Four mechanisms were invented and
     refuted -- INCLUDING TWO BY THE DOCUMENTS WRITTEN TO CATCH THE FIRST. Report that; it is the
     most transferable thing here.
  4. The methodology findings ARE the paper's second half: "a term that cannot fire cannot be caught
     being wrong" (8); "a test that cannot fire catches nothing" (3); "a geometry nothing plots is a
     geometry nothing checks" (1, NEW, and it is the one a human found); "honest sourcing moved the
     model AWAY from the measurement" (6); "verify against the source, not our own summary" (5
     machines, and now a FABRICATED AUTHOR on ~111 citations).
  5. Negative results and dead ends: the register, as an appendix. It saves the next person weeks.

WRITE NOTHING YOU HAVE NOT RE-DERIVED. The paper's own headline table was STALE in docs/paper/
(00-INDEX/01-uncertainty said PR 4.9502 / psi 0.8190; the frozen truth is 4.955847 / 0.8192632), and
psi's k-ratio is 1.16x, NOT the 1.4x the docs print -- the doc's own two numbers do not yield its own
ratio. RE-RUN EVERY NUMBER. Cite the script that produced it.

### C3. BLOCKING ITEMS -- clear before submission

1. Kovar/Zhang: verify the bibliography against the PDF TITLE PAGE. Cross-check EVERY other held
   paper's author list the same way -- if one attribution was invented, assume others may be.
2. data/coefficients.md: 21 Kovar sites remain (the ledger is a FROZEN CONTROL; the PI must decide
   whether to re-pin the blob). Resolve before the paper cites the ledger.
3. MixingBoundedLossSet: the mandatory "# UNVERIFIED -- THIS PROJECT'S OWN, NOT A PUBLISHED
   CORRELATION" label is MISSING in data/coefficients.md and in TWO register tables. It may NEVER
   appear in the paper without it. It is a DIAGNOSTIC PROBE, never a model.
4. candidates.py is OUTSIDE the freeze guard's PHYSICS_MODULES -- k=0.02 and z_reference=25.0 have no
   chain of custody. Either bring them under the guard or state they are outside it.
5. [CLOSED] The two physics defects are now FIXED and PRE-REGISTERED (E-R3, 26/27-prereg-r3.md).
   *** AND THE FREEZE GUARD STAYED GREEN THROUGH BOTH -- 120/120, THE WHOLE TIME. ***
   Neither was a NAMED coefficient; both were STRUCTURAL LITERALS (a `2.0 *` in an expression, a
   `/2.0` in an ODE). They moved HECC's PR by 1.0 pp and the ledger guard could not see them.
       A COEFFICIENT LEDGER GUARDS THE NUMBERS YOU THOUGHT TO NAME.
       THESE WERE FACTORS OF TWO HIDING IN THE ALGEBRA, NOT IN THE LEDGER.
   PUT THIS IN THE PAPER. It joins "a term that cannot fire", "a test that cannot fire", and "a
   geometry nothing plots" -- a control that watches only enumerated VALUES is blind to the FORM of
   the equations they sit in. (Historical detail, for the register only:
   (docs/paper/03-phase-b-findings.md S4). BOTH move published numbers. NEITHER may be quietly
   edited into the frozen set -- each needs a NEWLY PRE-REGISTERED experiment and a new blob.
     (a) ImpellerSkinFrictionJansen d_h (losses.py:583) carries a factor 2.0 that Kovar Eq. (29)
         DOES NOT HAVE, and that its own adjacent term2 does not have either. Ledger says
         "VERBATIM". It is not. MEASURED: HECC PR 4.9558 -> 4.9691, +5.79% -> +6.06%.
         *** THE SEVENTH TIME HONEST SOURCING MOVED THE MODEL AWAY FROM THE MEASUREMENT. ***
     (b) VanelessSpace's two friction ODEs disagreed by EXACTLY 2 -- the RATIO of the two is
         rho*V^2/(r*Vt), INDEPENDENT of the Cf convention, so NO Cf made both right.)
   NOTE for the paper: D1 (Jansen) makes HECC WORSE in isolation (+5.79 -> +6.06%) -- THE SEVENTH
   "honest sourcing moved it away". D2's improvement is NOT a sourcing fix; it is an
   internal-consistency repair that needed no source. Do not conflate them.
6. Five tables/figures have NO regeneration script (D4 blockage lever; D5 D_f envelope; D6 free slip;
   00-INDEX §4 six-corrections; the digitization pipeline). Either script them or cut them.

## STANDING RULES -- NON-NEGOTIABLE. EVERY ONE HAS BEEN VIOLATED AT LEAST ONCE.

- Failures are REPORTED, never tuned away. NOTHING IS TUNED. The frozen set is a CONTROL.
- NEVER duplicate configuration into a test or a figure -- IMPORT it. (The passage bug WAS a
  duplicated configuration.)
- A model that returns zero is not conservative -- it is UNTESTABLE. A test that cannot fire catches
  nothing. A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS.
- *** THE PLAN CAN BE WRONG, AND OURS HAS BEEN, REPEATEDLY -- INCLUDING THE PRE-REGISTRATION WRITTEN
  TO CATCH THE PLAN BEING WRONG, THE SYNTHESIS DOCUMENT WRITTEN TO STATE THE MECHANISM (WHICH STATED
  THE WRONG ONE, TWICE), AND THE PHASE-A NOTE THAT CLAIMED "ALL INVARIANTS VERIFIED" WHILE AN
  INVARIANT WAS RED. VERIFY AGAINST THE SOURCE, NOT AGAINST OUR OWN SUMMARY. ***
- An explanation is part of the provenance system: a wrong one propagates exactly like a wrong
  coefficient. FIVE have now been invented and refuted.
- Numbers over adjectives. ONE COMMIT PER LOGICAL UNIT. Do NOT squash.
