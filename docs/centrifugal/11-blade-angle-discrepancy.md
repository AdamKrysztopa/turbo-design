# 11 — The ~5° blade-angle discrepancy: RESOLVED by NASA's Figure 18

Date: 2026-07-11. Status: **CLOSED.** Cause identified, magnitude bounded, no tuning involved.

## Verdict in one paragraph

**Figure 18 of NASA/CR-2014-218114/REV1 (PDF page 36, report page 18) resolves it.** It is a
plot of exactly the disputed quantity — *blade angle β vs %M, at 0/25/50/75/100 % span, for the
final 30° backsweep impeller* — and it is legible and digitizable. It shows:

- Our **convention is correct** and our **leading-edge angles are correct**. Hypothesis (b),
  "NASA uses a different angle convention", is **REFUTED**.
- Our **trailing-edge angles are low by 2.7–4.8°**, and the cause is a **rounded-trailing-edge
  artefact in the camber construction**, not physics and not convention. Hypothesis (a) is
  **CONFIRMED and localised**: the corruption lives in the last ~10 % of meridional chord only.
- NASA's own prose band ("32° to 42°") is **confirmed by NASA's own figure** (31.3°–42.5°).
  The prose is right; our extraction was wrong at the TE.

## 1. The evidence: Figure 18, digitized

Rendered at 400 dpi (`pdftoppm -r 400 -f 36 -l 36`) and digitized by pixel-matching the five
curve colours against the plot's own gridlines (0–60°, gridline every 5°; 0–100 %M, gridline
every 5 %M). Calibration: 10.69 px/deg. Reading uncertainty **±0.5°**.

Axis labels, verbatim from the figure:
- y: `blade angle, beta (deg)` / `Beta (deg)`
- x: `% M (LE to TE)`
- legend: `Beta (axial) @ Span: 0.0000 … 1.0000`

`Beta (axial)` = angle **from the meridional/axial direction** — i.e. `tan β = r·dθ/dm`, the very
definition `my_scripts/extract_hecc_blade_angles.py` uses. Same convention. Confirmed at the
top of this section by the LE agreement below, which would be impossible under any other
convention.

| % span | **LE (0 %M), Fig 18** | LE, ours | Δ | **TE (100 %M), Fig 18** | TE, ours | Δ |
|---|---|---|---|---|---|---|
| 0 (hub) | **33.3** | 31.5 | −1.8 | **31.3** | 28.6 | **−2.7** |
| 25 | **38.5** | 36.4 (sec 3 = 20 %) | −2.1 | **32.9** | 30.7 | **−2.2** |
| 50 | **44.0** | 43.9 | −0.1 | **35.2** | 32.8 | **−2.4** |
| 75 | **49.8** | 50.7 (sec 9 = 80 %) | +0.9 | **38.2** | 35.1 | **−3.1** |
| 100 (shroud) | **56.6** | 55.2 | −1.4 | **42.5** | 37.7 | **−4.8** |

(Appendix C tabulates 11 sections at 10 % span steps; Fig 18 plots 25 % steps, so the 25 % and
75 % rows compare against our 20 % and 80 % sections — which explains most of their residual.)

Fig 18's TE band **31.3 → 42.5°** rounds to NASA's prose **"32° to 42°"**. The prose and the
figure agree with each other. Our extraction disagrees with both, at the TE only.

Cross-check on the right-hand (CC3) panel of the same figure: its TE converges to **≈47°** at all
spans, matching Medic's prose ("approximately 47°") and *not* Kulkarni's Table 1 (50°). So the
3° CC3 inconsistency is between two NASA *documents*; Medic's text and Medic's figure are
self-consistent. It is not evidence of a convention problem.

## 2. The cause: the trailing edge is ROUNDED, and the camber line rolls over inside the fillet

Figure 17 of the same report states the final impeller has a **rounded trailing edge** (the
parent B20 had a constant-radius TE). Appendix C tabulates the **as-built surface loop**, which
therefore *wraps around that fillet*: the loop very nearly closes (endpoint gap in r·θ is
0.024 in at hub, 0.0004 in at shroud), and the point spacing collapses geometrically over the
last ~10 points (dm: 0.13 → 0.005 in).

Consequence — the per-surface angle diverges violently inside the fillet (section 11, shroud):

| surface | 94 %m | 96 %m | 98 %m | 99.5 %m |
|---|---|---|---|---|
| A | 35.8 | 35.1 | 32.4 | 3.1 |
| B | 36.9 | 34.6 | 31.8 | 62.9 |

One surface's angle collapses toward 0°, the other toward 90°, exactly as points wrap a round
cap. The mean-of-surfaces camber inherits a **roll-over**: it peaks and then falls back.

Camber β(%M), ours vs Fig 18 — full chord:

```
span 100% (shroud)
  %M     0    10    20    30    40    50    60    70    80    85    90    95   100
  NASA 56.6  50.6  43.1  35.2  27.6  22.7  (min~65%)  23.8   --   32.5  35.7  39.0  42.5
  ours 55.6  49.2  43.5  36.9  27.9  20.3  19.7  24.6  32.4  35.7  37.3  36.2  28.7
                                                              ^^^^ peak, then COLLAPSE

span 0% (hub)
  %M     0    10    20    30    40    50    80    85    90    95   100
  NASA 33.3  22.4  14.0   --    --   11.1  23.0  25.1   --    --   31.3
  ours 34.1  22.2  14.7  10.3   8.8  10.6  24.5  26.1  27.1  27.6  26.4
                                                        ^^^^ peak, then COLLAPSE
```

**The front 45–85 % of the camber agrees with NASA to ~1°, at every span — including the
location and depth of the β minimum.** The extraction machinery is sound. Only the aft fillet
region is corrupted.

The script then makes the corruption fatal: `_beta_extrapolated` fits β over
`FIT_LO..FIT_HI = 5 %..15 %` of chord **measured back from the TE**, i.e. **85–95 %M** — which is
*inside* the rolled-over zone (`my_scripts/extract_hecc_blade_angles.py:122, 233-250, 265-266`).
It therefore extrapolates from the artefact's plateau, and returns the plateau value. That is
the entire 2.7–4.8° deficit.

Note the deficit **grows toward the shroud** (2.7° → 4.8°) because β(m) is steeper near the TE
there (0.70 °/%M at shroud vs 0.41 °/%M at hub) — a slope-times-lag signature, which is what a
truncated/roll-over fit produces, and which no *uniform* convention offset could produce.

Moving the fit window clear of the fillet (65–88 %M) recovers the hub exactly and overshoots the
shroud, because a straight line no longer describes β(m) over so long a lever arm:

| span | current window (85–95 %M) | repaired (65–88 %M) | repaired (75–88 %M) | **Fig 18** |
|---|---|---|---|---|
| 0 % | 28.6 | 32.8 | 31.5 | **31.3** |
| 50 % | 32.7 | 38.0 | 37.5 | **35.2** |
| 100 % | 37.5 | 46.4 | 45.7 | **42.5** |

So a *repaired* extraction is good to ~±3°, no better. **Use Figure 18's digitized values
directly** — they are NASA's own plot of the geometry, and are good to ±0.5°.

## 3. The convention hypotheses, tested numerically and refuted

Every alternative definition was evaluated on the same camber at 85 %M (clear of the fillet):

| definition | hub | 50 % | shroud | verdict |
|---|---|---|---|---|
| `tan β = r·dθ/dm` (ours, and Fig 18's) | 26.1 | 30.1 | 35.7 | — |
| `tan β = d(rθ)/dm` (naive column derivative) | 54.0 | 55.3 | 57.1 | **+25 to +28°**, not +5 |
| `tan β = d(rθ)/dr` (r–rθ plane, x ignored) | 54.1 | 55.5 | 57.8 | **+25 to +28°**, not +5 |
| angle from tangential (90 − β) | 63.9 | 59.9 | 54.3 | inverts the spanwise trend — no |
| angle on the blade SURFACE, not camber | ±diverges at the fillet (see §2) | | | no coherent offset |

None produces a uniform +5°. And the decisive point: **any convention change would move the LE
angle too**, by a comparable amount. The LE agrees to ~1°. Convention is not the issue.

**Lean (Table 2: TE lean −29°) is irrelevant here.** Figure 18 plots β *at constant % span*, on
the stream surface — exactly as we do. Lean tilts the spanwise stacking line in the θ–x plane;
it does not change the blade angle measured within a stream surface. The two quantities are
apples to apples. (Lean would matter only if NASA had quoted an angle measured in a plane normal
to the axis, and Figure 18 shows it did not.)

## 4. Numbers the model should use

Trailing-edge metal angle (from meridional), from Figure 18:

| % span | 0 | 25 | 50 | 75 | 100 |
|---|---|---|---|---|---|
| β₂b (deg) | 31.3 | 32.9 | 35.2 | 38.2 | 42.5 |

At a radial TE the exit area element is `dA = 2πr·dx` with r constant, so the **area-average is
the plain span-average = 36.0°**. (Mass-weighting shifts it up a little if the shroud carries
more flux.)

- Previously derived (corrupted) span-average: **32.95°** → too low by **3.0°**.
- Value currently hard-coded: `backsweep_deg = -37.5` (taken as the midpoint of the prose band,
  not from geometry — see `docs/centrifugal/06-fix-plan.md`). It happens to sit **1.5° above**
  the Figure-18 area-average. It was never geometrically justified; it is now bounded.
- **Recommended: β₂b = −36.0°**, provenance = NASA Fig 18 digitized, ±0.5° reading + ~1° for the
  span-weighting choice.

Work impact: with `Vθ₂ = σ·U₂ + Cm₂·tan β₂b`, the 3.0° correction from 32.95° to 36.0° moves
Δh_Euler by roughly **3–4 %** in the direction of *more* work — i.e. the previously-noted 4 %
work error was real and this closes it. The residual uncertainty is now ~1.5° ⇒ **≲2 % work**,
which is the floor set by the span-weighting question, not by the geometry.

## 5. What this does NOT fix — the design incidence stands

The LE angles are **confirmed by NASA's own plot to within ~1.5°** (and Fig 18's LE values are
*higher* than ours by 0.1–2.1°, which would *reduce* the positive incidence by at most ~1.5°).

So the finding that **the design point sits at ~+8° positive incidence, and the incidence-loss
minimum lands ~22 % above design mass flow, is NOT a geometry-extraction error.** It survives.
Combined with the already-refuted inlet-blockage explanation (**24 % blockage would be needed**;
⚠️ the *"real inducers run 2–8 %"* comparator once cited here is **UNCITED FOLKLORE and is STRUCK** —
no sourced replacement exists), roughly **6–7° of one-signed positive incidence remains unexplained**
and must be sought in the LE velocity triangle or in the incidence model's β_opt (Conrad's
correlation currently collapses to identity because LE blade thickness t₁ = 0), **not** in the
blade coordinates. That is now the last open item, and it is a *loss-model* question, not a
*geometry* question.

## 6. Reproducibility

- Figure: `research/papers/medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf`, **PDF page 36** (printed
  page 18). Render: `pdftoppm -r 400 -f 36 -l 36 -png <pdf> fig18`.
- Appendix A tabulates data for many figures (Tables A.1–A.20) but **not** Figure 18 — verified.
  Digitization from the raster is the only route, and it is sufficient.
- The B30 β-plot axes in the 400 dpi render: left axis x = 570.5 px (0 %M), x = 1563 px (100 %M);
  β = 0 at y = 1933 px, 10.69 px/deg.
- Nothing in `turbodesign/` was touched. No coefficient was tuned. The corrected β₂b comes from a
  NASA figure, not from a fit to performance data.
