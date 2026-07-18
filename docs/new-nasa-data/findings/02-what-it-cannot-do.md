# What this archive cannot do — and the four ways it could destroy the result

**This file exists to be cited when someone claims more than the data supports. It is written now,
while we are still ignorant, precisely so that it cannot be softened later.**

---

## 1. It does not break the confound

`docs/centrifugal/STATUS.md` states the standing requirement:

> Breaking the confound (machine class / Mach number / loading / validity range all separate
> {Eckardt} from {HECC, CC3} together) needs a **fourth machine — splitter-free-and-high-PR, or
> splittered-and-low-PR — that is not held.**

Every confounded variable is a property of **the impeller and its duty**:

| what the archive adds | what it changes | confounded variable moved |
|---|---|---|
| Vaneless configuration | the **diffuser** — what happens to the air *after* the impeller has already done all the confounded things | **none** |
| Transition-duct inlet | a **boundary condition** | **none** |
| Exit clearance sweep | clearance — **never in the confound** | **none** |
| 147-row, 7-speed map | operating point on **the same machine** | **none** |

**The impeller is bit-for-bit identical across every configuration in this archive** (users guide §7:
*"the impeller is unchanged"*). That identity is exactly what makes the differential test possible —
and exactly why it cannot de-confound anything.

### 1.1 The strongest counter-argument, pre-refuted

Someone will notice that the archive reaches **69 % Nc**, where HECC's stage TPR ≈ 2.48 — i.e.
**splittered AND low-PR AND inside Aungier's validity range**, which is literally one of the two
fourth-machine profiles STATUS.md asks for. **It is still not a de-confounding:**

1. A speedline moves PR, Mach, loading and validity-range membership **together**. It is a 1-vs-3 cut
   at best, not an independent axis.
2. It introduces **Reynolds number and off-design incidence** as *new* uncontrolled variables.
3. It exists on **one machine**. The sign split is a *between-machine* claim. **A single machine
   cannot produce a between-machine sign split**, however many points it has.

It is a **diagnostic lead**, and a good one. It is not a fourth machine. Do not let it be written up
as one.

---

## 2. The four ways this archive could destroy the paper

**The paper's spine is the sign split** (`CURRENT-NUMBERS.md` §1): Eckardt **−2.73 %**, HECC
**+2.05 %**, CC3 **+15.52 %** — *"The errors do not share a sign. There is no bias to calibrate out."*

**HECC's +2.05 % is the smallest signed error in the matrix.** It is the sign split's weakest leg.

Four archive-driven changes are available. **Each is individually defensible. Each is worth roughly
2 pp. Each pushes the same way — DOWN.**

| # | change | defensible because | pushes HECC PR |
|---|---|---|---|
| 1 | design-intent → **as-manufactured** geometry | "all the experimental data is for the as-manufactured geometry" (our own email) | **down** (fillets, blockage) |
| 2 | nominal → **as-built clearance** (F4: maybe ~9 mil, not 12) | measurement beats assumption | **down** |
| 3 | design-intent → **measured** inlet conditions | measurement beats assumption | **down** |
| 4 | add **real seal/leakage flow** (CLSDP) | it is physically there | **down** |

> ### 🛑 If HECC crosses zero, leg (a) of the paper rests solely on CC3 — the **digitised** machine
> ### whose band is **SCALED**, and which `01-uncertainty.md` rule 2 forbids from ever buying a PASS.
> ### **The sign split dies, and with it the paper's central claim.**

**The acute problem: the most physically-correct change points straight at the zero crossing.**
"I had a physical justification" is no defence when **you can predict the sign before you turn the
knob.** Every one of these four is a *good* change and a *dangerous* one, simultaneously. That is not
a contradiction — it is the definition of a side channel.

### 2.1 The commitment that makes them admissible

**All four are adopted or rejected as a BLOCK, on physics grounds, with the decision written and
committed BEFORE the block is run.** Not one at a time; not "adopt the ones that help." Rationale:
adopting them individually, checking agreement between each, is a four-step greedy fit with a
physics-shaped alibi at every step.

If the block is adopted and **HECC crosses zero, that is reported**, and the paper's claim narrows to
what survives. **A falsification that dies to better inputs was never a falsification** — it was an
input error, and finding that out is worth more than the paper. **We do not get to keep a result by
declining to check it.**

---

## 3. What cannot be reached at all

| limit | why |
|---|---|
| **Parasitic vs internal loss separation** | **no torque channel in any dictionary.** T₀ at any plane constrains **work** (Euler + slip + parasitic, lumped) — never the split. CLAUDE.md rule 6 stands unaided. |
| **Efficiency validation on the vaneless build** | stated uncertainty **5.3–6.2 %, ~10 % off-design**, plus a **1.2-point BLM/BLP spread NASA attributes to HEAT TRANSFER, not aerodynamics** (doc 37 §3). **DO NOT VALIDATE EFFICIENCY AGAINST IT.** |
| **Rescuing CC3** | its band is SCALED; it can only FAIL or be INCONCLUSIVE, never PASS. Nothing here changes that. |
| **Eckardt's coverage factor** | `CURRENT-NUMBERS.md` §1: the source never states it; if 1σ, Eckardt is inside its instrument and the sign split dies. **The archive cannot touch this.** It remains the paper's largest single vulnerability, and it is not a HECC problem. |
