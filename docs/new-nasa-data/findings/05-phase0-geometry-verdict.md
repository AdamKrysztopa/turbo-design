# PHASE 0 — VERDICT: NASA's Design-Intent vs As-Manufactured comparison is cross-thermal-state

**Date:** 2026-07-17. **Status: RESOLVED.** Gate **G0 CLOSED**.
**Method:** two arbiters, independent, different models, identical brief, compared not merged.
Full working: `appendix-arbiter-A.md`, `appendix-arbiter-B.md`.
**No model was run against the archive to reach this. It is source and coordinate forensics only.**

---

## 1. The question

Two of our own reviews contradicted each other, and the paper's headline was denominated in the answer:

- **Claim A** (`appendix-sources.md`): NASA states the DI-vs-AM geometry difference is worth ≈0.1
  stage PR (≈2.2 %) — the size of our whole +2.05 % residual. Our residual is plausibly input error.
- **Claim B** (`appendix-geometry.md`): NASA's comparison is a **hot-vs-cold artefact** read off
  Read-Me Table 3. Like-for-like the difference is ≤0.16 %, and the geometry explanation is dead.

## 2. The verdict — **(c): neither**

**Both arbiters independently reached the same answer.**

### 2.1 The ≈0.1 is a REAL CFD-vs-CFD result — Claim B's mechanism is WRONG

It was never read off Table 3. Part 2 §3.1 p.3, verbatim:

> *"The same model configuration was used for all the numerical simulations… so that any conclusions
> would be clearly attributed to the impeller geometry differences being explored rather than
> differences in the mesh counts or flow solver settings."*
> *"For all these simulations the model configuration remained the same with **the only change being
> the impeller coordinates**."*

Part 2 §3.2 p.4, verbatim — the sentence itself:

> *"At the design point (11 lb_m/sec) the Design-Intent stage pressure ratio and stage efficiency are
> approximately **0.1 and 1 % higher** than the As-Manufactured, respectively."*

Two converged 3-D RANS speedlines differing only in coordinates. **Claim B's Table-3 forensics does
not touch this number's provenance.**

### 2.2 …but NASA solved DI-**HOT** against AM-**COLD** — Claim B's CONCLUSION is right

**NASA's own conclusion is the admission.** Part 2 §6 p.13, verbatim:

> *"Additional simulations by the community are recommended to verify the findings of the present
> work, as well as **the completion of a cold-to-hot transformation of the As-Manufactured geometry**
> to gain a more accurate representation of the physical geometry at design conditions."*

**They never did it.** The archive's AM-**Hot** set is Siemens FSI work documented in Read-Me REV1
(March 2025) — **after** Part 2 (GT2024, June 2024). It did not exist to be used.

Corroborated four ways: the AM sections came from *"the CAD geometry made publicly available in 2023…
confirmed to match the manufactured impeller with a coordinate measuring machine"* (Read-Me §4.6: that
solid model is the impeller *"at cold, unloaded conditions"*); Part 2's Figs. 10/12 label the AM
geometry literally **"CAD"**; and NASA's own framing — *"The only differences that were expected to be
observed were thought to be explainable by **cold-to-hot transformation** differences"* — **is only
coherent if the two geometries are in different thermal states.**

### 2.3 The forensics, re-derived independently by both arbiters

NASA's stated gap (Part 2 §4.2 p.7): *"the TE Radius of the Design-Intent main-blade is approximately
**0.014" greater** than the As-Manufactured, and **0.016" greater** in the splitter."*

Tested against **both** AM sets (mean over sections, computed from the archive's own coordinates):

| comparison | main | splitter | vs NASA's +0.014 / +0.016 |
|---|---|---|---|
| **DI(Hot) − AM(HOT)** | **−0.0005 in** | **−0.0005 in** | **wrong sign, ~30× too small** |
| **DI(Hot) − AM(COLD)** | **+0.0177 in** | **+0.0180 in** | **same sign, right order ✅** |
| hot−cold growth at TE | +0.0183 in | +0.0185 in | — |

> **NASA's stated geometric difference reproduces ONLY against the COLD coordinates, and it is 97 %
> of pure thermal growth.** Like-for-like, hot vs hot, **the manufacturing effect on r₂ is nil
> (0.0005 in).**

Arbiter B additionally confirmed Read-Me Table 3's AM column is the cold scan (hub TE Δ = 0.0 mil vs
AM_COLD; 16–20 mil vs AM_HOT) — **Claim B was right about Table 3 too**, it simply was not the source
of the 0.1.

## 3. ⭐ The geometry explanation does not die. It RELOCATES.

Both arbiters recovered NASA's total from three independent internal ratios — 0.0245/0.183,
0.0614/0.4596, 0.033/0.2470 — **all giving ΔTPR = 0.134**, of which §3.2's "approximately 0.1" is the
design-point rounding.

| NASA's component (Part 2 §5) | ΔTPR | share | verdict |
|---|---|---|---|
| Reduced TE radius | 0.0245 | 18.3 % | **THERMAL ARTEFACT** — not manufacture |
| **Splitter LE** | **0.0614** | **46.0 %** | **GENUINE MANUFACTURE** |
| Main blade | 0.033 | 24.7 % | mixed — embeds the cold TE |
| Fillets | 0.0196 | 8 % | genuine |
| **total** | **0.134** | 100 % | |
| **⇒ thermal-corrected GENUINE** | **≈0.109** | **≈81 %** | **≈2.3 % of stage PR** |

> ### 🛑 Only ~18 % of NASA's figure is the thermal artefact. **≈81 % survives thermal correction —
> ### ≈0.109 ΔTPR ≈ 2.3 % of stage PR, which is COMMENSURATE WITH OUR +2.05 % RESIDUAL.**
> **Claim B killed only the r₂/Euler-work channel and then priced the whole geometry question at
> ≤0.16 %. That does not follow.** (Arbiter B; Arbiter A did not reach the pricing before it died.)

**Conservative floor:** the splitter hybrid **alone** is 0.0614 = **1.35 % of stage PR ≈ 8× the
±0.16 % band.** Even the most sceptical reading leaves an unexcluded input effect far outside the
instrument.

**The splitter LE is real and it is the largest component.** Splitter LE hub radius: DI **2.6574** vs
AM **2.6314 in** (both hot) — a **0.026 in** difference where hot–cold moves only **1.9 mil**. That
cannot be thermal.

NASA's identified mechanism (Part 2 §5.5): *"**a positive incidence on the splitter in the
As-Manufactured geometry is the most notable driver of performance deficit**."*

**We model design-intent. So we carry the wrong splitter LE, in exactly the direction that makes us
over-predict.**

⚠️ **Confidence, honestly stated** (Arbiter B): **high** on verdict (c) and on the coordinate
forensics; **moderate** on transferring the 1.3–2.4 % to our **vaned** anchor. NASA's pricing is
**CFD-derived, on the VANELESS configuration, at standard-day** — it is not a measurement of the vaned
machine. It bounds the effect; it does not settle it.

⚠️ **Correction to `appendix-geometry.md`:** it claimed the splitter difference "acts on incidence/loss,
not Euler work." **Not so** — Part 2 §3.2 has DI higher in stage **TTR** as well as TPR, and Fig. 22.A
shows work-input reduction near 30 % chord. It changes **work**. Arbiter B's Q4 finding.

⚠️ **NASA's decomposition cannot cleanly separate manufacture from thermal state anywhere.** Part 2
§5.3 p.10, verbatim: the splitter model *"will capture the effects of the changes to the splitter
leading edge, **the presence of fillets on the splitter, and the reduced trailing edge on the
splitter**."* The splitter and main-blade components each **embed the cold TE**. The 46 % is an upper
bound on the splitter's true share, not a measurement of it.

## 4. What this means for us — decided BEFORE any agreement check

**Phase 1's geometry fix is NOT "switch to as-manufactured".**

| input | decision | physics reason |
|---|---|---|
| **TE radius / r₂** | **KEEP design-intent hot** | AM-Hot ≈ DI-Hot to **0.0005 in**. The running machine's r₂ is what we already model. Switching to AM-**Cold** would model a machine that does not exist at 21 766 rpm. |
| **Splitter LE metal angle** | **ADOPT as-manufactured (hot)** | A **0.026 in** placement difference, **13× the thermal movement**. It is manufacture, it drives incidence, and NASA identifies it as the dominant mechanism. |
| **Fillets** | adopt where the model can see them (blockage) | genuine, 8 % |
| **Thermal state** | **HOT everywhere. Never solve Cold.** | the machine runs hot |

**This is a mixed geometry — DI flowpath and TE, AM splitter LE — and that is not a compromise; it is
the only self-consistent hot-state geometry available.** It was derived from thermal-state forensics
and NASA's own mechanism statement, **with no model run and no agreement checked.** Recorded here
before Phase 1 so it cannot be reverse-engineered later.

**Predicted sign, stated in advance:** adopting the AM splitter LE **reduces** our over-prediction.
Per `02-what-it-cannot-do.md` §2.1 that is exactly the situation demanding this be written first —
and per the same rule it is adopted **as part of the input block**, not alone, not because it helps.

## 5. What is now open

### 5.0 🛑 RETRACTED — "our 1D method sits at NASA 3D-RANS parity"

**This claim was made in-session on 2026-07-17 and is WRONG. It must not reach the paper.**

The reasoning was: NASA's 3D RANS over-predicts stage PR by **+1.90 %** (Part 1 Table 3) where we
over-predict by **+2.05 %**, so a 1D meanline is at 3D parity and "falsified" is the wrong reading.

**The two numbers are geometry-mismatched.** Arbiter B, verbatim:

> *"The +1.90 % (Part 1 Table 3, verbatim verified) is the **AM-cold** CFD; the DI-geometry CFD misses
> the vaneless stage by **~+4.9 %**. No internal NASA tension exists — the brief's item-3 premise (that
> NASA's CFD used DI) is false."*

**NASA's +1.90 % was achieved with the cold (undersized) impeller. We model design-intent hot.**
Comparing them is comparing two different machines. NASA's CFD **on the geometry we actually model**
misses by **~+4.9 %**, not +1.90 %.

**Consequence:** the "CFD parity" framing is dead, and `03-prereg-r13.md`'s NASA-CFD reference row
(design spec §3.2) must be **relabelled by geometry and thermal state**, or it will reproduce this
error on every render. **A CFD error quoted without its geometry is not a number.**

| # | question | why it matters |
|---|---|---|
| ~~**G0a**~~ | ~~Which geometry did Part 1's CFD use?~~ **CLOSED — AM-COLD.** See §5.0. |
| **G0b** | **NASA's CFD ran standard-day (14.7 psi / 518.7 °R)** against a rig at **10.3–10.9 psia** — the same defect as ours (spec §7 item 1). Do NASA's +1.90 % and our +2.05 % share **two** input errors? |
| **G0c** | Read-Me §4.6 / §6.1.3: NASA asserts the differences are *"greater than what could be expected… in cold-to-hot transformation procedures."* For the **TE radius** the numbers **contradict** that assertion (0.014–0.016 in observed vs 0.020 in actual growth). For the **splitter LE** the assertion **holds**. NASA's claim is true of one feature and false of another; the paper should say so precisely. |
| ~~**G0d**~~ | ~~Can our meanline model see a splitter LE metal angle?~~ **CLOSED — NO, and half of it can never be made to. See §5.1.** |

### 5.1 ⭐ THE METHOD CANNOT REPRODUCE NASA'S MECHANISM — and this is structural, not a bug

**(i) Today the model is blind to the splitter LE.** Exactly one incidence term is in the HECC call
path — `ImpellerIncidenceConrad` (`losses.py:738`) — and it reads a single scalar,
`beta_1b = radians(state.beta1b_deg)` (`losses.py:793`), fed from
`impeller.inducer_blade_angle_deg = 45.46` (`solver.py:453`, `my_scripts/hecc_stage.py:59`): the
**main-blade** LE at the RMS streamline. `data/hecc/blade_angles.csv` carries **main blade only** — no
splitter column, no splitter row. In `turbodesign/centrifugal/`, "splitter" appears **only as a count
and a length ratio — never as an angle, never as a station.**

**(ii)** ~~The pressure half CAN be fixed… the machinery exists (`station_at_radius`, `solver.py:370`)…
Cost: moderate.~~ 🛑 **REFUTED by P1 task E — see `07-p1-inputs-verdict.md`. The machinery does NOT
exist**, and the cost is not moderate:

```
station_at_radius(0.0675) -> ValueError: target 0.0675 outside curve range
                             [0.1069377084, 0.3125468476]
```

The shroud's **minimum** radius is 0.10694 m; `splitter_le_r = 0.0675` (`hecc_stage.py:54`) is a **hub**
radius — **no constant-radius cut exists there.** `station_at_x` is no better: the splitter LE sits at
**φ = 31.35° — mid-bend**, between both constructors' limits (eye φ = −0.85°, TE φ = 86.48°), and an
x = const disc **overstates the flow-normal area by 14.6 %**, straight into Cm → W → Δh ∝ W².
`Station.area` keeps rule 4's promise; **the constructors do not.** A third primitive (`station_at_m`)
is required *first*.

**And the metal angle being measured does not save it** — the station needs `t_s`, the splitter LE
tangential thickness, which is **not measurable**. This project already learned that at the main LE
(`my_scripts/hecc_stage.py:76-97`, verbatim): the LE thickness *"is not a measurement — it is a CHOICE
OF STATION… it moves the incidence loss **65×** (260 → 4 J/kg) while moving psi by 0.001 and eta by
0.0006. **NO TEST CAN SEE IT.**"* At the main LE it was pinned to the inducer throat. **At the splitter
LE there is no independently-located throat to pin it to.**

**(iii) 🛑 The WORK half can NEVER be fixed by any incidence term.** The solver enforces this **by
design and by test**:

```
w = U2 * Vt2                                   solver.py:523,584
work_actual = work_euler + parasitic_total     solver.py:715
"internal loss adds no work term, ever"        solver.py:419-423  (guarded by test)
```

`Vt2 = σ·U₂ + Cm₂·tan β₂b` depends on **σ(Z_eff), β₂b, Cm₂ — none of which any incidence term can
move.** Incidence is an **internal** loss (CLAUDE.md rule 6): it destroys P₀ and changes no work.

**But NASA reports design-intent is higher in stage TTR as well as TPR** (Part 2 §3.2; Fig. 22.A shows
work-input reduction near 30 % chord). **The splitter difference changes WORK.**

> ### A splitter incidence loss can reproduce the TPR deficit and is **structurally incapable** of
> ### reproducing the TTR/work deficit.
> **The only meanline channels to work are σ and β₂b.** β₂b is geometry and is unchanged (backsweep
> AM−DI = −0.35°, inside the model's own ±1.5°). **σ is slip — and R12 already refuted slip**
> (`46-r12-result.md`, outcome O2/H_null).
>
> **Every channel by which a meanline method could represent NASA's stated mechanism is either
> refuted or structurally absent.**

**This does not rescue the falsification — it relocates and sharpens it.** After the splitter-LE
correction, whatever work residual remains is **unmodellable in the method**, not merely unmodelled by
us. That is a statement about **meanline methods**, not about our implementation, and it is exactly
the kind of claim the first paper wanted to make and could not support.

⚠️ **NOT YET CLAIMED. Phase 1 must run it.** The size of the work half vs the pressure half of NASA's
0.109 is **not known** — NASA reports ≈1 % on stage efficiency and ≈0.1 on TPR but the TTR split is not
extracted. **Do not assert the partition before measuring it.**

**Q6 — the fitting trap, stated in advance:** a splitter-LE station introduces **one measured input**
(splitter β_b, from archive coordinates) and **one fittable one** — the Z = 15 → 30 transition
location, which the length-weighted `Z_eff` currently finesses. **Mark `# UNVERIFIED` unless pinned to
the splitter LE coordinate itself.** Options (b) *area-weighted effective blade angle* and (c)
*blockage-only* are **both pure fitting knobs, traceable to no primary source — rejected here, before
anyone sees whether they would help.**

## 6. 🛑 What this does to the paper

**Arbiter B's judgement, and it is the one that matters:**

> *"**'FALSIFIED beyond the instrument' cannot stand while an unexcluded input effect of the
> residual's own size is in print.**"*

Our claim is that +2.05 % at **12.9× a ±0.16 % band** is beyond the instrument. NASA has **published**
a CFD-priced geometry effect of **≈2.3 % of stage PR** — thermal-corrected, ≈81 % of their figure —
between the geometry we model and the hardware that was tested. **Even the conservative floor
(splitter alone, 1.35 %) is ≈8× our band.**

**We cannot claim a residual is beyond the instrument while a known, published, unexcluded input
effect of the same size sits in our inputs.** That is not a defensible position, and it does not
become one by our not having run it yet.

**This is precisely the outcome `04-paper-outline.md` §4 pre-committed to** — written before any of
this came back:

> *the falsification was contingent on inputs we had assumed rather than measured*

**It is not yet a retraction.** The 2.3 % is CFD-derived, on the **vaneless** build, at **standard-day**
— not a measurement of our vaned anchor. It **bounds** the effect. Phase 1 must now **exclude it or
own it**, and the honest interim statement is:

> **The HECC falsification is SUSPENDED pending the splitter-LE input correction.** Eckardt and CC3
> are untouched by this and the sign split's other two legs stand — but HECC's leg is no longer
> load-bearing until Phase 1 reports.

## 7. The finding worth publishing

> **NASA's published conclusion — that the HECC design-intent geometry differs from the physical
> hardware by more than a hot-cold transformation can explain — is TRUE of the splitter leading edge
> and NOT TRUE of the trailing-edge radius, which is 97 % thermal. Their headline ΔTPR ≈ 0.1 is a
> cross-thermal-state comparison, by their own admission (Part 2 §6 p.13) and their own recommendation
> for future work.**

Checkable by anyone: the archive ships all three coordinate sets. It bears on **every** code validated
against HECC's published geometry, not only ours — and the archive's AM-**Hot** set (which postdates
those papers) is what makes the correction possible for the first time.

**This finding survives whatever Phase 1 does to our own result.** It is independent of us.
