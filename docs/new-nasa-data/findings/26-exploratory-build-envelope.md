# 26 — EXPLORATORY validation ENVELOPE across all eight HECC builds

> ### 🟡 STATUS: EXPLORATORY. Post-campaign. **NOT pre-registered.**
> This study was run **after** inspecting the measured map, prompted by the maintainer's reading of
> the interactive scorecard's hardware filter. It carries **no blind commitment, no locked
> prediction and no withdrawal clause.** Every drafter who uses it **must say so in the text** — in
> the abstract and at the section opener, not in a footnote. The rest of Paper A earns its
> credibility from pre-registration; material that did not go through it cannot borrow that
> credibility silently.
>
> **It governs nothing.** It is the POSITIVE counterpart to findings 24/25: those quantified where
> the model fails, this quantifies where it agrees, on the same rows, with the same metrics, at the
> same level of rigour. It **corroborates locked outcome O1 from the positive direction** and
> **defines a bounded envelope.** It amends, softens and re-opens **nothing** — see §9.

> ### ⛔ THE INTEGRITY RULE THAT BINDS THIS FINDING
> `docs/paper/v2/tex/FACT-BASE.md` §3 forbids writing that the model **matches**, is **validated**,
> or is **vindicated.** Reporting genuine agreement on a named build, at a named channel, over a
> named range is permitted and is the point of this study. Every positive number below is therefore
> a **bounded envelope statement** — *"on builds X, at channel Y, over range Z, the residual is R"*
> — and never a verdict. **The model remains falsified on the map. Nothing here softens that, and
> the agreement reported here is on channels that are not scoreable to a band at all (§7.1).**

**Origin.** The maintainer's inspection of `docs/new-nasa-data/scorecard.html`. Eight physical
builds are scored there. On the **TD00 12 mil seal-ΔP≈0** build (54 rows, 85/90/95/100 % Nc) the
maintainer observed the model rings sitting on the measured points for **both** TPR30 and TPR70
across the whole map — unlike the vaned build, where TPR70 departs badly at high flow. The
maintainer's hypothesis, quoted as put:

> *the model is sound end-to-end on builds WITHOUT a vaned diffuser, and fails downstream only when
> a vaned diffuser is present.*

**Verdict on that hypothesis, up front: RIGHT about the split, PARTLY RIGHT about "end-to-end".**
The impeller-right/stage-wrong split *is* specific to the vaned build, decisively (§3). But "sound
end-to-end" does not survive contact with the numbers: **every** build degrades toward choke — on
the seven non-vaned builds the degradation is simply **common-mode** (both stations move together,
§4) rather than downstream-only, and it is 3–4× smaller. And the cleanest boundary in the data is
**not architecture at all — it is flow** (§5). Details and the honest correction in §8.

---

## 1. Method

**Driver (new, self-contained):** `my_scripts/hecc_build_envelope.py`. It modifies nothing; it
imports `scorecard_data.build_cases` / `load_results` / `load_archive_index`,
`hecc_cases.read_map_rows` and `hecc_decoder.load_decoder` as **libraries**, so the measured and
model sides come through the exact same code path the committed scorecard uses — and the same one
`hecc_map_anatomy.py` (finding 24) uses.

```bash
uv run python my_scripts/hecc_build_envelope.py                # tables A–H
uv run python my_scripts/hecc_build_envelope.py --csv o.csv    # per-row CSV (574 rows)
uv run python my_scripts/hecc_build_envelope.py --json o.json  # machine-readable metrics
```

**Rows.** All eight builds, steady settled rows exactly as the existing pipeline selects them: the
**`DFLAG=1` whitelist**. All 574 manifest rows carry `DFLAG=1`, so the gate is a no-op here but is
applied explicitly rather than assumed. **`UFLAG` is read ONLY as the campaign label, never as a
settling flag** (CLAUDE.md rule 7b) — §7.3.

**Channels.** Inlet-normalised total-pressure ratios, so the rig's reduced plenum and the model's
standard-day inlet divide out:

| channel | measured | model plane | components upstream | present on |
|---|---|---|---|---|
| `TPR30` | `P03/P00` | `stage_states[0].P0 / impeller_le.P0` | impeller + vaneless space | all 8 builds |
| `TPR70` | archive `TPR70` | `stage_PR` | the whole stage (→ station 7) | all 8 builds |

**`TPR60` (station 6) is deliberately NOT used anywhere in this study.** Finding 24 established that
tap is **campaign-dependent and physically impossible in one campaign**, and it exists on the vaned
build only. **No conclusion here rests on a P06 level.**

**Residual convention** (matches the scorecard and finding 24): `Δ = (measured − model)/measured ×
100 %`. **Negative = the model over-predicts pressure ratio.**

**Flow coordinate.** `φ = ṁ_c / ṁ_c,max(build, speedline)` — normalised **per build**, because
different builds choke at different flows and one global normaliser would smear the high-flow end
that is the whole point of the comparison.

**Metric knobs — deliberately IDENTICAL to finding 24 so the two studies compare directly:**
`N_EDGE = 3` points per end for the lo/hi contrast; `PLATEAU_PHI = 0.98` defines the top band.
None is fitted. No coefficient, driver or test was touched.

---

## 2. Per-build agreement — the paper table (driver table A)

All settled rows, both channels. **`IQR70/30`** is the **split index**: how much wider the stage
channel's residual is than the impeller-exit channel's *on the same rows*. ≈ 1 means the two
stations agree equally well; ≫ 1 is the "impeller right / stage wrong" signature.

| build | vaned diff.? | n rows | n physical | **T30 med** | T30 IQR | T30 worst | **T70 med** | T70 IQR | T70 worst | **split IQR70/30** |
|---|:--:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Vaned · 12 mil | **YES** | 147 | 147 | **+2.43** | 2.17 | +4.12 | **−5.14** | **14.09** | **−42.18** | **6.51** |
| Vaneless BMI · 12 mil | no | 50 | 50 | +2.75 | 1.30 | +3.50 | +1.76 | 1.41 | +2.74 | 1.08 |
| TD00 · 12 mil | no | 129 | 66 | +1.29 | 2.52 | −8.46 | +0.64 | 2.89 | −9.04 | 1.15 |
| TD00 · 18 mil | no | 63 | 63 | +1.09 | 2.41 | −7.85 | +0.32 | 2.72 | −8.54 | 1.13 |
| TD00 · 24 mil | no | 52 | 52 | +0.18 | 2.54 | −7.81 | −0.63 | 2.92 | −8.45 | 1.15 |
| TD00 · 30 mil | no | 13 | 13 | −1.52 | 3.92 | −7.50 | −2.73 | 3.78 | −8.18 | 0.96 |
| TD00 · 12 mil · seal-ΔP≈0 | no | 54 | 54 | +1.29 | 2.86 | −8.34 | +0.37 | 3.09 | −9.02 | 1.08 |
| TD01 · 12 mil | no | 66 | 66 | +1.25 | 2.60 | −9.01 | +0.68 | 2.88 | −9.78 | 1.11 |

**Where the worst row sits** — on **every one of the seven non-vaned builds** the largest-magnitude
residual is at **100 % Nc, φ = 1.000**, i.e. the extreme high-flow edge:

| build | channel | worst | Nc % | ṁ_c | φ | RDG |
|---|---|---:|---:|---:|---:|---|
| Vaned | TPR30 | +4.12 | 95 | 9.306 | 0.885 | 3414 |
| Vaned | **TPR70** | **−42.18** | **105** | 12.516 | **0.999** | 3693 |
| Vaneless BMI | TPR70 | +2.74 | 85 | 7.782 | 0.854 | 1768 |
| TD00 12 mil | TPR70 | −9.04 | 100 | 12.488 | 1.000 | 281 |
| TD00 18 mil | TPR70 | −8.54 | 100 | 12.480 | 1.000 | 400 |
| TD00 24 mil | TPR70 | −8.45 | 100 | 12.434 | 1.000 | 387 |
| TD00 30 mil | TPR70 | −8.18 | 100 | 12.408 | 1.000 | 412 |
| TD00 seal-ΔP≈0 | TPR70 | −9.02 | 100 | 12.497 | 1.000 | 543 |
| TD01 12 mil | TPR70 | −9.78 | 100 | 12.459 | 1.000 | 2749 |

---

## 3. Is the "impeller right / stage wrong" split specific to the vaned build? **YES.**

This is the study's clearest result, and it is quantified three independent ways.

**(a) Split index.** Vaned **6.51**; the seven non-vaned builds **0.96 – 1.15**. The vaned build's
stage-channel residual is ~6.5× wider than its own impeller-exit residual; on every other build the
two stations are within ±15 % of each other in spread. **The gap between the vaned build and the
rest is a factor of ~6, with no overlap and no intermediate case.**

**(b) High-flow departure** (driver table B; `departure` = mean residual over the 3 highest-flow
settled points minus the 3 lowest, in points — finding 24's contrast verbatim):

| build | mean TPR70 departure | worst speedline |
|---|---:|---|
| **Vaned · 12 mil** | **−22.85** | −31.24 (85 % Nc) |
| Vaneless BMI · 12 mil | −1.85 | −3.34 (100 %) |
| TD00 · 12 mil | −5.22 | −9.14 (100 %) |
| TD00 · 18 mil | −3.92 | −6.99 (100 %) |
| TD00 · 24 mil | −4.45 | −6.68 (100 %) |
| TD00 · 30 mil | −6.26 | −6.26 (100 %) |
| TD00 · seal-ΔP≈0 | −5.00 | −7.60 (100 %) |
| TD01 · 12 mil | −4.70 | −8.36 (100 %) |

**(c) Top-band droop, measured vs model** (driver table C, φ ≥ 0.98). Finding 24's band-drop metric:

| build | T70 meas drop % | T70 model drop % | **ratio** |
|---|---:|---:|---:|
| **Vaned · 12 mil** | **18.44** | 0.92 | **22.3** |
| TD00 · 12 mil | 1.00 | 0.17 | 6.8 |
| TD00 · 18 mil | 2.35 | 0.58 | 3.9 |
| TD00 · 24 mil | 1.84 | 0.51 | 3.4 |
| TD00 · 30 mil | 1.77 | 0.34 | 5.2 |
| TD00 · seal-ΔP≈0 | 3.59 | 0.56 | 6.4 |
| TD01 · 12 mil | 3.13 | 0.28 | 11.3 |
| Vaneless BMI | — | — | — (fewer than 2 rows in band) |

Note the left-hand column as much as the ratio: **the rig itself does not do the steep thing on the
non-vaned builds.** The measured top-band collapse is **18.44 %** on the vaned build and **1.0–3.6 %**
on the others. This cuts two ways and both must be stated — §7.5.

**Answer to (2), part 1: the split is vaned-specific, decisively.** The impeller-exit channel is not
the discriminator — TPR30 behaves comparably on all eight builds. What separates the vaned build is
that its *stage* channel comes adrift from its *own* impeller-exit channel.

---

## 4. Do the vaneless (BMI) and tduct (TD00/TD01) builds agree at BOTH stations, and to what level?

**Yes, at both stations, to the levels below — and the two stations track each other, which is the
part that matters for the hypothesis.**

- **Vaneless BMI · 12 mil** (50 rows, 85–100 % Nc) is the tightest build in the archive: TPR30
  median **+2.75**, IQR **1.30**, worst **+3.50**; TPR70 median **+1.76**, IQR **1.41**, worst
  **+2.74**. **Both channels stay inside ±3.5 points over its entire settled map**, and the split
  index is **1.08**.
- **The four tduct builds at 12 mil** (TD00, TD00 seal-ΔP≈0, TD01, and TD00's 12-mil sweep rows)
  land within a narrow band of each other: TPR30 median **+1.09 … +1.29**, TPR70 median **+0.32 …
  +0.68**, split index **1.08 – 1.15**. The seal-ΔP≈0 build the maintainer inspected is **+1.29 /
  +0.37** with IQRs **2.86 / 3.09** — i.e. it is *typical of its family*, not exceptional.
- **But the agreement is not uniform across the map.** On the tduct builds the residual walks with
  flow at **both** stations together (driver table B, 100 % Nc):

  | build | T30 lo → hi | T30 departure | T70 lo → hi | T70 departure |
  |---|---|---:|---|---:|
  | TD00 · 12 mil | +1.96 → −7.29 | **−9.25** | +1.24 → −7.90 | **−9.14** |
  | TD00 · seal-ΔP≈0 | +1.83 → −5.59 | −7.42 | +1.21 → −6.39 | −7.60 |
  | TD01 · 12 mil | +1.79 → −6.23 | −8.02 | +1.33 → −7.04 | −8.36 |
  | TD00 · 18 mil | +1.26 → −5.63 | −6.89 | +0.72 → −6.27 | −6.99 |

  **The two departures are equal to within a point.** That is the signature of a **common-mode**
  error that is already present at station 3 and merely carried downstream — the opposite of the
  vaned build, where TPR30 departs by −2.3 while TPR70 departs by −24.9 on the same speedline.

**Answer to (2), part 2:** the non-vaned builds agree at **both** stations, with **no
downstream-specific deficit** — but *not* "end-to-end across the whole map". They degrade toward
choke, symmetrically, to roughly **−6 to −9 points** at the extreme edge.

---

## 5. The cleanest boundary is FLOW, not architecture (driver table H)

Binning the residual in normalised flow separates architecture from *where on the map each build was
run* — and it relocates the boundary:

**Non-vaned (7 builds, 427 rows)**

| φ bin | n | T30 med | p5 | p95 | T70 med | p5 | p95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.00–0.85 | 195 | +2.22 | +0.60 | +3.23 | +1.60 | −0.21 | +2.45 |
| 0.85–0.90 | 77 | +0.96 | −0.56 | +2.80 | +0.22 | −1.74 | +2.19 |
| 0.90–0.95 | 72 | −0.35 | −2.47 | +1.97 | −1.15 | −3.91 | +1.44 |
| 0.95–0.98 | 39 | −0.96 | −4.57 | +1.43 | −1.79 | −5.16 | +0.61 |
| 0.98–1.00 | 44 | −2.43 | −8.46 | +0.67 | −3.15 | −9.04 | −0.70 |

**Vaned (1 build, 147 rows)**

| φ bin | n | T30 med | p5 | p95 | T70 med | p5 | p95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.00–0.85 | 10 | +1.79 | +1.09 | +3.19 | +0.29 | −0.27 | +1.07 |
| 0.85–0.90 | 21 | +3.01 | +1.95 | +3.82 | +0.88 | −0.18 | +1.53 |
| 0.90–0.95 | 32 | +2.71 | +0.60 | +3.39 | −0.86 | −3.28 | +0.38 |
| 0.95–0.98 | 19 | +2.69 | −2.31 | +3.34 | **−4.98** | −7.74 | −2.35 |
| 0.98–1.00 | 65 | +1.59 | −3.23 | +2.89 | **−16.23** | **−37.25** | −7.29 |

> ### ⭐ THE ENVELOPE STATEMENT (driver table H, footer)
> **Below φ = 0.95, on ALL EIGHT builds, at BOTH channels, over 70–105 % Nc (n = 407 settled rows),
> the residual lies within −4.32 … +4.12 points**, median **+1.82** (TPR30) and **+0.79** (TPR70).
> Split by architecture over the same range: non-vaned TPR30 **+1.67** [−3.45, +3.50] and TPR70
> **+0.99** [−4.32, +2.74]; **vaned** TPR30 **+2.79** [−0.98, +4.12] and **TPR70 +0.05 [−3.30,
> +1.58]**.

**The vaned build's TPR70 is inside the same ±4.4-point envelope as everything else below φ = 0.95.**
Its collapse is entirely a φ > 0.95 phenomenon. This is the **same onset finding 24 located
independently** (uniform divergence onset near φ ≈ 0.95, governed by flow coefficient and
essentially not by speed) — arrived at here from the *positive* direction and on eight builds
instead of one. The two studies are consistent; they are **not** two independent results (FACT-BASE
§2a item 11 — do not double-count).

---

## 6. Does agreement degrade with clearance across the TD00 12/18/24/30 mil ladder? **Yes, monotonically.**

**Whole-map medians (driver table E):**

| build | mil | n | T30 med | T30 IQR | T70 med | T70 IQR |
|---|---:|---:|---:|---:|---:|---:|
| td00_12mil | 12 | 129 | +1.29 | 2.52 | +0.64 | 2.89 |
| td00_18mil | 18 | 63 | +1.09 | 2.41 | +0.32 | 2.72 |
| td00_24mil | 24 | 52 | +0.18 | 2.54 | −0.63 | 2.92 |
| td00_30mil | 30 | 13 | −1.52 | 3.92 | −2.73 | 3.78 |

TPR30 moves **−2.81** points and TPR70 **−3.37** points from 12 to 30 mil; **monotonic in both.**

**The ladder's own confound, removed (driver table E2).** The four builds do **not** cover the same
map: 12 mil carries five speedlines, 30 mil carries **one** (100 % Nc, 13 rows). A whole-map median
therefore compares different (speed, flow) populations. Restricting all four to **100 % Nc** and to
the corrected-flow interval all four span (**9.649 – 12.408 kg/s**):

| build | mil | n | T30 med | T70 med |
|---|---:|---:|---:|---:|
| td00_12mil | 12 | 23 | −0.02 | −1.11 |
| td00_18mil | 18 | 11 | −0.45 | −1.39 |
| td00_24mil | 24 | 11 | −1.09 | −2.15 |
| td00_30mil | 30 | 12 | **−1.83** | **−3.06** |

**Monotonic in both channels; TPR30 drifts −0.101 %/mil, TPR70 −0.108 %/mil.**

**Direction:** as the gap opens, the residual goes **more negative** — the model **over-predicts
pressure ratio progressively more**, i.e. **the model does not lose enough PR as clearance opens.**

> ### 🔒 CROSS-CHECK AGAINST LOCKED VERDICT D3 — CONSISTENT, AND **NOT** A RE-DERIVATION
> E-R13d's **D3** states: the sign is right (d(PR)/d(clearance) < 0 both sides) but the model's slope
> is **too shallow** — model ≈ **0.54×** the measured slope on TPR30 (measured −0.1741 %/mil, model
> −0.0955 %/mil), 95 % CIs non-overlapping.
>
> A model slope shallower than the measured slope **must** produce a residual that drifts negative
> as clearance opens, at approximately the slope difference, ≈ **−0.079 %/mil**. This study measures
> that drift **independently, as −0.101 %/mil** on TPR30. **Same sign, same order, consistent with
> D3.**
>
> ⚠️ **This is a DIFFERENT ESTIMATOR** — medians of residuals over a wide flow band, not
> `scorecard_data.clearance_slope`'s OLS regression inside the near-design matched-flow band, which
> is what `hecc_er13d.py` calls and what D3 is. The ~0.10 vs ~0.079 gap is estimator and
> row-selection, not a refinement of D3. **D3's slope stands as the quoted result. Nothing here
> re-derives, refines, replaces or re-opens it, and the SUM caveat (clearance-loss + leakage, no
> torque channel, attributable to neither alone) is untouched and still governs.**

---

## 7. Caveats that limit the positive claim

### 7.1 ⛔ MEASURAND: the agreement reported here is on channels with NO published band

Verified against `docs/new-nasa-data/inputs/08-design-space.md` §5 and reproduced live by the driver
(table F, which prints `scorecard_data`'s own flag beside every build):

| channel | status | on which builds |
|---|---|---|
| `TPR30` | **`diagnostic_only`** — *"no stated band anywhere in the sources"* | **all 8 builds, all 574 rows** |
| `TPR70` | **`no_band`** | **all 8 builds — 573 of 574 rows** |
| `TPR70` | `yes` — ±0.16 %, 2σ, coverage factor **stated** (Braunscheidel 2015 §4.2 p.6) | **one row only:** the vaned design point, RDG 8787 |

**Consequence, stated plainly: not one non-vaned row in this study is scoreable to k-sigma
anywhere.** TPR30 has no published band on any build and is **DIAGNOSTIC**, exactly as prior
campaign work established. **Agreement on an unbanded channel cannot be quoted as if it passed a
band test**, and no k-sigma, "within uncertainty" or pass/fail language may be attached to any
number in §2–§6. The envelope in §5 is a **descriptive spread of residuals**, not a tolerance
result.

### 7.2 ⛔ The clearance sweep is VANELESS-ONLY — a known archive confound

The TD00 12/18/24/30 mil ladder exists **only** on the tduct (vaneless-family) hardware. There is no
vaned clearance sweep in the archive. **Architecture is therefore confounded with clearance**: the
§6 trend is measured entirely on machines without a vaned diffuser and **cannot** be transferred to
the vaned build. This is the same confound the C2 material and `findings/17-er13d-result.md` record,
and E-R13d's D3 carries it too.

Additionally **td00_30mil is 13 rows on a single speedline** (100 % Nc). It anchors the open end of
the ladder on the thinnest evidence in the table — §6's matched comparison mitigates this by
restricting *all four* builds to that same speedline, but the row count remains what it is.

### 7.3 Campaigns — checked, and the trap does **not** bite here (driver table D)

`UFLAG` is the **campaign** label, **never** a settling flag (CLAUDE.md rule 7b). Census:

| build | n | UFLAG | spans campaigns? |
|---|---:|---|:--:|
| Vaned · 12 mil | 147 | `0`: 89, `1`: 56, `−1`: 2 | **YES** |
| Vaneless BMI · 12 mil | 50 | `1`: 50 | no |
| TD00 · 12 / 18 / 24 / 30 mil | 129 / 63 / 52 / 13 | `1` throughout | no |
| TD00 · seal-ΔP≈0 | 54 | `1`: 54 | no |
| TD01 · 12 mil | 66 | `1`: 66 | no |

**Only the vaned build spans campaigns; all seven non-vaned builds are single-campaign.** So the
cross-build comparison is not contaminated by the two-campaign trap — but note the asymmetry
honestly: **the one build that is the outlier is also the only multi-campaign build.** Finding 24
already segmented the vaned build and showed TPR30 and TPR70 are campaign-consistent there (top-band
TPR30 residual median **+1.56 %** `UFLAG=0` vs **+1.60 %** `UFLAG=1`), because they use the P03 and
P07 taps. **The P06 tap, which is campaign-dependent and physically impossible in one campaign, is
not used anywhere in this study** (§1), so no conclusion here rests on a P06 level.

### 7.4 The TD00 12 mil manifest DOUBLE-COUNT

`td00_12mil` is **129 manifest rows but 66 physical points**: 63 RDGs appear in *both*
`HECCtductData_TD00_12MilExitClearance.csv` and `HECCtductData_TD00_allClearance.csv`
(`08-design-space.md` §1.1 — 574 manifest rows, 511 physical points). On those shared RDGs `TPR30`
and `TPR70` are **string-identical** between the two files, so the duplication **reweights but does
not bias** the medians in §2. Both counts are printed (table A, `n` and `uniq`) so the reader can
see it. No other build is affected.

### 7.5 ⚠️ EXPOSURE: the non-vaned builds are barely tested where the vaned build fails (table G)

**This is the most important limit on the positive claim, and it must travel with §3 and §4.**

| build | n rows | rows with φ ≥ 0.98 | fraction | max per speedline |
|---|---:|---:|---:|---:|
| **Vaned · 12 mil** | 147 | **65** | **0.44** | **15** |
| Vaneless BMI · 12 mil | 50 | 4 | 0.08 | 1 |
| TD00 · 12 mil | 129 | 14 | 0.11 | 4 |
| TD00 · 18 mil | 63 | 7 | 0.11 | 2 |
| TD00 · 24 mil | 52 | 6 | 0.12 | 2 |
| TD00 · 30 mil | 13 | 2 | 0.15 | 2 |
| TD00 · seal-ΔP≈0 | 54 | 5 | 0.09 | 2 |
| TD01 · 12 mil | 66 | 6 | 0.09 | 2 |

The vaned campaign **dwells** on the near-vertical throttle line — 44 % of its rows, up to 15 per
speedline. The other seven builds put **1–4 points** there. Combined with §3(c) — measured top-band
collapse **18.44 %** vaned vs **1.0–3.6 %** elsewhere — this means:

**The rig does not exhibit the steep near-choke collapse on the non-vaned builds at all.** Two
readings are simultaneously true and **both must be stated wherever this finding is used**:

1. **The physics reading (supports the hypothesis):** a vaned diffuser has a **throat**; a vaneless
   diffuser does not. A throat that chokes is exactly the mechanism that would produce a steep
   downstream PR collapse on the vaned build and none on the others. The phenomenon being *absent*
   from the vaneless maps is what one would expect if the vaned diffuser causes it — this is the
   positive-direction corroboration of O1.
2. **The exposure reading (limits the hypothesis):** because the phenomenon is absent and the
   sampling is 4–15× thinner there, **the model's downstream physics is not being exercised in that
   regime on the non-vaned builds.** Their clean split index is therefore **"not tested there",
   not "handled correctly there".** An absence of failure in a regime that was barely visited is
   weak evidence, and it may not be quoted as if the model had been challenged and passed.

### 7.6 Different builds are different hardware

Beyond architecture and clearance, the eight builds differ in inlet (baseline metal inlet vs tduct
TD00/TD01), in seal-ΔP condition, and in the speeds actually run (70–105 % Nc vaned; 85–100 % BMI;
75–100 % tduct). The comparison is **across hardware**, not a controlled single-variable experiment,
in every direction except the clearance ladder — which is itself confounded per §7.2.

---

## 8. Direct answers to the questions asked

**Q: Is the "impeller right / stage wrong" split specific to the vaned build?**
**A: Yes — decisively, and by every metric.** Split index **6.51** vaned vs **0.96–1.15** on all
seven others; mean high-flow TPR70 departure **−22.85** points vaned vs **−1.85 … −6.26**; top-band
measured/model droop ratio **22.3** vaned vs **3.4–11.3**. There is no intermediate case and no
overlap.

**Q: Do the vaneless (BMI) and tduct builds agree at BOTH stations, and to what numerical level?**
**A: Yes, at both, with no downstream-specific deficit.** Vaneless BMI is tightest: **both channels
within ±3.50 points** across its whole settled map (TPR30 median +2.75 / IQR 1.30; TPR70 median
+1.76 / IQR 1.41). The four 12-mil tduct builds sit at TPR30 median **+1.09 … +1.29** and TPR70
median **+0.32 … +0.68**, IQRs **2.4–3.1**, split index **1.08–1.15**. Below φ = 0.95 the non-vaned
residual is **−3.45 … +3.50** (TPR30) and **−4.32 … +2.74** (TPR70), n = 344.

**Q: Does agreement degrade with clearance across the TD00 ladder?**
**A: Yes, monotonically, in both channels.** Whole map: **−2.81** (TPR30) / **−3.37** (TPR70) points
from 12 to 30 mil. Confound-removed (100 % Nc, matched flow): **−0.101 %/mil** (TPR30) and
**−0.108 %/mil** (TPR70), monotonic. **Consistent in sign and order with locked verdict D3** (model
clearance response ≈ 0.54× measured ⇒ expected residual drift ≈ −0.079 %/mil); **a different
estimator, not a re-derivation — D3 stands unchanged** (§6 box).

**Q: Where exactly does the model stop being trustworthy?**
**A: At three named boundaries.**
1. **φ ≳ 0.95 on the vaned build, at the stage channel only.** TPR70 median residual **−4.98**
   (0.95–0.98) then **−16.23** (φ ≥ 0.98), p5 **−37.25**, worst **−42.18** — while its **TPR30 stays
   at +1.59 to +2.69** through the same rows. This is locked outcome **O1**, reached from the
   positive side.
2. **φ → 1.00 on every build, at both channels.** Non-vaned TPR30 p5 **−8.46** and TPR70 p5
   **−9.04** in the top band; worst rows **−7.50 … −9.78**, all at 100 % Nc, φ = 1.000. Smaller than
   the vaned collapse by 4×, common-mode rather than downstream-only, but **not zero — "sound
   end-to-end" is not supported.**
3. **As clearance opens beyond 12 mil**, monotonically, at **≈ −0.10 %/mil** in both channels
   (§6) — the model under-penalises the gap, consistent with D3.

**Q: Is the maintainer's reading right?**
**A: Right about the split; partly right about "end-to-end"; and the boundary is better drawn in
flow than in architecture.** The observation that prompted this study is correct and important —
the seal-ΔP≈0 build *does* track at both TPR30 and TPR70, and the split *is* vaned-specific. Two
corrections: (i) the non-vaned builds are **not** clean across the whole map — they degrade to
**−6 to −9 points** at the high-flow edge, symmetrically at both stations, so the correct statement
is *"no downstream-specific deficit"*, not *"sound end-to-end"*; (ii) below φ = 0.95 **even the
vaned build's TPR70 sits inside the same ±4.4-point envelope as everything else** — architecture
determines what happens **above** φ ≈ 0.95, not whether the model works at all. And per §7.5 the
non-vaned builds are only thinly exposed to the regime where the vaned build fails, so their clean
result is **partly untested rather than wholly passed.**

---

## 9. What this does and does NOT change about the locked verdicts

**It CORROBORATES O1 from the positive direction.** O1's residual is localised downstream of the
impeller on the vaned build. This study shows that on **seven builds without a vaned diffuser the
downstream-specific deficit is absent** (split index 0.96–1.15 vs 6.51), which is what O1 predicts
if the vaned diffuser is where the residual lives. **Corroboration is not confirmation**, and per
§7.5 part of that absence is thin exposure rather than demonstrated success.

**It DEFINES an envelope** that Paper A and Paper B can state: a bounded region (below φ ≈ 0.95, all
eight builds, both channels, n = 407, residual within −4.32 … +4.12 points) inside which the
residual is small, and three named boundaries outside which it is not (§8).

**It CHANGES NOTHING ELSE. Specifically it does NOT:**

- **amend, soften, re-open or re-score any locked verdict.** O1 stands exactly as locked. The model
  **remains falsified on the map**; a bounded region of small residual is not a partial acquittal,
  and the falsification does not become weaker because the region where it does not bite has now
  been measured.
- **re-derive, refine or replace E-R13d's D3.** §6 is a different estimator, reported for direction
  and order only; D3's slope, its CIs and its clearance-loss-plus-leakage **SUM caveat** are
  untouched and still govern.
- **support any "the model is validated / matches / is vindicated" claim** — forbidden by FACT-BASE
  §3 and impossible here in any case, because **not one non-vaned row carries a published band**
  (§7.1). Every positive number is a bounded envelope statement.
- **constitute an independent result alongside findings 24/25.** This is the same downstream deficit
  seen from the positive side; it **corroborates and must not be added to them** (FACT-BASE §2a
  item 11).
- **break the three-machine confound.** All eight builds are HECC. Nothing here speaks to the
  Eckardt/HECC/CC3 sign split, which still needs a **fourth machine we do not hold**.
- **touch any coefficient, driver, test, or `turbodesign/`.** Nothing was fitted;
  `docs/DO-NOT-FIT.md` applies and was not approached. `git diff --stat turbodesign/` is empty.

---

## 10. Oracle cross-check (independent of the driver)

Two headline numbers were recomputed **by hand from the raw archive CSV and raw `results.jsonl`**,
using only Python's `csv` and `json` modules — **bypassing `hecc_build_envelope.py`,
`scorecard_data.build_cases`, `hecc_cases` and the decoder entirely**. Measured values were read
straight from the CSV `TPR30`/`TPR70` columns under a hand-applied `DFLAG == "1"` gate; model values
were recomputed straight from each record as `stage_states[0].P0 / stations.impeller_le.P0` (TPR30)
and `stage_PR` (TPR70).

**(a) TD00 · 12 mil · seal-ΔP≈0 — the maintainer's build** (`HECCtductData_TD00_12MilExitClearance_CLSDP0.csv`):

| quantity | oracle (hand) | driver | agree |
|---|---:|---:|:--:|
| n settled rows | 54 | 54 | ✅ |
| TPR30 median / IQR / worst | +1.29 / 2.86 / −8.34 | +1.29 / 2.86 / −8.34 | ✅ |
| TPR70 median / IQR / worst | +0.37 / 3.09 / −9.02 | +0.37 / 3.09 / −9.02 | ✅ |
| split index IQR70/30 | 1.08 | 1.08 | ✅ |

**(b) Vaned · 12 mil — the outlier** (`HECCvanedData_12MilExitClearance.csv`):

| quantity | oracle (hand) | driver | agree |
|---|---:|---:|:--:|
| n settled rows | 147 | 147 | ✅ |
| TPR30 median / IQR / worst | +2.43 / 2.17 / +4.12 | +2.43 / 2.17 / +4.12 | ✅ |
| TPR70 median / IQR / worst | −5.14 / 14.09 / −42.18 | −5.14 / 14.09 / −42.18 | ✅ |
| split index IQR70/30 | 6.51 | 6.51 | ✅ |
| worst TPR70 row | RDG 3693, Nc 104.9 %, ṁ_c 12.516 | RDG 3693, 105 %, 12.516 | ✅ |

**Both reproduce to the printed precision.** The split index — the number §3 and §8 rest on — is
confirmed independently of the whole scorecard code path.

---

## 11. Quantities that will need MACROS before Paper A may quote them

**BLOCKING, exactly as for findings 24/25.** Under the never-type-a-number rule this finding
contributes **no macros to `numbers.tex` yet**, and Paper A **may not state any number from it**
until the generator is extended and the guard re-run. Use `\TODOnum{...}` in the interim, never a
digit.

⚠️ **`my_scripts/paper_numbers_tex.py` and `docs/paper/tex/generated/numbers.tex` were NOT edited by
this study** — another agent is wiring findings 24/25 macros concurrently. This is a **request
list**, not a change.

Recommended quantities (suggested names indicative only):

| quantity | value source (driver key) | why Paper A needs it |
|---|---|---|
| split index, vaned | `builds[vaned_12mil].split_iqr` | §3(a) headline — the vaned-specific split |
| split index, non-vaned range | `builds[*].split_iqr` (min/max over the 7) | the contrast that makes it specific |
| mean TPR70 departure, vaned | `builds[vaned_12mil].departure_mean.TPR70` | §3(b) |
| mean TPR70 departure, non-vaned range | `builds[*].departure_mean.TPR70` | §3(b) |
| envelope bound below φ=0.95, all builds | `envelope_by_phi.below.all_builds.{TPR30,TPR70}.{min,max,median,n}` | **the envelope statement** — Paper B leads with this |
| envelope bound, non-vaned / vaned separately | `envelope_by_phi.below.{non_vaned,vaned}` | the architecture split inside the envelope |
| vaned TPR70 median in φ≥0.98 band, and p5 | `envelope_by_phi.bins.vaned[-1].TPR70.{median,p5}` | §8 boundary 1 |
| non-vaned TPR70 p5 in φ≥0.98 band | `envelope_by_phi.bins.non_vaned[-1].TPR70.p5` | §8 boundary 2 |
| vaneless BMI both-channel bound | `builds[vaneless_bmi_12mil].stats.{TPR30,TPR70}` | tightest build in the archive |
| seal-ΔP≈0 build medians/IQRs | `builds[td00_12mil_clsdp0].stats` | the build the maintainer inspected |
| clearance drift, matched | `clearance_ladder_matched.{TPR30,TPR70}_drift_pct_per_mil` | §6, alongside `\ERdSlopeRatio` |
| top-band exposure fractions | `edge_sampling[*].{n_top_band,frac_top_band}` | **§7.5 — must ship with any positive claim** |
| φ envelope boundary itself | `envelope_by_phi.phi_envelope` | shared with finding 24's onset |

**A macro for a positive number must not be wired without its caveat in prose** — specifically §7.1
(no published band) and §7.5 (thin exposure). A bounded envelope quoted without its bounds is the
failure mode this whole finding is written to prevent.

---

## 12. Artefacts

| file | what |
|---|---|
| `my_scripts/hecc_build_envelope.py` | the driver (new, self-contained; imports existing scripts as libraries, modifies none) |
| `docs/new-nasa-data/findings/26-exploratory-build-envelope.md` | this finding |

*(`my_scripts/` is git-excluded in this working tree via `.git/info/exclude`, exactly as
`hecc_map_anatomy.py` from finding 24 is. Committing the driver is the maintainer's call.)*

**Reproduce, never recall:**

```bash
uv run python my_scripts/hecc_build_envelope.py
```

**Nothing in `turbodesign/` was touched** (`git diff --stat turbodesign/` — empty). No coefficient,
no existing driver, no test, and no file under `docs/paper/` was modified.
