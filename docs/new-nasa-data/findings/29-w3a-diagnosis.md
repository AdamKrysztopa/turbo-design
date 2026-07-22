# 29 — W3a A0 · the 70 % speedline anatomy, promoted to a tracked instrument

> ## ⚠️ EVERY NUMBER BELOW IS **PRE-F1**. THE DIFFUSER COLUMNS ARE SUPERSEDED.
> This run predates W3c F1 (`f0c8618`), which corrected the vaned-diffuser chord from the
> MERIDIONAL extent (0.053264 m, exactly `r4 − r3`) to the TRUE 3-D camberline arc
> (0.128920 m). Solidity went 0.5957 → 1.4419, so two quantities printed throughout this
> document **moved and are no longer the model's values**:
>
> | quantity | printed here (pre-F1) | current (generated macro) |
> |---|---|---|
> | `VanedDiffuser_exit` flow angle | 46.445° on all 14 rows | `\DiffExitAngle` |
> | Lieblein `Df` across the line | 1.1265 → 0.9963 | `\DfDiffuserLo` – `\DfDiffuserHi` |
>
> They are **kept** because this document is the record of what the instrument showed on that
> day, and the *findings* it supports — the angle is FLOW-INDEPENDENT (M2), and `Df` runs the
> whole line outside Lieblein's fitted ≈0.6 (M5) — **both survive F1**; only the magnitudes
> moved. **Do not copy either number forward.** In `docs/paper/` cite only the macros.
> The current values live in `docs/paper/tex/generated/numbers.tex`; the post-F1 restatement
> is `findings/32-w3c-bakeoff.md` §"macro debt".

> ## 🟡 EXPLORATORY — **NOT PRE-REGISTERED.**
> The W3a pre-registration (`plans/_executed/27-w3a-diffuser-and-choke.md` §3) is **NOT SIGNED**, and
> A0 is deliberately un-pre-registered on the P2a precedent: *"P2a builds the instrument.
> Running it against the archive as evidence is P3, and P3 is gated on a prereg."*
> **Everything below therefore wears this banner** — in the abstract and at the section
> opener of any document that quotes it, never in a footnote.
>
> It scores **no** pre-registration, adopts **nothing**, changes **no** coefficient, and
> touches **no** library code (`git diff --stat turbodesign/` is empty). `docs/DO-NOT-FIT.md`
> applies in full.
>
> **§0.1 of the plan binds this document:** nothing here can say "the model is validated",
> and nothing here relocates, sharpens or retracts **O1** — that is A3's job, after signing.

**Date:** 2026-07-22. **Build:** HECC vaned, 12 mil exit clearance (`vaned`), 70 % Nc,
14 settled (`DFLAG=1`) rows spanning **both campaigns** (`UFLAG=0`: 9 rows, `UFLAG=1`: 5 rows).

**Reproduce — every number in this file comes from this one command:**

```bash
uv run python my_scripts/speedline_anatomy.py --speed 0.70
uv run pytest tests/validation/test_speedline_anatomy.py -q     # 17 passed
```

---

## 0. Why this document replaces something

The mechanisms M1–M5 that motivate the whole W3a wave came from an **untracked scratchpad
run**. Under this project's rules that is not evidence: a diagnosis that cannot be
regenerated cannot be checked, and cannot be shown to have stopped being true. Task A0.1
promoted that run into `my_scripts/speedline_anatomy.py` (tracked) with
`tests/validation/test_speedline_anatomy.py` (tracked guard, written **before** the driver
and watched to fail with `ModuleNotFoundError`).

> ### 🛑 THE DRIVER RECORDS. IT DOES NOT DECIDE.
> It contains no threshold, no acceptance band and no verdict (plan **[2a]**);
> `test_ledger_carries_no_verdict` enforces that on the dataclasses themselves. The
> adjudication in §3 below is made **here**, in prose, against numbers the driver printed —
> so that it is visible and arguable rather than compiled in.

---

## 1. What "the ledger closes" means here, and what it is worth

Per-component mechanism decomposition has two provenances, and they are **labelled**,
because one is evidence and the other is bookkeeping:

| basis | components | what it is |
|---|---|---|
| `recomputed` | **`VanedDiffuser`, `ExitGuideVanes`** | mechanisms recomputed by calling the component's own `incidence_loss` / `friction_loss` / `loading_loss` / `_choke_loss`, and the component's fixed-point loop **mirrored** so the ledger must land on the solver's exit `P0`. **This is the load-bearing check.** |
| `definitional` | `VanelessSpace`, `RadialToAxialBend` | ONE mechanism (wall friction), so there is nothing to separate: the dh is the inversion of the solver's own P0 drop and its closure is an **identity, not a test**. Said plainly so nobody reads it as corroboration. |
| `solver` | `Impeller` | already split by `EvaluatedLosses`; copied, never re-derived. |

`test_closure_is_not_vacuous` fails if the two cascade rows ever stop being `recomputed`.

### ⚠️ Closure is asserted on `P0`, NOT on an inverted `Δh` — a deviation from the plan's wording, stated

Plan A0.1 Step 1(c) asks that the per-mechanism `Δh` reconcile to the solver's total to
`1e-9` relative. **That is unreachable, for a reason that is a property of the solver, not
of the ledger.** The cascade rows converge `P0` with an under-relaxed fixed point whose
break test is `|ΔP0| < 1e-8·P0` (`diffusion.py:798`, `:922`), so the relation
`P0_out = P0_in·exp(−(Δh/T)/R)` holds at the returned state only to ~`1e-8` in `P0`, i.e.
~`1e-7` in an inverted `Δh`. Chasing `1e-9` there would mean quoting the **ledger's** fixed
point in place of the **solver's** — which is re-deriving, exactly what the plan forbids.

So closure is asserted on the quantity the solver actually returns. It is **stricter**, and
the inverted-`Δh` residual is recorded beside it rather than hidden — table F:

| component | basis | max abs rel error, `P0` | max abs rel error, inverted `Δh` |
|---|---|---|---|
| `Impeller` | `solver` | **1.067e-15** | — |
| `VanelessSpace` | `definitional` | 0.000e+00 | 0.000e+00 |
| **`VanedDiffuser`** | **`recomputed`** | **0.000e+00** | 1.650e-07 |
| `RadialToAxialBend` | `definitional` | 0.000e+00 | 0.000e+00 |
| **`ExitGuideVanes`** | **`recomputed`** | **0.000e+00** | 7.606e-06 |

The two cascade rows reproduce the solver's exit `P0` **bit-for-bit**, from independently
recomputed mechanisms. The `Δh` column is the measurement that justified moving the
assertion: it is 1.7e-7 and 7.6e-6, both far above `1e-9`, and both are the solver's
convergence residual.

---

## 2. The instrument's output, verbatim

```

config family: VANED   (never pooled -- plan [2b])
rows: 14   DFLAG values: ['1']
campaigns (UFLAG -- the CAMPAIGN label, not a settling flag): {'0': 9, '1': 5}

-- A. per-row map coordinates and stage channels ------------------------------
   RDG UFLAG   mdot_c    phi   TPR30m   TPR30M   TPR70m   TPR70M   sigma
  3862     0   2.1720  0.756   2.5182   2.4860   2.3729   2.3793  0.9066
  3859     0   2.2072  0.768   2.5086   2.4794   2.3684   2.3736  0.9066
  3856     0   2.2465  0.782   2.5038   2.4765   2.3691   2.3713  0.9066
  3852     0   2.2823  0.794   2.5020   2.4738   2.3691   2.3692  0.9066
  3850     0   2.3208  0.808   2.5055   2.4715   2.3697   2.3674  0.9066
  8684     1   2.4011  0.836   2.5123   2.4562   2.3658   2.3542  0.9066
  3846     0   2.5103  0.874   2.5173   2.4522   2.3472   2.3513  0.9066
  8682     1   2.6240  0.913   2.4994   2.4298   2.2950   2.3315  0.9066
  8681     1   2.6784  0.932   2.4936   2.4241   2.2689   2.3266  0.9066
  8679     1   2.7536  0.958   2.4820   2.4151   2.1966   2.3187  0.9066
  3843     0   2.7936  0.972   2.4909   2.4239   2.1802   2.3241  0.9066
  3842     0   2.8304  0.985   2.4753   2.4149   2.1110   2.3103  0.9066
  3841     0   2.8729  1.000   2.4565   2.4059   2.0007   2.2940  0.9066
  8676     1   2.8730  1.000   2.4467   2.4017   1.9020   2.2891  0.9066

-- B. per-component internal dh [J/kg], across the flow sweep ------------
   RDG    phi       Impeller  VanelessSpace  VanedDiffuser RadialToAxialB ExitGuideVanes
  3862  0.756         5283.4         1207.0         4695.2           67.7          128.5
  3859  0.768         5194.2         1180.6         4643.1           69.8          132.6
  3856  0.782         5116.5         1156.3         4600.8           72.1          137.1
  3852  0.794         5042.2         1134.8         4562.6           74.2          141.2
  3850  0.808         4965.8         1113.1         4524.4           76.5          145.8
  8684  0.836         4788.2         1060.5         4415.4           82.0          156.4
  3846  0.874         4628.7         1009.1         4328.5           89.2          170.4
  8682  0.913         4415.7          945.4         4191.7           98.0          187.7
  8681  0.932         4335.3          920.9         4145.6          102.2          196.0
  8679  0.958         4230.8          888.0         4083.0          108.3          208.0
  3843  0.972         4211.8          881.5         4214.8          111.1          213.5
  3842  0.985         4148.7          863.0         4432.7          115.0          221.3
  3841  1.000         4096.6          843.4         4771.4          119.8          230.9
  8676  1.000         4080.6          840.3         4809.2          120.2          231.6

-- B'. how each mechanism MOVES across the sweep -------------------------
   lo/hi = value at the lowest/highest corrected flow; min at phi = where the
   term bottoms out. A term whose lo > hi runs BACKWARDS against flow.
         component      mechanism         lo         hi      hi-lo        min  min@phi  hi/min-1 %
          Impeller ImpellerIncide      553.4      223.3     -330.1      223.3    1.000        0.00
          Impeller ImpellerBladeL     1787.6     1161.3     -626.3     1161.3    1.000        0.00
          Impeller ImpellerSkinFr     1608.2     1895.2      287.1     1608.2    0.756       17.85
          Impeller ImpellerCleara      395.8      416.6       20.8      388.0    0.808        7.36
          Impeller ImpellerMixing        0.2        0.4        0.2        0.2    0.756      105.25
          Impeller ImpellerChokeA        0.0        0.0        0.0        0.0    0.756         nan
          Impeller ImpellerEntran      938.4      383.8     -554.5      383.8    1.000        0.00
          Impeller ImpellerDiscFr      917.6      683.3     -234.3      683.3    1.000        0.00
          Impeller ImpellerRecirc     8101.9     1147.0    -6954.9     1147.0    1.000        0.00
          Impeller ImpellerLeakag      492.7      456.0      -36.7      447.5    0.985        1.90
     VanelessSpace  wall_friction     1207.0      840.3     -366.7      840.3    1.000        0.00
     VanedDiffuser      incidence       48.3      327.4      279.1       48.3    0.756      577.98
     VanedDiffuser       friction      593.5      647.0       53.5      593.5    0.756        9.01
     VanedDiffuser  blade_loading     4053.4     3003.5    -1049.9     3003.5    1.000        0.00
     VanedDiffuser    choke_onset        0.0      831.2      831.2        0.0    0.756         nan
 RadialToAxialBend  wall_friction       67.7      120.2       52.6       67.7    0.756       77.68
    ExitGuideVanes      incidence       10.1       18.2        8.1       10.1    0.756       80.27
    ExitGuideVanes       friction       92.7      166.6       73.8       92.7    0.756       79.61
    ExitGuideVanes  blade_loading       25.7       46.8       21.2       25.7    0.756       82.48
          Impeller = INTERNAL SUM     5283.4     4080.6    -1202.8     4080.6    1.000        0.00
     VanelessSpace = INTERNAL SUM     1207.0      840.3     -366.7      840.3    1.000        0.00
     VanedDiffuser = INTERNAL SUM     4695.2     4809.2      114.0     4083.0    0.958       17.79
 RadialToAxialBend = INTERNAL SUM       67.7      120.2       52.6       67.7    0.756       77.68
    ExitGuideVanes = INTERNAL SUM      128.5      231.6      103.1      128.5    0.756       80.23

-- C. VanedDiffuser mechanism split [J/kg] ------------------------------
   RDG    phi     incidence      friction blade_loading   choke_onset
  3862  0.756          48.3         593.5        4053.4           0.0
  3859  0.768          56.4         595.0        3991.8           0.0
  3856  0.782          65.3         597.7        3937.8           0.0
  3852  0.794          74.2         600.1        3888.3           0.0
  3850  0.808          84.2         602.9        3837.3           0.0
  8684  0.836         110.1         607.0        3698.2           0.0
  3846  0.874         146.4         616.4        3565.6           0.0
  8682  0.913         197.1         623.3        3371.3           0.0
  8681  0.932         222.3         627.8        3295.6           0.0
  8679  0.958         260.4         634.0        3188.6           0.0
  3843  0.972         275.4         640.1        3171.5         127.8
  3842  0.985         298.2         643.2        3098.8         392.5
  3841  1.000         325.1         647.6        3018.2         780.6
  8676  1.000         327.4         647.0        3003.5         831.2

-- D. exit FLOW angle vs TE METAL angle [deg] ----------------------------
   RDG    phi        impeller_le        impeller_te VanelessSpace_exit VanedDiffuser_exit RadialToAxialBend_ ExitGuideVanes_exi
  3862  0.756     0.000/   45.46    77.795/  -36.00    76.763/       -    46.445/   36.71    42.433/       -    11.608/    3.20
  3859  0.768     0.000/   45.46    77.553/  -36.00    76.525/       -    46.445/   36.71    42.433/       -    11.608/    3.20
  3856  0.782     0.000/   45.46    77.305/  -36.00    76.281/       -    46.445/   36.71    42.433/       -    11.608/    3.20
  3852  0.794     0.000/   45.46    77.078/  -36.00    76.057/       -    46.445/   36.71    42.433/       -    11.608/    3.20
  3850  0.808     0.000/   45.46    76.838/  -36.00    75.818/       -    46.445/   36.71    42.433/       -    11.608/    3.20
  8684  0.836     0.000/   45.46    76.268/  -36.00    75.246/       -    46.445/   36.71    42.432/       -    11.608/    3.20
  3846  0.874     0.000/   45.46    75.590/  -36.00    74.563/       -    46.445/   36.71    42.432/       -    11.608/    3.20
  8682  0.913     0.000/   45.46    74.750/  -36.00    73.707/       -    46.445/   36.71    42.432/       -    11.608/    3.20
  8681  0.932     0.000/   45.46    74.379/  -36.00    73.327/       -    46.445/   36.71    42.431/       -    11.608/    3.20
  8679  0.958     0.000/   45.46    73.853/  -36.00    72.787/       -    46.445/   36.71    42.431/       -    11.608/    3.20
  3843  0.972     0.000/   45.46    73.675/  -36.00    72.607/       -    46.445/   36.71    42.431/       -    11.608/    3.20
  3842  0.985     0.000/   45.46    73.380/  -36.00    72.302/       -    46.445/   36.71    42.431/       -    11.608/    3.20
  3841  1.000     0.000/   45.46    73.048/  -36.00    71.959/       -    46.445/   36.71    42.431/       -    11.608/    3.20
  8676  1.000     0.000/   45.46    73.013/  -36.00    71.922/       -    46.445/   36.71    42.431/       -    11.608/    3.20

-- E'. mechanism INPUTS (Df, incidence angle, choke onset x) -------------
   RDG    phi diffusion_fac incidence_deg diffuser_inle diffuser_exit A_th_over_A_s choke_onset_x choke_linear_ choke_power_t choke_x_parit solidity_load diffusion_fac incidence_deg   egv_inlet_V
  3862  0.756        1.1265       -2.8772      252.7560       60.1097        1.4196       -3.1960        0.0000        0.0000        0.6070        1.0995        0.3851       -5.6669       58.8243
  3859  0.768        1.1203       -3.1154      252.2005       61.0583        1.3954       -2.9544        0.0000        0.0000        0.6070        1.0995        0.3852       -5.6670       59.7528
  3856  0.782        1.1141       -3.3588      251.8871       62.0732        1.3711       -2.7113        0.0000        0.0000        0.6070        1.0995        0.3853       -5.6671       60.7461
  3852  0.794        1.1084       -3.5831      251.5940       63.0070        1.3496       -2.4957        0.0000        0.0000        0.6070        1.0995        0.3854       -5.6672       61.6601
  3850  0.808        1.1023       -3.8217      251.3259       64.0078        1.3273       -2.2735        0.0000        0.0000        0.6070        1.0995        0.3855       -5.6673       62.6396
  8684  0.836        1.0874       -4.3936      250.1142       66.2927        1.2785       -1.7848        0.0000        0.0000        0.6070        1.0995        0.3858       -5.6676       64.8760
  3846  0.874        1.0697       -5.0770      249.6347       69.2087        1.2232       -1.2319        0.0000        0.0000        0.6070        1.0995        0.3861       -5.6679       67.7301
  8682  0.913        1.0471       -5.9332      247.9881       72.6319        1.1629       -0.6290        0.0000        0.0000        0.6070        1.0995        0.3866       -5.6684       71.0807
  8681  0.932        1.0371       -6.3129      247.5529       74.2078        1.1377       -0.3768        0.0000        0.0000        0.6070        1.0995        0.3868       -5.6686       72.6232
  8679  0.958        1.0228       -6.8533      246.9087       76.4402        1.1039       -0.0385        0.0000        0.0000        0.6070        1.0995        0.3871       -5.6689       74.8084
  3843  0.972        1.0178       -7.0330      247.4483       77.4519        1.0916        0.0835        0.0042        0.0000        0.6070        1.0995        0.3872       -5.6690       75.7987
  3842  0.985        1.0085       -7.3377      246.8470       78.8533        1.0744        0.2562        0.0128        0.0001        0.6070        1.0995        0.3874       -5.6692       77.1704
  3841  1.000        0.9976       -7.6811      246.2759       80.5328        1.0555        0.4453        0.0223        0.0035        0.6070        1.0995        0.3876       -5.6694       78.8144
  8676  1.000        0.9963       -7.7176      245.9969       80.6653        1.0539        0.4610        0.0230        0.0044        0.6070        1.0995        0.3876       -5.6694       78.9441

-- E. choke margin mdot/mdot_choke, per candidate element ----------------
   RDG    phi VanelessSpace exit ann VanedDiffuser exit ann VanedDiffuser geometri RadialToAxialBend exit ExitGuideVanes annulus
  3862  0.756                 0.2569                 0.2486                 0.7044                 0.1884                 0.1913
  3859  0.768                 0.2612                 0.2529                 0.7166                 0.1916                 0.1946
  3856  0.782                 0.2657                 0.2574                 0.7293                 0.1950                 0.1980
  3852  0.794                 0.2699                 0.2615                 0.7410                 0.1981                 0.2011
  3850  0.808                 0.2743                 0.2659                 0.7534                 0.2015                 0.2044
  8684  0.836                 0.2842                 0.2761                 0.7822                 0.2091                 0.2121
  3846  0.874                 0.2968                 0.2885                 0.8175                 0.2186                 0.2215
  8682  0.913                 0.3111                 0.3035                 0.8599                 0.2299                 0.2328
  8681  0.932                 0.3177                 0.3102                 0.8790                 0.2350                 0.2379
  8679  0.958                 0.3269                 0.3197                 0.9059                 0.2422                 0.2451
  3843  0.972                 0.3307                 0.3233                 0.9160                 0.2453                 0.2481
  3842  0.985                 0.3355                 0.3285                 0.9308                 0.2499                 0.2526
  3841  1.000                 0.3411                 0.3344                 0.9474                 0.2553                 0.2580
  8676  1.000                 0.3414                 0.3349                 0.9489                 0.2558                 0.2585

-- F. ledger closure (P0), and the inverted-dh residual beside it --------
           component          basis   max |rel P0|   max |rel dh|
            Impeller         solver      1.067e-15              -
       VanelessSpace   definitional      0.000e+00      0.000e+00
       VanedDiffuser     recomputed      0.000e+00      1.650e-07
   RadialToAxialBend   definitional      0.000e+00      0.000e+00
      ExitGuideVanes     recomputed      0.000e+00      7.606e-06

-- G. CROSS-CAMPAIGN matched pairs (plan A0.1 Step 6) --------------------
   rows within 1e-03 relative corrected flow of each other but in
   DIFFERENT campaigns. BOTH are quoted, segmented. A residual quoted across
   an 18-month rebuild is not a residual. (The match tolerance is a stated
   selection knob, not a fitted one, and it decides nothing.)

   RDG UFLAG   mdot_c  TPR70 meas  TPR70 model  TPR30 meas  TPR30 model
  3841     0   2.8729      2.0007       2.2940      2.4565       2.4059
  8676     1   2.8730      1.9020       2.2891      2.4467       2.4017
       campaign spread, TPR70 measured: 0.0987 absolute = 4.94 %
       campaign spread, TPR30 measured: 0.0098 absolute = 0.40 %


NOTES
  - inducer-throat capacity is NOT recorded here: it is a relative-frame quantity (CLAUDE.md rule 2) and belongs to Task A4.3, with its own frame-swap test.

This driver RECORDS. It contains no threshold and no verdict (plan [2a]).
```

---

## 3. A0.2 — M1 … M5, confirmed or refuted **from the tracked ledger**

### M1 — "the dominant diffuser loss runs backwards … ⇒ whole diffuser loss flat" — 🟡 **PARTIAL, and its load-bearing clause is REFUTED**

| sub-claim | verdict | the numbers (table B′, E′) |
|---|---|---|
| blade loading is the **dominant** diffuser term | ✅ CONFIRMED | 4053.4 J/kg of a 4695.2 J/kg diffuser total at φ = 0.756 |
| `V₃` pinned, `V₄` rising | ✅ CONFIRMED | `diffuser_inlet_V` 252.756 → 245.997 m/s; `diffuser_exit_V` 60.110 → 80.665 m/s |
| blade loading **falls as flow rises** | ✅ CONFIRMED | 4053.4 → 3003.5 J/kg, **−1049.9**, monotone; `Df` 1.1265 → 0.9963 |
| its decline **cancels the terms that grow** | ✅ CONFIRMED | the parts move by −1049.9, +279.1, +53.5, +831.2 J/kg; the **sum** moves by **+114.0** |
| ⇒ **"whole diffuser loss flat across the sweep"** | ❌ **REFUTED** | the diffuser internal sum is **not flat and not monotone**: 4695.2 → **minimum 4083.0 at φ = 0.958** → 4809.2, i.e. it **rises 17.79 %** off its own minimum over the top 4.2 % of flow |

> ### 🛑 M1's STRUCTURAL CLAIM IS REFUTED, AND IT IS A PRE-COMMITTED STOP
> Plan §1's ⚠️ box states M1+M2 as: *"the modelled vaned diffuser has **no flow-responsive
> degree of freedom that grows toward choke**."* **The ledger refutes that.** Two do:
> `choke_onset` **0.0 → 831.2 J/kg** (17.3 % of the diffuser loss at the last row) and
> `incidence` **48.3 → 327.4 J/kg** (+577.98 % over its own minimum). The diffuser's total
> internal loss **does** grow toward choke, by **+17.79 %** off its minimum.
>
> What survives is the weaker, still-interesting statement: **the growth is real but small**
> against the measured collapse. Plan A0.2: *"If M1 or M2 is refuted, STOP and re-plan.
> They are the structural premise of A3."* **A1 has not been started.**

### M2 — "the diffuser exit angle is frozen" — ✅ **CONFIRMED, exactly**

Table D: `VanedDiffuser_exit` flow angle is **46.445°** on **all 14 rows**, to the printed
precision, while the corrected flow moves 2.1720 → 2.8730 kg/s and the diffuser **inlet**
angle moves 76.763° → 71.922°. `solidity_loading` is likewise constant at 1.0995 (geometry
only). The EGV exit is frozen the same way, at 11.608°. `_Cascade.exit_flow_angle_deg`
(`diffusion.py:412`) is metal angle + Carter's δ — **no flow dependence** — and the freeze
propagates downstream exactly as M2 says.

### M3 — "the choke-onset term fires but stays linear" — ✅ **CONFIRMED**

`x = 10·(1.1 − A_th/A*)` is **negative over the first 10 rows** (−3.1960 at φ = 0.756),
crosses zero between φ = 0.958 (`x` = −0.0385) and φ = 0.972 (`x` = +0.0835), and reaches a
maximum of **+0.4610** at φ = 1.000. Parity between the linear and 7th-power branches is at
`x` = **0.6070**, which the 70 % line **never reaches**. At the top row the linear term is
**0.0230** against the power term **0.0044** — the linear branch still dominates by 5.2×.

⚠️ **But "stays linear" must not be read as "stays negligible."** The term reaches
**831.2 J/kg**, the single largest *growth* of any diffuser mechanism across the sweep
(+831.2, against incidence's +279.1). M3 is confirmed about the *branch*; it is the reason
M1's "flat" clause fails.

### M4 — "LE incidence responds, but incidence stays small" — ✅ **CONFIRMED** (with one clause untested)

The diffuser LE incidence angle moves **−2.8772° → −7.7176°** (a 4.84° swing, monotone), so
the row **does** respond; the loss rises 48.3 → 327.4 J/kg. Against blade loading's
3003.5 J/kg at the same row it remains **small** — 6.8 % of the diffuser's internal sum.

❌ **The clause "cannot carry the droop *at any coefficient*" is NOT tested here and must not
be quoted as if it were.** It is a counterfactual about `f_inc`, and testing it means moving
a coefficient — forbidden in A0…A4 (plan, box above §0.1).

### M5 — "`Df ≈ 1` across the 70 % line, outside Lieblein's fitted range" — ✅ **CONFIRMED**

`Df` spans **1.1265 → 0.9963** across the 14 rows; **12 of 14 rows sit above `Df` = 1.0**,
and the lowest value on the line is 0.9963. Lieblein's fitted range ends near `Df` ≈ 0.6
(`diffusion.py:428`), so the **entire** 70 % speedline runs at ≥ 1.66× the fitted limit.
Per `docs/DO-NOT-FIT.md` rule 7 this is **an error, not an extrapolation** — a *stated-limit*
problem, not a coefficient problem, and the blade-loading loss's magnitude **and the sign of
its derivative** are both unwarranted there.

### Re-check demanded by A0.2: finding 25 §6 item 5, "the choke term runs backwards", at 70 %

**It does not reverse, and nothing needs striking — the two statements are derivatives with
respect to different variables.** Finding 25 measured `A_th/A*` **across speedlines**, at each
line's highest-flow row: 1.054 (70 %) → 1.112 (105 %), so `x` falls with **speed**. This
ledger measures `A_th/A*` **along one speedline**: 1.4196 → **1.0539**, so `x` *rises* with
**flow**. Both hold simultaneously. The new driver reproduces finding 25's 70 % value —
**1.0539 here vs 1.054 there** — which is an independent cross-check of the instrument.

---

## 4. G5 — the 2013/2014 campaign spread, and why it is not a footnote

The 70 % line's two highest-flow rows are a **cross-campaign matched pair** at effectively
identical corrected flow (table G):

| RDG | UFLAG | ṁ_c [kg/s] | TPR70 meas | TPR70 model | TPR30 meas | TPR30 model |
|---|---|---|---|---|---|---|
| 3841 | **0** | 2.8729 | **2.0007** | 2.2940 | 2.4565 | 2.4059 |
| 8676 | **1** | 2.8730 | **1.9020** | 2.2891 | 2.4467 | 2.4017 |

**Campaign spread at the same flow: 0.0987 absolute = 4.94 % on measured TPR70**, against
**0.40 % on TPR30**. The model moves 0.21 % between the two rows.

> **This is gate G5, and it now has a number.** A residual quoted across an 18-month rebuild
> is not a residual. Any acceptance band declared in the §3 pre-registration **must be
> declared against this spread, and declared before the comparison** — the diffuser channel's
> own reproducibility at the top of this speedline is ±4.94 %, an order of magnitude looser
> than the impeller channel's. **A band chosen after seeing the scatter is not a band.**
> Consistent with finding 24 §6: `UFLAG` is the campaign label; the vaned map is two
> campaigns 18 months apart.

---

## 5. Recorded on the way, not adjudicated

- **`ImpellerRecirculationOh` collapses 8101.9 → 1147.0 J/kg** across the sweep — a **−6954.9**
  swing, the largest single movement anywhere in the ledger, and **parasitic** (it adds work,
  not pressure loss; CLAUDE.md rule 6). It is not part of M1–M5 and is not adjudicated here.
  The solver already warns that it is evaluated deep in its exponential region
  (`solver.py:671`, α₂ ≈ 75.7°, sinh argument 8.08), where a 1° error moves it ~32 %.
- **`ImpellerChokeAungier` is 0.0 on every row** — structurally zero, as
  `CURRENT-NUMBERS.md` already records for all three machines.
- **Choke margins (table E) rank the elements identically at every flow on this line:** the
  vaned diffuser's **geometric throat** is the tightest recorded element (`ṁ/ṁ_choke`
  0.7044 → **0.9489**), while every **annulus** the solver's continuity actually brackets sits
  at 0.19 – 0.34. That is the 4.11× area discrepancy of finding 25 §1, seen per-row. **Which
  element limits, and whether its identity switches with speed, is A4's question, not A0's.**
- **The inducer throat is deliberately absent** from table E. Its capacity is a
  relative-frame quantity (CLAUDE.md rule 2) and building it correctly — with tests against
  analytic limits and a frame-swap tripwire — is **Task A4.3**. Inventing it inside a
  recording driver is how a plausible wrong number enters a ledger.

---

## 6. What this changes, and what it does not

**It changes:**

1. **The M1–M5 register is now tracked evidence**, regenerable from one command and guarded
   by 17 tests. The untracked scratchpad run it replaces should not be cited again.
2. **M1's load-bearing clause is refuted** (§3), which is a **pre-committed STOP** on the
   wave as planned. A1 has not been started.
3. **G5 has a number** (§4) that the pre-registration's acceptance band must be declared
   against, in advance.

**It does NOT:**

- ❌ **relocate, sharpen or retract O1.** That requires `P06` (A2.1), which is not wired.
- ❌ **say anything about whether the model is validated.** Plan §0.1 forbids it, and A0
  produced no measured comparison at all — every number here is the model's own anatomy.
- ❌ **re-open the three-machine sign split.** Single machine, single speedline. M4 is terminal.
- ❌ **create, change or fit any coefficient.** `data/coefficients.md` §10 is untouched;
  `git diff --stat turbodesign/` is empty.
- ❌ **constitute an independent result alongside findings 24/25/26.** It is the *same*
  downstream deficit, instrumented per mechanism. **It does not add to them.**

---

## 7. Artefacts

| file | what |
|---|---|
| `my_scripts/speedline_anatomy.py` | the driver — records; no threshold, no verdict |
| `tests/validation/test_speedline_anatomy.py` | the guard — written first, watched to fail (17 tests) |
| `docs/new-nasa-data/findings/29-w3a-diagnosis.md` | this finding |
