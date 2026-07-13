# 46 — E-R12 RESULT: **O2. H_null.** The sign flip is REAL. And we cannot resolve it on the machine that decides.

**Status: RUN. Verdict: O2 (H_null), as the script decided, mechanically.**
**Date: 2026-07-13.** Probe: `my_scripts/slip_experiment.py` → `my_scripts/outputs/slip_experiment.txt`.
Pre-registered: `44-prereg-slip.md`, **restated before the run** in `45a-prereg-slip-restated.md`.

---

## 0. The one-paragraph version

**F3 does NOT fire.** The slip factor inverted from the *measured* work carries the
machine-class **sign flip Harrison reports — on all three machines, 3 for 3, exactly as
pre-registered**: Wiesner **under**-predicts σ on splitter-free Eckardt (**+0.0117**) and
**over**-predicts on splittered HECC (**−0.0116**) and CC3 (**−0.1118**). **Harrison's mechanism
is present in our data.**

**And F4 fires.** On **Eckardt — the only machine whose sign can refute argument (b)** — that
+0.0117 is **0.37× its own ±0.0316 inversion band**. Subtracting the parasitic work honestly
(as `44-…` §6a pre-committed to doing, *before* it knew the cost) moves σ_inv from **0.9023 →
0.8889**, i.e. **most of the way onto Wiesner's 0.8772**. **The effect survives in sign and dies
in magnitude.** `44-…` §6a wrote this outcome down as a live possibility, in advance, and named
it: *"Then the §12 hand-calc that motivated this entire experiment was reading the parasitic
budget, not the slip."* **It was.**

**And no slip model fixes anything.** F1 fires: **not one of the three implemented models
improves on the shipped one.** The best admissible spread is **the CONTROL's own 18.25 pp**.

---

## 1. THE RESTATED BASELINE, AND WHY RESTATING IT WAS NOT MOVING THE GOALPOSTS

`44-…` §10 **blocked** this experiment behind three suspected model defects. All three are now
adjudicated in writing (`45a` §1): **B1 CONFIRMED and fixed** (Kovář Eq. 33 is not a mean);
**B2 REFUTED** (Oh prints `r₂²`, and `D₂² = 4r₂²`, so the leading `0.25` **is** the conversion —
the code was right and **the accusation was ours**); **B3 REFUTED** (the paper reports
`stage_eta_poly_realgas`). Baseline regenerated, ledger blob **`f6ab39cd…`**.

| machine | signed PR error, **was** | signed PR error, **now** |
|---|---|---|
| Eckardt O | −2.02 % | **−2.73 %** |
| NASA HECC | +5.50 % | **+2.05 %** |
| NASA CC3 | +19.09 % | **+15.52 %** |
| **SPREAD** | **21.11 pp** | **18.25 pp** |

**X was RE-DERIVED, NOT RE-CHOSEN.** `44-…` §7b did not commit to the *number* 10.6; it committed
to a *rule*, and it wrote the rule down: *"exactly half of the current spread… a mechanism that
leaves more than half of the spread unexplained is not the driver."* We applied that rule:

```
X = 18.25 / 2 = 9.125  →  X = 9.13 pp     (rounded UP, toward H_slip — the same tie-break 44- used: 10.555 → 10.6)
```

> **Note the DIRECTION.** The Jansen fix **helped** the model, so under the rule the bar got
> **HARDER** (10.6 → 9.13), not easier. **Keeping X = 10.6 against an 18.25 pp spread would have
> been a 58 % bar instead of a 50 % one — and it would have protected the incumbent. We did not.**
> The restatement was written **in full, before the probe was run** (`45a`, which contains no
> results and did not know any).

---

## 2. THE FOUR DEFECTS THE PROBE FOUND IN THE PRE-REGISTRATION

Writing the probe against `44-…` exposed four places where the pre-registration was **wrong, or
demanded something it also forbade.** All four were resolved **in `45a`, before the run.**

| # | the defect in `44-…` | resolution |
|---|---|---|
| **D1** | §5 **hard-gated Qiu-on-HECC (0.9265) as "arithmetic".** It is not: Qiu's `dσ_turn` carries **`φ₂ = Cm₂/U₂`, a CONVERGED OUTPUT** of the loss/continuity solve, so it moves whenever `losses.py` moves — and `losses.py` had just moved. **A quantity that is a function of the model under adjudication cannot be a hard gate on it.** | **Demoted to WARN.** The other **eleven remain HARD** and all eleven reproduced. *(Observed drift: 0.9265 → **0.926738**, 2.4e-4 — small, but it was never entitled to be a gate.)* Qiu on Eckardt and CC3 **are** geometry-only: both carry `dbeta_dm_te = None`, so `dσ_turn = 0` **exactly**. |
| **D2** | §5 **pre-registered a value for Stanitz-on-CC3** ("≈ +20.0 to +20.4 %") that §13 rule 4 **FORBIDS COMPUTING** (β₂b = −50° vs Stanitz's stated ±45°). **You cannot both refuse to compute a cell and pre-register its value** — that prediction could only ever be checked by doing the forbidden thing. **It was a smuggled extrapolation, and it was ours.** | **The prediction was REMOVED.** And the consequence stated *before* the run: **Stanitz's spread is `N/A` (INADMISSIBLE) — a three-machine quantity cannot be formed from two machines. STANITZ CANNOT CLEAR X AT ALL**, not because it fails but because **it may not legally be carried to the machine that would test it.** See §5 — this fired, and it matters. |
| **D3** | §2a and §6b were **inconsistent on the ANCHOR by ~1.1 %**: §6b fixes ΔT₀ = 193.3 K; §2a fixes ψ = 0.8100 — but `cp·193.3/U₂²` = **0.8012**, a gap **outside** the 0.99 % (2σ) band the prereg itself derives. | **RESOLVED from a rendered page image.** See §2.1 — and it **cost a claim in `45-…`.** |
| **D4** | §6a never said **whose model** supplies `Δh_par` and `Cm₂/U₂`. Both move with the slip model ⇒ σ_inv is model-dependent ⇒ §7a **clause 3 is circular**: each model scored against a target it had itself moved. | **σ_inv PINNED to the CONTROL (Wiesner) state** — one number per machine, the same for every model; clause 3 scored on that and nothing else. **AND σ_inv is *also* reported on each model's own converged state**, so the circularity is **made visible, not eliminated.** Measured circularity: **≤ 0.013 σ** (Eckardt ∓0.0012, HECC −0.008, CC3 −0.013). Small — but now it is a printed number and not an assumption. |

### 2.1 ⭐ D3, resolved — and it retracts a claim we made ten hours ago

**Braunscheidel (2014), p. 11, Table 5, read from a 160-dpi RENDERED PAGE IMAGE (not OCR):**

- The metric's **stated definition, printed on the page** in the Design-Goal column, is
  **`0.60 < ΔH₀/U₂² < 0.75`.** **It is `ΔH₀/U₂²` — a REAL total-ENTHALPY rise.** It is **not**
  `cp·ΔT₀/U₂²` with a constant `cp`, which is what `solver.py:712` computes.
- The Measured column reads **`0.81` — two significant figures.**
- **Table 5's `(±Uncertainty)` column carries a band on `p₀,₃/p₀,₀` (±0.0074), `ṁ_c,in` (±0.1) and
  `η_tt` (±0.011) — AND ON NOTHING ELSE. Work factor has NO stated band at all.** ⇒ the prereg's
  **`± 0.0080` on ψ was never stated by the source.** (This is the same defect `44-…` §12 found in
  `\PRBandHeccCoverage`, in a second place.)

**The reconciliation is exact, using the library's OWN real-gas table (`Air.cp_mean`, Çengel &
Boles) — no new constant:**

```
U₂ = ω·r_te = (21789·π/30)·0.21581 m                        = 492.4220 m/s
cp(288.15 K)                = 1005.00 J/(kg K)   →  ψ = 0.8012   → rounds to 0.80   (the library's)
cp_mean(288.15 → 481.45 K)  = 1012.71 J/(kg K)   →  ψ = 0.8073   → rounds to 0.81 ✅ (Braunscheidel's)
```

**Cross-check:** the ΔT₀ implied by NASA's rounded `0.81` on a real-gas footing is **193.94 K**,
against the directly-measured **193.3 K** — a gap of **0.64 K, INSIDE the ±1.89 K (2σ) band.**

> ### ✅ **THEY WERE NEVER INCONSISTENT — THEY WERE NEVER THE SAME QUANTITY.**
> The 1.1 % is **0.77 % of real-gas `cp` plus 2-s.f. rounding.** **The experiment uses
> ΔT₀ = 193.3 ± 1.89 K and only that** — the primary measurand, a thermocouple reading, not a
> derived, rounded, real-gas-dependent ratio. The inversion runs on `cp·ΔT₀` in the library's own
> constant-`cp` frame, **consistently on both sides of the balance.**

**⚠️ AND IT RETRACTS `45-jansen-skinfriction-fix.md` §5.1.** That document announced *"ψ crossed
INTO its band — 1.85× → **0.34× (inside it)**"*, by comparing the model's **constant-cp** ψ =
0.8127 against NASA's **real-gas** 0.8100. **That is exactly the apples-to-oranges D3 diagnoses.**
Like-for-like, on ΔT₀ (the measurand):

```
model ΔT₀    = 0.8127 · 492.4220² / 1005.0  =  196.09 K
measured ΔT₀ =                                193.30 ± 1.89 K (2σ)
work error   = +1.44 %  vs a 2σ band of ±0.98 %  =  1.48× the band   ← STILL OUTSIDE
```

> ### **ψ DID NOT CROSS INTO ITS BAND. IT SITS AT 1.48× IT, NOT 0.34×.** `45-…` §5.1 is **RETRACTED.**
> The *direction* of that claim was right (1.85× → 1.48×); the *conclusion* was not.
> `docs/paper/01-uncertainty.md` and `\PsiMeasHecc = 0.8100` compare a constant-`cp` model ψ to a
> real-gas measured ψ and **understate the work error by ~1.1 pp.** **OPEN** — the fix belongs in
> the generator (`my_scripts/paper_numbers_tex.py`), not in a generated file.
>
> **This retraction makes the model look WORSE than we had just claimed, and we report it anyway.**
> *(ψ is not evidence in either direction — `21-prereg.md` §2 rule 2 — so nothing in the paper's
> falsification turns on it. What turns on it is our honesty about a number we got wrong yesterday.)*

---

## 3. ⭐ F3 — **THE ANSWER. REPORTED FIRST, FROM THE MEASURED DATA, WITH NO MODEL SWAP.**

> **THE QUESTION: does `σ_inv − σ_Wiesner` flip sign with machine class — splitter-free Eckardt
> versus splittered HECC/CC3 — as Harrison, Lou & Key (2021) report?**

| machine | class | ΔT₀ [K] | Δh_par / work | **σ_inv** | ±band | σ_Wiesner | **σ_inv − σ_W** | predicted sign | **agrees?** |
|---|---|---|---|---|---|---|---|---|---|
| **Eckardt O** | splitter-free | 77.19 *(derived)* | 1.49 % | **0.8889** | ±0.0316 | 0.8772 | **+0.0117** | **+** | ✅ **YES** |
| **NASA HECC** | splittered | **193.30** *(measured)* | 5.70 % | **0.8950** | ±0.0078 | 0.9066 | **−0.0116** | **−** | ✅ **YES** |
| **NASA CC3** | splittered | 167.33 *(digitized)* | 10.21 % | **0.8140** | ±0.0180 | 0.9259 | **−0.1118** | **−** | ✅ **YES** |

### **⇒ F3 does NOT fire. THE SIGN FLIP IS REAL, ON ALL THREE MACHINES, EXACTLY AS PRE-REGISTERED.**

**Harrison's mechanism IS present in our data.** Wiesner **under**-predicts the slip factor on the
splitter-free machine and **over**-predicts it on both splittered machines. **We predicted the sign
of all three before we computed any of them, and we got 3 out of 3.**

**And the direction is the one that would ROTATE the map, not merely shift it.** Applying the
inverted σ would push **Eckardt UP** (it is 2.73 % *low*) and **HECC and CC3 DOWN** (they are
2.05 % and 15.52 % *high*). **Every machine moves toward its measurement.** That is precisely the
machine-class-dependent rotation `44-…` §5 predicted **no slip model could produce** — and it is
present **in the measured data.**

> ### 🛑 **AND THAT IS WHERE THE GOOD NEWS STOPS. THREE THINGS KILL IT, AND WE FOUND ALL THREE.**

**(i) It is near-tautological on the work axis.** `σ_inv` is *constructed* so that Euler + parasitic
work reproduces the measured ΔT₀. **A model handed σ_inv reproduces the measured work BY
CONSTRUCTION.** It is not independent evidence that slip is the mechanism; it is a restatement of
the work error in slip's units. `44-…` §6a declared this ("**σ_inv is SEMI-MEASURED, NOT THE
TRUTH**") before it was convenient to.

**(ii) On Eckardt — the ONLY machine that can refute argument (b) — the effect is INSIDE ITS OWN
BAND.** See §4.

**(iii) CC3's σ_inv (0.8140) is not credible as a slip factor at all.** It sits **0.11 below every
published correlation** (Wiesner 0.926, Stanitz 0.934, Qiu 0.940). **No slip model in the
literature produces 0.81 at Z = 30.** And CC3's **parasitic fraction is 10.21 % of the work —
nearly double HECC's 5.70 %.** *That number is far more likely reading CC3's unconstrained
parasitic budget, or its twice-digitized data, than its slip factor.* **CC3's −0.1118 is
therefore counted as a SIGN and never as a MAGNITUDE**, consistent with `01-uncertainty.md` rule 2
(a digitized band can never buy a PASS).

---

## 4. ⭐ F4 FIRES — and it is the whole result

**The honest parasitic subtraction, which `44-…` §6a pre-committed to *before it knew what it
would cost*:**

| machine | σ_inv **without** parasitic subtraction | σ_inv **with** it (honest) | **the cost** | σ_Wiesner |
|---|---|---|---|---|
| **Eckardt O** | **0.9023** | **0.8889** | **−0.0135** | **0.8772** |
| NASA HECC | 0.9406 | 0.8950 | −0.0456 | 0.9066 |
| NASA CC3 | 0.8850 | 0.8140 | −0.0710 | 0.9259 |

> ### **LOOK AT ECKARDT'S "no par" COLUMN: 0.9023.**
> **`21-prereg.md` §12 — the hand-calculation that LAUNCHED this entire experiment — reported
> σ ≈ 0.90–0.91 for Eckardt. It did NOT subtract the parasitic work.** **We have just reproduced
> that number exactly, and then shown what it becomes when the parasitic work is subtracted:
> 0.8889.** The residual gap to Wiesner is **+0.0117 — 0.37× Eckardt's own ±0.0316 band.**

**F4, as written in `44-…` §7c, verbatim:** *"The signs in §6c are confirmed but the effect
vanishes under the honest parasitic subtraction — σ_inv(Eckardt) lands within the inversion band
of σ_Wiesner. Then the §12 result was a **parasitic-budget artefact**, not slip, and this whole
document was chasing the wrong term. ⇒ **H_null. Reported as the headline.**"*

### **⇒ F4 FIRES. ⇒ OUTCOME O2. ⇒ H_null. This is the headline, and it is being reported as one.**

**And it is worse than "we cannot tell", because we can say *why* we cannot tell.** Eckardt's
±0.0316 band is **not** a digitization artefact — it is his **±3.5 % velocity channel**
(TM-75232 Table 5.1), because **Eckardt never measured a temperature**: his ΔT₀ is *derived*
from the equation of moments using his own laser traverse. **`44-…` §6b said this before the run:**
*"±3.5 % on σ_inv is the SAME SIZE as the 2.5 % effect we are looking for ⇒ Eckardt's σ_inv may be
INCAPABLE of resolving the question."* **It was. It is. We said so first, and then we measured it.**

**The B2 sensitivity makes the non-separability concrete.** B2 was *refuted* — Daily's `0.25` is a
unit conversion, the code was right — but the row was kept anyway, because it shows how much of
σ_inv rides on the parasitic budget. **Scaling the parasitic work ×4 moves Eckardt's σ_inv by
−0.0404 — 1.3× its entire measurement band, and 3.5× the effect we are hunting.**

> ## **THE SLIP CHANNEL AND THE PARASITIC CHANNEL ARE NOT SEPARABLE ON ECKARDT. That is the finding.**
> It is not a failure to find an effect. **It is the discovery that this machine cannot answer the
> question we asked it** — and that the number we had been treating as slip evidence (§12's
> 0.90–0.91) was **the parasitic budget wearing slip's clothes.**

**⚠️ AND THE ANCHOR SAYS SOMETHING THE PREREG DID NOT ASK FOR.** On **HECC** — the *only*
directly-measured ΔT₀ in the matrix — the slip error **IS resolved**: `|−0.0116| / 0.0078 =
**1.49× the band**, i.e. **OUTSIDE** it. **On the one machine whose work we actually measured,
Wiesner demonstrably over-predicts σ.** *A slip error exists, it is real, and it is resolvable —
just not on the machine whose sign decides argument (b).*

---

## 5. THE SWEEP (SECONDARY) — and it produced nothing, exactly as §8 warned it might

| model | Eckardt | HECC | CC3 | **SPREAD** | |
|---|---|---|---|---|---|
| **Wiesner (CONTROL)** | −2.73 | +2.05 | +15.52 | **18.25 pp** | shipped default |
| **Busemann** | — | — | — | — | **DROPPED: bit-identical to Wiesner** (D1, asserted bit-for-bit on σ *and* PR) |
| **Stanitz** | **−0.92** | +4.40 | ⛔ **INADMISSIBLE** | **N/A** | **cannot form a 3-machine spread** |
| **Qiu** | −4.73 | +5.11 | +18.24 | **22.97 pp** | **WORSE than the control** |

### **⇒ F1 FIRES. Not one model clears X = 9.13 pp. THE BEST ADMISSIBLE SPREAD IS THE CONTROL'S OWN 18.25 pp.**

**No implemented slip model improves on the shipped one.** Qiu makes it **worse** (+4.7 pp). Stanitz
**cannot be scored**. §7a's **clause 3 fails for every model, including Wiesner** — no model's σ
lands within the inversion band of σ_inv on all three machines. **F2 does not fire only because the
"best" model IS the control, which by definition trades nothing.**

> ### ⛔ **AND D2's CONSEQUENCE FIRED, EXACTLY AS `45a` SAID IT WOULD, BEFORE THE RUN.**
> **Stanitz takes Eckardt from −2.73 % to −0.92 %** — the largest single-machine improvement in the
> table, on the machine that matters, from a model that is **inside its stated range there** and
> **derived for exactly that blade class** (radial, β₂b = 0°). **And it is INADMISSIBLE on CC3**
> (β₂b = −50°, 5° outside its own published limit).
>
> **STANITZ CANNOT CLEAR X — NOT BECAUSE IT FAILS, BUT BECAUSE IT MAY NOT LEGALLY BE CARRIED TO THE
> MACHINE THAT WOULD TEST IT.** The model best placed to test H_slip is the model this experiment
> is not allowed to run. **That is a finding about the experiment's REACH, and it was written down
> before the number existed** precisely so it could never be mistaken for an excuse constructed
> after one. **We did not extrapolate a 1952 correlation 5° past its stated limit to complete a
> table.**
>
> **And note what §8's trap would have had us say here: "Stanitz is the best of the three."** It
> **is** — on Eckardt. **A MODEL CHOSEN BECAUSE IT FITS IS NOT EVIDENCE. IT IS THE FIT.** Stanitz's
> σ (0.9010) does **not** match Eckardt's honest σ_inv (0.8889) — it matches the **un-subtracted**
> 0.9023. **It is right for the wrong reason: it agrees with the number that contains the parasitic
> budget.** Clause 3 exists to catch exactly this, and it caught it.

**A mis-prediction we own:** the amplification factor `A = dln(PR)/dln(σ)` came out **0.68 / 1.34 /
1.52** (Eckardt / HECC / CC3), against a pre-registered **[0.8, 1.3]**. **All three are outside the
predicted range** (all remain inside the [0.5, 2.0] "the probe is wrong" bracket, so the probe
stands). **σ has *more* leverage on the splittered high-PR machines and *less* on Eckardt than we
predicted.** Reported, not buried.

---

## 6. THE VERDICT, AGAINST EACH PRE-REGISTERED FALSIFIER

| | criterion | **result** |
|---|---|---|
| **F3** | σ_inv − σ_W does **not** flip sign with machine class | **does NOT fire.** Signs **+ / − / −**, **3 of 3 as predicted.** Harrison's mechanism **is** in our data. |
| **F4** | the sign flip is confirmed but **dies under the honest parasitic subtraction** | 🛑 **FIRES.** Eckardt: **+0.0117 vs ±0.0316 band → WITHIN.** ⇒ **H_null.** |
| **F1** | no model brings the spread below **X = 9.13 pp** | 🛑 **FIRES.** Best admissible = **the control, 18.25 pp.** Qiu 22.97. Stanitz N/A. |
| **F2** | the best model trades machines | does not fire — **only because the best model IS the control.** |
| **§7a** | all three clauses | **no model passes any clause.** Clause 3 fails **for every model, Wiesner included.** |
| **§9a** | **withdraw argument (b) iff σ_inv(Eckardt) > σ_W by more than the band** | **does NOT fire.** +0.0117 < ±0.0316. |

## **OUTCOME: O2 — H_null.** *(`44-…` §9, committed in advance.)*

**Neither H_slip nor H_structural won.** The measured slip shows the mechanism; the measurement
cannot resolve it on the machine that decides; and no implemented model captures it. **The
experiment's own third hypothesis — the one `44-…` §3 said "this document works hardest to make
visible, because it is the outcome a result-shaped narrative would quietly discard" — is what
happened.** It is not being discarded.

---

## 7. ⭐ WHAT THIS MEANS FOR **ARGUMENT (b)** — IN THE PAPER AND IN COMPANION C3

### 7.1 Argument (b) is **NOT WITHDRAWN**. It **MUST BE NARROWED**. Here is exactly how.

**§9a did not fire.** By the criterion agreed before the number existed, **argument (b) survives.**
**We do not withdraw it, and we will not pretend to a bolder result than we have.**

**But it cannot stand as written**, because the pre-registered test was passed **by virtue of
Eckardt's measurement band, not by the absence of the effect.** The point estimate **has the right
sign** (+0.0117, a **+1.3 % relative** under-prediction of σ on the low machine). To keep saying
*"no repair can lift the low machine"* on that evidence is **an argument from ignorance**: we did
not show there is no non-loss repair with the right sign — **we showed we cannot resolve one.**

**THE SENTENCE IN THE PAPER, AS IT STANDS:**

> *"every repair we can think of is a **missing internal loss**, which is non-negative and can only
> push predicted pressure **DOWN**, so no added loss term lifts the low machine back up."*

**THE REPLACEMENT SENTENCE — this is the exact text:**

> *"Every repair **within the loss set** is a missing internal loss, which is non-negative and can
> only push predicted pressure **down**, so no added loss term lifts the low machine back up.
> **A work-input repair is not so constrained, and we tested one.** The slip factor inverted from
> the measured work does carry the sign that would lift the low machine
> (**σ_inv − σ_Wiesner = +0.0117 on Eckardt**), and its sign flips with machine class on all three
> rigs, as Harrison, Lou & Key (2021) report. **But on Eckardt that difference is 0.37× the
> machine's own ±0.0316 inversion band, and it is not separable from the impeller's unconstrained
> parasitic budget:** subtracting the parasitic work honestly moves σ_inv from **0.9023 to 0.8889**
> — most of the way onto Wiesner's **0.8772**. **We therefore cannot exclude a non-loss repair of
> the right sign on the low machine.** What we can report is that **no implemented slip model
> supplies one**: on a single frozen coefficient set, Wiesner, Busemann (which is Wiesner) and Qiu
> leave the spread at or above the control's **18.25 pp**, and Stanitz — the one model derived for
> Eckardt's blade class — **may not legally be carried to CC3** and so cannot be scored at all."*

**What that costs us, stated plainly:** the paper **loses** the word *"every"* and the claim that
the repair space is **closed**. It **keeps** the falsification, which rests on **leg (a) — the sign
split** — and on the fact that **no available model closes the gap**. **Leg (b) becomes a statement
about the LOSS SET, not about the space of all repairs.** *That is a weaker claim, it is the true
one, and it was agreed in `44-…` §9a before the number existed.*

**⚠️ AND ONE MORE THING THE PAPER MUST NOW SAY, BECAUSE IT IS A POSITIVE RESULT AND IT IS OURS:**
**on the anchor machine — HECC, the only directly-measured ΔT₀ in the matrix — the slip error IS
resolved** (−0.0116, **1.49× the band**). **Wiesner demonstrably over-predicts σ on HECC.** A
work-input error in this model is **not hypothetical**; it is measured. It simply does not point
where leg (b) needs it to point.

### 7.2 Companion **C3** (the sign-split companion — `my_scripts/figures/fig_c3_sign_split.py`)

**C3 gains a second sign split, and a warning that it may be the same one.**

1. **ADD:** the inverted-slip sign map (**+0.0117 / −0.0116 / −0.1118**) — it is a **second,
   independent channel** in which Eckardt separates from {HECC, CC3}, and it is **3-for-3 against a
   pre-registered prediction.** That is worth reporting on its own terms.
2. **🛑 C3 MUST NOT CLAIM THE SLIP SIGN FLIP CORROBORATES THE PR SIGN SPLIT.** `44-…` §11 is
   binding: **machine class, Mach number, loading AND Aungier's PR ≤ 3.5 validity range are all
   confounded** across these three machines — **every one of them separates {Eckardt} from
   {HECC, CC3}**, and **the in-range machine is the one carrying the negative sign.** Two channels
   ordered by the same confound are **one observation, not two.** Presenting them as mutual
   corroboration would be the single most tempting error available here, and C3 must say so
   explicitly.
3. **ADD the resolution asymmetry**, because it is the honest bit: the flip is **resolved on HECC**
   (1.49× band), **UNRESOLVED on Eckardt** (0.37× band), and **not a credible slip magnitude on
   CC3** (σ_inv = 0.814 sits 0.11 **below every published correlation**, with a parasitic fraction
   of **10.2 %** — it is far more likely reading the parasitic budget or the digitization).
4. **ADD the acquisition this needs**, unchanged from `44-…` §11: **a FOURTH machine — splitter-free
   AND high-PR, or splittered AND low-PR. We do not hold one.** Until we do, **no re-analysis of
   these three machines can separate slip from machine class from Mach number from validity range.**

---

## 8. WHAT IS NOT PERMITTED, AND WAS NOT DONE

- **NOTHING WAS ADOPTED.** `WiesnerSlip` remains the shipped default. No coefficient was touched.
  The `slip=` seam was the only thing the probe changed (`dataclasses.replace`, on a frozen `Stage`).
- **NO MODEL WAS PICKED BECAUSE IT FIT.** Stanitz fits Eckardt best and is reported as
  **inadmissible on the matrix and right for the wrong reason** (§5).
- **Stanitz was not carried to CC3.** The guard fired; the cell **was not computed**, not
  computed-then-hidden.
- **ψ was never cited as evidence** — in either direction, including in D3, where it cost us a claim.
- **CC3 bought no PASS.** It never can.

---

## 9. OPEN, HANDED BACK

| # | item | where |
|---|---|---|
| **1** | **`\PsiMeasHecc = 0.8100` and `01-uncertainty.md` compare a constant-`cp` model ψ against NASA's real-gas `ΔH₀/U₂²`**, understating the work error by ~1.1 pp (it is **1.48× its band, not 0.34×**). **`45-…` §5.1 is retracted.** Fix belongs in `my_scripts/paper_numbers_tex.py`. | **OPEN** |
| **2** | **`\PRBandHeccCoverage = 95%` is asserted as "STATED by Braunscheidel Table 5". Table 5 states no coverage factor** — and, now confirmed from the rendered page, **states no band on work factor at all.** (`44-…` §12, unchanged.) | **OPEN** |
| **3** | The pre-registered amplification range **A ∈ [0.8, 1.3]** was **wrong on all three machines** (0.68 / 1.34 / 1.52). Any future prereg quoting it must re-derive it. | **NOTED** |
| **4** | **The fourth machine.** Splitter-free AND high-PR, or splittered AND low-PR. **The confound cannot be broken without one.** | **THE ACQUISITION** |
