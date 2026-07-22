# v2 FACT-BASE — the shared brief for both papers (drafters MUST read first)

**This is a BRIEF, not paper text.** It is never quoted in either paper. It carries the locked
claims, the integrity rules, and the source pointers. **It contains no typed result numbers** —
every number in the papers is a `\`-macro from `../tex/generated/numbers.tex` (the live, guarded
pipeline one level up at `docs/paper/tex/generated/numbers.tex`), or a `\TODOnum{...}` placeholder.
The macro map is at the end of this file (§7), filled from the generator.

---

## 1. The two papers

- **Paper A — "Meanline modelling and validation of centrifugal compressors: a falsification
  study."** arXiv (physics.flu-dyn). IMRAD. The science paper.
- **Paper B — "Design your own centrifugal compressor with turbo-design."** Full tutorial /
  engineering guide. **Leads with the honest validation envelope, not marketing.**

Both papers describe **a model that is falsified on the map.** Neither may claim the model matches
the rig. This is not a hedge; it is the result.

## 2. The locked verdict (never contradict; never soften)

Sources: `docs/new-nasa-data/plans/_executed/04-paper-outline.md` §4; `findings/23-m4-terminal-ceiling.md`;
`findings/17-er13d-result.md`; `findings/13-p4-er13c-result.md`; `findings/11-p3-baseline-result.md`.

1. **The model is FALSIFIED on the map.** One coefficient set, all machines, no per-machine
   retuning. The signed stage-PR errors on Eckardt / HECC / CC3 do not share a sign or magnitude;
   the residual is **structural**.
2. **The residual is LOCALISED to the vaned diffuser (outcome O1)** — "structural but unlocalised"
   became "structural, and it lives in the diffuser." Corroborated three independent ways:
   - **E-R13b** decomposition: residual in the vaned diffuser; impeller within band.
   - **E-R13c** (vaned vs vaneless, same impeller): the vaned−vaneless PR delta is **over-predicted**
     (macro `\ERcVanedVanelessOverpred`) — "right impeller, wrong diffuser." The 90° bend did not
     rescue it.
   - **E-R13d** (clearance sweep): reproduces the **blind-committed sign** `d(PR)/d(clearance) < 0`,
     but the **magnitude is too shallow (D3)** — model is a fraction (`\ERdSlopeRatio`) of the
     measured slope, 95 % CIs non-overlapping.
3. **HECC's falsification leg is SUSPENDED (G0, input-side)** — the Phase-0 geometry verdict closed
   *against* us: NASA's design-intent-vs-as-manufactured figure is a real CFD result (~stage-PR
   scale commensurate with the residual), so the anchor may itself carry design intent. P0–P4
   **localise and corroborate**; they do **not** re-open the three-machine sign-split claim.
4. **The sign-split stays CONFOUNDED** across machine class, Mach number, loading, and Aungier's
   validity range. Breakable only by a fourth machine in an empty quadrant.
5. **M4 (the fourth machine) TERMINATED at its ceiling** (`findings/23-m4-terminal-ceiling.md`):
   *"the de-confounding machine is not accessible with adequate provenance."* Q_B (splittered +
   low-PR) is empty; Q_A's sole lead (RADIVER) fails the data gates on the open record (no PR/η
   uncertainty band; the clean measured quantity is full-stage-through-a-vaned-diffuser, needing a
   vaned-diffuser capability the code does not have and the gate forbids adding as a knob). This is
   a **pre-committed, legitimate, publishable terminal outcome — not a failure to be tuned away and
   not a licence to lower the gates.** It is the **declared limit** of the study.
6. **R12 already REFUTED slip** as the residual's cause (`docs/centrifugal/46-r12-result.md`). Do
   not reopen slip as an explanation.
7. **No torque channel** in the HECC archive → parasitic work cannot be separated from internal
   loss by measurement. E-R13d therefore scores the **clearance-loss + leakage SUM**, attributing to
   neither alone. CLAUDE.md rule 6 stands unaided. **Say so.**

## 2a. AMENDMENT 2026-07-18 — exploratory flow-resolved anatomy (findings 24 & 25)

**Logged amendment.** This section is an addition to §2, made after the campaign closed, on the
maintainer's explicit decision. §2's seven locked verdicts are **unchanged**: nothing below amends,
softens, or re-opens any of them. What follows is *new material of a different evidential class*,
and its class must travel with it wherever it is used.

**STATUS: EXPLORATORY. Post-campaign. NOT pre-registered.** These two studies were run *after*
inspecting the measured map, prompted by the maintainer's reading of the scorecard. They carry no
blind commitment, no locked prediction, and no withdrawal clause. Every drafter who uses them
**must say so in the text** — in the abstract and at the section opener, not in a footnote. The
rest of Paper A earns its credibility from pre-registration; material that did not go through it
cannot borrow that credibility silently.

Sources: `docs/new-nasa-data/findings/24-exploratory-map-anatomy.md` (empirical),
`findings/25-exploratory-choke-mechanism.md` (mechanistic). Drivers: `my_scripts/hecc_map_anatomy.py`,
`my_scripts/hecc_choke_anatomy.py`.

8. **The high-flow residual is DOWNSTREAM-ONLY.** Across the vaned map the impeller-exit channel
   (TPR30) tracks the measurement while the stage channel (TPR70) departs at high flow; inside a
   0.3 % flow window at the top speed the TPR30 residual is flat to a fraction of a point while the
   TPR70 residual spans tens of points. The divergence collapses onto a **single curve in normalised
   flow** across all seven speedlines — governed by flow coefficient, essentially not by speed —
   with a uniform onset near φ ≈ 0.95. This **adds flow-resolved anatomy to O1 (verdict 2)**; it
   does not amend it.
9. **The model's choke mechanism EXISTS, is rule-5 clean, and fires LATE — it is not absent.**
   Seven mechanisms, all on mass-flux peaks, never on raw absolute Mach. **Zero rows choke** on the
   scored map (574/574 converged): the flat model speedline is a genuine prediction, not dropped
   points. Pushed past the measured edge the model produces a violent collapse, displaced several
   per cent in mass flow. Cause: the diffuser-inlet total pressure feeding the mechanism is too
   high. **Any statement that the model "has no choke model" or "cannot choke" is FALSE and must not
   be written.**
10. **A structural wiring defect is REPORTED, NOT FIXED** (maintainer's decision, 2026-07-18,
    consistent with `docs/DO-NOT-FIT.md`): the vaned-diffuser `throat_area` is consumed only inside
    the choke-loss term, while continuity uses the annulus area — several times larger. Correcting
    it alone does **not** move the choke point materially, so it is a real defect and *not* the
    cause of the late choke. Report both halves of that sentence together.
11. **ONE defect, TWO signatures — do not double-count.** Findings 24 and 25 are the empirical and
    mechanistic views of the same downstream deficit. They corroborate each other; they are not two
    independent results and must never be presented as adding up.
12. **The station-6 (P06) tap is CAMPAIGN-DEPENDENT and its level is untrustworthy.** In one
    campaign P06 reads below P07 in nearly all rows — total pressure rising across a stationary row,
    which is impossible. The diffuser-versus-EGV apportionment therefore carries large tap
    uncertainty and **must not be quoted tightly**; the leg split survives, the level does not. This
    is `CLAUDE.md` rule 7b's two-campaign trap, caught by segmenting.

**MACRO STATUS (updated 2026-07-18, later same day).** Findings 24 and 25 **are now wired**:
families `\Anat*` (finding 24) and `\Choke*` (finding 25), computed live by
`my_scripts/paper_numbers_tex.py::_exploratory_anatomy()` from `hecc_map_anatomy.py::map_anatomy_live()`
and `hecc_choke_anatomy.py::choke_anatomy_live()`. Regenerate with
`uv run python my_scripts/paper_numbers_tex.py`. Finding 26's family (`\Env*`) was wired after these
two; verify it is present before quoting an envelope number. **Generator-backed is not
pre-registered** — the EXPLORATORY labelling obligation above applies to every one of these macros
regardless of the fact that a guard now computes them.

13. **Recomputation is the authority, and it has already overruled the prose four times.** Wiring
    these macros caught four numeric errors in the findings' own text: a stale choke-count reading
    (withdrawn by the flow-convention fix in `8822bf2`), an unreproducible "20–100×" downstream
    shortfall (correct: `\ChokeDownstreamFactorLo`–`\ChokeDownstreamFactorHi` over the correct-sign
    speedlines, with the 105 % sign inversion reported separately), a transposed TPR30 model-drop
    bound, and an understated agreement factor. A fifth was caught in the figure set: three map
    generators labelled their axis `(model − rig)/rig` while plotting `(rig − model)/rig`, which
    would have inverted every sign statement about the centrepiece figure. **Where prose and a live
    macro disagree, the macro wins and the prose gets fixed.**

## 3. Integrity rules (mandatory for every drafter)

- **NEVER un-falsify.** Do not write that the model matches, is validated, or is vindicated. The
  strongest permitted framing is: *a localised, thrice-corroborated structural residual on HECC,
  denominated for the first time in measured inputs — not a clean falsification, and not a
  vindication.*
- **NEVER type a number.** Use a `\`-macro from `../tex/generated/numbers.tex`, or `\TODOnum{desc}`.
  A hand-typed number has gone stale ten times in this project.
- **One coefficient set / no retuning.** Never suggest a coefficient was changed to fit.
- **The structure is the pre-registration.** Do not fit prose to a hoped conclusion.
- **M4 is a closed declared limit, not future work to be run here** (it reached terminal state).
- **Do not analyse the upstream axial-core defects** — out of scope for this branch (CLAUDE.md).
- Nothing outward-facing (submission, push) without the maintainer's explicit approval.

## 4. What survives from v1 (reuse the METHOD, discard the CONCLUSIONS)

Reusable (method layer): the C1 equations companion (`../../v1/tex/companions/C1-equations`), the
uncertainty tiers STATED/DERIVED/SCALED (`../../01-uncertainty.md`), the experiment-register format
(`../../02-experiment-register.md`), the C2 rig descriptions, the aero-model and correlation-audit
sections (v1 `sections/01,03,05`). Discard: every "mechanism unidentified / unlocalised" line, the
reconstructed-flowpath/vacuous-gate apparatus, the stage-only-confound framing.

## 5. Machines & data

Eckardt Rotor O (splitter-free, low-PR, in Aungier range); NASA HECC (splittered, high-PR, out of
range) + the HECC archive (as-manufactured geometry, measured vaned map, impeller-only TPR30/ETA30,
inlet surveys, backface seal-ΔP incl. CLSDP≈0, a vaneless build of the same impeller); NASA CC3
(splittered, high-PR, out of range). No torque channel anywhere.

## 6. Section → source-doc map (for drafters)

| section | primary sources |
|---|---|
| Methods: state chain / rothalpy / frame discipline | `CLAUDE.md` physics rules; v1 `sections/05`; C1 companion |
| Methods: slip | `turbodesign/centrifugal/slip.py`; `docs/centrifugal/46-r12-result.md` (R12 refuted slip) |
| Methods: internal vs parasitic losses | `CLAUDE.md` rule 6; `turbodesign/centrifugal/losses.py`; C1 |
| Methods: uncertainty tiers | `../../01-uncertainty.md` |
| Machines & data | `../../02-experiment-register.md`; C2; `findings/05-phase0-geometry-verdict.md`, `07-p1-inputs-verdict.md` |
| Validation campaign P0–P6 | `docs/new-nasa-data/README.md`; `findings/11,13,17,18,19,20`; `plans/06-campaign-design.md` |
| Results: O1, E-R13c, E-R13d, seal-ΔP, TD-inlet | `findings/13,17,18,19`; outline §4 |
| Discussion: SUSPENDED leg, confound, M4 | outline §4; `findings/23-m4-terminal-ceiling.md`; `21,22` |
| Config provenance table (I1) | `findings/20-config-provenance.md` |

## 7. Macro map (Step 3a — computed, never typed)

All macros are defined in the **live** `docs/paper/tex/generated/numbers.tex` (regenerated by
`my_scripts/paper_numbers_tex.py`, guarded by `test_paper_numbers_tex.py`), which the shared
preamble `\input`s. **Cite the macro name; never the value.** Values are shown NOWHERE in this
brief on purpose — reading a value here and typing it into prose is the exact staleness this whole
apparatus prevents.

**The three-machine sign-split (the falsification):**
`\PREck` `\PRHecc` `\PRCthree` — signed stage-PR error per machine (Eckardt −, HECC +, CC3 +).
`\PRmodelX` / `\PRmeasX` — model vs measured stage PR (X ∈ Eck/Hecc/Cthree).
`\KPREck` `\KPRHecc` `\KPRCthree` — each error as a multiple of its own measurement band.
`\KPR` `\KPsi` — headline band multiples (PR, work factor). `\AungierPRMax` — Aungier's PR≤ range.
`\NCorrelationsWithRange` (six) / `\NOutOfRangeOnAllSix` — HECC & CC3 outside the range on all six.

**The internal-vs-parasitic budget (rule 6):**
`\GapIntX` / `\GapIntKjX` / `\GapIntRelX` — required internal-loss gap (= PR error restated in J/kg;
NOT an independent result — see `test_paper_numbers_tex.py`). `\DhMixX`, `\CoppageShareX`,
`\FcX`/`\FcRecoveryX`, `\PhiflowX` — loss-channel and flow-coefficient figures.
`\ParaGateDPRX` / `\ParaGateDPsiX` / `\ParaGateShareX` — the parasitic gate (parasitic work cannot
move impeller pressure by construction; the gate quantifies that). `\ImpOnlyErrHecc` — E-R9
impeller-only error (diffusion system not load-bearing).

**E-R13c — vaned-vs-vaneless differential (O1 corroboration, NEW in Step 3a):**
`\ERcDeltaModel` / `\ERcDeltaMeas` — model vs measured (vaned − vaneless) stage-PR delta.
`\ERcDeltaRatio` — the ratio (model over-predicts the delta → residual in the vaned diffuser).
`\ERcVanelessPRmodel` / `\ERcVanelessPRmeas` — vaneless stage PR, model vs measured.
`\ERcVanelessImpModel` / `\ERcVanelessImpMeas` — vaneless impeller-only PR (the "impeller is right"
check). Source: `findings/13-p4-er13c-result.md`.

**Counts / apparatus:** `\NExperiments`, `\NCoefficients`, `\NCorrelations`.

### 7b. Formerly-pending macros — NOW WIRED (self-contained, guarded)

These P5 results were `\TODOnum` in the first drafts because their drivers read untracked data
(`my_scripts/outputs/results.jsonl`) or an uncommitted scratchpad. **They now have self-contained
drivers** that re-solve the committed archive rows through the frozen model on a clean checkout, are
emitted by `paper_numbers_tex.py`, and are guarded by `test_paper_numbers_tex.py`. Each reproduces its
finding exactly. Cite the macro; never the value.

- **E-R13d clearance slope** (verdict **D3**, sign correct, magnitude too shallow):
  `\ERdModelSlope`, `\ERdMeasSlope` (TPR30, %/mil), `\ERdSlopeRatio` (≈0.54). Driver:
  `my_scripts/hecc_er13d.py::clearance_slopes_live()`. Source: `findings/17-er13d-result.md`. The
  locked caveat (clearance-loss + leakage SUM only, no torque channel) stays in prose.
- **Seal-ΔP (CLSDP) null**: `\SealResMean`, `\SealResSEM`, `\SealResMeanSEM` (dRES_TPR30, ≈−0.63).
  Driver: `my_scripts/hecc_seal_dp.py::seal_dp_null()`. Source: `findings/18-seal-dp-study.md`.
- **Constant-cp η inflation**: `\ConstCpEtaInflation` (≈0.7 pt). Driver:
  `my_scripts/hecc_stage.py::eta_inflation_points()`.

**M4** carries no result number: state it in prose (spelled-out small counts — "seven candidates,"
"four data gates" — are guard-safe words, not digits). Source: `findings/23-m4-terminal-ceiling.md`.
