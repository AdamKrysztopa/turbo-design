# E-R6 — result. Scored against `31-prereg-choke.md`, committed `cb55bb7` **before** the counterfactual was run.

**Reproduce:** `uv run python my_scripts/choke_probe.py` (it prints the scorecard).
**Nothing was adopted.** The counterfactual is arithmetic on the model's own converged output; it
never enters `turbodesign/`. Guards green throughout: 347 passed / 4 xfailed, 124 validation,
ledger blob `47a5a94f…` unchanged, `turbodesign/` diff vs `main` empty.

---

## 1. The scorecard

| # | pre-registered | measured | verdict |
|---|---|---|---|
| **P1** | With a diffuser-throat continuity constraint (Cd = 1, no fitted parameter), choke lands within ±3 % of NASA's 5.240 kg/s — band [5.083, 5.397] | **5.780 kg/s, +10.30 %** — against 5.80 as shipped | ❌ **REFUTED — and the refutation IS the result. See §3.** |
| **P2** | ⭐ The design-point PR error moves **< 0.5 pp** | **0.00 pp.** The throat has **+19.4 % capacity margin** at the design point; the constraint is **inactive** there | ✅ **CONFIRMED — but its RATIONALE was WRONG. See §4. This is the important one.** |
| **P3** | `ImpellerChokeAungier` **stays 0.00** *(reversing the brief's proposed direction; derived, not guessed)* | **0.0000 J/kg** at every point, scored against a **physical** 1 J/kg tolerance | ✅ **CONFIRMED — an ELEVENTH "term that cannot fire".** |
| **P4** | H_doctrine survives; Eckardt and CC3 **bit-identical** | −4.51 / +5.30 / +19.24 %, signs intact; guards green | ✅ **CONFIRMED by construction** |
| **P5** | The blockage gap is **REPORTED, never fitted** | Cd = 0.9066 (a 9.3 % blockage) would close it. **NOT ADOPTED. NOT USED. Cd = 1 throughout.** | ✅ **HONOURED** |

---

## 2. 🛑 THE MODEL WAS CHOKING THE WRONG COMPONENT — AND FIXING THAT CHANGES ALMOST NOTHING

The structural defect registered in `31-prereg-choke.md` §2 is **real, and confirmed**:

| station | area | in the continuity solve? |
|---|---|---|
| impeller inducer throat (NASA App. C) | 0.020525 m² | ❌ **no** — read only by loss models |
| vaned diffuser **throat** (NASA App. C) | **0.005983 m²** | ❌ **no** — read only by `_choke_loss` |
| vaned diffuser **EXIT ANNULUS** ⬅ *the model chokes here* | 0.024602 m² | ✅ yes |

**Two throat areas sit populated and unused beside a continuity solve that reads neither.** The
model's choke is set by a **geometric exit annulus** at a vane-imposed 46.45° flow angle — a station
with no physical claim to being the limiter at all.

**And wiring the throat in moves the choke from 5.80 to 5.78 kg/s.** The defect is real; **the defect
is not the mechanism.** Both throats are *inert limiters* — they cannot bind, for the same reason,
in the same model. The inducer's cannot bind because its limit (5.864, `inducer_choke_mdot`, and an
independent closed-form oracle re-derived this session, agreeing to 4 decimals) sits **above** where
the model already dies. The diffuser's cannot bind because — see §3 — **the model feeds it too much
pressure.**

---

## 3. ⭐ WHY P1 FAILED IS THE RESULT: THE THROAT IS EXONERATED, THE **PRESSURE** IS WRONG

Sonic capacity is **linear in P₀**. So a throat that is given the right total pressure chokes at the
right mass flow — and one can simply **ask the throat what pressure it needs.**

At NASA's measured choke flow of **5.240 kg/s**:

| the diffuser-inlet total pressure, by three routes | P₀ | |
|---|---|---|
| what the **throat's sonic capacity REQUIRES** to choke there (Cd = 1) | **475.02 kPa** | *derived this session, from geometry alone* |
| what NASA's **MEASURED** choke-onset PR (4.10) implies | **474.34 kPa** | *`data/hecc/throat_areas.csv`, pre-existing* |
| what **THE MODEL ACTUALLY DELIVERS** | **531.48 kPa** | **+11.9 %** |

**The first two agree to 0.14 %, by completely different routes** — one from the throat's own sonic
condition, one from NASA's measurement. *(Honest caveat: the second uses the model's design-point
diffusion recovery, 0.876, so it is not fully model-independent. The first uses no data at all.)*

> ## THE DIFFUSER THROAT GEOMETRY IS RIGHT. THE MODEL'S PRESSURE IS 11.9 % TOO HIGH.
>
> And because `mdot_choke ∝ P₀`, an **+11.9 % pressure error maps ~1:1 onto a +10.7 % choke-flow
> error.** They are not two numbers that happen to be similar. **They are the same number.**

The model's PR error **grows as the machine opens up** — this is the "wrong shape" finding, now
quantified:

| ṁ [kg/s] | model stage PR | NASA |
|---|---|---|
| 4.927 *(design)* | 4.9328 | 4.6847 → **+5.30 %** |
| 5.000 | 4.9240 | |
| 5.240 *(NASA's choke)* | **4.8917** | **4.10** → **+19.3 %** |
| 5.500 | 4.8006 | *(rig has already choked)* |

**The model does not roll off. NASA's line goes vertical; the model's stays flat.** The choke error is
that same failure, read out in the mass-flow channel instead of the pressure channel.

---

## 4. ⚠️ P2 WAS CONFIRMED, AND ITS RATIONALE WAS WRONG. THIS RETRACTS A CLAIM IN `CURRENT-NUMBERS.md`.

P2's **number** is right and it matters: **you cannot fix the PR error by fixing the choke.** The
throat carries +19.4 % margin at the design point, the constraint is inactive there, and the
design-point PR error moves **0.00 pp**. The **+5.30 % falsification survives fixing the choke** — a
critic who says *"your model is simply broken"* is answered.

**But P2's stated RATIONALE — *"the choke defect is ISOLATED from the pressure defect"* — is FALSE,
and §3 refutes it.** The pre-registration bound the wrong falsifier: it tested **one** way the two
defects could share a cause (*is the throat choked at the design point?* — it is not) and **missed the
way they actually do** (*the pressure error inflates the throat's capacity*).

The causation is **one-directional, and the pre-registration had it backwards**:

- Fixing the **choke** does **not** fix the pressure. *(P2's number — correct.)*
- Fixing the **pressure** **would** fix the choke. *(P2's inference — missed entirely.)*

> ### 🛑 CONSEQUENCE — AND IT COSTS US A CLAIM WE LIKED.
>
> `CURRENT-NUMBERS.md` §3 calls the choke error **"a SECOND, independent disagreement"** and says
> *"whether this shares a cause with the design-point PR error is **UNKNOWN and is not claimed**."*
>
> **It is now KNOWN, and the answer is that it is NOT independent.** The paper **must not
> double-count it as a second falsification.** There is **ONE defect with TWO signatures.**
>
> **This is a retraction against our own interest, and it is the sixth time this project has had to
> make one.** The honest version is still strong — arguably stronger, because *one* mechanism now
> accounts for the design-point error, the speedline shape, and the choke flow.

**This is E-R5's P5 finding recurring at a higher level:** a pre-registered prediction can be
**numerically confirmed while its reasoning is wrong**, and recording it as a clean hit would have
buried the actual result. **A prereg that names the right number and the wrong reason is a prereg that
half-worked.**

---

## 5. P3 — the ELEVENTH term that cannot fire, and the brief was wrong about it

The PHASE-D brief predicted `ImpellerChokeAungier` would **start to fire** near choke. **It does not,
and the reversal was DERIVED before the run, not observed after it** (`31-prereg-choke.md` P3):

- The gate is `x = 10·(1.1 − Cr·A_th/A*_th)`, firing only when the ratio drops **below 1.1**.
- `Cr = √(A₁·sin β₁ξ / A_th)`, so the product `Cr·A_th` scales only as **√A_th**.
- Measured, the ratio **bottoms out at 1.606** — *at the inducer's own sonic capacity*. Linear
  extrapolation puts `x = 0` near **ṁ ≈ 8.6 kg/s**, ~47 % beyond the inducer's own choke flow.
- Constraining the **diffuser** *lowers* the achievable flow, moving the impeller **further** from its
  gate, not closer.

**The gate is not merely unmet on this speedline. It is UNREACHABLE at any physically solvable mass
flow for this geometry** — inert now for a **second, independent** reason. Scored against a
**physical** tolerance (1 J/kg), never `== 0.0` — E-R5's lesson, applied.

---

## 6. P5 — the blockage gap: REPORTED, NOT FITTED

**No independent, sourced inducer-throat blockage exists.** A systematic search of every held source
(`31-prereg-choke.md` §1) found: the NASA CR says *"inducer"* **zero times**; its only numeric blockage
(0.95) is an **impeller-exit data-reduction constant given with no source**; Galvas's inducer-choke
route depends on **Rodgers, not held**; **Harrison 2020** (p.30, page image checked) names **two**
blockage models — *"Pampreen's (1981) and Aungier and Cassin's (2003) blockage models are the only
approaches known to the author, and both have received minimal attention and validation since
publication"* — and, judging them unvalidated, runs **ZERO** blockage (p.75: *"blockage was not
considered unless explicitly stated otherwise"*). ⚠️ **CORRECTION:** an earlier version of this line
said the correlations *"are not available in the open literature"* and that he *"assumes a constant"*.
**Both are false.** Two models exist, **we hold Pampreen (1981)**, and we have not implemented it.

**A Cd of 0.9066 (9.3 % blockage) would close the remaining gap exactly. IT IS NOT ADOPTED AND NOT
USED ANYWHERE. Cd = 1 throughout.** Per the PI ruling: **the gap is reported, not fitted.**

And it would be the wrong fix anyway: **§3 shows the residual is a pressure error, not a blockage.**
Fitting a 9.3 % blockage would have *hidden* an 11.9 % pressure error behind a plausible number —
**a fit wearing an experiment's clothes**, exactly as the pre-registration warned.

> ### 🛑 AND THE SEARCH FOUND ONE OF OUR OWN CLAIMS TO BE FOLKLORE.
> *"Real inducers run 2–8 % blockage"* appears in `02-experiment-register.md:282`,
> `STATUS.md:131` and `11-blade-angle-discrepancy.md:167` — and **carries no citation anywhere.**
> It was found while searching for a source *for it*. **It must never be used as one, and the paper
> must not repeat it.** *(Debt: it should be struck from those three files.)*

### What IS sourced, and belongs in the paper

**NASA/CR-2014-218114/REV1 §11.0, p. 143:**

> *"The measured choke flow is approximately **11.5 lbm/s**, whereas the **predictions yielded 11.9
> lbm/s** — it is low by about 3.4 percent, which is similar to what was observed when CFD-based design
> process was assessed for NASA CC3 compressor."*

11.5 lbm/s = **5.216 kg/s**. **NASA's own design CFD over-predicted its own choke flow by ~3.5 %** —
and *"similar to … CC3."* Our meanline over-predicts it by **+10.7 %**. The direction is the same; the
magnitude is 3×.

---

## 7. What is NOT claimed

- **NOTHING IS ADOPTED.** `my_scripts/choke_probe.py` is a diagnostic. `turbodesign/` is unchanged, the
  ledger blob is unchanged, the guards are green. Wiring throat continuity into the solver would need a
  **new pre-registration, the PI's sign-off, and a new ledger blob** — and on this evidence it would be
  **cosmetic** (5.80 → 5.78).
- **The pressure mechanism is STILL UNIDENTIFIED.** §3 says the choke error *is* the pressure error. It
  does **not** say what causes the pressure error. **This is a sixth candidate KILLED, not a mechanism
  found.** The model over-predicts P₀ by +5.3 % at design and +11.9 % at NASA's choke flow; **why**
  remains open, and it is the same question `24-the-map.md` has been asking.
- **The speedline's vertical collapse is still not reproduced.** Matching a choke *flow* is not matching
  a *shape*, and no claim is made that it is.
- **The 474.34 kPa cross-check is not fully independent** — it uses the model's own design-point
  diffusion recovery (0.876). The 475.02 kPa figure uses no data at all; that is the load-bearing one.
