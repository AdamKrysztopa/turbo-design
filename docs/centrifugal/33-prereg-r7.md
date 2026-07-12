# E-R7 — PRE-REGISTRATION: is `Z` really inert in the mixing loss? The STALLED branch.

**Status: LOCKED. Committed BEFORE the sweep was run.** Scored in `34-r7-result.md`.
A pre-registration is a historical record. It is superseded, never edited.

---

## 1. The gap this closes

**E-R2b / F5 killed the blade-count mechanism** (`02-experiment-register.md` §F5, G8): the Aungier
mixing loss is **bit-identical from Z = 25 to Z = 1 000 000** on all three machines. The cause is
structural — the branch

```
W_sep = W2                if D_eq <= 2      <- Z drops out ENTIRELY
      = W2 * D_eq / 2     if D_eq >  2      <- Z is LOAD-BEARING (via dW, and W_max)
```

and **all three DECISIVE points sit on the unstalled side** (`CURRENT-NUMBERS.md` §5: Eckardt 1.9986,
HECC 1.7869, CC3 1.8737).

> ### 🛑 BUT E-R2b ONLY EVER TESTED THE DECISIVE POINTS.
> **Two of Eckardt's five measured points are on the STALLED branch** (`CURRENT-NUMBERS.md` §4):
>
> | rpm | ṁ [kg/s] | D_eq | branch |
> |---|---|---|---|
> | 14 000 | 4.53 | **2.2115** | **STALLED** |
> | 18 000 | 7.40 | **2.1293** | **STALLED** |
>
> **There, `Z` is load-bearing** — and the **18 000 rpm point is the one F3's same-Mach argument leans
> on** (M_w1s = 0.857, the machine carrying the negative sign at HECC's own Mach number).

`24-the-map.md` §2a's *"Z is inert on all three"* is therefore **true only at the decisive points**, and
it is stated without that qualifier. **A claim that is true where it was tested and untested where it
is load-bearing is not a refutation — it is an untested generalisation.**

---

## 2. What will be run

Sweep `Z` through the **mixing term only**, at Eckardt Rotor O's **two stalled points**, and at its
decisive point as a **negative control** (where E-R2b predicts exactly zero movement).

- `Z ∈ {1, 5, 10, 15, 25, 30, 50, 100, 1 000, 1e6}` — spanning far past any defensible blade count,
  because the point is to find the term's **structural** sensitivity, not a plausible one.
- **`turbodesign/` IS NOT TOUCHED.** The sweep is a probe, as in E-R5 and E-R6.
- **NOTHING IS ADOPTED. NOTHING IS TUNED.** The frozen set is a CONTROL.

---

## 3. Predictions — LOCKED

| # | prediction | FALSIFIED IF |
|---|---|---|
| **P1** | At the **decisive** point (D_eq = 1.9986, unstalled), `Δh_mix` is **bit-identical** across the whole `Z` sweep. *(A negative control: this is E-R2b's own result, re-run. If it moves, the probe is broken and nothing else in this document may be believed.)* | it moves at all ⇒ **the probe is broken. STOP.** |
| **P2** | At the **two STALLED points**, `Δh_mix` **DOES** move with `Z` — the term is **not** structurally inert there. | it does not move ⇒ `Z` is inert on the stalled branch too, E-R2b's refutation is **broader** than claimed, and `24-the-map.md` §2a can stand as written. |
| **P3** | ⭐ **But the PR movement is SMALL — under 0.5 pp across the entire `Z` sweep**, so **no sign flips** and **E-R2b's conclusion survives**: the blade-count mechanism stays dead. *(Rationale: the Phase-B retraction showed the D_eq = 2 branch is C0-continuous and worth ~0.01 pp. But **"expected" is not "measured", and this project has been wrong about exactly this before** — R9 predicted a −15.3 % mixing change and got +0.16 %.)* | **PR moves ≥ 0.5 pp ⇒ E-R2b's refutation is NARROWER than claimed, the blade-count mechanism is NOT dead on the stalled branch, and `24-the-map.md` §2a MUST say so.** ⚠️ **And because the 18 000 rpm point is the one F3's same-Mach argument leans on, a large movement there would undermine the Mach gate itself. SAY SO.** |
| **P4** | **No sign flip on any Eckardt point** at any `Z`. H_doctrine survives. | **any sign flip ⇒ H_doctrine is in question and THAT is the headline.** |

---

## 4. Frozen controls at time of locking

```
HEAD                       f616ee4
git status --short         (empty)
uv run pytest -q           347 passed, 4 xfailed
uv run pytest tests/validation/ -q   124 passed
git hash-object data/coefficients.md 47a5a94f9512825e05e2796f2d39e727ad8b8279
```
