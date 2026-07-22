# 31 — W3c · **K1 CONFIRMED**: the collapse is VANED-SPECIFIC

> ## ✅ PRE-REGISTERED. K1 is declared in `plans/29` §4.4, signed at `ec24419`, **before this ran.**
> K1 is a **prediction test**, not a model score. It touches no coefficient and selects nothing.
> `plans/27` §0.1 binds: this does **not** say the model is validated, and **M4 stays terminal**.

**Date:** 2026-07-22. **Prediction under test:** Kurz, Brun et al., *Operation of Centrifugal
Compressors in Choke Conditions*, METS2 2013 —

> *"**Vaneless diffusers offer no particular challenge for operations in choke**"*, whereas
> vaned diffusers *"may show the same behavior described for the impeller inlet, and choke at
> high negative incidence angles and high velocities."*

**Reproduce:**
```bash
uv run python my_scripts/map_tracker.py --config vaned        --append
uv run python my_scripts/map_tracker.py --config vaneless_bmi --append
```

---

## 1. The result

Both builds share the **same impeller, same inlet, same speeds**. Rows are `DFLAG=1`, and the
two families are **snapshotted separately and never pooled**. Top (highest-flow) row of each
speedline; residual is `100·(TPR70_model/TPR70_measured − 1)`:

| Nc | **vaned** ṁ_c | **vaned** resid % | **vaneless** ṁ_c | **vaneless** resid % |
|---|---:|---:|---:|---:|
| 85 % | 3.9181 | **+27.23** | 4.1351 | **−0.37** |
| 90 % | 4.3261 | **+21.76** | 4.4528 | **+0.06** |
| 95 % | 4.7702 | **+14.29** | 4.8779 | **+0.70** |
| 100 % | 5.2436 | **+20.31** | 5.2950 | **+2.26** |

> ### 🛑 THE OBVIOUS CONFOUND IS DEAD, AND IT DIED IN THE RIGHT DIRECTION.
> The first objection to this comparison is *"the vaneless rig was simply never throttled as
> close to choke."* **It was throttled FURTHER.** The vaneless build reaches a **higher**
> corrected flow than the vaned build at **every one of the four shared speeds**.
>
> So the vaneless build is pushed harder, and does not collapse. **The comparison survives the
> objection that would have killed it.**

### Why, mechanically — the choke margins agree

Tightest element on each build, at the top row (`ṁ/ṁ_choke`):

| Nc | vaned — tightest element | ratio | vaneless — tightest element | ratio |
|---|---|---:|---|---:|
| 85 % | VanedDiffuser geometric throat | **0.9529** | VanelessSpace exit annulus | 0.4602 |
| 90 % | VanedDiffuser geometric throat | **0.9473** | VanelessSpace exit annulus | 0.4577 |
| 95 % | VanedDiffuser geometric throat | **0.9385** | VanelessSpace exit annulus | 0.4617 |
| 100 % | VanedDiffuser geometric throat | **0.9254** | VanelessSpace exit annulus | 0.4623 |

The vaned build runs at **93–95 %** of its geometric-throat capacity. **The vaneless build has
no vaned throat at all**, and its tightest element sits at **0.46** — barely half. Kurz's
*mechanism*, not just his conclusion, is what the ledger shows: remove the vaned throat and the
element that was at 95 % of choke ceases to exist.

*(The `geometric throat` criterion is the one C1 wired in — Dixon Eq. (7.60) / Galvas p. 6,
`findings/30` §1.1, §1.4. Before C1 this row would have read the exit annulus and shown ~0.33.)*

### On the φ-binned residuals — a trap, recorded

The snapshot's φ bins **cannot** be compared across builds. `phi = ṁ_c / max(ṁ_c)` **on that
speedline** (`speedline_anatomy.py:218`) — a per-line normalised coordinate, so **every**
speedline of **every** build has a φ = 1.00 row by construction. Matching on φ matches "each
rig's own last point", not an operating condition. The comparison above is therefore made at
**matched speed and actual corrected flow**, with the choke margin quoted beside it.

---

## 2. What this changes

### 2.1 It SHARPENS O1 — which `plans/27` §0.1 explicitly permits

**O1 as it stands:** the residual is localised downstream of station 3 — *diffuser + bend + EGV,
as a **bucket***.

**What K1 adds:** delete the vanes and the residual **goes away** (+27.23 % → −0.37 % at 85 %
Nc), at **higher** flow, on the **same impeller**. The bend and the EGV are present in both
builds. Therefore:

> **The residual is specific to the VANED DIFFUSER — not to the downstream bucket, and not to
> the impeller.** The impeller model is **exonerated at high flow** by a build that shares it.

This is the *"materially stronger paper"* outcome `plans/27` §0.1 named in advance:
*"the residual is in [component X]"* rather than *"somewhere downstream"*.

### 2.2 It raises the stakes on D1 correctly

D1 (Galvas) acts on the vaned diffuser. K1 says that is **the right component**, so a D1 win
would be mechanism, not coincidence — which is exactly why the prereg ordered K1 **before** any
promotion. **K1 having passed does not make D1 more likely to work.** It removes one way for a
D1 win to be meaningless.

### 2.3 What it does NOT do

- ❌ **It is not a Cp test.** The vaneless build has **no vaned-diffuser tap array** — there are
  no vanes to instrument. That is physics, not a missing file, and the tracker now says so
  rather than emitting an empty field. K1 is tested on TPR70 only.
- ❌ **It does not validate the model.** The vaneless residual being ≈ 0 is one build on one
  machine; `plans/27` §0.1 forbids the sentence and it is not written here.
- ❌ **It does not touch the three-machine sign split.** Same machine, two builds. **M4 is
  terminal.**
- ❌ **It selects nothing and fits nothing.** No candidate has been run. `git diff --stat
  turbodesign/` is empty at this document's commit.
- ⚠️ **It is one prediction from a symposium tutorial with no equation.** Kurz is admissible as
  a *prediction*, never as a *model* (`findings/30` §1.2). Confirmed here on one machine's two
  builds — **consistency at scale would need a second machine with both builds, which we do not
  hold.**

---

## 3. A defect found on the way, and fixed

`map_tracker.py` had no `--config` flag, so K1 **could not be run from a tracked command** at
all. Adding it exposed a second trap: the vaneless decoder key is **`vaneless_bmi`**, not
`vaneless`, and passing the friendly name matched **zero rows** and produced a clean, plausible,
**0-row snapshot** — which reads as *"the vaneless build does not droop"* rather than *"you
asked the wrong question."* The choices are now constrained to real decoder keys so that
failure mode cannot recur.

> **A silent empty result that confirms your hypothesis is the most dangerous output a tracker
> can produce.** It was caught only because 0 rows was implausible on its face.
