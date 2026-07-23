# 32 — W3c · **THE EXPERIMENT MATRIX**

**Date:** 2026-07-22 · **Branch:** `feat/nasa-hecc` · **Status:** ✅ **APPROVED TO EXECUTE**
**Governs:** every remaining W3c run. **Supersedes** `plans/29` §5's task list (C2–C6).
**Binding:** `plans/27` §0.1 · `plans/29` §4 (prereg, SIGNED `ec24419`) · `docs/DO-NOT-FIT.md`

> **ONE COMMIT, ONE CATEGORY.** Category 1 = DEFECT (code ≠ what it claims) — permitted freely.
> Category 2 = SELECTION among PUBLISHED models — permitted under `plans/29` §4.
> **Category 3 = COEFFICIENT TUNING — FORBIDDEN. No experiment below is category 3.**

---

## 0. Done — the state this matrix starts from

| id | what | commit | result |
|---|---|---|---|
| **C0** | W3a instruments tracked | `032bedc` | 493 → green |
| **C1** | throat continuity defect (Dixon Eq. 7.60) | `61a5ff0` | **map did NOT move → NOT B5** |
| **A0** | source audit; candidate table rebuilt; **prereg SIGNED** | `ec24419` | D3 collapsed into C1; D2 blocked; G11 closed at `.652` |
| **K1** | vaneless held-out test | `8593cc2` | ✅ **CONFIRMED — collapse is VANED-SPECIFIC. O1 sharpens.** |
| **—** | figure (tracked generator) | `0ca18fe` | 3 panels |
| **E1a** | Galvas `Cp**` 120 values transcribed from scan | `6874246` | 9 guards green |

**Baseline for everything below:** vaned map at `032bedc`, ledger `48d41294223c`
(`findings/MAP-TRACKER.md`). **Every experiment appends a snapshot before and after.**

---

## 1. THE MATRIX

**Ordering rule that decides the whole sequence:** *fix what is wrong before choosing between
models.* Running a recovery-law bake-off on top of a 1.9×-wrong solidity would push **both**
candidates through the same distortion and select on the residue. **Track F runs first.**

| # | experiment | cat | changes | prereq | selects on | held out | pre-committed outcome |
|---|---|---|---|---|---|---|---|
| **F1** | **Vane chord: meridional → true** | **1** | `VanedDiffuser.chord` | — | **nothing** (defect) | whole map | F1a / F1b / F1c (§2) |
| **F2** | **Exit (dump) loss — the missing mechanism** | **2** | new named candidate | F1 | HECC 70 % `Cp` | other lines, vaneless, Eckardt, CC3 | B1–B4 |
| **F3** | **Roughness in `Cf`** | **2** | new named candidate | F1 | HECC 70 % `Cp` | as F2 | B1–B4, or **BLOCKED** |
| **E1b** | **Implement D1 (Galvas) as a candidate** | **2** | new named class | F1 | — (build only) | — | builds or blocked |
| **E2** | **Score D0 vs D1 vs F2 vs F3** | **2** | nothing | E1b, F2, F3 | **HECC 70 % Nc ⇒ TRAINING** | — | B1–B4 |
| **E4** | **Transfer of the winner** | — | nothing | E2 | — | 75–105 %, vaneless, **Eckardt**, **CC3** | **B1 or B2** |
| **H1** | **Does the choking element switch with speed?** | — | nothing | C1 | — | all speeds | prediction, not scored |
| **E6** | **Adjudicate + write up** | — | docs | all | — | — | `findings/32` + the register, §8 |

### Explicitly NOT in this matrix

- ❌ Any change to `f_inc`, `Cf`'s **value**, `choke_*`, or any `FROZEN` key. **Category 3.**
- ❌ A throat discharge coefficient `Cd`. Forbidden by name, `DO-NOT-FIT.md` §1a, guarded by test.
- ❌ Widening Galvas's table past `M_th` 0.8 / `AR` 5.0 / blockage 0.12. `plans/29` §4.3.
- ❌ Applying a slip model to the diffuser. Physics rule 8.
- ❌ Rodgers Fig. 6, Sovran–Klomp charts, Gong 2014, Yang 2023, Aungier 1990. All blocked
  with reasons in `findings/30` §2.3.

---

## 2. F1 — the chord defect, in full

### The defect
`VanedDiffuser.chord` is documented *"**True** vane chord"*. The value supplied
(`hecc_stage.py`) is `2.097 in = 0.053264 m`, which is **exactly `r4 − r3`**. Its extractor's
own docstring says what it really is: `blade_angles_chord` → *"(r_le, beta1b, r_te, beta2b,
**meridional chord**)"*.

| quantity | configured | true (code's own fallback `(r4−r3)/cos β̄`) | ratio |
|---|---|---|---|
| chord | 0.053264 m | **0.101007 m** | **1.896×** |
| solidity `chord/pitch` @ r4 | 0.596 | **1.130** | 1.896× |

> ### ⚠️ SUPERSEDED BY THE EXECUTION OF F1 (`f0c8618`). The column above is the PLAN'S ESTIMATE.
> F1 did **not** adopt the `(r4−r3)/cos β̄` fallback in this table. It adopted the **TRUE 3-D
> CAMBERLINE ARC** (`arc_len_m`, NASA Appendix C), the same method the impeller already used:
> **chord = 0.128920 m** (not 0.101007 m) and **chord_splitter = 0.075065 m**, giving
> **solidity 0.596 → 1.4419** (not 1.130) and **`Z_eff_loading` 33.4575 → 31.6451**.
> The 0.101007 m / 1.130 figures are the pre-execution ESTIMATE and are not the shipped
> geometry. Two downstream quantities moved with it: the frozen diffuser exit flow angle
> (`\DiffExitAngle`, was 46.445°) and the Lieblein `Df` range (`\DfDiffuserLo`/`\DfDiffuserHi`,
> was 0.996–1.1265). **Quote the macros; do not retype either the old or the new value.**

**The impeller already does this correctly.** `blade_length_estimates` **explicitly REJECTED**
the meridional/`cos β` estimate in favour of the true 3-D camberline arc length (0.237875 m).
**Two conventions for the same quantity in adjacent components** — the exact signature the R10
note in `diffusion.py` already caught once for `d_h`.

### Why it hid: the two effects have opposite sign
- solidity σ sits in **`Df`'s denominator** → understating σ **inflates `Df`** → **overstates**
  blade loading (the dominant term, 4053 J/kg at φ = 0.756);
- the friction path length is **understated** → **understates** friction (593 J/kg).

**Net direction is unknown before the run, and that is precisely why it is measured, not
predicted.**

### Method
1. **Guard test FIRST, watched to fail.** Assert the resolved chord exceeds the meridional
   extent for a staggered row, and that `solidity > 1` at r4. Assert **no new coefficient**.
2. Prefer the **true camberline arc length from NASA Appendix C** if the extractor can produce
   it (same method the impeller uses). **Fallback:** the code's existing `(r4−r3)/cos β̄`.
   **Whichever is used is declared.** No blend, no factor, no tuning.
3. `map_tracker --append` **before and after**.

### 🔒 Pre-committed outcomes — declared BEFORE the run
| | condition | reading |
|---|---|---|
| **F1a** | map moves **materially** and `Cp` shape improves | the diffuser residual was **partly a geometry defect**. Reported FIRST, before any bake-off, exactly as C1's B5 would have been |
| **F1b** | map moves materially and `Cp` gets **worse** | still the correct geometry. **A defect fix is not conditional on the answer it gives.** Reported, kept |
| **F1c** | map barely moves | the two opposing effects cancel. Reported as a **null**, and the bake-off proceeds on correct geometry |

> **F1 is kept in ALL THREE cases.** It is a defect. Reverting it because the residual grew
> would be selecting geometry to fit data — category 3 by the back door.

---

## 3. F2 — the exit (dump) loss

`VanedDiffuser` has exactly four mechanisms: `incidence`, `friction`, `blade_loading`,
`choke_onset`. **There is no exit / sudden-expansion loss.** For a channel discharging into an
annulus at **AR = 4.11**, that is a real omission, not a modelling simplification.

**Source requirement (skill §1, all four or blocked):** equation + published coefficients +
stated validity range + a reproducible test. **Candidate sources, to be OPENED first —
holding is not reading:** Agromayor 2019 (annular diffuser model, held), Kosuge 1982 (stall
limits, held), Galvas's own diffuser-loss equation (p. 7, **cut off in OCR — must be read off
the scan**), Dixon §7.12 (`ηD`, `Cp`, total-pressure recovery definitions).

**If none supplies all four → F2 is reported BLOCKED with the reason, and the missing exit
loss is itself a stated finding.** A gap named is a result.

---

## 4. F3 — roughness

`grep` over `turbodesign/centrifugal/`: **no roughness term anywhere.** `Cf` is one frozen
constant with no Reynolds or relative-roughness dependence.

> ### 🛑 F3 IS BLOCKED UNLESS HECC's SURFACE FINISH IS DOCUMENTED.
> A relative roughness that is **chosen** rather than **measured** is a free parameter wearing a
> physics costume — and it would close the gap smoothly, which makes it maximally dangerous.
> **Step 1 is to search NASA/CR-2014-218114 for a machined-finish or Ra specification.**
> **No documented finish ⇒ F3 is not run, and is reported as blocked.** Not estimated. Not
> "typical for investment casting."

---

## 5. Context that constrains F1–F3 — the channel geometry

| quantity | HECC | published threshold |
|---|---|---|
| **L/W** | **2.528** | Clements & Artt 1988 (via Dixon §7.11): **> 2.13 → recovers no more than a VANELESS diffuser**; > 3.7 → no further gain |
| equiv **2θ**, meridional length | **63.2°** | Dixon §7.11: design practice **8–10°** to control separation |
| equiv **2θ**, true streamwise length | **36.0°** | same |
| **AR** (exit **ANNULUS** / throat, `0.024602/0.005983`) | **4.112** | Galvas table 1.2–5.0 (inside) |

*(⚠️ **4.112 is the ANNULUS/throat ratio and is correct as such** — it is the right number for the
L/W and 2θ channel-geometry argument in this table. It is **NOT Galvas's `AR = A6/A5`**, whose `A6`
is the CHANNEL exit area: `findings/32` §4.1 derives that as **3.2965**. Both sit inside 1.2–5.0,
so the range guard cannot arbitrate — which is why the distinction is written out here.)*

**This is consistent with K1 and is the strongest physical story we have:** Clements & Artt say
that past L/W = 2.13 a vaned channel gives no more than vaneless; HECC sits at **2.53**; and K1
measured the vaned build **worse** than vaneless (+14…+27 % vs ~0). An over-long, over-diverged
channel is what that looks like.

> ⚠️ **STATED, because the number is seductive:** "equivalent 2θ" treats a radial cascade as a
> straight-walled channel. In a radial diffuser much of the area growth is the **pitch growing
> with radius** (2πr/Z), which is not diverging walls. **36–63° is indicative, not a verdict,
> and separation is NOT claimed from it alone.** It motivates F2; it does not prove it.

---

## 6. Gates

| gate | question | blocks | status |
|---|---|---|---|
| **G5** | campaign spread — what band is meaningful? | band | ✅ **4.94 %** at 70 % Nc; high-speed values are artefacts |
| **G10** | do 96 taps reduce to a meanline `Cp`? | metric | ✅ at the **endpoint**; ❌ inside the passage (spread → 1.76) |
| **G11** | Galvas `PREC3` digit | E1a | ✅ **CLOSED at `.652`** |
| **G12** | does any candidate transfer at ONE coefficient set? | E4 | 🛑 **open — the whole claim rests here** |
| **G13** | is HECC's surface finish documented? | F3 | 🛑 **open — F3 blocked until answered** |
| **G14** | can the true camberline arc length be extracted for the diffuser? | F1 | 🛑 open — fallback declared |

---

## 7. What no outcome of this matrix may do

Per `plans/27` §0.1, restated because it binds every row above:

- ❌ conclude **"the model is validated"**.
- ❌ soften or remove the **three-machine falsification**. The confound needs a fourth machine
  we do not hold. **M4 is TERMINAL.**
- ❌ report only the winner. **Every candidate gets a row, including losers**, and the count of
  candidates tried is part of the result.
- ✅ It **may** relocate, sharpen or partially retract **O1** — and K1 already has.

---

## 8. DELIVERABLE — the candidate register, STUDY DOCUMENTATION. **Do not lose this.**

**File:** `docs/new-nasa-data/findings/tables/candidate-register.tex` (written 2026-07-22).
**Owner:** task **E6**. **This is documentation of the diffuser-loss study, NOT a paper section.**

> ### ⛔ THERE IS NO v3 PAPER, AND THIS DOES NOT CREATE ONE.
> An earlier draft put this under `docs/paper/v3/`, which invented a paper tree that does not
> exist and implied a v3 was underway. It is not. The register lives with the study that
> produced it. It is written as `\input`-able LaTeX **only so that it can be lifted into a
> paper unchanged when there is one** — the format is a convenience, not a claim.
>
> **Deliberately parked** until the bake-off has a result: the register's content changes the
> moment E2 scores D0 vs D1, and writing paper prose around an unfinished result invites
> writing the conclusion before we have it.

> ### WHY IT IS A TABLE IN THE PAPER, NOT AN APPENDIX NOTE
> **A bake-off that reports only its winner is a silent multiple comparison.** The COUNT of
> candidates tried, and the REASON each loser fell, are part of the result. Currently:
> **2 in the contest, 8 blocked, 3 predictions.** Blocked entries name *why* — "not held" is
> distinguished from "not applicable", because the first tells the next reader that there is
> something to go and get.

### 8.1 Numeric policy — the register must not become a stale-number farm
Cells are exactly two kinds and they are not interchangeable:
- **bibliographic / structural** (author, year, equation number, page, the algebraic form of a
  published equation, the blocking reason) → **literals are legitimate**: they are properties of
  the LITERATURE and cannot go stale when our model changes;
- **model output** (anything our solver computed) → **macros only, never typed.**

### 8.2 🛑 MACRO DEBT — the table does not compile until these exist
Add to `my_scripts/paper_numbers_tex.py` before E6:

| macro | what |
|---|---|
| `\DfDiffuserLo`, `\DfDiffuserHi` | Lieblein `Df` range on the 70 % Nc line |
| `\DiffExitAngle` | the frozen Carter exit flow angle |
| `\VaneArcMain` | true 3-D camberline arc, m (F1) |
| `\VaneChordMeridional` | the superseded meridional chord, m (F1) |
| `\GalvasNvalues` | count of tabulated `Cp**` values |

Until then the table raises **"Undefined control sequence"** — **which is the correct failure.**
A missing macro is loud; a stale digit is silent. Do not "fix" it by typing the number.

### 8.3 Rows that must be re-checked at E6, not copied forward
- Every `\inflight` dagger (D1's loss conversion and `Cp := 0`) — **remove only when the guards
  are green AND committed.** They are not results while the marker stands.
- The **common-omission footnote**: no published exit/dump law exists in what we hold, so the
  `AR = 4.11` dump is absent from **both** arms. That keeps the comparison internally valid and
  neither arm absolutely correct. **Both halves get reported.**
- The **stated-range footnote**: D0 outside Lieblein's fitted limit; D1 inside Galvas's axes on
  the selection line and *leaving* them above ~85 % Nc — reported as a stated-limit failure,
  never extrapolated.

---

## 9. FOLLOW-UP (queued, NOT part of the bake-off) — `FROZEN[...]` typing hole

**Reported by the maintainer 2026-07-22, from a Pylance diagnostic on `ExitGuideVanes.Cf`.**

`coefficients.Coefficient = Union[float, Tuple[Tuple[float, float], ...]]` — the union exists
because some entries genuinely ARE tables (the real-gas `cp(T)` pairs). So every scalar field
defaulted from `FROZEN[...]` is statically `Coefficient`, not `float`:

    Cf: float = FROZEN["diffuser.egv.cf"]   # Coefficient is not assignable to float

**Runtime is correct** — those entries are scalars — so this is a typing hole, not a bug. It
affects every such field in `diffusion.py` (`VanedDiffuser.Cf`, `f_inc`, the four `choke_*`,
`VanelessSpace.Cf`, both `ExitGuideVanes` fields), not just the one the diagnostic landed on.

**Fix (category 1 — types only, no physics, no coefficient):** a typed accessor in
`coefficients.py` rather than a cast at each call site —

```python
def scalar(key: str) -> float:
    """A FROZEN entry that must be a single number. Raises if it is a table."""
    v = FROZEN[key]
    if not isinstance(v, float):
        raise TypeError(f"{key!r} is a table, not a scalar coefficient")
    return v
```

This also buys a REAL guard: pointing a scalar field at the `cp(T)` table would fail loudly
instead of silently producing nonsense downstream.

> ### ⛔ DO NOT APPLY UNTIL THE BAKE-OFF IS ADJUDICATED (E6).
> `diffusion.py` holds **D0, the CONTROL**. It must stay byte-identical for D0-vs-D1 to mean
> anything, and E2/E4 run under the hard constraint that
> `git diff turbodesign/centrifugal/diffusion.py` is empty. Editing the control mid-experiment
> to silence a type annotation would invalidate the comparison. **Queued deliberately; commits
> on its own afterwards.**
