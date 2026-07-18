# HECC Data Archive — physics assessment of what it can and cannot decide

**Branch:** `feat/nasa-hecc`. **READ-ONLY session — nothing modified.**
**Archive:** `data/NASA-HECC-Data-Archive` (untracked, 226 files).
Every number below is either read from a file this session or computed this session. None is
from memory. Model numbers are re-solved live; where a doc's number is stale I say so.

---

## A. WHAT IS ALREADY DONE — E-R9 as pre-registered (38) and as run (39)

### A.1 As pre-registered — `docs/centrifugal/38-prereg-r9.md`

E-R9 was locked at HEAD `170767c` to test **H_blind**:

> *"H_blind — the impeller does not care what is downstream of it. The model asserts this
> ABSOLUTELY (bit-identical)."*

The prereg's §0 records the model's blindness as already measured (E-R8 C1):

> *"FULL stage (vaneless + vaned diffuser + EGV) impeller PR = 5.374055600800714 /
> IMPELLER ALONE (components = (), all deleted) impeller PR = 5.374055600800714 …
> `Stage.solve` takes `(mdot, rpm, inlet)`. **Mass flow is the independent variable. There is NO
> EXIT BOUNDARY CONDITION ANYWHERE.** So the model's predicted Δ(impeller PR, vaned vs vaneless)
> is EXACTLY ZERO, by construction."*

Five predictions were locked. Their status:

| # | prediction | declared status at lock |
|---|---|---|
| **P1** | vaneless vs vaned **impeller** PR differ by more than the combined band ⇒ H_blind false | **the only genuinely blind one** |
| **P2** | if P1 fires, the **vaneless** impeller PR is the **higher** | direction pre-committed |
| **P3** | model impeller-only error is **high by 3–6 %** | **"STATED COMPUTATION, NOT A TEST"** — explicitly not counted |
| **P4** | the stage confound is not load-bearing | consequence of P3 |
| **P5** | nothing adopted, no exit BC added | discipline clause |

§3 states the blocker verbatim:

> *"NASA **vaneless** impeller PR vs flow — ⚠️ **≈5.1 only (2 s.f.).** **BLOCKS P1 at full
> precision.**"*
> *"**IF THE VANELESS NUMBER CANNOT BE OBTAINED TO BETTER THAN 2 s.f., P1 IS REPORTED AS
> UNRESOLVABLE-ON-CURRENT-DATA.**"*

### A.2 As run — `docs/centrifugal/39-r9-result.md`

**P3 and P4 were computed. P1 and P2 were NOT scored.** §4, verbatim:

> *"**P1 IS NOT SCORED.** The genuinely blind prediction — *does NASA's own vaneless impeller PR
> differ from NASA's own vaned impeller PR at matched flow?* — **still needs the vaneless number
> to better than 2 s.f.**"*
> *"**H_blind is NOT yet tested.** That is exactly what P1 is for. **The model's exit-BC
> blindness remains an open question, not a refuted one.**"*

What 39 concluded: the model's impeller-only PR, rated at the diffuser LE (r/r₂ = 1.0719,
asserted in the script), is **positive at every measured flow** against Medic's
NASA/CR-2014-218114/REV1 **Table A.5(b)** — the measured half of the table, transcribed to
`data/hecc/impeller_vaned.csv`. Therefore *"HECC is falsified as an IMPELLER-ONLY measurand"*
and *"the stage confound is not load-bearing."*

39 also explicitly disclaims:

> *"⚠️ **NO UNCERTAINTY BAND EXISTS FOR THE IMPELLER-ONLY QUANTITY.** … **This is a SIGN result,
> not a k-σ result, until a band is sourced.**"*
> *"**THE PRESSURE MECHANISM IS STILL UNIDENTIFIED.** This result **relocates** the error … it
> does not explain it."*

### A.3 ⚠️ DOC 39's NUMBERS ARE STALE. THE LIVE ONES ARE SMALLER BY 4×.

39 reports **+4.40 %** at design and builds its headline pair on *"Eckardt(−4.51 %) vs
HECC-impeller(+4.40 %)"*. Both are pre-E-R11-adoption. Re-run this session:

```
$ uv run python my_scripts/hecc_impeller_only.py
  HECC IMPELLER-ONLY, at NASA's own design flow (10.86 lbm/s):
    model  = 5.1289
    NASA   = 5.0720   (MEASURED, Table A.5(b) -- not CFD)
    error  = +1.12 %
```

And `docs/paper/CURRENT-NUMBERS.md` §1 gives Eckardt at **−2.73 %**, not −4.51 %.
**So the live opposite-sign impeller pair is Eckardt −2.73 % vs HECC +1.12 % — a 3.85 pp
spread, not 39's 8.91 pp.** The prose doc is exactly the failure mode CLAUDE.md's
"NEVER TYPE A NUMBER" rule exists to catch; §2 of 39 should not be quoted as it stands.

### A.4 What the archive closes, and what it does not

| doc 37/38 gap | status now |
|---|---|
| *"the impeller-only vaneless PR (≈5.1) is currently only readable from a PLOT"* | ✅ **CLOSED.** `HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv` carries **TPR30** at 5 s.f. |
| *"The exact speedline is in the 403'd archive"* | ✅ **CLOSED.** Both builds have full multi-speed maps. |
| **P1 scoreable?** | ⚠️ **NOT YET — see B.4.** The two builds' 100 % lines do **not overlap in corrected speed.** |

**Verified inventory** (corrections to the brief in bold):

- Vaned map `HECCvanedData_12MilExitClearance.csv`: **147 rows, 475 cols**, speeds
  **NC ≈ 70/75/85/90/95/100/105** (*not* "69–103"), carrying TPR70, TPR30, ETA70, ETA30,
  TTR70, TTR30.
- Vaneless **BMI** `HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv`: **50 rows**,
  speeds 85/90/95/100. Carries TPR70, **TPR30**, ETA70, TTR70 — **but NOT ETA30 and NOT TTR30.**
- Vaneless **transition-duct** TD00/TD01: 64/66 rows; **allClearance: 193 rows**, 5 speeds,
  4 clearances. **Carries TTR30 and ETA30 — the only build that does.**
- **NO TORQUE CHANNEL — CONFIRMED.** A regex for `torq|torque|power|horsepower|shp|watt|ft-lb`
  over all three dictionaries (477 / 422 / 416 channels) returns **exactly one hit in each, and
  it is `NMECH` (shaft speed) matching on the letters "nm".** There is no torque or power
  channel anywhere.

---

## B. THE DECOMPOSITION — is it circular?

### B.1 ⛔ THE ALGEBRA IS FINE. THE TARGET IS NOT. **TPR30 disagrees with Medic by more than the whole residual, and the sign of the impeller error flips depending on which NASA source you believe.**

This is the single most important finding in this assessment.

`data/hecc/impeller_vaned.csv` (Medic CR Table A.5(b), the target doc 39 scores against) and the
archive's own vaned map are **the same measurand on the same rig at the same rating plane**:
impeller-only total pressure ratio at the vaned-diffuser LE, 100 % Nc, inlet-corrected flow.
Interpolating the archive's 100 % line onto Medic's tabulated flows (computed this session):

| ṁ [lbm/s] | Medic PR30 | Archive TPR30 | **Δ** | Medic η_imp | Archive ETA30 | Medic TTR | Archive 1+TTR70 |
|---|---|---|---|---|---|---|---|
| 10.330 | 5.230 | 5.3170 | **+1.66 %** | 88.10 | 89.283 | 1.682 | 1.6791 |
| 10.680 | 5.117 | 5.1827 | **+1.28 %** | 87.44 | 88.727 | 1.676 | 1.6685 |
| **10.860** *(design)* | **5.072** | **5.1505** | **+1.55 %** | 87.47 | 88.750 | 1.671 | 1.6660 |
| 11.240 | 5.023 | 5.1076 | **+1.69 %** | 87.48 | 88.657 | 1.666 | 1.6647 |
| 11.550 | 4.962 | 5.0657 | **+2.09 %** | 87.59 | 88.628 | 1.659 | 1.6606 |

**The disagreement is systematic (+1.3 % to +2.1 %, positive at all 20 flows), it is in the
PRESSURE channel only, and the TEMPERATURE channel agrees to ~0.2 %.** That is the signature of
a different P₀ definition or rake-averaging convention at station 3 — not scatter.

**The consequence is decisive:**

```
MODEL (live)                = 5.1289
  vs MEDIC   Table A.5(b)   = 5.0720   ->  error = +1.12 %
  vs ARCHIVE TPR30 @10.860  = 5.1505   ->  error = -0.42 %      <-- SIGN FLIPS
```

> ### 🛑 HECC's impeller-only residual is **+1.12 % or −0.42 %** depending on which NASA source
> ### is the target. **The archive does not sharpen doc 39's result — it destroys its sign.**
> Against the archive, HECC's impeller-only error has **the same sign as Eckardt's (−2.73 %)**,
> and the *"clean opposite-sign pair Eckardt(−) vs HECC-impeller(+)"* that 39 §2 offers as the
> paper's new load-bearing claim **does not exist.** The opposite-sign split would fall back onto
> the **stage** measurand (+2.05 %) and CC3 — *"the machine that can never pass"* — which is
> exactly the position 39 §2 congratulates itself on having escaped.

**NOT CLAIMED:** which source is right. I did not establish that. Candidate explanations, none
verified: (a) different P₀ averaging (area vs mass) at station 3; (b) Medic's table taken at a
different clearance or labyrinth-seal setting; (c) the archive's "100 %" line is really
**NC = 99.807–99.992**, which if anything makes the gap *worse* (correcting the archive up to
100 % raises TPR30 further above Medic). **This must be adjudicated before either number is
cited again.** It is a first-class blocker, not a footnote.

### B.2 The stage target has the same problem, and it is 4.6× its own stated band

The paper's falsification rests on **stage PR 4.6847 ± 0.0074 (±0.16 %, STATED)**
(`CURRENT-NUMBERS.md` §2). Computed this session from the archive's own vaned 100 % line:

```
ARCHIVE vaned TPR70 interpolated at 10.860 lbm/s, 100% Nc = 4.6503
paper's measured stage target (Braunscheidel 2014)        = 4.6847
disagreement                                              = -0.73 %  = 4.6x the +-0.16% band
ARCHIVE vaned ETA70 at 10.860                             = 0.8193   (users guide: 0.821)
```

Part of this is speed: the archive's line sits at NC ≈ 99.9, and a −0.1 % speed deficit is worth
roughly −0.4 % in PR at this loading, which closes most of the gap. **So this is probably not a
contradiction — but it means the ±0.16 % band cannot be applied to an archive row without a
speed normalisation, and the paper's 12.9× k-factor is only as good as the assumption that
Braunscheidel's point is at exactly 100.000 % Nc.** The efficiency agrees (0.8193 vs 0.821),
which supports "same point, small speed offset" over "different quantity".

### B.3 The propagation to R = 9.108 in **does** inject the diffusion model. Quantified.

The model already rates at R = 9.108 in, and it gets there **through `VanelessSpace`**
(`my_scripts/hecc_stage.py:166`, `VanelessSpace(r3=9.1074*IN, b3=0.559*IN)`). It is not a
free-vortex extrapolation; it is a solved component with an ODE and a friction coefficient.
Measured this session on the live model at design:

```
impeller exit (r2 = 0.21581 m) PR = 5.203023
vaneless exit (r3 = 0.23133 m) PR = 5.128897
P0 destroyed across the vaneless space = 1.425 % of impeller-exit P0
                                       = 0.69x the entire stage residual (2.05 pp)
```

And its coefficient is not sourced. `turbodesign/centrifugal/diffusion.py:185-198`:

> *"Cf = 0.005: a standard smooth-wall vaneless-diffuser skin-friction coefficient (Japikse …).
> **# UNVERIFIED against a primary tabulation**"*
> `Cf: float = FROZEN["diffuser.vaneless.cf"]  # see docstring; # UNVERIFIED`

> ### **ANSWER: PARTIALLY CIRCULAR — and the honest verdict is "contaminated", not "circular".**
>
> It is **not** circular in the sense doc 37 feared. The quantity injected is the **vaneless
> space**, not *"the very diffusion model we are trying to test"*: the vaned diffuser, the EGV
> and the D_f = 1.14 out-of-range cascade are all **downstream of station 3** and contribute
> **nothing** to the model's TPR30. Stripping them changes the impeller-only number by exactly
> zero (that is E-R8 C1's bit-identity, restated). **So the decomposition does isolate the
> impeller + vaneless space from the vaned diffusion system, and that isolation is real.**
>
> It **is** contaminated in a way doc 37 correctly flagged and E-R8 sized. The 1.425 % that the
> vaneless space destroys is **0.69× the residual being decomposed**, and it rides on an
> **UNVERIFIED** Cf. E-R8 measured a station shift at **3.60 pp on CC3**; this one is smaller
> but the same class. **An "impeller-only" verdict at ±0.4 % precision cannot be drawn from a
> propagation carrying a 1.4 % unverified term.** Since the live residual against Medic is
> **+1.12 %** and against the archive **−0.42 %**, **both are inside the vaneless space's own
> contribution.** The decomposition is therefore **not resolvable at the precision the claim
> needs**, independently of the source disagreement in B.1.
>
> **Two independent reasons the impeller/diffuser split does not survive: the target is
> source-ambiguous by 1.55 %, and the propagation injects 1.425 % of unverified friction. The
> residual is 2.05 %. Neither is small compared to what is being measured.**

### B.4 ⭐ NO TORQUE CHANNEL — but the brief's inference is **too strong**, and the correction matters

Confirmed: no torque, no power, no shaft-power channel exists (A.4). **But total temperature is
a work measurement.** For an adiabatic control volume, `cp·ΔT₀ = Δh_Euler + Δh_parasitic` —
*all* work crossing the shaft into the fluid, parasitic included. A torque channel would add
mechanical losses (bearings, windage outside the flowpath); it would **not** add the internal /
parasitic split.

So what T₀ constrains, precisely:

| quantity | constrained by | separable? |
|---|---|---|
| **total work** `Δh_Euler + Δh_par` | ΔT₀ at the rating plane | ✅ yes (if adiabatic) |
| **internal loss** `Δh_int` | ΔT₀ **and** ΔP₀ together (i.e. η) | ✅ yes |
| **`Δh_par` vs `Δh_Euler`** (parasitic vs slip) | — | ❌ **NO. Not by any channel in this archive.** |

> **CONSEQUENCE, stated per CLAUDE.md rule 6:** TPR30 + TTR30 determine the **total work** and
> the **internal loss**. They **cannot** separate parasitic work from a slip error, because both
> enter ΔT₀ additively and neither has an independent channel. **This is exactly R12's finding
> re-derived from a different direction** (`46-r12-result.md` §4: *"THE SLIP CHANNEL AND THE
> PARASITIC CHANNEL ARE NOT SEPARABLE ON ECKARDT"*). **The archive does not lift R12's blocker.**
> The fourth machine (`46-…` §9 item 4) is still required.

**And the vaned build is worse off than the vaneless one:**

```
VANED  (147 rows): max |TTR30 - TTR70| = 0.000e+00   ==> BIT-IDENTICAL
TDUCT  (193 rows): max |TTR30 - TTR70| = 1.372e-02   ==> genuinely different
```

> ### 🛑 **In the vaned build, TTR30 is not a measurement. It is TTR70, copied.**
> There is **no impeller-exit total-temperature instrumentation in the vaned build.** ETA30 is
> therefore `TPR30` combined with the **stage** ΔT₀ — it carries **zero information beyond TPR30
> and TTR70.** Anyone treating the vaned ETA30 as an independent impeller-only efficiency
> measurement is reading a derived column. *(This is the same defect class 39 §3 names: "we read
> one column of a table and never looked at its neighbour" — here the neighbour is a copy.)*
>
> The **transition-duct vaneless** build is the only one with a real impeller-exit T₀ (the
> `MV1TT`/`MV2TT` rakes at the rating station, and the `Impeller Exit Surveys/Total Temperature`
> directory, 26 files).

### B.5 ⭐⭐ THE ARCHIVE MEASURES A STATION EFFECT THAT ACCOUNTS FOR ~78 % OF THE PAPER'S WORK RESIDUAL

Because the tduct build measures T₀ at **both** station 3 and station 7, the T₀ change between
them is directly readable. Computed this session, 100 % Nc:

```
TD00-12mil   : n=12  (TTR30-TTR70)/TTR30 = 0.771 .. 1.636 %,  mean 1.126 %   TTR30 > TTR70 in 12/12
TD01-12mil   : n=14                        0.445 .. 1.570 %,  mean 1.031 %   TTR30 > TTR70 in 14/14
TD00-CLSDP0  : n=13                        0.652 .. 1.651 %,  mean 1.095 %   TTR30 > TTR70 in 13/13
```

**Total temperature FALLS from station 3 to station 7 in 39 of 39 rows, across three
independent datasets.** The stage is **not adiabatic** — this is the heat transfer the users
guide already flags in words (*"which implies a notable effect from HEAT TRANSFER"*, doc 37 §2),
now with a number: **≈1.1 % of the impeller work is lost to the walls downstream of the
impeller.**

The paper's work anchor is a **station-7** quantity compared against a **station-2** model
prediction (`CURRENT-NUMBERS.md` §2: measured ψ = 0.807313 from ΔT₀ = 193.3 K, station 0→7;
model ψ = 0.8191204325778865, computed at the impeller exit):

```
paper's measured psi (STAGE dT0, station 0->7)          = 0.807313
same, scaled by the measured 3->7 heat loss (1.126 %)   = 0.816508
model's psi (computed at the IMPELLER EXIT)             = 0.819120
residual BEFORE station correction (what the paper says) = +1.463 %   -> 1.48x its band
residual AFTER  station correction                       = +0.320 %   -> INSIDE its band
```

> ### **The model's work residual — the one R12 §2.1 fought to establish at 1.48× its band, and
> ### which cost `45-…` §5.1 a retraction — is ~78 % accounted for by a measured, sign-consistent,
> ### 39/39 heat loss that the comparison does not correct for.**
>
> **This is a station-mismatch of exactly the class CLAUDE.md rule 2/3 and E-R8 exist to catch,
> and it is in the paper's own anchor.** R12 §2.1 was scrupulous about **real-gas vs constant-cp**
> and about **which ΔT₀ is the measurand** — and it was right on both — but it compared an
> impeller-exit model ψ against a station-7 measured ψ and called them like-for-like. **They are
> not the same station.**
>
> ⚠️ **NOT CLAIMED, and this matters:** the 1.1 % is measured on the **transition-duct vaneless**
> build. The **vaned** build's station 3→7 path is *different hardware* (bend → EGV → station 3
> [NASA numbering] vs bend → station 7), so the vaned heat loss is **not** established to be
> 1.1 %; the vaned build **cannot** measure it at all (B.4). **The direction is certain** (a hot
> gas path loses heat; 39/39), **the magnitude on the vaned build is not.** This is a
> **PLAUSIBLE, high-value lead**, not a CONFIRMED correction — and it is testable: the
> `Impeller Exit Surveys/Total Temperature` files and the vaned build's `TM*`/`TMEX*` metal
> temperatures are both in the archive.
>
> **It does NOT rescue the PR falsification.** ψ is not evidence (`21-prereg.md` §2 rule 2), and
> heat loss *downstream of the impeller* cannot explain a **+2.05 % PR** error whose measured
> counterpart is at the same station. But it means: **`docs/paper/01-uncertainty.md` open item 1
> (R12 §9) is deeper than a real-gas conversion. The quantities are also station-mismatched.**

### B.6 ⭐ AGAINST THE ARCHIVE'S CLEANEST TARGET, THE IMPELLER IS RIGHT TO −0.10 %

The **transition-duct vaneless** dataset is the best-conditioned target in the archive:
**NC = 99.988–100.166** (essentially exactly 100 %, unlike every other file), **uniform
clearance** (TCEX1 ≡ TCEXSET — see D.1), and it carries **both** TPR30 and a genuinely measured
TTR30. Model re-solved this session at the matching flow:

```
MODEL    TPR30 @ 11.0 lbm/s, 21789 rpm, eps = 12 mil  = 5.1146
MEASURED TPR30 @ 11.0 lbm/s, 100% Nc,   12 mil        = 5.1196   (tduct TD00 allClearance)
error                                                  = -0.10 %
```

Collecting all four impeller-only targets now available for the same model number:

| target | source | model error |
|---|---|---|
| Medic CR Table A.5(b) | `data/hecc/impeller_vaned.csv` | **+1.12 %** |
| Archive, **vaned** map | `HECCvanedData_12MilExitClearance.csv` | **−0.42 %** |
| Archive, **vaneless BMI** | `HECCvaneless…_12MilExitClearance.csv` | ≈ **+0.5 %** *(raw; NC = 99.63, see C.2)* |
| Archive, **vaneless tduct**, exactly 100 % Nc, uniform clearance | `HECCtductData_TD00_allClearance.csv` | **−0.10 %** |

> ### 🛑 **THE IMPELLER IS NOT WHERE THE +2.05 % LIVES.** Against three of four targets — and
> ### against the *cleanest* one to −0.10 % — the model's impeller-exit pressure is right.
>
> **This inverts `39-r9-result.md` §2**, which claims *"STRIP THE ENTIRE DIFFUSION SYSTEM … AND
> HECC'S POSITIVE SIGN SURVIVES, AT +4.40 %"* and therefore *"the D_f = 1.14 out-of-range
> diffuser cannot be carrying the error, because the error is there WITHOUT the diffuser."*
> **On the live model and the archive's own data, the error is largely NOT there without the
> diffuser.** Doc 39's inference rested on (a) a pre-adoption model number that has since moved
> from +4.40 % to +1.12 %, and (b) the one target of four that disagrees with the other three.
> **The retired "D_f = 1.14 outside every fitted range" argument (39 §5 item 4) should be taken
> off the retirement list and put back on the critical path.**
>
> ⚠️ **CAVEAT, and it is real:** the tduct build has a **different inlet** (transition duct) from
> the vaned build the model is configured for, so inducer incidence and inlet P₀ loss differ.
> The −0.10 % is **not** a like-for-like validation. It is, however, strong evidence that the
> impeller-exit pressure error is **at most ~1 %**, i.e. **at most half the stage residual**.

---

## C. THE DIFFERENTIAL TEST — same impeller, two diffusers

### C.1 ✅ THE ARCHIVE REPRODUCES THE PUBLISHED VANELESS DESIGN POINT EXACTLY

Doc 37 §2 quotes the users guide: *"Peak efficiency for the vaneless diffuser stage was MEASURED
at an inlet mass flow rate of 11 lbm/s and total pressure ratio 4.55 … isentropic efficiency …
83.8 percent with the baseline metal inlet."* The archive row (read this session):

```
BMI, NC = 99.588:   MDOTC = 11.0522   TPR70 = 4.5445   ETA70 = 0.8381   TPR30 = 5.0912
```

**11.05 / 4.5445 / 83.81 % against the published 11 / 4.55 / 83.8 %.** The archive **is** the
source of the published number. That is a strong provenance check, and it means
**`TPR30 = 5.0912` is P1's missing number, at 5 s.f. — doc 38 §3's blocker is CLOSED.**

### C.2 ⛔ BUT P1 IS **STILL NOT SCOREABLE**, FOR A REASON DOC 38 DID NOT ANTICIPATE: **THE TWO BUILDS' 100 % SPEEDLINES DO NOT OVERLAP IN SPEED.**

```
VANED    100% line:  NC = 99.807 .. 99.992   (n=29)
VANELESS 100% line:  NC = 99.588 .. 99.671   (n=14)
OVERLAP: NONE.        mean gap = +0.2633 percentage points (vaned is FASTER)
```

Doc 38's P1 says *"at matched inlet corrected flow (11.0 lbm/s)"* — but it silently assumed the
speeds match. **They do not, and they cannot be matched by selection: there is no NC at which
both builds have data.** Raw comparison at matched flow (computed this session):

| ṁ [lbm/s] | vaned TPR30 | vaneless TPR30 | Δ |
|---|---|---|---|
| 10.80 | 5.1709 | 5.1445 | **−0.51 %** |
| 11.00 | 5.1406 | 5.1022 | **−0.75 %** |
| **11.05** | **5.1390** | **5.0917** | **−0.92 %** |
| 11.20 | 5.1094 | 5.0569 | **−1.03 %** |

**The speed correction is the same size as the signal.** Estimating `dln(TPR30)/dln(NC)` from
the vaned map's own 95 % vs 100 % lines at overlapping flows (computed this session):

```
exponent dln(TPR30)/dln(NC) = 3.06 .. 3.18, mean 3.10
NC gap 0.2633 pts  ->  speed correction to the vaneless TPR30 = +0.82 %
raw delta at 11.05 lbm/s                                       = -0.92 %
speed-corrected delta                                          = -0.10 %
correction / raw signal                                        = 0.89x
```

> ### **THE VERDICT ON P1 FLIPS ON THE SPEED CORRECTION, AND NOTHING ELSE.**
> P1's falsifier is *"differ by MORE than the combined measurement uncertainty"* (±0.55 % stated
> on each PR ⇒ ±0.78 % RSS). **Raw: −0.92 % ⇒ P1 FIRES ⇒ H_blind false.** **Speed-corrected:
> −0.10 % ⇒ P1 does NOT fire ⇒ H_blind true, the model's blindness vindicated, E-R8's lead
> dead.** The entire result is carried by an exponent I estimated from a different speed step on
> a different build. **P1 must be reported as UNRESOLVABLE-ON-CURRENT-DATA — which is exactly
> what doc 38 §3 pre-committed to doing** (*"IF THE VANELESS NUMBER CANNOT BE OBTAINED … P1 IS
> REPORTED AS UNRESOLVABLE-ON-CURRENT-DATA"*). The reason has changed — it is no longer
> precision, it is a **speed confound** — but the pre-registered outcome is unchanged and it
> should be honoured.
>
> **P2 is a MISS on the raw data.** Doc 38 predicted *"the VANELESS impeller PR is the HIGHER of
> the two"* and pre-committed: *"If it comes out the other way, my reasoning is wrong and it is
> recorded as a miss."* **The vaneless TPR30 is LOWER at every matched flow from 10.5 to 11.4
> lbm/s.** Speed-corrected it is ~zero. **Either way, P2's predicted direction is not supported,
> and the prereg says to record that against us.**

### C.3 Is the STAGE-level differential test sound? **NO — and the archive makes it worse, not better.**

Doc 37 §6 warns: *"The two 'stage' exits are DIFFERENT HARDWARE (vaned → bend → EGV → station 3;
vaneless → bend → station 7) and the two design flows differ (10.85 vs 11 lbm/s). This is NOT a
clean common-mode cancellation and must not be sold as one."* That warning stands, and the
archive adds **three more** breaks in the common mode:

1. **Different corrected speed** (C.2). Worth ~0.8 % in PR — larger than the whole vaned/vaneless
   stage delta the test is trying to resolve.
2. **Different inlet hardware.** BMI vs BLP vs transition-duct are three inlets, and the users
   guide already attributes a **1.2 efficiency-point** BLM/BLP spread to **heat transfer** — on
   the *same* diffuser. The inlet is not common-mode.
3. **Different clearance regime.** The vaned and BMI builds are **eccentric** (max 12 mil, probe
   9 mil); the tduct build is **uniform** (D.1). "Same impeller at the same clearance" is false
   between the vaned build and the tduct build.

**What the model would have to predict, and what it cannot:**

- **Δ(impeller PR, vaned vs vaneless) = 0**, by construction (doc 38 §0's bit-identity). This is
  the only prediction the model makes *for free*, and C.2 shows the data cannot score it.
- **The stage delta (4.6847 vs 4.55) is NOT predictable by the model today.** See E.2: the
  vaneless build's flowpath runs to **r ≈ 11.87 in (hub) / 12.18 in (shroud)** — `r/r₂ ≈ 1.40`,
  not 1.072 — and then turns axially into a bend. **The model has no component for that, and no
  bend/collector loss at all.** Predicting 4.55 is **new code**, not a configuration change.

> ### **CONCLUSION ON C: the differential test is NOT sound as doc 37 hoped.** The impeller-level
> differential (the part that is nearly free) is **swamped by a speed confound of the same
> magnitude**; the stage-level differential (the part with the big, well-banded signal) is
> **unmodellable without new components** and sits behind **three** non-common-mode hardware
> differences. **The prize doc 37 §6 called "nearly free" is neither free nor clean.**
>
> **What IS worth doing instead:** D. It is the only within-machine, common-mode-clean,
> falsifiable test the archive contains.

---

## D. THE VANELESS CLEARANCE SWEEP — **the one good experiment in the archive**

### D.1 First, a correction the paper needs: **"12 mil" does not mean 12 mil on the vaned build.**

Verified this session across all files:

```
TCEXSET - TCEX1:  VANED     = +3.000000 mil, EXACTLY, in all 147 rows
                  VLESS-BMI = +3.000000 mil, EXACTLY, in all  50 rows
                  TDUCT     =  0.000000 mil, EXACTLY, in all 193 rows
TCEX1 in the "12 mil" VANED file: 8.5045 .. 9.4890 mil
TCEX1 in the "12 mil" TDUCT file: 11.717 .. 12.321 mil
```

An offset constant to 6 decimal places over 197 rows is not a measurement — and the read-me says
why, verbatim (`HECC Data Read-Me.pdf` §6.2.1):

> *"**Due to the eccentricity of the impeller relative to the shroud, the tip clearance at the
> impeller trailing edge varies around the circumference of the exducer**, and the tip clearance
> value recorded in channel TCEX1 is 0.003 in. less than the maximum clearance around the
> circumference. … As an example, if the intended value for a reading is 0.012 in., the impeller
> would be translated axially until the value for TCEX1 was equal to 0.009 in. … the maximum
> clearance would be 0.012 in., and the value of 0.012 in. would be recorded in the channel
> TCEXSET."*

And §7.3.1:

> *"**The eccentricity of the impeller relative to the shroud discussed in Section 6.2.1 Tip
> Clearance was improved in the transition duct testing. As such, the parameters TCEX1 and
> TCEXSET are identical.**"*

> ### 🛑 **THE MODEL FEEDS THE MAXIMUM CLEARANCE OF AN ECCENTRIC IMPELLER INTO A LOSS MODEL
> ### THAT WANTS A UNIFORM ONE.**
> `my_scripts/hecc_stage.py:55`:
> ```
> tip_clearance=0.000305,  # 0.012 in. HECC's measured schedule is FLAT
> ```
> **The comment is wrong in the way that matters.** The *schedule* (clearance vs operating point)
> is flat — that much is true and the data confirms it. But the **circumferential distribution is
> not**: on the vaned build, 0.012 in is the **maximum** around an eccentric circumference whose
> probe reads **0.009 in**. `ImpellerClearanceJansen` and `ImpellerLeakageAungier` both integrate
> a **single scalar `eps`** around the whole exducer (`losses.py:927` `eps = state.tip_clearance`;
> `losses.py:1738` `mdot_cl = (rho1+rho2)*Z*state.tip_clearance*Lm*Ucl/2`). **Feeding the maximum
> where the model wants the mean over-states both losses.** Using the measured sensitivity below
> (−0.171 %/mil), a 3 mil datum error is worth **~0.5 % in PR30** — a quarter of the stage
> residual, from a comment that says "FLAT". **This is a genuine, checkable input defect on the
> paper's anchor machine, and it is SILENT: it runs and returns a plausible number.**
> *(NOT CLAIMED: that the mean is 9 mil. The read-me states the max is TCEX1 + 0.003; it does not
> state the mean or the eccentricity's shape. The right value is somewhere in [9, 12] and the
> reference Braunscheidel et al. [4] / Harrison et al. [7] would settle it.)*

### D.2 The sweep is on the **transition-duct** build, not BMI — and that is *good news*

The brief says "VANELESS ONLY". More precisely: **`HECCtductData_TD00_allClearance.csv`, 193
rows, 5 speeds (75/85/90/95/100), 4 clearances** (TCEXSET clustered at ~11.8–12.1, ~17.5–18.3,
~23.7–24.3, ~29.7–30.3 mil). This is the build with **uniform clearance** and **exactly 100 %
Nc** — the sweep is therefore **cleaner than the machine the paper actually models.**

### D.3 ⭐ CAN IT SEPARATE INTERNAL FROM PARASITIC? **YES — and the brief's premise is wrong.**

The brief asserts that with no torque channel the sweep cannot separate them. **That is not
right, and the reason is B.4: `cp·ΔT₀` IS the work measurement.** And uniquely among the
archive's builds, **the tduct build measures T₀ at the impeller exit rating plane** (TTR30, not
a copy of TTR70 — verified in B.4). Measured at 11.0 lbm/s, 100 % Nc (computed this session):

| eps [mil] | TPR30 | TTR30 (∝ **work**) | ETA70 |
|---|---|---|---|
| 12 | **5.1196** | 0.65668 | 0.8265 |
| 18 | 5.0724 | 0.65775 | 0.8239 |
| 24 | 5.0218 | 0.65643 | 0.8192 |
| 30 | **4.9620** | 0.65389 | 0.8142 |
| **12 → 30** | **−3.08 %** | **−0.42 %, non-monotonic** | −1.5 pt |

> ### **THE SIGNATURE IS UNAMBIGUOUS, AND IT IS RULE 6 READ STRAIGHT OFF THE DATA.**
> Pressure falls **monotonically by 3.08 %**; work is **flat to −0.42 % and does not even move
> monotonically**. Per CLAUDE.md rule 6, *internal* losses destroy P₀ and **do not change work**;
> *parasitic* losses **add work** and add no pressure. **If leakage (parasitic) were growing with
> clearance, TTR30 would RISE. It does not.** ⇒ **The measured clearance effect is
> DOMINANTLY INTERNAL, and the data BOUNDS the parasitic leakage work at the ≲0.4 % level over a
> 2.5× clearance change.**
>
> **So the sweep CAN do what rule 6 asks — but only on the tduct build, and only because TTR30
> is real there.** It could **not** be done on the vaned build, where TTR30 is a copy of TTR70.

**What it still cannot do:** separate `Δh_par` from `Δh_Euler` *in absolute terms* (B.4). It
bounds the parasitic's **derivative in clearance**, not its **level**. R12's blocker survives.

### D.4 ⭐⭐ IS d(PR)/d(clearance) A LEGITIMATE FALSIFIABLE PREDICTION? **YES — AND THE MODEL FAILS IT.**

Both consumers read one scalar: `losses.py:120` `tip_clearance: float  # Impeller.tip_clearance,
eps, m -- shroud blade-tip gap`, fed to `ImpellerClearanceJansen` (**internal**, `losses.py:877`)
and `ImpellerLeakageAungier` (**parasitic**, `losses.py:1630`). Sweeping it and re-solving
(computed this session, 11.0 lbm/s, 21789 rpm):

| eps [mil] | model TPR30 | model PR(r₂) | model work [J/kg] |
|---|---|---|---|
| 12 | 5.1146 | 5.1874 | 195880.1 |
| 18 | 5.0842 | 5.1561 | 195881.0 |
| 24 | 5.0541 | 5.1251 | 195890.4 |
| 30 | 5.0241 | 5.0942 | 195908.1 |

```
                      12 -> 30 mil
MODEL    TPR30  : 5.1146 -> 5.0241   = -1.77 %
MEASURED TPR30  : 5.1196 -> 4.9620   = -3.08 %
MODEL    work   : 195880 -> 195908   = +0.01 %
MEASURED work   : 0.65668 -> 0.65389 = -0.42 %
```

> ### 🛑 **THE MODEL UNDER-PREDICTS THE MEASURED CLEARANCE SENSITIVITY BY A FACTOR OF 1.74.**
> **−1.77 % against a measured −3.08 %, over a 2.5× clearance change, on ONE machine, at ONE
> speed, with everything else held fixed.** The **level** at 12 mil agrees to **−0.10 %**; the
> **slope** is wrong by **1.31 pp**. This is precisely CLAUDE.md's *"when a model is insensitive
> to a first-order physical input, that is a bug signature, not a tuning problem"* — the same
> signature as the backsweep tell (*"PR moved 0.001 across a 3° backsweep change"*), one order
> less severe.
>
> **And the model reproduces the work insensitivity correctly** (+0.01 % vs a measured −0.42 %,
> both flat) — so the miss is **entirely in the internal channel**, i.e. in
> `ImpellerClearanceJansen`, and **not** in `ImpellerLeakageAungier`. **The sweep localises the
> defect to a single named term.** That is far more than any experiment in the register has
> managed for the pressure channel.
>
> ### **THIS IS THE EXPERIMENT TO RUN. It is:**
> - **within-machine** (no cross-machine confound — the thing `46-r12-result.md` §7.2 item 4 says
>   needs *"a FOURTH machine we do not hold"*);
> - **common-mode-clean** (one build, one inlet, one speed, one diffuser, uniform clearance);
> - **band-free in the channel that matters** — it scores a **SLOPE**, so the ±0.55 % PR band and
>   any constant bias **cancel**; the residual scatter is what limits it;
> - **falsifiable now**, against **193 rows** and **5 speeds** (so the slope's own speed
>   dependence is a second, independent check);
> - **rule-6 respecting** — TTR30 scores the parasitic channel separately from TPR30's internal
>   channel, **which no experiment in the register has been able to do.**
>
> ⚠️ **PRE-REGISTER IT BEFORE COMPUTING ANYTHING FURTHER.** I have already computed the answer
> above, so **the slope test is now a STATED COMPUTATION, not a blind prediction** — exactly the
> status doc 38 §0 assigned P3, and for the same reason. **Say so in the prereg. Do not present
> −1.77 % vs −3.08 % as a prediction that was made in advance. It was not.** The genuinely blind
> predictions still available: the slope's **speed dependence** across 75/85/90/95/100 % Nc, and
> the slope's **flow dependence** along each speedline. Those I have not computed.

---

## E. CAN WE RUN A VANELESS CASE? — **the impeller-only rating, YES, today. The vaneless STAGE, NO.**

### E.1 A vaneless configuration is already shipped, already used, and already in the call path

`turbodesign/centrifugal/diffusion.py:162` defines `VanelessSpace`, and **two of the three
validation machines already run as impeller + vaneless space and nothing else**:

```
my_scripts/eckardt_stage.py:268    components=[VanelessSpace(r3=R3, b3=B2)],  # parallel walls
my_scripts/cc3_stage.py:379        components=[VanelessSpace(r3=R3, b3=B3)],
my_scripts/hecc_stage.py:166       VanelessSpace(r3=9.1074 * IN, b3=0.559 * IN),   # then vaned diffuser, then EGV
```

**A HECC-vaneless impeller-only case is a one-line configuration change**
(`components=[VanelessSpace(r3=9.1074*IN, b3=0.559*IN)]`) — and by doc 38 §0's bit-identity it
returns **exactly** what `hecc_impeller_only.py` already returns. **It is not new code, and it is
not new information.** That is the point: the model is configuration-blind, so "running the
vaneless case" at the rating plane is free *and vacuous*.

### E.2 What the vaneless **stage** needs, and what we have

Read this session from `HECC Vaneless Configuration/Coordinates/Vaneless Hub and Shroud -
Baseline Metal Inlet (Hot)/`:

```
hub    : 350 pts,  x = -5.000 .. 11.699 in,  r = 1.4945 .. 11.8687 in   (max r at x = 7.944)
shroud : 350 pts,  x = -5.000 .. 11.699 in,  r = 4.2102 .. 12.1818 in   (max r at x = 7.450)
```

The vaneless diffuser runs to **r ≈ 11.87–12.18 in ⇒ r/r₂ ≈ 1.40**, then turns axially (r
constant while x runs on to 11.7 in — the 90° bend). So:

| need | status |
|---|---|
| log-spiral / free-vortex angular-momentum decay `d(rVt)/dr` | ✅ **HAVE** — `diffusion.py:233` |
| wall friction dissipation `dP0/dr` | ✅ **HAVE** — `diffusion.py:234`, and the E-R3/D2 factor-of-2 between the two lines is fixed and documented in place |
| the two lines descend from **the same wall shear** | ✅ **HAVE, and it is argued correctly.** `diffusion.py:227-232`: *"The RATIO of the two equations is rho*V^2/(r*Vt) and is INDEPENDENT of how Cf is defined, so no definition of Cf can make both lines right."* **That is a correct dimensional/physical argument.** |
| area `2πr·b·(1−blockage)` at any φ (rule 4) | ✅ **HAVE** — `diffusion.py:212, 239`. No axial/radial branch. |
| `T0 = const` through a stationary row (rule 3) | ✅ **HAVE** — `diffusion.py:216`, T0 carried unchanged |
| **no slip model in a stationary row** (rule 7) | ✅ **CLEAN.** `VanelessSpace` applies no slip and no deviation; `carters_deviation` (`diffusion.py:249`) is the vaned rule, correctly labelled *"⚠️ THIS -- NOT A SLIP MODEL -- IS THE DEVIATION RULE FOR A STATIONARY CASCADE"*. **No rule-7 violation anywhere in the diffusion path.** |
| **`Cf` sourced** | ❌ **`# UNVERIFIED`** — `diffusion.py:187-198`. Worth 1.425 % of P₀ over r/r₂ = 1.072 (B.3); over r/r₂ = 1.40 it would be **several times larger and would dominate the answer.** |
| **`b(r)` over the real vaneless flowpath** | ⚠️ `VanelessSpace` only supports a **linear taper** b₂→b₃ (`diffusion.py:211`). The real path is shaped and is in the archive (350 pts). **Needs work.** |
| **bend / collector to station 7** | ❌ **DOES NOT EXIST.** No component, no loss model. |

> ### **VERDICT ON E:** the vaneless *impeller-only* rating needs **no new code and yields no new
> information**. The vaneless *stage* (the 4.55 that makes C's differential interesting) needs
> **an extended, real-`b(r)` vaneless space run to r/r₂ ≈ 1.40 on an UNVERIFIED `Cf` that would
> then dominate the result, plus a bend model that does not exist.** Building it to score a
> differential whose common mode is already broken three ways (C.3) would be **fitting a new
> unverified coefficient to explain a residual** — the thing `data/coefficients.md` and the
> "Failures are reported, never tuned away" rule exist to prevent.

---

## RECOMMENDATION

**Do D. Do not do C. Adjudicate B.1 first — it may already have moved the paper's result.**

| priority | item | why |
|---|---|---|
| **1** | **Adjudicate Medic A.5(b) vs the archive vaned TPR30** (+1.55 % at design, systematic, pressure-channel-only). | It **flips the sign** of HECC's impeller-only error (+1.12 % → −0.42 %) and therefore decides whether `39-r9-result.md` §2's headline pair exists at all. **Nothing else should be cited until this is settled.** |
| **2** | **Fix `39-r9-result.md`'s stale numbers** (+4.40 %/−4.51 % → +1.12 %/−2.73 %) or mark it superseded. | It is the doc the paper's new claim rests on, and it is 4× off. |
| **3** | **Pre-register and run the clearance-slope test** (D.4), scoring the **speed** and **flow** dependence of the slope (blind), with the level and the 12→30 slope declared as **stated computations**. | The only within-machine, common-mode-clean, rule-6-separating, falsifiable test in the archive — and the model already misses the slope by **1.74×**. |
| **4** | **Resolve the vaned build's eccentric clearance** (D.1). `hecc_stage.py:55`'s *"schedule is FLAT"* comment feeds a **maximum** where the model wants a **mean**; worth ~0.5 % in PR30. | A silent input defect on the anchor machine. |
| **5** | **Re-open `01-uncertainty.md` open item 1** with the station mismatch (B.5), not just the real-gas one. The measured ψ is a **station-7** quantity; the model's is **station-2**; the archive measures **1.1 %** of the work leaving as heat in between, **39/39 rows**. | Accounts for ~78 % of the work residual R12 §2.1 established at 1.48× its band. **PLAUSIBLE, not confirmed** — measured on the tduct build, not the vaned one. |
| **6** | **Report P1 as UNRESOLVABLE-ON-CURRENT-DATA** (speed confound, C.2) and **P2 as a MISS** (vaneless is LOWER, not higher). Doc 38 pre-committed to both outcomes. | Honour the pre-registration. |

**Nothing in this assessment was adopted, tuned, or written to `turbodesign/`. No file was
modified. Every model number was re-solved this session; every measured number was read from the
archive this session.**
