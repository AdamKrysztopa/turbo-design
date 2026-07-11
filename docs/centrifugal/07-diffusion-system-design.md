# Items 6 + 7 — the diffusion system, and why it is THE GATE

## The problem it exists to solve

The model currently ends at the impeller trailing edge (`diffuser=None`). That means its
two headline outputs are **comparable to nothing**:

| | model (impeller-only) | NASA (stage) |
|---|---|---|
| PR | 5.402 | 4.6847 |
| η_poly | 0.9013 | 0.8553 |

Those columns are not the same quantity. The model has not yet paid the diffuser's and
EGV's losses, so of course its PR is higher and its η is higher. **Nothing can be
concluded from either number.**

So exactly one output is constrained: ψ. And an overfitting audit showed what that
permits — ψ is a one-parameter family in backsweep (slope 0.0066/deg, spanning 0.069
across NASA's own quoted band against a gate half-width of 0.030). Along a continuous
(backsweep, Z_eff) ridge, ψ = 0.81 is hit exactly while **PR varies only 5.20–5.22 and η
only 0.909–0.912** — no model output can distinguish those parameter sets. The fit is
formally *unidentifiable*.

**A diffuser is not "one more component". It is the thing that makes the model
falsifiable.** With a stage exit, PR, η and ψ become checkable *simultaneously*, and a
one-parameter family cannot satisfy three independent constraints. That is the whole
point of this slice; the pressure recovery is almost incidental.

## What we have — and it is more than expected

NASA Table 2 gives the complete flow-path geometry:

| quantity | value | SI |
|---|---|---|
| vaned diffuser inlet dia | 18.215 in | r₃ = 0.231331 m |
| vaned diffuser outlet dia | 22.398 in | r₄ = 0.284455 m |
| diffuser channel height | 0.559 in | b₃ = 0.014199 m |
| vane/splitter pairs | 20 | Z = 20 (+20 splitters) |
| deswirl inlet dia (hub/shroud) | 23.663 / 24.594 in | — |
| deswirl exit dia (hub/shroud) | 23.737 / 24.610 in | — |
| deswirl axial chord | 2.438 in | 0.061925 m |
| deswirl vanes | 60 | — |

Two things to notice.

**The vaneless space is short**: r₂ = 0.21581 → r₃ = 0.231331, a radius ratio of **1.072**.
Small, but this is precisely where impeller/diffuser matching happens, and NASA itself
blames HECC's efficiency shortfall partly on *"an impeller/diffuser corrected flow-rate
mismatch (and associated incidence levels)"*. It does not get to be a free pass.

**There is a pinch**: the impeller exit blade height is 0.609 in but the diffuser channel
height is 0.559 in — an 8.2% contraction. That is a real geometric feature and it must
not be quietly dropped.

**And the vane metal angles are derivable.** Appendix C tabulates the vane surfaces:
C.25/C.26 (diffuser main vane), C.27/C.28 (diffuser splitter), C.29/C.30 (EGV), as
(x, r·θ, r) at 2 spanwise sections — the same convention as the impeller blade, so the
same cross-validated extraction applies (`my_scripts/extract_hecc_blade_angles.py`). The
vane angles are therefore **sourced, not guessed**, which is what keeps this slice from
adding more free parameters than it adds constraints.

## Architecture — a uniform component seam

```python
class StationaryComponent(Protocol):
    """Takes a flow state in, returns a flow state out. Owns its own LossSet."""
    def solve(self, inlet: FlowState, mdot: float, fluid: Air) -> FlowState: ...

Stage(
    impeller=Impeller(...),
    components=[
        VanelessSpace(r3=0.231331, b3=0.014199),
        VanedDiffuser(r3, r4, b=0.014199, n_vanes=20, n_splitters=20, ...),
        ExitGuideVanes(n_vanes=60, chord=0.061925, ...),
    ],
)
```

Solved in sequence. Each component is independently testable, reuses the internal/parasitic
loss machinery that already works, and adding a volute later costs nothing.

**Note on frames.** These are *stationary* rows: U = 0, so relative frame == absolute
frame, and rothalpy reduces to enthalpy. `T0` is conserved across every one of them
(no work is done). That is a strong, cheap invariant and each component gets a test
asserting it — a stationary component that changes `T0` has a bug, full stop.

## The physics, per component

### 1. Vaneless space (r₂ → r₃)

Free-vortex swirl with wall friction. Angular momentum would be conserved exactly
(`r·Vt = const`) in the absence of friction; friction is what actually sets the
diffuser inlet angle, and the inlet angle is what the vaned diffuser's incidence keys off.

Thin version: integrate the 1-D vaneless-diffuser equations in `r`

    d(r·Vt)/dr = -(cf · r · V · Vt) / (b · Vm)        # friction torque
    d(Vm)/dr   from continuity: rho·Vm·2πr·b = mdot
    dP/dr      from radial momentum

with `cf` a skin-friction coefficient (Cf = 0.005 typical; must carry a citation).
Deepen to the full Agromayor ODE later.

**Conservation check**: with `cf = 0` this must reduce EXACTLY to `r·Vt = const` and
`T0 = const`. That is the test.

### 2. Vaned diffuser (r₃ → r₄)

- **Deviation: Carter's rule.** ⚠️ `docs/PHYSICS-RULES.md` rule 7 is binding: a slip model must
  **NEVER** be applied here. With ω = 0 the Coriolis term vanishes and the slip
  derivation collapses. This is a cascade, not a rotor.
- **Incidence** off the derived vane LE metal angle — the same machinery as the impeller
  inducer, and the same reason it matters.
- **Loss**: skin friction + diffusion/blockage. Aungier's vaned-diffuser set.
- The 20 vanes + 20 splitters mean an effective vane count for deviation, exactly as with
  the impeller.

### 3. EGV / deswirl (axial)

Turns the flow back toward axial. 60 vanes, axial chord 0.061925 m. Carter's rule again
for deviation; a profile loss. NASA's stage exit is α = 34.3°, M = 0.18 — so the deswirl
does **not** fully axialise the flow, and a model that returns α_exit ≈ 0 is wrong.

## What we predict, BEFORE running it

Written down first, so that agreement means something and so that a "good" answer cannot
be rationalised after the fact.

We already know ψ misses **high**: 0.844 against NASA's 0.810, i.e. the model puts in ~4%
too much work. Therefore:

1. **Stage PR should OVERSHOOT NASA's 4.6847**, by roughly the work excess less whatever
   the diffusion losses take back. Expect ~4.8–5.1.
2. **Stage η should come out HIGH** (above 0.8553), because the loss set is still
   incomplete — three internal losses are identically zero (choke, entrance diffusion,
   and incidence's magnitude is untrustworthy), and the diffusion-system loss models are
   the thin first cut.
3. **α_exit** is the most honest check available, because it is nearly independent of the
   loss set — it is set by GEOMETRY and continuity.

   ⚠️ **CORRECTION (post-extraction).** The 34.3° in `data/hecc/design_point.csv` is the
   **MEASURED** rig swirl, NOT a design target. NASA's design intent is **15°**
   (`03-validation-matrix.md`: "measured 34.3° against a design intent of 14°"). The rig
   **under-turns by ~20°**. So a correct, geometry-driven model should land near **15°**,
   and a model tuned until it produced 34.3° would be reproducing a hardware defect by
   corrupting its deviation rule. This spec originally called 34.3° "NASA's stage exit",
   which is true but dangerously ambiguous — it would have made a *correct* model look
   wrong by 19° and invited exactly the wrong fix.

**If the stage PR lands exactly on 4.6847, that is now SUSPICIOUS, not reassuring.** It
would mean the 4% work excess is being cancelled by an equal and opposite excess of
diffusion loss — two errors agreeing. We have just been burned by exactly that pattern
(ψ = 0.8132 was backsweep error cancelling Z_eff error). Any such agreement must be
decomposed before it is believed.

## Anti-tuning rules for this slice

1. Vane angles come from Appendix C. They are geometry, not knobs.
2. Every loss coefficient is frozen at its published value and goes in
   `data/coefficients.md` before use.
3. α_exit and M_exit are checked FIRST, because they are loss-insensitive. Only once the
   kinematics are right does it mean anything to look at PR and η.
4. The miss gets reported. Again.

---

# RESULT (post-run) — the gate is open and the model fails it

```
                        model      NASA
work factor psi        0.8427    0.8100
STAGE PR_tt             5.289    4.6847
STAGE eta_poly         0.8909    0.8553
exit alpha (deg)        11.61      15.0   (design INTENT; 34.3 = measured)
exit Mach               0.128      0.18
```

## The ridge is dead

Along the iso-ψ family that used to rescue the model, **every point now fails stage PR**:

| backsweep | Z_eff | ψ | ψ gate | stage PR | PR gate |
|---|---|---|---|---|---|
| −39.00 | 27.15 | 0.8075 | PASS | 5.105 | **MISS** |
| −37.50 | 25.40 | 0.8125 | PASS | 5.131 | **MISS** |
| −36.00 | 23.58 | 0.8159 | PASS | 5.147 | **MISS** |
| −34.50 | 21.79 | 0.8179 | PASS | 5.155 | **MISS** |

No combination of backsweep and Z_eff makes the model look right any more. It is now
**falsifiable — and falsified.** That was the entire purpose of this slice.

## What is right, and what is wrong

**The kinematics are right.** Exit swirl 11.6° vs NASA's 15° design intent; exit Mach
0.128 vs 0.18. These are the *loss-insensitive* checks — fixed by geometry and continuity
— so they independently corroborate the Appendix C vane-angle extraction and Carter's
deviation rule.

**The bookkeeping is right.** Feeding NASA's OWN ψ (0.81) and η (0.8553) through our
thermodynamics reproduces PR = 4.715 against their published 4.6847 — 0.6%. The
T₀/PR/η relations are self-consistent with NASA's published triple. The errors are in the
physics models, not the plumbing.

**The losses are wrong, and the work is wrong — separably:**

```
DECOMPOSITION of the 5.289 -> 4.685 gap:
  too little LOSS  (eta 0.8909 vs 0.8553):  +0.340 of PR
  too much WORK    (dT0 203 vs 195 K):      +0.234 of PR
  total                                     +0.574   (actual gap +0.604)
```

1. **~3.6 efficiency points of missing loss.** The whole diffusion system destroys only
   1.8% of P₀ (545.9 → 535.9 kPa) where it should destroy ~12%. The thin first cut
   (incidence + skin friction) is missing the dominant diffusion/blockage and wake-mixing
   losses. **This is the next task.**
2. **~4% excess work.** The ψ / backsweep / 5°-blade-angle question — now cleanly
   *isolated* from the loss error rather than tangled with it.

## The pre-registered prediction was WRONG, which is why it was worth writing

The prediction above said stage PR would land in **4.8–5.1**. It came in at **5.289** —
outside the band. The diffusion losses are even weaker than assumed. Without the
prediction on record, 5.289 would have been rationalised as "close enough, moving on".

---

# THE THREE-CONSTRAINT TEST — the model is over-constrained, and it fails

With the blade-loading loss in (published coefficient, untuned), all three of NASA's
published quantities are checkable at once for the first time. They **disagree**:

| backsweep | ψ | err | stage PR | err | η_poly | err |
|---|---|---|---|---|---|---|
| −30.00 | 0.8611 | +6.3% | 5.078 | +8.4% | 0.8547 | **−0.1%** ← η best |
| **−32.95** | 0.8427 | +4.0% | 4.998 | +6.7% | 0.8606 | +0.6% | ← our derived geometry |
| −35.00 | 0.8294 | +2.4% | 4.939 | +5.4% | 0.8649 | +1.1% |
| **−37.50** | 0.8125 | **+0.3%** | 4.862 | +3.8% | 0.8702 | +1.7% | ← ψ best (NASA's prose) |
| −40.00 | 0.7947 | −1.9% | 4.779 | +2.0% | 0.8757 | +2.4% |
| −42.00 | 0.7798 | −3.7% | 4.707 | **+0.5%** | 0.8802 | +2.9% | ← PR best |

**ψ wants −37.5°. PR wants −42°. η wants −30°. No value satisfies all three.**

This is the whole point, achieved. Before the diffuser, ψ alone was constrained and a
one-parameter family satisfied it *exactly* while nothing else could object. Now the
model is over-determined and **cannot be made to look correct by choosing a parameter.**
It has to be made correct.

## What it tells us

1. **The ~5° blade-angle question is NOT resolved by this.** But at NASA's prose backsweep
   the model sits within **0.3% / 3.8% / 1.7%** on ψ/PR/η with published coefficients and
   no per-machine tuning, which is respectable for a meanline code.

2. **~1.7 efficiency points of loss are still missing.** At −37.5° ψ is nearly exact, so
   the residual PR error is almost purely an η error. That is consistent with the diffuser
   still converging at **Df = 1.089** — far outside Lieblein's validity range — with **no
   exit blockage model**. A separated diffuser does not fill its channel: the true exit
   velocity is higher and the true recovery lower than we compute. **This is the next
   physics to add, and it is a known gap, not a fudge factor.**

3. **An independent corroboration.** α₂ sits at 76–77° across the *entire* backsweep sweep,
   and the derived diffuser vane LE metal angle is 79.64° — a ~3° design incidence, exactly
   what a well-matched vaned diffuser should have. The impeller exit triangle and the
   independently-extracted vane geometry agree with each other.

## What must NOT happen next

The temptation now is to pick −37.5° (because ψ is exact there) or −42° (because PR is
exact there) and declare victory. **Both would be the compensating error again, one level
up.** The constraints disagree because the model still has a real structural error — the
missing exit-blockage/separation physics. Fix that, THEN see where the three land.

---

# The last 1.7 points — a bounded, NAMED gap (not a fudge waiting to happen)

## Geometric vane blockage: real, sourced, and inert

The diffuser exit area had been taken as the full annulus, i.e. blockage = 0. The vanes
have thickness, and it is in NASA's coordinates: TE thickness 0.0900 in (main) and
0.0192 in (splitter), so 20+20 vanes block **3.1%** of the exit circumference. Pure
geometry, no fitting.

Its effect on the answer is **almost exactly nil**:

| backsweep | blockage | ψ | stage PR | η_poly | Df |
|---|---|---|---|---|---|
| −37.50 | 0.000 | 0.8125 | 4.862 | 0.8702 | 1.078 |
| −37.50 | 0.031 | 0.8125 | 4.865 | 0.8706 | 1.069 |

It **self-cancels**: blocking 3.1% of the exit raises the exit velocity → lowers Df →
reduces the loading loss → offsets the lost recovery. A real feedback, worth knowing, and
proof that this correction is not the missing physics.

## What IS missing, stated precisely

The diffuser converges at **Df ≈ 1.07**, decelerating **4.5:1**. Real vaned diffusers
manage 2.0–2.5 and **separate above Df = 0.6**. A separated diffuser does not fill its
channel: its *aerodynamic* blockage is **15–30%**, not 3%. That is the missing ~1.7
efficiency points.

## Why we are NOT closing it right now

**No source we hold supports a separated-diffuser blockage model.**

- Every published cascade loss law (Lieblein and descendants) is fitted for Df < 0.6.
  At Df ≥ 1 Lieblein's wake-thickness law contains `ln(1 − Df)` and is **undefined**.
- Aungier has a boundary-layer blockage model for exactly this, but it is in
  *"Centrifugal Compressors: A Strategy for Aerodynamic Design and Analysis"* (ASME Press,
  2000), which is not in `research/papers/`.

Inventing a blockage coefficient that closes 1.7 points would be **indistinguishable from
tuning, because it would be tuning** — a free parameter fitted to one machine's design
point. That is the exact error this project has spent its whole life removing (blockage =
0.05, killed as circular; backsweep = −37.5, exposed as a band midpoint; Z_eff, exposed as
a compensating error).

**So it stays open, named, and bounded.** `data/coefficients.md` records it. The honest
statement of the model's accuracy today is:

> With published coefficients, sourced geometry, and no per-machine tuning, the model sits
> within **0.3% / 3.8% / 1.7%** of NASA's measured ψ / PR_tt / η_poly — with a known,
> quantified, unsourced gap (separated-diffuser blockage) accounting for the residual.

**To close it properly**, get one of:
1. Aungier (2000) Ch. 6 — the blockage/boundary-layer model, primary source.
2. A diffuser performance map (Runstadler/Dolan, or Sovran & Klomp) giving Cp\* and the
   stall line as a function of area ratio and L/W — then cap the recovery at Cp\*.
3. The HECC CFD or rig data for the diffuser alone (the Archive request), which would give
   the diffuser's actual Cp directly.

Option 2 is the most tractable and is a genuine primary source, not a fit.

---

# THE SPEEDLINE — the model reproduces a point, not a machine

NASA's measured 100% speedline (`data/hecc/map_vaned.csv`, 20 points) against the model:

| mdot | PR model | PR NASA | η model | η NASA |
|---|---|---|---|---|
| 4.700 | 4.908 | 4.824 | 0.8575 | 0.8608 |
| 4.927 | 4.865 | 4.685 | 0.8706 | 0.8553 |
| 5.100 | 4.831 | 4.513 | 0.8787 | 0.8396 |
| 5.200 | 4.810 | 4.204 | 0.8828 | 0.8050 |
| 5.300 | 4.789 | 3.900 | 0.8864 | 0.7627 |

**NASA's efficiency collapses 20 points toward choke. The model's RISES.** NASA's PR falls
off a cliff (4.82 → 3.90). The model's drifts down 3%. The model peaks at 5.5 kg/s — past
the flow at which the real machine has already choked.

**The model reproduces a design point. It does not reproduce a machine.** A design point
was never going to reveal this; only the map could.

## Both causes are already-named defects, now quantified

1. **No throat station — the model CANNOT CHOKE.** (Debt D5: `A_th ≈ A1`.) NASA chokes at
   5.24 kg/s; the model runs happily past 5.5. This is why PR does not collapse and why η
   keeps climbing. **This is the single thing standing between us and a map.**

   The throat that matters is almost certainly the **vaned-diffuser throat**, not the
   inducer: at 5.2 kg/s the diffuser inlet is already at M ≈ 0.9 and the vanes are the
   narrowest passage. Its area is computable from the Appendix C vane coordinates (the
   minimum passage between adjacent vanes at the LE) — sourced geometry, like everything
   else here.

2. **The incidence minimum is misplaced by +22% in mass flow** — the open ~5° blade-angle
   question. That is why η peaks at the wrong flow rather than near 4.7 kg/s.

## What this means for the validation claim

The design-point agreement (0.3% / 3.8% / 1.7% on ψ/PR/η) is **necessary but nowhere near
sufficient**, and this table is the proof. Any claim that the model is "validated against
HECC" on the strength of the design point would be false. Report the design point WITH the
speedline, always, or the reader is being misled.
