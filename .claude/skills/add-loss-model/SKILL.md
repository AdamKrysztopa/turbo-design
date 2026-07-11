---
name: add-loss-model
description: Add a turbomachinery loss correlation with the correct internal/parasitic classification, a mandatory source citation, and a test that reproduces the source paper's worked example. Use when adding or modifying any loss or slip correlation.
---

# Add a Loss Model

~12 correlations are being added (Oh–Yoon–Chung 1997 + Aungier's choke and entrance-diffusion).
This keeps all of them consistent and traceable.

## Step 1 — Classify it. This is physics, not bookkeeping.

| Kind | Effect | Examples |
|---|---|---|
| **internal** | Destroys P₀. **Does not change the work input.** | incidence, blade loading, skin friction, clearance, mixing, shock, entrance diffusion, choke |
| **parasitic** | **Adds work** (raises T₀₂). Adds **no** pressure. | disc friction, recirculation, leakage |

The efficiency is:

> η = (Δh_Euler − Δh_internal − Δh_static) / (Δh_Euler + Δh_parasitic)

Parasitic sits in the **denominator**, internal in the **numerator**.

⚠️ **Lumping them into a single `Yp` makes the efficiency rollover unreproducible at any
coefficient value.** That is exactly why the upstream code's η falls monotonically with speed
instead of peaking. Getting this classification wrong is not a rounding error — it makes a
whole class of behaviour unreachable.

## Step 2 — Cite the source. No exceptions.

Every empirical coefficient carries: **author, year, equation number**.

```python
class ImpellerSkinFrictionJansen(LossModel):
    """Skin-friction loss.

    Source: Jansen, W. (1967), "A Method for Calculating the Flow in a
            Centrifugal Impeller when Entropy Gradients are Present",
            Eq. 12.
    Validity: subsonic impellers, Re > 1e5.
    """
    kind = "internal"
```

- Anything you cannot trace to a primary source: mark `# UNVERIFIED` **in the code**, and say so
  in the PR. Known-unverified today: Wiesner's limiting radius-ratio constants (8.16,
  exponent 3); the factor-of-2 discrepancy between body and appendix of Qiu's F-factor;
  Aungier's volute/vaned-diffuser coefficients.
- **Never copy code from CIMdes** — it is GPL-2.0 and would contaminate this NASA-derived
  package. Read it for physics; take the equation from its *primary* literature source.
  (`radcomp` is MIT and safe to borrow from, with attribution.)

## Step 3 — Guard the validity range

A correlation used outside its fitted range is an **error, not an extrapolation**. Warn or raise.

⚠️ **Never apply a slip model to a vaned diffuser.** With ω = 0 the Coriolis term vanishes and
the derivation collapses. Use Carter's rule there. Raise — do not silently compute.

## Step 4 — Wire it up, and prove it isn't dead

The upstream failure mode: 14 loss models declared `LossType.Enthalpy`, the solver handled only
Pressure/Polytropic/Entropy, and they all silently fell through to `Yp = 0`. **A loss-free
impeller. No error. No warning.**

**Assert your model actually changes the answer.** A model that contributes nothing is worse
than one that errors.

## Step 5 — Test it

Two tests, both required:

1. **Reproduce the source's worked example.** If the paper gives numbers, hit them.
2. **Assert the classification invariant:**
   - `internal` → lowers P₀₂, **leaves T₀₂ unchanged**
   - `parasitic` → raises T₀₂, **leaves P₀₂ unchanged**

```python
def test_disc_friction_is_parasitic():
    """Parasitic loss adds work without adding pressure."""
    before, after = run_stage(with_loss=None), run_stage(with_loss=ImpellerDiscFrictionDaily())
    assert after.T02 > before.T02          # adds work
    assert after.P02 == approx(before.P02) # adds no pressure
```

## Step 6 — Record any coefficient change

If you change a coefficient from its published value, it goes in `data/coefficients.md` with a
justification and the list of cases it was validated against.

**One coefficient set. All machines. No per-machine retuning.** A coefficient tuned to rescue a
single case has not fixed anything — it has hidden something.
