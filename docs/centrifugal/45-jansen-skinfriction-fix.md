# 45 — The skin-friction velocity average was wrong, and the error was in the source

**Status: FIXED. Result: MIXED, and reported as mixed.**
**Date: 2026-07-13. Code: `turbodesign/centrifugal/losses.py::ImpellerSkinFrictionJansen`.**

> ## ⛔ **§5.1 OF THIS DOCUMENT IS RETRACTED. SEE §5, ITEM 1.**
> It claimed *"ψ crossed INTO its band — 1.85× → 0.34× (inside it)"*. **It had not.** That comparison
> scored a **constant-cp** model ψ against NASA's **real-gas** `ΔH₀/U₂²` — **two different
> quantities**. Like-for-like, ψ is at **1.48× its band — OUTSIDE**. Diagnosed in
> **`46-r12-result.md` §2.1**. **The retraction makes the model look worse, and it stands.**
> Nothing else in this document is affected: the skin-friction fix itself is unchanged.

---

## 0. The one-line version

`ImpellerSkinFrictionJansen` averaged three velocities with weights that **summed to 2 over a
denominator of 4**. It was not a mean. It returned **W/2 for a constant velocity field**, and at
HECC it returned **103.6 m/s — below the minimum (148.6 m/s) of the three velocities it was
averaging**. Skin friction was low by **3.65×**.

We did not mis-transcribe it. **The error is in Kovář et al. (2021), Eq. (33)**, which we copied
faithfully. The repair is **Oh, Yoon & Chung (1997), Table 6** — the form Oh actually prints, which
normalises correctly.

**The fix was compelled by a normalisation failure, not chosen to improve agreement — and it does
not uniformly improve agreement.** HECC improves markedly. **Eckardt gets worse.** CC3 remains
falsified. The sign split survives.

---

## 1. What was wrong, on its own terms

The shipped code (`losses.py`, pre-fix):

```python
W_bar = (2.0 * W2 + W1s - W1h) / 4.0        # Kovar et al. 2021, Eq. (33)
```

This is a **byte-faithful transcription** of Kovář et al. 2021, *Energies* **14**(24) 8545,
Eq. (33). The transcription is not the defect. **The equation is.**

**It fails without reference to any experiment, any machine, or any other source.** A weighted mean
must reproduce a constant: if every input equals `W`, the mean must equal `W`. Here:

| | weight |
|---|---|
| `W2` | +2 |
| `W1s` | +1 |
| `W1h` | **−1** |
| **sum** | **2** |
| **denominator** | **4** |

Set `W1s = W1h = W2 = W`:

```
W_bar = (2W + W − W) / 4 = 2W/4 = W/2
```

**A mean that does not reproduce a constant is not a mean.** It is a mean scaled by ½, with a
spurious negative weight on the hub velocity thrown in.

The consequence at HECC's design point, from the converged solve:

| quantity | value |
|---|---|
| `V_1t` (= `Vm1`, absolute, inducer tip) | 139.1 m/s |
| `V_2` (absolute, impeller exit) | 389.4 m/s |
| `W_1t` (= `W1s`, relative, inducer tip) | 281.1 m/s |
| `W_1h` (relative, inducer hub) | 163.8 m/s |
| `W_2` (relative, exit) | 148.6 m/s |
| **min of the three relative velocities** | **148.6 m/s** |
| **`W_bar`, Kovář Eq. (33)** | **103.6 m/s ← BELOW THE MINIMUM** |
| **`W_bar`, Oh Table 6** | **197.9 m/s** |

An average that lands **outside the range of the numbers it averages** is not a borderline
modelling choice. It is arithmetic that does not close. Since `Δh_sf ∝ W̄²`, the loss was low by
**(197.9/103.6)² = 3.65×**.

---

## 2. The fix — Oh's printed form, not a patch of Kovář's

**Source: Oh, Yoon & Chung (1997), Table 6, p. 336**, row *"Skin friction loss"*, read from a
rendered page image of the primary. Oh attributes the correlation to Jansen (1967).

```
Δh_sf = 2 · C_f · (L_b / D_hyd) · W̄²
W̄     = (V_1t + V_2 + W_1t + 2·W_1h + 3·W_2) / 8
```

**Five terms, all positive, weights 1 + 1 + 1 + 2 + 3 = 8 = the denominator.** It normalises
exactly: set all five to `W` and it returns `W`.

### 2.1 The frames, which are the easy thing to get wrong

Oh's symbols mix reference frames, and mixing them up here would be **precisely the class of bug
this project exists to catch**:

| symbol | frame | station | mapped to |
|---|---|---|---|
| `V_1t` | **ABSOLUTE** | inducer tip | `state.Vm1` — no inlet prewhirl anywhere in this module, so the absolute inlet velocity is **purely meridional**, hence `V_1t = Vm1` **exactly** |
| `V_2` | **ABSOLUTE** | impeller exit | `hypot(state.Cm2, state.Vt2)` |
| `W_1t` | **RELATIVE** | inducer tip | `state.W1s` |
| `W_1h` | **RELATIVE** | inducer hub | `state.W1h` |
| `W_2` | **RELATIVE** | exit | `state.W2` |

Note the consequence: `V_2` (446 m/s at the converged exit, dominated by swirl) is **much larger
than any relative velocity in the passage**, and it enters `W̄` with weight 1. That is Oh's
construction, not ours. It is the single largest reason `W̄` roughly doubles.

### 2.2 What we REJECTED, and why

A "+W1h" three-term repair (`(2·W2 + W1s + W1h)/4`) was proposed. It **fixes Kovář's normalisation**
and would have been a smaller change. **It was rejected: it has no primary behind it.** Inventing a
correctly-normalising formula is still inventing a formula. Oh's is the *sourced* form, and the
sourced form is what ships.

### 2.3 ⚠️ Jansen (1967) is NOT HELD

Oh attributes this to Jansen (1967). **We do not hold Jansen (1967)** — it is the IMechE
*Internal Aerodynamics (Turbomachinery)* 1970 volume, LCCN 72180515, no DOI, ILL only (see
`data/coefficients.md` P3; the universally-cited year "1967" may itself be wrong).

**Our authority for this equation is OH'S TABLE 6, and nothing else.** The class keeps the name
`ImpellerSkinFrictionJansen` only because renaming it is a public-API change orthogonal to this
fix. The docstring and the ledger now say this plainly rather than claiming Jansen. If Jansen is
ever acquired and prints something different, **that is reported, and this is revisited.**

---

## 3. The result — before/after, all three machines

One frozen coefficient set. No coefficient was retuned. `Cf = 0.004` (Galvas) is **unchanged**.

### 3.1 Stage pressure ratio (the scored quantity)

| machine | measurand | PR error BEFORE | PR error AFTER | verdict |
|---|---|---|---|---|
| **Eckardt Rotor O** (14 000 rpm, 5.31 kg/s) | impeller-only, measured | **−2.02 %** | **−2.73 %** | ⬇ **WORSE** |
| **NASA HECC** (design point) | **STAGE**, measured | **+5.50 %** | **+2.05 %** | ⬆ **BETTER (markedly)** |
| **NASA CC3** (ṁ_corr = 4.563 kg/s) | impeller-only, digitized | **+19.09 %** | **+15.52 %** | ⬆ better — **still falsified** |

### 3.2 Efficiency

| machine | quantity | BEFORE | AFTER | measured |
|---|---|---|---|---|
| **HECC** | stage η_poly (real-gas) | 0.8620 (**+0.8 pt**) | **0.8540 (−0.2 pt)** | 0.8553 |
| **Eckardt** | η_poly (reported, not scored) | 0.9434 | 0.9348 | 0.954 (η_ts) |
| **CC3** | η_poly (reported, not scored) | 0.8671 | 0.8642 | 0.8664 |

### 3.3 The loss budget that moved

| | BEFORE | AFTER |
|---|---|---|
| HECC `W̄` | 103.6 m/s | **197.9 m/s** |
| HECC `Δh_sf` | 1213.8 J/kg | **4426.7 J/kg** |
| HECC internal total | — | 10056.2 J/kg |
| HECC ψ | 0.8248 | **0.8127** |

---

## 4. The honest verdict

**This is a mixed result, and it must be reported as one.**

- **HECC improves markedly and without tuning** — +5.50 % → +2.05 %, and its efficiency error goes
  from +0.8 pt to −0.2 pt. That is the largest single improvement any correction in this project has
  produced. **It is not evidence that the fix is right.** The fix is right because Kovář's Eq. (33)
  is not a mean; the improvement is a consequence, not a justification. Had HECC got *worse*, the
  fix would still have shipped.

- **Eckardt degrades**, −2.02 % → −2.73 %. Eckardt already sat **low**, and a correction that can
  only *add* internal loss can only push it *further* low. This was the predictable direction and it
  happened. **We report it; we do not tune it away.**

- **CC3 remains falsified** at +15.52 % (k = 7.76× the digitization floor). Whatever is wrong with
  CC3, **the skin-friction average was not it.**

- **The sign split SURVIVES.** Eckardt negative, HECC and CC3 positive. The central claim of the
  paper — *there is no bias to calibrate out* — is **unchanged**. Had the sign split died here, that
  would have been the headline; it did not.

> **The fix was compelled by a normalisation failure, NOT chosen to improve agreement — and it does
> not uniformly improve agreement.** One machine gets better, one gets worse, one stays falsified.
> That is what a genuine correction to a shared closure looks like when the underlying model is still
> wrong.

---

## 5. What else moved — the things we did not go looking for

These are consequences the fix surfaced. Each is recorded because it is a *result*, not a test
artefact.

1. ## ⛔ **RETRACTED — §5.1 WAS WRONG. ψ DID NOT CROSS INTO ITS BAND.**

   > **This item claimed:** *"ψ crossed INTO its band. HECC's work factor was at 1.85× its DERIVED
   > 2σ band (past it); it is now at 0.34× (inside it). Any passage saying 'ψ is past its band' is
   > now WRONG."*
   >
   > **THAT CLAIM IS FALSE AND IS RETRACTED IN FULL.** It compared the model's **constant-cp**
   > ψ = 0.8127 against NASA's **real-gas** 0.8100. **They were never the same quantity.**
   > Braunscheidel (2014) Table 5 **prints the metric's definition** in its Design-Goal column:
   > the work factor is **`ΔH₀/U₂²` — a REAL total-ENTHALPY rise**, quoted to **2 s.f.**, with
   > **no stated band at all**. `solver.py` computes `cp·ΔT₀/U₂²` with a **constant** `cp`.
   > **A ratio between two quantities that are not the same quantity is not a measurement.**
   >
   > **LIKE-FOR-LIKE, on the library's own real-gas `cp_mean`:**
   > ```
   > model    ψ = ΔH₀/U₂² = 0.8191
   > measured ψ = ΔH₀/U₂² = 0.8073   (from ΔT₀ = 193.3 ± 1.89 K — rounds to NASA's printed 0.81)
   > ⇒ 1.48× the derived 2σ band — OUTSIDE IT.   NOT 0.34×.  NOT INSIDE.
   > ```
   > **The DIRECTION of the original claim was right (1.85× → 1.48×). The CONCLUSION was not.**
   > The retraction makes the model look **WORSE** than this document had just claimed, and it is
   > made anyway. ψ is not evidence in either direction (`21-prereg.md` §2 rule 2), so nothing in
   > the paper's falsification turns on it — what turns on it is our honesty about a number we got
   > wrong.
   >
   > **Diagnosed and resolved in `46-r12-result.md` §2.1 (D3), from a rendered page image of
   > Braunscheidel p. 11 Table 5.** Fixed in the generator (`my_scripts/paper_numbers_tex.py`,
   > `my_scripts/current_numbers.py`), which now emits **both** sides of the comparison on the
   > **same** real-gas footing. PR remains falsified (34.8× → **12.9×**).

2. **η changed SIGN.** The model was *above* NASA's measured η_poly (+0.0068); it is now marginally
   *below* it (−0.0013). η was never scoreable (no stated band) and still is not.

3. **The E-R9 "positive at EVERY measured flow" claim is RETRACTED.** HECC's impeller-only error is
   now positive at **5 of 6** measured flows; the **lowest** flow crossed zero to **−0.17 %**. The
   headline argument (positive at the compared grid point, growing with flow, same order as the
   stage error) **stands** — but it stands on five points, not six. The generator's assert was
   changed to guard the *load-bearing* claim (the sign at the compared grid point) rather than the
   one that died.

4. **The model chokes at a LOWER flow.** More internal loss → lower ρ₂ → higher Cm₂ → the exit walks
   toward Mm = 1. HECC's choke onset falls **5.79 → 5.61 kg/s** (1.1752 → 1.1387 × design). Note the
   direction: the model chokes ~10 % **high** against NASA's measured 5.24 kg/s, so this moves choke
   flow **toward** the measurement (now +7.1 % high). **This does not close the gap and must not be
   read as doing so** — choke flow is set by throat area, P₀₂/√T₀₂ and γ, and a loss correction
   moving it 3 % cannot fix a 10 % structural error.

5. **CC3's decisive point now CHOKES under the `C3 f_c`-alone counterfactual.** f_c's extra internal
   loss, without C1/C2, chokes the impeller exit at ṁ_corr = 4.5633 kg/s. The adoption table's
   `C3 f_c` / CC3 cell is now **empty**, where it published +16.24 %. **This exposed a latent silent
   bug** — see §6.

6. **The vane-LE incidence moved TOWARD NASA's measurement.** It went −3.907° → **−4.362°**, against
   NASA's measured **−4.4°** — a number this test has been 0.5° away from for its whole life, now
   0.04° off. ⚠️ **THIS IS NOT EVIDENCE FOR THE FIX.** Nothing in the W̄ correction was chosen with
   the vane-LE incidence in view. It is recorded because it is an *independent* measurement the model
   was never fitted to, and it is the one place the fix landed on a NASA number it had no business
   landing on. **Reported, not banked.**

---

## 6. A latent silent bug the fix exposed

`preadoption_control.solve_cc3` and `correlation_audit.solve_cc3` both selected CC3's decisive
operating point with a bare:

```python
i = min(range(len(res)), key=lambda i: abs(res[i].mdot_corr - DECISIVE_MDOT_CORR))
```

`min` **always returns something.** When the decisive point itself fails to solve, `solve_all` simply
omits it — and `min` then hands back the **nearest surviving flow**, scored and published **under the
decisive point's name**, with no error and no warning. (When *no* point solves, it raises
"min() arg is an empty sequence", which is loud but uninformative.)

This was **unreachable until this fix**, because the decisive point always converged. Raising the
internal loss made CC3's exit choke, and the trap sprang.

**Both call sites now snap the decisive point against the FULL MEASURED list (never the solved one)
and RAISE if it is absent** — `DecisivePointChoked`. A cell with no value is reported as
`CHOKED`/`None`, never as a number borrowed from a neighbouring flow. This is the same silent-
substitution class as the defects in `docs/PHYSICS-RULES.md`, and it was found only because a
correction pushed the model into a region the old code had never been asked about.

---

## 7. Also in this change (neither is a physics change)

1. **The disc-friction "transcription artefact" caveat is WITHDRAWN — it was FALSE.**
   `ImpellerDiscFrictionDaily`'s docstring and `data/coefficients.md` called the leading `0.25` *"a
   possible transcription artefact in Kovář et al., reproduced exactly"*. **It is not an artefact. It
   is a unit conversion, and the code is correct.** Oh Table 6 prints
   `Δh_df = f_df · ρ̄ · **r₂²** · U₂³ / (4·ṁ)` — **r₂ squared, not D₂ squared.** Since `D₂² = 4r₂²`,
   writing it over D₂ costs exactly ¼: **the 0.25 IS the D₂→r₂ conversion.** The class returns
   **1.058×** Oh's value, and the whole residual is Kovář's clearance term inside `Kf`, not the
   prefactor. **The VERBATIM stamp is CORRECT and stays.**

2. **`eta_is` → `impeller_eta_is`, and it is not Oh's.** `solver.py` called it *"Oh, Yoon & Chung
   (1997)'s isentropic-efficiency split"*. Wrong twice: **(a)** Oh's Eq. (2) puts **six** internal
   mechanisms in the numerator, **including the vaneless-diffuser loss** — a *stationary* component —
   while our `internal_total` sums only the **seven impeller** losses. Same algebraic shape, different
   loss set. **(b)** The docstring's *"no stationary-component losses exist yet; diffuser is still
   None-only"* went **stale** the moment `Stage.components` was populated. Renamed, re-documented, and
   given the same explicit *"IMPELLER … NOT the stage value"* guard comment that `OperatingPoint.PR`
   and `.eta_poly` already carry.
   **The paper is NOT affected** — verified: it reports `stage_eta_poly_realgas` (post-diffuser,
   post-EGV, real-gas exponent), which is a different field and is untouched by the rename. The only
   consumer of `eta_is` was `my_scripts/fc_adoption_probe.py`, updated.
