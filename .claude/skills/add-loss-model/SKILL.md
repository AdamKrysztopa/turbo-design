---
name: add-loss-model
description: Add or change a turbomachinery loss or slip correlation — classify it internal vs parasitic, cite its primary source, guard its fitted range, and test it against the source's own worked example. Use when adding, wiring up, or editing any loss model, slip factor, or empirical coefficient; when a configured loss appears to do nothing; when asked whether a correlation is traceable or needs a citation; or before changing any published constant. Trigger phrases include "add skin friction", "wire up disc friction", "add a slip model", "where does this coefficient come from".
---

# Add a Loss Model

Six steps. Steps 1 and 4 are the ones that fail silently.

## Step 1 — Classify it. This is physics, not bookkeeping.

| Kind | Effect | Examples |
|---|---|---|
| **internal** | Destroys P₀. **Does not change the work input.** | incidence, blade loading, skin friction, clearance, mixing, shock, entrance diffusion, choke |
| **parasitic** | **Adds work** (raises T₀₂). Adds **no** pressure. | disc friction, recirculation, leakage |

The efficiency is:

> η = (Δh_Euler − Δh_internal − Δh_static) / (Δh_Euler + Δh_parasitic)

Parasitic sits in the **denominator**, internal in the **numerator**.

Lumping them into a single `Yp` makes the efficiency rollover unreproducible **at any coefficient
value** — it puts a whole class of behaviour out of reach, so no amount of later tuning recovers it.
That is why the classification is decided first and not adjusted afterwards.

## Step 2 — Cite the source. No exceptions.

Every empirical coefficient carries **author, year, equation number**. Match the declaration form the
module already uses — `kind` is a `ClassVar`, not a plain attribute, and typing enforces it:

```python
class ImpellerSkinFrictionJansen(LossModel):
    """Skin-friction loss.

    Source: Jansen, W. (1967), "A Method for Calculating the Flow in a
            Centrifugal Impeller when Entropy Gradients are Present",
            Eq. 12.
    Validity: subsonic impellers, Re > 1e5.
    """

    kind: ClassVar[Literal["internal", "parasitic"]] = "internal"
```

- Anything you cannot trace to a primary source: mark `# UNVERIFIED` **in the code**, and say so in
  the PR. `docs/SOURCES.md` is generated from these citations and guarded by a test — never hand-edit it.
- **Never copy code from CIMdes** — GPL-2.0, and it would contaminate this NASA-derived package. Read
  it for physics; take the equation from its *primary* literature source. (`radcomp` is MIT and safe
  to borrow from, with attribution.)

## Step 3 — Guard the validity range

A correlation used outside its fitted range is an **error, not an extrapolation**. Warn or raise.

**Never apply a slip model to a vaned diffuser.** With ω = 0 the Coriolis term vanishes and the
derivation collapses — the result is a plausible number with no physics behind it. Use Carter's rule
there, and raise rather than silently compute.

## Step 4 — Prove it isn't dead

A loss model can be fully implemented, correctly cited, configured — and contribute exactly nothing,
because the solver never consumes the `LossType` it declares. There is no error and no warning; you
get a loss-free machine that looks converged. (This is a live property of the upstream package, not a
hypothetical; CLAUDE.md carries the details and the count.)

**Assert your model actually changes the answer.** A model that contributes nothing is worse than one
that errors.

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

If you change a coefficient from its published value it goes in `data/coefficients.md` with a
justification and the cases it was validated against. Read `docs/DO-NOT-FIT.md` first — it lists what
must never be fitted, and most candidate "improvements" to a coefficient are on it.

**One coefficient set. All machines. No per-machine retuning.** A coefficient tuned to rescue a
single case has not fixed anything — it has hidden something.

---

**Choosing *between* published correlations is a different task** with its own rules (declare the
metric first, run every candidate, hold out data). Use the `model-bakeoff` skill for that; this skill
covers implementing one correlation correctly.
