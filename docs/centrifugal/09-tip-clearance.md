# 09 — The tip-clearance schedule (ITEM 5b)

**Status:** investigation closed. **Verdict: NEGATIVE RESULT.** A real HECC clearance schedule
*does* exist in the primary source — and it is **nearly flat**, not 4×. Clearance cannot close
the 1.5-point efficiency gap; it is a second-order effect here, and correcting it to the honest
measured mean makes the gap **slightly worse**.

Everything below is sourced to NASA/CR—2014-218114/REV1 (Medic et al., 2014), read from
`research/notes/_medic_raw.txt`. Line numbers are given so every claim is checkable.

---

## 1. What the source actually says

### 1a. The HECC running-clearance schedule — MEASURED, 100% speed

> "this performance test data was run with maximum clearance of approximately 0.012 in. at the
> trailing edge (**with the maximum values at the inlet being somewhat lower—approximately
> 0.010 in., and the maximum values at the knee being slightly higher—approximately 0.0125 in.**).
> Note that the circumferential variation was observed, with a min to max variation of 0.003 in.
> at the trailing edge (this variation is much smaller at the inlet, 0.0005 in., and somewhat
> similar at the knee, 0.0025 in.)."
> — `_medic_raw.txt:4098-4103`; repeated verbatim at `:4349-4352`

The rig had **three tip-capacitance probes, "located at inlet, knee, and exit of the impeller"**
(`:3966`). So this is a measured three-point schedule, not an estimate.

| Station | Max clearance (circumferential max) | Circumferential min→max spread | Circumferential **mean** (= max − spread/2) |
|---|---|---|---|
| Inlet / LE | 0.0100 in | 0.0005 in | 0.00975 in |
| **Knee** | 0.0125 in | 0.0025 in | 0.01125 in |
| Exit / TE | 0.0120 in | 0.0030 in | 0.01050 in |

**Ratio LE:knee:TE = 1.00 : 1.25 : 1.20.** Total variation across the passage is **±11%**, not 4×.
Passage-mean of the three circumferential means = **0.0105 in = 0.000267 m** (0.875× our scalar).

### 1b. Where the "0.012 in." we use comes from

Two places, and they mean two different things:

1. **Design/CFD spec.** "For the new compressor, a **constant tip clearance of 0.012 in.** was used
   throughout the design process, and in post-test CFD analyses." (`:1212-1214`). It is the
   `Tip clearance, in. 0.012` row of the design-summary table (`:2474`) and the `12 mils constant
   clearance` qualifier on the Table 5 measured-vs-target comparison (`:4359`) — the very table our
   validation targets (PR 4.68 / η_poly 85.5%) come from.
2. **Test reality.** It is the **maximum TE** clearance (`:4088`, `:4098`).

So 0.012 in is the **TE maximum**, and NASA's own CFD applied it **uniformly**. It is not a mean, not
a cold-build number, and not an LE number. Our scalar is therefore *NASA's own convention*, applied
consistently with the CFD that the measured data is compared against.

### 1c. The 4× schedule in the report is **CC3, not HECC**

> "The **CC3** impeller running tip clearance was measured to be 0.1524 mm (**0.006 in.**) near the
> leading edge, 0.61 mm (**0.024 in.**) near mid-chord, and 0.203 mm (**0.008 in.**) near the exit."
> — `:1147-1149`; CFD used this variable schedule for CC3 (`:1211-1213`)

**0.006 → 0.024 → 0.008 is the 4× schedule.** It belongs to CC3, the *predecessor* rig. HECC is a
different, much tighter-controlled build: the project ground the impeller runout down to 0.001 in
*precisely because* 0.003 in of runout on a 0.012 in gap was "an undesirable 25 percent variation"
(`:3522-3528`). The premise that drove this investigation ("varies by a factor of ~4") is true of
CC3 and **false of HECC**.

### 1d. NASA's own evidence that HECC is not clearance-sensitive

Table 10 (`:7505-7509`) reports three builds tested at 100% Nc:

| TE tip clearance (max), in | 0.012 | 0.015 | 0.018 |
|---|---|---|---|
| Lowest stable inlet corrected flow, lbm/s | 10.333 | 10.251 | 10.196 |
| Stall margin, % | 7.5 | 7.8 | 7.9 |

**No efficiency or pressure ratio is reported for the 0.015 / 0.018 builds** — only stability. And
NASA reads the trend as evidence *against* tip sensitivity:

> "as the clearances were tightened the lowest stable flow rate that was achieved in the test
> increased and the stall margin reduced—**if the impeller was tip sensitive, tighter clearances
> should have led to an extended range**—and the lowest stable flow rate should have decreased."
> — `:7444-7447`

Their conclusion is that HECC is **root (hub) sensitive**, not tip sensitive — driven by high
positive hub incidence and the lowest backsweep being at the root (`:7442-7444`).

---

## 2. What Jansen's correlation wants

`turbodesign/centrifugal/losses.py:462` (`ImpellerClearanceJansen`), docstring:

> "Jansen (1967) impeller tip-clearance loss … INTERNAL: flow leaking over the unshrouded blade
> tip from pressure to suction side.
> `Δh_cl = 0.6 * (eps/b2) * |Cu2| * sqrt[ (4*pi / (b2*Z)) * (r1s^2 - r1h^2) / ((r2-r1s)*(1+rho2/rho1)) * |Cu2| * Cm1xi ]`
> Coefficient: 0.6 (verified, four independent sources). `eps` is `Impeller.tip_clearance`."

`research/notes/02-loss-models-catalog.md:305-327` (§6a), four independent confirmations
(Kovář et al. 2021 Eq. 37; CIMdes `loss.py::ClearanceLoss`; `radcomp/impeller.py:98`; Li 2023 Eq. 8):

> "**Validity:** unshrouded impellers. `ε/b₂` typically **0.02–0.08**."

**The correlation takes a single scalar ε.** It is a lumped leakage-jet model: one gap, one
pressure difference, one leakage velocity. **None of the four sources specifies which station ε is
measured at, and none defines an averaging rule.** There is no primary-sourced way to feed a
three-point schedule into Jansen. Any weighting we invented (arithmetic mean, chord-length-weighted,
loading-weighted) would be **unsourced** — a new free parameter, which is exactly what
`docs/PHYSICS-RULES.md` forbids.

Note also: at ε = 0.012 in and b₂ = 0.609 in, **ε/b₂ = 0.0197** — marginally *below* the low end of
Jansen's stated 0.02–0.08 band. HECC is a tight-clearance machine by the correlation's own standard.

---

## 3. Sensitivity (measured, not estimated)

Solver run at the ITEM-5b reference configuration (backsweep −37.5°, ṁ = 4.9269 kg/s,
21789 rpm, `OhLossSet`, `WiesnerSlip`). Only `tip_clearance` varied.

| ×base | ε (m) | ε (in) | ε/b₂ | Δh_cl (J/kg) | Internal total (J/kg) | ψ | Stage PR | Stage η_poly |
|---|---|---|---|---|---|---|---|---|
| 0.50 | 0.000152 | 0.0060 | 0.0099 | 468 | 8 479 | 0.8144 | 4.8893 | **0.87172** |
| 0.80 | 0.000244 | 0.0096 | 0.0158 | 749 | 8 744 | 0.8132 | 4.8749 | 0.87104 |
| **0.875** | **0.000267** | **0.0105** | 0.0173 | 819 | 8 810 | 0.8130 | 4.8713 | **0.87087** ← honest measured mean |
| **1.00** | **0.000305** | **0.0120** | 0.0197 | **936** | **8 921** | **0.8125** | **4.8653** | **0.87058** ← current |
| 1.033 | 0.000315 | 0.0124 | 0.0204 | 967 | 8 950 | 0.8124 | 4.8638 | 0.87050 |
| 2.00 | 0.000610 | 0.0240 | 0.0394 | 1 867 | 9 802 | 0.8089 | 4.8179 | 0.86822 |
| 4.00 | 0.001220 | 0.0480 | 0.0789 | 3 719 | 11 553 | 0.8019 | 4.7245 | **0.86322** |
| — | — | — | — | — | — | 0.810 | **4.6847** | **0.8553** ← NASA measured |

Δh_cl is exactly linear in ε (0.6·ε/b₂ prefactor), as expected: 936 J/kg per 0.012 in.

**Slopes.**
- Clearance loss is **10.5%** of the internal budget (936 / 8 921 J/kg) at the design point.
- η_poly falls **0.00264 per 1000 J/kg** of added internal loss.
- **An 8× clearance (0.096 in, ε/b₂ = 0.16 — twice the top of Jansen's validity band, a 2.4 mm gap
  on a 15.5 mm passage) would be needed to add the ~6 440 J/kg that closes 1.7 η points.**
- Even a full **4× (the CC3-style spread, applied to the *whole* passage) buys only 0.74 η points**
  and *overshoots* PR downward past NASA only at absurd gaps.

**Applying the honest schedule makes things worse.** Passage-mean measured ε = 0.0105 in (0.875×)
→ η_poly 0.87087, PR 4.8713. The gap to NASA moves from **+1.53 → +1.56 η points** and
PR from **+0.181 → +0.187**. A 0.03-point move — an order of magnitude below the discrepancy.

---

## 4. Verdict

**The tip-clearance schedule is a second-order effect and is NOT a plausible source of the missing
~1.5–1.7 efficiency points.**

Three independent reasons, all sourced:

1. **The schedule is flat.** HECC's measured LE/knee/TE clearances are 0.0100 / 0.0125 / 0.0120 in
   — a ±11% band, not 4×. The 4× number is CC3's.
2. **The sensitivity is too weak.** Clearance loss is 10.5% of the internal budget and linear in ε.
   Closing 1.7 points requires ε ≈ 8× the built gap, far outside Jansen's fitted range and
   physically impossible on this hardware (NASA ground the runout to 0.001 in to control this very
   number).
3. **Correcting it points the wrong way.** The honest passage-mean is *smaller* than our scalar, so
   an accurate schedule *reduces* the modelled loss and *widens* the gap by 0.03 points.

NASA reached the same conclusion from the rig: the machine is root-sensitive, not tip-sensitive
(`:7444-7447`). **The missing loss is somewhere else.** Given the two loud runtime warnings in
every solve — `ImpellerRecirculationOh` evaluated at α₂ = 76.3° deep in its exponential region, and
the vaned-diffuser cascade at Df = 1.07 (Lieblein's law is *undefined* above Df = 1) — the diffusion
system and the parasitic budget are far more promising places to look. Both are already flagged as
outside their fitted range; clearance is not.

---

## 5. Patch spec

**Recommendation: NO CODE CHANGE to `turbodesign/centrifugal/`.**

`tip_clearance` stays a scalar because **Jansen takes a scalar** and no source defines an averaging
rule over a schedule. Building a schedule-aware clearance loss would mean inventing a weighting —
a new untraceable free parameter, forbidden by `docs/PHYSICS-RULES.md` ("No magic numbers"; "Anything not
traceable to a primary source is marked `# UNVERIFIED`").

**Keep `tip_clearance = 0.000305 m (0.012 in)`** in the HECC driver. Justification: it is NASA's own
constant-clearance value used in the design and in the post-test CFD that Table 5 compares against
(`:1212`, `:2474`, `:4359`). Changing it to the 0.0105 in passage-mean would make our input
*inconsistent with the CFD baseline we are benchmarking against*, in exchange for a 0.03-point η
move that is noise at this level of disagreement.

**Warranted documentation-only changes** (data + docstring, no physics):

1. `data/hecc/design_point.csv` (or a new `data/hecc/clearance.csv`) — record the measured schedule
   as data, with the source, so it is never re-litigated:
   ```
   station,clearance_max_in,circ_spread_in,clearance_mean_in,source
   LE,0.0100,0.0005,0.00975,"NASA/CR-2014-218114/REV1 p.81 (raw:4098)"
   knee,0.0125,0.0025,0.01125,"NASA/CR-2014-218114/REV1 p.81 (raw:4098)"
   TE,0.0120,0.0030,0.01050,"NASA/CR-2014-218114/REV1 p.81 (raw:4098)"
   ```
2. `ImpellerClearanceJansen` docstring (`turbodesign/centrifugal/losses.py:462`) — add one
   paragraph: *"ε is a single representative gap. None of the four sources (Jansen 1967 via
   Kovář et al. 2021 Eq. 37, CIMdes, radcomp, Li 2023) specifies the station at which ε is measured or an
   averaging rule over a varying passage clearance. Feeding a schedule into this correlation
   requires a weighting that no source provides. For HECC the measured LE/knee/TE running clearances
   are 0.0100/0.0125/0.0120 in — flat to ±11% — so the question is moot; for CC3
   (0.006/0.024/0.008 in) it is not, and any CC3 validation must state which value it used."*
3. `docs/centrifugal/UNCERTAINTY.md` — move tip clearance from *open* to *closed, second-order*,
   citing the table in §3 above.

**If the CC3 case is ever run** (validation matrix, `03-validation-matrix.md`), the 4× schedule
*does* bite there, and the choice of ε must be declared explicitly. Our scalar API forces exactly
one declared choice, which is the right property — but it must not be silently defaulted.

---

## 6. SOURCED vs INVENTED

**SOURCED (NASA/CR—2014-218114/REV1, verbatim):**
- HECC measured running clearance: **0.010 in LE / 0.0125 in knee / 0.012 in TE** (maxima), with
  circumferential spreads 0.0005 / 0.0025 / 0.003 in. (`:4098-4103`, `:4349-4352`)
- Three tip-capacitance probes at inlet, knee, exit. (`:3966`)
- Design and post-test CFD used a **constant 0.012 in**. (`:1212-1214`, `:2474`, `:4359`)
- CC3's variable clearance: **0.006 / 0.024 / 0.008 in** (LE / mid-chord / TE). (`:1147-1149`, `:1211-1213`)
- Clearance-variation tests at 0.012 / 0.015 / 0.018 in TE report **stall margin only**. (`:7505-7509`)
- NASA's own reading: impeller is **root-sensitive, not tip-sensitive**. (`:7444-7447`)
- Jansen's ε/b₂ validity band **0.02–0.08**. (`research/notes/02-loss-models-catalog.md:325`)

**DERIVED (arithmetic on sourced numbers, shown explicitly):**
- Circumferential means (max − spread/2) → 0.00975 / 0.01125 / 0.01050 in.
- Passage-mean 0.0105 in = 0.000267 m. *This is a plain 3-point arithmetic mean — NASA does not
  publish a passage-mean, and no source says an arithmetic mean is what Jansen wants.*
- All sensitivity numbers in §3: **solver output**, `OhLossSet`, config as given in ITEM 5b.

**INVENTED — and therefore NOT used anywhere above:**
- Any chord-, area-, or loading-weighted average of the three clearances.
- Any interpolation of clearance between the three probe stations.
- Any clearance-schedule-aware modification of Jansen's Δh_cl.
- Any assumption that the 0.015 / 0.018 in builds have measurable efficiency deltas (NASA does not
  report them, and we must not infer them).
