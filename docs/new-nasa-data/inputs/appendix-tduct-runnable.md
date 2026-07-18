# P2 · INSTRUMENT — is tduct impeller-only runnable?

STATUS: IN PROGRESS. READ-ONLY probe. No repo/archive file modified.

## Established so far
- `diffusion.py:202-204` guard, verbatim:
      def solve(self, inlet: FlowState, mdot: float, fluid: Air) -> FlowState:
          if self.r3 <= inlet.r:
              raise ValueError(f"vaneless space must diffuse outward: r3={self.r3} <= r2={inlet.r}")
  Guard is on VanelessSpace ONLY, and fires only when r3 <= r2.
- P1 verdict 07 §5 confirms: slope measured -3.20% (12->30 mil, 100% Nc), model -1.77%,
  1.81x gain shortfall; TTR70 work sign WRONG. §5.1: sweep tests the SUM (internal+parasitic
  collinear in eps); "vaneless-only"; the two "12 mil" labels differ (vaned mean 10.5,
  tduct mean ~12.0).

## TODO
- [ ] Does impeller-only solve even instantiate VanelessSpace?
- [ ] What geometry does impeller-only need (flowpath extent LE->TE?)
- [ ] Is tduct inlet flowpath needed?
- [ ] What does the transition duct physically do (swirl/distortion/blockage/loss)?
- [ ] Verdict (a)/(b)/(c)

## D1 — the guard does NOT block impeller-only. CONFIRMED by code trace.
- `solver.py:287` `components: Sequence[object] = ()` — docstring: "Empty means the model
  stops at the impeller TE". A `components=()` Stage NEVER constructs a VanelessSpace, so
  `diffusion.py:204` is never reached.
- `hecc_stage.py:166` already ships `VanelessSpace(r3=9.1074 * IN, b3=0.559 * IN)` and it
  runs today: r3 = 9.1074 in > r2 = 8.4965 in ⇒ guard passes. The guard fires only for
  r3 <= r2. The census's "structurally cannot turn axial" is about a hypothetical solve out
  to r = 12.18 in / φ=0 — NOT about r3 = 9.108 in.
- `my_scripts/hecc_impeller_only.py` ALREADY EXISTS and rates impeller-only at
  `op.stage_states[0]` = vaneless exit = r/r2 = 1.0719 (asserted, line 75).

## D2 — flowpath extent needed: LE and TE cuts ONLY.
`self.path` is referenced at exactly two sites in solver.py:
  - `solver.py:313-315`  station_at_x(impeller.x_le) | inducer_eye()
  - `solver.py:370`      station_at_radius(impeller.r_te).with_blockage(...)
No other use. Nothing downstream of the TE, nothing upstream of the LE cut.
CSV extents (data/hecc/flowpath_{hub,shroud}.csv): hub 350 pts x∈[-0.127, 0.29716] m,
shroud 310 pts x∈[-0.127, 0.29716] m, r_max 0.3125 m — i.e. the file extends WELL past
r2 = 0.21581 m, but that downstream tail is never read by an impeller-only solve.

## D3 — PROBED, READ-ONLY. All three solves RUN. (probe1.py, probe2.py)
mdot=4.925013 kg/s, rpm=RPM, InletState(P01,T01), stage=hecc_stage.build(-36.0):
  (A) components=()                        -> RUNS. impeller PR=5.2031, psi=0.8129
  (B) components=[VanelessSpace(r3=9.1074*IN, b3=0.559*IN)] -> RUNS. PR@r3=5.1289, r3/r2=1.0719
  (C) components=[VanelessSpace(r3=8.0*IN)] -> ValueError "vaneless space must diffuse
      outward: r3=0.2032 <= r2=0.21581"
⇒ diffusion.py:204 fires ONLY for r3 <= r2 = 8.4965 in. At the TPR30 plane r3 = 9.108 in it
  PASSES. **The census's blocked claim is a STAGE/IMPELLER CONFLATION.**
TE cut probed: x_hub=0.13373, x_shroud=0.11819, r=0.21581 ⇒ b2 = 0.01554 m = 0.6118 in,
separated in x at constant r — CLAUDE.md rule 4 satisfied by station_at_radius.

## D4 — ⭐ THE RATING PLANE IS IN THE ARCHIVE, AND IT MATCHES THE MODEL EXACTLY.
`HECC Vaneless Configuration/Data - Transition Duct Inlet/HECCtduct_metaData.csv`:
  TPR30,CALC,...,Impeller total pressure ratio (measured from vaned diffuser LE)
  TPR70,CALC,...,Stage total pressure ratio (P07/P00)
  TTR70,CALC,...,Stage total temperature rise ratio ((T07-T00)/T00)
  TCEX1 / TCEXSET, mil, impeller TE tip clearance
PMV101..105 & PMV201..205: "Impeller exit modular vane total pressure", **R = 9.108 in**,
SPAN 10/30/50/70/90 %, Z = 5.218/5.122/5.026/4.930/4.834 in.
  ⇒ the TPR30 plane is a RADIAL cut: hub & shroud share r = 9.108 in and are separated in Z.
MV1TT / MV2TT: "Modular vane total temperature probe", **R = 9.108 in**.
Model plane: `hecc_impeller_only.py:16,75` asserts r = 9.1074 in, r/r2 = 1.0719. **MATCH.**

## D5 — WHAT THE TRANSITION DUCT IS. (Read-Me §7.3, p.18-19)
It is an **INLET variant of the VANELESS configuration**, not a diffuser variant.
TDFLAG (Read-Me Table 8): TD00 = baseline plastic inlet (BLP); TD01 = modified hub inlet (MH).
"All transition duct inlet configurations are manufactured from Stratasys's acrylonitrile
styrene acrylate (ASA)" — additively manufactured. Downstream is the VANELESS diffuser.
Read-Me §7.3.1: "The eccentricity of the impeller relative to the shroud ... was improved in
the transition duct testing. As such, the parameters TCEX1 and TCEXSET are identical."
  ⇒ CORROBORATES P1 §5.1: tduct-12mil is a ~true 12.0 mil gap; vaned-12mil is max (mean 10.5).
Read-Me §7.2.2: impeller-exit T0 rakes FAILED in the vaneless BLM campaign but "were
redesigned for the transition duct test, and that data was successfully acquired" —
**the tduct set is the ONLY one with a working impeller-exit T0.**

## D6 — ⭐ THE "MISSING TDUCT FLOWPATH" IS NOT NEEDED. QUANTIFIED. (probe3/probe4)
Archive HAS a vaneless flowpath, but only for the BLM inlet:
`HECC Vaneless Configuration/Coordinates/Vaneless Hub and Shroud - Baseline Metal Inlet (Hot)/
 HECCvanelessCoordinates_flowpathCoordinates_{hub,shroud}.txt`
`Coordinates/notes.txt` reads, in full: **"See vaned configuration for impeller coordinates."**
 ⇒ the ARCHIVE ITSELF states the impeller geometry is shared across configurations.

Our `data/hecc/flowpath_hub.csv` is 350 pts and matches the archive VANELESS hub:
  hub    ours n=350 vs vaneless n=350; max |dr| over LE..TE = **0.000092 in**
  shroud ours n=310 vs vaneless n=350; max |dr| over LE..TE = **0.000430 in**
⇒ The census's "shroud matches vaneless 1/350" is an EXACT-ROW-STRING count and is a
  RESAMPLING artefact (310 vs 350 pts), NOT a geometry difference. Over the only region an
  impeller-only solve reads, vaned and vaneless flowpaths agree to 4.3e-4 in. **REFUTED.**

b measured off each flowpath by `station_at_radius`:
  r = 8.4965 in (r2):  ours 0.61179 in | vaneless archive 0.61176 in  → identical
  r = 9.1080 in (TPR30): ours 0.56080 in | vaneless archive **0.48003 in**  → REAL, -14 %
    (the vaned config pinches to 0.559; the VANELESS channel is 0.480 at that radius)
  ⭐ INDEPENDENT CONFIRMATION: PMV101/PMV105 sit at 10 %/90 % span, Z = 5.218/4.834 in
    ⇒ ΔZ = 0.384 in over 80 % span ⇒ full span = **0.480 in**. Matches the archive vaneless
    flowpath b(r=9.108) = 0.48003 in to 5 dp. Instrumentation confirms geometry AND rule 4
    (b at a radial station is measured along x/Z).

SENSITIVITY of TPR30 (mdot=4.925013, 12 mil):
  swap ours -> archive vaneless flowpath, b3 held : **-0.0014 %**
  additionally swap b3 0.559 -> 0.480 (vaneless)  : **-0.0114 %**
⇒ Both are ~1e-4-level. The downstream vaneless/vaned difference is IRRELEVANT to TPR30.

## D7 — ⭐ WHAT THE DUCT PHYSICALLY DOES. Harrison, McNichols & Blaha (2023), archive
`Publications/Harrison et al. - 2023 - NASA Small Engine Components Compressor Test Facil.pdf`
(= Read-Me ref [3]). Its §6 is titled "EFFECT OF S-DUCT ON IMPELLER PERFORMANCE".

QUOTES (verbatim, p.6-10):
1. "The transition duct configuration features additively manufactured components such that
   various inlet flow paths can be swapped... At the time of writing, the baseline inlet and
   modified hub inlet have both been designed and tested. **Additional configurations
   featuring inlet guide vanes and rotating inlet rakes were planned prior to the Covid-19
   pandemic, but the scheduled testing was not completed** due to delays and budgetary
   constraints associated with that event."
   ⇒ **NO IGV WAS EVER TESTED. THE TESTED DUCT IMPOSES NO SWIRL.** Both tested configs are
     axisymmetric, swirl-free contractions. The model's uniform axial inflow is right IN KIND.
2. "The baseline inlet and modified hub inlet share the same shroud profile and **converge to
   the same hub and shroud radii at the impeller leading edge**"
   and "**the impeller leading edge geometry is unchanged by the inlet configuration.**"
   ⇒ the LE station — the ONLY upstream thing solver.py:313-315 reads — is config-invariant.
3. BLP is "**the additively manufactured plastic replication of the baseline inlet**", i.e.
   TD00 (TDFLAG=0, BLP) is a plastic replica of the BLM metal inlet whose flowpath the
   archive DOES ship. ⇒ **the "missing tduct flowpath" is the BLM flowpath, by construction.**
4. "The stage inlet total conditions and relative humidity are collected in the plenum
   upstream of the compressor at **Station 0**." ⇒ P00/T00 are PLENUM totals.
5. Vaneless diffuser "includes a 30% shroud side pinch that extends to near the impeller
   trailing edge, and the area is constant from the end of the pi[n]ch to the bend."
   ⇒ matches the measured b: 0.612 in at r2 → 0.480 in at r=9.108 (probe4).

## D8 — THE SWEEP FILE. `HECCtductData_TD00_allClearance.csv`
193 rows. **TDFLAG = 0 for ALL 193** (baseline plastic inlet ONLY — no MH in the sweep).
DFLAG = 1 for all 193 ("Steady-state speedline reading"). CFLAG = 0 for all 193
("Modular vane total pressure rakes are installed at impeller exit rating station").
TCEXSET clusters: ~11.72-12.32 / 17.54-18.34 / 23.75-24.30 / 29.74-30.27 mil (4 groups).
Columns present: P00, T00, MDOT, MDOTC, NC, NCRPM, TPR30, TPR70, TTR70, TCEX1, CLSDP, RH0.
⇒ The BC set the model needs (P0, T0, mdot, rpm) is measured PER ROW.

## D9 — ⭐⭐ THE SLOPE IS **NOT** FULLY BIAS-IMMUNE. A CLEARANCE-VARYING GEOMETRY CHANGE.
`Publications/Harrison et al. - 2024 - NASA HECC Geometry and Performance Review Part 3.pdf`
§2 (p.3-4), VERBATIM:

  "The tip clearance gap is manipulated and actively controlled with a precision stepper
   motor which **axially traverses the impeller** to change the axial tip clearance gap at the
   impeller trailing edge. **Axial translation of the impeller results in a variable forward
   facing step between the vaneless diffuser hub surface and the impeller hub at the trailing
   edge. As is typical of centrifugal compressor tip clearance studies, the presence of the
   step is noted but the impact of the step is not considered.**"

⇒ Opening the gap 12 → 30 mil translates the impeller 18 mil, which opens a forward-facing
  step of ~18 mil = **2.9 % of b2 (0.612 in)** at the hub, AT r ≈ r2 — i.e. INSIDE the very
  r2 → r3 = 9.108 in path the model must integrate. It **grows monotonically with clearance**,
  it is **collinear with ε by construction**, the model has **no step** (VanelessSpace tapers b
  linearly, `diffusion.py:211`), and **NASA declines to quantify it.**
  **A slope cancels a CONSTANT bias. This bias is a FUNCTION OF ε. It does not cancel.**

  "The inducer tip clearance was nearly constant with axial movement of the impeller, **varying
   from 0.35 % to 0.49 % of the inducer leading edge span of 2.65-in**."
⇒ inducer gap moves **9.3 → 13.0 mil** across the sweep. The model carries ONE scalar
  (`hecc_stage.py:56  tip_clearance=0.000305`), so it cannot represent a two-ended schedule.

## D10 — ⚠️ A DIRECT SOURCE TENSION WITH P1 §5's WORK CLAIM. FLAG FOR P3, NOT FOR ME.
Harrison 2024 Part 3 §3, verbatim: "In contrast to total pressure ratio, **the work input by
the impeller does not change significantly with variation of tip clearance. In fact, the total
temperature rise ratio is within the measurement uncertainty (which is less than 1%) for
comparable operating conditions at different tip gaps.**"
P1 §5 asserts d(TTR70) = -1.20 % +- 0.26 %, "work FALLS", "~9x its SD", "model has no
mechanism / wrong sign". **NASA's own reduction of the same campaign says the impeller TTR
change is inside uncertainty.** The two are different measurands (P1 uses TTR70 = STAGE,
station 7; NASA uses impeller TTR, station 3) — but this must be reconciled BEFORE the work
slope is used as a falsifier. Not adjudicated here.
ALSO: NASA matches operating points **by LOADING FACTOR**, not by mass flow —
Figure 3 caption: "WITH OPERATING POINTS MATCHED BY LOADING FACTOR INDICATED WITH FILLED
SYMBOLS." Any slope must adopt NASA's matching rule or state its own.

## D11 — THE SWEEP'S BCs DO NOT DRIFT WITH CLEARANCE. (probe5, structure only)
At 100 % Nc, n = 13 rows at EACH of 12/18/24/30 mil, mdotc spanning ~9.47..12.49 lbm/s —
heavily overlapping ⇒ a matched-flow slope is available. Across the four groups:
  CLSDP (lab-seal dP) 0.491..0.518 psid   RH0 34.8..43.4 %   P00 10.06..11.49 psia
No systematic drift with ε. Corroborates Harrison 2024 Part 3: "4.9 % tip gap data were
acquired only at 100 % corrected speed and only two clearance conditions were investigated at
75 % speed" — matches the probed grid exactly (30 mil: 100 % Nc only; 75 %: 12 & 18 only).

## D12 — THE STEP, BOUNDED. It does NOT kill the slope test. (probe6)
Model state at the impeller TE (mdot=4.925013, 12 mil): Vm=94.5, Vt=377.8, V=389.4 m/s,
rho=2.514, q=190 591 Pa, alpha2=76.0 deg, **Ma_m = 0.236**, P03 = 519 633 Pa.
  (Note in passing: alpha2=76 deg with Ma_m=0.236 — CLAUDE.md rule 5 illustrated exactly.)
Borda-Carnot sudden-expansion estimate for the unmodelled hub step, referenced to the 12 mil
datum, step = (clr - 12) mil, area ratio b2/(b2+step), b2 = 0.6118 in:
    18 mil: step 0.006 in (0.98 % of b2)  dP0 =  18.0 Pa  = 0.0035 % of P03
    24 mil: step 0.012 in (1.96 %)        dP0 =  70.5 Pa  = 0.0136 %
    30 mil: step 0.018 in (2.94 %)        dP0 = 155.7 Pa  = **0.0300 %**
⇒ Across the full 12->30 mil sweep the step contributes **~0.03 %** of P03, against a measured
  slope of -3.20 % and a model-vs-measured gain gap of 1.43 pts (P1 §5). **~100x below the
  signal.** PLAUSIBLE, not rigorous: Borda-Carnot models a sudden expansion; a forward-facing
  step can trip separation and exceed it. But even a 10x underestimate leaves 10x margin.
  ⇒ **The step is REAL and clearance-varying, but SECOND-ORDER. The slope test SURVIVES.**

---

# VERDICT: **(b) — RUNNABLE, with measured BCs and two stated assumptions.**

**`diffusion.py:204` does NOT block the impeller-only solve. It blocks nothing we need.**
It fires only for r3 <= r2 = 8.4965 in (probe1-C). The TPR30 plane is r = 9.108 in (archive
PMV101-105 metadata) ⇒ r3/r2 = 1.0719 ⇒ **passes** (probe1-B, runs today). The census's
"structurally cannot turn axial" is about the STAGE plane (station 7, r -> 12.18 in, phi -> 0),
which TPR30 never reaches. **STAGE/IMPELLER CONFLATION — the census's claim is REFUTED for
TPR30 and stands only for TPR70.**

**What it needs (all held):** the flowpath at the LE cut and the TE cut ONLY
(`solver.py:313-315`, `solver.py:370` — the only two `self.path` reads). Our flowpath matches
the archive VANELESS one over LE..TE to 4.3e-4 in (probe3). No upstream duct flowpath is
needed: the LE station is `inducer_eye()`, and Harrison 2023 states "the impeller leading edge
geometry is unchanged by the inlet configuration."

**The two stated assumptions:**
1. **Lossless inlet duct: P0(impeller LE) = P00 (plenum).** The model's InletState IS the
   plenum total; the S-duct's own P0 loss is not modelled. **Already baked into the existing
   vaned anchor — not new to tduct.** Bias-immune in a slope (see below).
2. **Uniform axial inflow, no swirl.** **CORRECT IN KIND**: the IGV inlet was designed but
   **never tested** (Covid; Harrison 2023 p.6). Both tested ducts (TD00 baseline plastic,
   TD01 modified hub) are axisymmetric swirl-free contractions. All 193 sweep rows are
   TDFLAG=0 = TD00 = "the additively manufactured plastic replication of the baseline inlet".

**Config change needed (1 line, not a code change):** `b3` at the TPR30 plane is **0.480 in**
in the VANELESS config, not the vaned 0.559 in pinch (probe4; independently confirmed by the
PMV 10 %/90 % span probes to 5 dp). Worth -0.0114 % — immaterial, but state it.

# IS THE SLOPE STILL BIAS-IMMUNE? **YES, to first order — ESTABLISHED, not asserted.**
TPR30_meas(eps) = PR_imp,true(eps) x (1 - omega_duct); model gives PR_imp,model(eps) x 1.
In the RELATIVE slope: d ln TPR30/d eps = d ln PR_imp/d eps + **d ln(1-omega)/d eps**.
The duct bias cancels **iff omega is independent of eps**. It is, and here is why — not asserted:
 1. **The duct hardware is IDENTICAL across all 193 rows** (TDFLAG=0 for every one, probe5).
    It was never rebuilt between clearance settings. omega = omega(mdotc, Nc, Re) — no eps term.
 2. **The duct is UPSTREAM of the LE; the clearance is at the TE.** No upstream influence path.
 3. **The BCs do not drift with eps** (probe5): CLSDP 0.491-0.518 psid, RH0 34.8-43.4 %,
    P00 10.06-11.49 psia — overlapping across all four groups, no systematic trend.
 4. **Matched-flow comparison is available**: n=13 rows at EACH of 12/18/24/30 mil at 100 % Nc,
    mdotc 9.47..12.49 lbm/s, heavily overlapping. At matched (mdotc, Nc), omega is the SAME
    ⇒ **cancels EXACTLY.**
**THE ONE THING THAT DOES VARY WITH eps: the forward-facing hub step (D9).** It is real, it is
unmodelled, NASA declines to quantify it — and it is bounded at **~0.03 % over 12->30 mil**
(D12), ~100x below the -3.20 % signal. **The slope test has a model side, and it stays
bias-immune to first order.**

## Caveats that belong to P3, flagged not adjudicated
- **D10: NASA's own Part 3 says the impeller TTR change is INSIDE the <1 % uncertainty**,
  which is in direct tension with P1 §5's "work FALLS, -1.20 % +- 0.26 %, ~9x its SD".
  Different measurands (station 3 vs station 7). **Reconcile before using the work slope.**
- NASA matches operating points **by loading factor**, not mass flow (Part 3, Fig 3 caption).
- P1 §5.1 stands: the sweep tests the SUM (internal+parasitic collinear in eps).
- The model carries ONE clearance scalar; the rig's inducer gap moves 9.3 -> 13.0 mil (D9).
