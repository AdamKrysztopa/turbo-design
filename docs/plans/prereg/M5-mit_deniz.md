# PRE-REGISTRATION — M5 · the MIT/Deniz vaned-diffuser COMPONENT bake-off

> ## ✅ STATUS: **SIGNED 2026-07-23** (PI-authorised, `krysztopa@gmail.com`, this session).
> The candidate predictions in §3 (D2/D3/D4) are locked as of this signature — committed **before
> any candidate is implemented or run**. The commit that carried the blind draft (`8587bfd`)
> preceded every candidate solve; this signature authorises the bake-off to score against them.
> D0 (control) and the D-1/D-2 checks are recorded as computed/verified, **not** blind — signing
> does not launder them back.
>
> Scoring state at lock:
> - **D0 (control)** — already **COMPUTED** (M5 Step 1a, `my_scripts/mit_deniz_baseline.py`),
>   recorded as a computed result, **not** a blind prediction. It is FALSIFIED on the component
>   measurement (§3). Signing does not launder it back to blind.
> - **D-1 / D-2 defect checks** — already **VERIFIED CLEAN** (Step 1b, §4). A verification, not a
>   prediction; the frozen build is byte-identical.
> - **D2 (Aungier), D3 (Klausner), D4 (MIT-collapse)** — genuinely **BLIND**; not yet implemented,
>   not yet run. Their §3 predictions are the locked ones.
> - **D1 (Runstadler–Dean)** — **BLOCKED** (primary paywalled; secondhand only). Stays blocked.
>
> Purpose (carried from the programme): spend our ignorance while we still have it. A prediction
> written after a peek is worthless; these are written before the candidates exist.

---

## 0. What this leg is, and the one correction it makes

The residual localises to the vaned diffuser (right impeller, wrong diffuser — C4 / E-R13c). The
earlier C4 / `hecc_w3d_bakeoff.py` bake-off had to select on a **stage-level** HECC quantity
because no component-level vaned-diffuser `Cp` measurement was in the roster — which `model-bakeoff`
§2 forbids (a stage number picks the candidate that best cancels other errors). M5 Step 0 closed
that hole: **MIT/Deniz publishes measured diffuser `Cp = f(inlet flow angle)`, open, with a band.**
This leg re-does the selection the required way: choose on the **component** measurement, then test
the winner on the held-out stages.

**Classification (`model-bakeoff` §0 / BAKEOFF-PLAN §0):** the change under test is **category 2 —
selection among PUBLISHED vaned-diffuser Cp / matching models.** Zero free parameters. It is **not**
coefficient tuning (category 3, forbidden by `docs/DO-NOT-FIT.md`). **R12 refuted slip — not
relitigated here** (a slip model must never touch a stationary diffuser anyway, rule 8).

---

## 1. Prior work — do NOT re-run it

- **The stage-level residual is settled** (C4, E-R13c): the vaned−vaneless stage-PR delta is
  over-predicted; the impeller is right. This leg does not re-open that; it explains it at the
  component level. The stage delta is a **diagnostic** here (§2), never the selection metric.
- **The D0 baseline is done** (Step 1a): FALSIFIED on MIT (§3). Do not re-run it as if it were open.
- **R12 refuted slip as the cause.** Do not reintroduce a slip term anywhere in this leg.

---

## 2. The selection metric — declared IN ADVANCE (`model-bakeoff` §2, BAKEOFF-PLAN §2)

- **Metric:** component vaned-diffuser static-pressure recovery `Cp = (P_exit − P_in)/(P0_in − P_in)`,
  referenced to the **diffuser inlet** (D-2), scored against the **MIT/Deniz measured
  `Cp(momentum-averaged inlet flow angle)`** on the diffuser's OWN geometry (Table 2.2,
  `mit_deniz_geometry.md`). A *component* number, never a stage PR.
- **Band:** the digitized MIT scatter half-width (`mit_deniz_cp_alpha.csv` `Cp_band`) and the
  α_crit = 70.5 ± 0.5° (straight) / 73.5 ± 0.5° (discrete) stall band — the data's OWN
  reproducibility. **No band is chosen after seeing a candidate's scatter.**
- **Reference inlet Mach:** MIT's `Cp(α)` is Mach-collapsed; D0 is not. The scalar residual is
  scored at the **highest inlet Mach with full-α-range convergence** (data-driven; straight = 0.40,
  discrete = 0.70 for D0), with the full Mach sweep reported as the P1-collapse test.
- **Range guard:** each candidate is scored **only inside its published validity range**; outside is
  declared an error, not crossed silently (**Aungier `PR ≤ ~3.5`** in particular — declared, §3).
- **Secondary (diagnostic, NOT selection):** the HECC vaned−vaneless stage-PR delta and impeller-only
  `TPR30`. They localise; they do not choose the winner.

---

## 3. The candidates and the BLIND predictions

### D0 — incumbent (control). COMPUTED, not blind.
**Result of record (Step 1a):** FALSIFIED on the component measurement. 0/20 scored rows within
band; under-recovers (mean residual meas−model = **+0.34 Cp** straight, **+0.11 Cp** discrete); and
chokes at inlet Mach **0.5** (straight) / **0.8** (discrete) where MIT runs to **>1.0**. Two coherent
failure modes: (i) it diffuses on the **annulus** (area ratio r₄/r₃ ≈ 1.49), not the **channel**
throat→exit (AR = 2.34), so the ideal ceiling is already below the measured band; (ii) its
geometric-throat choke margin is tighter than the real diffuser's. Numbers are generated, not typed
(`outputs/mit_deniz_baseline.json`).

### D4 — MIT angle-collapse `Cp(α₂)`. BLIND.
**Prediction:** by construction D4 reproduces the MIT `Cp(α)` curve within band on MIT (it IS that
curve). **So the MIT fit proves nothing** — D4 must be judged on **TRANSFER** (§5), not on the
training curve. **What each outcome MEANS:** if a diffuser matching model keyed to inlet **angle**
(no Mach term) transfers to HECC's 7 speed lines within their bands → P1 (the collapse) is corroborated
on a real stage and D4 is the winner. If D4 needs a Mach term to fit HECC → P1 fails on transfer;
report as a failure of transfer, **do not** adopt.

### D2 — Aungier vaned-diffuser recovery. BLIND.
**Range:** Aungier publishes `PR ≤ ~3.5`; the MIT diffuser inlet Mach reaches **>1.0** and HECC/CC3
are **outside** that range — **declared now**, scored inside-range only. **Prediction:** Aungier
models channel diffusion + incidence + blockage, so it should recover **more** than D0 (closer to the
MIT band) but is expected to still under-recover near α_crit and to remain uncertain at the choke
limit. **What each outcome MEANS:** within band on MIT AND transfers under one coefficient set →
candidate for winner; within band on MIT but needs different numbers on HECC → per-machine fit,
report as failure of transfer.

### D3 — Klausner revised-Aungier. BLIND.
**Prediction:** physically-based incidence + boundary-layer blockage + a choke-mass-flow criterion →
expected to (i) **relieve D0's premature choke** (converge across more of the MIT Mach range) and
(ii) recover more than D0. Dumitrescu 2025 warns it **still over-predicts low-flow losses** — so a
low-α over-prediction is the pre-committed failure signature to watch. **What each outcome MEANS:** as
D2, plus: if D3 fixes the choke margin but still under-recovers, the split localises the deficit to
the recovery model, not the choke model.

### D1 — Runstadler–Dean / Creare `Cp**`(M_t, blockage, AR, L/W). BLOCKED.
The gridded `Cp*` surface is only reachable secondhand (Dumitrescu redraw of Japikse redraw); the
primary (Runstadler & Dolan 1973 / Creare TN-186) is paywalled. **D1 stays BLOCKED-with-reason**
until the primary is obtained — recorded, not dropped, not implemented from secondhand digits.

### Column B — PREDICTIONS tested on data, never scored on the metric (`model-bakeoff` §1a)
- **P1 (MIT collapse):** `Cp`/range depend on inlet **angle**, essentially not on Mach/blockage/
  distortion; α_crit = 70.5 ± 0.5° (straight). Discriminator: a model keyed to angle should transfer
  across HECC's 7 speed lines without a Mach term.
- **P2 (Kurz 2013):** vaneless diffusers "no particular challenge in choke"; vaned choke at high
  negative incidence. Discriminator: HECC holds **both** builds of the same impeller.
- **P3 (Dumitrescu/Klausner):** Aungier-based meanline over-predicts low-flow losses and is uncertain
  at the choke limit. Discriminator: our own low-flow / choke rows.

---

## 4. The §0 defect checks — VERIFIED CLEAN (Step 1b). Frozen build untouched.

Both were checked **before** any selection is scored (a defect fix is category 1, its own commit;
selection is category 2). Neither found a defect, so **no `turbodesign/` change was made** —
`git diff --stat turbodesign/` is empty and the frozen D0 is byte-identical.

- **D-1 (throat continuity).** `VanedDiffuser.throat_capacity` already brackets continuity on its
  **own geometric throat** via the published law `ṁ = A_th·ρ₀·a₀·[2/(γ+1)]^((γ+1)/(2(γ−1)))`
  (Dixon & Hall Eq. 7.60; Galvas 1973), and `solve()` raises `Choked` on it. This was the W3c C1
  fix; guarded by `tests/unit/test_vaned_diffuser_throat_continuity.py` (9 passing). The MIT premature
  choke is a **choke-margin / effective-throat** question (Cd = 1, geometric throat, no aerodynamic
  blockage — the D1 candidate's subject), **not** a bracketing defect. **Verdict: clean.**
- **D-2 (Cp inlet frame).** `VanedDiffuser` is purely stationary (`FlowState` carries no U/W/P0R/
  rothalpy; every `omega`/`relative` token in the class is docstring prose, verified). `Cp` is formed
  on the **diffuser-inlet** total/static at both call sites (`mit_deniz_baseline.py`,
  `diffuser_cp.py`). No impeller-frame contamination. **Verdict: clean.**

Recorded in `docs/new-nasa-data/findings/36-m5-mit-deniz-baseline.md`.

---

## 5. Leave-one-out — the spine (`model-bakeoff` §5)

- **The MIT/Deniz `Cp(α)` case becomes TRAINING data, permanently. Declared here, now.** Whatever
  candidate wins is selected on it; the case leaves the test set.
- **The winner is re-tested on data that did NOT pick it, one coefficient set, no per-machine
  retuning:** HECC vaned (7 speed lines; P1 transfer), HECC vaneless (choke-side control; P2), CC3
  (can only fail or be inconclusive — no measured band; DO-NOT-FIT §1c), Kosuge 1982 (held real-stage
  α_crit check). Acquirables (Hayami 1990, Yoshinaga 1980, Kang 2002) only after their paper is
  fetched and its gate clears.
- **If the held-out test fails, the winner is NOT promoted.** A candidate that needs different
  numbers on the next machine is a **per-machine fit** — reported as a failure of transfer, in those
  words. **A null is a result** and does **not** licence tuning D0.

---

## 6. The rules for this leg (carried; non-negotiable)

One coefficient set, all machines. Baseline before candidates (done). Select on the component
measurement. Candidates are **separate objects** in `turbodesign/centrifugal/diffusion_candidates.py`;
D0 stays byte-identical (`git diff --stat turbodesign/` shows only that file). One test per candidate
reproducing its **own** source's worked example. Never type a number (generated macros). Never fit to
close a gap. HECC falsification leg SUSPENDED. Nothing committed/pushed/outward-facing without PI
approval.
