# HECC VANELESS — ACQUIRED. The stage confound has a way out, and E-R6 just got confirmed by NASA.

**Status: SOURCES ACQUIRED AND VERIFIED. NO MODEL RUN. NOTHING ADOPTED.**
This is a **characterisation / acquisition** record, not an experiment. It owes no pre-registration —
but the experiment it enables (**E-R9**) does, and it has not been run.

---

## 1. What was acquired

| source | status | contains |
|---|---|---|
| **NASA/TM-20240003692/REV1**, *User's Guide for the NASA HECC Data Archive* (Harrison) | ✅ **ALREADY HELD** as `research/papers/harrison_2024_NASA-TM-20240003692-REV1_hecc-data-archive-guide.pdf` — **nobody had read §5.2 or §7** | **The measured vaneless design point, IN PLAIN TEXT.** §7 = *"HECC Vaneless Diffuser Data Set"* |
| **GT2023-103128 full paper** (Harrison, McNichols & Blaha) | ✅ **DOWNLOADED, FREE**, NTRS 20230003292 → `research/papers/harrison_2023_GT2023-103128_hecc-vaneless.pdf` | **STATED UNCERTAINTY** + the impeller performance map. *(We held only the slide deck, which states NO uncertainty at all.)* |
| **`NASA-HECC-Data-Archive.zip`** — the actual numeric CSVs | ❌ **HTTP 403** *(verified directly, twice)* | Reduced performance tables. **Being migrated to data.nasa.gov, "summer of 2026."** → `docs/BLOCKED.md` |

---

## 2. ⭐ THE MEASURED VANELESS DESIGN POINT — verbatim from the HELD users guide (§5.2)

> *"For the vaneless diffuser stage, the design inlet mass flow rate is considered to be the peak
> efficiency point on the 100 percent characteristic. **Peak efficiency for the vaneless diffuser stage
> was MEASURED at an inlet mass flow rate of 11 lbm/s and total pressure ratio 4.55.** The measured
> isentropic efficiency of the vaneless stage was **83.8 percent with the baseline metal inlet and 82.6
> percent with the baseline plastic inlet, which implies a notable effect from HEAT TRANSFER.**"*

**MEASURED — not design intent.** *(The users guide is explicit, and it contrasts this in the same
paragraph with the VANED stage's 10.85 lbm/s / PR 4.68 / η 82.1 %, which ARE Medic's design intent.)*

| | vaned (what we model today) | **vaneless (NEW)** |
|---|---|---|
| ṁ, 100 % Nc | 10.85 lbm/s = 4.921 kg/s | **11 lbm/s = 4.990 kg/s** |
| **stage PR_tt** | **4.6847** | **4.55** |
| η_is | 82.1 % | **83.8 % (BLM) / 82.6 % (BLP)** |
| **impeller** | \-\-\-\-\-\- **IDENTICAL** \-\-\-\-\-\- | same 15+15 blades, same 30° backsweep, same 21 789 rpm, same 0.012 in exit clearance |

> ### THE IMPELLER IS UNCHANGED. **ONLY THE DIFFUSER IS SWAPPED.**
> Users guide §7: *"Although the inlet configuration and diffuser configuration are different from the
> vaned diffuser configuration, **the impeller is unchanged.**"*

---

## 3. ✅ AND IT HAS A **STATED** UNCERTAINTY — which the slide deck does not

**GT2023-103128 full paper**, verbatim:

> *"The uncertainty in **total pressure ratio** and **mass flow rate** are less than **0.55 %** and
> **0.78 %**, respectively, at all points."*

⚠️ **But efficiency is effectively UNUSABLE:** the same paper puts efficiency uncertainty at
**5.3–6.2 %, approaching nearly 10 % off-design** — and the **BLM/BLP inlet spread is 1.2 efficiency
points**, which the users guide attributes to **HEAT TRANSFER**, not aerodynamics.

> **PR: STATED, ±0.55 %. USABLE.**
> **η: STATED, ±5–10 %, PLUS a 1.2-point heat-transfer bias. DO NOT VALIDATE EFFICIENCY AGAINST IT.**

**This is a STATED band, not a SCALED one** — so unlike CC3, **a HECC-vaneless case CAN legitimately
PASS OR FAIL** (`01-uncertainty.md` rule 2).

---

## 4. 🛑 NASA'S OWN MEASUREMENT INDEPENDENTLY CONFIRMS E-R6

**GT2023-103128, on the VANELESS configuration, verbatim:**

> *"The mass flow rate was limited by **THE THROTTLE rather than INDUCER CHOKE** during testing of the
> BLM inlet, so the throttle area was increased prior to the BLP testing by removing additional plugs
> from the throttle valve. While larger mass flow rates were achieved in the BLP configuration,
> **INDUCER CHOKE WAS APPROACHED ONLY AT 100 % CORRECTED SPEED** as evidenced by the rapid drop in
> total pressure ratio above 12[-] lbm/s."*
>
> *(The figure is split by a column break in the PDF and prints as "12-"; it is read as **12 lbm/s**.
> The number is NOT relied on below beyond "> 12".)*

**Put that beside the VANED rig** (NASA/CR-2014-218114/REV1 §11.0, p. 143): *"the measured choke flow
is approximately **11.5 lbm/s**."*

| | ṁ [lbm/s] | ṁ [kg/s] |
|---|---|---|
| **VANED rig — measured CHOKE** | **11.5** | 5.216 |
| **VANELESS rig — still running, inducer choke only *approached* above** | **> 12** | > 5.443 |
| **our model's INDUCER throat-sonic oracle** *(E-R6, independently re-derived)* | **12.93** | **5.864** |
| our model's own choke *(as shipped)* | 12.79 | 5.80 |

> ## THE SAME IMPELLER PASSES **MORE** FLOW ONCE THE VANED DIFFUSER IS REMOVED — AND NASA SAYS SO.
>
> **The vaned rig's 11.5 lbm/s limit is NOT inducer choke.** NASA states the inducer is not the limiter
> in the vaneless build until *above 12 lbm/s*, on the **identical impeller**.
>
> **E-R6 concluded exactly this from the model's side** — the impeller is never the limiter; the
> restriction is in the diffuser; and the model, whose diffuser **throat never enters continuity**,
> **behaves like a machine with no vaned diffuser at all.** ***NASA's measurement of the machine with
> no vaned diffuser now confirms it, from a source we already held.***
>
> **And it re-frames the +10.7 % choke error:** measured against the machine the model *actually
> resembles* — the **vaneless** one — the model's flow capacity is **far closer than +10.7 %.** The
> choke error is **not an impeller error. It is the missing vaned-diffuser restriction.**

**⚠️ NOT CLAIMED:** the vaneless *choke flow* is **not a published number** — NASA says only that
inducer choke was *approached* above 12 lbm/s. **A quantitative choke comparison is NOT made here and
must not be made from a plot reading.** What is claimed is the **ordering**, which NASA states in
words: **vaned-limited < vaneless-limited, same impeller.**

---

## 5. What this unlocks — and what it does NOT

### ⭐ It offers a way out of the paper's worst confound

HECC is currently a **STAGE** measurand while Eckardt and CC3 are impeller-only — the confound the
paper has to *argue around*, and whose vaned diffuser runs at **D_f = 1.14, outside every fitted
range** (an *error*, by our own rule, not an extrapolation).

**The vaneless build removes the vaned diffuser entirely.**

⚠️ **BUT IT IS NOT A DROP-IN THIRD IMPELLER-ONLY POINT.** Three honest obstacles:

1. **The rating station is a THIRD, DIFFERENT radius.** The vaneless build keeps the vaned diffuser's
   LE radius as its impeller rating plane: **r₃/r₂ = 9.108/8.497 = 1.072.** That sits **between
   Eckardt (1.017) and CC3 (1.18)** — *"same measurand"* is **still not exactly true**, and E-R8
   already measured what a station shift is worth (**3.60 pp on CC3**). **It must be handled the same
   way: quantified, not asserted.**
2. **The 4.55 is a STAGE number** (plenum → station 7, *after* the 90° bend), **not impeller-only.**
   The impeller-only vaneless PR (≈ 5.1) is currently only readable **from a PLOT**.
3. **The exact speedline is in the 403'd archive.** What is in hand: an exact design point, a stated
   PR band, and digitizable plots.

### It does NOT

- **It does not rescue CC3** (SCALED band; still can never pass).
- **It does not identify the pressure mechanism.** The model over-predicts P₀ by +5.30 % at design and
  +11.9 % at NASA's choke flow — **that is still unexplained**, and this document proposes nothing.
- **It does not license an efficiency comparison** (§3).

---

## 6. Next — E-R9, and it must be PRE-REGISTERED

**The differential test is the prize, and it is nearly free:** NASA measured **the same impeller**
behind **two different diffusers** — vaned **PR 4.68**, vaneless **PR 4.55**. **The model can be asked
to predict that difference.** A model whose impeller is right and whose diffuser is wrong will get the
*delta* wrong in a diagnosable way; one whose impeller is wrong will miss both.

⚠️ **The two "stage" exits are DIFFERENT HARDWARE** (vaned → bend → EGV → station 3; vaneless → bend →
station 7) and the two design flows differ (10.85 vs 11 lbm/s). **This is NOT a clean common-mode
cancellation and must not be sold as one.** Designing around that is E-R9's job.

**NOTHING IS ADOPTED. NOTHING IS TUNED. NO MODEL HAS BEEN RUN AGAINST ANY NUMBER IN THIS DOCUMENT.**
