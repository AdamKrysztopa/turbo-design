# P1 Task A — THE CEILING QUESTION: work vs loss partition of NASA's genuine ΔTPR ≈ 0.109

Status: IN PROGRESS. Read-only investigation. Started 2026-07-17.

## Sources held
- `data/NASA-HECC-Data-Archive/Publications/Robles Vega et al. - 2024 - NASA HECC Geometry and Performance Review Part 1.pdf`
- `... Part 2.pdf`
- `Harrison et al. - 2024 - NASA HECC Geometry and Performance Review Part 3.pdf`

## Log
- [x] Part 2 §3.2 (p.4) — TPR and η deltas given; **TTR delta NOT given numerically**
- [x] Part 2 §5 (p.8) — metric is **TPR ONLY**, by explicit definition
- [x] Part 2 §5.5 (p.11) + p.12 — mechanism statements found
- [ ] Algebraic work/loss split — needs absolute TPR_DI, η_DI at 11 lbm/s

## FINDING 1 — Part 2 §3.2 p.4, VERBATIM
> "It can be immediately observed that the Design-Intent simulations are substantially greater
> in stage TPR, stage TTR, and stage efficiency relative to the As-Manufactured results. At the
> design point (11lbm/sec) the Design-Intent stage pressure ratio and stage efficiency are
> approximately **0.1 and 1% higher** than the As-Manufactured, respectively."

⇒ ΔTPR ≈ 0.1 ✅ verified. Δη ≈ 1 % ✅ verified. **ΔTTR: NO NUMBER. Only "substantially greater".**
Available only from Fig 3.B (digitisation) or by algebra from Eq. (2).

## FINDING 2 — Part 2 Eq. (2), p.4 (the paper's OWN η definition — use this, do not assume one)
```
η = (TPR^((γ−1)/γ) − 1) / (TTR − 1)
```
This is a **cold-air-standard** total-to-total isentropic efficiency with a **constant γ**.
Note tension: §3.1.2 p.3 says the CFD used "a variable ratio of specific heats", but the
post-processing Eq. (2) is constant-γ. γ value is **NOT stated in the paper.** → assumption, must
be sensitivity-tested.

## FINDING 3 — Part 2 §5 p.8, VERBATIM: the per-component metric is PRESSURE ONLY
> "This metric takes the ratio of the difference of the **total pressure rise** of the stage between
> the Design-Intent geometry and the isolated geometry difference to the difference of the **total
> pressure rise** of the Design-Intent geometry and the As-Manufactured geometry at a flow rate of
> 11 lbm/s."

⇒ **Deliverable 2 answer: per-component TTR / efficiency is NOT PUBLISHED.** All of
0.0245 / 0.0614 / 0.033 / 0.0196 and Figs 15/17/19/21/23/24 are ΔTPR. The splitter's work share
is **not published as a number.**

## FINDING 4 — Part 2 §5.5 p.11, VERBATIM — the ONE per-component work/loss statement
> "The reduction of the trailing edge radius **reduces the total amount of work done by the machine**
> and the pressure rise across the impeller, **but it does not impact the efficiency of the HECC**."

⇒ The TE-radius component (0.0245) is qualitatively declared **PURE WORK, ZERO LOSS**.
⚠️ And per 05 §2.3 the TE component is the **THERMAL ARTEFACT** — i.e. the one component NASA
explicitly calls pure-work is the one we already exclude. Suggestive, not conclusive.

No equivalent statement is made for the splitter, main blade, or fillets.

## FINDING 5 — Part 1 Table 3, p.6 — THE KEY THAT UNLOCKS THE PARTITION (PUBLISHED, not digitised)
"1-D PERFORMANCE PARAMETER AT THE DESIGN POINT FOR BOTH EXPERIMENTAL DATA AND AS-MANUFACTURED
SIMULATIONS"

| Parameter | Experiment | CFD | Percent Error, % |
|---|---|---|---|
| Inlet Corrected Flow Rate, lbm/sec | 11.05 | 10.99 | −0.55 |
| Impeller Exit TPR | 5.091 | 5.115 | 0.46 |
| Stage TPR | 4.544 | 4.631 | 1.90 |
| Stage TTR | 1.637 | 1.648 | 0.69 |
| Stage Efficiency, % | 83.81 | 84.09 | 0.33 |

⇒ **AM absolute state at design point: TPR 4.631, TTR 1.648, η 84.09 %.** With §3.2's deltas this
makes the DI state — and hence ΔTTR — **computable, no digitisation required.**

## FINDING 6 — γ is PINNED by NASA's own numbers (not assumed)
Eq. (2) inverted on Table 3's **CFD** column → γ = **1.3962**; on the **Experiment** column →
γ = **1.3939**. Spread 0.0023. Eq. (2) reproduces NASA's published triple to 4 s.f., so the
efficiency definition and the constant-γ assumption are **validated against their own data**,
not guessed. Partition is insensitive to γ over 1.38–1.40 (ΔTTR moves <4 %).

## FINDING 7 — ΔTPR is OVER-DETERMINED at 0.1336, NOT "approximately 0.1"
Three independent component/share pairs in Part 2 §5, each 3–4 s.f.:

| component | ΔTPR | share | implied total |
|---|---|---|---|
| TE radius (§5.2 p.10 / Fig 17) | 0.0245 | 18.34 % | **0.13359** |
| Splitter (§5.3 p.10 / Fig 19) | 0.0614 | 45.96 % | **0.13359** |
| Main blade (§5.4 p.11 / Fig 21) | 0.0330 | 24.70 % | **0.13360** |
| Fillets (§5.1 p.9 / Fig 15) | 0.0196 | 7.96 % | 0.24623 ⚠️ **INCONSISTENT** |

⇒ **ΔTPR_total = 0.1336**, three-way consistent to 4 s.f. §3.2's "approximately 0.1" is a
1-significant-figure statement of this. **Using 0.1 rather than 0.1336 changes the partition
materially** — this is the single most important input correction in the task.

⚠️ **NEW DEFECT FOUND — Part 2 §5.1 p.9 is internally inconsistent.** "The total pressure ratio
decreased by only **0.0196**, and according to this procedure, approximately **8 %** of the
difference in TPR … is attributable to the presence of the fillets." Both cannot hold: 0.0196
is 14.7 % of 0.1336; 7.96 % of 0.1336 is 0.0106. **One of the two fillet numbers is wrong.**
`05-phase0-geometry-verdict.md` §3 propagates BOTH (its table lists 0.0196 *and* 8 %), so its
component column does not sum to its own stated total. Fillets are not decision-relevant here
(smallest component), but 05's table should be corrected.

## FINDING 8 — THE PARTITION (computed this session, `partition3.py`)
γ = 1.3962 (pinned, Finding 6); ΔTPR = 0.1336 (Finding 7); Δη = +0.010 (§3.2, 1 s.f.).
Exact 2-factor Shapley split of ΔTPR into the work channel (ΔTTR) and the loss channel (Δη):

**ΔTTR = +0.00710** (+0.43 % of TTR). DI does MORE work — sign agrees with §3.2's "greater in
stage TTR".
✅ **Independent cross-check:** Fig 3.B [DIGITISED, second-class] reads Design ≈ 1.650 vs
As-Manufactured ≈ 1.643 at 11 lbm/s → ΔTTR ≈ 0.007. **The digitisation and the algebra agree to
the digitisation's precision, by two fully independent routes.**

| on the TOTAL 0.1336 | ΔTPR | share |
|---|---|---|
| WORK (via ΔTTR) | 0.0641 | 48.0 % |
| LOSS (via Δη) | 0.0695 | 52.0 % |

Removing the TE-radius thermal artefact — which §5.5 declares **pure work, zero efficiency**
(Finding 4) — from the work column:

| on the GENUINE 0.1091 | ΔTPR | share |
|---|---|---|
| **WORK — structurally UNREACHABLE** | **0.0396** | **36.3 %** |
| **LOSS — reachable by a splitter-LE station** | **0.0695** | **63.7 %** |

(0.1336 − 0.0245 = **0.1091**, reproducing 05's 0.109 independently.)

⚠️ **Sensitivity — Δη is the weak link (1 s.f.).** work%-of-genuine spans **68 % → 5 %** as Δη
spans 0.5 % → 1.5 %. The Fig 3.B digitisation (ΔTTR ≈ 0.007) is what selects the Δη ≈ 1.0 % row.
**So the central 36/64 split rests on a digitisation for its precision, though not for its sign.**
⚠️ Subtracting the TE work assumes linear component additivity. **Part 2 p.12 explicitly denies
this** ("29 % of the pressurization loss is still unaccounted for" = coupling). Approximate.

## FINDING 9 — NASA'S MECHANISM (deliverable 3) — they do NOT say "slip"
Part 1 §7 p.11, VERBATIM:
> "At the design mass flowrate at 100 % corrected speed, the splitter blade incidence was notable
> positive. **Acceleration of the flow around the splitter blade leading edge caused a localized
> reduction in work input on the main blade** at the meridional chord location where the splitter
> leading edge is located. The acceleration was then observed to contribute a low momentum flow
> region that dominates the passage on the suction side of the splitter blade."

Part 1 §6 p.10, VERBATIM:
> "The static pressure and isentropic Mach numbers together indicate that **the splitter blade
> impedes the work done by the main blade and also does not achieve an equal distribution of work
> in the latter half of the chord**."

Part 2 p.12, VERBATIM:
> "Figure 22.A indicates that **the majority of the reduction in work input of the main blade near
> 30 % of the meridional distance can be attributed to differences in the main blade**, but the
> differences in the splitter cause a small reduction in the same area. … Additionally, **a loss in
> work input of the splitter blade** can be seen in the As-Manufactured splitter and the Splitter
> Differences configuration."

**NASA's stated chain: positive splitter incidence → local flow acceleration round the splitter LE
→ localized reduction in blade loading (= work input) → low-momentum region on the splitter SS.**

🛑 **The word "slip" — and "deviation" — appear NOWHERE in this chain.** The brief's candidate
mechanism (incidence → separation → changed slip → changed Vθ₂) is **NOT what the paper states**
and must not be attributed to it. What NASA describes is a **redistribution of blade loading along
the chord**, which is a quantity a meanline method does not resolve at all — it has no chordwise
dimension. In meanline terms a reduced ability of the blade to turn the flow *would* surface as
slip, but **that is our inference, not NASA's claim.**

⚠️ **Part 2 p.12 also weakens the splitter's work case**: the majority of the main-blade work
reduction is attributed to the **main blade**, not the splitter. The splitter's own work effect is
"a small reduction" on the main blade plus "a loss in work input of the splitter blade" —
**unquantified.**

---

# THE VERDICT (deliverable 4)

**The partition IS measurable, and it is measured. 05 §5.1's "do not assert before measuring" is
now discharged.** The ceiling is not "unmeasurable from these sources" — Part 1 Table 3 supplies
the absolute AM state that Part 2 §3.2's deltas needed, and the two together close the algebra.

### On the genuine ΔTPR = 0.1091
| | ΔTPR | share of genuine | reachable? |
|---|---|---|---|
| **WORK** (ΔTTR = +0.0071) | **0.0396** | **≈36 %** | 🛑 **NO — structurally out of reach** |
| **LOSS** (Δη = +1 %) | **0.0695** | **≈64 %** | ✅ in principle |

**Neither half is small. The ceiling question does not have a clean answer in either direction —
and that is the finding.** A splitter-LE station is **not** futile (05 §5.1's pessimistic reading is
too strong) and **not** sufficient (the optimistic reading is also too strong).

### But the reachable 64 % is an UPPER bound, and a loose one
The 0.0695 loss is the **whole stage's** loss delta — splitter + main blade + fillets + 29 %
coupling. A splitter-LE incidence station reaches only **the splitter's share of the loss**, and
**per-component work/loss is NOT PUBLISHED** (Finding 3 — the §5 metric is TPR only, by explicit
definition). So:

> **Hard ceiling on a splitter-LE station ≤ 0.0614** (the splitter's *entire* TPR effect, §5.3, and
> only if the splitter were pure loss — which it is not, since p.12 reports "a loss in work input of
> the splitter blade"). **≤ 1.35 % of stage PR.** The true value is lower and **cannot be measured
> from these sources.**

**⇒ Deliverable 2 verdict: the splitter's work share — "the single most decision-relevant number in
P1" — is NOT PUBLISHED.** It is not in text, not in a table, and not readable off a figure axis:
Figs 22.A/22.B are chordwise isentropic-Mach loading, not stage TTR, and NASA gives no integration.
The stage-level 36/64 partition is the closest available proxy, and it is a stage-level number being
asked to answer a component-level question.

### What survives regardless
1. **≈36 % of the genuine deficit is work**, and per 05 §5.1(iii) our method's only work channels are
   σ (refuted by R12) and β₂b (unchanged, −0.35°). **This fraction is unreachable no matter what P1
   implements.** The ceiling is real and it is roughly one third.
2. **NASA's mechanism is chordwise loading redistribution** (Finding 9), which a meanline method has
   **no dimension to represent** — not merely no correlation for. This is stronger than 05's framing
   and it is NASA's own words.
3. **Do not claim NASA attributes the work change to slip.** They do not mention slip anywhere.

### Recommended posture for P1
The splitter-LE station can address **at most ~64 %**, realistically less, of a residual that
05 §6 says must be "excluded or owned". **It cannot fully exclude it.** The honest statement remains
05 §6's: **HECC's falsification is SUSPENDED** — and it will still be suspended after P1, because
~36 % of the input effect is unreachable by construction and therefore cannot be excluded.
**That is an argument for reporting the ceiling as a result, not for implementing the station and
hoping.**
