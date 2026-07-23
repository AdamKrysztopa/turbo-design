# MIT GTL straight-channel diffuser — GEOMETRY (for building the D0 model on MIT hardware)

**Roster id:** `mit_deniz` · **Companion to:** `mit_deniz_cp_alpha.csv` (the measured `Cp(α)`).
**Purpose:** the numeric geometry needed to instantiate the frozen `VanedDiffuser` (D0) — and
every bake-off candidate — on the **MIT straight-channel diffuser's own hardware**, so the
baseline is a like-for-like component test, not the HECC diffuser evaluated at MIT angles.

> **Every number here is transcribed from the open thesis, with its table/line.** Nothing is
> fitted. Source: **Deniz, Sabri (1997), _Effect of Inlet Flow Field Conditions on the
> Performance of Centrifugal Compressor Diffusers_, MIT GTL report #225**
> (`research/new/mit-deniz/deniz_1997_GTL-225.pdf`; extracted text `deniz_full.txt`).
> The straight-channel parameters are **Table 2.2, p. 78** (`deniz_full.txt` lines 3758–3777);
> the facility/impeller values are **Table 2.1, p. 77** (lines 3740–3751); the design narrative
> is **§2.2, pp. 70–71** (lines 3441–3479).

## Table 2.2 — straight-channel diffuser (transcribed verbatim)

| symbol | meaning | straight channel | discrete passage | line |
|--------|---------|------------------:|-----------------:|------|
| 2θ | channel divergence angle [deg] | **8** | — | 3759 |
| AR | channel area ratio [-] | **2.34** | 4.29 | 3760 |
| LWR | channel length-to-width ratio [-] | **9.574** | 8.75 | 3761 |
| Z_v | number of vanes [-] | **30** | 30 | 3762 |
| α_vane | vane angle from radial [deg] | **69.0** | 69.0 | 3763 |
| r_i' | impeller exit radius [m] | **0.184** | 0.184 | 3765 |
| r₁ | diffuser inlet / vane-LE radius [m] | **0.203** | 0.203 | 3766 |
| r₂ | diffuser exit / vane-TE radius [m] | **0.303** | 0.281 | 3767 |
| b | passage depth [m] | **0.009** | 0.009 | 3768 |
| A_th | throat area **per channel** [m²] | **0.00013** | 0.00013 | 3769 |
| W_th | throat width [m] | **0.014** | — | 3770 |
| L | channel length [m] | **0.138** | 0.112 | 3771 |
| AS | throat aspect ratio b/W_th [-] | **0.643** | — | 3772 |
| b/r₁ | [-] | 0.044 | 0.044 | 3773 |
| r₁/r_i' | inlet radius ratio [-] | **1.10** | 1.10 | 3774 |
| r₂/r_i' | exit radius ratio [-] | 1.64 | 1.52 | 3775 |

**Internal consistency checks (all hold):** AS = b/W_th = 0.009/0.014 = 0.643 ✓;
b/r₁ = 0.009/0.203 = 0.0443 ✓; r₁/r_i' = 0.203/0.184 = 1.103 ✓; r₂/r_i' = 0.303/0.184 = 1.647 ✓;
A_th·(per channel) = W_th·b = 0.014·0.009 = 0.000126 ≈ 0.00013 m² ✓.

## Mapping to `turbodesign.centrifugal.diffusion.VanedDiffuser`

The frozen D0 constructor takes geometry only; the coefficients (`Cf`, `f_inc`, choke
constants) come from `frozen_scalar` — **the one frozen set, unchanged** (that is the whole
point: same coefficients, MIT geometry).

| `VanedDiffuser` field | value | derivation |
|-----------------------|-------|------------|
| `r3` (vane LE) | `0.203` m | r₁ |
| `r4` (vane TE) | `0.303` m | r₂ |
| `b` | `0.009` m | passage depth |
| `n_vanes` | `30` | Z_v |
| `n_splitters` | `0` | straight-channel build has none |
| `beta_le_deg`, `beta_te_deg` | `69.0`, `69.0` | vane angle from radial; a **straight** channel has ≈zero camber, so LE≈TE metal angle (2θ=8° is the wall divergence, not camber) |
| `throat_area` | `Z_v·W_th·b = 30·0.014·0.009 = 0.00378` m² | total geometric throat (per-channel A_th × 30; W_th·b un-rounded) |
| `chord` | `0.138` m | measured channel length L |
| `blockage` | `0.0` | baseline; MIT controls inlet blockage independently (B ≈ 0.02–0.35, §2.2) |

**Angle convention.** MIT reports the momentum-averaged inlet flow angle **from the radial
direction** (90° = pure swirl). `FlowState.alpha` is measured **from meridional** (0 = meridional,
π/2 = tangential). At a radial diffuser inlet meridional ≡ radial, so the two conventions
coincide — α_MIT maps directly to `FlowState.alpha` with no re-referencing.

## Facility / impeller context (Table 2.1, p. 77)

- Impeller (swirl generator): **71 blades**, exit blade angle 64°, design exit Mach **0.80**,
  minimal (<3%) exit circumferential distortion — a deliberately clean, characterised inlet.
- Vaneless space radius ratio r₁/r_i' = **1.10** (injection/suction slots for inlet-blockage
  control live here).
- Inlet Mach swept **up to >1.0**; inlet blockage B ≈ 0.02–0.35; α swept up to rotating-stall
  onset **α_crit = 70.5 ± 0.5°** (straight channel).

## What this geometry cannot fix

It certifies the **diffuser hardware**, not a full-stage match. There is **no torque channel**,
so no parasitic/internal split. The throat area is a *geometric* minimum; the *aerodynamic*
(effective) throat under blockage is smaller — which is exactly the D-1 defect-check and the
D1/Runstadler–Dean candidate's subject, not something to bury in this geometry file.
