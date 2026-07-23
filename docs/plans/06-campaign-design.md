# Design — the HECC archive campaign and the scorecard

**Date:** 2026-07-17
**Branch:** `feat/nasa-hecc`
**Status:** P0 PROVENANCE ✅ closed · P1 INPUTS ✅ closed · **P2 INSTRUMENT ▶ in flight** (P2a plan: `09-p2a-plan.md`)
**Supersedes nothing. Adds to:** `docs/new-nasa-data/03-prereg-r13.md`

---

## 1. Purpose

The NASA HECC Data Archive arrived (`docs/new-nasa-data/README.md`). It is the fulfilment of the
request in `docs/centrifugal/08-email-nasa-hecc-archive-sent.md`. This campaign asks one question:

> **Is the paper's +2.05 % HECC stage-PR residual real physics, or is it error in inputs we assumed
> rather than measured?**

Five independent reviews (appendices in `docs/new-nasa-data/`) surfaced candidate explanations, each
roughly the size of the entire residual. **They cannot all be true.** Resolving them is the campaign.

## 2. Architecture — four separable pieces

Each has one purpose, a defined interface, and is testable alone.

```
archive CSVs ──> [1] case-spec generator ──> data/hecc/cases/*.yaml   (generated, provenanced)
                                                    │
                          turbodesign/centrifugal ──┤
                                                    ▼
                                            [2] driver ──> results.jsonl   (machine-readable, no formatting)
                                                    │
                          archive measured values ──┤
                                                    ▼
                                        [3] scorecard generator ──> scorecard.html   (self-contained)
                                                    │
                                                    ▼
                                        [4] guard test  (re-solves; fails on any drifted digit)
```

**Why the split:** the driver solves and never formats; the generator formats and never solves. So a
model change re-solves; a presentation change does not. `results.jsonl` is the seam, and it is what
the guard test pins.

### [1] Case-spec generator — `my_scripts/hecc_cases.py`

One case per archive reading. **Every boundary condition comes from that reading's own channels**, not
from a standard-day assumption:

| field | source | today |
|---|---|---|
| inlet plenum P₀, T₀ | `P00`, `T00` per reading (**9.71–13.79 psia** across the map; drifts within a low-speed line) | standard-day. ~~a defect~~ **NOT a defect for the map** — corrected normalisation absorbs P₀ (§7 item 1). Per-reading BCs are still right, and Reynolds is still off 1.366× (§7 item 1a) |
| corrected + mechanical speed | `NCRPM` per reading (within-line spread **≤0.35 %** — the 28 % drift was `P00`, not `NCRPM`) | constant `21789` (attained by **no** archive row) |
| exit tip clearance | `TCEX1` / `TCEXSET` | ⚠️ see gate G3 and §5 |
| backface seal ΔP | `CLSDP` | not modelled |
| geometry ref | per Phase 0 | design-intent hot |

SI internally; convert at this boundary only (CLAUDE.md). Every case carries a provenance header
naming the reading (`RDG`) it came from.

### [2] Driver — `my_scripts/hecc_campaign.py`

Solves every case; appends one JSON record per case to `results.jsonl`: case id, inputs hash,
model outputs at every station, convergence status. **No judgement, no formatting, no comparison.**

⚠️ **`.git/info/exclude` excludes `my_scripts/`.** Existing files there are tracked (they predate the
rule); **a new file would be silently ignored by git** — the same trap that hid `docs/superpowers` from
this session's first commit attempt. Decide the location before writing, not after.

**Cost — measured, not assumed:** **0.0154–0.0157 s per case** (median, 30 reps, two fresh processes);
a 51-point speedline in **0.813 s**; **no hard-case tail** (slowest converged point 1.12× the fastest;
the choke path is *cheaper*). **574 cases ≈ 9 s serial.** Solves are **bit-for-bit deterministic**
across processes; no globals, caches, RNG or writes.

⇒ **The driver is a dumb serial loop.** No parallelism, no resume machinery, no chunking. Append-as-
you-go JSONL gives crash-resume for free. Store the coefficient ledger **once per file + a hash per
record** — embedding the 132 KB blob per record would cost ~79 MB for ~1.46 MB of actual data.

⇒ **Re-solving is cheaper than caching.** §3.6's `--baseline` compare is a convenience, not a
necessity.

#### [2a] 🛑 THE CONVERGENCE CONTRACT — the driver records, the scorecard decides

**The driver NEVER decides whether a case counts.** It writes a typed status and moves on:

```
status ∈ { converged, choked, not_converged, error }
```

The solver already supports this: typed `Choked` (`solver.py:33`) and `NotConverged` (`solver.py:209`,
which re-verifies the physical residual < 1e-8 at the root). **One hole:** stationary-row choke raises
a **bare `ValueError`** (`diffusion.py:741`) — which is why the existing script does
`except Exception: break` (`hecc_stage.py:312`). **The driver must NOT inherit that pattern.** A blanket
`except` across 574 cases silently converts real failures into absences, and **an absence looks like a
clean scorecard.**

**Why the decision lives at the scorecard, not the driver:**

> **If the model fails to converge on 90 % of the design space, that IS the result** — not a nuisance to
> filter around. A driver that dropped those cases would render a tidy scorecard over a model that
> barely runs. The failure rate must be impossible to miss and impossible to launder.

**Therefore the scorecard MUST:**

1. Show **`n_converged / n_total` per group**, at the top, always — before any Δ.
2. Show every non-converged case **as a row**, with its status and where it sits on the map. **Never
   omit it.** A gap in a speedline is a finding; a missing row is a lie.
3. **Fit slopes only on converged points — and print `n_used / n_total` beside every slope.** A slope
   fitted through the survivors of a 50 % failure rate is a **survivorship artefact**, not a
   measurement.
4. **REFUSE to report a slope or an aggregate below a convergence threshold**, stated on the page.
   Same discipline as the `scoreable?` column (§3.1): **the tool does not present a number it cannot
   qualify.**
5. Make the **use / do-not-use call explicit and visible** — a human decision, recorded on the page,
   never a silent filter in the driver.

**Corollary:** `converged` is not the same as `correct`. `NotConverged` re-verifies a residual; a
*converged* solve can still be physically wrong. The status column answers "did the solver finish",
**never** "is this trustworthy" — that is what Δ, k and `scoreable?` are for.

#### [2b] Two fields are computed and discarded — surface them

- **slip factor σ** (`solver.py:392,562`) — **not optional.** R12's entire argument is about slip, and
  §3.7's station panel exists to expose exactly this.
- **TE iteration residual** (`solver.py:577`) — the only per-case convergence *quality* signal.

Recompute in the driver or add two fields. Everything else §3.7 needs is already on `OperatingPoint`
(`solver.py:71-131`), including the per-model loss dicts **already split internal/parasitic**
(`losses.py:309-310`, rule 6).

### [3] Scorecard generator — `my_scripts/scorecard.py`

Reads `results.jsonl` + the archive. Emits **one self-contained HTML file**. Never solves.

### [4] Guard test — `tests/validation/test_scorecard.py`

Re-solves a fixed sample and fails if any published digit drifts. Same pattern as the existing
`test_current_numbers.py`. **This is what makes the scorecard quotable.**

## 3. The scorecard

Per case: a **geometry block** (which definition; hot/cold; fillets; blade count; b₂), a **BC block**
(each value traced to its channel), then:

| plane | quantity | X_true | X_model | Δ = true − model | band | k = Δ/band | **scoreable?** |
|---|---|---|---|---|---|---|---|

Sign convention: **Δ = true − model**, always, everywhere.

### 3.1 The `scoreable?` column is the point

**The tool must refuse to score what the sources do not underwrite.** Established today:

| channel | scoreable? | why |
|---|---|---|
| stage `TPR70` | ✅ **YES** | 4.6847 ± 0.0074, **2σ, coverage factor STATED** (Braunscheidel §4.2 p.6). The **only** machine in our set whose source states it. |
| impeller `TPR30` | ⚠️ **DIAGNOSTIC ONLY** | no stated band anywhere |
| `ETA30` | ❌ **NO** | **derived, not measured** — `TTR30 ≡ TTR70` bit-identically, 147/147 rows. The vaned build has no impeller-exit T₀ at all |
| vaneless η | ❌ **NO** | ±5–10 %, plus a 1.2-point BLM/BLP spread NASA attributes to **heat transfer**, not aerodynamics |
| vaneless PR | ⚠️ | ±0.55 % stated but **no coverage factor** — same hole as Eckardt |

Without this column the scorecard becomes a machine for manufacturing false precision.

### 3.2 The NASA-CFD reference rows — **labelled by geometry and thermal state, or not shown**

**A CFD error quoted without its geometry is not a number.** An earlier draft of this spec showed
NASA's +1.90 % beside our +2.05 % and read "1D at 3D-RANS parity". **That was wrong and is retracted**
(`docs/new-nasa-data/05-phase0-geometry-verdict.md` §5.0): the +1.90 % is NASA's **AM-cold** CFD,
while **on the design-intent geometry we actually model, NASA's CFD misses by ≈+4.9 %**.

So the reference rows carry their geometry, always:

| reference | geometry | thermal state | config | error on stage PR |
|---|---|---|---|---|
| NASA 3D RANS (Part 1 Table 3) | as-manufactured | **COLD** | vaned | +1.90 % |
| NASA 3D RANS (Part 2) | design-intent | hot | vaneless | ≈+4.9 % |
| **our meanline** | design-intent | hot | vaned | **+2.05 %** |

The generator **must refuse to render a CFD reference without its geometry/thermal-state label.**
Same discipline as §3.1: the tool does not present a number it cannot qualify.

### 3.3 Map overlays

Model vs measured speedlines, all 7 speeds, with the measured band drawn. Answers "where are we vs
where is real" at a glance — the thing a table cannot show. The selected point (§3.4) is highlighted
on the map, so the scorecard row and the map position are never read apart.

### 3.4 Selection — two dropdowns, and the names must be physical

Still one self-contained HTML file: all cases embedded as JSON, selection in JS, **no server**. One
command regenerates; the guard test still pins the numbers.

**Dropdown 1 — dataset / sweep.** **The archive's own names are not self-explaining and must not be
shown raw.** `HECCtductData_TD00_12MilExitClearance_CLSDP0.csv` is not a label; it is a filename.
Each entry decodes to physical English, with the point count:

```
Vaned · metal inlet · 12 mil exit clearance · seal ΔP 0.5 psid          (147 pts, 7 speeds)
Vaneless · baseline metal inlet · 12 mil exit clearance                 (n pts, 85–100 % Nc)
Vaneless · transition duct TD00 · clearance sweep 12/18/24/30 mil       (193 pts)
Vaneless · transition duct TD00 · 12 mil · seal ΔP ≈ 0 (CLSDP0)         (n pts)
Vaneless · transition duct TD01 · 12 mil exit clearance                 (n pts)
```

A **decoder table** (`docs/new-nasa-data/`, sourced from the Read-Me) is the single place the mapping
lives; the generator reads it. **No naming convention is decoded inline in code.**

**Dropdown 2 — operating point within the sweep.** Also physical, never `RDG 3303` alone:

```
100.0 % Nc · ṁ = 10.44 lbm/s · TPR = 4.48 · near design      [RDG 3303]
 69.2 % Nc · ṁ =  5.88 lbm/s · TPR = 2.48 · near surge       [RDG 5098]
```

The `RDG` stays visible in brackets — it is the provenance key back into the archive, and every
number on screen must be traceable to it.

### 3.5 Sweep / run details panel

Always visible for the selection, because these are the fields that silently invalidate a comparison:

| group | fields |
|---|---|
| **Configuration** | diffuser (vaned/vaneless), inlet hardware (BMI / BLP / TD00 / TD01), diffuser vane count |
| **Sweep** | which sweep this point belongs to, what is varied, what is held |
| **Measured BCs** | `P00`, `T00` (⚠️ the rig ran **10.3–10.9 psia** — flag any case still solved standard-day), `NCRPM`, corrected speed |
| **Clearance** | `TCEX1` measured, `TCEXSET` setpoint, **their difference** (⚠️ flag the exact **+3.000 mil** offset — gate G3), and whether the value is a circumferential **mean or max** (the impeller is **eccentric**, read-me §6.2.1) |
| **Seal** | `CLSDP` |
| **Run** | `RDG`, source file, row index, `MEAN`-row exclusion confirmed |
| **Model** | coefficient-ledger blob, geometry definition + thermal state, loss set, **convergence status** |

**The ⚠️ flags are not decoration.** Each marks a known way this comparison fails silently, and the
panel is where they must be impossible to miss. A case solved on standard-day BCs against a rig that
ran at 10.3 psia should be visibly marked as such, on the same screen as its Δ.

### 3.6 Reading any results file — and comparing two

The generator takes **any** `results.jsonl` — baseline, post-input-fix, a candidate correlation, a
sensitivity probe:

```bash
uv run python my_scripts/scorecard.py --results out/baseline.jsonl -o scorecard.html
uv run python my_scripts/scorecard.py --results out/candidate.jsonl \
                                      --baseline out/baseline.jsonl -o compare.html
```

With `--baseline`, every cell gains a second line: **Δ of Δ** — what the change did to the
disagreement, per plane, per case. **This is the tool's whole purpose**: make one model or
correlation change, re-render, and read what moved. It is also the mechanism that makes rule 6.4
enforceable — a sensitivity probe is *visible* rather than remembered.

**Both files carry a coefficient-ledger blob.** If the blobs differ, the scorecard **says so, loudly,
at the top**. A comparison across two different coefficient sets is a different claim from a
comparison across two geometries, and the page must never let those be confused.

### 3.7 Raw data access — archive channels AND the model's full state

Any row expands to the two things that produced it:

- **Measured side:** every archive channel behind `X_true` — raw value, units as recorded, `RDG`,
  source file and row index. So a suspicious Δ is traceable to the instrument without leaving the page.
- **Model side:** the **full station-by-station state** — for each station: r, b, area, blockage, U,
  Cm, Cθ, W, β, α, M, M_m, P₀, T₀, P, T, P₀R, T₀R, rothalpy — plus the **per-model loss breakdown**
  (each correlation's contribution, tagged **internal** or **parasitic** per CLAUDE.md rule 6, never
  summed across the two), slip factor, and convergence residuals.

**Why this and not just the Δ:** every hard bug on this project was found by looking at a state, not
a scalar. Rule 5 (Ma_m vs Ma), rule 4 (b₂ along x), rule 2 (relative-frame P₀R) are all invisible in
a pressure ratio and obvious in a station dump. **A scorecard that shows only Δ can tell you that you
are wrong but never why.** The station table is where "PR moved 0.001 across a 3° backsweep change"
becomes legible as a disconnected input rather than a physics result.

### 3.8 A "how to read this" panel, always visible

The page must be readable by someone who was not in this conversation — a reviewer, or us in six
weeks. Fixed legend:

- **Δ = true − model.** Always. Positive Δ ⇒ the model **under**-predicts.
- **k = |Δ| / band.** k > 1 ⇒ outside the instrument. **k is meaningless where no band is stated —
  those rows are greyed and cannot be scored** (§3.1).
- **Grey row** ⇒ not scoreable, and *why* (no stated band / derived channel / uncalibrated probe).
- **⚠️** ⇒ a known silent-failure mode is active on this case; hover gives the specific one.
- **Internal vs parasitic losses are listed separately and never summed** — CLAUDE.md rule 6.
- **A band without a stated coverage factor is not a 2σ band.** Where a source omits it, the page says
  `coverage factor NOT STATED` rather than assuming. (This is exactly the hole in Eckardt's ±1.5 % and
  the vaneless ±0.55 %; HECC's ±0.16 % is the only band in our set whose source states it.)

## 4. Phases — strictly sequential

Each phase is named for **the question it answers**, not its number.

### P0 · PROVENANCE — *"which geometry is the machine?"* ✅ **CLOSED 2026-07-17**

Two of our own reviews contradicted each other on whether NASA's ≈2.2 % design-intent-vs-as-manufactured
figure was real or a hot-vs-cold artefact. Two independent arbiters, different models, identical brief,
compared not merged. **Verdict: (c) — a real CFD result, computed across two thermal states.**
≈18 % artefact, **≈81 % genuine ≈ 2.3 % of stage PR — commensurate with our residual.**
**HECC's falsification leg is SUSPENDED.** → `docs/new-nasa-data/05-phase0-geometry-verdict.md`

### P1 · INPUTS — *"measure what we assumed"* ✅ **CLOSED 2026-07-17**

Five independent subagents. **Four inputs proposed; ONE adopted; three measured out to nothing.**
→ **`07-p1-inputs-verdict.md`**

| input | verdict |
|---|---|
| test-day BCs | ❌ non-issue — corrected normalisation absorbs P₀ (doc 08, 6 decimals) |
| backsweep 30° vs 36° | ❌ non-issue — "30°" is a nominal label ≈ the hub value; **−36.0° stands**; doc 11 confirmed |
| splitter LE | ⚠️ **measured (−9.72° at RMS)** — **and unusable**: no station without a **65× knob no test can see** |
| **clearance mean vs max** | ✅ **ADOPT — 10.5 mil.** Jansen is **linear in ε** ⇒ the mean is the **exact integral**, not a weighting choice, **no free parameter** |

**The ceiling is measured** (P0 §5.1's demand, discharged): of NASA's genuine ΔTPR = 0.1091,
**≈36 % is WORK — structurally unreachable** (a meanline has **no chordwise dimension**, and NASA's
mechanism is *"a localized reduction in work input on the main blade"*); ≈64 % is loss, **capped
≤0.0614 = 1.35 % of stage PR** and truly lower.

> **The one adopted change makes us look WORSE** (less clearance loss ⇒ higher PR ⇒ our +2.05 %
> over-prediction widens). **The only legitimate input correction found pushes AGAINST the
> "it was all input error" hypothesis.**

**⭐ And P1 relocated the falsification:** the anchor is contaminated by NASA's geometry effect;
**the SLOPE is not** — a derivative cancels a constant bias. Measured **d(TPR30) 12→30 mil = −3.08 %
(−0.173 %/mil, R² = 0.994)** vs model **−1.77 %** — a **1.81× gain error** — and the **work sign is
wrong** (rig: work falls; our only ε-work term is parasitic, which *adds* work).

### P2 · INSTRUMENT — *"build the scorecard before we need it"* ▶ **IN FLIGHT**

Case-spec generator + driver + scorecard + guard test, built against the **current** model, so the
instrument exists before there is any temptation to shape it around a result.

**Scope, from the census (`08-design-space.md`):**

| | |
|---|---|
| **511 unique cases** | not 574 — "377 tduct rows" double-counts: `td00_all` ∩ `td00_12` = **63 RDGs**, and they are **not identical** (7 temperature-derived columns differ). **Key by `(source_file, RDG)`, never `RDG` alone.** |
| **Runnable** | vaned stage 147 · vaneless-BMI impeller-only 50 · **tduct impeller-only — RUNNABLE**, the "blocked" verdict was a **stage/impeller conflation** (`diffusion.py:204` fires only for r₃ ≤ r₂ = 8.4965 in; TPR30's plane is r = 9.108 in) |
| **Blocked** | vaneless/tduct **STAGE** only — no 90° bend model exists (P4) |
| **Surveys (73)** | ❌ **NOT meanline-comparable.** Row 1 `MEAN` is an **unweighted arithmetic mean** (634/636 columns match to <1e-9), immersions cluster at both endwalls, span 12.5→105 %, and arithmetic−trapezoid is **+0.48 °R mean, sign not constant** — it cancels **neither in a level nor in a slope.** Our state is at **RMS**; at rh/rt = 0.375 that is **~10 % apart in radius.** |
| **Top speed** | **104.99 %**, not 103 % |
| **Three "12 mil" conventions** | vaned **10.552** · BMI **10.821** · tduct **≈12.0** — **13.8 % apart, identical labels** |

**The band is thinner than it looks:** `TPR70`'s ±0.16 % (2σ, coverage factor stated) is quoted for
**one design point, not per row.** We have no band for the other 146.

⚠️ **Open before the work slope can carry a claim:** Harrison 2024 Part 3 §3 puts the impeller TTR
change across the sweep **inside the <1 % uncertainty**, against our **−1.20 % ± 0.26 % (~9× SD)**.
Different measurands (station 3 vs 7) — **reconcile, or we claim a signal NASA calls noise.**
Also: clearance is set by **axially traversing the impeller**, so the **inducer gap moves 9.3→13.0 mil**
while the exducer goes 12→30 — **our input is one scalar** (`hecc_stage.py:56`).

### P3 · BASELINE — *"the first shot, as-is"*

Vaned (147 pts) + vaneless impeller-only + tduct. Vaneless **stage** recorded
`NOT RUNNABLE — no bend model`, **never silently skipped**.

### P4 · VANELESS — *"the bend"*

The 90° bend model. New code, TDD, its own validation. Unblocks the vaneless stage.
**New code written to make a test pass is not evidence** — it validates separately, first.

### P5 · STUDIES — *"propose, validate, hold out"*

Sensitivity probes to **locate** (never adopt). Correlation proposals under **train/test separation**
declared in advance (§6.2).

### P6 · VERDICT — *"the second paper"*

Conclusions; the short paper's §4 (`04-paper-outline.md`) — **and not one word of §4 before P5 reports.**

## 5. Open gates

| gate | question | blocks |
|---|---|---|
| **G0** | Is NASA's ≈2.2 % geometry figure real or an artefact? What geometry did NASA's CFD use? | **everything** |
| **G1** | ~~Is the 4.6847 anchor measured?~~ **CLOSED — MEASURED.** Braunscheidel Table 5: design intent 4.85/4.80, **measured 4.68**, different columns. `docs/centrifugal/37…md` §2 is **wrong** and needs correcting. | — |
| **G2** | ~~Does the archive state a wider band?~~ **CLOSED — the archive states no uncertainty at all.** Our ±0.16 % survives. | — |
| **G3** | `TCEXSET − TCEX1 = +3.000 mil` exactly (vaned, vaneless-BMI); 0.000 (tduct). Is a vaned "12 mil" line really ~9 mil? Compounded: the model may feed the circumferential **maximum** of an **eccentric** impeller where it wants a mean (≈10.5 mil) | Phase 1 clearance fix; all of Phase 5's clearance work |
| **G4** | `4.6847` matches neither Table 5's printed `4.68` nor any CSV row (nearest `4.662645`) — **untraceable digits** | must be sourced or marked `# UNVERIFIED` before Phase 6 |
| **G5** | Backsweep **30°** (two archive sources, and doc 37) vs our **36.0°** (STATUS.md, "NASA Fig 18") | Phase 1 |

## 6. The rules this campaign runs under

1. **One coefficient set. All machines. No per-machine retuning.** The archive is one machine and buys
   no exemption.
2. **Train/test separation is declared in advance.** A machine is **either** a training machine **or** a
   test machine, **never both**. If a correlation is fitted on HECC, **HECC leaves the sign-split test
   set** and Eckardt/CC3 carry it. Undeclared, this is the thing that looks like fraud in review.
3. **Inputs before coefficients.** Fitting coefficients over a known-wrong input bakes the input error
   into the loss set irreversibly, wearing a physics costume.
4. **Sensitivity probes locate; they never adopt.** One at a time, recorded in the scorecard, reverted.
5. **Every number regenerated, never recalled.** STATUS.md: *"the pre-adoption figures were 14.4 % /
   9.8 % / +6.5 %. Two of the three had drifted; the verdict did not."*
6. **A null is a result.** Reported with the same weight as a hit.
7. **If the residual dies to better inputs, we report that.** It was an input error, and we would
   rather know. `04-paper-outline.md` §4 pre-commits the wording.

## 7. Known defects this campaign must fix (found today, not yet fixed)

| # | defect | evidence | effect |
|---|---|---|---|
| ~~1~~ | ~~Standard-day BCs; CC3 does this correctly, HECC does not~~ **RETRACTED — NON-ISSUE FOR THE MAP.** Corrected normalisation already absorbs the P₀ level: `docs/centrifugal/08-reynolds-and-test-condition.md` §2.3 proves impeller PR invariant to **6 decimals** between conditions, and the archive **confirms** doc 08 rather than contradicting it. The "CC3 correct / HECC wrong" framing is **false**: CC3 de-corrects and solves at the physical 85 360 Pa (`cc3_stage.py:272-276`); HECC solves the corrected pair at reference. **Equivalent parameterisations of the same corrected-map solve.** | claimed by sources review; **refuted by task C** | none on the map |
| 1a | **Reynolds is NOT absorbed** — our solve carries Re **1.366× too high** at 100 % Nc (1.08–1.47× across the map; Sutherland μ). But reach is tiny: **exactly one** Re-dependent correlation exists — parasitic `ImpellerDiscFrictionDaily` (Kf ∝ Re₂^−0.2, `losses.py:1537`), under-predicted ~6.4 % ≈ **0.04 pt η**. Every Cf is a fixed constant (Jansen 0.004, diffusers 0.005). Fully Re-closed: ~0.08–0.1 pt η, **~0.1–0.2 % of PR — ≤5 % of the gap.** | task C, computed | real, small; **cannot move the structural residual** |
| 1b | **`state.py:75` Sutherland `viscosity(T)` HAS NO CALLERS.** Doc 08's patch P2 was never wired. Disc friction uses **μ(288 K) at a ~400 K station** (`losses.py:1529`, `coefficients.py:183`). | task C | a genuine wiring defect |
| ~~2~~ | ~~`num_blades = 15`; the exit sees 30~~ **RETRACTED — NOT A DEFECT.** Already resolved three ways: `Z_le = 15` (`solver.py:442`), `Z_exit = 30` (`solver.py:468`), `Z_eff = Z_FB + Z_SB·(L_SB/L_FB) = 25.4048` for slip/wetted area (`components.py:256`, Aungier via Yang 2023). Slip receives `Z_eff` (`slip.py:284`). Each station uses the count physically present there. | claimed by geometry review; **refuted by code inspection** | none |
| 3 | **Clearance = circumferential max** of an eccentric impeller; model wants mean | read-me §6.2.1 | ≈0.5 % in PR30 — **and fixing it makes agreement worse** |
| 4 | `39-r9-result.md` **stale by 4×** (+4.40 % → **+1.12 %**; Eckardt −4.51 % vs canonical −2.73 %) | live re-run | a published-internal doc disagrees with the generator |
| 5 | `map_vaned.csv` is a **digitisation** | `01` F1 | superseded 147:20 |
| 6 | `VanelessSpace` destroys **1.425 % of P₀ — 0.69× the whole residual — on a `Cf` marked `# UNVERIFIED`** (`diffusion.py:198`) | physics review | contaminates every station-3 comparison |
| 7 | The vaneless shroud is a **different part** (12.182 vs 12.305 in) | geometry review | reusing the vaned one **fails silently** |

## 8. Model routing

Mechanical, wide work (case-spec generation, driver, scorecard rendering) → Fable.
Physics adjudication (Phase 0, Phase 5 study design) → strongest available model.
Phase 0 is running **two independent arbiters on different models**, compared rather than trusted.
