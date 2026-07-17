# Design — the HECC archive campaign and the scorecard

**Date:** 2026-07-17
**Branch:** `feat/nasa-hecc`
**Status:** design approved (shape); **Phase 0 blocking and in flight**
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
| inlet plenum P₀, T₀ | `P00`, `T00` per reading (rig ran **10.3–10.9 psia**) | ⚠️ **standard-day — a defect.** CC3 is handled correctly in this same repo; HECC is not |
| corrected + mechanical speed | `NCRPM` per reading | constant `21789` (attained by **no** archive row) |
| exit tip clearance | `TCEX1` / `TCEXSET` | ⚠️ see gate G3 and §5 |
| backface seal ΔP | `CLSDP` | not modelled |
| geometry ref | per Phase 0 | design-intent hot |

SI internally; convert at this boundary only (CLAUDE.md). Every case carries a provenance header
naming the reading (`RDG`) it came from.

### [2] Driver — `my_scripts/hecc_campaign.py`

Solves every case; appends one JSON record per case to `results.jsonl`: case id, inputs hash,
coefficient-ledger blob, model outputs at every station, convergence status. **No judgement, no
formatting, no comparison.** A non-converged case is recorded as non-converged, never dropped.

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

### P1 · INPUTS — *"measure what we assumed"*

The input-fix **BLOCK** — adopted or rejected together, on physics, committed in writing **before** the
block runs (`02-what-it-cannot-do.md` §2.1): test-day BCs; clearance (mean vs circumferential max);
backsweep 30° vs 36°; **splitter-LE metal angle from archive coordinates** (measured, per P0 §5.1);
TE radius **stays** design-intent hot. Includes the **splitter-LE station** in `StationSeries`.

**Known ceiling, established in P0:** this can fix the **pressure** half of NASA's effect and **can
never** fix the **work** half — incidence is an internal loss and cannot move `Vt2`. **P1 must measure
the work/pressure partition of NASA's 0.109 before anyone claims it.**

### P2 · INSTRUMENT — *"build the scorecard before we need it"*

Case-spec generator + driver + scorecard + guard test, built against the **current** model, so the
instrument exists before there is any temptation to shape it around a result.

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
| 1 | **Standard-day BCs**; rig ran 10.3–10.9 psia | archive `P00` | unquantified; CC3 does this correctly |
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
