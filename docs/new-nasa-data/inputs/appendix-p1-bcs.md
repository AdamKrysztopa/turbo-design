# P1 · INPUTS · Task C — test-day boundary conditions (HECC inlet P0/T0)

Status: in progress. Read-only investigation, 2026-07-17.

## Working notes (appended incrementally)

### Prior work: docs/centrifugal/08-reynolds-and-test-condition.md (READ — settled)
- VERDICT (doc 08): solving at 101,325 Pa / 288.15 K with mdot = mdot_corr and rpm = N_corr is
  CORRECT — that is what corrected quantities are for. The suppressed inlet is already
  normalised out of PR_tt, eta, psi, mdot_c. Numerically proven in-code (§2.3: impeller PR
  invariant to 6 decimals between the two conditions).
- Only residual: Reynolds. Full re-solve at true rig condition moved stage eta_poly by
  −0.079 pt vs a ~1.5–1.7 pt deficit (≤5% of the gap).
- Rig condition per Medic (report): 11 psia at 100% Nc (`_medic_raw.txt:5435–5442`),
  suppression is SPEED-DEPENDENT: Po1/Patm ≈ 0.95 @70%Nc → 0.70 @105%Nc (Fig 106).
  14.7 psia / 59 F at `_medic_raw.txt:2893` is the mechanical-design target, NOT the test
  condition; NASA's LEO CFD used standard day (`:1217`).
- Inlet T0: report gives no measured rig T0; suppression throttles pressure only; T ambient,
  theta ≈ 1 (matches CC3 practice, data/cc3/design_point.yaml:58–60).
- Re-using correlations (doc 08 §3.1): ImpellerSkinFrictionJansen (losses.py:290–361)
  Cf = 0.004 FIXED → Re-INDEPENDENT as coded; ImpellerDiscFrictionDaily (losses.py:702–760)
  Kf ∝ Re2^−0.2, genuinely Re-dependent, Re2 ≈ 3e7. Bigger Re error than pressure: constant μ
  (no Sutherland) — doc 08 §3.2.
- Campaign doc 06 §7 defect #1 claims: "Standard-day BCs; rig ran 10.3–10.9 psia (archive
  P00); CC3 does this correctly" — TO VERIFY BOTH HALVES below.

### D1 — WHAT THE RIG ACTUALLY RAN AT (from the archive itself)

Channel dictionary (`HECC Vaned Configuration/Data/HECCvaned_metaData.csv`):
- `P00`  "Inlet total pressure (station 0)", PSIA, CAT=CALC — equals mean(P0001,P0002)
  bit-exactly (max |Δ| = 0.0000 psia across 147 rows).
- `P0001`/`P0002` "Inlet total pressure 1/2", PSIA, AERO/PT (raw rakes).
- `T00`  "Inlet total temperature (station 0)", DEG R, CALC; `T0001`/`T0002` "Plenum total
  temperature 1/2", DEG R.
- `PBAROM` "Barometric pressure", PSIA.
- Humidity: **no `RH0`** — the channel is `WU_RH` "Relative humidity recorded from ambient
  atmospheric conditions at Cleveland Hopkins Airport pulled from WeatherUnderground", PCT.
  (An off-site weather record, not a rig instrument.)

147-row vaned map (`HECCvanedData_12MilExitClearance.csv`), computed this session:
- P00 overall: **9.707–13.788 psia** (66,926–95,068 Pa), mean 10.997 psia (75,819 Pa),
  sd 0.972 psia. δ = P00/14.696: **0.660–0.938**.
- T00 overall: 491.90–533.65 °R = **273.28–296.47 K**, mean 282.16 K, sd 11.89 °R.
  θ = T00/518.67 °R: **0.948–1.029**. T00 is test-day ambient, NOT 288.15 K.
- Per speedline (NC%, n, P00 min–max psia, in-line range, T00 mean K):
  70:  n=14, 10.99–13.79 (22.8%), 281.9 K
  75:  n=13, 10.98–13.70 (22.8%), 279.5 K
  85:  n=23, 10.02–13.28 (28.3%), 283.7 K
  90:  n=27, 10.78–11.04 ( 2.4%), 284.4 K
  95:  n=24, 10.26–11.03 ( 7.2%), 281.4 K
  100: n=29, **10.21–10.97** (7.2%, mean 10.51 psia = 72,470 Pa), 283.0 K
  105: n=17,  9.71– 9.85 ( 1.5%), 278.4 K
- So P00 is NOT constant per speedline: low-speed lines drift up to 28% within a line
  (multiple suppression settings / test days); high-speed lines are tighter. Suppression
  deepens with speed (P00/PBAROM mean 0.765 overall).
- WU_RH: 18–92 %, mean 61 % across the map.
- T00 within a speedline varies up to 38 °R (21 K) — day-to-day ambient.

Reconciliation with doc 08: Medic's "11 psia" at 100% Nc ≈ archive 100% line mean
10.51 psia (and whole-map mean 10.997 psia). The task's "10.3–10.9 psia" matches the
90–100% lines only; the full map is 9.7–13.8 psia. Doc 08 §1.4 said "no measured rig T0"
— the ARCHIVE supersedes that: T00 exists per reading and varies 273–296 K. This does NOT
contradict doc 08's verdict (corrected quantities absorb P0/T0 level), it strengthens the
case for per-reading BCs in P1's case generator.

Humidity: the archive DOES correct for it. Read-Me (NASA/TM-20240003692/REV1, §4.4 Gas
Properties): "Real gas properties with accounting for humidity were used for calculation of
any given performance metrics or corrected parameters... conducted in REFPROP [8] according
to... Berdanier et al. [9] and Lou et al. [10]." As of the Oct 2024B revision the corrected
conditions were recomputed using Cleveland Hopkins airport weather (the `WU_RH` channel)
after "inconsistencies in correcting for humidity resulted in an undershoot of up to
0.3 percent" in corrected speed. So the archive's corrected channels are HUMID-AIR REAL-GAS
quantities; our model's corrected space is dry ideal gas (R = 287.0, coefficients.py:181).

### D2 — WHAT OUR MODEL USES (file:line)
- `my_scripts/hecc_stage.py:43–45`:
  `RPM = 21789.0` (data/hecc/design_point.csv), `MDOT_DESIGN = 4.9269  # kg/s corrected`,
  `P01, T01 = 101325.0, 288.15  # standard day; mdot is the CORRECTED flow`.
  Fed to the solver at :235, :307, :329 via `stage.solve(mdot=..., rpm=RPM,
  inlet=InletState(P0=P01, T0=T01))`.
- `my_scripts/nasa-hecc.py:376, 491, 588`: `inlet.init_total(P0=101325.0, T0=288.15, M=0.2)`
  (legacy upstream-library driver, same standard-day condition).
- Solver: `turbodesign/centrifugal/solver.py:52–54` `InletState(P0, T0)`;
  `solver.py:329–330` continuity `rho1 * Cx * A1 - mdot` — `mdot` is PHYSICAL flow at the
  supplied inlet state. So the HECC scripts run a similarity solve: corrected flow + corrected
  speed at reference conditions. Deliberate and documented (hecc_stage.py:45 comment;
  doc 08 §2 proves the algebra and §2.3 proves it holds in this code).

### D3 — HOW CC3 DOES IT (claim VERIFIED, but the contrast is misleading)
- `my_scripts/cc3_stage.py:272–276`: `P0_INLET = 85360.0  # Pa` (Kulkarni's AS-TESTED
  suppressed inlet, design_point.yaml), `T0_INLET = 288.15`, `P_REF = 101325.0`, `T_REF = 288.15`.
- `cc3_stage.py:396–399` `corrected_to_physical_mdot()`:
  `mdot_physical = mdot_corrected * (P0/Pref) * sqrt(Tref/T0)`.
- `cc3_stage.py:439–444`: every map row de-corrected, then
  `stage.solve(mdot=mdot_phys, rpm=RPM, inlet=InletState(P0=P0_INLET, T0=T0_INLET))`.
- So: CC3 solves at the physical rig condition with physical flow; HECC solves at reference
  condition with corrected flow. On the corrected map these are THE SAME SOLUTION (doc 08
  §2.3: impeller PR invariant to 6 decimals). The ONLY physical difference is Reynolds:
  CC3's Re is the rig's; HECC's Re is high by 1/δ. "CC3 right / HECC wrong" overstates it —
  both are valid corrected-map solves; CC3 additionally gets Re right, HECC does not.

### D4 — THE SIZE OF IT (all numbers computed this session unless cited to doc 08)

Reynolds ratio (Re ∝ ρ·U·L/μ; ρ = P/(R·T); at a fixed corrected point U_phys ∝ √θ; L fixed;
μ(T) by Sutherland, constants of state.py:78–82):
  Re_rig/Re_std = (P/P_std)·√(T_std/T)·μ(T_std)/μ(T)
- At the 100% Nc line means (P00 = 72,467 Pa = 10.510 psia, T00 = 283.00 K, n = 29):
  **Re_rig/Re_std = 0.732** → the standard-day solve over-predicts Re by **1.366×**.
- Over the full 147-row map: Re ratio **0.680–0.930** (worst at 105% Nc, mildest at 70%).

Re-dependent correlations in `turbodesign/centrifugal/losses.py`:
- `ImpellerDiscFrictionDaily` (PARASITIC) — the ONLY genuinely Re-dependent model.
  losses.py:1532 `Re2 = |U2|·D2·rho2/mu`; :1535 laminar Kf ∝ Re2^−0.5; :1537 turbulent
  Kf ∝ Re2^−re_exponent (= 0.2, Daily & Nece 1960 via Kovář 2021; Re2 ≈ 3e7 per :1488,
  firmly turbulent). BUT losses.py:1529 falls back to `state.fluid.mu` — the CONSTANT
  288.15 K value (coefficients.py:183, `air.mu = 1.81e-5`).
- `ImpellerSkinFrictionJansen` (internal) — Re-INDEPENDENT: fixed Cf (losses.py:688,
  FROZEN["impeller.skin_friction.cf"], Galvas 0.004 per docstring :680).
- All diffuser friction Re-INDEPENDENT: fixed Cf = 0.005 (coefficients.py:151–153;
  diffusion.py:198 vaneless [# UNVERIFIED], :306 cascade, :468 vaned).
- ⚠️ `state.py:75 viscosity(T)` (Sutherland; doc 08 patch P1) EXISTS BUT HAS NO CALLERS in
  turbodesign/centrifugal — grep this session found only its definition. Doc 08's P2
  ("evaluate Re at the LOCAL viscosity") is NOT applied. Sutherland is dead code today.

Effect sizes (ESTIMATES, not results):
- Re^−0.2 factor at 100% Nc: 0.732^−0.2 = **1.0644** → any Cf/Kf ∝ Re^−0.2 under-predicted
  by **6.4%** (range 1.4–8.0% across the map).
- If Jansen's Cf were made Re-dependent: Δ(sf loss)/Euler work ≈ **+0.093 pt-of-η** scale
  (dh_sf = 2676 J/kg on 185,256 J/kg Euler, doc 08 §3.1 anchors).
- Disc friction Kf: ≈ **+0.041 pt-of-η** scale (dh_df = 1251 J/kg on 197,013 J/kg).
- Doc 08's full re-solve at the true condition (everything corrected): **−0.079 pt η_poly**.
- Stage-PR order: ~0.1 pt η at PR ≈ 4.7 moves PR by O(0.005–0.01), i.e. **~0.1–0.2% of PR**
  — invisible against the sign-mixed multi-percent map residual. ESTIMATE.
- Benchmark: NASA's own 14.7→11 psi CFD delta is 0.6 pt η + 1% choke flow (doc 08 §1.2);
  the model reproduces ~0.08 pt — the 8× Re-under-sensitivity of doc 08 §5.1 stands.

Corrected-quantity crux: YES, ṁ√θ/δ and N/√θ already absorb the P0/T0 LEVEL. The solver is
driven by (mdot, rpm, InletState) and the HECC scripts feed the corrected pair at reference
conditions — a similarity solve whose corrected-map outputs are invariant (doc 08 §2.3,
verified in-code). What corrected flow does NOT absorb: (a) Reynolds (1/δ ≈ 1.37×);
(b) gas composition — the archive's corrected channels are humid-air REFPROP quantities
(Read-Me §4.4; corrected-speed effect up to 0.3%), ours are dry ideal-gas.

### D5 — VERDICT

**Mostly a non-issue for the map; a real but small issue for Reynolds; the "CC3 right /
HECC wrong" framing is FALSE as stated.**

1. NOT a defect (map level): solving HECC at 101,325 Pa / 288.15 K with corrected mdot and
   corrected rpm is the corrected-map similarity solution — deliberate, documented
   (hecc_stage.py:45), and numerically proven equivalent in this code (doc 08 §2.3). CC3
   and HECC use different but EQUIVALENT parameterisations of the same solve. The single-
   review claim that HECC's BCs corrupt the map comparison is refuted (third such this
   session, after doc-06 §7 defect #2's retraction pattern).
2. REAL residual #1 — Reynolds: HECC's solve carries Re 1.366× too high at 100% Nc
   (1.08–1.47× across the map). Reach: ONE correlation (parasitic disc friction, Kf +6.4%
   ≈ 0.04 pt η); if Cf closures were Re-dependent, total ≈ 0.08–0.1 pt η, ~0.1–0.2% of PR.
   Cannot close the 1.5–1.7 pt gap (doc 08 §5, refutation stands, NOT contradicted by the
   archive — archive P00 confirms and refines Medic's 11 psia).
3. REAL residual #2 — found this session: `state.py:75` Sutherland `viscosity(T)` has no
   callers; doc 08 patch P2 (local-μ Reynolds) was never wired. Disc friction evaluates Re2
   with μ(288 K) at a ~400 K station — a bigger in-model Re error than the inlet pressure
   (doc 08 §3.2) and still open.
4. REAL residual #3 — corrected-space mismatch: archive corrected channels are humid
   real-gas (REFPROP, WU_RH); ours dry ideal-gas. ≤0.3% corrected-speed scale. Not
   absorbed by θ/δ; P1 can only document it, not fix it at the BC level.
5. What P1 must change: the case generator (`my_scripts/hecc_cases.py`, doc 06 §2[1])
   should take per-reading `P00`/`T00` (and they VARY: 9.7–13.8 psia, 273–296 K, up to 28%
   within a speedline) — either solve physically per reading (CC3 style) or solve corrected
   and use P00/T00 for Re evaluation only. Plus wire `viscosity(T)` into the Re-using path.
   What P1 cannot fix: the structural map residual — Reynolds closes ≤5% of it.

### Files
- Archive: `data/NASA-HECC-Data-Archive/HECC Vaned Configuration/Data/HECCvaned_metaData.csv`,
  `.../HECCvanedData_12MilExitClearance.csv`, `.../HECC Data Read-Me.pdf` §4.4
- Prior work: `docs/centrifugal/08-reynolds-and-test-condition.md` (verdict CONFIRMED,
  §1.4 "no measured rig T0" superseded by archive `T00`)
- Code: `my_scripts/hecc_stage.py:43–45,235`; `my_scripts/cc3_stage.py:272–276,396–399,439–444`;
  `my_scripts/nasa-hecc.py:376`; `turbodesign/centrifugal/solver.py:52–54,329–330`;
  `turbodesign/centrifugal/losses.py:680,688,1529,1532–1537`;
  `turbodesign/centrifugal/state.py:73,75–86`; `turbodesign/centrifugal/coefficients.py:151–153,181,183`;
  `turbodesign/centrifugal/diffusion.py:198,306,468`
