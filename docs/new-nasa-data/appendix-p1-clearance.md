# P1 · Task D — Clearance, Gate G3

Status: **COMPLETE.** READ-ONLY session. **No code, data, or archive file changed.**

## VERDICT — G3 IS CLOSED

1. **The 3.000 mil is DEFINED IN THE SOURCES.** Read-Me §6.2.1 (p.14), with a worked example:
   `TCEXSET := TCEX1 + 0.003 in`, by **arithmetic**. `TCEX1` = the single exducer capacitance probe
   (`CAT=AERO`, the instrument, sits at the circumferential **min**); `TCEXSET` = the **"intended
   value"** (`CAT=CALC`, a **calculated** channel) = the circumferential **MAX**. Exact because NASA
   *adds* it. Verified 197/197 rows = 3.000000; 377/377 tduct rows = 0.000000 (eccentricity fixed,
   §7.3.1). **Not cold-vs-hot, not a different station, not a probe reference.** **G3 → CLOSED.**
2. **A vaned "12 mil" line is NOT "really 9 mil".** max=12.0, min=9.0, **mean=10.5 mil**.
   **Nothing is offset. F4's feared bias does not exist** — but the convention (max) is wrong for
   the model.
3. **Mean vs max → the MEAN, committed on physics** (§2): Jansen is **exactly linear in ε**, so the
   circumferential mean *is* the integral, not an approximation. Feeding the max overstates
   clearance loss by **14.3 %**. Committed **knowing it worsens agreement**.
4. **Finding 3's measured slope CONFIRMED** (−3.20 % ± 0.13 %); **its localisation to Jansen
   REFUTED** (§4: collinear, no torque channel); **its "work is flat" REFUTED** (§5: measured stage
   work falls **−1.20 %**, and our model would move it the *wrong way*).

### Recommended follow-ups (NOT done — read-only)
- `hecc_stage.py:55`: the comment answers the **meridional** question and is silent on the
  **circumferential** one. Both axes must be stated. Value is a **max**; physics wants the **mean**.
- `docs/centrifugal/09-tip-clearance.md` §6: move the *circumferential* mean from
  "DERIVED (unsourced)" → "DERIVED (forced by Jansen's linearity)". Its *meridional* caution stands.
- `06-campaign-design.md` §5 G3 row → CLOSED; §3.5 Clearance panel must show **convention
  (max/mean) per build**, because vaned-12mil (mean 10.5) ≠ tduct-12mil (mean ~12.0).
- **New, unregistered:** no clearance→loading→`Vt2` path exists in the model. This is a structural
  gap, and it is what the sweep actually exposes. Candidate for P5 — **not** a coefficient fix.

---

## Plan
1. Read CLAUDE.md rule 6, 01-integrity-findings.md F4, 06-campaign-design.md §5 G3, docs/centrifugal/09-tip-clearance.md
2. Read-Me PDF: definitions of TCEX1 / TCEXSET / TCEX2
3. Verify +3.000 mil claim across datasets
4. §6.2.1 eccentricity: mean vs max; quantify
5. What model is fed today (file:line)
6. Internal vs parasitic wiring
7. Measured clearance slope d(TPR30)/d(clearance)

## Findings

### G3 — CLOSED. The Read-Me DEFINES this. Not a guess.

Source: `HECC Data Read-Me.pdf`, NASA/TM-20240003692/REV1, Rev date March 4 2025.

**§7.2.1 Tip Clearance (p.18), verbatim:**
> "Due to the eccentricity of the impeller relative to the shroud, the tip clearance at the
> impeller trailing edge varies around the circumference of the exducer in the same manner as
> in the vaned diffuser testing. ... The parameter `TCEXSET` contains the **intended value** of
> tip clearance at the impeller exit, which in the vaneless diffuser BLM data set is the
> **maximum tip clearance measured around the circumference according to the rub probes**."

**§7.2.2 (p.18), verbatim:**
> "the tip clearance setting is the **maximum** tip clearance around the circumference and is
> stored in channel `TCEXSET`."

**§7.3.1 (p.19→20), verbatim — THIS EXPLAINS THE 0.000 IN TDUCT:**
> "The eccentricity of the impeller relative to the shroud discussed in Section 6.2.1 Tip
> Clearance **was improved in the transition duct testing. As such, the parameters `TCEX1` and
> `TCEXSET` are identical.**"

**VERDICT (provisional pending §4.5/§6.2.1 read):** the +3.000 mil is **NOT** setpoint-vs-measured
error, **NOT** cold-vs-hot, **NOT** a different axial location. It is **the eccentricity itself** —
the circumferential max−min spread at the TE. `TCEXSET` = circumferential **MAX** (the setting);
`TCEX1` = a probe reading (apparently the MIN). Tduct offset = 0.000 because NASA **fixed the
eccentricity** for that build, collapsing max→min.

**Cross-check, independent source:** `docs/centrifugal/09-tip-clearance.md` §1a quotes
NASA/CR-2014-218114/REV1 (`_medic_raw.txt:4098-4103`): TE circumferential "min to max variation of
**0.003 in.**". 0.003 in = 3.000 mil. **The two sources agree exactly.** The 3.000 is physics
(eccentric build), reported to the mil because the setting was dialled in mils.

**Therefore finding 1's framing is WRONG:** a vaned "12 mil" line is **not** "really ~9 mil".
12 mil is the **max**, 9 mil is the **min**, and the circumferential **mean is 10.5 mil**.
Nothing is offset by 3; the abscissa is a max-convention label.

### §4.5 Tip Clearance (p.10) — the measurement chain, verbatim

> "The impeller tip clearance is measured with **capacitance probes at three locations** in the
> HECC: inlet, knee, and exducer (Figure 10). **At each meridional location, there is a single
> tip clearance probe**, and the runtime value of tip clearance is set based on the single tip
> clearance value at the exducer. However, **rub probes** are used to calibrate the tip clearance
> probes as well as **to evaluate the eccentricity** of the impeller clearance. Typical values of
> the eccentricity of the rub probes at 100 percent corrected speed are given in Figure 10.
> **The measured value of tip clearance at the exit (`TCEX1`) is set to compensate for the
> eccentricity. As such, refer to the channel `TCEXSET` for the "set" value of the tip clearance.**"

**So the chain is:**
- `TCEX1` = the reading of the **single capacitance probe at the exducer**, at **one circumferential
  position** (that probe's own clock position). It is a **measurement at a point**.
- `TCEXSET` = the **"set" / intended** value = the **circumferential MAXIMUM** per the rub probes.
- The +3.000 mil is the **eccentricity correction** applied between them — a **convention offset**,
  exactly as F4 suspected ("smells like a setpoint-vs-measurement convention, not physics"). **F4's
  instinct was right.** It is setpoint(max) vs single-probe measurement, and the gap equals the
  eccentricity.

**ANSWER TO "explain the 3.000":** it is exact because `TCEXSET` is a **dialled setting in whole
mils**, not a measurement. The rig operator sets the max gap to 12.000 mil; the probe then reads
9.000. The exactness is the signature of a **setting**, which is precisely why it is not physics
noise. NOT "cold-vs-hot", NOT "a different axial location" — same station (exducer), same thermal
state (running), different **circumferential convention**.

### ⭐ §6.2.1 Tip Clearance (p.14) — THE SOURCE STATES IT WITH A WORKED EXAMPLE. G3 CLOSED.

> "Due to the eccentricity of the impeller relative to the shroud, the tip clearance at the
> impeller trailing edge varies around the circumference of the exducer, and **the tip clearance
> value recorded in channel `TCEX1` is 0.003 in. less than the maximum clearance around the
> circumference.** During all vaned diffuser testing discussed in Section 6, **`TCEX1` was set such
> that the maximum clearance value around the circumference was equivalent to the intended value
> for clearance. The intended value for clearance is saved in the channel `TCEXSET`. `TCEXSET` is
> obtained by adding the difference between `TCEX1` and the maximum clearance around the
> circumference (in this section, 0.003 in.).**
>
> As an example, **if the intended value for a reading is 0.012 in., the impeller would be
> translated axially until the value for `TCEX1` was equal to 0.009 in. Because the difference
> between `TCEX1` and the maximum clearance value is 0.003 in., the maximum clearance would be
> 0.012 in., and the value of 0.012 in. would be recorded in the channel `TCEXSET`.** In practice,
> the recorded values in these channels are usually within **0.0005 in.** of the target value."

**This is dispositive.** The +3.000 mil is:
- **a fixed, known calibration constant** for the vaned campaign, defined by NASA as the difference
  between the single exducer capacitance probe (`TCEX1`) and the circumferential **maximum**;
- **exact** because `TCEXSET = TCEX1 + 0.003` is an **arithmetic definition**, not a measurement.
  NASA literally *adds* 3.000 mil. That is why it is exact to the mil in every row. **Mystery solved.**
- The rig is set by **translating the impeller axially** until `TCEX1` reads the target minus 3 mil.

**Is a vaned "12 mil" line really ~9 mil? NO — the question is malformed.** That line is a build
whose **max** gap is 12.000 mil, whose **probe/min** gap is 9.000 mil, and whose circumferential
**mean is ≈10.5 mil**. Neither 12 nor 9 is "the" clearance. **Nothing is offset; F4's worry that
"every clearance-sensitive comparison is offset" does not materialise** — but the *convention* must
be declared, because 12 is a **max**, and a meanline model does not want a max (see §2 below).

**Reported band on the setting: ±0.0005 in (±0.5 mil)** — NASA's own words, "usually within
0.0005 in. of the target value". This is the only tolerance the Read-Me states for clearance.

### VERIFIED MYSELF — the +3.000 mil, computed across every dataset (this session)

`TCEXSET − TCEX1`, all rows, all non-survey data files. **Units: MIL** (per channel dictionary;
Read-Me p.18 `MIL` = "thousandths of an inch"). 1 mil = 0.001 in.

| file | rows | min | max | mean | distinct |
|---|---|---|---|---|---|
| `HECCvanedData_12MilExitClearance.csv` | 147 | 3.000000 | 3.000000 | 3.000000 | **{3.0}** |
| `HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv` | 50 | 3.000000 | 3.000000 | 3.000000 | **{3.0}** |
| `HECCtductData_TD00_12MilExitClearance.csv` | 64 | 0.0 | 0.0 | 0.0 | **{0.0}** |
| `HECCtductData_TD00_12MilExitClearance_CLSDP0.csv` | 54 | 0.0 | 0.0 | 0.0 | **{0.0}** |
| `HECCtductData_TD00_allClearance.csv` | **193** | 0.0 | 0.0 | 0.0 | **{0.0}** |
| `HECCtductData_TD01_12MilExitClearance.csv` | 66 | 0.0 | 0.0 | 0.0 | **{0.0}** |

**F4's claim is CONFIRMED exactly** — 3.000000 to six decimals, zero scatter, 197/197 rows in the two
eccentric builds; 0.000000 in 377/377 tduct rows. This is arithmetic, not measurement.

### ⭐ THE CLINCHER — the channel dictionary says which is the instrument

| channel | UNITS | **CAT** | SCAT | DESCRIPTION (verbatim) |
|---|---|---|---|---|
| `TCIN1` | MIL | **AERO** | TC | "Impeller inducer tip clearance" |
| `TCKN1` | MIL | **AERO** | TC | "Impeller knee tip clearance" |
| `TCEX1` | MIL | **AERO** | TC | "Impeller trailing edge tip clearance" |
| `TCEXSET` | mil | **CALC** | — | "**Intended value** for tip clearance based on **desired conditions** at impeller trailing edge" |

Read-Me p.18: `CAT` = "category of the channel": **`AERO` = aerodynamic instrumentation**;
**`CALC` = calculated parameter**.

**`TCEX1` is the INSTRUMENT. `TCEXSET` is a CALCULATED channel — `TCEXSET := TCEX1 + 3.000 mil`.**
That is the complete and sufficient explanation of the exact 3.000, and the archive's own metadata
states it. The tduct build sets the constant to 0.000 because §7.3.1 says the eccentricity "was
improved... As such, the parameters `TCEX1` and `TCEXSET` are identical."

**`TCEXSET` is NOT a constant setpoint.** In the vaned file it ranges **11.5045–12.4890 mil** — it
tracks the live probe. So "the 12 mil line" is a *nominal label*; the realised max gap varies
±0.5 mil about 12, which is exactly NASA's stated "usually within 0.0005 in. of the target value"
(§6.2.1). **The rig has three single capacitance probes (inlet/knee/exducer), one per meridional
station — so no CSV channel contains a circumferential distribution at all.**

### §5.2 Design Point (p.11), verbatim
> "the design speed of the HECC impeller is 21,789 rpm with an **exit tip clearance of 0.012 in.**"
> "...the stage delivers a total pressure ratio of **4.68** at an isentropic efficiency of **82.1**
> percent."
(Note: 4.68 / 82.1 % here are stated as the **design point spec** — relevant to G4/F2, not this task.)

---

## 2. MEAN vs MAX — COMMITTED ANSWER, ON PHYSICS, STATED FIRST

### ⚠️ Disclosure on blindness
I was instructed to read `docs/centrifugal/09-tip-clearance.md` first, and that doc **already states
the mean makes agreement worse** (η gap +1.53 → +1.56 pts at 0.875×). **So I cannot claim a blind
commitment, and I will not pretend to.** What I can do — and do below — is argue the physics on
grounds wholly independent of the agreement direction, and commit to the answer *knowing it hurts
agreement*. That is the direction that matters: the bias to guard against is picking the convention
that flatters the model, and I am committing against that bias, explicitly.

### The committed answer: **the model wants the CIRCUMFERENTIAL MEAN. Not the max.**

### The reason — Jansen is EXACTLY LINEAR in ε, so the mean is not an approximation, it is the integral

`turbodesign/centrifugal/losses.py:916-937` (`ImpellerClearanceJansen.delta_h`):

```
inner = (4π/(b2·Z))·(r1s²−r1h²)/((r2−r1s)·(1+ρ2/ρ1))·|Cu2|·Cm1xi     # ← contains NO eps
dh    = jansen_coeff · (eps/b2) · |Cu2| · sqrt(inner)                 # ← eps appears ONCE, linearly
```

**`eps` appears exactly once, in the prefactor `eps/b2`. The radicand is ε-free. Δh_cl ∝ ε, exactly.**

That linearity is not an accident of the coded form — it is what the model *is*. Jansen's clearance
loss is a **leakage-jet mixing** model: leakage mass flow through the tip gap is
`ṁ_leak ∝ ρ · V_leak · (ε × leakage path length)`. The gap enters **only through the leakage
AREA**. The driving quantity — the blade-to-blade Δp that sets `V_leak` (the `sqrt` term, built from
`Cu2`, `Cm1`, the inducer annulus area `r1s²−r1h²` and the blade count `Z`) — is a **loading**
quantity and does not depend on ε.

**Hence, for a gap varying around the circumference:**

```
true loss = (1/2π)∮ Δh_cl(ε(θ)) dθ = Δh_cl( (1/2π)∮ ε(θ) dθ ) = Δh_cl( ε̄ )
```

**For a linear functional, the average of the function IS the function of the average.** The
circumferential mean is therefore the *exact* ε that reproduces the circumferentially-integrated
leakage. **This is a derivation, not a weighting choice — it introduces no free parameter.**

Feeding the **max** overstates the leakage area, and hence Δh_cl, by the ratio **ε_max/ε̄ =
12.000/10.500 = 1.1429 → a 14.3 % over-statement of the clearance loss** (units: mil/mil,
dimensionless).

### Why the mean here is `(max+min)/2` exactly — and is NOT an invented average

The eccentricity is a **rigid-body radial offset** of the impeller axis from the shroud axis
(Read-Me §4.5: "evaluate the eccentricity of the impeller clearance"; §6.2.1: the fix is to
"translate the impeller **axially**"). To first order a rigid offset `e` gives

```
ε(θ) = ε̄ + e·cos(θ)      ⇒   ε_max = ε̄ + e ,  ε_min = ε̄ − e ,  (1/2π)∮ε(θ)dθ = ε̄ = (ε_max+ε_min)/2
```

The `cos θ` integrates to zero. **So for an eccentric gap the arithmetic mean of max and min is the
exact circumferential mean** — not a convenience. With `TCEXSET` = max = 12.000 mil and `TCEX1` =
min = 9.000 mil:

**ε̄ = 10.500 mil = 0.0105 in = 2.667e-4 m.**

### Is `TCEX1` really the MIN? — two independent sources say yes
- Read-Me §6.2.1: "`TCEX1` is **0.003 in. less than the maximum** clearance around the circumference."
- Medic et al., NASA/CR-2014-218114/REV1 (`_medic_raw.txt:4098-4103`, via doc 09 §1a): TE
  circumferential "**min to max variation of 0.003 in.**"

max − TCEX1 = 0.003 in **and** max − min = 0.003 in ⇒ **`TCEX1` sits at (or at) the minimum.**
Two documents, two campaigns, same 3.000 mil. This is the one inference the sources jointly license.

### ⚠️ Correction to prior work — doc 09 conflates TWO different averages
`09-tip-clearance.md` §6 lists "any chord-, area-, or loading-weighted average" as **INVENTED**, and
calls its 0.0105 in a "plain 3-point arithmetic mean — *no source says an arithmetic mean is what
Jansen wants*". **That caution is correct for the MERIDIONAL average (LE/knee/TE) and WRONG for the
CIRCUMFERENTIAL one.** They are different questions:
- **Meridional** (which station: inlet/knee/exducer?) — **genuinely unsourced.** Doc 09 §2 stands.
  Not re-litigated here.
- **Circumferential** (at the TE, given eccentricity) — **derivable and derived above.** The mean is
  forced by Jansen's linearity plus a rigid-body offset. **No source is needed; it is arithmetic.**

Doc 09 arrives at the same **number** (0.0105 in) by a route it then disowns as unsourced. **The
number is right and the justification is available.** Recommend doc 09 §6 be amended to move the
circumferential mean from *DERIVED (unsourced)* to *DERIVED (forced by linearity)*.

---

## 3. WHAT THE MODEL IS FED TODAY — file:line

**There is only ONE `hecc_stage.py`.** The brief says "both `my_scripts/` and `tests/fixtures/`" —
**`tests/fixtures/hecc_stage.py` DOES NOT EXIST** (`find . -name hecc_stage.py` → one hit).
Commit `63d9a15` "rehome flowpath_builder and hecc_stage out of my_scripts" is in the log, but the
file is at `my_scripts/hecc_stage.py` today.

### The value and its path

`my_scripts/hecc_stage.py:55`:
```python
tip_clearance=0.000305,  # 0.012 in. HECC's measured schedule is FLAT
# (0.010/0.0125/0.012 in from 3 tip-capacitance probes) -- the 4x schedule in the
# literature belongs to CC3, not HECC. See docs/centrifugal/09-tip-clearance.md.
```

| question | answer |
|---|---|
| **Scalar or schedule?** | **SCALAR.** `components.py:64` `tip_clearance: float = 0.0`. No schedule anywhere. |
| **Value** | `0.000305 m` = **0.012008 in ≈ 12.0 mil** (0.012 in exactly = 3.048e-4 m; the code rounds to 3.05e-4) |
| **Setpoint or measurement?** | **SETPOINT.** 0.012 in is the `TCEXSET` convention — the **"intended value"**, `CAT=CALC`. The *measurement* (`TCEX1`, `CAT=AERO`) is **9.0 mil**. |
| **Hot or cold?** | **HOT / running.** Capacitance probes read at speed; Read-Me §5.2 quotes 0.012 in at the 21,789 rpm design point. Not a cold-build gap. |
| **Mean or max?** | **MAX.** It is the circumferential **maximum** of an eccentric impeller. The physics wants **10.5 mil** (§2). |

### Call path — `eps` reaches TWO models, not one
```
my_scripts/hecc_stage.py:55   tip_clearance=0.000305
  └─> components.py:64        Impeller.tip_clearance
        └─> solver.py:452, solver.py:632   -> ImpellerLossState.tip_clearance  (losses.py:120)
              ├─> losses.py:927   ImpellerClearanceJansen.delta_h   [kind="internal",  losses.py:911]
              └─> losses.py:1738  ImpellerLeakageAungier            [kind="parasitic", losses.py:1632]
```

### ⚠️ The code comment answers the WRONG question — a real, unflagged conflation
`hecc_stage.py:55` says *"HECC's measured schedule is FLAT (0.010/0.0125/0.012 in from 3
tip-capacitance probes)"*. That is a statement about the **MERIDIONAL** schedule (inlet → knee →
exducer), and it is **true** (±11 %, doc 09 §1a). **It says nothing whatsoever about the
CIRCUMFERENTIAL eccentricity**, which is the axis G3 is about. **The comment is correct and
irrelevant; the file has never addressed the circumferential question at all.** The review that
cited `hecc_stage.py:55`'s "schedule is FLAT" as bearing on mean-vs-max was reading a
meridional claim as a circumferential one. **These are orthogonal axes and both must be stated.**

---

## 4. INTERNAL vs PARASITIC — rule 6

### Which otac models are wired for HECC? **NONE. ZERO.**
`my_scripts/hecc_stage.py:30,212` imports `OhLossSet` from `turbodesign.centrifugal`. Per CLAUDE.md
the centrifugal module imports nothing from the core, and **none of `otac.py`'s 16 models is in the
HECC call path.** (The physics-guard hook fires on every edit about `LossType.Enthalpy`/`Yp = 0` —
that is an upstream property, not a defect of this work, and it does not touch HECC.) The otac file
does contain its own `ImpellerClearanceJansen` (`otac.py:311`, on `tip_clearance_axial`) — **dead
code, not ours, not called.**

### Our `losses.py` models that `eps` drives — and their classification

| model | file:line | `kind` | rule-6 class | ε-dependence |
|---|---|---|---|---|
| `ImpellerClearanceJansen` | `losses.py:877` | `"internal"` (`:911`) | **INTERNAL** — destroys P₀, no work | `Δh_cl ∝ ε` **linear** (`:936`) |
| `ImpellerLeakageAungier` | `losses.py:1630` | — | **PARASITIC** — adds work, no pressure (`:1632`) | `Δh_lk ∝ ε` **linear** (`:1738`, via `mdot_cl`) |

Both are in `OhLossSet` (`losses.py:1761+`, members at `:39` and `:45`). **Both are linear in ε**
— `Ucl = 0.816·sqrt(2·dP_cl/ρ2)` and `dP_cl` contain no ε, so `Δh_lk = mdot_cl·Ucl·U2/(2·mdot) ∝ ε`.
**This strengthens §2: the circumferential mean is the exact input for BOTH mechanisms**, by the same
linearity argument. The mean-vs-max decision does not have to be made twice.

### ⭐ Can the clearance sweep separate them? **NO. Definitively no.**

**With no torque channel in the archive** (established, `00-what-arrived.md` §4; `01` F5 row 3 —
independently reconfirmed this session: no `TC`-category torque channel in any of the three
dictionaries), the measurement gives **P₀ ratio and T₀ ratio only**.

- Internal loss moves **P₀** and not work.
- Parasitic loss moves **work** (T₀₂) and not P₀.
- **Both are linear in ε with the same sign.** A single-parameter sweep in ε moves a
  **two-dimensional** (internal, parasitic) response along **one fixed ray**. The two contributions
  are **perfectly collinear in ε** and therefore **not identifiable from a clearance sweep at all** —
  not merely poorly conditioned. **No amount of sweep data breaks a collinearity.**
- Separating them needs an **independent** measurement of work: shaft torque, or an impeller-exit T₀.
  Torque does not exist. And `01` §3.1 records that **`ETA30` is derived, not measured** — the vaned
  build has **no impeller-exit T₀ at all** (`TTR30 ≡ TTR70` bit-identically, 147/147).

> ### 🛑 STATE PLAINLY, FOR `03`: the clearance sweep tests **THE SUM ONLY**.
> It **may never be written up as validating `ImpellerClearanceJansen` alone**, nor
> `ImpellerLeakageAungier` alone. Any agreement or disagreement it produces is a statement about
> **`Δh_cl + Δh_lk` jointly**. This is a **permanent limit of the archive**, not a task — the same
> class as `01` F5 row 3. Attributing a clearance-slope miss to Jansen specifically (see §5) is
> **not supportable by this data.**

**This directly contradicts finding 3's claim** that the slope test "localis[es] the defect to
`ImpellerClearanceJansen` rather than leakage." **It cannot.** The two are collinear in ε and the
archive holds no channel that separates them. Whatever the slope miss is, the sweep cannot say
*which* of the two mechanisms carries it.

---

## 5. THE SLOPE TEST, VERIFIED (measured side only — no model run, per brief)

Source: `HECCtductData_TD00_allClearance.csv`, **193 rows**, all `DFLAG=1` (steady-state speedline).
Levels present (nominal / `TCEXSET` mean, mil): **12/12.012 · 18/18.007 · 24/24.010 · 30/29.967**.
**Only the 12/18/24/30 comparison at 100 % Nc is possible** — the 30-mil level has **13 points, all
at 100 % Nc** (24 mil has no 75 % line either). Method: at 100 % Nc (|NC−100| ≤ 0.6), interpolate
`TPR30` vs `MDOTC` per clearance level, evaluate on a common `MDOTC` grid.

### The measured slope — **finding 3 CONFIRMED**

| window (lbm/s, corrected) | n | d(TPR30) 12→30 mil | SD |
|---|---|---|---|
| full overlap 9.649–12.408 | 7 | **−3.056 %** | 0.408 |
| **excl. near-choke, 9.649–11.948** | 9 | **−3.203 %** | **0.130** |

**Finding 3's measured −3.08 % is CONFIRMED** — it lies between my two windows. **It is no longer
single-source.** The near-choke point (`MDOTC` 12.408, −2.201 %) is the sole outlier and inflates
the SD 3×; on the clean window the scatter is **±0.13 %**, i.e. the slope is **well determined**.

### The sweep is beautifully LINEAR in clearance — which matters
LSQ of `TPR30` on clearance over all four levels, at each `MDOTC`:
- **d(TPR30)/dε = −0.00918 ± 0.00046 per mil** (TPR30 units per mil) = **−0.179 %/mil**
- **mean R² = 0.99678** across 9 flow stations.

**The measurement is linear in ε — and both our ε-driven models are linear in ε (§4).** So the
functional form is right and **the miss is a pure MAGNITUDE (gain) error**, not a shape error.

### What a model must produce to match
To match on the clean window a model must deliver **−3.20 % ± 0.13 % in TPR30 over 12→30 mil at
100 % Nc**, i.e. **−0.179 %/mil**, **linearly**. Finding 3 reports the model gives **−1.77 %**
⇒ a **1.81× shortfall** on my clean window (1.74× on the reported −3.08 %). **P3's job to re-run;
not run here.**

### ⭐ REFUTED — "work is flat in both". The MEASURED work is NOT flat.
Finding 3 asserts work is flat. **The archive says otherwise** (same window, same method):

| channel | 12→30 mil | SD | meaning |
|---|---|---|---|
| `TTR30` (impeller ΔT₀ rise ratio) | **−0.514 %** | 0.212 | work **falls** |
| `TTR70` (stage, `(T07−T00)/T00`) | **−1.204 %** | 0.261 | work **falls**, ~9× its SD |
| `TPR70` (stage PR) | −2.839 % | 0.243 | — |

**Measured work FALLS ~1.2 % (stage) as the gap opens 12→30 mil.** That is not flat, and the sign is
the interesting part:

> **Our model cannot reproduce this, and would move work the WRONG WAY.**
> - **Slip has NO clearance dependence.** `slip.py` `sigma` is a function of `beta2b`, `Z`,
>   `r1_over_r2` only. (The `eps` tokens at `slip.py:100,133` are `eps_lim`, Wiesner's **limiting
>   radius ratio** — an unrelated quantity. Easy to misread; it is not a gap.) So Euler work
>   `Vt2 = σ·U2 + Cm2·tan β2b` is **identically insensitive to ε**.
> - The **only** ε-driven work term we have is `ImpellerLeakageAungier` — **PARASITIC, which ADDS
>   work** (rule 6). Opening the gap makes our model's work go **UP**.
> - **Measured: work goes DOWN.** Physically: an opening tip gap unloads the blade, cutting `Vt2`
>   — a **Euler-work** effect, not a loss effect. **Rule 6 says parasitic terms add work and internal
>   terms do not change work — so NEITHER of our two ε-models can lower work. The mechanism the rig
>   shows is absent from the model entirely.**

**This is a sharper diagnosis than "the defect is in `ImpellerClearanceJansen`."** It is a
*structural* gap (no clearance→loading→`Vt2` path), it is **exactly the bug signature CLAUDE.md
names** ("when a model is insensitive to a first-order physical input, that is a bug signature"),
and per §4 the sweep **cannot** attribute the PR slope to Jansen anyway. **Finding 3's
localisation is not supported; its measured slope is.**

### Does the G3 offset change this sweep's abscissa? **NO.**
The sweep is **tduct**, where I verified `TCEXSET − TCEX1 = 0.000000` on **193/193 rows**, per
Read-Me §7.3.1 (eccentricity "improved... `TCEX1` and `TCEXSET` are identical"). **The abscissa
stands as-is; no G3 correction applies.**

### ⚠️ BUT — the two builds are on DIFFERENT clearance conventions. New finding.
- **tduct "12 mil"**: eccentricity ≈ removed ⇒ max ≈ mean ≈ `TCEX1` ≈ **12.0 mil**.
- **vaned "12 mil"**: eccentric ⇒ max = **12.0**, min = **9.0**, **mean = 10.5 mil**.

**Both are labelled "12 mil" and their circumferential MEAN gaps differ by 1.5 mil (14.3 %).** Any
transfer of a clearance result from the tduct sweep to the vaned anchor **must** renormalise, or it
compares a 12.0 mil mean gap against a 10.5 mil mean gap while calling both 12. **This is a live
silent-failure mode for the scorecard's Clearance panel (`06` §3.5).**
*(Caveat: Read-Me Fig. 10 shows the tduct rub-probe eccentricity is small but not exactly zero —
values of order ±1–2 mil. I am reading a figure, not a channel; NASA's own choice to set the
offset to 0.000 is the operative statement.)*

### Confound — restated, not soluble here
The sweep is **vaneless/tduct ONLY**. `HECCvanedData_12MilExitClearance.csv` has **one** clearance
level (147 rows, `TCEXSET` 11.5–12.5 mil = one nominal setting). **There is no vaned clearance
sweep.** So clearance is **fully confounded with diffuser type**, and **no clearance result
transfers to the vaned anchor** — which is the configuration the paper's 4.6847 anchor lives in.
Compounded by the convention mismatch above.
