# The complete experiment register

> ## 🛑 CANONICAL NUMBERS LIVE IN `docs/paper/CURRENT-NUMBERS.md`
> That file is **GENERATED** by `my_scripts/current_numbers.py` from a full re-solve, and
> `tests/validation/test_current_numbers.py` **fails if it drifts by a single digit**. Any number in
> *this* document that disagrees with it is stale. **Cite the generated file, never a prose summary.**
> Rows below marked *(post-E-R3)* are current; rows recording an experiment **as it was run** keep
> their original numbers on purpose — they are the historical record, not a status report.


**Purpose.** This project's primary contribution is methodological and negative. Every hypothesis
anyone might plausibly form about this model — every knob, every candidate mechanism, every "have we
tried X" — has already been tried, and this document says what happened, with numbers, so nobody
spends a week re-running it. **A refuted experiment is not a failure to be hidden; it is a result that
saves the next person weeks.**

Format: one row per experiment. The last column is written for a future researcher (including a future
us) about to have the same idea — it must be specific enough to stop them, not just note that something
"didn't help." Every number cites a doc section, a file:line, or a commit hash. Where two sources
disagree, both are reported.

---

## A. Upstream defects found (`turbodesign/` core — axial-only assumptions)

Nine defects (A–I), found in `docs/centrifugal/00-root-cause-analysis.md`. The normative summary
(`docs/PHYSICS-RULES.md`) promotes only five of them (A, E, F, D, I) in its top-level table; B, C, G, H
are real, confirmed findings that simply never got promoted into the project's headline document — an
omission, not a contradiction, but the kind of gap this register exists to close.

| # | defect | predicted | measured | verdict | DO NOT RETRY BECAUSE |
|---|---|---|---|---|---|
| A1 | `P0R₂,ideal = P0R₁` (`compressor_math.py:246,363`) — true only iff U₁=U₂ | No prediction pre-registered; derived analytically: `P0R₂,is/P0R₁ = (T0R₂/T0R₁)^(γ/(γ−1))` | HECC: T0R₂/T0R₁=1.352 ⇒ true ratio **2.873**, code discards it entirely. Impeller PR: code=1.90 vs corrected=6.82 at identical work input. On NASA's own axial `example9.2.py` the fix moves P0R **+1.57% at hub, −1.92% at shroud** | CONFIRMED — root cause of the ~54-point efficiency hole | This is **not** axial-invisible: it vanishes iff `r₂==r₁` *per streamline*, not iff `φ==0`. A real axial compressor contracts its annulus, so U₁≠U₂ off the meanline. Any upstream PR needs axial regression baselines (`00-root-cause-analysis.md` §4). |
| A2 (B) | Impeller exit b₂ forced to 0 by "hub/shroud same x" (`GEOMETRY_ISSUES_SUMMARY.md` Fix #1, rule inverted) | none recorded | Exit area 1.63e-4 m² (as-fixed) vs 0.020977 m² (correct) — **129× too small**. Explains PR insensitivity to backsweep (Δ0.001/3°), to diffuser loss (Δ0.000/±20%), and the `radeq` hang at 3/5/7 streamlines | CONFIRMED | The `radeq` hang is **not** a radial-equilibrium bug requiring a minimum-span guard — it is degenerate span from b₂=0. Rule: `area=2πr·b·(1−blockage)`, one formula at any φ; never branch on "does this station look axial" (`docs/PHYSICS-RULES.md` rule 4). |
| A3 (C) | No slip factor exists anywhere in the library (`grep` for slip/Wiesner/Busemann/Stanitz finds only a loss model) | none recorded | With backsweep 37.5°, Wiesner σ≈0.87, Z=15 ⇒ ψ_euler=0.72, +5% parasitic ⇒ **ψ≈0.79–0.81** = NASA target. Without slip: ψ=0.955 | CONFIRMED missing mechanism, matches the observed over-prediction exactly | Don't add slip inside `turbodesign/deviation/` (axial module). Rule 7: slip is a *velocity deficit*, never an additive angle; never apply to a vaned diffuser (Coriolis term vanishes at ω=0) — use Carter's rule there. |
| A4 (D) | All 16 OTAC centrifugal loss models declare `LossType.Enthalpy`; `compressor_math.py:200-213` handles only Pressure/Polytropic/Entropy, defaults Enthalpy to `Yp=0` | none recorded | `ImpellerVarious()` on a rotor ⇒ a loss-free, isentropic impeller, no error, no warning | CONFIRMED, but **self-corrected twice in-doc**: originally reported "14 models"; real count is **16**, verified directly against `otac.py` (16 `class ... (LossBaseClass)` definitions, each `super().__init__(LossType.Enthalpy)`). **4 of 16 are PARASITIC** (`ImpellerDiscFrictionDaily`, `ImpellerRecirculationOh`, `ImpellerRecirculationAungier`, `ImpellerLeakageAungier`). Also retracted: `turbine_math.py:73-74` does **not** implement the Enthalpy branch — it's a docstring in a function that never calls the loss function; real dispatch is `turbine_spool.py:626-645`, and currencies differ (turbine ΔT₀ in K vs OTAC Δh in J/kg, 10³–10⁴) | Do not "wire all 16 into `Yp`" — that was the original, retracted fix. A parasitic loss **adds work**, not pressure; routing it into a pressure-loss coefficient violates rule 6 and makes the efficiency rollover unreproducible at any coefficient value. Must classify before wiring. |
| A5 (E) | `Vr = W·sin(φ)` should be `Vm·sin(φ)` (`compressor_math.py:261`) | none recorded | Axial: sin(0)=0 → invisible. Centrifugal exit φ=90°: `Vr=W` (whole relative speed) → meaningless. Adjacent branch (`:365-366`) and `stator_calc` (`:84-85`) already correct | CONFIRMED, genuinely axial-invisible, zero regression risk to fix | — |
| A6 (F) | Band-area formula `S/2·dx²+r·dx` adds m³ to m² (`flow_math.py:37-40`, copy-pasted to `passage.py:171`, `inlet.py:192,220`) | none recorded | **CORRECTED IN-DOC**: original "2.2% low" claim understated the defect ~8×. Actual: **−16.5% at 2 streamlines, −8.3% at 3, −4.2% at 5** (2.2% corresponds to ~9 streamlines). Also goes negative on a decreasing-x cut, the natural ordering at a centrifugal exit | CONFIRMED | **Not** axial-invisible — guards on `dx`, not `φ`; any sloped-endwall axial station takes the buggy branch, and `compute_streamline_areas` is shared with `turbine_math.py`/`turbine_spool.py`. **Fixing it changes axial turbine results** — the library's primary use case. No free fix; requires axial regression baselines first. |
| A7 (G) | Exit Mach hard-capped `bounds=[0.01,1]` (`compressor_math.py:329`) | none recorded | Real centrifugal M_rel≈1.0–1.2 at inducer shroud, M₂≈1.0–1.3 at impeller exit, **without choking** | CONFIRMED, axial-invisible, safe to fix | Rule 5: choke is on meridional Mach, `Ma_m=1`; `if M>1: choked` is a bug — absolute M routinely exceeds 1 without choking (HECC: M₂≈1.08, Mm₂≈0.22–0.30). |
| A8 (H) | Outlet BC inert — `compressor_spool.py:480`, `transfer_quantities(rows[-2])` overwrites outlet P0; `Outlet.init_total(P0=...)` never used as a residual | none recorded | 450 kPa and 480 kPa back-pressure runs give **bit-identical** PR=2.9869270806803803 | CONFIRMED, reproducible | — |
| A9 (I) | `solve()` non-idempotent — `P0_ratio` written as an output at `flow_math.py:132`, read back as an input | none recorded (found 2026-07-11, "on no earlier list") | Calling `solve()` 3× on identical inputs: PR walks **1.302 → 2.009 → 2.029** | CONFIRMED, affects every caller | `solve_massflow_for_pressure_ratio` calls `solve()` from inside `minimize_scalar` — every published result from that path was optimised against a *drifting* model. No upstream PR touching A, F, or I without axial regression baselines. |

**In-document retraction (`00-root-cause-analysis.md` §4, self-corrected):** an earlier version of
this same document claimed *"A, E, F and G are all invisible in an axial machine"* and, from that,
*"all six upstream defects are invisible on an axial machine, so fixing them carries no regression
risk."* **Both are FALSE for A and F** (see A1, A6 above) — corrected in place, in the same document.

---

## B. Implementation slices S0–S8 (`turbodesign/centrifugal/`)

Each slice was pre-registered (`docs/centrifugal/16-code-update-plan.md`, `17-tdd-plan.md`,
`15-experiments-prereg.md` E1–E6) **before** being run. Six of them (S1, S2, S4-magnitude, S7 net,
and both R9/R10 folded into S7) moved the model **away** from NASA — this is the paper's spine.

| slice | defect | pre-registered prediction (citation) | measured | verdict | commit(s) |
|---|---|---|---|---|---|
| **S0** | Citation/provenance truth-up only — D3 (Qiu F-factor), D4 lineage, "Li 2023"→Yang/Liu/Zhao 2023, `ln(1−Df)` claim | *"REFUTED IF any number moves"* (`17-tdd-plan.md:28-29,37`) — a docs-only slice must stay docs-only | Bit-identical. D3 RESOLVED (Appendix derivation carries the leading 2, body Eq.6 is a typo). D4 lineage found: Gambini & Vellini, Springer 2021 Ch.6 (paywalled, eq.# UNVERIFIED). `ln(1−Df)` claim **retracted as UNVERIFIED** (NACA RM E53D01 not held) | N/A — output-invariant by design; PASS | `2a1028f` |
| **S1** | `_camberline_length`'s φ used `Vm1/U1=0.759` (LE flow coeff.) where the source (Gambini & Vellini) wants the **global** `φ_t=0.0608` — **12.5× too large**. `L_z=0.580 m` exceeds the impeller's own diameter (0.432 m) | ψ 0.8235→**0.8281 (+2.23%)**; stage PR 4.9222→**4.9795 (+6.29%)**, worse by 1.22 pt. Refuted if PR does not rise ≥1.0 pt or Δh_sf does not fall ≥900 J/kg (`15-experiments-prereg.md` E1) | Initial GREEN matched the prereg almost exactly using an intermediate length `l_blade_m≈0.2925m` (`l_main_m/mean(cos β1b)`) — but that method was itself a **sixth cross-station bug** (a one-station LE angle projected over the whole S-shaped blade, 23% inflation) and was **rejected same-day**, replaced by a true measured 3-D camberline arc integration: `l_blade_m=0.237875 m`. **Final shipped: PR 4.9222→4.9930 (+6.58%)**, i.e. **+1.51 pt**, not the pre-registered +1.22 pt | CONFIRMED direction (worse), overshot its own magnitude prediction because the adopted method changed mid-slice | `e960979` (GREEN, matches prereg), `29ff008` (rejects LE-projection, ships measured arc) |
| **S2** | Shipped `D_f` used Coppage's Df + the **no-splitter** constant K_BL=0.75 (applied unconditionally) + Aungier's **fractional** Z_eff, "a combination appearing in no source." Galvas TN D-7487 Eq. B59 (FORTRAN `CONST1=0.75; IF(SPLT.EQ.1) CONST1=0.6`) prescribes K_BL=0.6 and **integer** Z=30 for splittered impellers | ψ→≈+1.95% (better); PR→≈+6.5% (WORSE). Refuted if ψ and PR move the SAME direction (`16-code-update-plan.md:85,87-89`; E4, `15-experiments-prereg.md:139-149`) | `Z=30,K_BL=0.6`: ψ **0.8259 (+1.96%)**, PR **5.0040 (+6.82%)** — ψ matches almost exactly, PR just beyond the ≈+6.5% band. Isolated single-coefficient step (old→sourced): **+0.24 pt**, matching E4 exactly. Full defensible bracket `[15,0.75]…[30,0.6]` spans PR +6.18%→+6.82% (0.64 pt total) | CONFIRMED — worse on PR (+0.24 pt), better on ψ, opposite directions as required (internal/parasitic split intact) | `34b828f` |
| **S3** | `W_th := W1ξ` makes `ImpellerEntranceDiffusionAungier` identically zero forever, even though `A_th=0.020525 m²` sits populated and unused. Meroni-style throat solve (continuity+rothalpy+isentropic) should make it live but stay ≈0 at design ("the throat is matched," 0.3% gap, `Wth=217.4 m/s`) | Design point unchanged to 4 s.f.; refuted if loss exceeds 200 J/kg at design (`17-tdd-plan.md:110-114`; E2, `15-experiments-prereg.md`) | **RETRACTED, then reinstated with caveats.** The "matched" claim used inlet velocities from an **unverified research brief** (`Vm1≈152,U1≈154`), not the model's real converged state (`Vm1=139.07, U1(RMS)=183.27`). Recomputed: throat is **7.9% larger**, not matched; `Wth=202.3` vs `W1ξ=230.06`; **Δh_edf=248.3 J/kg at design** — crosses the 200 J/kg bar under the RMS convention. R11 downgrades this: under an arithmetic-mean convention the raw term is ≈9 J/kg (net ≈0) — the 200 J/kg bar sits *inside* a 0–309 J/kg convention band, not cleanly past it. Off-design (convention-independent, robust): 665.7/1155.2/1708.9 J/kg at 90/80/70% flow. PR moved 5.0040(+6.82%)→**4.9914 (+6.55%)** | Own prediction REFUTED (`13-literature-review.md` §1.1, explicit retraction); result is convention-sensitive, downgraded from a clean REFUTE | `e4815cc` (fix), `4fdb518` (RETRACTION of "matched" claim) |
| **S4** | TE metal blockage (1.5837%, derived from NASA Appendix C) absent; `ImpellerMixingAungier` hardcoded unblocked `A₂=2πr₂b₂` — shipping blockage without also fixing mixing would silently decouple the two, so both land in one commit | ψ≈−0.27 pt, PR≈−0.36 pt. Refuted if a zero-blockage run is not bit-identical to today (`17-tdd-plan.md:136,138`) | ψ **0.8259(+1.96%)→0.8190(+1.11%)** = **−0.85 pt** (≈3× predicted magnitude); PR **4.9914(+6.55%)→4.9798(+6.30%)** = **−0.25 pt** (close to prereg). **The mechanism attached to this number was written down wrong TWICE** — see Section F | PR toward NASA as predicted; ψ toward NASA but 3× the predicted magnitude, for reasons initially misdiagnosed twice | `4cb610e` (fix), `51df6c5` (mechanism correction) |
| **S5** | Vaned-diffuser cascade used **40 vanes** at the LE where only **20** physically exist (splitter LE at r=0.2488 m, downstream) — understates Lieblein's Df denominator, understates loading loss | Impeller bit-identical; PR **−0.3 to −1.2 pt**. Refuted if converged diffuser P₀ loss exceeds ~7.17% (NASA's own measured cap, Table A.5) (`17-tdd-plan.md:158,160-163`; E3) | Length-weighted `Z_eff,vd=33.4575`; Df **1.078→1.136**; diffuser P₀ loss **6.320%→6.876%** (still under the 7.168% cap); PR fell **0.63 pt: 6.30%→5.67%**, inside the pre-registered band | The ONE slice that improves agreement — and it is capped by measurement, not by the residual | `978595f` |
| **S6** | Qiu's `Δσ_turn` proxy substitutes `tan(β2b)=+0.028` for the real signed `s₂·(dβ/dm)₂/cos β2b = −0.008` — wrong sign, ~3.5× magnitude, inverts the σ(φ₂) trend | Shipped outputs bit-identical (Wiesner stays default); with the real geometry, Qiu gives ψ+6.4%, PR+8.9% — substantially worse. Refuted if `dσ/dφ₂≤0` with the real dβ/dm (`17-tdd-plan.md:187-188,191-192`; E5) | Proxy **deleted, no fallback** (Δσ_turn=0 absent dβ/dm — Qiu's own treatment of an unavailable gradient). Shipped outputs bit-identical, exactly as predicted. Qiu FULL (unused): σ=0.9327, ψ+6.4%, PR+8.9%. R6 later found the docstring claimed Z=30 but the solver actually wires `Z=Z_eff=25.4048` (σ_qiu=0.9265, not 0.9361) — recorded, not fixed (output-invariant since Qiu is unused) | Output-invariant, as predicted; fourth honest-input-makes-it-worse instance | `531c2e1` (delete proxy), `8c76c63` (R6 Z-wiring finding) |
| **S7** | Re-baseline + FREEZE. Not a defect fix — a process gate | *"Six correct changes, and the gap does not close... If it DOES close, something has gone wrong."* (`17-tdd-plan.md:227,229-231`) | R9 (Z_eff→Z_exit for Jansen clearance + Aungier mixing) folded in first: PR 4.950241(+5.67%)→4.954036(+5.75%). R10 (diffuser friction d_h convention) folded in second: PR 4.954036→**4.955847 (+5.79%)**. Frozen at PR **4.955847012745787**, ledger blob `2ddced1b98fe10df2b64639c230da8e47ed2000e` | Prediction CONFIRMED — gap did not close; **net +0.72 pt** across S1–S7 vs the original shipped baseline (+5.07%→+5.79%) | `7274989` (freeze), `e10b665` (R9), `7c826b4` (R10) |
| **S8** | The one-coefficient-set doctrine test on Eckardt O. Five branch hypotheses pre-registered (H_bias/H_Mach/H_loading/H_ours/H_doctrine); hand-computed **before** the driver existed: σ_Wiesner=0.87718 exactly (radial blades ⇒ Vt2=σU2 exactly); Euler ΔT₀ shortfall −2.74/−2.84/−3.72% (10k/14k/18k rpm); gate ±1.5% | *"REFUTATION IS SYMMETRIC AND WILL BE HONOURED... BOTH ARE PUBLISHABLE; NEITHER IS A FAILURE"* (`21-prereg.md` §11-12) | Model misses **LOW** at all 5 Eckardt O points: −1.74% to **−7.07%** (decisive point −4.57%, k=3.05σ). HECC misses **HIGH** (+5.79%, k≈37σ) — opposite sign at the same relative Mach (M_w1s≈0.85: +5.79% vs −7.07%, a 12.9-pt spread). Hand-predictions confirmed almost exactly: σ=0.87718 exact; ΔT₀ shortfall measured −2.69/−2.79/−3.66% | **H_doctrine CONFIRMED — the one-coefficient-set doctrine is FALSIFIED.** H_bias and H_Mach both dead | pre-reg corrected in `16c6940`; result `594326f` |
| (unlabeled, post-S8) | E-R2a/E-R2b — the loss-channel probe. Run against the frozen `OhLossSet`, untouched, as two new separately-named candidate sets | a1 (Coppage swap ⇒ PR moves <1% on every machine); a2 (ψ/η improve); a3 (one coefficient, all machines); b1 (required-internal-loss inversion, opposite-signed per machine); b2/b3 (a non-collapsing mixing form closes the gap with one coefficient set) — `25-prereg-r2.md` | a1 **PASS**: PR moved −0.146%/+0.000%/−0.067% (HECC/Eckardt/CC3). a2 **FAIL**: ψ/η overshoot past target (HECC ψ 0.8193→0.7870, past 0.8100). a3 **PASS**. b1 **PASS, and IS the surviving result** (Section H). b2/b3 **FAIL — mixing loss bit-identical from Z=25 to Z=1,000,000 on all three machines** | a1/a3/b1 CONFIRMED; a2/b2/b3 REFUTED — see Sections D, F, H | `6916502` |

No document ever defines a slice literally named "S9." A single stray reference in
`data/coefficients.md:376` ("the same pattern as slices S1/S2/S9/R9") is loose shorthand with no
corresponding entry anywhere else — itself a small instance of the project's own "verify against the
source" lesson.

---

## C. Review fixes R1–R13 (`docs/centrifugal/20-review-fixes.md`)

| # | defect/claim reviewed | predicted | measured | verdict | DO NOT RETRY BECAUSE |
|---|---|---|---|---|---|
| **R1** | `ImpellerLeakageAungier.delta_h = mdot_cl·Ucl/(2·mdot)` → dimensionally **m/s, not J/kg** (one power of `Ucl` short). Citation "Aungier via Kovář et al. 2021 §3.1.6" is **fabricated** — §3.1.6 is the *clearance* loss, no leakage equation exists there | No prediction — the doc explicitly forbids guessing the missing factor. Illustrative-only counterfactual: a `·U₂` fix would give ~950 J/kg, ψ +~0.5 pt | Value unchanged (1.9 J/kg = 1.91 m/s); status changed to `# BROKEN`; strict-xfail test added proving the defect via a scaling argument (`Δh_lk` scales as `k¹` under uniform velocity scaling; a true J/kg quantity must scale as `k²`) | **NOT FIXED — flagged, not fixed.** Debt D6 re-opened | Repairing needs inventing a factor with no primary source — the exact magic-number anti-pattern the project exists to prevent. This is the **EIGHTH instance** of "a term that cannot be caught being wrong" (§ Methodology Findings below) — it survived because it is numerically tiny (1.9 J/kg vs disc friction's 1260), not because it fired correctly. Wait for Aungier (2000)'s own primary before touching the value. |
| **R2** | The S4 ψ-overshoot mechanism ("mixing loss's larger A₂-driven Δh feeds the coupled continuity solve's Cm₂, amplified ~2.5× via `te_residual`") | Quoted verbatim in commit `4cb610e`, `data/coefficients.md`, `tests/unit/test_ledger_truth.py`; this project's OWN review doc first re-proposed the ~2.5× amplification claim as the correction | Decomposition: un-blocking *only* the mixing-A₂ term (leaving velocity-triangle blockage in place) moves ψ **+0.018 pt, OPPOSITE sign**, ~2% of the effect. With internal-loss/continuity coupling switched off entirely, ΔCm₂ = 1.485 m/s (**1.02×**, not 2.5×) and Δψ = −0.271 pt — reproducing the prereg's own first-order chain almost exactly with **zero loss feedback**. True split: Euler channel −0.275 pt (prereg's chain — right); PARASITIC channel −0.592 pt (the entire overshoot, `ImpellerRecirculationOh`'s exponential response to shifted Cm2/Vt2) | **BOTH proposed mechanisms REFUTED by their own measurement** — one of them by the review document written specifically to catch the first | The mechanism was invented wrong **twice** — once in a commit message, once in the review doc whose entire purpose was to catch the first error. The number was honest both times; the *explanation* was wrong both times. Never trust an explanation next to a number without re-deriving it. `51df6c5`, `6415358`, `6916502`; original wrong commit `4cb610e`. |
| **R3** | `losses.py` docstrings still asserted claims retracted by commit `4fdb518` — *"the throat is matched to 0.3%"*, entrance-diffusion *"clamped to zero ... an OFF-DESIGN loss ~150 J/kg at 90% flow"* | No prediction — factual-consistency check against the project's own already-passing tests | Real values: `Wth=202.3` vs `W1ξ=230.06` (**not matched**); `Δh_edf=248.3 J/kg AT DESIGN**; 665.7/1155.2/1708.9 J/kg off-design | Docstrings retired to match code reality; nothing computational changed | Do not re-litigate throat-matching — settled. Only the doc text was stale (`7dee314`). |
| **R4** | `Impeller.l_blade_m` docstring enshrined the **rejected** LE-angle-projection derivation (0.292394 m) as canon, including the sentence *"used because it reproduces the value this project's prior research already validated the prediction against"* | N/A — documentation-consistency audit | Driver ships 0.237875 m (measured 3-D camber arc) with the opposite rationale from the docstring | Docstring inverted: measured arc ADOPTED, LE-angle projection REJECTED with reason stated | This is the **derivation-fitted-to-prediction anti-pattern, preserved in the public API docs.** "Agreeing with your own estimate is not validation" — do not resurrect the LE-projection method even as a fallback; it was nearly adopted precisely because it matched a figure the project itself had guessed earlier. |
| **R5** | `my_scripts/hecc_stage.py` printed the retracted `ln(1−Df)`-UNDEFINED claim on every run; a BINDING doc (`12-model-as-implemented.md`) asserted the same claim plus stale numbers (Df=1.07, chokes ~8% high) | N/A | Actual: Df=1.136 (post-S5); driver's own output actually says chokes **+11.1%** high, not ~8% | Both files updated to match `diffusion.py`'s own already-correct retraction | Stale-output bug, not a physics question. Nothing to re-derive. |
| **R6** | Qiu slip docstring asserted *"Z here is the EXIT blade count (30 for HECC) ... an exit quantity throughout"* | N/A | Only production caller (`Stage.solve`) actually feeds **Z=Z_eff=25.4048**. σ_qiu(Z_eff, real dβ/dm) = **0.9265**, not the 0.9361 the docstring/ledger quoted (computed at Z=30) — an 18% pitch overstatement under actual wiring | Docstring corrected; **not re-wired** (would also move Wiesner's shipped σ from 0.9066 to 0.9168, not output-invariant) | **Live landmine**: fires the moment Qiu is ever adopted for the speedline. Requires an explicit decision (document Z_eff-as-wired, or thread a separate slip-Z) before Qiu becomes default. |
| **R7** | Choke term `Cr=A1·sin(β1ξ)/A_th` (code) vs Kovář et al. 2021 Eq.(21) `Cr=√(A1·sin(β1ξ)/A_th)` (verified against the held PDF) — **square root dropped** | N/A | √ restored. Swept 3.45→5.82 kg/s: `Δh_choke=0.0` at **every** point, both before and after, because the vaned diffuser's own throat chokes first (fails at 5.83 kg/s, before the inducer criterion's ~5.86 kg/s is reachable) | Restored, but **numerically INERT on HECC at every achievable flow** | "A term that never fires still cannot be caught being wrong." Would need a different machine/operating point to actually exercise this term at all. |
| **R8** | `throat_relative_velocity` cited "Meroni, Zühlsdorf, Elmegaard & Haglind (2018), *Applied Energy* 232:139–156, Eqs. (3)-(5)" with specific equation numbers | N/A | **AT THE TIME:** `research/papers/` held no Meroni PDF, so the equation numbers were cited to a paper NOBODY HAD OPENED. ✅ **MERONI (2018) IS NOW HELD** (`docs/SOURCES.md`) — ⚠️ **but the `# UNVERIFIED` marks STAY until someone actually opens it and checks Eqs. (3)–(5). ACQUIRING A PAPER IS NOT READING IT.** Same docstring correctly marks Kosuge PAYWALLED/NOT HELD — then cites Kosuge *via* the equally-unheld Meroni | Citation marked `# UNVERIFIED — paper NOT HELD`. Physics independently re-verified (own bisection agrees to 1e-6 with an independently-coded `brentq` solve) | Do not re-cite specific equation numbers to a paper never opened, even when the physics checks out independently. |
| **R9** | `ImpellerClearanceJansen` and `ImpellerMixingAungier` consumed `Z_eff=25.4048` (wetted-length construct) at the impeller **exit**, where 30 physical blades exist | Jansen clearance ~√(1/Z) ⇒ **−8%**; Aungier mixing `ΔW=2πD₂Cu₂/(Z·L̃)` ⇒ ×0.847 (**−15.3%**); stage PR +5.67%→~+5.9% | Clearance: 947.07→**871.66 J/kg (−7.96%)** — matched. Mixing: 1722.55→**1725.36 J/kg (+0.16%)** — **prediction FAILED**: at this operating point `D_eq>2`, so `Δh_mix` depends on `dW` only through `W_max=(W1ξ+W2+dW)/2`, a small perturbation on a sum dominated by `W1ξ+W2` — an 18% swing in `dW` barely moves the squared term. Stage PR: +5.67%→**+5.75%**, undershooting the ~+5.9% prereg | Clearance CONFIRMED; mixing REFUTED (wrong reasoning about which sub-term dominates) | Called "the **SEVENTH cross-station instance**" — do not assume 1/Z scaling transfers cleanly to `Δh_mix`; check which branch (`D_eq≤2` vs `>2`) the machine sits on first (this exact branch later kills the whole "mixing/Z" mechanism, Section F). `e10b665`. |
| **R10** | Diffuser friction `d_h` used **40** (raw n_vanes+n_splitters) while the impeller's own friction `d_h` used **fractional** `Z_eff` — opposite conventions for the identical physical quantity class | No numeric % prediction; directive: pick one convention, justify it physically, apply consistently | `VanedDiffuser.solve` switched to `Z_eff_loading=33.4575`. PR: 4.954036→**4.955847 (+0.0018, further from NASA)**; ψ bit-identical; diffuser's own P0-loss metric fell 6.8774%→6.8434% (still under the 7.168% cap) | APPLIED — the SIXTH time honest sourcing moved the model further from NASA | Convention now fixed and consistent; only re-open if a new primary source for `d_h`'s definition surfaces. `7c826b4`. |
| **R11** | S3's pre-registered NULL (entrance diffusion ≈0 J/kg) — flagged as too-strongly "REFUTED" | N/A — downgrade of an existing verdict | Mean-radius convention: raw 9 J/kg → net **0** (null holds). RMS convention (what every sibling term uses): raw 309 → net **248.3 J/kg** (null fails). The 200 J/kg bar sits *inside* the 0–309 convention band | Downgraded from "REFUTED" to "**convention-sensitive**" | Two earlier documents gave two different root causes for the same fact (bad brief velocities vs a convention mismatch) — consolidate to one statement; do not let two explanations coexist (an echo of R2's meta-finding). |
| **R12** | `dbeta_dm_te`'s adopted point value **−4.8255 rad/m** presented as a single number | N/A — sensitivity-banding exercise | Sits at the **extreme end** of its own six-window sensitivity band (−4.01…−4.82) and is 7% above the independent secant estimate (−4.478); sign verified correct against Qiu's primary | Point retained (only the sign currently matters, Wiesner is default), but the band is now recorded | "A point estimate at the edge of its own uncertainty is a knob waiting to happen." If Qiu is ever adopted, propagate the band, don't silently re-collapse to the point. |
| **R13** | Two numbers both claimed as "the diffuser choke flow": ledger's 5.86 kg/s vs driver's printed 5.82 kg/s, previously described as "coincidentally agreeing within 0.1%" | N/A — reconciliation task | They are **not the same quantity**: 5.86 kg/s is the inducer's own unreachable analytic ceiling (`inducer_choke_mdot`); 5.82 kg/s is the diffuser row's actual solver-observed choke point (fails at 5.83, on two independent grids) | Reconciled by **relabeling**, not by grid resolution | Never merge these into one row again — they measure different physical quantities on different blade rows. |

**The "eighth bug."** Reported in the R1 section heading itself and confirmed by commit `7374834`'s
message: *"R1: the leakage loss is dimensionally m/s, not J/kg — the EIGHTH instance of a term that
cannot be caught being wrong."* See Methodology Findings for the full recount (the true number is
confirmed as **8**, but `docs/paper/00-INDEX.md` §6.1 — written before R1 landed — still says "seven"
and was never updated).

**The prereg-was-wrong-in-the-way-it-was-written-to-prevent finding (`21-prereg.md` §11, commit
`16c6940`).** In the *same document*, within one hour: §9.1 correctly cancels LSCC because its PR
values are labelled "Estimated" (design predictions, not measurements). §9.2, written next, then names
TM-75232 Table 4.1's "18,000 rpm / PR_t 2.683" as a *decisive measured* Eckardt target — but Table
4.1's own caption reads *"DESIGN DATA ... ACCORDING TO [4.1]"*, a 1969 Daimler-Benz design-code output,
eight years before the machine was ever measured (Eckardt's own Table 6.1, by contrast, is captioned
*"...MEASURED"*). §11 states it directly: *"Sections 9.2 and 10, written above, are WRONG, and they are
wrong in EXACTLY THE WAY §9.1 WAS WRITTEN TO PREVENT."* The document that diagnosed the disease carried
the disease, one section later, about the very next machine.

---

## D. The falsifications

| # | experiment / probe | predicted (pre-reg citation) | measured | verdict | DO NOT RETRY BECAUSE |
|---|---|---|---|---|---|
| D1 | **Monte-Carlo identifiability** — 400 samples over the published-range coefficient box, backsweep box narrowed to Fig-18's ±1.5° | Some combination inside the published range should fit HECC's measured speedline | **No point fits.** Best sample still misses PR by 14.4% RMS, η by 9.8%, choke by +6.5%, against a 2% tolerance | FALSIFIED — the residual is STRUCTURAL | `docs/paper/00-INDEX.md` §5.1; `STATUS.md` §headline; `my_scripts/hecc_identifiability.py`. Caveat stated against the project's own interest: the box contains no recirculation coefficient (Oh 1997 publishes one value, no range) — but a *free* recirculation scale (D2 below) shows it cannot move PR at all anyway, so this does not reopen the falsification. |
| D2 | **Parasitic probe** — delete `ImpellerRecirculationOh` entirely (90.3% of all parasitic work, −11.8 kJ/kg) on HECC | If recirculation drove the pressure error, PR should move substantially | PR **4.9558→4.9460 (−0.20%)**; ψ **0.8193→0.7759 (−5.29%)** | FALSIFIED — recirculation cannot move pressure at all | Rule 6: parasitic adds work, not pressure. PR error is +5.79%; deleting the term moves it 0.20% — 29× too small. Never wire a parasitic loss into the pressure channel expecting it to close a PR gap, at any coefficient value. `24-the-map.md` §2a; `12bad71`; `6415358`. |
| D3 | **Slip-Z probe** — sweep blade count Z across every defensible reading | Some Z should jointly satisfy ψ, PR, η, and choke | No Z does: Z=15→PR −1.1%; Z=25.4 (in use)→PR +5.1%; Z=30 (the defensible exit-count reading)→PR +6.6% (**worse**). Where ψ is right (Z≈23.5, interpolated), PR is still ~4% high | FALSIFIED — the physically-correct choice (Z=30) is the *worst* one | `e0defc5`; `data/coefficients.md` §5. Do not tune blade count to reconcile ψ/PR — moving toward the geometrically honest value makes agreement worse, the same pattern as the Fig-18 backsweep. |
| D4 | **Exit blockage lever** — vary blockage B to close both ψ and PR simultaneously | A single B should satisfy both | **ψ needs B≈0.09; PR needs B≈0.18** — a factor of 2 apart. Blockage moves PR ≈1.36× more than ψ; the residual demands 2.9× | FALSIFIED — wrong SHAPE, not wrong magnitude | Mechanistically explained (Section F, S4 mechanism of record): blockage reaches ψ mainly through the PARASITIC channel (−0.592 of −0.867 pt) but PR only through the much smaller Euler channel (−0.275 pt) — two different physical pathways, so no single B satisfies both. Do not retry as a single-knob fix; the two knobs would need to be separable, and they are not. `13-literature-review.md` §1.2; `00-INDEX.md` §5.4. |
| D5 | **D_f envelope** — sweep every defensible (Z, K_BL) pair through the diffusion factor | Should supply most/all of the ≈6–7 kJ/kg deficit | PR spans only **0.64 percentage points** across the whole envelope (+6.18%→+6.82%) | FALSIFIED — supplies ~8% of the requirement | `data/coefficients.md` §3.1 bracket table; `13-literature-review.md` §1.5. An order of magnitude short; not worth re-sweeping without a new source for a different (Z,K_BL) family entirely. |
| D6 | **Free slip factor** — treat σ as an unconstrained fit parameter (no model at all, just "what σ does each measurand demand") | A single σ should reconcile ψ and PR since σ *is* the Euler work | **ψ demands σ=0.898; PR demands σ=0.872** — 2.5 σ-points apart, even with zero model constraint | FALSIFIED — the strongest single result in the set | `00-INDEX.md` §5, line 98; `13-literature-review.md` §1.3. Even removing the slip *model* entirely and fitting σ freely cannot reconcile ψ and PR — this rules out "we just have the wrong slip correlation," permanently, for this residual. |
| D7 | **Geometry sensitivity gate (real)** — perturb every input the solver actually reads (`r1h,r1s,r2,b2,tip_clearance,backsweep_deg,inducer_blade_angle_deg,le_blade_thickness,blockage,Z_eff,l_blade_m`), each within its published band, re-solve | If the reported sign can be flipped inside each machine's own geometric uncertainty, the "map" (Section F) is a geometry artefact, not physics | **⚠️ RE-SCORED (post-E-R3, and the gate was scoring itself against `24-the-map.md`):** HECC: **5.30%** vs RSS **1.5980 pp** → **3.31×**. Eckardt O: **4.51%** vs **0.6320 pp** → **7.13×**. CC3: **19.24%** vs **3.7953 pp** → **5.07×**. No machine's sign flips. *(The gate re-solved each machine into `base[0]` and then scored its verdict against three HARDCODED constants transcribed from the map — the very defect it exists to catch. Fixed; canonical values in `docs/paper/CURRENT-NUMBERS.md` §6.)* | ROBUST — geometry cannot explain the cross-machine map | `24-the-map.md` §2b; `6415358`. Caveat found by the same gate: geometry CAN reorder the HECC↔CC3 pair (their internal-loss and recirculation bands overlap) — "monotonic across three machines" was an overclaim and is retracted; only the qualitative splitter-free-vs-splittered split survives. |
| D8 | **E-R2a — the work channel**: swap `OhLossSet`→`OhCoppageLossSet` (Coppage 1956, k=0.02, transcribed identically in two held sources, the only published alternative needing no invented coefficient) | a1: PR moves <1% on every machine (parasitic cannot move pressure); a2: ψ/η improve; a3: one coefficient set suffices, all machines | a1 **PASS**: PR moved −0.146%/+0.000%/−0.067% (HECC/Eckardt/CC3). a2 **FAIL**: Coppage cuts recirculation so hard it *overshoots* — HECC ψ 0.8193→0.7870 (past the 0.8100 target); CC3 η 0.8781→0.9351 (past 0.8664). a3 **PASS** | a1/a3 CONFIRMED (independent, 3-machine confirmation of D2's rule-6 result); a2 REFUTED (right direction, wrong magnitude) | `6916502`; `25-prereg-r2.md` §2. Coppage is **not adopted** — it was never expected to fix PR, and it doesn't fix ψ/η either; it over-corrects. Do not adopt Coppage as a "better" loss set on the strength of a1/a3 alone. |

---

## E. The multi-machine campaign

| machine | status | predicted (pre-reg citation) | measured | verdict | why (cancelled) / DO NOT RETRY BECAUSE |
|---|---|---|---|---|---|
| **HECC** | RUN (frozen baseline) | Model PR_tt = 4.9558 (`21-prereg.md` §1) | NASA PR_tt = 4.6847 ± 0.0074 abs (±0.16%, STATED, Braunscheidel 2014) | **FALSIFIED HIGH: +5.30%, k = 33.5×** the instrument band *(post-E-R3)*. ψ: +1.27% (**k = 1.28×**, DERIVED band). η_poly: +1.10%, **inside** its ±1.1 pt band (0.86×). **ONLY PR IS FALSIFIED BEYOND ITS INSTRUMENT.** Canonical: `CURRENT-NUMBERS.md` §2 | ran; the falsification anchor for everything else |
| **Eckardt O** | RUN — the decisive machine | Hand-computed before the driver existed: σ_Wiesner=0.87718 exactly (radial blades) | TM-75232 Table 6.1 (measured, tabulated, impeller-only), 5 pts: 1.529/2.218/2.219/2.209/3.449 at 10k/14k(×3)/18k rpm | **FALSIFIED LOW at all 5 points: −0.41 % to −4.14 %** *(post-E-R11 ADOPTION; the control-era range was −1.70 % to −6.99 %)* (decisive point, 14k/5.31 kg/s: **−2.02 %**, k=1.34×). ⚠️ **3 of the 5 points now sit on the STALLED mixing branch** (D_eq 2.2115 / 2.1293) — see `CURRENT-NUMBERS.md` §4 | ran; opposite sign to HECC at the same relative Mach — the doctrine-falsifying result |
| **CC3** | RUN (impeller-only, vaneless config) | Impeller-only PR_tt matched to a digitized speedline figure | Kulkarni Fig.8, vector-digitized (±1–2%, calibrated against the independently known 4.54 kg/s design flow), near-peak: ṁ=4.563 kg/s, PR_tt=4.167, η_tt=0.8664 | **FALSIFIED HIGH: +19.24%** *(post-E-R3)*. Sign ROBUST (RSS geometric band **3.7953 pp**, ratio **5.07×**); **magnitude explicitly CONTAMINATED** — three untraceable inputs (below) | ran; sign stands, number does not — see §4 of `24-the-map.md` |
| **LSCC** | **CANCELLED** | — (`lscc_stage.py` never written) | TM-103710 Table 1's PR 1.166/1.173 and η 0.90/0.934 are labelled **"Estimated"** — 1991 design-code predictions, not measurements. Table 4's ±0.042% band attaches to a *nominal* PR of 1.13, never a printed measured value. TM-4481/TM-106421 carry **zero numbered tables**; the one absolute-flow-angle figure plots β−β_min against an unstated datum | NOT RUN | `21-prereg.md` §9.1; `23-lut-not-run.md` cross-ref. Was going to be "the decisive machine" — do not resurrect this plan unless NASA TM-105339 (Hanson 1992) or Wood/Adam/Buggele (1983) is acquired and actually prints a measured value. |
| **LUT** | **CANCELLED** | — (`lut_stage.py` never written) | ETC2023-109 Table 1's headline `π_t1-s5=2.34`, `η_p,t1-s5=0.794` are **total-to-STATIC, past a volute** (station 5, downstream of it). This codebase has no volute model. The paper's ±0.70%/±0.75% bands belong to the total-to-*total* quantities, not the reported values. The true total-to-total impeller-outlet measurement *is physically taken* (p.3) but its value is **never printed** | NOT RUN | `23-lut-not-run.md`. Six geometry inputs would also have to be invented (Lz, inducer LE angles, blade lengths, diffuser exit radius, station map, inlet conditions). Costs the "splitters at low Mach" cell — nothing else fills it. |
| **Eckardt A** | **CANCELLED / demoted** | Geometry only, Kovář et al. 2021 Table 1 (β₂b=30°) | **No measured PR, η, or map exists in any held source.** TM-75232 is Rotor-O-only; Rotor A's data live in Eckardt's 1979/1980 ASME paper (Kovář et al.'s ref. [20]), paywalled, not held | NOT RUN | `21-prereg.md` §11. The backsweep axis of the whole matrix is unmeasurable without it. |
| **SRV2** | never attempted | — | No stated uncertainty; no inlet P0/T0 in any held source; transonic inducer, no validated shock/choke path in this codebase | out of scope by design | `18-multi-machine-campaign.md` §1.2 — "would confound, not discriminate." Uncertainty is SCALED from Eckardt only, and flagged THIN. |

**The CC3 "≥86" design-requirement trap.** The numbers this project originally treated as CC3's
measured PR/ψ/η — 4.0 / 0.60 / ≥86% — trace to **Medic et al. (2017), NASA/CR-2014-218114/REV1** (the
HECC design report, not a CC3-specific source), Table captioned verbatim **"TABLE 1.—DESIGN
REQUIREMENTS"** (confirmed independently by direct read of `research/notes/_medic_raw.txt` lines
1054–1060: columns are "Engine / Rig / CC3 (Existing rig)", and CC3's "Polytropic efficiency, TT, %"
cell literally reads **"≥86"**). You cannot measure "≥86%." The neighbouring cells are unambiguous
requirement ranges ("4.0 to 5.0", "0.6 to 0.75"), and CC3's stated PR of exactly 4 matches the
machine's own name ("4:1 Pressure Ratio Centrifugal Compressor") — its design intent, not a measured
value.

**CC3's three untraceable inputs (why the sign is robust but the magnitude is not), `24-the-map.md` §4:**
1. No measured blade lengths → skin friction, mixing, and leakage fall back to the `# UNVERIFIED`
   Gambini closure (debt D4) — two of the three terms in the internal-loss "collapse" (Section F) are
   partly an artefact of a fallback, not a measurement of the model's physics.
2. `Z_eff=30` (naive) where McKain's splitter-at-30%-chord fact implies **25.5** — solidity overstated
   17.6%.
3. The target itself is digitized from a figure (±1–2%), wider than the entire SCALED-from-HECC
   instrument band (±0.16%). Per `docs/paper/01-uncertainty.md` rule 2, a SCALED band can never buy a
   PASS — **CC3 can only FAIL or be INCONCLUSIVE, never cited as a pass.**

**Eckardt's rpm "conflict" — resolved, not a real conflict.** Kovář et al. 2021's "14,000 rpm / PR≈2.1" and
Eckardt's own dissertation's "18,000 rpm / PR 2.683" both turned out correct, describing *different
things*: 18,000 rpm/2.683 is TM-75232 Table 4.1's 1969 Daimler-Benz **design-code** output (not
measured — see Section C, R2 prereg finding); 14,000 rpm is simply the speed Eckardt's own 11-point
unsteady traverse programme illustrated most, and Kovář et al. independently converged on the same point for
an unrelated reason (loss-model calibration) — Kovář et al. never print a numeric PR value in text at all,
"PR≈2.1" is an axis read. Both speeds are now used: 14,000 rpm/5.31 kg/s is the decisive run (Table
6.1's measured Π_t,30=2.219); 18,000 rpm's **measured** counterpart (Table 6.1's 7.40 kg/s row,
Π_t,30=3.449, not the 2.683 design value) is the Mach-lever run.

---

## F. The mechanism hunt (and both refutations)

| # | mechanism proposed | who / where | predicted | measured / refuting evidence | verdict |
|---|---|---|---|---|---|
| F1 | S4's ψ-overshoot mechanism v1: "the mixing loss's larger A₂-driven Δh feeds the coupled continuity solve's Cm₂" | commit `4cb610e`'s message; original `data/coefficients.md` §3.1a; `tests/unit/test_ledger_truth.py` comment | The mixing loss's larger blocked exit area should drive the extra Cm2/ψ shift | Un-blocking *only* the mixing-A2 term while leaving velocity-triangle blockage untouched: **+0.018 pt, opposite sign**, ~2% of the effect. The −0.867 pt actually comes from blockage's effect on the velocity-triangle area itself | **REFUTED** |
| F2 | S4's ψ-overshoot mechanism v2: "internal-loss/continuity feedback in `te_residual` amplifies ΔCm₂ by ~2.5×" — proposed by the review document written to catch F1 | `20-review-fixes.md` §R2 | ΔCm2 should be ~2.5× naive `Cm2·B` | Measured **1.05×** (1.511 vs naive 1.436 m/s). With loss/continuity coupling switched off entirely: **1.02×**, Δψ=−0.271 pt — reproducing the prereg's chain with no loss feedback at all | **REFUTED** — "the claimed ~2.5× amplification does not exist" |
| F3 | The TRUE S4 mechanism: a straightforward Euler/parasitic channel split, no amplification of any kind | `data/coefficients.md` §3.1b, measured decomposition (commit `51df6c5`) | ψ = (work_euler+parasitic_total)/U₂², verified to sum to the total to 4 decimals | Euler channel: **−0.275 pt** (matches the prereg's own first-order chain exactly). PARASITIC channel: **−0.592 pt** (the entire overshoot — Oh's `sinh(3.5·α₂³)` responding to the shifted Cm2/Vt2) | **CONFIRMED** — this is the mechanism of record for S4 |
| F4 | Cross-machine pressure-error mechanism v1: "recirculation (Oh's `sinh(3.5·α₂³)`) explains all three signs" (Eckardt LOW / HECC HIGH / CC3 HIGH) | `24-the-map.md` original §2; commit `61c1017` | Deleting recirculation should move PR substantially in the direction that closes the error | Deleting the entire term (90% of parasitic work) moves PR **−0.20%** against a +5.79% error — 29× too small; ψ moves −5.29% instead. **Confirmed on 3 machines** by D8 above (Coppage swap: PR moves <0.15% on all three) | **REFUTED — "cannot move pressure," self-contradicted by evidence already quoted inside the same document as corroboration** |
| F5 | Cross-machine pressure-error mechanism v2 ("the corrected mechanism"): mixing's 1/Z collapse — Aungier's `ΔW=2πD₂Cu₂/(Z·L̃)`, "more blades ⇒ smaller ΔW ⇒ less mixing loss" (6.6× fall across Eckardt→HECC→CC3) | `24-the-map.md` §2a corrected account, immediately after F4's retraction | `MixingBoundedLossSet` (**`# UNVERIFIED — THIS PROJECT'S OWN, NOT A PUBLISHED CORRELATION`**; Z fixed at 25 for all machines, so the collapse cannot occur by construction) should move all three machines toward measurement if the mixing/Z story is right | **PR bit-identical** to the frozen set on all three machines. Direct Z sweep at HECC: mixing loss is **bit-identical (1725.359155 J/kg) from Z=25 to Z=1,000,000.** Cause: the branch `W_sep=W2 if D_eq≤2 else W2·D_eq/2` — `dW`, and therefore Z, vanish entirely below D_eq=2. Measured D_eq: **HECC 1.784, Eckardt O 1.997, CC3 1.871 — ALL THREE on the unstalled side** | **REFUTED — "the blade-count story is dead"** |
| F6 | (sub-finding of F5) Eckardt sits on a knife-edge of the D_eq=2 branch discontinuity | `24-the-map.md` line 94 | — | D_eq = 1.997 against a threshold of 2.000 — **0.15% relative distance**, smaller than Eckardt's own geometric uncertainty band | Not a mechanism itself — a methodology finding: Eckardt's largest internal-loss term is not robust to its own uncertainty, and "no previous document noticed" |
| F7 | What survives: the falsification is solid; no mechanism explaining *why* the frozen set mis-splits internal vs parasitic loss has survived its own probe | `24-the-map.md` §2a lines 100–112; `25-prereg-r2.md` §3 | — | See Section H — the required-internal-loss inversion (opposite signs) is SOLID; both proposed mechanisms are REFUTED; the pressure mechanism is UNIDENTIFIED, stated as such | UNRESOLVED, reported as unresolved rather than a fifth invented mechanism |
| F8 | **GALVAS/SHOCK**: "a missing inducer shock loss makes predicted PR *'greater than that attainable experimentally'* — our exact sign" | proposed by a Phase-D research agent | adding a shock loss should pull the high machines down | **The condition is NOT MET.** Galvas conditions the caveat on relative Mach *"appreciably in excess of unity"*; ours are **M_w1s = 0.65 / 0.84 / 0.83 — ALL SUBSONIC.** And the **Mach gate already killed it**: at matched M_w1s ≈ 0.85, Eckardt is **−4.14 %** *(post-E-R11; the control-era value was −6.99 %)* and HECC **+5.50 %** — a missing shock loss would have pushed **BOTH** high. It did not | **REFUTED — a pattern-match, not an inference.** Re-verified against the primary; rejection stands (commit `917460a`) |
| F9 | ⭐ **`f_c`, Aungier's HEAD-LOSS (COMPRESSIBILITY) CORRECTION** — Eqs. (31)–(33), **entirely ABSENT from our model**. Aungier: head losses imposed at the tip are *"strictly valid for incompressible flow, only"*, and their omission causes *"deterioration of prediction accuracy **with pressure ratio**"* — **our exact failure axis** | `40-aungier-primary-result.md` §4, from the **PRIMARY**. **Pre-registered in `41-prereg-adoption.md` BEFORE it was computed** | **C3b** PR falls on all three; **C3c** ⭐ **Eckardt must get WORSE** (it is already low, so f_c can only push it lower ⇒ **f_c CANNOT explain all three**); **C3e** the HECC gap does **NOT** close | **f_c = 1.1198 (Eckardt) / 1.2883 (HECC) / 1.2859 (CC3)** at the decisive points (>1 everywhere, markedly lowest on the low-Mach, in-range machine — exactly as the text requires). It recovers **2.13 pp** of HECC's 5.30 pp (→ **+3.17 %**, still **20×** the instrument band) and **3.00 pp** of CC3's. **Eckardt: −4.51 → −5.14 %, WORSE, as pre-registered.** ✅ **C3a CONFIRMED** — the predicted ordering **f_c(HECC) > f_c(CC3) > f_c(Eckardt)** holds exactly. *(First scored "partially refuted" off the WRONG OPERATING POINT — a spy on a multi-point solver returns the LAST point, not yours. **HECC, the single-solve machine, agreed — which is why the error survived.** Corrected in `42-` §9.)* | ⭐ **REAL, PRIMARY-SOURCED, ADOPTED — AND REFUTED AS A UNIFYING MECHANISM.** *A correction that improves two machines and degrades the third is a MISSING TERM, not a mechanism.* **The 6th mechanism. The pressure mechanism REMAINS UNIDENTIFIED — and now stands against a model given every correction its own sources publish** |

---

## G. The gates and guards

| # | gate/guard | what it does | defect found | verdict | citation |
|---|---|---|---|---|---|
| G1 | Pre-diffuser identifiability | Before the diffuser existed, ψ was the only NASA-comparable output | Along a continuous `(backsweep, Z_eff)` ridge, ψ hit 0.81 exactly while PR varied only 5.20–5.22 and η only 0.909–0.912 — **formally unidentifiable** | Model deemed untestable pre-diffuser | `07-diffusion-system-design.md` lines 1–22 |
| G2 | THE DIFFUSION-SYSTEM GATE | Adds the whole stationary flow path so PR, η **and** ψ become simultaneously checkable | On the very ridge that used to pass ψ exactly, **every point now fails stage PR** (−39.0°→5.105 MISS through −34.5°→5.155 MISS, all vs 4.6847) | **"THE GATE IS OPEN, AND THE MODEL FAILS IT."** Falsifiable — and falsified | `76c496d` |
| G3 | The coefficient freeze | Moves all 57 centrifugal coefficients into one file; a guard parses the ledger and imports the code, comparing — carries no values of its own | Enumerating every coefficient (the precondition for freezing) found **11 with zero rows in the 712-line ledger**: Carter's deviation `m=0.26` (sets the exit flow angle for both stationary cascades — "the most consequential of the eleven"), `Cf=0.005` present as **four independently-settable fields**, `f_inc=0.6` as **three independently-settable fields**, the loading-loss `0.05`, the `Df>0.6` guard, the diffuser's own copy of the choke constants (the one that actually fires — the inert impeller copy had a full ledger row, this undocumented one did not), the real-gas cp(T) table | Closed; bit-identical outputs (ψ 0.8192631815566565, PR 4.955847012745787, η 0.8681262704965542); values unchanged, only visibility | `7274989`; `data/coefficients.md` §3.5, §6b |
| G4 | The freeze guard itself — `tests/conftest.py::pytest_collection_modifyitems` | Meant to skip tests *marked* `validation` unless `-m validation` is given | Tested `"validation" in item.keywords`, which **also matches the directory name** `tests/validation/`. Every test under that directory was silently skipped regardless of marker — including `test_frozen_coefficients.py`, the freeze guard itself, on its own first run | **"A guard that does not run is not a guard."** Now keys on `item.get_closest_marker("validation") is not None` | `7274989`; confirmed directly by reading `tests/conftest.py` (current version carries the finding verbatim in its own docstring) |
| G5 | VACUOUS reconstruction/sensitivity gate (Eckardt) | Re-solves across 10 reconstructions of the unpublished internal flowpath arc between published stations | **PASS with spread = exactly 0.000 pp.** Investigated because a spread of exactly zero is itself a bug signature. Cause: the meanline solver only ever reads the endpoints (`r1h,r1s,r2,b2` — published scalars) and blade lengths (`Lm,Le` — published scalars); it **never reads the reconstructed arc**, even though passage height varies 59% mid-turn | **"THE GATE, AS AN INSTRUMENT, IS VACUOUS FOR THIS MODEL. It cannot fail."** The 9th instance of "a thing that cannot fire cannot be caught being wrong" — 2nd at the test level, after G4 | `22-eckardt-result.md` §4 |
| G6 | The REAL geometry gate — `my_scripts/geometry_sensitivity.py` | Perturbs what the solver actually reads, each within its own published uncertainty band, and re-solves | See D7 above. Also found the CC3 case is blind to its own axial-length reconstruction (24 shape/lz variants, **0.0000 pp spread**) — the vacuous-gate pattern recurring a **second time**, independently, on a second machine | ROBUST on all three machines' signs; but the reconstruction-blindness pattern is not a one-off | `24-the-map.md` §2b, §4; `c7ba9df` |
| G7 | Parasitic-deletion probe (rule-6 check) | Deletes `ImpellerRecirculationOh` and checks whether PR moves | PR moves −0.20% while ψ moves −5.29% | REFUTES the recirculation-is-the-pressure-mechanism claim | `24-the-map.md` §2a; see D2, F4 |
| G8 | Mixing 1/Z-collapse probe (`MixingBoundedLossSet` — **`# UNVERIFIED — THIS PROJECT'S OWN, NOT A PUBLISHED CORRELATION`**, direct Z sweep) | Tests whether Z drives the mixing-loss "collapse" | Bit-identical PR on all three machines; bit-identical mixing loss from Z=25 to Z=1,000,000 | REFUTES the mixing-1/Z-collapse claim; surfaces the D_eq=2 knife-edge on Eckardt | `24-the-map.md` §2a; see D8, F5, F6 |

---

## H. The surviving result

**What "required internal loss" means** (`25-prereg-r2.md` §3, E-R2b Step 1, "a measurement of the
gap, not a fit to it"): take NASA's *measured* PR, run it back through the model's own rothalpy/Euler
thermodynamics, and solve for the internal (pressure-destroying) loss that would have had to be present
to produce that measured PR from the model's own Euler work. Compare to what the frozen, untouched
coefficient set actually supplies.

| machine | required-internal-loss gap | meaning | splitters | caveat |
|---|---|---|---|---|
| **HECC** | **+6 431 J/kg** | model needs MORE internal loss (PR too HIGH) | 15+15 | — |
| **Eckardt O** | **−4 359 J/kg** | model needs LESS internal loss (PR too LOW) | none | — |
| **CC3** | **+21 690 J/kg** | model needs MORE internal loss (PR too HIGH) | 15+15 | ⚠ contaminated — sign stands, magnitude does not (see Section E) |

**Opposite signs.** Independently reproduces the long-standing "6–7 kJ/kg missing on HECC" figure at
**+6.43 kJ/kg**, without being told to. This is the same fact as `18-multi-machine-campaign.md`'s
"H_doctrine" and `22-eckardt-result.md`'s statement, verbatim: *"The same frozen loss set is too lossy
on one machine and not lossy enough on the other. No scaling of any loss coefficient can close both...
This is a proof, not a hypothesis."* At `M_w1s≈0.85`, the identical frozen model is **+5.79% on HECC**
and **−7.07% on Eckardt @18k** — a 12.9-percentage-point spread at one Mach number, which independently
kills a Mach-driven explanation.

**The exact "pressure mechanism is UNIDENTIFIED" conclusion, verbatim (`24-the-map.md` lines 100–112):**

> | | status |
> |---|---|
> | **THE GAP (E-R2b b1) — the internal loss each measurement REQUIRES** | ✅ **SOLID.** HECC +6 431 J/kg (needs more), Eckardt −4 359 J/kg (needs less), CC3 +21 690 J/kg (needs more). **Opposite signs.** |
> | recirculation is the pressure mechanism | ❌ **REFUTED** |
> | mixing's `1/Z` collapse is the pressure mechanism | ❌ **REFUTED** |
> | **THE PRESSURE MECHANISM** | ❓ **UNIDENTIFIED. Say so.** |
>
> **The falsification stands and is quantified. The explanation does not exist yet.**

This is the deliverable, not a shortfall: *"The deliverable was never 'does the model match.' It is a
map of where the model is right, where it is wrong, by how much, and in which direction"*
(`24-the-map.md` line 3). Two successive invented mechanisms were retracted inside the same document
before this table was written down as the honest end state.

---

## I. The PRIMARIES, and the ADOPTION (Phase E)

**The two papers that had blocked four open questions were acquired, opened, and scored.**

| # | experiment | pre-registered? | what the PRIMARY said | verdict |
|---|---|---|---|---|
| **E-R10** | **AUNGIER (1995) OPENED** — `40-aungier-primary-result.md`. *(Preregs `28` + `29` read IN FULL before the PDF; both superseded, neither edited.)* | **YES** — `28` (Q1–Q5), `29` (P1–P5) | **Eq. (26) prints a BARE `W_u` — NO STATION SUBSCRIPT AT ALL.** Kovář et al. (2021) Eq. (45)'s `W_u1ξ` is **an ADDITION KOVÁŘ MADE, not a transcription** — and `losses.py` was byte-faithful to it. **Q1 CONFIRMED.** The **algebra** is the **RELATIVE**-difference form, **not** meridional ⇒ **Q2 REFUTED** | ⭐ **The 3–2 secondary head-count was BACKWARDS.** Four of five got the **STATION** right; three of five got the **ALGEBRA** wrong — **in the same equation** — and **the ONE source citing the BOOK is in the wrong family.** *A head-count of secondaries is not evidence, and there was no way to tell which axis it had right.* |
| **E-R10b** | **THE RANGE** — `my_scripts/aungier_range_check.py` (imports the frozen cases; never re-types them) | — | **VERBATIM, stated TWICE:** *"stage flow coefficients from **0.009 to 0.15** and pressure ratios up to about **3.5**"*; turbochargers to 4.2 *"but with test uncertainty much greater"* | **φ does NOT discriminate — all three machines are IN** (0.1176 / 0.0558 / 0.0519). **PR does, cleanly: Eckardt 2.219 IN; HECC 4.685 OUT; CC3 4.167 OUT.** HECC exceeds even the **4.2** turbocharger bound. ⭐ **THE ONE MACHINE INSIDE THE PUBLISHED RANGE IS THE ONE CARRYING THE NEGATIVE SIGN.** ⚠️ And Aungier **discloses NO blade configuration for his validation set at all** — we may **NOT** claim "he had no splitters"; the honest, stronger claim is that **the range that would tell a user they are extrapolating was never published** |
| **E2** | **OH (1997) MINED** — `43-oh-primary-result.md` | — | Base = **4 impellers (3 Eckardt + KIMM), PR ≤ ~2.5, vaneless, no splitter mentioned, NO MACH NUMBER PRINTED ANYWHERE.** His set has **NO choke and NO entrance-diffusion loss** ⇒ **our frozen set is a HYBRID no published paper ever validated as a set.** He states **NO BOUND ON α₂ whatsoever** ⇒ our 70° guard is **OURS**, confirmed. **Rule 6 is now PRIMARY-SOURCED** (his Eq. 1 carries internal only; parasitic enters Eq. 2 alone) | ⭐⭐ **AND THE LEAKAGE PRIMARY WAS ON OUR SHELF ALL ALONG.** Oh's **Table 6** prints `Δh_lk = ṁ_cl·U_cl·**U₂**/(2ṁ)` — **exactly** the factor independently derived from Aungier Eq. (10). **TWO PRIMARIES AGREE.** Yet `losses.py` said for months: *"Aungier (2000)'s own leakage section **must be obtained** before this formula is repaired."* **IT DID NOT NEED TO BE** — it was in the paper the loss set is **NAMED AFTER**, already cited in the same file for **eight other terms**. ***A SHELF IS NOT A SEARCH.*** |
| **E-R11** | ⭐ **THE ADOPTION** — `41-prereg-adoption.md` (committed `a8c2afb`, **before any number existed**) → `42-r11-result.md`. **PI sign-off.** | **YES** — A1–A3, B1–B3, C3a–C3f | **C1** mixing station → exit tangential; **C2** leakage **× U₂**; **C3** `f_c`. **THREE PRIMARY-SOURCED CORRECTIONS, ZERO FREE PARAMETERS ADDED. TWO OF THEM MAKE THE MODEL WORSE, AND ARE ADOPTED ANYWAY** | **Eckardt −2.02 %, HECC +5.50 %, CC3 +19.09 %.** **SIGNS INTACT IN ALL SIX VARIANTS — H_doctrine SURVIVES.** **B1 CONFIRMED:** C2 is parasitic and moved PR **0.020 pp** — **rule 6 holds; the solver does not leak parasitic work into pressure** |
| **E-R11a** | ⭐ **A3 — AND I SCORED IT WRONG** | **YES** (*"falsified if Δh_mix < 1 J/kg on any machine"*) | I first scored A3 **CONFIRMED from a PROXY** (*"η moved, so it must be firing"*) **instead of measuring the stated quantity** | ❌ **A3 REFUTED.** Measured: **Eckardt 2.15, HECC 0.54, CC3 0.00 J/kg** (from 2769 / 1735 / 1198). **THE MIXING LOSS IS ANNIHILATED, ~1000×.** Exit blockage cannot rescue it: `W_u2 ≫ Cm₂`, so trimming the *meridional* leg moves the *hypotenuse* **second-order** — then it is **squared**. ⇒ **Aungier's mixing loss, at the station his own equation implies, is a STALL TERM WEARING A MIXING TERM'S NAME. The 11th "term that cannot fire" — and this one is IN THE CANON.** *The `losses.py` docstring was right; the document I wrote to correct it was wrong* |
| **E-R11b** | ⭐⭐ **WHAT FILLS THE HOLE** | — | With mixing gone, HECC's internal budget is **67 % `ImpellerBladeLoadingCoppage`** (3402 of ~5087 J/kg) | 🛑 **THE MODEL'S LARGEST INTERNAL LOSS — TWO-THIRDS OF THE BUDGET — IS COPPAGE'S `0.05`. AND COPPAGE DISOWNS THE EXPRESSION IT COMES FROM (WADC TR 55-257, p.11):** *"In the cases of the **diffusion and blade loading loss**, and the recirculation loss, **experimental results were too meager to be of much assistance. The expressions for these losses can only be regarded as hypotheses.**"* ⚠️ **He disowns the EXPRESSIONS for TWO losses — not "his coefficients" as a class — and defends disk/skin friction as *"already well-established."* Blade loading IS one of the two he names, so the claim STANDS. The coefficient (Eq. 2.34, p.16) is *"based on AiResearch experience"*: NO data, NO figure, NO range.** *The single most load-bearing number in the internal budget is one its own author declined to call a result.* **This is no longer a remark in the correlations review — it IS the correlations review** |
| **G9** | 🛑 **THE PREREG CAUGHT A BUG IN THE PROBE** | **YES** — C3b (*"PR falls on all three; if PR RISES anywhere, we have MIS-IMPLEMENTED it"*) | The first run of the f_c probe reported **PR RISING** on all three (+1.26 / +13.30 / +27.53) **and η rising** — which by C3d reads *"H_doctrine is DEAD, that is the headline"* | **IT WAS A BUG.** `LossSet.evaluate` keys by `type(model).__name__`; a naive `FcScaled` wrapper gave **every internal loss the same class name**, so the dict **COLLAPSED EIGHT LOSSES INTO ONE**. *A loss-free-er impeller. Converged. No error. No warning.* — **the same family as upstream defect D, in our own probe.** **The test suite CANNOT see it: the probe is not the library.** ⇒ **A PRE-REGISTRATION IS A UNIT TEST FOR THE EXPERIMENT ITSELF — the only one that fires when the bug is in the probe** |
| **G10** | 🛑 **`f_c` WAS DEAD CODE ON FIRST WIRING** | — | Placed in `LossSet.evaluate` — which **`Stage.solve` BYPASSES** for the pressure solve (`_internal_losses_at` builds the internal dict directly from `self.losses.models`) | It would have changed **the reported loss breakdown and NOTHING ELSE**, leaving PR untouched — **silently.** Caught **only** by cross-checking the library against the independent probe (both must give **HECC +5.50 %**; they now do). **The 12th "term that cannot fire" — and we wrote it ourselves, in the same session we named the pattern** |

---

## What is now known to be impossible

Numbered, each with the quantitative reason it is dead. This is the section that stops the next person
wasting a month.

1. **A single coefficient set that fits HECC's design point cannot be extended to a second machine and
   keep the same sign of error.** Eckardt O misses LOW (−1.74% to −7.07%) on the exact loss-set
   lineage it was fitted to, while HECC misses HIGH (+5.79%), at the same relative Mach number. No
   scaling of any internal-loss coefficient can close both signs at once (Section H). This is not a
   tuning shortfall — it is `H_doctrine`, pre-registered as the possible headline outcome and
   confirmed.
2. **Parasitic losses (disc friction, recirculation, leakage) cannot be used to fix a pressure-ratio
   error, at any coefficient value, on any of the three run machines.** Deleting 90% of all parasitic
   work moves PR by 0.20% (HECC) and by <0.15% on Eckardt and CC3 independently (the Coppage swap).
   This is Rule 6 verified experimentally three times over, not asserted once.
3. **Aungier's mixing loss cannot be the cross-machine pressure mechanism, because its blade-count
   dependence is structurally inert on all three held machines.** `dW/(Z·L̃)` only matters on the
   stalled side of `D_eq>2`; HECC (1.784), Eckardt O (1.997), and CC3 (1.871) all sit on the unstalled
   side, where the mixing loss is bit-identical from Z=25 to Z=1,000,000. Retrying "more blades ⇒ less
   mixing loss" as an explanation requires first finding a machine on the *other* side of that branch.
4. **No slip model — including a perfectly free, unconstrained σ — can reconcile ψ and PR
   simultaneously on HECC.** ψ demands σ=0.898; PR demands σ=0.872; a 2.5-point gap with the model
   removed entirely. This rules out "wrong slip correlation" permanently for this residual.
5. **The vaned-diffuser loading loss cannot supply more than about a fifth of the HECC PR deficit,
   ever, regardless of correlation choice**, because NASA measured the diffusion system's own total
   pressure loss at 7.17% and any fix pushing past that number is by definition manufacturing a
   compensating error, not fixing physics — the ceiling is instrumented, not estimated.
6. **The Japikse two-zone jet/wake model cannot substitute for Oh's recirculation loss, at any
   coefficient value**, because mixing (any two-zone form) is an INTERNAL loss and recirculation is
   PARASITIC — different physics classes entering efficiency in different places (Rule 6). It could at
   best replace the *existing* internal mixing term, and even the most favourable, cherry-picked corner
   of its own unsourced 2-D parameter box supplies only ~0.44 of the 1.9 efficiency points needed.
7. **HECC's ~5° blade-angle discrepancy is not a convention difference.** Every alternative angle
   definition tested (`d(rθ)/dm`, `d(rθ)/dr`, angle-from-tangential) gives +25° to +28°, not the
   observed +5° gap, and any real convention shift would have moved the well-matched LE angles too —
   it did not. The discrepancy was entirely a trailing-edge-fillet extraction artefact in the *first*
   85–95% chord fit window, now closed by NASA's own Figure 18.
8. **Tip clearance cannot supply the missing ~1.5–1.7 efficiency points on HECC**, because HECC's
   measured schedule is nearly flat (ratio 1.00:1.25:1.20 across LE/knee/TE, not CC3's ~4×), and even a
   physically-impossible 8× clearance (2.4 mm in a 15.5 mm passage, beyond Jansen's own fitted range)
   falls short.
9. **Inlet blockage alone cannot explain HECC's design-point positive incidence anomaly.** Zeroing it
   requires **24.1 %** inlet blockage. ⚠️ **The comparator once printed here — *"real inducers run
   2–8 %"* — was UNCITED FOLKLORE and is STRUCK.** It was found *while searching for a source for it*.
   **The anomaly stands on its own: 24.1 % is required, and we have no sourced figure to compare it
   against. That is the honest statement, and it is weaker than the one it replaces.**
10. **CC3 can never be cited as a validation PASS**, structurally, regardless of any future model
    improvement — its uncertainty band is SCALED from HECC, and a SCALED band can only be used to judge
    whether a miss is significant, never to claim a pass (`docs/paper/01-uncertainty.md` rule 2).
11. **LSCC and LUT cannot be added to this validation matrix without new data acquisition** — the
    numbers this project needs from them (a genuinely measured PR for LSCC; a total-to-total,
    pre-volute measurement for LUT) are physically taken in both source rigs but never printed in any
    held document.

---

## The methodology findings — the transferable part

### 1. "A term that cannot fire cannot be caught being wrong." True count: **8**, confirmed.

`docs/paper/00-INDEX.md` §6.1 lists **seven**, verbatim: *"identically-zero incidence; a
dimensionally-wrong choke loss (missing its square); Z_eff from the shaft centerline; Z_eff blocking
the inlet where the splitters do not exist; W_th := W₁ξ; 40 vanes at a 20-vane station; a blade length
taken from the leading-edge angle."* Commit `7374834` (after R1 landed) explicitly calls R1's leakage
defect *"the EIGHTH instance."* Recounting from the primary sources, listing each:

1. `ImpellerIncidenceConrad` — identically 0.0 forever, no blade-metal-angle field (`beta_opt≡beta_1xi`
   ⇒ `W*≡0`) — `654a06a`.
2. `ImpellerChokeAungier` — dimensionally wrong (missing its square, m/s not J/kg) but invisible because
   `A_th:=A1` made it structurally zero (x<0 always) — `5bb6c8f`.
3. `Impeller.Z_eff` — the radial-extent proxy measured the blade from the shaft centerline (r=0, where
   no blade exists) — `a1983b7`.
4. `Z_eff` (splitter-aware, 25.4) used to block the INLET, a station where the splitters do not
   physically exist yet — `194dc2f`.
5. `ImpellerEntranceDiffusionAungier` — `W_th:=W1ξ` made it identically zero forever — `e4815cc`.
6. Vaned-diffuser cascade — 40 vanes credited at an LE station where only 20 physically exist —
   `978595f`.
7. `l_blade_m` taken from the leading-edge-angle projection instead of the measured 3-D camber arc —
   `29ff008`.
8. `ImpellerLeakageAungier` — dimensionally broken (m/s not J/kg), invisible because numerically tiny
   (1.9 J/kg against disc friction's 1260) — R1, `e7404d4`.

**The true count is 8, matching the project's own final tally — and this itself surfaces a live
finding**: `docs/paper/00-INDEX.md` §6.1 was last edited (`ae531b4`/`fd84535`/`27d2b8c`) *before*
`7374834`/R1 landed, and still reads "Seven" today. The index that exists specifically to avoid drift
(*"this file references, it does not copy"*) has itself drifted by one entry.

### 2. "A TEST that cannot fire cannot catch anything either." At least **3** distinct instances.

1. `tests/conftest.py::pytest_collection_modifyitems` skipped on `"validation" in item.keywords`, which
   also matches the *directory name* `tests/validation/` — every test there, including the brand-new
   freeze guard, was silently skipped and reported green on its first run (G4, `7274989`; independently
   confirmed by direct read of the current `tests/conftest.py`, whose own docstring records the finding).
2. The original Eckardt reconstruction/sensitivity gate passed with a spread of exactly 0.000
   percentage points across 10 reconstructed flowpath shapes — because the meanline solver never reads
   the reconstructed arc at all, only published endpoint scalars. A gate that cannot fail is not
   evidence the reconstruction was adequate (G5, `22-eckardt-result.md` §4).
3. The same vacuous-gate pattern recurred **independently on CC3** — 24 shape/`lz_refers_to` variants,
   0.0000 pp spread, because CC3 has no published axial length at all and the model is blind to the
   entire reconstruction (G6, `c7ba9df`).

### 3. "Sourcing an input honestly moved the model AWAY from the measurement." True count: **6**, confirmed.

`docs/paper/00-INDEX.md` §6.2 lists **four**: Fig-18 backsweep, slip's Z, the camberline length,
Galvas's K_BL. Two more were added after that document was last touched, each explicitly self-labelled
by its own commit message:

1. Fig-18 backsweep — moving from the unsourced −37.5° (or the corrupted-extraction −32.95°) to NASA's
   own measured −36.0° made ψ/PR worse, not better (`194dc2f`, `6fa6185`).
2. Slip's Z — moving from `Z_eff=25.4` to the geometrically defensible exit count `Z=30` makes ψ, PR,
   *and* choke all worse (`e0defc5`).
3. The camberline length (S1) — the 12.5×-error fix raises PR from +5.07% to +6.58% (`e960979`,
   `29ff008`).
4. Galvas's K_BL (S2) — the sourced 0.6-for-splitters value raises PR from +5.07%-equivalent bracket
   position to +6.82% (`34b828f`).
5. R9 — `Z_eff`→`Z_exit` for Jansen clearance + Aungier mixing at the impeller exit: *"the FIFTH time
   honest sourcing has moved this model further from the measurement rather than closer"* (`e10b665`).
6. R10 — the diffuser's friction `d_h` convention: *"This is the SIXTH time honest sourcing has moved
   this model further from NASA, not closer"* (`7c826b4`).

**Confirmed: SIX**, matching both the docs' own running tally and the task brief's count.

### 4. "Verify against the source, not against our own summary — and the summary was ours." True count: **5 machines**, confirmed.

1. **LSCC** — TM-103710 Table 1's PR values are labelled **"Estimated"** (design predictions), not
   printed as measured (`21-prereg.md` §9.1).
2. **Eckardt, Table 4.1** — the "18,000 rpm / PR_t 2.683" figure is captioned *"DESIGN DATA ... 
   ACCORDING TO [4.1]"*, a 1969 Daimler-Benz design-code output — Table 6.1's caption, by contrast, says
   *"...MEASURED"* (`21-prereg.md` §11, commit `16c6940`).
3. **LUT** — the headline PR/η figures are total-to-**static**, defined past a volute this codebase
   does not model, not the total-to-total impeller-only quantity the validation matrix originally
   claimed (`23-lut-not-run.md`).
4. **CC3** — the "measured PR 4.0 / ψ 0.60 / η≥86%" numbers sit in a table captioned **"TABLE 1.—DESIGN
   REQUIREMENTS"**, and the efficiency cell literally reads **"≥86"** — confirmed by direct read of
   `research/notes/_medic_raw.txt` lines 1054–1060 (`61c1017`).
5. **Eckardt A** — no measured performance data exists in any document this project holds; the backsweep
   axis it was meant to anchor is simply unmeasurable (`21-prereg.md` §11).

Each was caught **only by opening the source and reading the caption** — never by a test, a review, or
a plan.

### 5. "An explanation is part of the provenance system." True count: **4 refuted mechanisms, or 5 if the pre-registration mislabeling is counted as the same failure class.**

Strictly, physical/causal *mechanisms* proposed and later refuted by the project's own probes:

1. S4 mechanism v1 — the mixing-A₂/continuity-solve claim (commit `4cb610e`'s message) — REFUTED
   (F1/R2).
2. S4 mechanism v2 — the ~2.5× `te_residual` amplification claim (`20-review-fixes.md` §R2, the review
   document written specifically to catch #1) — REFUTED (F2/R2).
3. Cross-machine mechanism v1 — recirculation "explains all three signs" (`24-the-map.md` original §2)
   — REFUTED (F4, commit `6415358`, self-titled "RETRACT the mechanism").
4. Cross-machine mechanism v2 — mixing's 1/Z collapse, the very "corrected" account written to replace
   #3 — REFUTED (F5, commit `6916502`, "SECOND RETRACTION").

Commit `6415358` itself explicitly groups a **fifth**, adjacent instance into the same running count —
the pre-registration's own mislabeling of Eckardt's Table 4.1 design-code number as "measured"
(`21-prereg.md` §9.2, corrected in §11) — calling it *"the pre-registration was wrong in the way it was
written to prevent."* That fifth instance is a design-vs-measured factual conflation, not a causal
mechanism, and is reported separately in Section C; whether it is counted inside this tally is itself a
choice the project's own commit messages make inconsistently — **both readings (4 pure mechanisms, or 5
including the prereg mislabeling) are reported here, and the disagreement is the project's own, not
invented for this register.**

### 6. "A regression guard that duplicates the configuration it guards cannot fail for the reason it exists."

One concrete instance found: `tests/unit/test_ledger_truth.py` originally copied `hecc_stage.py`'s
`IMPELLER` dict verbatim ("kept byte-identical... a promise the code cannot keep") rather than importing
it. It drifted within the same session — `l_blade_m` moved from 0.292394 to 0.237875 in the driver, and
the test went on passing at `rel=1e-12` while guarding a machine that no longer existed (`29ff008`).
The lesson was generalized directly into the coefficient-freeze design: `test_frozen_coefficients.py`
*imports* the code and *parses* the ledger separately, carrying no configuration of its own
(`data/coefficients.md` §10; `7274989`).

---

## Register summary

- **Section A** (upstream defects): 9 rows.
- **Section B** (implementation slices): 10 rows (S0–S8, plus the unlabeled post-S8 experiment).
- **Section C** (review fixes): 13 rows (R1–R13).
- **Section D** (falsifications): 8 rows.
- **Section E** (multi-machine campaign): 7 rows.
- **Section F** (mechanism hunt): **9 rows** (+F8 GALVAS/shock **REFUTED**, +F9 **`f_c`** — real, adopted, and **refuted as a unifying mechanism**).
- **Section G** (gates and guards): **10 rows** (+G9 *the prereg caught a bug in the PROBE*, +G10 *`f_c` was DEAD CODE on first wiring*).
- **Section H** (surviving result): 1 consolidated result (3-machine table).
- **Section I** (the PRIMARIES and the ADOPTION, Phase E): **7 rows** — E-R10, E-R10b, E2, E-R11, E-R11a, E-R11b, and the two guards above.

**Total experiments/probes/fixes registered: 72.**

> ### THE SCOREBOARD, AFTER THE PRIMARIES
> **SIX mechanisms proposed. SIX refuted.** *(F1, F2, F4, F5, F8 GALVAS, F9 `f_c`.)* **The pressure
> mechanism is STILL UNIDENTIFIED — and it now stands against a model that has been given EVERY
> correction its own sources publish.**
>
> **TWELVE "terms that cannot fire."** The 11th is **in the published canon** (Aungier's mixing
> loss, at his own station). The 12th **we wrote ourselves** — in the same session we named the
> pattern.
>
> **NINE times honest sourcing moved the model AWAY from the measurement.**
