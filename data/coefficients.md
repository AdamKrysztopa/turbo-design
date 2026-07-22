# Coefficient ledger — `turbodesign/centrifugal/`

**Mandated by `docs/PHYSICS-RULES.md`:** *"If a coefficient is changed from its published value, it goes in
`data/coefficients.md` with a justification and the cases it was validated against."* and
*"One coefficient set. All machines. No per-machine retuning."*

Compiled 2026-07-11 against the working tree (branch `feat/nasa-hecc`). Every number below was
read from the code, not from a summary, and every load-bearing claim was re-run.

---

## 🛑 2026-07-12 — **E-R11: THE ADOPTION. THE FREEZE IS BROKEN DELIBERATELY, WITH PI SIGN-OFF.**

**Pre-registered BEFORE any counterfactual existed:** `docs/centrifugal/41-prereg-adoption.md`
(commit `a8c2afb`). **Result:** `docs/centrifugal/42-r11-result.md`. **Primaries:**
`40-aungier-primary-result.md` (Aungier 1995, HELD), `43-oh-primary-result.md` (Oh 1997, HELD).

**Three primary-sourced corrections adopted. NOTHING WAS TUNED. No coefficient was fitted; two of
the three make the model WORSE against the measurement, and they are adopted anyway.**

| | change | primary authority | free parameters added |
|---|---|---|---|
| **C1** | `ImpellerMixingAungier`: tangential moved from **inlet `U1`** → **exit `U2 − Vt2`** | **Aungier (1995) Eq. (26)** prints a **bare `W_u`, NO station subscript**, in an all-station-2 equation. Kovář's `W_u1ξ` is **an addition, not a transcription** | **0** |
| **C2** | `ImpellerLeakageAungier`: **× U₂** (was dimensionally m/s) | **TWO primaries agree:** Aungier (1995) **Eq. (10)** and **Oh (1997) Table 6**. **Debt D6 CLOSED.** | **0** |
| **C3** | **`f_c`**, the head-loss/compressibility correction — **NEW, was entirely ABSENT** | **Aungier (1995) Eqs. (31)–(33).** `LossSet.apply_head_loss_correction`, default **True** on `OhLossSet` | **0** — computed from state |

### The numbers that moved

| machine | frozen (pre-E-R11) | **ADOPTED (C1+C2+C3)** | C1+C2 only (f_c off) |
|---|---|---|---|
| **Eckardt Rotor O** | −4.51 % | **−2.02 %** | −1.68 % |
| **NASA HECC** | +5.30 % | **+5.50 %** | +7.23 % |
| **NASA CC3** | +19.24 % | **+19.09 %** | +20.86 % |

**SIGNS INTACT. H_doctrine SURVIVES.** `f_c` = **1.1198 (Eckardt) / 1.2883 (HECC) / 1.2859 (CC3)** at the decisive points — **>1 everywhere,
and markedly LOWEST on the low-Mach, in-range machine**, exactly as Aungier's text requires.
*(These are DESIGN-POINT values. `f_c` varies with flow — on HECC it falls to 1.2562 at 70 % flow.)*

### The blob is re-pinned. Deliberately, not quietly.

**The new blob is recorded in `docs/BLOCKED.md` §5, NOT here** — a file cannot state its own
`git hash-object` (writing the hash in would change the hash). *That is not a nitpick: it is the
same class of self-reference that let a "verified" transcription be verified against itself.*

The pre-adoption **CONTROL** is recoverable at commit **`af7088c`** (blob `47a5a94f…`), and every
pre-E-R11 number in the paper is reported against it. ⚠️ **`OhLossSet(apply_head_loss_correction=False)`
reproduces C1+C2 ONLY — it does NOT restore the old mixing station or the broken leakage term.**
There is deliberately **no runtime switch** that resurrects a formula the primaries have refuted.

### ⚠️ THE ASSUMPTION IN C3, STATED WHERE IT IS MADE

Aungier's Eq. (33) applies `f_c` to *"the various loss coefficients **presented in this paper**."*
**Our set is a HYBRID** — Oh + Aungier + Jansen + Coppage + Conrad — **that no published paper ever
validated as a set** (Oh's own nine terms contain **no choke and no entrance-diffusion loss**, and
his mixing loss is **Johnston & Dean's**, not Aungier's). Applying `f_c` to it rests on the argument
that Aungier's critique is of the **FORMULATION** — adiabatic head losses imposed at the tip — and
not of his particular correlations; Oh's terms share that formulation exactly. **THAT ARGUMENT IS
OURS, NOT AUNGIER'S. It is an assumption and it is reported as one.**

### ⭐ AND WHAT THE ADOPTION EXPOSED — **read this before trusting the internal budget**

**C1 ANNIHILATES the mixing loss:** `dh_mix` falls **2769 → 2.15** (Eckardt), **1735 → 0.54** (HECC),
**1198 → 0.00** (CC3) J/kg. At the station Aungier's own equation implies, the term is
**structurally near-zero for any attached impeller** and can fire **only** through the `D_eq > 2`
stall branch. **The ELEVENTH "term that cannot fire" — and this one is in the CANON, not in our code.**

**With it gone, HECC's internal budget is:**

| term | J/kg | share |
|---|---|---|
| **`ImpellerBladeLoadingCoppage`** | **3402** | **~67 %** |
| `ImpellerSkinFrictionJansen` | 898 | 18 % |
| `ImpellerClearanceJansen` | 875 | 17 % |
| `ImpellerEntranceDiffusionAungier` | 248 | 5 % |
| `ImpellerIncidenceConrad` | 61 | 1 % |
| `ImpellerMixingAungier` | **0.5** | **0.01 %** |

> # 🛑 THE MODEL'S LARGEST INTERNAL LOSS — TWO-THIRDS OF THE BUDGET — IS COPPAGE'S `0.05`.
> ### AND COPPAGE DISOWNS THE EXPRESSION IT COMES FROM.
> **WADC TR 55-257, p.11, VERBATIM:** *"In the cases of the **diffusion and blade loading loss**, and the
> recirculation loss, **experimental results were too meager to be of much assistance. The expressions
> for these losses can only be regarded as hypotheses.**"*
>
> ⚠️ **SCOPE, EXACTLY — DO NOT OVERQUOTE HIM:** he disowns **the EXPRESSIONS for TWO losses**, not *"his
> coefficients"* as a class, and he explicitly defends **disk friction and skin friction** as *"already
> well-established."* **Blade loading IS one of the two he names — the claim STANDS.**
>
> **The coefficient (Eq. 2.34, p.16: `Δq_DBL = 0.050·Δ²`) is introduced with *"based on AiResearch
> experience"* and carries NO data, NO figure, NO range, NO uncertainty.**
>
> **The single most load-bearing number in the internal budget rests on an expression its own author
> called a hypothesis, fitted to data he called "too meager to be of much assistance."**

### DEBT D6 — **CLOSED**

`ImpellerLeakageAungier` was knowingly shipped **dimensionally broken (m/s, not J/kg)** under one
instruction: *"DO NOT GUESS THE MISSING FACTOR."* **That instruction was right.** The old docstring
named `× Ucl` *"the structurally obvious candidate"* — **it was the WRONG one.** Both restore J/kg;
only `× U₂` is the physics, and they differ by ~an order of magnitude (U₂ = 492.4 m/s on HECC).

> **DIMENSIONAL ANALYSIS DOES NOT DETERMINE A MISSING FACTOR.** Two different velocities restore the
> units; only one is the physics. **And the source was on our shelf the whole time** — Oh (1997)
> **Table 6**, the paper the loss set is *named after*, already cited in the same file for **eight
> other terms**. *A shelf is not a search.*

---

## 📚 2026-07-12 — **THE PROVENANCE SWEEP (E5). FOUR MORE CITATION DEFECTS.**

**Every citation below was checked against `research/papers/`.**

| # | the citation as we carried it | the truth | action |
|---|---|---|---|
| **P1** | *"Aungier (2000) **via Kovář et al. 2021**"* — the mixing loss, the `D_eq` threshold, `Z_exit` | ✅ **THE PRIMARY IS NOW HELD: Aungier (1995), ASME J. Turbomach. 117(3):360–366.** | **Promote to a DIRECT citation.** And **Kovář's `W_u1ξ` is NOT in Aungier** — it is an addition. **Kovář is no longer an authority for this equation; he is a DATAPOINT ABOUT TRANSCRIPTION.** |
| **P2** | *"Oh, Yoon & Chung (1997)"* — cited for eight terms | ✅ **HELD — and his Table 6 carried the correct leakage `×U₂` ALL ALONG.** | **Cite Oh Table 6 DIRECTLY for leakage** (with Aungier Eq. 10). *We cited this paper for eight terms and never read the ninth.* |
| **P3** | 🛑 **"Jansen (1967)"**, implicitly **NASA SP-304** | 🛑 **IT IS NOT IN SP-304.** SP-304's only Jansen paper is a **BLADE-DESIGN method**, not a loss set. The loss paper is **IMechE, *Internal Aerodynamics (Turbomachinery)*, 1970, pp. 133–146 — LCCN 72180515, NO DOI.** ⚠️ **The universally-cited year "1967" may itself be wrong.** | **STILL NOT HELD** (ILL only). **Skin friction + clearance — TWO OF THE THREE SURVIVING INTERNAL TERMS — rest on a paper nobody here has seen, under a citation the literature mis-attributes.** Keep `# UNVERIFIED`. |
| **P4** | 🛑 **"Aungier and Cassin (2003)"**, via Harrison (2020) | 🛑 **APPEARS CORRUPT — Crossref has ZERO authors named Cassin on any compressor work.** | **DO NOT PROPAGATE.** Harrison **IS HELD** — read what he actually printed. |

### ✅ RETIRED FROM `BLOCKED.md` — **ELEVEN PAPERS IT CALLED "NOT HELD" WERE ON THE SHELF**

Aungier 1995, Oh 1997, Coppage 1956, Wiesner 1967, Daily & Nece 1960, Lieblein **RM E53D01** *and*
**RM E57A28**, Carter 1950, Kosuge 1982, Pampreen 1981, Rodgers 1964, Meroni 2018.
**A stale blocker register is worse than none: it tells the next person not to look.**

**Still genuinely blocked:** **Aungier (2000) the BOOK** — *the ONE open question: Güllü cites the
BOOK and prints the MERIDIONAL form, which the 1995 paper CONTRADICTS. Either he mis-transcribed, or
Aungier CHANGED it between 1995 and 2000.* **WE DO NOT KNOW, AND WE DO NOT GUESS.** — plus
**Jansen (1970)**, **Gambini & Vellini**, **Eckardt Rotor A data**.

### 🛑 AND ONE OF OUR OWN NUMBERS WAS FOLKLORE — **STRUCK**

**"Real inducers run 2–8 % blockage"** carried **NO CITATION ANYWHERE**, and was found *while
searching for a source for it*. **Struck from `02-experiment-register.md`, `STATUS.md`,
`11-blade-angle-discrepancy.md`.** **Nothing sourced replaces it:** the incidence anomaly now stands
on the bare fact that **24.1 %** would be required, **with no comparator at all.** *That is a weaker
statement than the one it replaces, and it is the honest one.*

---

## ⚠️ 2026-07-12 — CITATION CORRECTION, AND THE FROZEN BLOB IS DELIBERATELY RE-PINNED

**Every citation in this file that once read "Zhang et al. 2021" was a FABRICATED ATTRIBUTION.**
The held PDF (`research/papers/kovar_2021_energies-14-8545_loss-model-set.pdf` — **the filename is a legacy
misnomer, kept only because paths are referenced elsewhere**) is:

> **Kovář, P.; Tater, A.; Mačák, P.; Vampola, T.**, *"Searching for the Most Suitable Loss Model Set
> for Subsonic Centrifugal Compressors Using an Improved Method for Off-Design Performance
> Prediction"*, **Energies 2021, 14(24), 8545**, doi:10.3390/en14248545. Czech Technical University
> in Prague.

There is **no Zhang among the authors.** "Zhang" is a *reference inside* that paper (its ref. [17], a
different and **UNHELD** 2019 *Aerospace Science & Technology* paper) — the rival loss set Kovář et
al. benchmark **against**. Whoever catalogued it took the paper's **subject** for its **authorship**.
Root cause: `research/notes/00-sources.md` filed this exact PDF and DOI under the invented author
string *"Zhang, Hu, Šnábl, et al., 2021"*, and ~111 downstream citations inherited it — including the
bibliography line destined for the arXiv submission. **It would have been a fabricated citation in a
published paper.**

**This is the R8 defect class, escalated.** R8 cited a paper *nobody opened*. Here the paper **was**
opened and read correctly — every equation number checks out against the PDF (Eq. 6 Oh split, Eq. 9
Wiesner, Eq. 21 choke, Eqs. 29/32–33 Jansen, Eqs. 43–45 Aungier mixing, Eq. 46 Coppage, Eq. 49 Oh
recirculation, Eqs. 52–53 Daily & Nece, Table 1 Eckardt geometry) — and the **authors were invented
anyway.** Getting the physics right is not evidence that the provenance is right.

### The blob is re-pinned. Deliberately, not quietly.

The frozen set was pinned to blob `2ddced1b98fe10df2b64639c230da8e47ed2000e`. Correcting the
attribution changes this file, hence its blob. **Stated plainly, because a control must never move
silently:**

- **NO COEFFICIENT VALUE CHANGED.** Only citation text.
- `tests/validation/test_frozen_coefficients.py` (120 assertions, ledger==code **both** directions)
  is **green before and after** — it compares *values*, not the file hash. That is the proof.
- All three drivers re-run **bit-identical**: HECC `PR_tt = 4.955847012745787`,
  `ψ = 0.8192631815566565`, `η_poly = 0.8681262704965542`.
- **The blob is a label. The control is the values, and the values are provably untouched.**

---

## ⚠️ 2026-07-12 — E-R3: TWO TRANSCRIPTION DEFECTS REPAIRED. THE FREEZE IS BROKEN DELIBERATELY.

Pre-registered **before** the code was touched: `docs/centrifugal/26-prereg-r3.md` (committed
`c5bfcb2`). Result: `docs/centrifugal/27-r3-result.md`.

**The frozen HECC design point moves. This supersedes every number pinned above.**

| quantity | frozen (pre-E-R3) | **E-R3** | vs NASA |
|---|---|---|---|
| stage `PR_tt` | 4.955847012745787 | **4.932766316914807** | +5.79 % → **+5.30 %** |
| `ψ` | 0.8192631815566565 | **0.8202614768286391** | +1.14 % → +1.27 % |
| `η_poly` (real-gas) | 0.8681262704965542 | **0.8647596926867122** | +1.5 % → +1.1 % |

**The two defects, both CONFIRMED against the source, both REPORTED, neither tuned:**

1. **`ImpellerSkinFrictionJansen`** (`losses.py`) carried a **factor 2.0 that Kovář et al. 2021
   Eq. (29) does not have** — and that its own adjacent `term2` did not have either. **The row below
   declared this transcription "VERBATIM". IT WAS NOT.** Corrected. `d_h` rises, skin friction falls
   **1179.3 → 913.6 J/kg**, and HECC's error moves **+5.79 % → +6.06 %** *in isolation* — **FURTHER
   FROM NASA. The SEVENTH time honest sourcing has done that.**
   ⚠️ *Jansen (1967) is NOT HELD. If it is acquired and DOES carry the 2, this is reversed and the
   reversal is reported.*
2. **`VanelessSpace`** (`diffusion.py`) had **two friction ODEs that disagreed by exactly 2**. The
   **ratio** of the two is `ρV²/(r·Vt)` and is **independent of the C_f convention**, so no C_f could
   make both right: the dissipation line applied **half** the friction the torque line applied.
   Raised to the torque line's convention. HECC **−0.73 %**, CC3 **−1.63 %**, Eckardt **−0.05 %**.

**⭐ H_doctrine SURVIVES (pre-registered prediction P2).** Signs unchanged:
**Eckardt −4.51 % | HECC +5.30 % | CC3 +19.24 %.** The falsification is **not** an artefact of either
defect.

**Blob re-pinned again**, deliberately: `90573fa…` → see `27-r3-result.md`. The freeze guard
(`test_frozen_coefficients.py`, 120 assertions) **stayed green throughout** — neither factor of 2 was
a *ledger coefficient*; both were structural literals, which is exactly why the guard could not catch
them. **That is a finding about the guard, and it is recorded in `27-r3-result.md` §5.**

---

## How to use this file

1. **Any change to a value here requires a written justification and the cases it was
   re-validated against.** Add a row/edit the row; do not change the code silently.
2. **A coefficient tuned to rescue a single case has not fixed anything — it has hidden
   something.** If a value moves and one case goes green, the file must say what happened to the
   *other* cases. If there are no other cases (see §5 — there are not), a coefficient change is
   not evidence of anything at all.
3. `Status` is one of:
   - **VERBATIM** — traceable to a primary source, unchanged.
   - **DERIVED** — computed from primary-source data; the row says how.
   - **UNVERIFIED** — no primary source found for the number itself.
   - **PROXY** — a stand-in for a quantity the model does not carry.
4. A **PHANTOM** tag in Notes means the coefficient *cannot affect the answer at all* in the
   current model — its driving term is identically zero. It is not a validated coefficient; it
   is dead weight with a citation.

---

## 1. The single most leveraged number in the model: `backsweep_deg` — now SETTLED

| Symbol | Value | Status | Primary source | Deviates from published? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `beta2b` (`Impeller.backsweep_deg`, `components.py:52`) | **−36.0°** | **DERIVED from a plot NASA published.** Figure 18 of NASA/CR-2014-218114/REV1 (PDF p. 36) plots *blade angle vs %chord at 5 spans* for this impeller. Digitized at 400 dpi: TE = 31.3 / 32.9 / 35.2 / 38.2 / 42.5° at 0/25/50/75/100 % span. At a **radial** TE, `dA = 2πr·dx` with r constant, so the area-average **is** the plain span-average = **36.0°** | No — this *is* NASA's value, and it confirms NASA's prose band (31.3–42.5 ≈ "32 to 42") | HECC design point + the 20-point speedline | Uncertainty ≈ **±0.5° (raster reading) + ~1° (span-weighting choice) ⇒ ≲2 % on work.** |

**Two superseded values, and why both were wrong.** Keep this history — it is the case study.

| value | status | what it was |
|---|---|---|
| **−37.5°** | **UNSOURCED** | The arithmetic midpoint of NASA's *prose* band (`06-fix-plan.md:107` admits it). It was the **only** value at which the ψ gate passed — which is exactly how it survived. |
| **−32.95°** | **DERIVED, AND WRONG** | Span-average of the camber TE angle from NASA's Appendix C coordinates. **Correct machinery, corrupted input:** the impeller has a **rounded trailing edge** (Fig 17); Appendix C tabulates the as-built *surface loop*, so the loop **wraps the fillet**, and the camber angle **rolls over** in the last ~10 % of chord. The extraction's TE fit window (85–95 % chord) sat **inside** that zone. Error **−2.7° (hub) → −4.8° (shroud)** — a slope-times-lag signature, which is why it grows toward the shroud. |
| **−36.0°** | **MEASURED BY NASA** | Figure 18. It also **confirms our LE angles to ~1°**, which independently **refutes** the rival hypothesis that NASA used a different angle convention — a convention change would have moved the LE too. See `docs/centrifugal/11-blade-angle-discrepancy.md`. |

**Why this row is still first: ψ is a one-parameter family in backsweep, at ≈ 0.0066 ψ/degree.**
Re-measured on the current code (full `OhLossSet`, Wiesner slip, `Z_eff` from true camberline
lengths, throat-derived `le_blade_thickness`, **real-gas** η):

| `backsweep_deg` | ψ | stage PR | η_poly (real-gas) | provenance |
|---|---|---|---|---|
| −32.95 | 0.8427 (+4.0 %) | 5.0012 (+6.8 %) | 0.8538 (−0.2 %) | our extraction — **fillet-corrupted** |
| **−36.00** | **0.8237 (+1.7 %)** | **4.9252 (+5.1 %)** | **0.8610 (+0.7 %)** | **NASA Fig 18 — in use** |
| −37.50 | 0.8125 (+0.3 %) | 4.8653 (+3.9 %) | 0.8638 (+1.0 %) | **unsourced** prose midpoint |

> ### ⚠️ Read that table again before celebrating anything.
>
> **Correcting the geometry to NASA's own published figure made the agreement WORSE, not
> better.** The unsourced −37.5 still gives the best ψ (+0.3 %) *and* the best PR (+3.9 %).
>
> That is not an argument for −37.5. It is the **signature of a compensating error**: −37.5
> bought agreement on ψ by cancelling a structural error elsewhere in the model. With the angle
> pinned to a plot NASA published, that error has nowhere left to hide, and it now shows as a
> **+5.1 % pressure-ratio excess** and a **+1.7 % work excess** at the design point.
>
> The ψ gate (0.81 ± 0.03) **now passes** at −36.0. **That is not a validation.** ψ is precisely
> the one scalar the old unsourced angle was implicitly tuned to. On the same geometry, PR misses
> by +5.1 % and the model chokes **+9 %** high — a *loss-independent* error no coefficient can
> absorb (§8). Passing one constraint of three, after correcting the input the pass depended on,
> proves nothing on its own.

---

## 2. The ~5° discrepancy — **RESOLVED, and it was OUR error**

*(This section previously read "UNRESOLVED — do not tune this away." It is now closed — and it was
closed by finding our own bug, not by choosing a value that validated better.)*

NASA's prose ("32° to 42°") is **confirmed by NASA's own Figure 18** (31.3°–42.5°). The prose was
right. **Our extraction was wrong, at the trailing edge only:**

- The **front 45–85 %** of the camber agrees with Figure 18 to **~1° at every span** — including
  the location and depth of the β minimum. The extraction machinery is sound.
- Inside the TE fillet the two surface angles **diverge violently** (shroud, 98 %m → 99.5 %m:
  surface A collapses 32.4° → 3.1°, surface B climbs 31.8° → 62.9°) — exactly as tabulated points
  wrap a round cap. The mean-of-surfaces camber inherits a **roll-over**: it peaks, then falls back.
- The extraction fitted β over **85–95 % chord** — *inside* that artefact — and returned the
  plateau. **That is the entire 2.7–4.8° deficit.**
- Moving the fit window clear of the fillet (65–88 %M) recovers the hub but overshoots the shroud
  (46.4° vs 42.5°): a *repaired* extraction is good only to ~±3°. **Use Figure 18's digitized
  values directly** — they are ±0.5°.

The old note that NASA's sources disagree with each other (CC3: Kulkarni 50° vs Medic "≈47°")
stands as a caution about NASA's *documents* — but it is **not** what was happening here, and it
must no longer be cited as if it were.

---

## 2b. `le_blade_thickness` — a free knob, caught and pinned

| Symbol | Value | Status | Primary source | Validated against | Notes / risk |
|---|---|---|---|---|---|
| `t_1xi` (`Impeller.le_blade_thickness`, `components.py:102`) | **0.00418982 m** (0.1650 in) | **DERIVED — but the DEFINITION is the number.** Tangential thickness `\|rθ_A − rθ_B\|` between NASA's two tabulated main-blade surfaces, at the **inducer throat** station, on the RMS streamline. `my_scripts/extract_hecc_le_thickness.py` | HECC design point | Implies inlet blockage `Z·t/(πD₁) = 12.3 %`; lifts Conrad's `β_opt` 45.46° → **49.19°**. |

**This was very nearly the fifth free knob.** NASA's blade surfaces **meet at a point** at the
tabulated LE: `t(m=0)` is **exactly 0**, and the blade then thickens like a wedge with **no
plateau** — 0.100 in at 0.5 % chord, 0.124 at 1 %, 0.143 at 2 %, 0.159 at 5 %, 0.169 at 10 %.
So "the LE thickness" **is not a measurement — it is a choice of station.**

And it is a choice **no gate can see** (measured on the corrected model, β₂b = −36.0):

| t₁ station | t₁ (in) | β_opt | design incidence | **Δh_incidence** | ψ | stage PR |
|---|---|---|---|---|---|---|
| 0 % (as tabulated) | 0.0000 | 45.46° | +7.35° | **260 J/kg** | 0.8227 | 4.9121 |
| 0.5 % | 0.1004 | 47.67° | +5.14° | 125 J/kg | 0.8233 | 4.9189 |
| 5 % | 0.1587 | 49.05° | +3.76° | 66 J/kg | 0.8235 | 4.9219 |
| **throat (7.98 %)** | **0.1650** | **49.19°** | **+3.62°** | **61 J/kg** | **0.8235** | **4.9222** |

The incidence loss moves **4.3×** across the station range while ψ moves **0.0008** and PR moves
**0.1 %**. A parameter with a 4× lever on a first-order physical effect and **no signature** in any
quantity the gates constrain is the shape of the four knobs that have already burned this project
(`blockage`, `Z_eff`, `backsweep`, Oh recirculation).

**It is pinned to the inducer throat** — the station where the passage blockage the incoming flow
actually accelerates through is established, and the one near-LE station already located from
NASA's coordinates (the same cut that yields `throat_area = 0.020525`). At the RMS streamline the
throat sits at **7.98 % of meridional chord**; across span it ranges 3.9 % (hub) → 11.4 % (shroud),
so it is genuinely a near-LE station and "LE thickness" is not a misnomer. An independent
fixed-%-chord interpolation to 7.98 % gives 0.1648 in against the script's 0.1650 in — **0.2 %**.

> **The value is not the contribution here. The definition is.** A reviewer can re-derive
> 0.00418982 from NASA's coordinates; nobody could have re-derived a number chosen off a ramp.

---

## 2c. ⚠️ The bug that wiring t₁ exposed — **`Z_eff` used for INLET blockage**

Wiring a real `t₁` for the first time made Conrad's blockage term *load-bearing* for the first
time — and it immediately failed a sanity check. Hand-computing the inlet blockage with the 15
main blades gave **12.3 %**; the model's own loss state reported **21.1 %**.

**`losses.py` was blocking the inlet circumference with `Z_eff = 25.4` — the splitter-aware
effective blade count.** But HECC's splitter leading edge sits at **r = 0.0675 m**, while the
main-blade LE cut is at **r_hub = 0.0380 m**: **at the station where inlet blockage is evaluated,
the splitters are not there.** `Stage.solve` passed the single `Z = Z_eff` into every loss state,
and the incidence model — the only one that uses `Z` for an *inlet* quantity — inherited it.

| | `Z_eff = 25.4` (as shipped) | `Z = 15` (blades that exist at the LE) |
|---|---|---|
| inlet blockage | 21.1 % | **12.3 %** |
| Conrad β_opt | 52.17° | **49.19°** |
| design incidence | **+0.64°** | **+3.62°** |
| Δh_incidence | 2 J/kg | **61 J/kg** |
| incidence minimum | **exactly on the design point** | **+10.6 % above it** |

> **The bug manufactured its own validation.** With `Z_eff`, the impeller came out *shockless at
> its design point* and the long-standing "incidence minimum sits 22 % above design" anomaly
> appeared to be **resolved** — a result that would have been written up as a triumph. It was an
> artefact of counting blades that do not exist at that station.
>
> The anomaly is **not** resolved. A real t₁ reduces it from **+22 % → +10.6 %**; the remaining
> displacement is open, reported, and still unexplained.

Fixed by giving `ImpellerLossState` an explicit **`Z_le`** (main blades only) and a `Z_inlet`
accessor, with `Z` now documented as an **exit/passage** quantity that must never be used at the
inlet. `Z` remains correct at lines 285 / 497 / 552 (diffusion factor, clearance, mixing — all
exit) and 335 (skin friction, a passage average where the splitter genuinely is present).

**Fifth instance of the same failure mode.** A term that is structurally inert cannot be caught
being wrong: `t₁ = 0` made `beta_opt ≡ beta_1b`, so the `Z` in the blockage expression multiplied a
zero and no one could see which blade count it used. The bug became visible the moment — and only
the moment — the term could fire. *A model that returns zero is not conservative; it is untestable.*

---

## 3. Loss coefficients — `turbodesign/centrifugal/losses.py`

Internal losses destroy P₀ and add no work; parasitic losses add work and no pressure
(`docs/PHYSICS-RULES.md` rule 6). Contributions below are at the HECC design point, β₂b = −32.95°,
`OhLossSet()`, re-run 2026-07-11.

### 3.1 Internal

| Symbol | Value | Status | Primary source (author, year, eq.) | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `Cf` (skin friction) `losses.py` | 0.004 | VERBATIM | Galvas, NASA TN D-7487 (1973), "Skin friction loss" | No | HECC DP; contributes **4426.7 J/kg** (was 1213.8 J/kg before the W̄ fix below) | Chosen over CIMdes's UNVERIFIED Blasius-type fit *because* it carries a citation. Constructor-overridable. |
| **Skin-friction form** `Δh = 2·Cf·(L̃/d_h)·W̄²`, **`W̄ = (V₁ₜ + V₂ + W₁ₜ + 2·W₁ₕ + 3·W₂)/8`** `losses.py:ImpellerSkinFrictionJansen` | — | **VERBATIM against OH 1997 Table 6** (the form now in the code) | **Oh, Yoon & Chung (1997), Table 6, p. 336**, row "Skin friction loss" — read from a rendered page image of the primary. Oh attributes it to Jansen; **⚠️ JANSEN (1967) IS NOT HELD, and we do not cite it as our authority.** `d_h` still follows Kovář et al. 2021 Eq. (29) (E-R3 row below). | **YES — CORRECTED (the W̄ fix).** The code previously carried **Kovář et al. 2021 Eq. (33)**, `W̄ = (2W₂ + W₁ₛ − W₁ₕ)/4` — a **byte-faithful transcription of a source that is itself wrong.** It fails on its own terms: **the weights sum to 2 over a denominator of 4**, so with `W₁ₛ = W₁ₕ = W₂ = W` it returns **W/2**. *A mean that does not reproduce a constant is not a mean.* At HECC it returned **103.6 m/s — BELOW the minimum (148.6 m/s) of the velocities it averaged** — and skin friction came out **3.65× low**. Oh's five-term form has weights 1+1+1+2+3 = 8 = the denominator, all positive, and normalises exactly. The "+W₁ₕ" 3-term repair some reviewers proposed was **REJECTED**: it fixes the normalisation but has **no primary behind it**. | HECC `Δh_sf` **1213.8 → 4426.7 J/kg**; W̄ 103.6 → 197.9 m/s. Coupled re-solve, all three machines: **HECC PR err +5.50 % → +2.05 %** (better), **Eckardt −2.02 % → −2.73 %** (WORSE), **CC3 +19.09 % → +15.52 %** (better, still falsified). | **The fix was compelled by the normalisation failure, NOT chosen to improve agreement — and it does not uniformly improve agreement.** The sign split across machines SURVIVES. Frames are Oh's: `V₁ₜ`,`V₂` **ABSOLUTE** (inducer tip / exit), `W₁ₜ`,`W₁ₕ`,`W₂` **RELATIVE**. No prewhirl in this module ⇒ `V₁ₜ = Vm₁` exactly; `V₂ = hypot(Cm₂,Vt₂)`. Full write-up: `docs/centrifugal/45-jansen-skinfriction-fix.md`. Upstream `otac.py` drops the `L/d_h` term entirely — not reused here. |
| Blade-loading coefficient `0.05` `losses.py:420` | 0.05 | VERBATIM | Galvas TN D-7487 (1973), `Δh_BL = 0.05·D_f²·u₃²` | No | HECC DP; **3397.7 J/kg** (post-slice-S2; was 3618.4 J/kg pre-S2 — `D_f` fell, see below) (largest internal term) | — |
| Diffusion factor `D_f` prefactor `K_BL` — **SOURCED, slice S2** `losses.py:_diffusion_factor` | **0.75 (unsplittered) / 0.6 (splittered)** — was an unconditional **0.75** | VERBATIM | Galvas, NASA TN D-7487 (1973), Eq. (B59) + p. 5–6, verbatim: *"a value of 0.75 is used for K_BL for conventional impellers and a value of 0.6 is used for impellers with splitters … A parametric study of calculated diffusion factors with a variation in the number of blades indicated that changing the constant to 0.6 would compensate for the changing solidity near the exit."* FORTRAN: `CONST1=0.75; IF(SPLT.EQ.1) CONST1=0.6` | **Yes, for a splittered machine** — HECC (15+15) now gets 0.6, not the unconditional 0.75 Kovář et al. 2021 hard-wires (Kovář et al.'s two validation machines, Eckardt O/A, have no splitters, so Kovář et al. never needed the branch) | drives blade loading AND recirculation | One number feeding both the largest internal AND the dominant parasitic term — a shared single point of failure (unchanged by this slice). `ImpellerLossState.has_splitters` selects the branch; defaults to `False` (0.75) so a caller that does not set it is UNCHANGED. |
| `Z` inside `D_f` — **SOURCED, slice S2** `losses.py:_diffusion_factor` | **`Z_exit = 30`** (HECC, `n_blades + n_splitters`, INTEGER) — was **`Z_eff = 25.4048`** (fractional) | VERBATIM (definition) | Galvas's own input list: *"Z  number of impeller blades at exit, Z₃"* — a blade **count**. Nowhere in Galvas does a fractional blade count exist inside `D_f`; he *considered* varying Z for splitters and **rejected** it in favour of the `K_BL` constant above | **Yes** — `ImpellerLossState.Z_exit` (new field) is read by `_diffusion_factor` instead of `state.Z` (`Z_eff`) when supplied | HECC DP | **`Z_eff` is UNCHANGED and still correct** for `ImpellerSkinFrictionJansen`'s hydraulic diameter `d_h` and for the slip model's `Z` (§5 below, knob #6, retained at 25.4048) — those are genuinely wetted-area/hydraulic-diameter and slip-passage quantities, not blade *counts*. Only `_diffusion_factor` gets the integer count. `ImpellerLossState.Z_exit` defaults to `None` → falls back to `state.Z`, so an unsplittered impeller (`n_splitters = 0` ⇒ `Z_exit == n_blades == Z_eff`) is **bit-identical** either way (`tests/unit/test_diffusion_factor_provenance.py::test_unsplittered_impeller_is_bit_identical`). |
| **The retired hybrid — what the shipped code actually was** | — | — | — | — | — | Coppage/Galvas's `D_f` formula + the **NO-SPLITTER** constant 0.75, applied **unconditionally** + Aungier's **fractional** `Z_eff`, borrowed from a **DIFFERENT** loss framework (wetted area / hydraulic diameter — see `Impeller.Z_eff`'s own docstring, which is about loss-length correlations, not blade loading). **This combination appears in no source at all.** It survived because Kovář et al. 2021 (this loss set's other primary citation) validated only against unsplittered machines, where the branch never fires and `Z_eff == n_blades` anyway. |
| **Bracket sensitivity — full coupled re-solves, `D_f`'s own `(Z, K_BL)` only, all other `Z_eff`-driven physics (slip, inlet blockage, skin-friction `d_h`) held fixed** | see right | — | — | — | stage PR (vs NASA 4.6847), post-slice-S1 baseline | `Z=15, K=0.75`: PR +6.18% · `Z=25.405 (Z_eff), K=0.75` (**old**): PR +6.58% · `Z=30, K=0.75`: PR +6.68% · `Z=15, K=0.6`: PR +6.43% · `Z=25.405, K=0.6`: PR +6.74% · **`Z=30, K=0.6` (sourced, adopted)**: PR +6.82%. **The whole defensible bracket spans PR +6.18 %→+6.82 % — 0.64 percentage points** (adjacent single-coefficient step, old→sourced: **+0.24 points**, matching the pre-registered prediction, `docs/centrifugal/15-experiments-prereg.md` E4). Against a model that is already **6–7 points high**, no point in this bracket, and no choice of `(Z, K_BL)` inside it, closes the gap. **This axis is PROVEN not to be the cause — the change is about provenance, not about closing the gap.** |
| `Z` inside Jansen clearance and Aungier mixing — **CLOSED, R9** (`docs/centrifugal/20-review-fixes.md`) `losses.py` (`ImpellerClearanceJansen.delta_h`, `ImpellerMixingAungier.delta_h`) | **`Z_exit = 30`** (HECC, `n_blades + n_splitters`, INTEGER) — was **`Z_eff = 25.4048`** (fractional) | VERBATIM (definition) | Jansen (1967)/Kovář et al. 2021 Eq. (37) and Aungier (2000)/Kovář et al. 2021 Eqs. (43)-(45) both specify a blade **count** at the impeller exit, not a wetted-length fraction | **Yes** — both classes now read `state.Z_exit` (falls back to `state.Z` when `None`, so an unsplittered impeller is **bit-identical**, same pattern as `_diffusion_factor`'s slice-S2 fix above) | HECC DP | **The SEVENTH cross-station instance** (docs/PHYSICS-RULES.md): 30 physical blades (15 main + 15 splitters) exist at the exit; `Z_eff` is Aungier's wetted-length construct for hydraulic diameter/wetted area, a category error when a loss model asks for a blade **count**. An earlier audit (slice S2, row above) blessed these two as *"exit — legal"* but left the *value* wrong — deferred at the time to keep S2's `D_f` effect separable, not because the physics was defensible. **PRE-REGISTERED: Jansen clearance ~sqrt(1/Z) ⇒ 947→~871 J/kg (−8%); mixing's `ΔW=2πD₂Cu₂/(Z·L̃)` ⇒ ×0.847.** **MEASURED:** clearance 947.0726→**871.6625 J/kg (−7.96%)**, matching the prereg; mixing 1722.5463→**1725.3591 J/kg (+0.16%)** — the prereg's 1/Z reasoning applies only to the `dW` sub-term, and at this operating point (`D_eq>2`) `Δh_mix` depends on `dW` only through `W_max=(W1xi+W2+dW)/2`, a small perturbation on a sum dominated by `W1xi+W2` — an 18% swing in `dW` barely moves the squared difference. Both are INTERNAL, so less loss ⇒ higher delivered pressure ⇒ stage PR rose **+5.67%→+5.75%** (NOT the pre-registered ~+5.9% — the mixing term's near-null response is why the combined move undershot). Reported, not tuned. |
| Jansen clearance coefficient `0.6` `losses.py:470` | 0.6 | VERBATIM | Jansen (1967); Kovář et al. 2021 Eq. (37); confirmed by CIMdes, `radcomp/impeller.py:98`, Yang, Liu & Zhao 2023 *Machines* 11(1):118 Eq. (8) (citation corrected — previously "Li 2023", slice S0 §0) — **four independent confirmations** | No | HECC DP; **971 J/kg** | Uses the *trial isentropic* ρ₂ to avoid circularity (documented, `ImpellerLossState` docstring). |
| Mixing: `0.5`, Lieblein `D_eq = 2` threshold `losses.py` | 0.5, 2.0 | ⭐ **`0.5` VERBATIM. `D_eq = 2` is NOT "VERIFIED" — IT IS A CALCULATION CHOICE, DOWNGRADED E-R11/E5.** | ⭐ **PRIMARY NOW HELD: Aungier (1995) Eq. (26)** — *no longer "via Kovář"*. **The station is CORRECTED (E-R11 C1).** For `D_eq = 2`, Aungier writes: *"The blade stall limit of Lieblein (D_eq = 2) **has been found to be appropriate for impellers also**"* — **an assertion, not a measurement.** And **Lieblein's own word is "TAKEN"**: *"stall was **TAKEN** to occur at 2.0 … **considerably larger values** [occur]"*. His data is a **low-speed 2-D AXIAL cascade at Re = 2–4.5×10⁵**, applied here to a **RADIAL impeller's mixing loss**. 🛑 **The ATTRIBUTION is right; the CHARACTERISATION was wrong.** ⚠️ **Eckardt's decisive point has now CROSSED it: D_eq = 2.0364 (was 1.9986).** | **Model substitution, not a coefficient change:** Oh 1997's literal choice is Johnston & Dean (1966), which needs a two-zone jet/wake split this single-zone code cannot supply. The catalog's own guidance: *"If you are single-zone, prefer 7b"* | **Eckardt 2.15 / HECC 0.54 / CC3 0.00 J/kg** *(was 2769 / 1735 / 1198)* | ⭐ **THE CORRECT STATION ANNIHILATES THIS TERM** (E-R11 C1). It is **structurally near-zero for any attached impeller** and fires **only** through the `D_eq > 2` stall branch — **the 11th "term that cannot fire", and this one is IN THE CANON.** Also a documented deviation from the literal Oh set (his mixing loss is **Johnston & Dean's**, which needs a two-zone jet/wake split this single-zone code cannot supply). |
| `A₂ = 2πr₂b₂·(1−blockage2)` inside mixing `losses.py` (`ImpellerMixingAungier.delta_h`) — **CLOSED, slice S4** | — | was PROXY, now reads `Impeller.blockage` | — | **Yes** — `ImpellerLossState.blockage2` (new field) is now populated at BOTH `Stage.solve` construction sites | HECC DP: mixing loss now uses the SAME blocked area (0.015837) the velocity triangle uses | **The exact decoupling `12-model-as-implemented.md` §7.4 predicted.** Before this slice, `ImpellerLossState` did not carry the impeller's configured blockage at all, so this loss computed its area as the UNBLOCKED `2πr₂b₂` while `Stage.solve`'s own velocity triangle (`te_geom.with_blockage(self.impeller.blockage)`) already used the BLOCKED one — two different areas for the same station, the instant `blockage != 0.0`. Bit-identical at `blockage2 = 0.0` (the field default and the pre-slice behaviour; `tests/unit/test_exit_blockage.py::test_zero_blockage_is_bit_identical`, verified both at the unit level and against a full `Stage.solve`). |

### 3.1a Exit (TE) metal blockage — NEW, slice S4 (docs/centrifugal/17-tdd-plan.md)

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `Impeller.blockage` (HECC) `components.py:54` | **0.015837** (was 0.0) | **DERIVED — GEOMETRY, per-machine, NOT a coefficient** | NASA/CR-2014-218114/REV1 Appendix C, Tables C.3–C.13 (main blade) and C.14–C.24 (splitter blade). `B_geom = (Z_main·t_main,TE + Z_splitter·t_splitter,TE) / (2πr2)` = `(15·0.032200 + 15·0.024164) / (2π·8.4965)` [inches] = **0.015837**. `my_scripts/extract_hecc_te_blockage.py` | No — this IS the geometry (solid blade metal at the exit plane), not an empirical fit | HECC design point | **SOLID METAL, not the aerodynamic blockage killed below §5.** Both blade rows (15 main + 15 splitter) reach the TE and both have nonzero TANGENTIAL thickness there — exactly the same physics already accepted for the vaned diffuser's `blockage=0.031` (`my_scripts/hecc_stage.py`, TE thicknesses 0.0900 in main / 0.0192 in splitter). Derived by the SAME method already accepted for the LE thickness `t1` (§2b): tangential thickness `|r·θ_pressure − r·θ_suction|`, which NASA tabulates directly as `r·θ` (inches) — **no `cos β` factor**, because the thickness is already measured in the tangential direction. |
| **Station choice — the SAME lever `t1` has** | 100% chord: 0.0158; 99%: 0.0736; 98%: 0.0935 | ADOPTED: 100% (true exit plane) | — | — | — | NASA's tabulated main/splitter surfaces close to a near-point at the TE (main blade tangential thickness: 0.0322 in at 100% chord, 0.1381 in at 99%, 0.1714 in at 98% — span-averaged; splitter: 0.0242 / 0.1240 / 0.1613 in). A **>5× lever** between 100% and 98% chord — "the TE thickness" is a STATION CHOICE, exactly like `t1`, not a raw measurement. **100% (the exit plane) is adopted because there is no metal downstream of r2** — the same reasoning that pinned `t1` to the inducer throat (the station where the physical quantity the correction represents is actually established), not because of what it does to the answer. The 98%/99% values are recorded so the lever is visible, not so a different one could be picked. |
| **Independent read (the `t1` standard: ~1%)** | linear-interpolation (adopted): B = 0.01584; local-quadratic cross-check: B = 0.01579 | agreement: **0.32%** | — | — | — | Both methods interpolate each blade surface's cumulative-arc-length table (`extract_hecc_le_thickness._surface_arcs`, reused, not reimplemented) at the SAME common-chord target station, differing only in the local numerical method (2-point linear vs 3-point Lagrange quadratic) — a genuinely different, independently-coded read of the same tables. A cruder first attempt (nearest tabulated row, no interpolation) was tried and rejected: it disagreed by 4–9%, because the two blade surfaces converge NON-linearly at the TE (one surface's `r·θ` curve nearly plateaus while the other keeps rising) — a discrete nearest-point read is a cruder estimator exactly where curvature is highest, not evidence the adopted number is wrong. |
| **Effect on the design point** | ψ 0.8259 (+1.96%) → 0.8190 (+1.11%); stage PR 4.9914 (+6.55%) → 4.9798 (+6.30%) | — | — | — | — | **Pre-registered: ψ ≈ −0.27 pt, PR ≈ −0.36 pt.** Measured: PR moved **−0.25 pt** (close to prereg); ψ moved **−0.85 pt** — about 3× the predicted magnitude, though in the SAME direction (both toward NASA's measurement). Reported, not adjusted to match the prereg. **The MECHANISM is §3.1b below — and it is NOT the one commit `4cb610e` and this row originally stated.** |
| `L_z` closure `2·r₂·(0.014 + 0.023·r₂/r1h + 1.58·φ)` and `L̃` `losses.py:_axial_length_Lz, _camberline_length` | 0.014, 0.023, 1.58, π/4 | **SUPERSEDED BY MEASUREMENT, slice S1 — retained only as a fallback** | Gambini & Vellini, *Turbomachinery: Fundamentals, Selection and Preliminary Design*, Springer (2021), Ch. 6 — book is **paywalled**; equation number **UNVERIFIED** | Used ONLY when `Impeller.l_blade_m` is not supplied | **Debt D4, CLOSED for HECC.** HECC now supplies measured lengths (see the two new rows below), so this closure is never reached in the HECC fixtures. It remains the fallback for a machine whose geometry is unknown — and its FORMULA is now fixed (next row), so a future caller without measured geometry no longer gets the 12.5× bug. |
| ⚠️ **The 12.5× transcription bug — FIXED, slice S1** (found during the §0 lineage search; docs/centrifugal/17-tdd-plan.md) | shipped: `phi = Vm1/U1 = 0.759`; fixed: `phi_t = ((r1s/r2)² − (r1h/r2)²)·(Vm1/U2) = 0.0608` | **WAS WRONG, NOW CORRECTED** | Source's third term is the **GLOBAL** flow coefficient `1.58·(dt²−dh²)·(C1m/U2)` — dimensionally consistent (and numerically 0.0608 for HECC) if `dt`,`dh` are the NORMALIZED diameter ratios `D1s/D2`, `D1h/D2` (Whitfield & Baines-style notation); the shipped `phi = Vm1/U1` was the LE, not global, flow coefficient — **12.5× too large** | `L_z`: 0.580 m (shipped, BUG) → **0.104 m (fixed)**, vs NASA's true hub LE→TE axial extent of 0.162 m — the shipped code believed the impeller (`D2 = 0.432 m`) was longer than it is wide; `test_Lz_cannot_exceed_the_impeller_diameter` (`tests/unit/test_camberline_length.py`) pins this | The formula is corrected IN PLACE — `phi = Vm1/U1` is UNREACHABLE from any code path now (`_axial_length_Lz`). Re-solved with each `L̃` (skin friction only, holding everything else fixed): `L̃ = 0.522 m` (shipped, BUG) → `Δh_sf = 2580 J/kg` → ψ 0.8235, PR 4.9222 (+5.07%); `L̃ = 0.237875 m` (MEASURED camberline arc, NOW IN USE) → `1160 J/kg` → ψ 0.8292, PR 4.9930 (+6.58%). **The bug was masking 1.2–1.7 points of the PR error** — correcting it makes agreement WORSE, not better (same pattern as backsweep §1 and slip §5). |
| **`Impeller.l_blade_m` — through-blade (camberline) length, NEW slice S1** | **0.237875 m** (HECC) | **MEASURED** | Direct numerical integration of the true 3-D camberline arc, `ds = sqrt(dm² + (r·dθ)²)`, along each of the 11 main-blade sections of NASA Appendix C (Tables C.3–C.13), span-averaged. Re-derivable via `my_scripts/extract_hecc_blade_angles.py`. **It needs no blade angle at all — it is the geometry.** | HECC design point | Feeds `ImpellerSkinFrictionJansen` and `ImpellerMixingAungier` via `ImpellerLossState.L_blade`. **IDENTIFICATION marked `# UNVERIFIED` against Jansen (1967) primary** (not held): that Jansen's `Cf` acts over the *along-blade* length is an inference from the closure's structure, not a citation to Jansen's own definition. |
| ⚠️ **The value this row NEARLY carried — a SIXTH cross-station bug, caught** | rejected: **0.292395 m** (+23%) | **REJECTED** | `l_main_m / mean(cos(beta1b_deg))` | — | `beta1b` is the **INDUCER LEADING-EDGE** metal angle (45.46°). This divides the **whole blade's** meridional length by the cosine of the angle at **ONE STATION** — and HECC's blade is S-shaped, so β is nowhere near its LE value over most of the chord (NASA Fig 18: a mid-chord minimum near 14–20°, where cos β ≈ 0.95, not 0.70). **Same failure mode as `Z_eff` at the inlet, `A_th := A1`, and the shaft-centerline `Z_eff`.** It was very nearly adopted **because it reproduced a rough `L_m/⟨cos β⟩` figure quoted in the slice-S1 plan — i.e. it agreed with an estimate made the same crude way. Agreeing with your own estimate is not validation.** Guarded by `test_blade_length_is_the_measured_arc_not_the_LE_angle_projection`. |
| **Per-consumer length assignment — the crux of slice S1** | — | — | — | — | Before S1, ONE closure (`_camberline_length`, i.e. `L̃`) fed THREE consumers that structurally want TWO different quantities: skin friction and mixing want the **through-blade** length (`L_blade`); leakage wants the **meridional** length (`L_meridional`) — a genuinely different quantity, always `L_meridional ≤ L_blade`. `ImpellerLossState` now carries both as separate fields, threaded from `Impeller.l_blade_m` / `Impeller.l_main_m` at BOTH `solver.py` `ImpellerLossState` construction sites. `tests/unit/test_camberline_length.py::test_leakage_uses_the_meridional_length` guards the wiring — by source inspection, not by numeric effect, because Aungier's leakage closure is analytically INVARIANT to the value of `Lm` (see the `Lm := L̃` row below). |
| `f_inc` (Conrad incidence) `losses.py:391` | 0.6 | VERBATIM | Conrad (1979); Kovář et al. 2021 Eq. (13), "commonly 0.6" | No | HECC DP: **~5 J/kg at design** (small BY DESIGN — the inducer is twisted to match the flow there); grows off-design, and **it is what makes η roll over on the surge side** | **NO LONGER A PHANTOM (item 5e).** It used to return **exactly 0.0 at every operating point**, because with no blade-metal-angle field `beta_opt := beta_1xi` ⇒ `W* ≡ 0`. β₁b (45.46°, RMS) and `t_1xi` (§2b) are now both supplied. ⚠️ Its magnitude is set by the `t_1xi` **station choice** — see §2b, a 65× lever. |
| Choke: `0.05`, 7th power, onset scale `10`, threshold `1.1` `losses.py:614-618` | as printed | VERBATIM (values) | Aungier (2000) via Kovář et al. 2021 Eqs. (19)-(21) | **Ratio INVERTED vs the catalog's literal transcription** (`losses.py:545-562`): the literal form fires deep subsonic (x = +6.5, Δh ≈ 5.5e7 J/kg at HECC — an obvious blow-up); the reciprocal matches the source's own prose. | ~0 at design (correctly — the machine is not choked there); **it is what collapses the map on the choke side** | **NO LONGER A PHANTOM (debt D5 closed).** A real throat now exists (0.020525 m², from Appendix C). ⚠️ **Wiring it exposed a DIMENSIONAL BUG IN OUR OWN CODE**: the shipped form returned `W·(0.05x + x⁷)/2`, i.e. **m/s, not J/kg — the square was missing.** It survived because `A_th := A1` made it structurally zero: **a loss that cannot fire cannot be caught being wrong.** |
| Choke: `Cr = sqrt(A1·sin(β1ξ)/Ath)` `losses.py` (`ImpellerChokeAungier.delta_h`) — **FIXED, R7** | `sqrt(...)`, as printed | **VERBATIM (Eq. 21) — RESTORED** | Kovář et al. 2021 Eq. (21), verified against the HELD PDF `research/papers/kovar_2021_energies-14-8545_loss-model-set.pdf`: `Cr = √(A1 sin(β1ξ)/Ath)` | **The square root had been DROPPED** — the previous row's "No published NUMBER changed" was true of the four scalar coefficients but NOT of this structural term; corrected here. Not a coefficient change, a restored operator | ✅ **0.0 at every point, mdot = 3.45→5.82 kg/s (0.01 kg/s steps), both before and after restoring the √** | **INERT on HECC at every achievable flow.** The inducer-throat choke criterion (`x>0`) never crosses zero anywhere the solver can reach: the **diffuser** row chokes first, at mdot=5.83 kg/s ("the row is CHOKED at this state"), before the inducer-throat solve's own criterion would (`inducer_choke_mdot` ≈ 5.864 kg/s, §3.1 above — unreachable, upstream already halted). **A term that never fires still cannot be caught being wrong** — this project's central methodology finding, restated: restoring the √ is verified output-invariant on every HECC case (ψ/PR bit-identical), which is expected of an inert term, not evidence the transcription defect didn't matter. |
| **The 5.44→5.82 kg/s dead band — documented here, R7** | — | — | — | — | Entrance-diffusion loss (`ImpellerEntranceDiffusionAungier`) falls to 0 by its own `W1xi>Wth` sign guard between mdot=5.40 (3.31 J/kg) and 5.50 (0.00 J/kg); choke is 0.0 across the whole swept range | **Verified NOT a double count**: the guard and the choke term never overlap (choke is 0 even where entrance-diffusion is still nonzero, below 5.44 kg/s) — but from ≈5.44/5.50 kg/s up to the highest solvable flow (5.82 kg/s) HECC's inducer contributes **zero loss of any kind** (incidence still fires; skin friction/clearance/mixing are downstream-station losses and unaffected) while total internal loss keeps falling smoothly (7471→6209 J/kg over the full 4.93→5.82 kg/s sweep) — a **dead band in the inducer's own loss physics that no test previously named.** |
| Entrance diffusion: `0.4` `losses.py` (`ImpellerEntranceDiffusionAungier`) | 0.4 | **VERBATIM (value) / LIVE, slice S3** (was PHANTOM) | Aungier (2000) via Kovář et al. 2021 Eqs. (22)-(24) | No | HECC DP: **248.3 J/kg** (was 0.0 J/kg pre-S3) | **NO LONGER A PHANTOM (debt D5 closed, entrance-diffusion half).** `Wth` now comes from `throat_relative_velocity` (continuity + rothalpy + isentropic, solved on `A_th = 0.020525 m²`), same subsonic-branch bisection discipline as `solve_vm_from_continuity`. **R8 (`docs/centrifugal/20-review-fixes.md`): the specific citation "Meroni, Zühlsdorf, Elmegaard & Haglind (2018), *Applied Energy* 232:139-156, Eqs. (3)-(5)" that stood here and in `losses.py` is a PROVENANCE defect, not a physics one — `research/papers/` holds no Meroni PDF or text extraction and no `research/notes/` file mentions it, so specific equation numbers were asserted for a paper never opened (the same docstring correctly marked Kosuge's own primary PAYWALLED/NOT HELD, then cited it *via* the equally-unheld Meroni). The equation numbers are now marked `# UNVERIFIED — paper NOT HELD` in `losses.py` rather than asserted; the physics is untouched and independently verified by this module's own bisection agreeing to 1e-6 with an independently-coded `brentq` solve of the identical system (`tests/unit/test_inducer_throat.py`). **The pre-registered NULL (Δh_edf ≈ 0 at design, `docs/centrifugal/15-experiments-prereg.md` E2) is CONVENTION-SENSITIVE, not cleanly REFUTED** (R11, `docs/centrifugal/20-review-fixes.md` — downgraded from an earlier, too-strong "REFUTED"). Under this codebase's established RMS ("area-representative") blade-speed convention — `state.U1`, the SAME quantity `ImpellerIncidenceConrad`/`ImpellerMixingAungier`/`ImpellerChokeAungier` already read for "W1" — `Wth = 202.3 m/s` vs `W1xi = 230.1 m/s`, a real 27.8 m/s LE→throat deceleration: raw `0.4*(W1xi-Wth)²` = **309.2 J/kg**, net (after the `-Δh_inc` double-count guard) = **248.3 J/kg** at design. Under the ARITHMETIC-MEAN hub/shroud blade-speed convention instead (`U1_mean = 165.4 m/s`, which reproduces the pre-registration's own quoted `Wth=217.4 m/s`/Kosuge=1.33 almost exactly), the identical formula gives raw ≈**9 J/kg**, which the same guard clamps to ≈**0** — the null HOLDS. **The plan's own 200 J/kg refutation bar sits INSIDE this 0–309 J/kg convention band.** The RIGHT convention (RMS) was KEPT — not chosen to manufacture 248.3 J/kg: it is what every OTHER term in this SAME `delta_h` already reads for "W1", and swapping conventions for just this one closure would itself be the cross-station proxy conflation this project keeps finding. **This is the SAME fact commit `4fdb518`/`docs/centrifugal/13-literature-review.md` §1.1 describe as "bad brief velocities"** — the brief's independent check used a mean-radius-like U1, not this codebase's RMS one; `tests/unit/test_inducer_throat.py`'s module docstring is the canonical, fully-worked account (both `13-literature-review.md` and `tests/unit/test_ledger_truth.py` now point here rather than re-deriving it). **What IS robust, convention-independent, and load-bearing:** the OFF-DESIGN growth — 665.7 J/kg at 90% flow, 1155.2 at 80%, 1708.9 at 70% (verified against `tests/unit/test_inducer_throat.py::test_entrance_diffusion_fires_off_design`, still passing) — that is what makes this term load-bearing for the surge-side speedline, not the single convention-sensitive design-point number. Design point moves: ψ 0.8268→0.8259, stage PR 5.0040→**4.9914** (+6.82%→+6.55%, i.e. slightly BETTER — not tuned, a genuine consequence of a previously-dead internal loss finally firing). |
| Entrance-diffusion sign guard: apply `Δh_edf` only when `W1xi > Wth` `losses.py` (`ImpellerEntranceDiffusionAungier.delta_h`) | — | **UNVERIFIED, slice S3** | Kovář et al. 2021 Eq. (22) as printed is unguarded on sign | Yes — an ADDED restriction, not in the transcription | Prevents ~1700 J/kg of spurious loss above design mdot (double-count against `ImpellerChokeAungier`'s already-owned near-choke physics); `tests/unit/test_inducer_throat.py::test_entrance_diffusion_does_not_fire_on_acceleration` | **`# UNVERIFIED` against Aungier's own primary** (Aungier 1995, *J. Turbomach.* 117(3):360-366 — PAYWALLED, NOT HELD): whether Aungier himself restricts the term to `W1xi > Wth` is unknown; this guard is this project's own addition. **FLAGGED, not fixed:** `delta_h` instantiates its own `ImpellerIncidenceConrad()` at the default `f_inc=0.6` for the `− Δh_inc` double-count guard — if a caller ever configures a `LossSet` with a non-default `f_inc`, this guard desynchronizes from the incidence loss actually reported. |
| Kosuge stall criterion `0.5`, `1.75` — cited in `losses.py`'s `kosuge_stall_ratio` docstring, **NOT present as code literals — CORRECTED, freeze audit** | 0.5, 1.75 | **CITED-ONLY diagnostic, slice S3** (was "unimplemented") | Kosuge, Ito & Nakanishi (1982), *ASME J. Eng. Power* 104(4):782-787, via Meroni 2018 / Kovář et al. 2021 Eqs. (23)-(24) | — | HECC DP: `W1s/Wth` = **1.390** (RMS-consistent; reconstructs to 1.330, matching the pre-registered 1.33, under the mean-radius convention above) | **Diagnostic only — NOT wired into any loss.** Kosuge's own primary is PAYWALLED and NOT HELD; the 0.5/1.75 constants are cited via Meroni/Kovář et al., not verified against Kosuge directly. Stall threshold (1.75) crosses at roughly 72% of design flow. **CORRECTED, freeze audit:** this row's own Symbol cell previously read as though `0.5`/`1.75` were code literals living at `losses.py` (`kosuge_stall_ratio`). They are not. The function's entire body is `return state.W1s / throat_relative_velocity(state)` — a raw ratio, no constants of any kind, wired or otherwise. The 0.5 "recovery factor" and the 1.75 stall threshold exist ONLY in the docstring's prose (citing Kosuge via Meroni/Kovář et al.) and are applied, if at all, BY A HUMAN reading the returned ratio and comparing it to 1.75 by eye — not by any code path. The diagnostic status, the citation, and the 1.390/1.330 measurement are otherwise unchanged from slice S3; only the false code-location implication is amended. |
| Inducer choke mass flow (diagnostic) `losses.py` (`inducer_choke_mdot`) | — | **NEW, slice S3, diagnostic only** | Same Meroni 2018 closure, evaluated at `Ma_th = 1` | — | HECC DP: **5.864 kg/s** — an ANALYTIC criterion that is UNREACHABLE in practice (R13, `docs/centrifugal/20-review-fixes.md`, correcting an earlier version of this row that called it "the diffuser-row choke... within ~0.1%, apparently coincidentally" — that was a mislabelling, not a coincidence). **These are TWO DIFFERENT quantities.** The machine's ACTUAL limiting element is the vaned diffuser's own solver, which fails FIRST: `mdot = 5.83 kg/s` raises `"the row is CHOKED at this state"` (`diffusion.py::_vm_at_angle`, R7 above) — on a 0.01 kg/s grid swept from 3.45 kg/s, the last SOLVABLE point is **5.82 kg/s**. The inducer's own analytic criterion (this row, 5.864 kg/s) is never reached because the diffuser halts the sweep 0.03–0.04 kg/s upstream of it — verified directly: re-solving at 5.82 succeeds, at 5.83 fails, on both a 0.01 kg/s grid (3.45→) and `my_scripts/hecc_stage.py`'s own 0.02 kg/s speedline grid (4.60→), which independently lands on the SAME last-solvable point, 5.82 kg/s, and fails at 5.84. | FOR FREE from `throat_relative_velocity`'s own subsonic-branch solve; not wired into any loss or into the reported stage choke flow. **Reconciles the ledger's 5.86 kg/s (this row — the inducer's own unreachable analytic ceiling) against `hecc_stage.py`'s printed 5.82 kg/s (the diffuser row's actual, solver-observed choke point, `hecc_stage.py:280` and `:298-314`)** — one is a diagnostic that never fires, the other is where the model's own solve actually stops. |

### 3.1b The S4 ψ overshoot — the MECHANISM OF RECORD. The first two we wrote down were WRONG.

The number in §3.1a (ψ −0.85 pt against a pre-registered −0.27) has never been in dispute. **The
explanation attached to it has now been invented twice**, and both inventions are refuted by direct
measurement:

- **Commit `4cb610e`'s message**, and the original §3.1a note, and `tests/unit/test_ledger_truth.py`:
  *"the mixing loss's larger `A2`-driven `delta_h` feeds the coupled continuity solve's `Cm2`."*
  **WRONG.** A commit message cannot be edited; **this section is the correction of record.**
- **`docs/centrifugal/20-review-fixes.md` §R2** — this project's OWN review document, which caught the
  first error and then proposed a second one: *"the internal-loss/continuity feedback in `te_residual`
  amplifies `ΔCm₂` by ~2.5× through every internal loss's state response."* **ALSO WRONG.** Measured
  amplification: **1.05×**. Marked REFUTED in that document.

**The measured decomposition** (each step re-solved at the HECC design point, holding everything else
fixed; the mixing loss is un-blocked by forcing `ImpellerLossState.blockage2 = 0.0` while leaving
`Impeller.blockage` — and hence the velocity-triangle area — untouched):

| step | ψ error | Δψ |
|---|---|---|
| S3 baseline, `blockage = 0` everywhere | +1.958 % | — |
| blockage in the velocity-triangle area **alone** (mixing still un-blocked) | +1.090 % | **−0.867 pt — essentially the whole effect** |
| the mixing-`A2` fix **on top** | +1.108 % | **+0.018 pt — OPPOSITE sign, ~2 % of the effect** |

So the `A2` term the old text names contributes ~2 % of the move, **in the wrong direction.**

**Where the −0.867 pt actually comes from.** `ψ = work_actual/U₂² = (work_euler + parasitic_total)/U₂²`
exactly (verified numerically, both channels sum to the total to 4 decimals):

| channel | Δψ | what it is |
|---|---|---|
| Euler (`U₂·Vt₂`) | **−0.275 pt** | the prereg's own first-order chain: `ΔCm₂ = Cm₂·B → ΔVt₂ = ΔCm₂·tan 36° → Δψ`. **The prereg predicted −0.27. It was RIGHT.** |
| **PARASITIC (`parasitic_total`)** | **−0.592 pt** | **the entire overshoot** — `ImpellerRecirculationOh`'s `sinh(3.5·α₂³)`, EXPONENTIAL in the exit swirl angle, responding to the shifted Cm₂/Vt₂ |

**And there is no `ΔCm₂` amplification to speak of.** ΔCm₂ = 1.511 m/s against a naive `Cm₂·B` =
1.436 m/s — **1.05×**. With the internal-loss/continuity coupling switched off entirely (`losses=None`,
so `_internal_losses_at` returns `{}` and `te_residual` is pure continuity), ΔCm₂ = 1.485 m/s —
**1.02×**, and Δψ = **−0.271 pt**, i.e. the prereg's chain reproduced almost exactly with no loss
feedback at all. The ~3.2× total (−0.867 / −0.271) is real, but it does **not** live in `Cm₂`.

**Why this matters beyond bookkeeping — it corroborates two results already in the record, by an
independent route.** Exit blockage reaches ψ *mainly through a PARASITIC channel*, and a parasitic
loss adds **work, not pressure** (`docs/PHYSICS-RULES.md` rule 6) — so it is nearly invisible to PR:

- It independently explains **falsification #4** (`docs/paper/00-INDEX.md` §5.4): ψ needs B ≈ 0.09 while
  PR needs B ≈ 0.18. The two quantities respond to blockage **through different physics**, so no single
  B can satisfy both. The lever is the wrong *shape* — and now we know *why*.
- It agrees with the **parasitic probe** (`docs/paper/00-INDEX.md` §5.2): deleting 90 % of all parasitic
  work moves PR by only 0.2 %. Same rule-6 asymmetry, seen from the other side.

**The methodology finding — this is the point.** *Verify against the source, not against our own
summary* (`docs/paper/00-INDEX.md` §6.5) — **and the summary was ours, again.** Twice now the ψ number
was honest and the physics written down next to it was invented. An explanation is part of the
provenance system: a wrong one propagates into the next reader's reasoning exactly like a wrong
coefficient would.

### 3.1d Every `Z` in this model, and the station it is used at — R9 (docs/centrifugal/20-review-fixes.md)

Seven times now a quantity computed for one station (or one purpose) has been fed to a
consumer that wanted a different one (Z_le at the inlet, Z_exit/has_splitters in `D_f`,
L_blade vs L_meridional, the shaft-centerline proxy, 40 vanes at a 20-vane diffuser
station, a blade length taken from the LE angle, and now this). One table, so the next
one is caught before it ships:

| `Z` value | Meaning | Consumers | Station |
|---|---|---|---|
| `Impeller.Z_eff = 25.4048` (`state.Z`) | Aungier's fractional, **wetted-length** splitter-weighted count (`Z_eff = Z_FB + Z_SB·(L_SB/L_FB)`, §6 below) | `ImpellerSkinFrictionJansen`'s hydraulic diameter `d_h` (genuinely a wetted-perimeter quantity); the slip model's `Z` (§5, knob #6, retained — touching it moves Wiesner's σ 0.906559→0.916825, a SEPARATE deferred question, `8c76c63`) | Wetted-area / hydraulic-diameter quantities only. **Never** a blade count. |
| `Impeller.n_blades = 15` (`state.Z_le` / `state.Z_inlet`) | Main blades only — splitters start downstream (HECC splitter LE at r=0.0675 m vs main-blade LE at r_hub=0.0380 m) | `ImpellerIncidenceConrad`'s inlet blockage | **Inlet** (LE / inducer eye) — the ONE station where splitters are physically absent. |
| `n_blades + n_splitters = 30` (`state.Z_exit`) | Integer blade count, BOTH rows present | `_diffusion_factor` (slice S2); **`ImpellerClearanceJansen`, `ImpellerMixingAungier` (R9, this commit)** | **Exit** (impeller TE) — both blade rows physically reach it. `None` → falls back to `state.Z` (`Z_eff`), so an unsplittered impeller is bit-identical everywhere this is used. |
| `VanedDiffuser` cascade `n_vanes + n_splitters = 40` | Integer vane count, BOTH rows present | deviation (Carter's rule, a TE quantity), friction (wetted-passage `d_h`) | Diffuser **TE** — both vane rows reach it. |
| `VanedDiffuser.Z_eff_loading = 31.6451` | Aungier length-weighted count, diffuser vanes (slice S5); **33.4575 until W3c F1 put both chords on the camberline arc — SUPERSEDED** | diffusion factor / loading loss | Diffuser **LE→TE** span — only 20 (not 40) vanes exist over the first third of the passage (splitter LE at r=0.2488 m). |

### 3.2 Parasitic

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| Daily & Nece `0.25·…/4`, `3.7`, `0.102`, `G^0.1`, `Re^-0.2` `losses.py:717-721` | as printed | VERBATIM | Daily & Nece (1960), ASME J. Basic Eng. 82(1), via Kovář et al. 2021 Eqs. (52)-(53) | No | HECC DP; **1254 J/kg** | ⚠️ **THE "TRANSCRIPTION ARTEFACT" CAVEAT IS WITHDRAWN — IT WAS FALSE.** This row (and the class docstring) used to call the leading `0.25·(…/4)` a *"possible transcription artefact in Kovář et al., reproduced exactly"*. **It is not an artefact; it is a unit conversion, and the code is right.** **Oh, Yoon & Chung (1997), Table 6, p. 336** prints `Δh_df = f_df·ρ̄·**r₂²**·U₂³/(4·ṁ)` — **r₂ SQUARED, not D₂ squared.** Since `D₂² = 4·r₂²`, expressing it over `D₂` costs exactly a factor **1/4**: the `0.25` **IS** the D₂→r₂ conversion, algebraically identical to Oh. Checked numerically: this class returns **1.058× Oh's value**, and the whole residual is Kovář's clearance term inside `Kf`, not the prefactor. **The VERBATIM stamp above is CORRECT and stays.** |
| Daily & Nece transition `Re₂ = 3e4` `losses.py:717` | 3e4 | **UNVERIFIED / disputed** | Kovář et al. 2021: 3e4. radcomp/CIMdes: **3e5** | Literature disagrees with itself | HECC Re₂ ≈ 3e7 — turbulent either way | Immaterial *here*; not resolved. Will matter for a small/low-speed machine. |
| `G` = back-face clearance ratio `losses.py:700` | **0.05** | **UNVERIFIED for this machine** | Daily & Nece tested `G = 0.0127–0.217`; 0.05 is the order-of-magnitude midpoint of that range | **Yes — no measured value exists.** Neither `Impeller` nor `MeridionalPath` carries a back-face cavity | Sensitivity checked numerically: across the ENTIRE Daily & Nece tested range, ψ moves 0.7803 → 0.7819 (≈0.002, ~5% of the gate) | Exponent 0.1 makes this a weak knob. Low risk — but it is still an unmeasured input. |
| Recirculation `8e-5`, `sinh`, `3.5`, cubic `losses.py:798` | as printed | VERBATIM | Oh, Yoon & Chung (1997); Kovář et al. 2021 Eq. (49); confirmed by CIMdes `loss.py::RecirculationLoss` | No | HECC DP: **11 775.2 J/kg = 90.3% of ALL parasitic work** (post-slice-S2: `D_f` fell with the sourced `K_BL`/`Z`, so recirculation FELL too — was 12 411.2 J/kg / 91.3% pre-S2) | ⚠ **THE MODEL'S SECOND-LARGEST RISK — see §4.** Upstream `otac.py:669` double-converts α₂ to radians and silently zeroes this term; not reused here. |
| `alpha2_warn_deg` (tripwire, not physics) `losses.py:774` | 70.0 | **UNVERIFIED — engineering judgement** | **None.** Oh 1997 states no validity range for α₂ | N/A (a guard, not a term) | Fires at the HECC DP (α₂ = 76.3°) | Correctly labelled in-code as *"a tripwire, not a physical limit. Do not cite it as Oh's."* |
| Leakage discharge coefficient `0.816` (= √(2/3)) `losses.py:851` | 0.816 | VERBATIM | Aungier, gap discharge coefficient (notes 02 §6d) | No | HECC DP: **1.9 J/kg = 0.01% of parasitic work** | **Debt D6: BROKEN, RE-OPENED, R1 (`docs/centrifugal/20-review-fixes.md`).** `ImpellerLeakageAungier.delta_h`'s `Δh_lk = mdot_cl*Ucl/(2*mdot)` is dimensionally **m/s, not J/kg** (`docs/PHYSICS-RULES.md` rule 1) — one power of `Ucl` short (confirmed by a scaling argument, `tests/unit/test_camberline_length.py::test_leakage_delta_h_scales_as_a_specific_energy_not_a_velocity`: the term scales as `k**1` under a uniform velocity scaling, where a true J/kg quantity must scale as `k**2`). Its citation ("Aungier via Kovář et al. 2021 §3.1.6") is also **fabricated** — that section contains no leakage equation. So D6 was previously closed as "effectively inert" — **but inert because dimensionally wrong is not the same as inert.** The value (1.9 J/kg, really 1.91 m/s) is UNCHANGED in this commit; only its status is. No fix without Aungier (2000)'s own primary source — do not guess the missing factor. |
| `Lm := L̃` inside leakage — **CLOSED, slice S1** (was `losses.py:845`) | — | **WAS PROXY, NOW `Impeller.l_main_m` DIRECTLY** | `Impeller.l_main_m` = 0.209875 m — already sourced (NASA Appendix C, same value `Z_eff` uses) | No | HECC DP: **1.9 J/kg**, bit-identical to the old proxy's value | **A finding, not just a fix.** `ImpellerLeakageAungier.delta_h`'s own algebra makes `Δh_lk` EXACTLY invariant to `Lm`'s numeric value: `dP_cl ∝ 1/Lm`, `Ucl ∝ Lm^(−1/2)`, `mdot_cl ∝ Lm^(+1/2)`, and their product in `Δh_lk` cancels `Lm` identically (verified analytically and numerically from `Lm` = 0.05 m to 5.0 m — bit-identical 1.914812... J/kg throughout). So closing the proxy changes NOTHING numerically here — it sharpens debt D6 ("effectively inert") into "provably invariant to the very quantity the proxy was about," and it matters for a machine where the cancellation does not hold (not verified to be general — it depends on `Ucl` entering `mdot_cl` linearly and `dP_cl` once inside the sqrt; a different Aungier variant could break it). |
| `b1 := r1s − r1h` `losses.py:844` | — | exact | — | — | — | Genuinely exact geometry, not an approximation. |

### 3.3 Vaned-diffuser cascade (`diffusion.py`) — a claim retracted, slice S0

At the HECC design point the vaned diffuser runs at `Df ~ 1.1` (§ literature review 13, S1.4),
beyond the fitted range of every published cascade correlation. Three places in `diffusion.py`
(the `diffusion_factor` docstring, the `loading_loss` docstring, and the RuntimeWarning fired at
`Df > 0.6`) previously asserted that "Lieblein's wake-thickness law contains `ln(1 − Df)` and is
therefore UNDEFINED at `Df ≥ 1`". **That specific functional-form claim is RETRACTED as
UNVERIFIED** — NACA RM E53D01 (Lieblein, Schwenk & Broderick, 1953) is ✅ **NOW HELD** (`research/papers/lieblein_1953_NACA-RM-E53D01_diffusion-factor.pdf`) — **the `ln(1−Df)` claim can and MUST now be checked against the primary; until it is, the retraction STANDS** —
`research/papers/`, so it could not be checked. What is NOT retracted, because it does not depend
on that form: Lieblein's own data, and every correlation descended from it, stop being fitted
near `Df ~ 0.6` — well short of HECC's 1.1 — so there is no published loss law at this condition
regardless of the exact functional form. The out-of-range warning itself, and its loudness, are
UNCHANGED; only the unverifiable claim inside it was removed.

### 3.4 `Z_eff,vd` — the vaned diffuser's station-dependent vane count, slice S5

**THE BUG.** `VanedDiffuser._cascade` built **ONE** `_Cascade` with `n_vanes = n_vanes +
n_splitters = 40` and used it for **everything**: deviation, incidence, friction, solidity,
diffusion factor. But HECC's diffuser **splitter vane leading edge sits at r = 0.2488 m**, while
the vaned diffuser spans `r3 = 0.23133 m -> r4 = 0.28459 m` — over the **first third** of the
passage only **20** vanes exist, exactly where circulation per vane is largest. Solidity
`sigma = chord/pitch` sits in Lieblein's `Df` **denominator**, so crediting 40 vanes there
**understated** the loading loss.

| Symbol | Value | Status | Primary source | Deviates from published? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `VanedDiffuser.Z_eff_loading` (`diffusion.py`) | **31.6451** (HECC) | **DERIVED** | Same Aungier splitter treatment as `Impeller.Z_eff` (§6), transcribed by Yang, Liu & Zhao 2023, *Machines* 11(1):118, Eq. (1): `Z_eff,vd = n_vanes + n_splitters*(L_splitter/L_main)` | No — same formula, applied one component downstream | HECC design point | `L_main = 0.128920 m` and `L_splitter = 0.075065 m` — the TRUE 3-D CAMBERLINE ARCS (`arc_len_m`, Appendix C Tables C.25/C.26 and C.27/C.28), both from `my_scripts/extract_hecc_vane_angles.py`. ⚠️ **SUPERSEDED at W3c F1 (`f0c8618`): these were the MERIDIONAL chords `0.0532632 m` (2.097 in) and `0.0358396 m` (1.411 in), giving `Z_eff_loading = 33.4575`. `0.0532632 m` is exactly `r4 − r3`.** `chord_m` in `data/hecc/vane_angles.csv` is still the correct MERIDIONAL column; the arc column is the one this ledger row consumes — no change to that script was needed: it already computes and tabulates `chord_m` for the splitter vane row (`data/hecc/vane_angles.csv`) as a byproduct of its existing metal-angle extraction; this slice is the first consumer of that column. Arc ratio `L_splitter/L_main` = 0.58226 (the superseded meridional pair gave 0.67288). Bit-identical to `n_vanes` when `n_splitters <= 0` (no splitter to weight). |
| The station split (which count is used where) | — | — | — | — | — | **DEVIATION** (`_Cascade.exit_flow_angle_deg`, Carter's rule) and **FRICTION** (the hydraulic diameter `d_h` in `VanedDiffuser.solve`) **KEEP `n_vanes + n_splitters = 40`** — both are TRAILING-EDGE / wetted-passage quantities and both blade rows genuinely reach the TE. **LEGAL, UNCHANGED.** Only the **DIFFUSION FACTOR / LOADING LOSS** (an LE→TE quantity, and the splitter is absent over the first third) uses `Z_eff_loading` via a second `_Cascade` view, `VanedDiffuser._cascade_loading`. |
| Fallback (radial-extent proxy, NOT the shipped path) | ~33.4 (was coincidentally close to the then-measured 33.4575; **that coincidence DIED at W3c F1** — the measured value is now 31.6451) | **PROXY — not used for HECC** | `(r4 − splitter_le_r)/(r4 − r3)` | — | — | Present only as a last-resort estimate when chords are not supplied (mirrors `Impeller.Z_eff`'s own fallback discipline). **The coincidence with the measured value is NOT validation** — the measured chords are used for HECC regardless of what the estimate says (rule (a), `docs/centrifugal/17-tdd-plan.md` S5: agreeing with your own estimate is not evidence). |

### 3.4a R10 — friction's `d_h`: opposite conventions, one component apart. **DONE, own commit.**

**THE ASYMMETRY.** Row 315 above KEEPS `n_vanes + n_splitters = 40` for the diffuser's
skin-friction hydraulic diameter `d_h` — a wetted-passage count that does NOT length-weight
for the splitter's partial existence. But one component upstream, `ImpellerSkinFrictionJansen`
(§3, row 189: *"`Z_eff` is UNCHANGED and still correct for `ImpellerSkinFrictionJansen`'s
hydraulic diameter `d_h`... genuinely wetted-area/hydraulic-diameter... quantities"*) uses the
FRACTIONAL, length-weighted `Impeller.Z_eff = 25.4048` for the identical quantity class. **These
are opposite conventions for the same physical quantity, in two components that sit next to
each other** — and both of the CURRENT choices (diffuser: 40, not 33.4575; impeller: 25.4048,
already length-weighted and correct) push in the loss-INCREASING direction relative to their own
component's more literal alternative, which is exactly the asymmetry that hides (R10,
`docs/centrifugal/20-review-fixes.md`).

**THE CONSISTENT CONVENTION.** `d_h` is a wetted-perimeter quantity: it should count the passages
that actually EXIST over the chord in question, length-weighted exactly as `Impeller.Z_eff` and
`VanedDiffuser.Z_eff_loading` already do (same Aungier formula, Yang, Liu & Zhao 2023 Eq. 1).
The impeller's friction `d_h` ALREADY uses this convention (`Z_eff = 25.4048`) — no change
needed there. The diffuser's friction `d_h` does NOT — it uses the un-weighted `n_vanes +
n_splitters = 40` (row 315) instead of its OWN already-computed `Z_eff_loading = 33.4575`,
which exists for exactly this reason but is currently wired only into the loading loss.

**VERIFIED, NOT ASSUMED — this MOVES a number. APPLIED.** Switched `VanedDiffuser`'s friction
`d_h` (`diffusion.py::VanedDiffuser.solve`, the `d_h = ...` block) from `cas.n_vanes` (40) to
`cas_load.n_vanes` (`Z_eff_loading = 33.4575`), holding everything else fixed.

⚠️ **The numbers below were first measured BEFORE R9 (`e10b665`) landed** (baseline ψ
0.8189773721629675, PR 4.950241381101276). **R9 has since moved the baseline** to ψ
0.8192631815566565, PR 4.954036341841492 — the table now reports the RE-MEASUREMENT from that
current baseline, which is what this commit actually applies:

| | ψ | stage PR | diffuser P0 loss |
|---|---|---|---|
| shipped (40, before this commit, post-R9 baseline) | 0.8192631815566565 | **4.954036341841492** | 6.877394% |
| consistent convention (`Z_eff_loading`, this commit) | 0.8192631815566565 (bit-identical) | **4.955847012745787** | 6.843358% |

ψ is BIT-IDENTICAL (the diffuser sits downstream of where ψ is measured — expected, same as
slice S5's own bit-identical-ψ result). Stage PR is **NOT** bit-identical: it rises by
**+0.0018107** (+0.037% of the ratio itself; the overshoot vs NASA's 4.6847 grows from +5.749%
to +5.788%). The diffuser's own total-pressure-loss metric FALLS from 6.877% to 6.843% — further
under NASA's measured 7.168% cap (using 0.325 pt of the 0.86 pt headroom instead of 0.29 pt), so
this does NOT trip the R9-class hard cap, but it is a genuine, non-invariant move in the direction
that makes agreement marginally WORSE — the same pattern as slices S1/S2/S9/R9 (sourcing something
honestly tends to move away from NASA, not toward it). **This is the SIXTH such instance.**

`tests/unit/test_ledger_truth.py`'s `STAGE_PR_AFTER_S5` and `STAGE_ETA_POLY_REALGAS_AFTER_S5`
are re-pinned to 4.955847012745787 and 0.8681262704965542 in this commit (ψ's pin is unchanged,
bit-identical). `tests/unit/test_diffuser_vane_count.py`'s P0-loss assertions (`<= 7.2`, `>
6.320`) both still hold at the new 6.843% value and needed no re-pin.
*(SUPERSEDED as a description of the test, though true as a record of R10: at W3c F1 the
literal `> 6.320` was replaced by a baseline RE-DERIVED from the current geometry, precisely
because 6.320 % was measured at the old MERIDIONAL chord and became a number from a
different machine. All of §3.4a's before/after figures are pre-F1 and are kept as history.)*

**THE HARD CAP — asserted, not hoped.** (The table immediately below restates slice S5's own
loading-loss verification from §3.4, pre-dating R10 and pre-dating R9's baseline shift — it is
kept here only as the methodology record for why `100*(1 − P0_stage_exit/P0_diffuser_inlet)` is
the right metric definition. R10's OWN before/after against the CURRENT baseline is the table
above.) NASA **measured** the diffusion system's total-pressure
loss: **7.17%** (NASA/CR-2014-218114/REV1, Table A.5, design-flow row, "Total pressure loss from
the diffuser to exit" = 7.168 at 10.860 lbm/s corrected — the HECC design point). This is measured
here as `100*(1 − P0_stage_exit/P0_diffuser_inlet)`, i.e. from the vaneless-space exit (== vaned-
diffuser inlet, r3) to the stage exit (post-EGV) — confirmed as the right definition because the
**pre-fix** model reproduces NASA's own accounting almost exactly (6.320% computed vs the "~6.31%"
this slice's brief pre-registered).

| | Df | sigma | diffuser P0 loss | stage PR |
|---|---|---|---|---|
| before (40 vanes everywhere) | 1.078 | 1.314 | 6.320% | 4.9798 (+6.30%) |
| **after (Z_eff,vd = 33.4575 for loading)** | **1.136** | **1.099** | **6.876%** | **4.9502 (+5.67%)** |
| NASA measured cap | — | — | **7.17%** | 4.6847 |

Stage PR fell **0.63 percentage points** (+6.30% → +5.67%), inside the pre-registered `-0.3 to
-1.2 pt` band (`docs/centrifugal/15-experiments-prereg.md` E3). The diffuser P0 loss rose **0.556
points toward the measurement, using 65% of the 0.86-point headroom and leaving ~0.29 points of
the gap open** — the correct outcome per the pre-registration: a **partial** improvement, not a
close. **ψ is bit-identical** (this slice touches only the stationary diffuser, downstream of the
impeller) and **the vane-LE incidence is bit-identical** (-3.854°, unchanged — it is set entirely
by the unchanged 40-vane cascade's `beta_le_deg` and the unchanged vaneless-space exit state, both
independently constrained against NASA's measured ~-4.4° and not touched by this slice).

**If a future change pushes the diffuser P0 loss past ~7.2%, that is an OVERSHOOT FINDING, not a
success** — it would mean a fix is manufacturing a compensating error to absorb the impeller's
excess, the exact pattern that hid the -37.5° backsweep. `tests/unit/test_diffuser_vane_count.py::
test_diffuser_p0_loss_does_not_exceed_the_measurement` asserts the cap.

### 3.5 The diffusion system's own coefficients — ELEVEN OF THEM, AND THE LEDGER HAD NONE OF THEM (found by the freeze audit)

This is what the freeze was for. Rule "No magic numbers — every empirical coefficient cites
its source" (`docs/PHYSICS-RULES.md`) was being ENFORCED ON THE IMPELLER — §3.1/§3.2 above run to dozens
of rows, each with a value, a status, a primary, a risk — AND NOT ON THE DIFFUSER, and nobody
noticed, because no test could see the difference. That is the same failure mode as every
other bug in this project's record (the four root-cause-analysis bugs, R7's dropped
square root, R9's wired `Z`, R10's flipped `d_h` convention): a thing that cannot be checked is
not checked. An exhaustive literal-by-literal audit of `turbodesign/centrifugal/diffusion.py`
(712 lines of this ledger, before this section) found that the strings `"0.005"` and `"0.26"`
occur ZERO times anywhere in it, and `"Carter"` occurs exactly twice — both times as the
CONSUMER of a blade count in a `Z`-bookkeeping row, never once with Carter's own coefficient.
Numbers over adjectives — here are the eleven.

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `carters_deviation`'s `m` `diffusion.py:255` (docstring 236-251) | 0.26 | **UNVERIFIED** (self-marked in code) | Carter, A.D.S. (1950), "The Low Speed Performance of Related Aerofoils in Cascade," ARC CP 29, as tabulated in Dixon & Hall, *Fluid Mechanics and Thermodynamics of Turbomachinery*, 7th ed., Eq. 3.31 / Fig. 3.16 | No — the standard circular-arc value quoted everywhere | Sets the exit flow angle for BOTH `VanedDiffuser` and `ExitGuideVanes` — every downstream diffuser/EGV state depends on it | **THE MOST CONSEQUENTIAL of the eleven.** It is the ONLY deviation rule for both stationary cascades. Neither Carter (1950) nor Dixon & Hall (7th ed.) is held in `research/papers/` — checked (`ls research/papers/`), absent. `m` is properly a function of stagger, read off a chart; 0.26 is one point standing in for a curve. **This is NOT a slip model** (`docs/PHYSICS-RULES.md` rule 7) — Carter's rule is the physically correct choice at ω = 0; the flag here is about provenance, not about the physics being wrong. |
| `VanelessSpace.Cf` `diffusion.py:197` | 0.005 | **UNVERIFIED** | Japikse, *Centrifugal Compressor Design and Performance*, 1996, Ch. 4 (order-of-magnitude cross-check against Aungier's 0.005 for a vaneless space, per the docstring) | No | `Cf = 0.0` exactly recovers `r·Vt = const`, `P0 = const` (tested) | Japikse 1996 is **NOT held** in `research/papers/` — checked. (Only "Qiu, Japikse, Zhao & Anderson 2011" — a different work by a co-author — is held, `qiu_2011_ASME-JTurbo-133_unified-slip-factor.pdf`; not the same citation.) Code already self-marks `# UNVERIFIED against a primary tabulation`. **OPEN QUESTION, not resolved here:** the impeller's own Jansen skin-friction `Cf` is **0.004** (§3.1, row 185) — a *different* value for what is nominally the same smooth-wall skin-friction quantity, one component apart, and nothing in the code sources the difference. |
| `_Cascade.Cf` `diffusion.py:292` | 0.005 | **UNVERIFIED** | No independent citation in `_Cascade`'s own docstring — inherits the vaneless space's Japikse/Aungier order-of-magnitude justification only by numeric reuse | No | Shared base-class default for `VanedDiffuser` and `ExitGuideVanes` | Base-class default; see the four-knobs row below for the full inventory of where this number is independently re-settable. |
| `_Cascade.f_inc` `diffusion.py:293` | 0.6 | **UNVERIFIED / INFERENCE** | None. Code comment: "incidence loss coefficient, same basis as the impeller's Conrad" — `ImpellerIncidenceConrad` (§3.1, row 210), Conrad (1979) via Kovář et al. 2021 Eq. (13), "commonly 0.6" | — | — | Conrad (1979) is a **rotating**-row inducer-incidence correlation. Reusing its coefficient for a **stationary** cascade is an INFERENCE by this codebase, not a citation — Conrad's own primary says nothing about a fixed vaned diffuser or EGV. Flagged, not fixed. |
| The **four** independently-settable `Cf` fields: `VanelessSpace.Cf` (197), `_Cascade.Cf` (292), `VanedDiffuser.Cf` (450), `ExitGuideVanes.Cf` (758) | 0.005 in all four, currently | **UNVERIFIED** (all four route back to the same Japikse/Aungier justification, row above) | — | No | HECC DP — `VanedDiffuser.Cf` feeds the friction term inside the dominant loading-loss iteration (§3.4a) | **FOUR independent knobs holding one value, not one coefficient with four call sites.** `VanedDiffuser`/`ExitGuideVanes` each build their own `_Cascade` internally (`diffusion.py:562-586, 763-770`) from their OWN `Cf` field — nothing in the code keeps the four in sync. Pinning "`Cf = 0.005`" at the freeze pins four separate dataclass fields, not one number. |
| The **three** independently-settable `f_inc` fields: `_Cascade.f_inc` (293), `VanedDiffuser.f_inc` (451), `ExitGuideVanes.f_inc` (759) | 0.6 in all three, currently | **UNVERIFIED / INFERENCE** (row above) | — | — | HECC DP | Same structure as the `Cf` row: three independent dataclass fields, not one coefficient. |
| `_Cascade.loading_loss`'s `0.05` `diffusion.py:383` | 0.05 | **VERBATIM** (held) | Galvas, NASA TN D-7487 (1973), "Blade loading loss," Δh_BL = 0.05·D_f²·u3² — the SAME coefficient already VERBATIM at the impeller (§3.1, row 187, `ImpellerBladeLoadingCoppage`) | **Yes, in APPLICATION, not value** — Galvas wrote this for a ROTATING row (`u3` = blade speed at the diffuser vane's radius); here the cascade's own inlet velocity `V_in` is substituted for `u3`, because a stationary row has no blade speed. The coefficient 0.05 itself is unchanged. | HECC DP — **THE DOMINANT LOSS in the diffusion system**: per `diffusion.py`'s own module docstring, without it the diffusion system destroyed only 1.8% of P0 (5.4 kPa) where it needs ~12%, and stage PR overshot NASA by 13% | §3.3 above discusses this loss only in PROSE (the `Df~1.1` out-of-range warning); this is its first table row. The value is held/VERBATIM; the `V_in`-for-`u3` substitution is this codebase's own extension of Galvas's form to a stationary row and is not itself in Galvas. |
| `_Cascade.loading_loss`'s separation-warning guard, `Df > 0.6` `diffusion.py:364` | 0.6 | **UNVERIFIED** — a GUARD, not a fitted term | Lieblein's own data, and every descendant correlation, stop being fitted near `Df ~ 0.6` (§3.3 above); NACA RM E53D01 (Lieblein, Schwenk & Broderick, 1953) is ✅ **NOW HELD** in `research/papers/` — **re-check this guard against the primary** | N/A — a warn-and-continue guard, not a physics term | Fires at the HECC DP (`Df ~ 1.1`, well past 0.6) | §3.3 discusses the RETRACTED `ln(1-Df)` claim at length but never previously tabulated the 0.6 cutoff itself — this is that row. Per `docs/PHYSICS-RULES.md`: "a correlation outside its fitted range is an error, not an extrapolation. Guard and warn" — this is the guard. It does not by itself validate anything past `Df = 0.6`; nothing published does, at HECC's diffuser operating point. |
| `VanedDiffuser._choke_loss`'s reuse of Aungier's choke constants: 0.05, the 7th power, onset scale 10.0, threshold 1.1 `diffusion.py:591-619` | as printed — bit-identical to the impeller's own copy | **VERBATIM** (held) — same citation as §3.1's `ImpellerChokeAungier` row (line 211) | Aungier (2000) via Kovář et al. 2021 Eqs. (19)-(21) — held, `research/papers/kovar_2021_energies-14-8545_loss-model-set.pdf` | No — same `V²` form (with the same missing-square fix noted in §3.1 already applied), applied at a DIFFERENT station: the diffuser throat, not the inducer throat | HECC DP and speedline sweep | **LOAD-BEARING.** Per this ledger's own R7/R13 rows (§3.1, lines 212/217): the INDUCER's copy of these same four constants is INERT at every achievable HECC flow (3.45→5.82 kg/s swept at 0.01 kg/s) because the vaned diffuser's own solver halts the sweep FIRST, at 5.82 kg/s, before the inducer's own analytic criterion (5.864 kg/s) is ever reached. **This copy — at the diffuser throat — is the one that actually fires and is what collapses the speedline on the choke side for HECC**, and it was the undocumented one, while the inert impeller copy had a full ledger row. |

At the HECC design point (post-slice-S2 numbers; §3.2 above): recirculation **11 775.2 J/kg**,
disc friction **1261.6**, leakage **1.9**. `ImpellerRecirculationOh` is **90.3% of all parasitic
work**, and the entire ψ result rests on it (deleting it moves ψ well below the gate regardless of
the exact figure — the dominance, not the last decimal, is the point).

Its argument is `sinh(3.5·α₂³)` = sinh(8.26) ≈ 1930 — deep in the exponential region, where a
**1° error in α₂ swings the term by ~32%** (`losses.py:753-774` tabulates this). And **α₂ is not
a measurement**: it is a computed output of slip × backsweep × blockage × Cm₂, none of which is
independently validated.

The audit brief lists D7 as *"now fixed"* — **it is not.** `tests/unit/test_loss_set_is_not_vacuous.py`
adds the guard, and the guard **fails**: `test_no_parasitic_loss_dominates` is a `strict=True`
xfail at a 60% threshold (89–91% actual). `test_every_configured_loss_actually_contributes` is
also a strict xfail (three loss models return exactly 0.0 — the phantoms of §3.1). The tests make
the defect *visible and un-ignorable*. They do not remove it. **It has no known resolution in
hand.** `docs/centrifugal/10-two-zone.md` investigated the Japikse two-zone model (fix-plan item
5c) as a candidate fix and its verdict is *"do not implement"*: two-zone mixing is an INTERNAL
loss (destroys pressure, adds no work) while recirculation is PARASITIC (adds work, no pressure);
per PHYSICS-RULES rule 6 an internal model cannot substitute for a parasitic one at any
coefficient value. D7 remains an open, reported defect.

---

## 5. Slip — `turbodesign/centrifugal/slip.py`

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| Wiesner `σ_B = 1 − √cos β₂b / Z^0.7` `slip.py:120` | exponent 0.7 | VERBATIM | Wiesner (1967), via Kovář et al. 2021 Eq. (9) | No | HECC DP (the default slip model in every validation fixture) | The industry-standard fit to Busemann. ⚠️ **But see the Z row below — the number you feed it is a free choice.** |
| **`Z` fed to Wiesner** — **KNOB #6, previously undocumented** | **25.4048** (`Z_eff`) | **UNVERIFIED CHOICE** | **None.** Wiesner (1967) was fitted on impellers with **NO SPLITTERS**. Applying it to a 15 + 15 impeller **requires** choosing a Z, and Wiesner does not tell you which | **A choice was made, silently.** `Z_eff` is a *length-weighted* count whose justification (Aungier / Yang, Liu & Zhao 2023 — citation corrected, §0; previously "Li 2023") is about **loss** correlations — wetted area, hydraulic diameter — **not about slip** | HECC DP | **Worth 5.5 points of ψ and 7.7 of PR.** See below. `my_scripts/hecc_slip_blade_count.py` |

### ⚠️ Knob #6: the slip model's blade count — and the honest value is the worst one

Unlike the parasitic budget (which **cannot move pressure at all** — rule 6; see §4a), `Z_slip` is
**Euler work**, so it moves *every* output:

| Z | σ | ψ | stage PR | η | choke | what this Z means |
|---|---|---|---|---|---|---|
| 15 | 0.8649 | 0.7624 (−5.9 %) | 4.6347 (**−1.1 %**) | 0.8809 (+3.0 %) | 5.48 (+4.6 %) | main blades only — **wrong at the exit** |
| **25.4** | 0.9066 | 0.8235 (+1.7 %) | 4.9222 (+5.1 %) | 0.8609 (+0.7 %) | 5.72 (+9.2 %) | `Z_eff` — **in use** |
| 30 | 0.9168 | 0.8393 (+3.6 %) | 4.9916 (+6.6 %) | 0.8555 (0.0 %) | 5.78 (+10.3 %) | **all blades at the exit — the defensible reading** |
| — | — | **0.8100** | **4.6847** | **0.8553** | **5.24** | **NASA measured** |

1. **No value of Z reconciles the constraints.** Where PR is nearly right (Z = 15), ψ is 5.9 % low.
   Where ψ is right (Z ≈ 23.5, interpolated), PR is still ~4 % high. This is a **third independent
   confirmation that the residual is structural** — and the strongest, because it uses a parameter
   that genuinely *can* move pressure, closing the escape route the recirculation probe left open.

2. **The physically-correct choice is the worst one.** Slip is set by the blade-to-blade passage
   **at the exit**, and both blade rows reach the TE — so **Z = 30** is the defensible reading. It
   makes ψ, PR *and* choke all worse.

> **Same pattern as the Figure-18 backsweep (§1): moving an input toward what the geometry actually
> says pushes the model FURTHER from the measurement. Twice now.** The model's Euler work is
> genuinely too high, and slip is not the escape hatch.

`Z_eff = 25.4` is **RETAINED**. Changing it to 30 would mean adopting a value because of what it
does to the answer — in the *wrong* direction at that. **The point is to report the knob, not to
turn it.**
| Wiesner limiting radius ratio: **`8.16`**, **exponent `3`** `slip.py:123,127` | 8.16, 3 | **UNVERIFIED** | **None.** Wiesner (1967) is paywalled (ASME); only the *existence and shape* of the two-branch behaviour is corroborated (ETC2023-167; Qiu 2011 §3.1) | Unknown | **Never exercised** — `r1_over_r2` defaults to `None`, so the correction is skipped in every current test and driver | **Debt D2.** Inert today, load-bearing near the limiting radius ratio. Verify against Wiesner (1967) / Dixon & Hall §7 / Aungier (2000) before relying on it. |
| Stanitz `0.63` `slip.py:152` | 0.63 | CITED-ONLY (consistent across every secondary source; Stanitz 1952 itself not obtained) | Stanitz (1952) | No | not used in any validation fixture | Validity ≈ −45° ≤ β₂b ≤ +45°. |
| `BusemannSlip` | delegates to Wiesner's basic form `slip.py:179` | PROXY | Busemann (1928) is published as CHARTS only | — | not used | **Debt D4 (fix-plan's numbering):** cosmetic, but say so — this class is not Busemann. |
| Qiu `F`-factor leading **`2`** `slip.py:258` | 2 | **VERBATIM (Appendix) — RESOLVED, slice S0 §0** | Qiu, Japikse, Zhao & Anderson (2011), *J. Turbomachinery* 133(4):041018: the paper's **body (Eq. 6) omits the 2; the Appendix includes it**. This is not a coin flip — the Appendix's own DERIVATION produces the `2` step by step (`OC = R₂[1 − 2·sin(π/Z₂)·sin(π/Z₂+β₂b)·cos β₂b·sin γ₂]`), so the body's Eq. (6) is a **typo**, not an alternative reading | **Confirmed by the primary source's own derivation**, not merely by matching CIMdes (though it does) — this code uses the **2**, reproducing the paper's own Stodola-reduction sanity check | not used in any validation fixture (Wiesner is the default everywhere) | **Debt D3 RESOLVED.** No longer an open discrepancy — the primary source does not actually contradict itself once the Appendix's derivation is followed rather than just its printed line. Bites at slice 9 (speedlines), where Qiu is meant to become the default *because* it varies with operating point. |
| Qiu `Δσ_turn = F·s₂·φ₂·(dβ/dm)₂ / (4·cos β₂b)` `slip.py` (`QiuSlip.sigma`) — **RESOLVED, slice S6** | `s₂ = 2π·r₂/Z` | **VERBATIM (Eq. 10b)** | Qiu, Japikse, Zhao & Anderson (2011), *J. Turbomachinery* 133(4):041018, Eq. (10b); `s` = "pitch at the blade exit; `s = 2πR₂/Z`" (paper's own Nomenclature) | **Formula now VERBATIM** — the proxy this row used to describe is **DELETED, not patched** (see §5a below) | HECC DP, formula-level (§5a) | `dβ/dm` and `r₂` are threaded through the `SlipModel` protocol's `**kw` seam — absorbed and ignored by every OTHER model (`WiesnerSlip`, `StanitzSlip`, `BusemannSlip`), so wiring them into `Stage.solve` is **output-invariant**. Absent `dβ/dm` (the default), `Δσ_turn = 0` — Qiu's own treatment of an unavailable gradient (§3.3), not a fallback formula. |
| `Impeller.dbeta_dm_te` — signed `(dβ/dm)₂` at the TE, NEW slice S6 | **ADOPTED (point): −4.8255 rad/m** (HECC) — **BAND: −4.01 to −4.82 rad/m** across six fillet-clear windows (R12, `docs/centrifugal/20-review-fixes.md`) | **DERIVED — GEOMETRY, per-machine, NOT a coefficient** | NASA/CR-2014-218114/REV1 Appendix C, Tables C.3–C.13. `my_scripts/extract_hecc_blade_angles.py::dbeta_dm_te_estimate` | Yes — see §5a: **disagrees with the plan's own pre-registered −3.5 ± 1.5 rad/m** by ~30% in magnitude (same sign, inside the ±1.5 band) | HECC DP | Least-squares fit of the SIGNED camber angle over the fillet-clear 65–88% chord window, at the RMS streamline (60.8% span, interpolated between the 60%/70% tabulated sections) — same window discipline as the corrected backsweep extraction (§2). Independent 2-point-secant cross-check over the identical window: −4.4779 rad/m (7% lower magnitude, same sign). **The adopted point sits at the EXTREME (most negative) END of its own six-window band** — a point estimate at the edge of its own uncertainty. The SIGN (not the magnitude) is what the falsifiable claim (Qiu §3.2; `test_qiu_slip.py`) depends on, and the sign never changes across any window. `WiesnerSlip` (the shipped default everywhere) ignores this field entirely, so recording the band is output-INVARIANT. |

### 5a. Slice S6 — Qiu's real dβ/dm: the proxy is deleted, and Qiu is still NOT adopted

**THE DEFECT, restated.** `QiuSlip.sigma`'s `Δσ_turn` used to substitute `F·φ₂·tan(β₂b)/4`
for Qiu's actual Eq. (10b) term. That proxy is driven by the (positive) **magnitude** of
backsweep, not by the blade's real turning rate, and for HECC's S-shaped blade (NASA Fig.
18: `|β|` has a mid-chord minimum and **rises** toward the TE) it has the **wrong sign**:
Qiu §3.2, verbatim, *"if the blade angle decreases toward the impeller exit, dβ/dm < 0, …
causes the slip factor to increase with the exit flow coefficient."* HECC's real,
**signed** `(dβ/dm)₂` (this codebase's `β₂b` convention — negative for backsweep) is
**negative**, so σ must **rise** with φ₂; the proxy made it **fall**. Its `σ = 0.8842–0.8854`
landing near the "wanted" ≈0.89 was a **compensating error**, not agreement — exactly why
it is **deleted outright, with no fallback**, rather than sign-corrected in place.

**THE DERIVATION.** `my_scripts/extract_hecc_blade_angles.py::dbeta_dm_te_estimate` fits the
signed camber angle β(m) over the **65–88% chord window** — clear of the TE fillet that
corrupted the last ~10% of chord and produced the wrong −32.95° backsweep extraction (§2;
`docs/centrifugal/11-blade-angle-discrepancy.md`) — at the RMS streamline (60.8% span,
interpolated between the 60%/70% tabulated sections, the same streamline `beta1b`/`t1` are
evaluated on). **Adopted: −4.8255 rad/m** (least-squares fit). **Cross-checked** by an
independent 2-point secant over the identical window: **−4.4779 rad/m** (7% lower
magnitude, same sign — comparable rigor to this project's other independent-read
cross-checks). **Window sensitivity** (span-averaged, six window choices from 55–80% to
75–88% chord, all clear of the fillet): **−4.01 to −4.82 rad/m** — the sign never changes.

**R12 (`docs/centrifugal/20-review-fixes.md`): the adopted −4.8255 rad/m sits at the EXTREME
(most negative) end of this six-window band, and is 7% above the independent secant estimate
(−4.4779).** Recorded here as a BAND, not just the point, precisely because a point estimate
sitting at the edge of its own uncertainty is a knob waiting to happen. **`WiesnerSlip` (the
shipped default in every driver and fixture) never reads `dbeta_dm_te`, so this is
output-invariant today.** ⚠️ **If Qiu is ever adopted as the production slip model, the band
must be PROPAGATED (e.g. re-run §5's σ/ψ/PR table at −4.01 and at −4.82, not only at the
point estimate), not collapsed back down to −4.8255.** The sign — verified against Qiu's
primary — is what the falsifiable claim depends on, and it is not in question at either end
of the band.

> **This DISAGREES with the plan's own pre-registered figure of −3.5 ± 1.5 rad/m** (E5) by
> about 30% in magnitude, though it lands inside the stated ±1.5 rad/m band (−5.0 to −2.0)
> and carries the identical sign. Reported honestly and **used as measured**, not adjusted
> to the pre-registered point value — `docs/centrifugal/17-tdd-plan.md`'s own rule: *"the
> plan can be wrong."*

**THE OUTPUT-INVARIANCE CHECK.** `dbeta_dm`/`r2` are now populated on the HECC fixture
(`my_scripts/hecc_stage.py`, `Impeller.dbeta_dm_te = -4.8255`) and threaded through
`Stage.solve`'s `_vt2` **unconditionally**, via the `SlipModel` protocol's `**kw` seam.
`WiesnerSlip` — the shipped default in every driver and fixture — ignores both kwargs
entirely. **Verified: every shipped HECC number is bit-for-bit unchanged**
(`tests/unit/test_ledger_truth.py`, unmodified and passing;
`tests/unit/test_qiu_slip.py::test_shipped_outputs_are_bit_identical`).

**σ comparison at the HECC design point** (φ₂ = 0.18714, the converged value):

| model | `Z` | σ |
|---|---|---|
| Wiesner (shipped default) | 25.4048 (`Z_eff`) | **0.9066** |
| Qiu, deleted proxy (historical, for the record) | 25.4048 | 0.8842 |
| **Qiu, real geometry, MEASURED `dβ/dm = −4.8255` — AS ACTUALLY WIRED** | **25.4048 (`Z_eff`)** | **0.9265** |
| Qiu, real geometry, plan's pre-registered `dβ/dm = −3.5` | 30 (`Z_exit`) | 0.9330 |
| Qiu, real geometry, MEASURED `dβ/dm = −4.8255` | 30 (`Z_exit`) | 0.9361 |

> **R6 (`docs/centrifugal/20-review-fixes.md`), fix recorded here.** The bolded row above
> — `Z_eff`, measured `dβ/dm`, **σ = 0.9265** — is the value `Stage.solve` actually
> produces, because `Stage.solve` threads one shared `Z=Z_eff` to whichever slip model is
> configured (see the "current shared-`Z_eff` wiring" table just below, whose ψ/PR numbers
> were computed at this σ, not at 0.9361). An earlier version of `slip.py`'s own docstring
> asserted "Z here is the EXIT blade count (30 for HECC) … an exit quantity throughout"
> without qualifying that the production caller does not feed it 30 — readers would
> reasonably have taken 0.9361 (the `Z=30` row) for the wired value. It is not; 0.9265 is.
> **Both numbers are genuine and both are now recorded**; the point is that a citation of
> "`sigma_qiu` for HECC" must say which `Z` it was computed at.
>
> **Option (a) taken, not (b).** The alternative — thread the true exit count `Z=30` into
> `Stage.solve`'s `self.slip.sigma(...)` call so `QiuSlip` gets the value its own
> derivation is stated in terms of — was evaluated and REJECTED: that call site is shared
> by whichever slip model is configured, so it would also change `WiesnerSlip`'s own sigma
> (the shipped default, every fixture) from 0.9066 to 0.9168 at the HECC design point —
> verified to move ψ and stage PR (see the Knob #6 table above: `Z=25.4` → ψ 0.8235, PR
> 4.9222; `Z=30` → ψ 0.8393, PR 4.9916). Not output-invariant, so not done. `Z_eff` remains
> wired for slip — exactly as it already does for `ImpellerSkinFrictionJansen`'s hydraulic
> diameter — and `slip.py`'s docstring now says so plainly instead of asserting `Z=30`
> throughout.

`Z = 30` for Qiu's *own derivation* (both `Z=30` rows) is **deliberate, not a typo against
Wiesner's 25.4048**: Qiu's own derivation builds `Δθ = 2π/Z₂` as the angle between
**adjacent** blades at the impeller **exit**, and at HECC's TE adjacent blades alternate
main/splitter — both rows are physically present there. This is a **different** quantity
from Wiesner's `Z_eff` (a length-weighted, wetted-area/hydraulic-diameter count borrowed
from a different loss framework, §6) — the two models are not required to agree on which
blade count they take, any more than `_diffusion_factor`'s `Z_exit` and the slip model's
`Z_eff` were required to (§3.1, S2). **Diagnostic only** (illustrative — R6 above records
why it is **not** re-wired into `Stage.solve`, which still threads one shared `Z_eff` to
whichever slip model is configured): substituting `QiuSlip` for `WiesnerSlip` with the
*current* shared-`Z_eff` wiring gives —

| slip model | ψ | stage PR |
|---|---|---|
| Wiesner (shipped) | 0.8190 (+1.11 %) | 4.9502 (+5.67 %) |
| Qiu, pre-registered `dβ/dm = −3.5` | 0.8434 (+4.12 %) | 5.0559 (+7.92 %) |
| **Qiu, MEASURED `dβ/dm = −4.8255`** | **0.8487 (+4.78 %)** | **5.0786 (+8.41 %)** |

Both Qiu rows are **substantially worse than Wiesner** on the current (post-S5) baseline —
qualitatively exactly what the pre-registration (E5) predicted, though the exact magnitude
has shifted because the baseline itself moved through slices S1–S5 since E5 was written
(E5's own figures, ψ +6.4 %/PR +8.9 %, were computed on an earlier, pre-S1 baseline).

> **No model is adopted or rejected because of what it does to the answer. Qiu-with-real-
> geometry is now available, honest, and it reports a WORSE σ. That is the FOURTH time
> honest inputs have moved this model away from the HECC measurement (after the
> Figure-18 backsweep, slip's Z, and the camberline length). WIESNER REMAINS THE DEFAULT.**
> Qiu remains the candidate for the speedline (slice 9) because it is the only model that
> responds to the operating point — and that claim is now testable rather than proxied
> (`tests/unit/test_qiu_slip.py::test_sigma_rises_with_flow_coefficient_when_dbeta_dm_is_negative`,
> independent of HECC: Eckardt rotor A's *measured* slip factor rises with φ₂, and Qiu 2011
> reports Wiesner's and Stodola's models both failed badly for that case).

**FLAGGED — the highest-value outstanding acquisition.** Harrison, Lou & Key (2021),
*Journal of Propulsion and Power* 37(1):3–12: on five modern high-speed impellers, **ALL**
slip models **OVERPREDICT** σ, worst near design speed. This is the only piece of
literature found so far pointing in the **direction** the HECC residual actually needs
(this project's σ values are all high, and the model over-delivers work). Their
replacement is **work-input-based**, not a drop-in `σ(geometry)` — not evaluated here,
not held in `research/papers/`, and not implemented; flagged for acquisition before slice 9.

---

## 6. Geometry and gas — `components.py`, `state.py`

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `Z_eff` `components.py:80-146` | **25.4048** (HECC, 15 + 15) | **DERIVED** | Aungier's splitter treatment as transcribed by **Yang, Liu & Zhao 2023** (citation corrected, slice S0 §0 — the PDF's authors are Yang, Liu & Zhao, not "Li et al."; `research/papers/yang_2023_machines-11-118_loss-models-splitter.pdf` keeps its existing filename), *Machines* 11(1):118, §1: `Z_eff = Z_FB + Z_SB·(L_SB/L_FB)` (verified against the paper PDF) | No | HECC DP | `L_FB = 0.209875 m` (8.2628 in), `L_SB = 0.145580 m` (5.7315 in) — **TRUE meridional camberline lengths, span-averaged from NASA Appendix C** (main C.3-C.13, splitter C.14-C.24) via `extract_hecc_blade_angles.py`. Ratio **0.6937**. |
| `Z_eff` fallback (radial-extent proxy) `components.py:138-146` | 25.308 (HECC) | PROXY | — | — | — | The **old** proxy measured `L_FB` from **r = 0, the shaft centerline** — where no blade exists. Wrong in principle; **within 1% in practice** (25.308 vs 25.405). Fixed because it is wrong, **not because it moves a number**. An earlier audit's estimate of ~29.3 is refuted by direct measurement. The proxy is still the default when lengths are not supplied — and three fixtures (slices 3/4, vacuous-loss) still hit it. |
| `blockage` `components.py:54` (field DEFAULT) | **0.0** | — (no empirical correction) | — | — | slices 1-5 | A previous version defaulted to **0.05**, "justified" by a target area that already contained the 5% being solved for — circular, and a free knob no test could see (blockage 0.00/0.05/0.08 → PR 6.817/6.734/6.679, all passing). **Killed. Do not restore without a primary source.** The field DEFAULT stays 0.0 — a caller who does not populate it gets the old (unblocked) behaviour, bit-for-bit. |
| `blockage` (HECC FIXTURE value) `my_scripts/hecc_stage.py` — **slice S4, DERIVED metal, 0.0 → 0.015837** | **0.015837** | **DERIVED — GEOMETRY, per-machine, NOT a coefficient** | NASA/CR-2014-218114/REV1 Appendix C, Tables C.3–C.24. See §3.1a above for the full derivation, station-choice table, and independent-read cross-check. | Yes, for HECC specifically — this is HECC's own blade-metal geometry, not a value that transfers to another machine | HECC design point | **This is NOT a reopening of the killed 0.05 default above.** That value was AERODYNAMIC (boundary-layer/wake) blockage, backed into from a target area, with no primary source, and invisible to every test (a free knob). This value is GEOMETRIC (blade metal), measured directly from NASA's own tabulated coordinates by the same method already accepted for `t1` (§2b) and the diffuser vane blockage (0.031, already in `my_scripts/hecc_stage.py`), and it is per-machine like `r2` or `b2` — never a tunable coefficient, never to be copied to a different impeller. **⚠️ The AERODYNAMIC-blockage door stays CLOSED — see §6a below.** |

#### 6a. Why aerodynamic (boundary-layer/wake) blockage remains FORBIDDEN — read before reopening this

The killed 0.05 default (row above) was aerodynamic blockage disguised as geometry. Slice
S4 adds GEOMETRIC (blade-metal) blockage only, and deliberately does **not** reopen the
aerodynamic question. Three independent reasons, all previously established in this
project and restated here so nobody re-litigates them by accident:

1. **Oh, Yoon & Chung (1997) — the loss set this module implements — has NO blockage
   term anywhere** (verified: zero occurrences of "blockage" in the Kovář et al. 2021
   transcription source this codebase's `OhLossSet` is built from). Exit
   non-uniformity in Oh's framework is carried ENTIRELY by the mixing loss
   (`ImpellerMixingAungier`, §3.1 above). Adding an aerodynamic blockage on top of
   that would DOUBLE-COUNT the same physical non-uniformity the mixing loss already
   prices.
2. **Eckardt (NASA TM-75232, `research/papers/`) MEASURED that the wake carries
   ABOVE-MEAN angular momentum** — it is momentum-RICH and mass-POOR, not
   momentum-neutral. A one-zone blockage model treats the blocked fraction as
   mass-displacing and momentum-NEUTRAL, which then drops `Vt2` through the
   backsweep term (`Vt2 = σ·U2 + Cm2·tan β2b`, β2b < 0). On a backswept wheel like
   HECC, that OVER-CORRECTS the Euler work BY CONSTRUCTION — not an approximation
   error, a structural one.
3. **A `blockage = 0.05` default was already killed once in this repo for being a
   circular free knob** (row above) — invisible to every test at the time
   (0.00/0.05/0.08 all passed). Reopening the aerodynamic question would reintroduce
   exactly that knob under a different name.

**The geometric metal blockage above is legitimate precisely because it fails all three
objections**: it is measurable from coordinates (not backed into), it does not touch the
mixing loss's own physics (it only corrects the AREA the mixing loss's `A2` term uses —
see the closed-proxy row in §3.1), and it is per-machine geometry, never a coefficient.
| `tip_clearance` ε `components.py:64` | 0.000305 m (0.012 in) in HECC fixtures | VERBATIM | NASA CR-2014-218114/REV1, Table 1 | No | HECC DP | **Fix-plan B4:** real clearance is a *schedule*, not a number (CC3's measured LE/knee/TE = 0.006/0.024/0.008 in — a **4× variation**), and Jansen's clearance loss is linear in it. A single value is a known approximation error. |
| `x_le` `components.py:55` | `None` → argmin-hub-radius heuristic | **PROXY** | — | — | — | A **modelling assumption, not a geometric fact.** Benign in slice 1; load-bearing from slice 4 (incidence, inducer relative Mach) on. |
| `Air.cp` `state.py:62` | 1005.0 J/(kg·K) | VERBATIM | standard air | No | all | |
| `Air.R` `state.py:63` | 287.0 J/(kg·K) | VERBATIM | standard air | No | all | |
| `Air.gamma` `state.py:73` | **1.39972 — DERIVED, never an input** | **DERIVED** | `γ = cp/(cp − R)` | — | `test_entropy_does_not_decrease` | Supplying cp=1005, γ=1.4, R=287 **over-determines the gas** and manufactures ds = +0.185 J/(kg·K) across a *lossless* impeller. **Do not "restore" γ as an input field.** |
| `Air.mu` `state.py:70` | 1.81e-5 Pa·s | VERBATIM | ISA @ 288.15 K (ISO 2533:1975; White, *Viscous Fluid Flow*, Table 1.3) | No | HECC DP | Held **constant** (consistent with constant cp/R). Feeds Jansen + Daily & Nece Reynolds numbers. See §6b for the T-dependent Sutherland's-law calculation that supersedes this constant off the 288.15 K reference station. |

#### 6b. The gas model — Sutherland's law and the real-gas cp table

Also absent from the ledger before this freeze audit. Both feed `turbodesign/centrifugal/state.py`'s
`Air` class and both were self-documented in code but never carried a row here.

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `Air.viscosity`'s Sutherland-law constants: `S = 110.4` K, `T_ref = 273.15` K, `mu_ref = 1.716e-5` Pa·s, exponent `1.5` `state.py:97-98` | as printed | **UNVERIFIED** (primary not held) — though the code's own docstring self-labels this "VERIFIED" | Sutherland, W. (1893), "The Viscosity of Gases and Molecular Force," Phil. Mag. 5(36):507-531; air constants as tabulated in White, *Viscous Fluid Flow*, 3rd ed., Eq. 1-36 / Table 1-2, valid 100-1900 K | No — the textbook Sutherland form and the textbook air constants | The docstring's own anchor check: `mu(288.15 K) = 1.789e-5` Pa·s vs the existing constant `Air.mu = 1.81e-5` Pa·s (ISA @ 288.15 K, row above) — a **1.2%** gap the docstring attributes to Sutherland's own fit error at the reference point, not a coding error | Neither Sutherland (1893) nor White's *Viscous Fluid Flow* (3rd ed.) is held in `research/papers/` — checked (`ls research/papers/`), absent. Per this ledger's own R8 discipline (Meroni 2018: never assert an equation number for a paper not held, §3.1 row 214), the "Eq. 1-36 / Table 1-2" citation is UNVERIFIED here, however widely-quoted the constants are — the code's "VERIFIED" tag overstates what this ledger can confirm. **This T-dependent law SUPERSEDES the constant `Air.mu = 1.81e-5`** at every station but the one it was measured at: the impeller exit runs at T2 ~ 400 K, where the constant OVER-predicts Reynolds number by ~1.26x (per the docstring) — the same order as the suppressed-inlet effect (1.34x) this model was separately criticised for ignoring. A primary that would settle this: White, *Viscous Fluid Flow*, 3rd ed. |
| `Air._CP_TABLE` — 8 tabulated `(T, cp)` pairs, 250-600 K `state.py:102-111` | 250 K/1003, 300 K/1005, 350 K/1008, 400 K/1013, 450 K/1020, 500 K/1029, 550 K/1040, 600 K/1051 J/(kg K) | **UNVERIFIED** (primary not held) | Cengel & Boles, *Thermodynamics: An Engineering Approach*, Table A-2b (dry air, ideal gas) — TABULATED DATA, explicitly NOT a curve fit, per the code's own comment | No | Feeds `cp_at`/`cp_mean`/`gamma_mean` and hence `stage_eta_poly_realgas` | Cengel & Boles is **NOT held** in `research/papers/` — checked, absent (the entropy relation in `state.py:197` cites the same book and is equally unheld). **SAY THIS PLAINLY:** the real-gas polytropic efficiency — the ONLY efficiency this project reports against NASA's measurement (0.8681 computed vs 0.8553 measured, `STAGE_ETA_POLY_REALGAS_AFTER_S5` pin, §3.4a above) — rests on eight tabulated points from a textbook this repository does not hold a copy of. Per `cp_at`'s own docstring, the constant-cp value (1005 J/(kg K), the 288 K point) INFLATES reported eta by ~0.8 points relative to HECC's actual mass-averaged compression — roughly HALF of the efficiency deficit this project spent a day hunting for in the loss models. A primary that would settle this: Cengel & Boles, *Thermodynamics: An Engineering Approach*, Table A-2b (any edition carrying that table). |

## 7. Solver settings — `turbodesign/centrifugal/solver.py`

Numerics, not physics; listed for completeness. `brentq` `xtol = 1e-10` (`solver.py:166,204`),
`residual_tol = 1e-8` relative to mdot, `max_iter = 200` (`solver.py:181-182`). The solver
**raises `NotConverged`** rather than returning an unconverged answer. Choke is tested on the
**meridional** Mach number (`solver.py:152`) — at the HECC exit M₂ ≈ 1.08 while Mm₂ ≈ 0.22
(`docs/PHYSICS-RULES.md` rule 5). No tunable coefficient lives here.

---

## 8. The validation reality — stated without euphemism

`docs/centrifugal/03-validation-matrix.md` claims **5 machines / ~40 operating points / one frozen
coefficient set**. What actually exists today:

> **1 machine. 1 operating point. 1 constrained scalar (ψ). And ψ currently MISSES.**

- **CC3 CANNOT RUN.** `data/cc3/` holds only `README.md`, `design_point.yaml`, `geometry.yaml`,
  `speedline_digitized.csv` — **no `flowpath_hub.csv` / `flowpath_shroud.csv`**, which is the only
  geometry format `MeridionalPath.from_csv` accepts. **There is no YAML loader anywhere in
  `turbodesign/centrifugal/`** (`grep -rn yaml turbodesign/centrifugal/` → nothing). **No test and
  no driver references CC3** (`grep -rln cc3 tests/ my_scripts/ turbodesign/` → nothing). SRV2 and
  Eckardt are in the same state.
- **`diffuser=None`** in every fixture (`test_slice5_full_loss_set.py:91`). The model's
  **impeller** PR = 5.402 and η_poly = 0.9013 are therefore **NOT comparable** to NASA's **STAGE**
  values (PR 4.68, η 0.855). No assertion in the suite compares them; the eta test asserts only a
  100-point-wide plausibility band, `0.86 < eta_poly < 0.96`
  (`test_slice5_full_loss_set.py:134`). **ψ is the ONLY constrained output. Everything else floats
  free.**
- Therefore: **one scalar, one point, ~15 coefficients, plus a slip model and a geometric angle.**
  Even if ψ hit exactly, that would be an underdetermined fit, not a validation. It is precisely
  the situation `docs/PHYSICS-RULES.md` warns about: *"A meanline code with ~10 loss correlations plus a slip
  model has enough free parameters to hit any single design point by tuning. Hitting one point
  proves nothing."*
- An overfitting audit (2026-07-11) reached the same conclusion independently: **the model is
  UNIDENTIFIABLE** — a continuous one-parameter family of (`Z_eff`, `backsweep`) hits ψ = 0.81
  exactly, and PR and η cannot distinguish between the solutions, because neither is constrained
  by anything.

**Nothing in this ledger is validated in the sense the matrix means. Until a second machine runs
on the same frozen coefficients, every "Validated against" cell above reads: *one point, and it
misses*.**

---

## 9. Open debt, collated

| # | Debt | Where | Status today |
|---|---|---|---|
| D1 | `QiuSlip` lacks `dβ/dm` and `d(ρb)/dm`; `tan(β₂b)` proxy | `slip.py` (`QiuSlip.sigma`) | **RESOLVED, slice S6, for the `Δσ_turn` half.** The proxy is **DELETED, not fixed** — `Δσ_turn` now implements Qiu's real Eq. (10b), with `dβ/dm`/`r₂` threaded through the `SlipModel` protocol's `**kw` seam and output-invariant for every model except `QiuSlip` itself (§5a). `Δσ_passage` remains dropped (Qiu's own validated practice, §3.3 — unchanged, not a defect). Qiu still not adopted as the default; bites at slice 9. |
| D2 | Wiesner limiting radius-ratio constants 8.16 / exponent 3 | `slip.py:123,127` | **Open** — UNVERIFIED, source paywalled. Inert (never invoked) today. |
| D3 | Qiu F-factor: factor-of-2, paper body vs appendix | `slip.py:256-264` | **RESOLVED, slice S0 §0.** The Appendix's own derivation produces the `2` step by step — the body's Eq. (6) is a typo, not an alternative reading. Status: VERBATIM (Appendix). |
| D4 | Blade camberline length `L̃` — code-only closure, no primary source | `losses.py: _axial_length_Lz`, `_camberline_length` | **CLOSED for HECC, slice S1.** Lineage FOUND, slice S0 §0 — Gambini & Vellini, Springer (2021) Ch. 6 (paywalled; equation number UNVERIFIED). The code's transcription of that source WAS wrong (`phi = Vm1/U1` instead of the source's global `φ_t`, 12.5× too large) — **fixed in place, slice S1** (unreachable now). **AND** the closure itself is no longer consulted for HECC: skin friction/mixing now use measured `Impeller.l_blade_m` (0.237875 m), leakage uses measured `Impeller.l_main_m` (0.209875 m) — two DIFFERENT quantities, previously conflated. The UNVERIFIED closure survives only as a fallback for a machine with unknown geometry. |
| D5 | `A_th ≈ A1` — no throat station exists | `losses.py` | **CLOSED, both halves.** Choke (`ImpellerChokeAungier`) was wired first; entrance-diffusion (`ImpellerEntranceDiffusionAungier`) closed in slice S3 via `throat_relative_velocity` (continuity + rothalpy + isentropic LE→throat — the equation numbers previously attributed to Meroni 2018 are `# UNVERIFIED — paper NOT HELD`, R8, §3.1 above). The entrance-diffusion loss is no longer a phantom — see §3.1 above; the design point moves as a result (ψ 0.8268→0.8259, stage PR 5.0040→4.9914), refuting the slice's own pre-registered null. |
| D6 | `ImpellerLeakageAungier.delta_h` is dimensionally **BROKEN** (m/s, not J/kg) — RE-OPENED, R1 | `losses.py:855` | **Open, RE-OPENED as BROKEN, slice R1 (`docs/centrifugal/20-review-fixes.md`).** Previously tracked only as "effectively inert" (1.9 J/kg of 14 439 parasitic) — but **inert because dimensionally wrong is not the same as inert.** `Δh_lk = mdot_cl*Ucl/(2*mdot)` = `(kg/s·m/s)/(kg/s)` = m/s, one power of `Ucl` short of J/kg; a scaling test (`tests/unit/test_camberline_length.py::test_leakage_delta_h_scales_as_a_specific_energy_not_a_velocity`, strict xfail) shows it scales as `k**1`, not the `k**2` a genuine specific-energy term requires. Its "Aungier via Kovář et al. 2021 §3.1.6" citation is also fabricated (that section has no leakage equation — see §3.2 table and notes 02 §10a). Value UNCHANGED pending Aungier (2000)'s own primary source; do not guess the missing factor. Still ALSO known to be analytically INVARIANT to `Lm`'s value in this (broken) closure form. |
| D7 | No parasitic dominance guard | `tests/unit/test_loss_set_is_not_vacuous.py:101-129` | **Guard EXISTS and FAILS (strict xfail).** The defect is *documented*, **not fixed**: recirculation is 90.3% (post-slice-S2; was 91.3%) against a 60% threshold. |
| — | Incidence loss structurally zero | `losses.py:392-399` | **Open** — β₁b now exists in `data/hecc/blade_angles.csv` (31.5°→55.2°) but is not wired into `Impeller`. |
| — | ψ gate misses at the true geometry | `test_slice5_full_loss_set.py:99` | **Reported as a strict xfail. Do not widen the gate; do not retune.** |

---

## 10. THE FROZEN SET — machine-readable, and the ONLY definition of the freeze

**This block IS the frozen coefficient set.** `tests/validation/test_frozen_coefficients.py` parses it
and compares it, key by key and byte for byte, against `turbodesign/centrifugal/coefficients.py`. The
test carries **no coefficient values of its own** — it imports one side and parses the other, because a
guard that *copies* the configuration it guards cannot fail for the reason it exists (this project
shipped exactly that bug: `docs/paper/00-INDEX.md` §6.3).

Four ways this fails, and each is a different defect:

1. a value here disagrees with the code → **COEFFICIENT DRIFT**;
2. a coefficient exists in the code but has **no line here** → **AN UNDOCUMENTED KNOB**;
3. a line here has no coefficient behind it → **A PHANTOM LEDGER ROW**;
4. a bare numeric literal appears in a formula in `losses.py` / `slip.py` / `diffusion.py` /
   `state.py` that is neither structural nor declared here → **A KNOB SMUGGLED IN**.

Guard 2 found **eleven** on its first run — the whole vaned-diffuser/EGV cascade, including Carter's
`m = 0.26`, which sets the diffuser exit flow angle. They are documented in §3.5 and §6b. **Their
values were not changed. Only their visibility was.**

> **After the commit that lands this block, changing any value below is a CI failure by construction,
> and it INVALIDATES the pre-registration in `docs/centrifugal/21-prereg.md`.** A coefficient changed
> to rescue a case has *hidden* something, not fixed it. Failures are REPORTED, never tuned away.
>
> **The values below are NOT all correct — and freezing them does not claim they are.** Many are
> `UNVERIFIED`; one (`impeller.leakage.discharge_coeff`) feeds a closure this ledger records as
> **dimensionally broken** (debt D6). The freeze does not assert that this coefficient set is right.
> It asserts that it is **fixed**, so that when the model is run against a second machine, the result
> means something other than "we tuned until it fit."

Per-machine **geometry** (`r2`, `b2`, `backsweep_deg`, `blockage`, `tip_clearance`, `Z_eff`, `t1`,
`throat_area`, `dbeta_dm_te`, blade counts) is **NOT** in this block and is **NOT** frozen. It varies
by machine by construction; reading it from a machine's own published coordinate table is not tuning.
Solver tolerances (§7) are not here either: they set how *precisely* the model answers, not *what* it
answers.

<!-- BEGIN FROZEN SET -->
```text
impeller.skin_friction.cf = 0.004
impeller.incidence.f_inc = 0.6
impeller.blade_loading.k = 0.05
impeller.diffusion_factor.k_bl_unsplittered = 0.75
impeller.diffusion_factor.k_bl_splittered = 0.6
impeller.clearance.jansen_coeff = 0.6
impeller.mixing.k = 0.5
impeller.mixing.lieblein_deq_threshold = 2.0
impeller.choke.k_low = 0.05
impeller.choke.high_power = 7.0
impeller.choke.onset_scale = 10.0
impeller.choke.onset_threshold = 1.1
impeller.entrance_diffusion.k = 0.4
impeller.axial_length.gambini_c0 = 0.014
impeller.axial_length.gambini_c1 = 0.023
impeller.axial_length.gambini_c2 = 1.58
impeller.disc_friction.leading_factor = 0.25
impeller.disc_friction.denominator = 4.0
impeller.disc_friction.laminar_c = 3.7
impeller.disc_friction.turbulent_c = 0.102
impeller.disc_friction.g_exponent = 0.1
impeller.disc_friction.re_exponent = 0.2
impeller.disc_friction.re_transition = 30000.0
impeller.disc_friction.back_face_clearance_ratio = 0.05
impeller.recirculation.k = 8e-05
impeller.recirculation.sinh_arg_coeff = 3.5
impeller.recirculation.alpha2_power = 3.0
impeller.recirculation.alpha2_warn_deg = 70.0
impeller.leakage.discharge_coeff = 0.816
slip.wiesner.exponent = 0.7
slip.wiesner.limiting_radius_ratio_c = 8.16
slip.wiesner.limiting_radius_ratio_power = 3.0
slip.stanitz.k = 0.63
slip.qiu.f_leading_factor = 2.0
slip.qiu.turn_denominator = 4.0
diffuser.carter.m = 0.26
diffuser.vaneless.cf = 0.005
diffuser.cascade.cf = 0.005
diffuser.vaned.cf = 0.005
diffuser.egv.cf = 0.005
diffuser.bend.cf = 0.005
diffuser.cascade.f_inc = 0.6
diffuser.vaned.f_inc = 0.6
diffuser.egv.f_inc = 0.6
diffuser.cascade.blade_loading_k = 0.05
diffuser.cascade.df_warn_threshold = 0.6
diffuser.choke.k_low = 0.05
diffuser.choke.high_power = 7.0
diffuser.choke.onset_scale = 10.0
diffuser.choke.onset_threshold = 1.1
air.cp = 1005.0
air.R = 287.0
air.mu = 1.81e-05
air.sutherland.mu_ref = 1.716e-05
air.sutherland.t_ref = 273.15
air.sutherland.s = 110.4
air.sutherland.exponent = 1.5
air.cp_table = ((250.0, 1003.0), (300.0, 1005.0), (350.0, 1008.0), (400.0, 1013.0), (450.0, 1020.0), (500.0, 1029.0), (550.0, 1040.0), (600.0, 1051.0))
```
<!-- END FROZEN SET -->

---

## 11. ⚠️ `MixingBoundedLossSet` — mandatory labelling (`docs/centrifugal/25-prereg-r2.md` §3)

`MixingBoundedLossSet` / `ImpellerMixingBounded` (`turbodesign/centrifugal/candidates.py`) carries,
in the code, the docstring warning:

    # UNVERIFIED -- THIS PROJECT'S OWN, NOT A PUBLISHED CORRELATION

**`25-prereg-r2.md` §3 makes this label mandatory in the code, in this ledger, and in *every table
it ever appears in*.** It is a **diagnostic probe** built to test whether the mixing term's `1/Z`
collapse explains the cross-machine pressure error — holding `Z` fixed at a single reference value
so the collapse cannot occur by construction (`docs/paper/02-experiment-register.md` G8; the probe
**REFUTED** that mechanism, F5). **It may never be presented as a validated model, a correlation, or
a recommendation.** If it ever fits a measurement, that is a fit, not a validation.

Its one own coefficient, `z_reference = 25.0`, has its chain-of-custody ledger row in §12 below,
under the CANDIDATE SETS section — deliberately **separate** from the frozen set above, so it is
never mistaken for part of the frozen control.

---

## 12. CANDIDATE SETS — chain of custody (`docs/centrifugal/25-prereg-r2.md` §4)

**⚠️ NOT THE FROZEN CONTROL.** Every row below lives in
`turbodesign/centrifugal/candidates.py` / `turbodesign/centrifugal/coefficients.py`'s **`CANDIDATES`**
mapping — a dict kept deliberately **separate** from `FROZEN` (§10 above), so that these two
constants are covered by the freeze guard's **AST literal sweep**
(`tests/validation/test_frozen_coefficients.py`, guard 4 — `candidates.py` is now in
`PHYSICS_MODULES`) **without** ever being compared against the machine-parsed
`<!-- BEGIN/END FROZEN SET -->` block or its ledger-parity guards (1–3). `25-prereg-r2.md` §4:
*"Every candidate is a new, named set with its own ledger rows"* — not an edit to the frozen one,
and never mistaken for it.

| Symbol | Value | Status | Primary source | Used by | Notes / risk |
|---|---|---|---|---|---|
| `candidate.recirculation_coppage.k` (`coefficients.py` `CANDIDATES`) | **0.02** | **VERBATIM — two independent HELD sources, transcribed identically** | Kovář, P.; Tater, A.; Mačák, P.; Vampola, T. (2021), *Energies* 14(24), 8545, Eq. (46); Galvas, M.R. (1973), NASA TN D-7487, Eq. (B73). **Coppage (1956) itself — the true primary — is NOT HELD.** Both transcriptions are cited as such (R8 rule): "Coppage 1956, via Kovář et al. 2021 / via Galvas 1973," never bare "Coppage." | `ImpellerRecirculationCoppage` / `OhCoppageLossSet` (E-R2a, the WORK-channel candidate) | PARASITIC (rule 6). Sub-exponential in α₂ (`sqrt(tan α₂)`) against Oh's `sinh` of a cubic. The domain guard (`0 < α₂ < 90°`) is **`# UNVERIFIED — THIS PROJECT'S OWN`**: neither held source states one. |
| `candidate.mixing_bounded.z_reference` (`coefficients.py` `CANDIDATES`) | **25.0** | **`# UNVERIFIED — THIS PROJECT'S OWN`** | None — not a published value. Arithmetic mean of the two distinct blade-count populations in the 3-machine validation set (Eckardt O `Z_exit=20`, no splitters; HECC/CC3 `Z_exit=30`, both 15+15 splittered). Chosen **before** looking at what it does to the answer (`25-prereg-r2.md` §3). | `ImpellerMixingBounded` / **`MixingBoundedLossSet`** (E-R2b Step 2) | ⚠️ **`MixingBoundedLossSet` carries `# UNVERIFIED — THIS PROJECT'S OWN, NOT A PUBLISHED CORRELATION` — see §11 above. A DIAGNOSTIC PROBE, never a validated model, correlation, or recommendation.** |
| `candidate.galvas_throat_blockage.plate_c` (`coefficients.py` `CANDIDATES`) | **0.37** | **`# UNVERIFIED — NO HELD PRIMARY PRINTS IT`** | The turbulent flat-plate boundary-layer thickness relation `delta/x = C/Re_x**n`. **Galvas, NASA TN D-7487 (1973), printed p.7 states the METHOD** — *"a one-seventh power velocity distribution in the boundary layer along the vaneless space endwalls ... used to calculate the displacement thickness representing vaned diffuser throat blockage"* — **but prints neither `C` nor `n`, and no source in `research/` prints them either.** They are the standard textbook values; that is not a citation, and the difference is recorded rather than smoothed. | `diffusion_candidates.galvas_throat_blockage` (W3c **D1**, `plans/32` E1b) | ⚠️ **B5 is the ONE place D1 could smuggle in a free parameter** (`diffusion_candidates` ambiguity (D)): `Cp**` falls monotonically with blockage across all five of Galvas's arrays, so moving `C` would move the answer smoothly. **NOT FITTED, and never to be.** Derived per operating point from the live state — never pinned. |
| `candidate.galvas_throat_blockage.re_exponent` (`coefficients.py` `CANDIDATES`) | **0.2** (= 1/5) | **`# UNVERIFIED — NO HELD PRIMARY PRINTS IT`** | As the row above. | As the row above. | As the row above. The companion `delta*/delta = 1/8` is **algebra, not physics** (`int(1 − (y/delta)^(1/7)) dy = delta*(1 − 7/8)`), so 8 sits on the freeze guard's structural allowlist rather than in this table. |

**What this section is NOT.** It does not extend the freeze (§10); it does not add either
constant to `FROZEN`; and neither row is parsed by `test_frozen_coefficients.py`'s ledger-parity
guards (1–3) — those guards only ever import `FROZEN` and parse the `<!-- BEGIN/END FROZEN SET -->`
block, by design (`25-prereg-r2.md` §4: a candidate set must never be mistaken for the control).
Guard 4 (the AST literal sweep) is the mechanism that gives these two constants a chain of custody:
both are now looked up by name (`CANDIDATES["..."]`) in `candidates.py`, not written as bare
literals, so a reader — and the guard — can trace every number in that file to this table.
