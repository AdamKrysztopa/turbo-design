# 17 — E-R13d · THE CLEARANCE SWEEP — the result

**Phase:** E-R13d (the pre-registered **BLIND headline leg** of `03-prereg-r13.md`). Runs after the
signature landed (2026-07-17) — computing was forbidden until then, and the prereg is **not edited**.
**Governs nothing** — it reports. Every number is generated (`my_scripts/hecc_er13d.py`, which *calls*
the frozen `scorecard_data.clearance_slope`); **re-run, never recall.** Nothing was tuned; no
coefficient was touched.

> **One-line result:** the model **reproduces the committed blind sign** — d(PR)/d(clearance) **< 0**
> on both planes — but its slope is **too shallow**: it under-penalises opening clearance by ~1.85×
> (model magnitude ≈ **0.54×** measured on TPR30, **0.55×** on TPR70, 95% CIs **non-overlapping**,
> ~3.6–3.9 measured-SE apart). **Outcome: D3.**

> ### 🔒 LOCKED CAVEAT — read this before the numbers
> Clearance moves **BOTH** an internal loss (Jansen clearance) **AND** leakage (a **parasitic**,
> work-adding term). This sweep has **NO torque channel**, so it **cannot separate them.** E-R13d
> scores the **SUM** only. D3 says *"the clearance-loss + leakage SUM is too weak in the model"* —
> it is **never** validation, or falsification, of either mechanism **alone.** Anyone who reads this
> as "Jansen is wrong" or "the leakage model is wrong" has over-read it.

---

## 0. What was pre-registered (and therefore what this leg is allowed to conclude)

From `03-prereg-r13.md §E-R13d`, signed before any number here was computed:

- **Committed BLIND sign:** `d(PR)/d(clearance) < 0` — as the gap opens, Jansen clearance loss and
  leakage grow, PR falls.
- **The falsifiable quantity is the SLOPE MAGNITUDE** (Δ-PR per mil), model vs measured, on the
  `TD00_allClearance` sweep at **matched corrected flow and speed** (NOT the mixed-speed reading).
- **Pre-committed outcome table** (score into exactly one):
  **D1** = model slope within measured's scatter (SUM is right);
  **D2** = model **too steep** (over-penalises);
  **D3** = model **too shallow** (under-penalises);
  **D4** = measured scatter swamps the slope (unscoreable null, not retried).

## 1. Dataset and method — the "good one", bias-immune

Dataset: `HECCtductData_TD00_allClearance.csv` — vaneless build, 12 / 18 / 24 / 30 mil, 193 pts.
A raw regression of TPR against clearance across the whole file is confounded by corrected speed and
corrected mass flow (08 Sec 2.1 — it flips sign against 08's own finding). The bias-immune method
isolates the **near-design ~100 % Nc band** (`NC ≥ 97`), where ω cancels at matched (mc, Nc), and
controls for mass flow **explicitly** with a 2-predictor OLS:

```
TPR ~ a + b·clearance_mil + c·MDOTC        (b = the clearance coefficient; report b)
```

**Band: 52 rows** (13 per clearance × 4 clearances), all four clearance levels present
(11.8–12.1 / 17.8–18.3 / 23.7–24.3 / 29.7–30.3 mil). Measured side: **all 52 band rows**. Model side:
**converged rows only** — here **52/52 converged**, so the driver did **not** refuse (threshold 0.50).
Slope reported as **%/mil** relative to the mean TPR in the band. This is the channel the frozen
`clearance_slope` driver already computes; TPR70 is added by the same fit on the full-stage plane.

## 2. The result — verbatim from the run

Channel note: on the **vaneless** build the pre-registered PR proxy is **TPR30** (exit of the first
diffusion component — always present). **TPR70** (full-stage exit) is reported *alongside* it because
it is a one-line addition of the same fit, and it agrees. Both are stated.

| plane | side | slope (%/mil) | 1·SE | 95 % CI (%/mil) | r² | n | sign |
|---|---|---|---|---|---|---|---|
| **TPR30** | **measured** | **−0.1741** | 0.0221 | [−0.2186, −0.1297] | 0.950 | 52 | **< 0** |
| **TPR30** | **model** | **−0.0955** | 0.0049 | [−0.1039, −0.0841] | 0.988 | 52 | **< 0** |
| **TPR70** | measured | −0.1554 | 0.0179 | [−0.1914, −0.1194] | 0.955 | 52 | < 0 |
| **TPR70** | model | −0.0880 | 0.0045 | [−0.0950, −0.0768] | 0.978 | 52 | < 0 |

*(Model %/mil is normalised by the measured band-mean, per the committed `clearance_slope` convention,
so measured and model share one reference. Raw absolute TPR30 slopes: measured −0.008675 /mil, model
−0.004757 /mil — the same 0.54 ratio. The SE column is from `hecc_er13d.py`'s OLS covariance.)*

## 3. Scoring — sign first, then magnitude, then the bucket

**Sign (the blind commitment).** Measured **< 0** and model **< 0** on **both** planes. **The model
reproduces the committed blind sign** d(PR)/d(clearance) < 0. Opening the gap lowers PR in the model,
as pre-registered.

**Is it scoreable (D4)?** Yes. The measured slope is **well-determined**: r² = 0.95, and its 95 % CI
**excludes zero** by a wide margin ([−0.219, −0.130] on TPR30). The scatter does **not** swamp the
slope. **Not D4.**

**Magnitude — D1 vs D3.** The model slope is **shallower** (smaller magnitude) than measured on both
planes:

- **TPR30:** model −0.0955 vs measured −0.1741 %/mil → **ratio 0.54**. The two 95 % CIs
  **do not overlap** (model tops out at −0.084; measured bottoms at −0.130). The model slope sits
  **+3.6 measured-SE** shallow of the measured slope.
- **TPR70:** model −0.0880 vs measured −0.1554 %/mil → **ratio 0.55**, CIs again non-overlapping,
  **+3.9 measured-SE** shallow.

The model slope lies **well outside** measured's scatter, on the **shallow** side. **This is D3 — the
model is TOO SHALLOW; it under-penalises opening clearance** (by roughly a factor of ~1.85). **Not D1**
(the CIs miss), **not D2** (wrong side — the model is not too steep).

## 4. What D3 means here — and what it does NOT mean

- **What it means (the SUM):** the model's combined response to clearance — Jansen internal clearance
  loss **plus** the parasitic leakage that feeds back into work — is **weaker than the rig's** by ~1.85×
  in the near-design band. As the gap opens 12→30 mil, the rig loses ~0.17 %/mil of TPR30; the model
  loses ~0.10 %/mil.
- **What it does NOT mean:** **nothing about either mechanism in isolation.** No torque channel ⇒ no
  decomposition. It is **not** a claim that Jansen's clearance loss is too weak, **nor** that the
  leakage model is too weak, **nor** that the split between them is wrong. Any of those (or a
  compensating pair) is consistent with this SUM. **E-R13d tests the SUM. Full stop.**
- **Discipline:** the honest response to a shallow SUM is **not** to scale a clearance coefficient to
  steepen the slope — that would be fitting the very sweep meant to falsify, and it would silently
  choose between the two confounded mechanisms. The frozen set is a **control**; it stayed frozen.

## 5. What E-R13d establishes

1. **Sign vindicated blind:** d(PR)/d(clearance) < 0, model and rig, TPR30 and TPR70.
2. **Magnitude falsified in the shallow direction (D3):** model ≈ 0.54–0.55× the measured slope,
   95 % CIs non-overlapping (~3.6–3.9 measured-SE apart), on a **tight** measured slope (r² ≈ 0.95).
3. **The SUM caveat stands, prominently:** clearance moves an internal loss *and* a parasitic leakage
   term; with no torque channel this leg scores their **SUM** and attributes to **neither** alone.
4. **Discipline held:** the committed `clearance_slope` driver was *called*, not re-derived; converged
   fraction 52/52 (no refusal); no coefficient touched; the shallow slope is **reported, not tuned away.**

**HECC's falsification leg remains SUSPENDED** (G0, input-side). E-R13d adds a signed, scoreable
clearance-sensitivity result to the map; it does not re-open the sign-split claim.

---

**Reproduce:**

```bash
# headline TPR30 slope straight from the frozen scorecard driver + the TPR70 mirror and the SE/CI:
uv run python my_scripts/hecc_er13d.py

# the committed TPR30 number alone, through the scorecard pipeline (identical value):
uv run python -c "import sys; from pathlib import Path; sys.path.insert(0,'my_scripts'); \
import scorecard_data as sd; \
ctx=sd.build_view_model(Path('my_scripts/outputs/results.jsonl'),None,sd.ARCHIVE_DEFAULT); \
print(ctx['slope']['measured']['pct_per_mil'], ctx['slope']['model']['pct_per_mil'])"
```

Both read the current `my_scripts/outputs/results.jsonl` (574 cases). Re-run; never recall.
