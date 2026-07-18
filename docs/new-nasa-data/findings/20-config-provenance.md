# 20 — I1 · How every configuration was modelled (the provenance table)

**Phase:** P6 write-up (`IDEAS.md` I1). Runs after all four configs have results — P4
(`13-p4-er13c-result.md`) made the vaneless build a full stage, and P5
(`14-p5-decisions.md`, `17`, `18`, `19`) resolved the two open forks and bounded the inlet.
**Governs nothing — it reports.** It fixes no coefficient, runs no solve, and restates no
result figure. Every geometry constant below is a **definition** quoted with its builder source
(`file:line`); every PR/η figure is **pointed at** its generating finding, never retyped.

> **One-line purpose:** one auditable place that shows, per configuration, the exact component
> chain solved, the geometry inputs that differ, the plane each channel is rated at, and where a
> config is runnable vs limited — so E-R13c's vaned-vs-vaneless comparison is *auditable*, not
> asserted, and no config was quietly run with the wrong chain or the wrong rating plane.

---

## The archive is ONE impeller behind four downstream hardware configurations

HECC is a single impeller (15 main + 15 splitter blades, `r_te = 0.21581 m`,
`hecc_stage.py:55-138`) tested behind four downstream builds. The **impeller, the 90° bend and
the EGV are shared hardware; only the diffuser (and, for the two tduct builds, the unmodelled
S-duct inlet) differs** (`13-p4-er13c-result.md` §1; Harrison 2024 §4.2 — "station nomenclature
is consistent between the vaned and vaneless diffuser stages"). Every config is built from the
same `hecc_stage.build()` base by `dataclasses.replace`, swapping only `components` and the
per-config `b3`/clearance (`hecc_campaign.py:91-106`).

---

## The provenance table

| config (decoder key) | component chain (model) | per-config geometry (source) | rating plane(s) | runnable status + limitation |
|---|---|---|---|---|
| **vaned** (`vaned`) | `VanelessSpace(r3=9.1074″, b3=0.559″)` → `VanedDiffuser(r3=9.1074″ → r4=11.2044″, b=0.559″)` → **`RadialToAxialBend(0.037 m)`** → `ExitGuideVanes` — 4 stationary states (`hecc_stage.py:193-224`, `diffusion_system()`) | vaned **pinch** `b3=0.559″` (`hecc_stage.py:198,200`; decoder `b3_in=0.559`); vaned diffuser exit `r4=11.2044″`; bend meridional arc **0.037 m** (hub 0.0296 / shroud 0.0444; `hecc_stage.py:180,183`); clearance `vaned_eccentric`, mean 10.552 mil (decoder); design corrected flow **10.85 lbm/s** = `MDOT_DESIGN` 4.9269 kg/s (`hecc_stage.py:49`, `hecc_er13c.py:47-50`) | **TPR30** @ r₃ = 9.1074″ (r₃/r₂ = 1.072) = `stage_states[0]` (`scorecard_data.py:335-343`); **TPR70** @ station 7 = EGV exit = `stage_PR` (`scorecard_data.py:346-357`) | ✅ runnable. Committed anchor and its ~12σ residual: `13-p4-er13c-result.md` §2,§4. |
| **vaneless-BMI** (`vaneless_bmi`) | `VanelessSpace(r3=9.1074″, b3=0.480″)` → `VanelessSpace(r3=10.55″, b3=0.480″)` → **`RadialToAxialBend(0.054 m)`** → `ExitGuideVanes` — 4 stationary states (`hecc_stage.py:241-257`, `vaneless_diffusion_system()`) | vaneless `b3=0.480″` (no pinch; decoder `b3_in=0.48`, `hecc_stage.py:253-254`); continuous vaneless diffuser carried to ~10.55″ where the flowpath begins its turn (φ=88.7° at r=10.55″); bend arc **0.054 m** (hub 0.0467 / shroud 0.0618; `hecc_stage.py:180,184`); clearance `bmi_eccentric`, mean 10.821 mil (decoder); design corrected flow **11 lbm/s** = 4.9895 kg/s (Harrison §5.2; `hecc_er13c.py:38,47,51`) | **TPR30** @ r₃ = 9.1074″ = `stage_states[0]`; **TPR70** @ station 7 = EGV exit = `stage_PR`. Same planes as vaned. | ✅ runnable (P4). Differential vs vaned: `13-p4-er13c-result.md` §2 (E-R13c). |
| **vaneless-TD00** (`tduct_td00_12`, plus `_sweep`, `_clsdp0`) | **idem vaneless-BMI** — shared downstream chain, built by the same `_stage_for_config` path (`hecc_campaign.py:91-106`) | idem vaneless-BMI (`b3=0.480″`, bend 0.054 m); clearance `tduct_concentric`, mean ~12.0 mil (decoder). Inlet = `transition_duct_td00`, TDFLAG=0 baseline plastic/BLP inlet — **model-unused field** (`hecc_campaign.py:98-102`; decoder) | idem (TPR30 @ r₃; TPR70 @ st.7) | ✅ runnable (P4). **LIMITATION: S-duct INLET not modelled** — the meanline ingests no inlet term; absolute levels carry an inlet-not-modelled caveat (`14-p5-decisions.md` §D2; `13` §3-§5). Clearance-slope leg = `17-er13d-result.md`; seal-ΔP probe = `18-seal-dp-study.md`. |
| **vaneless-TD01** (`tduct_td01`) | **idem** — same shared downstream chain | idem TD00. Only physical difference is the inlet: `transition_duct_td01`, TDFLAG=1 **modified hub** — again a model-unused field. Archive schemas for TD00 vs TD01 are **byte-identical** (`14-p5-decisions.md` §D2; `19-td-inlet-study.md`) | idem | ✅ runnable (P4). **Same inlet-not-modelled LIMITATION.** Measured bound on the unmodelled inlet: `19-td-inlet-study.md` (stage PR within ~±1%, stage η ~0.3-0.5% lower for TD01; model attributes exactly 0 to the inlet). |

*(The `tduct_td00_*` key family — `tduct_td00_12`, `tduct_td00_sweep` (12/18/24/30 mil), and
`tduct_td00_clsdp0` (seal-off pair) — are three archive files of the **one** TD00 hardware
configuration, not three configs. They share the chain and geometry above and differ only in
which operating points / clearances / seal-ΔP were walked.)*

---

## Rating planes — the same two, every config

- **TPR30** = P₀ at the exit of the **first** diffusion component (always a `VanelessSpace`,
  present for every config), over impeller-LE P₀ — `stage_states[0]` (`scorecard_data.py:335-343`).
  Its plane is **r₃ = 9.1074″**, radius ratio **r₃/r₂ = 1.072** (r₂ = `r_te` 8.4965″;
  9.1074/8.4965 = 1.0719). On the vaneless builds this is the **vaned-diffuser-LE radius the
  vaneless build reuses** — which is why the vaneless chain is split into **two** `VanelessSpace`
  segments: the split is a *rating-plane marker so r₃ stays exposed as `stage_states[0]`*, not a
  hardware boundary (both segments share one C_f; `hecc_stage.py:241-257`).
- **TPR70** = full-stage P₀ ratio at **station 7** = the exit of the **last** component (always
  the EGV), i.e. `stage_PR`, gated on ≥ 3 stationary states (`scorecard_data.py:346-357`). Both
  the vaned and (post-P4) the vaneless builds present a full stage, so both are scored here.
- The shared EGV / bend-exit plane is `r_mean = 12.056″`, `b = 0.4803″` (`hecc_stage.py:181-182,
  231-238`) — the bend delivers to exactly the plane the EGV solves at.

---

## The honest asymmetries (surfaced, per I1)

1. **"Station 7" is reached differently in the two diffuser families — but the bend is now
   explicit in BOTH.** Pre-P4 the vaned build lumped the 90° turn into the diffuser+EGV bucket
   (`scorecard_data.py:397-399`: "before P4 this read the VanedDiffuser exit and the bend was
   lumped in"). P4 inserted the explicit `RadialToAxialBend` into **both** chains — the
   physically-faithful choice, since both builds physically have one (`13` §4). What remains
   asymmetric is the **loss magnitude**, not the chain: the bend loss on the vaned build is tiny
   (~0.1 pp of PR) because the vaned diffuser already slowed the flow, while the vaneless build
   arrives at the bend faster (`13` §2,§4) — the delta keys off exactly that.
2. **Different bend arc lengths** (0.037 m vaned vs 0.054 m vaneless) — because the two families
   start turning at different radii (vaned diffuser exit r₄ = 11.2044″; vaneless flow turns near
   ~10.55″). Both are flowpath-central meridional arcs, **not** delta-closing choices; the delta's
   sensitivity to this one estimated input is reported as a stated limit (`13` §3;
   `14-p5-decisions.md` §D1).
3. **Different design corrected flows** — 10.85 lbm/s (vaned, `MDOT_DESIGN`) vs 11 lbm/s
   (vaneless, Harrison §5.2 "measured at 11 lbm/s"). E-R13c solves each build at its own design
   flow (`hecc_er13c.py:47-51`).
4. **Different clearance conventions per config** — vaned_eccentric (mean 10.552 mil),
   bmi_eccentric (10.821 mil), tduct_concentric (~12.0 mil). The three "12 mil" labels are **not**
   the same physical gap, ~13.8% apart (decoder `_comment`; `08-design-space.md` §1.2). The
   per-row measured clearance (`TCEX1`/`TCEXSET`) is the one modelled input through which two
   tduct configs can differ at all (`19` §2 Control 2).

---

## Limitations carried per config

- **TD00 / TD01 — S-duct inlet not modelled (DOCUMENTED LIMITATION).** Both reuse the shared
  downstream chain; the S-duct inlet that physically distinguishes them is not represented, and
  the two archive schemas are byte-identical so no column could constrain an inlet term
  (`14-p5-decisions.md` §D2). Every TD00/TD01 **absolute** level inherits an unquantified inlet
  offset. Bounded measured-side in `19-td-inlet-study.md`: O(1%) on stage PR, O(0.3-0.5%) on
  stage η — the model attributes **exactly zero** to the inlet (bit-identical builds at matched
  clearance).
- **Bend curvature/secondary-flow loss omitted (all four).** The `RadialToAxialBend` is
  **friction-only** — a sourced lower bound (Agromayor 2019 Eq. 21, C_f = 0.005 shared with the
  vaneless space); the curvature term lives in the un-held Aungier 1993 and is honestly omitted,
  `# UNVERIFIED` (`13` §0; `14-p5-decisions.md` §D1). ACCEPTED as final, not a placeholder.
- **Backface seal ΔP (CLSDP) not modelled (all).** `hecc_cases.py:120` reads it into `BCs`;
  nothing downstream consumes it. The `18-seal-dp-study.md` probe confirmed this is safe for the
  map (no resolvable PR residual at 0.5 psid); a weak, non-scoreable efficiency association was
  proposed and held out, not adopted.

---

## Provenance / discipline

- No coefficient, code, or frozen set changed by this document (it is a table). The frozen set is
  `data/coefficients.md` §10; `turbodesign/` untouched.
- Every geometry constant above is quoted with its builder `file:line` or decoder source; every
  PR/η figure points at its generating finding (13/17/18/19), never retyped — those are
  regenerated by their drivers (`hecc_stage.py`, `hecc_er13c.py`, `hecc_er13d.py`,
  `scratchpad/seal_dp_study.py`, the td-inlet driver). Re-run, never recall.
- **HECC's falsification leg remains SUSPENDED** (G0, input-side). This consolidation makes the
  P4/P5 map auditable; it does not re-open any claim.
