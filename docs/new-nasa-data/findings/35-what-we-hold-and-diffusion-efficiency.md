# 35 — What we already hold, and the diffusion-efficiency anchor

**Why this note exists.** We were about to email NASA for "more diffuser data" when the maintainer
stopped to say: *we already have the entire archive, and everything in `docs/new-nasa-data` is
derived from it.* That is correct, and it is load-bearing enough to write down — because the answer
to two of the email's questions ("is the high-flow rolloff understood?" and "what is the station-7
probe?") is **already in our tree**, in the archive `Publications/`. **Before asking the data owner
for anything, read `research/NASA-HECC-Data-Archive/Publications/` first.**

---

## 1. Provenance: what we hold, in full

`research/NASA-HECC-Data-Archive/` is the complete NASA HECC archive (the download that later went
403; see `docs/DO-NOT-FIT.md`). **All of `docs/new-nasa-data` and `data/hecc` derive from it.** It
contains, for BOTH the vaned and vaneless configurations:

- **`Data/`** — the reduced CSV (`HECCvanedData_12MilExitClearance.csv`) + `*_metaData.csv` channel
  dictionary, and Stage Inlet Surveys.
- **`Coordinates/`** — as-manufactured (hot/cold, with/without fillets) and design-intent stage
  coordinates.
- **`Models/`** — clean `.stp` CAD of the as-manufactured impeller and stage.
- **`Inspection Reports/`** — `HECC Vaned Diffuser Inspection Report NAS120906.pdf`,
  `HECCimpeller_..._BLADE_INSPECTION.pdf` (as-built geometry, deviations from intent).
- **`Publications/`** — six papers (see §2). These are primary and in-hand.

Rule of thumb for future sessions: a question about HECC geometry, instrumentation, reduction, or
already-published diagnosis is answerable from this folder, not from an email. Email NASA only for
what is provably **not** here (see §4).

---

## 2. What the Publications already answer

| Paper (in `Publications/`) | What it settles for us |
|---|---|
| **Braunscheidel 2015, NASA/TM-2015-218455** — *Aerodynamic Performance of a Compact, High Work-Factor…* | **THE diffusion-system study, on this rig.** §5.4.3 Fig. 18/19 split loss & recovery into {diffuser}, {90° bend + EGV}, {overall} using **our exact definitions** `ω=(p0,in−p0,ex)/(p0,in−pin)`, `cp=(pex−pin)/(p0,in−pin)`. Result: **diffuser loss ω rises steeply toward CHOKE**, reduced toward stall (min just below design ṁc,ex=3 lbm/s); **bend+EGV ω ≈ constant through choke**. Subcomponent loss minima occur at *different* flows — named as a reason the stage misses design-intent. Impeller-alone vs stage efficiency gap: **4.5–10 points** = the diffusion-system loss. Suction-side loading (Fig. 17) shows possible separation. |
| **Medic et al. 2017** — CFD design study | **Station-7 instrument geometry** (Fig. 68): **12 circumferential exit rakes, 3 total-pressure probes + 2 total-temperature probes each** — i.e. the `P7011…P7123` array is *stationary total-pressure rakes*, aligned, no yaw head in the tabulated data. |
| **Harrison 2023 (facility), Harrison 2024 Part 3, Robles Vega 2024 Parts 1–2** | Reduction procedure (P07 = area-average of rake elements, 20% weight coeff.); COBRA DAQ; **3-hole cobra probes are traversable at Station 3 / impeller-exit and null to ±2°, and their total agreed with the rakes** — so the rakes are trustworthy where cross-checked (impeller exit), NOT independently checked at station 7. Robles Vega compares CFD to measured speedlines at stations 3 & 7 (CFD **overpredicts** impeller TPR on the high-flow side). |

**Bottom line on "did they solve it?":** NASA **measured and located** the high-flow rolloff —
Braunscheidel Fig. 18 shows it is the **diffuser near choke**, not the bend+EGV. They did not publish
a *model fix*; they attribute the stage shortfall to mismatched subcomponent loss minima. This is
consistent with our own conclusion that the lever is **choke position** (findings/33, blockage-vs-TPR
study), and it is an independent, measured confirmation using the same ω/Cp we derived.

> **Note on O1.** finding 27 (V4) split {diffuser+bend} from {EGV} with `P06` and put the general
> residual in the EGV. Braunscheidel splits {diffuser} from {bend+EGV} and puts the **high-flow**
> rise in the diffuser. These are not in conflict — different partition, different flow regime — but
> the diffuser's near-choke loss climb is the piece that matters for the TPR70 rolloff.

---

## 3. Station-7 measurement: verified faithful (W3c side-study)

Prompted by the hypothesis "maybe station 7 reads static / the probe is badly installed":

- **P07 is TOTAL** — `metaData`: *"Stage exit total pressure … simple area average"* of the 27
  present rake taps (all typed `PT`). Unrecovered dynamic head lives *inside* it. The static-tap
  mechanism is refuted.
- **Averaging is not the story** — `P07` (simple avg) vs `P07WR` (Lou et al. 2021 circumferential
  reconstruction) differ **0.019%→0.077%** across the 70% line; the rolloff is ~22%.
- **Distortion does grow at high flow** — raw rake tap-to-tap CoV **1.14%→2.57%**, coldest tap
  2.0%→4.7% below mean — real field degradation, but an order of magnitude short of the rolloff.
- **The one live measurement risk** is **probe misalignment under residual swirl**: a fixed/axial
  total rake yawed past its acceptance cone under-reads toward static (bare pitot insensitive only to
  ~±10–15°; **Chue 1975**, *Prog. Aero. Sci.* 16:147; Bryer & Pankhurst 1971). At off-design the
  survey-plane angle swings away from axial, biasing measured PR/η **low, worst near choke** — which
  is where TPR70 droops. The archive CSV has **no station-7 yaw or static channel**, so this cannot
  be tested from what we hold. **Braunscheidel confirms angularity-probe data was taken at rating
  planes** — so it exists; it is simply not in the tabulated release. That is the one genuine ask for
  NASA (see §4).

---

## 4. What is genuinely NOT in our tree (→ the only real email asks)

1. **Station-7 angularity/yaw data at the stage-exit rating plane** (Braunscheidel says it was
   acquired; the tabulated CSV omits it). This is the datum that would separate {real diffuser loss}
   from {swirl-induced rake under-reading}.
2. **Any station-7 static**, to reconstruct total from static+angle independently of the rakes.
3. **Raw pre-average survey files / additional vaned campaigns** beyond UFLAG 0/1.

Everything else in the drafted email is answerable from `Publications/` and should be cut before
sending. Draft lives at `scratchpad/email_harrison_hecc.md` — **re-addressed to Tammy
Nguyen-Huynh** (`tam.t.nguyen-huynh@nasa.gov`), the new POC; Trey Harrison has left NASA.

---

## 5. External data & the diffusion-efficiency framing (for the v3 diffuser study)

The next v3 topic is **diffusion efficiency**. Definitions (settled, sourced):
`Cp=(p₂−p₁)/(p₀₁−p₁)`; `Cp,ideal=1−1/AR²`; **`η_D=Cp/Cp,ideal`** (Dixon & Hall);
`Cp=Cp,ideal−ζ` with `ζ=Δp₀/q₁` — *every point of recovery lost below ideal is exactly the
total-pressure loss coefficient*. Japikse two-zone jet-wake: the **jet** does the static recovery,
the **mixing** does the total-pressure loss.

External datasets worth acquiring (open unless noted), from the 2026-07-23 literature sweep:

| Source | Gives | Access |
|---|---|---|
| **Deniz, Greitzer & Cumpsty 2000 (MIT GTL)** | **Cp collapses onto f(inlet flow angle), independent of Mach/blockage** — the flow-angle framing, proven experimentally | Open MIT dspace thesis (journal paywalled) |
| **NASA LSCC** (Hathaway/Wood) | Dense LDV **angle + static + total** in a vaneless diffuser (low-speed, no choke) | Open, NTRS |
| **LMFA/ECL transonic stage** (Bulot–Trébinjac 2009) | LDA **flow-angle** through a vaned diffuser + statics + full transonic speedline | Open, Int. J. Rotating Machinery |
| **Runstadler & Dean 1969 / Creare Data Book TN-186** | Throat blockage vs inlet Mach (backs rule 5: no "critical Mach") | Out of print; curves reproduced digitizably |
| **Rodgers 82-GT-10** | Channel-diffuser Cp vs inlet angle/Mach | Paywalled; Semantic Scholar lead |

**No external dataset pairs a high-flow total-PR rolloff with SIMULTANEOUS exit angle** — the exact
measurement HECC lacks and NASA may hold. The v3 study should anchor on **Braunscheidel's measured
ω/Cp** (same definitions, this machine) and use **Deniz** for the `Cp=f(angle)` law.

*(Sources for §5 literature: Chue 1975; Bryer & Pankhurst 1971; Dixon & Hall; Japikse 1996; and the
open records linked in the 2026-07-23 search — recorded here, not re-fetched.)*

---

## 6. The choke-mechanism reconciliation (Phase-1 archive re-read, 4 agents)

The four subagents that re-read the whole archive (2026-07-23) converge on one picture of the
high-flow TPR70 rolloff:

- **Vaneless build: choke is INDUCER-set, and the rig never actually chokes.** Robles Vega Parts 1-2
  / Harrison Part 3: *"the maximum mass flow rate in the experiment was limited by the throttle rather
  than inducer choke … able to approach the choke mass flow rate … but not reach it."* → the
  highest-flow archived points may be **throttle-limited, not aerodynamically choked** (rule 7b): a
  model "choke" may have no measured choke to validate against.
- **Vaned build: the diffuser throat is the true limiter, and it matches the measurement.** Geometry
  audit (Agent D): the as-built diffuser throat (0.005983 m², faithful to <0.2%) passes **5.18 kg/s vs
  NASA's measured choke 5.24 kg/s (~1%)**. Braunscheidel §7/Fig 22: in isolation the diffuser runs its
  supplied flow *"excellently"*; the impeller over-delivers corrected flow, which *"makes the diffuser
  appear undersized (insufficient flow area)."* Measured exit swirl **34.3° vs 14-15° intent** (Table
  5) = under-turning/under-diffusion. No conflict with the vaneless result — the vaned build adds a
  throat the vaneless rig never had.
- **The model underpredicts the droop, and the needed effective-throat reduction is SMALL.**
  `hecc_choke_anatomy.py` (2026-07-23): measured TPR70 droop −16…−25% per line; **model droop
  −2…−4%**. The Aungier choke-onset loss fires (600-1500 J/kg) but is only 1.5-6.7% of the diffuser
  loss. At the top 100% row the rig chokes at **92.5% of the geometric throat's 1-D capacity** — a
  ~7-8% effective reduction — and because the onset is a **7th-power** law, that small reduction could
  detonate the loss. → the live hypothesis is a **published throat blockage** advancing choke, tested
  in `plans/30` (W3d bake-off, D0 vs D-GAL).
- **The diffuser is the loss driver; the EGV behaves.** Braunscheidel Fig 18: diffuser loss ω rises
  toward choke, bend+EGV ~flat; Medic p.105: diffuser P0-loss min ≈0.4 (no clean bucket), EGV min
  ≈0.045 (clean bucket). The rolloff is an **impeller/diffuser corrected-flow (incidence) mismatch**
  (Braunscheidel §7) — an incidence problem, and the design uses Carter-type incidence, **not slip**
  (rule 8 holds). No jet-wake by design (uniform-inlet intent, Medic §3.3-3.4).
