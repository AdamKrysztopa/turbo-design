# M4-0 — The Fourth-Machine Acceptance Gate (LOCKED)

**Status: LOCKED 2026-07-18.** This is the pre-committed acceptance gate for M4 (`../../plans/M4-fourth-machine.md`).
It is written and dated **before** the M4-1 literature search so that candidates are provably scored
against a gate that was fixed in ignorance of them. **It is a locked pre-registration in the sense of
`DO-NOT-FIT.md` §2 rule 6: supersede it, never revise it.**

> ### 🛑 The gate does not move for a candidate.
> "not found" is a **legitimate terminal outcome** of M4 (`../../plans/M4-fourth-machine.md` §3 M4-2 STOP
> condition). If no machine clears every gate below, the deliverable is the finding *"the de-confounding
> machine is not accessible with adequate provenance"* — the sign-split ceiling is confirmed structural.
> **A candidate that is close but fails a gate is a FAIL, not a licence to soften the gate.**

---

## Why there is a gate at all (the confound this must break)

The three held machines lock **blade class** and **PR / Mach / Aungier-validity-range** together; they
never vary independently (`../../plans/M4-fourth-machine.md` §1, `CLAUDE.md` "Validation"):

| machine | class | PR (design) | Mach / Aungier range | loading ψ |
|---|---|---|---|---|
| Eckardt Rotor O | splitter-free | low | low / **inside** PR≤3.5 | low |
| NASA HECC | splittered 15+15 | high | high / **outside** | high |
| NASA CC3 | splittered 15+15 | high | high / **outside** | low |

(Coordinates as tabulated in `../../plans/M4-fourth-machine.md` §1; do not re-type model results here —
the signed stage-PR errors live in `docs/paper/CURRENT-NUMBERS.md`, regenerated, never recalled.)

HECC vs CC3 already isolate **loading** (same tip speed, rpm, r₂; only ψ differs). The **remaining
locked cut** is **class ↔ PR/Mach/range**: Eckardt (splitter-free / low-PR / in-range) sits alone
against {HECC, CC3} (splittered / high-PR / out-of-range) on *every* axis at once. R12
(`docs/centrifugal/46-r12-result.md`) already **refuted slip** as the residual's cause — **do not
relitigate slip.**

**The two empty cells that break the cut (fill EITHER):**

- **Q_A = splitter-free AND high-PR** (PR > ~3.5, out of Aungier range, high-Mach), or
- **Q_B = splittered AND low-PR** (PR ≤ ~3.5, in Aungier range, low-Mach).

Filling either isolates blade-class from compressibility: it tells us whether the residual tracks
**blades/splitters** or **PR/Mach/validity-range**.

---

## The gate — five criteria, ALL must pass (G0 ∧ G1 ∧ G2 ∧ G3 ∧ G4)

A candidate is **pickable at M4-2 only if it passes every gate.** Each gate names the trap (from
`DO-NOT-FIT.md` §1) it exists to catch.

### G0 · De-confounding position (the discriminating gate)

The machine must occupy **Q_A** (splitter-free **and** PR > ~3.5 / out-of-range / high-Mach) **or**
**Q_B** (splittered **and** PR ≤ ~3.5 / in-range / low-Mach).

- **FAIL** if it lies on the existing diagonal — splitter-free + low-PR (Eckardt / LSCC / Eckardt
  Rotor A), or splittered + high-PR (HECC / CC3 / SRV2). Such a machine varies **no new axis** and
  cannot break the confound, however good its data.
- This gate is what makes M4 a **search** and not a "run the next fixture" task
  (`../../plans/M4-fourth-machine.md` §2 conclusion).

### G1 · Measured integral performance — *measured*, not design/estimated/CFD

A **measured** total-to-total pressure ratio **AND** a **measured** efficiency (η_tt or η_poly) at a
defined operating point, from a physical rig.

- **FAIL** if the value is a **design table** ("Total pressure ratio" with no "measured" label — the
  **LSCC trap**, `DO-NOT-FIT.md` §1f), an **"Estimated efficiency"** row (LSCC again), a **"DESIGN
  REQUIREMENTS ≥X"** caption (the **CC3 trap**, §1c — "you cannot measure ≥86 %"), or a **CFD-only**
  number. A single measured integral value must actually exist to score against.

### G2 · Traceable geometry — cited, not invented

Every geometric input the driver needs, **cited to a primary source**: inlet/exit radii, inducer and
exit (backsweep) blade angles, full-blade + splitter count, exit passage height b₂, tip clearance, and
— where the machine's Mach regime makes them fire — throat area / metal blockage.

- **FAIL** if geometry inputs would have to be **invented** (the **SRV2 trap** — no inlet P₀/T₀ in any
  source; the **LUT trap** — six geometry inputs invented, `DO-NOT-FIT.md` §1f). Reconstruction of an
  internal arc that the meanline solver never reads is acceptable (as on Eckardt); invention of a
  *scored* input is not.

### G3 · Real uncertainty band — stated, not scaled, not borrowed

A **published measurement uncertainty** on the scored quantity (PR and/or η), taken from the source.

- **FAIL** if the band is **scaled from another machine** (the **CC3 trap**, §1c/§1e — `01-uncertainty.md`
  rule 2 forbids a scaled band from ever buying a pass), is the band of a **different quantity**
  presented as this one (the **HECC η_poly trap**, §1d — η_tt's ±band is not η_poly's), is **blank/
  "NOT STATED"**, or is **invented**. Without a real band the point can be reported but can never
  *pass*, which defeats the purpose of a de-confounding test.

### G4 · Inside code capability — computable, same measurand

The measurand must be a bladed-stage total-to-total quantity that `turbodesign/centrifugal/` can
compute **with no new, unvalidated model capability**:

- **No volute-only measurement.** A total-to-**static**-past-a-volute headline with the true
  total-to-total value never printed is out (the **LUT trap**, §1f — this codebase has no volute model).
- **A validated loss / choke path for its Mach regime.** A transonic inducer with **no validated
  shock/choke path** in the code is out (the **SRV2 trap**, §1f). If the machine needs a new capability
  (volute model, transonic shock path), that capability is its **own sourced sub-project with its own
  worked-example test** (`../../plans/M4-fourth-machine.md` §3 M4-3) — **never a knob added to close a gap.**
- **Same measurand.** The rating station radius ratio r₃/r₂ must be close enough that "same measurand"
  holds across the validation set (held set spans Eckardt 1.017 → HECC 1.072 → CC3 1.18, §1e), or the
  offset must be explicitly modellable and stated as a limit.

---

## What a pass buys, and the standing constraints

- A machine passing G0–G4 enters M4-3..5 as a **pure test point under leave-one-out**: the **frozen
  coefficient set stays frozen**; nothing is tuned to it; **if anyone fits to it, it leaves the test
  set** (`../../plans/M4-fourth-machine.md` §4, `06-campaign-design.md` §6 rule 2). The prediction is
  **pre-registered signed and blind before the solve** (M4-4).
- **One coefficient set, all machines, no per-machine retuning. Never fit to close a gap. Never
  un-falsify — HECC's falsification leg stays SUSPENDED.** A correlation outside its fitted range is an
  **error**, not an extrapolation. Nothing outward-facing ships without explicit approval.

## Scoring rubric for M4-2 (deterministic)

For each candidate, record a verdict per gate ∈ {PASS, FAIL, UNKNOWN-pending-acquisition} with the
cited evidence. Decision:

- **All five PASS** → pickable. If more than one is pickable, prefer the one needing **no new model
  capability** and the **cleanest quadrant separation** (`../../plans/M4-fourth-machine.md` §3 M4-2).
- **Any hard FAIL** → not pickable.
- **All data-gates UNKNOWN-but-acquirable and G0 PASS** → an **acquisition candidate** (M4-3 obtains
  the data before it can be scored); it is not yet pickable.
- **No candidate reaches "all five PASS" and none is a live acquisition candidate** → **STOP**: emit
  the terminal finding *"the de-confounding machine is not accessible with adequate provenance."*
  **Do not lower the gates.**
