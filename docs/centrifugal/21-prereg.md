# Pre-registration — the multi-machine validation experiment

**This document is written BEFORE any new machine's number is computed.** After the commit that
lands it, the coefficient set in `turbodesign/centrifugal/` is **FROZEN**. A coefficient change
after this commit fails CI by construction and **invalidates this pre-registration** — the
experiment must be re-declared, not amended.

The freeze — not the fit — is what makes the multi-machine result mean anything. A meanline code
with ~10 loss correlations plus a slip model has enough free parameters to hit **any single**
design point by tuning. Hitting one point proves nothing (`docs/PHYSICS-RULES.md`, validation
doctrine).

---

## 0. Status and what a violation means

**Frozen as of this commit.** The ledger blob hash below identifies the frozen coefficient set
byte-for-byte. `tests/validation/test_frozen_coefficients.py` enforces `ledger == code` in
**BOTH directions**: a value in the code that disagrees with the ledger fails, and a coefficient
that exists in the code but has no row in the ledger also fails.

Changing any frozen coefficient after this commit **invalidates this pre-registration**, and the
experiment must be re-declared from a new commit with a new blob hash.

    Frozen ledger blob: `git hash-object data/coefficients.md` = 2ddced1b98fe10df2b64639c230da8e47ed2000e

---

## 1. The baseline being frozen (HECC design point, post-Phase-1)

These are the current, measured values. Not recomputed, not rounded.

| quantity | model | NASA measured +- 2 sigma | signed error | error / 2 sigma |
|---|---|---|---|---|
| stage PR_tt | 4.955847012745787 | 4.6847 +- 0.0074 (STATED) | +0.2712 (+5.79%) | ~37x -- FALSIFIED |
| psi (work factor) | 0.8192631815566565 | 0.8100 +- 0.0080 (DERIVED) | +0.0093 (+1.14%) | 1.4x -- at the noise floor |
| eta_poly (real-gas) | 0.8681262704965542 | 0.8553 (eta_tt band +-1.1 pt) | +0.0128 (+1.5%) | ~1x -- INSIDE its error bars |

---

## 2. *** A STALE CLAIM, CORRECTED HERE ***

`19-validation-matrix.md` section 4 still says "psi has NO STATED MEASUREMENT UNCERTAINTY ON ANY
MACHINE." That was superseded the same day by `docs/paper/01-uncertainty.md`, which DERIVES
psi = 0.8100 +- 0.0080 (2 sigma, propagated from HECC's stated dT0: sigma(dT0) = sqrt(1.28^2 +
1.39^2) = 1.89 K, dT0 = 193.3 K => 0.98%; plus 2x(17/21789) = 0.156% on U2^2 => 0.99% on psi).

Our psi error is 1.4x that band -- essentially the noise floor.

**ONLY PR IS FALSIFIED BEYOND THE INSTRUMENT (~37x). NO CLAIM IN THIS EXPERIMENT MAY REST ON
psi.**

Rules of this pre-registration, numbered:

1. PR_tt is the only quantity in this experiment falsified beyond the instrument. Every
   significance verdict in section 4 is computed on PR.
2. psi is reported per machine, for the record, but **psi may never be cited as evidence, in
   either direction** (section 7 restates this as a prohibition).
3. eta is reported per machine but sits inside its own stated band at HECC; it is descriptive,
   not a falsification axis, unless a future machine's band says otherwise.

---

## 3. The five hypotheses -- the branch map

Taken verbatim from `19-validation-matrix.md` section 3.

**H_bias:** the PR error is a constant offset, ~= +5.7 %, on every machine.
=> the model is a usable design tool today, with a stated bias. Gradients trustworthy.

**H_Mach:** the PR error grows with Mach -- near zero on LSCC/LUT/Eckardt (M <~ 0.5), large on
HECC/CC3/SRV2.
=> this is the leading hypothesis, and it has independent support: **Harrison, Lou & Key (2021)**
(Purdue dissertation, obtained) find on **five modern high-speed impellers** that **every** slip
model **over-predicts** sigma, worst near design speed -- and their **one splitter-free machine
(Eckardt A) is the one where Wiesner *under*-predicts.** => **the effect is Mach-driven, not
splitter-driven.**
=> the model is usable inside a Mach band, and the band must be stated.

**H_loading:** the error grows with psi (HECC 0.81 vs CC3 0.60).
=> the project's *current* standing narrative. **Harrison's data argues against it.**

**H_ours:** the error is present everywhere, including LSCC and Eckardt -- the machines the
correlations were fitted to.
=> the defect is OURS, a transcription or wiring error, and Mach/loading are irrelevant.
=> **Eckardt is the sharpest test of this**, because Kovář et al. 2021 **selected this loss set by
fitting it to Eckardt O and A.** A miss there is unambiguous.

**H_doctrine:** the model misses different machines in different directions.
=> the one-coefficient-set doctrine is FALSIFIED. No single loss set spans the space.
=> **the most consequential possible outcome. It is reported as the HEADLINE, never buried.**

> **REFUTATION IS SYMMETRIC AND WILL BE HONOURED. If the model hits the decisive machine cleanly,
> H_ours DIES. If it misses it by +5.8%, H_Mach DIES. BOTH ARE PUBLISHABLE; NEITHER IS A FAILURE.**

⚠️ **The decisive machine is NO LONGER LSCC.** The hypotheses above are unchanged — the machine that
arbitrates them is not. LSCC publishes no measured performance quantity of any kind, so it can
refute nothing (**§9.1**). **Eckardt O at 14 000 rpm takes its place**, and it is a *sharper* test of
H_ours: Kovář et al. fitted this loss set to that exact point (**§9.2**). Read §9 before §4.

---

## 4. The decision thresholds -- STATED NOW, BEFORE ANY DATA

Use these exactly as given; do not invent new ones.

Recorded per machine: the SIGNED error in PR_tt, psi and eta, against Mach, loading (psi),
backsweep, and splitter count. Primary abscissa for the Mach axis: the impeller INLET RELATIVE TIP
MACH NUMBER M_w1s at the design point, as computed by the model (recorded, never fitted),
cross-checked against the published value wherever the source states one.

Significance of a single machine's miss: k = |signed error| / (its 2 sigma band).
- k <= 1 -> inside the instrument. NOT falsified. (For a SCALED band this verdict is FORBIDDEN --
  rule 2 of `docs/paper/01-uncertainty.md` section 3: a scaled band can never buy a PASS.)
- k > 1 -> falsified for that machine, at that k.

Verdict on the SHAPE of the error, over the machine set **{Eckardt O @14k, Eckardt O @18k, Eckardt A,
LUT, CC3, HECC}** — six points (LSCC is cancelled, §9.1; the set is restated in §10):

- **BIAS** -- every machine's PR error has the SAME SIGN, and (max - min) of the percentage
  errors is <= 2.0 percentage points, and the Mach regression below does not qualify as a slope.
  => the model is a USABLE DESIGN TOOL: gradients are right, calibrate the offset out.
- **SLOPE** -- least-squares fit of signed PR error [%] vs M_w1s over all machines run gives
  |b| * (M_max - M_min) >= 3.0 percentage points AND R^2 >= 0.7.
  => usable only INSIDE A STATED BAND, and the band is stated.
- **SCATTER / H_doctrine** -- the PR errors do not share a sign, OR neither the constant nor the
  Mach fit leaves residuals within +-2.0 points (R^2 < 0.5 on both).
  => THE ONE-COEFFICIENT-SET DOCTRINE IS FALSIFIED. This is the HEADLINE.

The same regression is run against loading (psi), backsweep and splitter count as SECONDARY axes,
and reported whether or not it is significant.

With fewer than 4 machines actually run, NO shape verdict is declared -- the fit is reported with
its n and nothing is concluded.

---

## 5. The exact command lines that will produce each machine's number

Stated now, before the drivers exist. The driver name is part of the pre-registration.
**Revised by section 9 — LSCC is CANCELLED and Eckardt O is now the decisive machine.**

    uv run python my_scripts/hecc_stage.py                            # HECC -- the frozen baseline (exists)
    uv run python my_scripts/eckardt_stage.py --rotor O --rpm 14000   # DECISIVE. Run ALONE, FIRST.
    uv run python my_scripts/eckardt_stage.py --rotor O --rpm 18000   # same wheel, design speed
    uv run python my_scripts/eckardt_stage.py --rotor A --rpm 14000   # backsweep axis (SECONDARY provenance)
    uv run python my_scripts/lut_stage.py                             # LUT -- vaneless; TOTAL-TO-STATIC (§9.3)
    uv run python my_scripts/cc3_stage.py                             # CC3 -- SCALED band; can NEVER claim a PASS
    uv run pytest -q                                                  # 310 passed, 4 xfailed at the freeze

    # my_scripts/lscc_stage.py IS NOT WRITTEN AND WILL NOT BE. See section 9.1.

Each driver prints the signed PR/psi/eta error and M_w1s. No driver may read a machine-specific
coefficient: geometry is per-machine, coefficients are not.

---

## 6. Pre-conditions that can BLOCK a machine (and blocking is a valid outcome)

- **Eckardt:** the rpm/PR conflict (Kovář et al. 2021 Table 1: 14 000 rpm / PR 2.1; Eckardt's own
  dissertation TM-75232: 18 000 rpm / PR 2.68) MUST be resolved from the DISSERTATION before
  either rotor runs. Validating the wrong operating point is the same error class that refuted
  experiment E2. `data/eckardt/*.yaml` are self-labelled UNVERIFIED / SECONDARY-LITERATURE-ONLY
  and MUST NOT be used.
- The flowpath builder's MANDATORY SENSITIVITY GATE: perturb the reconstructed arcs. If station
  quantities move comparably to the decision threshold above, THE RECONSTRUCTION IS INADEQUATE and
  we SAY SO rather than report a number the geometry cannot support. This gate CAN FAIL, and
  failing it is a valid, reportable outcome.
- SRV2 runs ONLY if a validated shock path exists. Otherwise it confounds, and we say so instead of
  running it.
- A machine whose geometry cannot be traced to a published table is reported as NOT RUN, never
  estimated.

---

## 7. What is NOT permitted after this commit

- Changing any frozen coefficient (CI failure by construction).
- Per-machine retuning of anything that is not per-machine GEOMETRY.
- Widening a gate, or re-pinning a baseline, to make a case pass.
- Reporting a "pass" inside a SCALED uncertainty band.
- Quoting psi as evidence, in either direction (section 2).

Failures are REPORTED, never tuned away. A coefficient changed to rescue a case has HIDDEN
something, not fixed it.

---

## 8. The deliverable

Not "does the model match". A MAP of where the model is right, where it is wrong, by how much, and
in WHICH DIRECTION -- across loading, Mach, backsweep and splitter count, on ONE FROZEN
COEFFICIENT SET, with every input traceable to a published table. NASA's own design CFD missed
HECC's measured efficiency by 2.7 points; a meanline model claiming +-1% would be claiming to beat
NASA's CFD, which should provoke suspicion, not confidence.

---

## 9. WHAT THE SOURCES ACTUALLY SAY — four corrections, found BEFORE anything ran

The four machines were sourced by a read-only research pass **before any driver existed and before
any new machine's number was computed**. That ordering is deliberate: research produces notes, and a
note cannot see a result, so it cannot be bent toward one. **All four came back with a correction to
this project's own summary of the literature.** Every one of them would have corrupted a run.

*Verify against the source, not against our own summary — and the summary was ours* (`docs/paper/
00-INDEX.md` §6.5). This is the fifth, sixth, seventh and eighth time that rule has paid.

### 9.1 ⛔ LSCC PUBLISHES NO MEASURED PERFORMANCE. THE DECISIVE MACHINE IS CANCELLED.

`19-validation-matrix.md` lists LSCC as **RUN FIRST**, with `PR 1.17` and a stated uncertainty of
`PR ±0.042 %, ṁ ±0.3 % (95 % CI)`. **Those two numbers do not belong to each other.**

- **TM-103710 Table 1's `1.166` (stage) and `1.173` (rotor) are labelled "Estimated"** — they are
  *design predictions*, not measurements. So are the efficiencies (0.90 / 0.934).
- **Table 4's `±0.042 %` attaches to a nominal pressure ratio of `1.13`** — a round reference number
  that is not even the design PR. It is an *instrument* uncertainty for a quantity whose *measured
  value is never printed*.
- **TM-4481 and TM-106421 contain ZERO numbered tables.** Every measured result in all three reports
  is a figure.
- The one figure showing absolute flow angle (TM-4481 Fig. 11) plots **`β − β_min`, against an
  unstated datum**. It cannot be digitized into an absolute angle. So there is **no measured `Cu2`,
  hence no measured slip factor and no measured Euler work.**
- The rig **has a torque meter** ("for measuring overall work input") and a 15-element total-
  temperature grid at each plane. **No torque, work, or temperature value appears anywhere.**

**⇒ LSCC cannot validate an integral performance quantity at all, and it cannot validate slip
either. `my_scripts/lscc_stage.py` will not be written.** LSCC is a CFD-assessment flow-field
source — as its own title says ("for 3-D Viscous Code Assessment"). It is not a meanline case.

**This is reported, not worked around.** The temptation is real and is named here so it can be
refused: LSCC's *estimated* PR of 1.166 is sitting right there, and a model that "matched" it would
be agreeing with **NASA's 1991 design prediction**, not with a measurement. *Agreeing with someone
else's estimate is not validation either.*

What this costs: the low-Mach × no-splitter × stated-uncertainty cell, which was to arbitrate
**H_Mach against H_ours** while killing the compressibility and splitter confounds at once.
What replaces it: **Eckardt O** (§9.2) — also splitter-free, also low-Mach, and with the sharper
property that the loss set was *fitted* to it.
If a measured low-Mach slip factor becomes load-bearing, the next acquisitions are **NASA TM-105339**
(Hanson et al. 1992) and **Wood, Adam & Buggele (1983)**. Neither is held. Until one is, **no claim
in this experiment rests on LSCC.**

### 9.2 ✅ ECKARDT: THERE WAS NEVER A CONFLICT. BOTH SOURCES ARE RIGHT.

The pre-registered blocker (§6) said Kovář et al.'s 14 000 rpm / PR 2.1 contradicts the dissertation's
18 000 rpm / PR 2.68, and demanded the dissertation settle it. It did — and the answer is that the
two sources were never talking about the same thing:

- **TM-75232 is Eckardt's dissertation on ROTOR O ONLY** (radial, β₂b = 90°, 20 blades). It does not
  mention rotor A at all — the word "backsweep" does not occur in it.
- **Its Table 4.1 design point: 18 000 rpm, PR_t = 2.683, ṁ = 7.16 kg/s, U₂ = 377.0 m/s.** Verbatim:
  *"The compressor is designed for a rotation speed of 18,000 rpm and a mass flow of 7.16 kg/s."*
- **The 14 000 rpm / 5.31 kg/s point is a TEST point**, one of eleven speeds in the dissertation's own
  10 000–18 000 rpm traverse programme, and the one its illustrations standardize on. **Kovář et al. 2021
  digitized exactly that speedline** and say so: *"rotational speed of 14 000 min⁻¹ is chosen."*
- **Kovář et al. never print "PR ≈ 2.1" as text anywhere.** It exists only as a plotted curve (their Fig. 9).
  This project has been quoting a number read off nobody's table.

**⇒ The secondary literature mislabelled a test point as a design point, and we inherited it.** Both
operating points are real and both are now pre-registered, at two speeds of *one wheel with the
geometry held exactly fixed*:

| run | why it is here |
|---|---|
| **Eckardt O @ 14 000 rpm** | **THE DECISIVE RUN.** This is the *exact* point Kovář et al. **fitted this loss set to**. Zero backsweep, no splitters, low Mach. **If the model misses HERE, H_ours is confirmed and Mach and loading are both irrelevant** — the defect is ours. A miss here is unambiguous. |
| **Eckardt O @ 18 000 rpm** | The **same wheel** at its design speed. This is now the **cleanest H_Mach test available**: it moves Mach with *every geometric quantity identical* — no splitter confound, no backsweep confound, no rig change. LSCC could not have done this. |

⚠ **Rotor A has NO primary source in hand.** TM-75232 never mentions it; its geometry comes from
**Kovář et al. 2021 Table 1 only**. It is run for the backsweep axis (0° → 30°), and its provenance tier is
**SECONDARY**, tagged as such, and **no conclusion may rest on it alone**.
⚠ `data/eckardt/*.yaml` remain self-labelled UNVERIFIED / SECONDARY-ONLY and are **not used**; in
particular `rotor_O.yaml` labels the 14 000 rpm point `design_point`, which TM-75232 Table 4.1 says
it is not.
⚠ Eckardt's **velocity and flow-angle channel is his weak one** (±3.5 % on velocity, up to ±8° on
angle, up to ±13 % on relative velocity — TM-75232 Table 5.1). **Gate only on pressures and mass
flow** (p_t ±0.5–1.5 %, ṁ ±1 %, N ±0.03 %). Never on his velocities.

### 9.3 ⚠️ LUT's HEADLINE NUMBERS ARE TOTAL-TO-STATIC, NOT TOTAL-TO-TOTAL.

`19-validation-matrix.md` lists LUT as `PR 2.34, η 0.794` with `PR_tt ±0.70 %, η ±0.75 %`. The source
(ETC2023-109 Table 1) says those two values are **π_t1-s5** and **η_p,t1-s5** — **total-to-STATIC**,
stage inlet to stage outlet. The **±0.70 % / ±0.75 % bands quoted are the total-to-TOTAL ones**; the
total-to-static quantities actually reported carry **±0.07 % and ±0.62 %**.

**Comparing a model's PR_tt against a measured PR_ts is a free several-percent error, in the
direction that would flatter us** (a total-to-static ratio is *lower*). The driver must produce the
total-to-static ratio to the same stations, or compare against a PR_tt that is **found in the source,
not assumed**. Stated now, before the number exists.

Also: **the rig is tested in AIR.** The paper's hydrogen figures are a Mach-similarity CFD/FEM
recalculation on the same geometry, not a hydrogen test. There is no H₂ rig. ("LUT H₂ rig" in the
matrix is our label, not theirs.)

### 9.4 CC3: the backsweep disagreement is NOT within CC3's own sources.

Two **CC3-primary** sources agree on **50°**: Kulkarni Table 1, and McKain's own 1982 design report
("high back curvature (50°)"). The rival **~47°** comes from **Medic's HECC report**, qualified, read
off a comparison figure. **50° is used; the disagreement is recorded, not resolved.**
Neither held CC3 source contains an uncertainty analysis (searched: Kulkarni has one informal
mention, McKain none) — confirming `docs/paper/01-uncertainty.md`. CC3 therefore carries the
**SCALED-from-HECC band only**, and **rule 2 stands: a scaled band can never buy a PASS.**
Good news for traceability: **CR-204134 Tables II/III do tabulate hub and shroud coordinates**
(41 stations, main blade and splitter). CC3's flowpath is traceable to a published table.

---

## 10. The revised sequence

| # | run | what it arbitrates | provenance tier |
|---|---|---|---|
| **1** | **Eckardt O @ 14 000 rpm** | **H_ours, unambiguously** — the loss set was fitted to this exact point | PRIMARY (Kovář et al. Table 1 geometry, open + citable) |
| 2 | Eckardt O @ 18 000 rpm | **H_Mach**, with geometry held EXACTLY fixed | PRIMARY (TM-75232 Table 4.1) |
| 3 | Eckardt A @ 14 000 rpm | backsweep 0° → 30° | **SECONDARY — no primary held** |
| 4 | LUT | the impeller in isolation (vaneless). **Total-to-static** (§9.3) | PRIMARY |
| 5 | CC3 | loading at high Mach | PRIMARY geometry; **SCALED uncertainty — no PASS possible** |
| — | ~~LSCC~~ | **CANCELLED — no measured quantity exists** (§9.1) | — |
| — | SRV2 | only if a validated shock path exists; otherwise it confounds | — |

Run **1 alone and first**. Read the result and think before proceeding. The shape verdict in
section 4 needs ≥ 4 runs; with LSCC gone the set is {Eckardt O ×2, Eckardt A, LUT, CC3, HECC} = 6.

**⚠️ §10 IS SUPERSEDED BY §11. Read §11.**

---

## 11. ⚠️ A CORRECTION TO THIS PRE-REGISTRATION — MADE BEFORE ANY DATA, BY READING THE SOURCE

**Sections 9.2 and 10, written above, are WRONG, and they are wrong in EXACTLY THE WAY §9.1 WAS
WRITTEN TO PREVENT.** They name **TM-75232 Table 4.1's `18 000 rpm / PR_t 2.683`** as one of the two
decisive *measured* Eckardt-O targets. **It is not a measurement. It is a design prediction.**

> **TABLE 4.1 — "DESIGN DATA FOR THE CENTRIFUGAL COMPRESSOR STAGE IN QUESTION (z=20) ACCORDING TO
> [4.1]"** — and ref. [4.1] is *"Aerodynamic-thermodynamic **design** of the centrifugal compressor
> impeller … **Cost Study Report 314/69, Daimler-Benz A.-G., Stuttgart, 1969.**"*

Every number in Table 4.1 — PR 2.683, U₂ = 377.0 m/s, the whole velocity triangle, the 844 kW — is
the output of **a 1969 design code, eight years before the machine was measured.** Eckardt is
scrupulous about this: Table 6.1's caption says **"…FOR 5 NONSTEADY OPERATING POINTS MEASURED"**.
The author drew the distinction; we did not read it.

### THIS IS THE METHODOLOGY FINDING, AND IT IS THE SHARPEST ONE THIS PROJECT HAS

`docs/paper/00-INDEX.md` §6.5 already records: *"Verify against the source, not against our own
summary — and the summary was ours."* And `data/coefficients.md` §3.1b already records that the S4
mechanism *"was invented TWICE — once in a commit, and once in the review document written to catch
the first error."*

**It has now happened a third time, in the pre-registration written specifically to catch it, within
the same hour, about the very next machine.** We cancelled LSCC for quoting an *"Estimated"* PR as if
it were measured — and in the same document, one section later, we named a 1969 design-report PR as a
measured target for Eckardt. The document that diagnosed the disease carried the disease.

**A rule that is not mechanically enforced will be violated by the person who just wrote it.** That is
why the coefficient freeze is a *test* and not a paragraph.

### WHAT ECKARDT ACTUALLY MEASURES — the corrected, pre-registered targets

**TM-75232 Table 6.1 tabulates MEASURED, total-to-total, IMPELLER-ONLY pressure ratios at five
operating points.** Numbers, not curves. This is why Eckardt is worth the driver:

| n [rpm] | ṁ [kg/s] | **Π_t,30 (MEASURED)** | η_t,s (see caveat) |
|---|---|---|---|
| 10 000 | 3.81 | **1.529** | 0.944 |
| 14 000 | 6.07 | **2.218** | 0.962 |
| **14 000** | **5.31** | **2.219** | 0.954 |
| 14 000 | 4.53 | **2.209** | 0.936 |
| 18 000 | 7.40 | **3.449** | 0.949 |

Uncertainty: **pressures ±0.5–1.5 %** (TM-75232 Table 5.1). Gate on pressure. Never on his velocities
or angles (±3.5 %, up to ±8°).

**⛔ STATION DISCIPLINE — the highest-risk error available here, and it is the LUT error in a new
costume.** Eckardt's **station 3 is `R/R₂ = 1.017` — 3.4 mm past the blade trailing edge.** Kovář et al.'s
`D₃ = 676 mm` is **Eckardt's station 4**, not his station 3. So:

- **Π_t,30 is an IMPELLER-ONLY ratio.** The model must be evaluated at `r = 1.017·r₂ = 0.2034 m`,
  through a 3.4 mm vaneless gap and **nothing else**.
- Scoring our impeller PR against Kovář et al.'s *plotted stage* PR would be **wrong by the entire diffuser
  loss — which Eckardt states is ~2/3 of all stage losses.** Design Π_t,05 = 2.683 against measured
  Π_t,30 = 3.449 at 18 000 rpm is a **28 % stage-vs-impeller spread on one machine.**

**And this makes Eckardt BETTER than the machine it replaced, not worse.** A measured impeller-only
pressure ratio takes **the entire vaned-diffuser cascade model out of the comparison** — including
Carter's `m`, the four `Cf` knobs and the `Df ≈ 1.1` out-of-range loading loss that the freeze audit
just exposed (`data/coefficients.md` §3.5). What is left is the impeller, the slip model, and the
internal losses — **which is exactly where this project claims the missing 6–7 kJ/kg lives.**

### Two more corrections, same source pass

- **KOVÁŘ ET AL. PRINT NO MEASURED PERFORMANCE NUMBER AT ALL** — not for O, not for A, at any speed
  (checked exhaustively). Their points were obtained by reading *"intersections of pressure ratio lines
  at constant RPM with efficiency isocurves"* off Eckardt's plots. **Kovář et al. 2021 is itself a digitization.**
  Validating against Kovář et al. would be **a digitization of a digitization.** Kovář et al. 2021 is a source of
  **geometry and method only.** If a stage speedline is ever wanted, digitize **Eckardt's own Fig.
  4.9** — a held, primary source — and declare it as digitized.
- **η is measured-pressure + Euler-DERIVED temperature.** Eckardt computes `Tt3` from the Euler
  equation of moments (Eq. 5.8); he does not measure it. **Gating a loss model on Table 6.1's η is
  partly gating on an assumed work input.** Gate on Π_t,30. Report η, do not score it.

### ROTOR A IS DEMOTED — no measured target exists in any held source

TM-75232 is **rotor O only**: the words "backsweep", "rotor A", and any second impeller do not appear
in it. Rotor A's measured data live in Eckardt's ASME 1979/1980 paper — **paywalled, NOT HELD.** So
rotor A has **geometry (Kovář et al. Table 1) but no measurement.** It is therefore run, if at all, only as a
**relative O-vs-A backsweep comparison with NO measured target**, and **no conclusion may rest on it.**
The backsweep axis of the matrix is, for now, **not measurable.** Said plainly, before it is missed.

### The corrected sequence — the decisive run, and what it is scored against

| # | run | scored against | tier |
|---|---|---|---|
| **1** | **Eckardt O, 14 000 rpm, ṁ = 5.31 kg/s** | **measured Π_t,30 = 2.219 ± 0.5–1.5 %**, impeller-only, at `r = 1.017·r₂` | **PRIMARY, MEASURED, TABULATED** |
| 2 | Eckardt O, 14 000 rpm, ṁ = 6.07 and 4.53 | 2.218 / 2.209 — **a measured 3-point speedline**, so the SLOPE in ṁ is testable, not just a point | PRIMARY |
| 3 | Eckardt O, 10 000 rpm (3.81) and 18 000 rpm (7.40) | 1.529 / 3.449 — **a measured Mach lever on ONE wheel, geometry held exactly fixed** | PRIMARY |
| — | Eckardt O @ 18 000 rpm vs **PR 2.683** | ❌ **NOT A TARGET.** Design-code output. May be quoted only as "where the OEM's 1969 code landed." | DESIGN |
| — | Rotor A | ❌ **no measured target in any held source** | — |

**Five measured points, one machine, one frozen coefficient set, no digitization, and no diffuser
model in the way.** That is a better experiment than the one this document originally pre-registered.

**A derived bonus target, and it needs no figure at all:** inverting Table 6.1's Π_t,30 and η_t,s for
ΔT₀ and dividing by `U₂²/cp` gives **σ ≈ 0.90–0.91 at all three speeds** — a primary-source slip
factor for a 20-blade, zero-backsweep wheel. **H_Mach is a hypothesis about slip** (Harrison: every
slip model over-predicts σ on high-speed impellers). This is a direct, digitization-free test of it.

---

## 12. THE PREDICTION — computed BY HAND, BEFORE THE DRIVER EXISTS

Eckardt O has **radial blades (β₂b = 0°)**, so the slip model is not merely *a* factor in the work —
**it is the whole of it.** `Vt₂ = σ·U₂ + Cm₂·tan β₂b` collapses to **`Vt₂ = σ·U₂` exactly**; the
backsweep term is identically zero. The Euler work is `σ·U₂²` and nothing else. There is nowhere for a
slip error to hide, and no geometry knob that can absorb it.

Wiesner, at `Z = 20`, `β₂b = 0°`, is a **closed-form number requiring no code**:

    sigma_Wiesner = 1 - sqrt(cos 0) / 20^0.7 = 1 - 1/8.1418 = 0.87718

**The primary source says 0.90–0.91** (§11, derived from Table 6.1 at three independent speeds).
**Wiesner UNDER-predicts σ by 2.5 %.** The Euler channel is therefore *short of the measured work*,
and the shortfall **grows with speed**:

| n [rpm] | U₂ [m/s] | Euler ΔT₀ at σ_Wiesner | measured ΔT₀ | shortfall |
|---|---|---|---|---|
| 10 000 | 209.4 | 38.29 K | 39.36 K | **−2.74 %** |
| 14 000 | 293.2 | 75.04 K | 77.23 K | **−2.84 %** |
| 18 000 | 377.0 | 124.05 K | 128.84 K | **−3.72 %** |

### What is pre-registered, and how each outcome reads

1. **σ_model = 0.87718 exactly.** Not a prediction — an arithmetic fact, recorded so it cannot later be
   described as a fit. If the driver prints anything else, the driver is wrong, not the model.
2. **The Euler channel under-delivers work by ≈ 2.7–3.7 %, growing with speed.** ψ_model will land
   *low* unless the **parasitic** budget (disc friction + Oh recirculation) makes up 1.1–4.8 K.
   Parasitic *adds work and no pressure* (rule 6), so **this is a test of the parasitic budget in
   isolation** — the very term (Oh recirculation, 90 % of HECC's parasitic work) that this project has
   never been able to constrain.
3. **⚠️ THE DIRECTION IS OPPOSITE TO HECC, AND THAT IS THE WHOLE POINT.** On HECC the model delivers
   **too much** work (ψ +1.14 %) and **far too much** pressure (PR **+5.79 %**). On Eckardt O the slip
   model starts **2.5 % short**. **If the model comes out LOW on Eckardt's PR while it is HIGH on
   HECC's, the errors do not share a sign — and by §4 that is `H_doctrine`: THE ONE-COEFFICIENT-SET
   DOCTRINE IS FALSIFIED. It is the most consequential outcome available, and it is reported as the
   HEADLINE, never buried.**
4. **If instead Eckardt's PR comes out ≈ +5.8 % high, matching HECC** — then despite the slip deficit
   the error is a constant bias, `H_bias` survives, **and `H_Mach` is badly damaged**: Eckardt O at
   10 000 rpm is about as low-Mach as a real centrifugal gets.
5. **Independent corroboration either way.** Harrison, Lou & Key (2021) report that their **one
   splitter-free machine is the one where Wiesner *under*-predicts σ**. We have now derived exactly
   that, from primary data, on a *different* splitter-free machine, **before running anything.** Two
   independent routes to the same statement is the strongest evidence this project has produced about
   slip.

**Refutation is symmetric. Both branches are publishable. Neither is a failure.**
