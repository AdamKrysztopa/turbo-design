# 30 — W3d: the vaned-diffuser THROAT-BLOCKAGE bake-off (PRE-REGISTRATION)

**Status:** pre-registered 2026-07-23, before any candidate was scored. Signed off by the
maintainer (droop-metric = "score both", candidates = RD + Galvas + Deniz) in-session.
**Control:** `VanedDiffuser` (D0) stays byte-identical (`git diff --stat turbodesign/` empty except
new candidate objects).

---

## 0. Why this exists — the archive's own authors say "effective area", and the number is small

Phase-1 re-read of the full `research/NASA-HECC-Data-Archive` (4 agents, findings/35) established:

- **Braunscheidel & Welch, NASA/TM-2015-218455, §7/Fig 22 (p.22):** in isolation the diffuser
  processes its supplied flow *"excellently"*; the impeller delivers higher corrected flow than
  predicted, which *"makes the diffuser appear to be undersized (insufficient flow area)."* The rig
  team reached **effective area**, independently, on rig data. Measured exit swirl **34.3° vs 14–15°
  intent (Table 5)** — the diffuser under-turns/under-diffuses.
- **Geometry is faithful** (Agent D): every choke-relevant radius + the diffuser throat match
  as-built to <0.2%. The rolloff is **not** a geometry-input defect.
- **The model underpredicts the droop** (`hecc_choke_anatomy.py`, 2026-07-23): measured TPR70 droop
  −16…−25% per speedline; model droop **−2…−4%**. The Aungier choke-onset loss fires (600–1500 J/kg)
  but is only **1.5–6.7%** of the diffuser loss.
- **The needed effective-throat reduction is SMALL.** At the top 100% row `mdot=5.244`, the model's
  geometric-throat 1-D capacity is `5.666` → **the rig chokes at 92.5% of the geometric throat**
  (~7–8% effective reduction). Because the onset loss is **7th-power**, a 7–8% throat reduction takes
  `A_th/A*` 1.08→~1.0 and detonates the loss — **a small, published blockage could make the large
  droop.** This is a live category-2 selection, not a foregone NULL.

---

## 1. Classification (bake-off skill §0)

**Category 2 — SELECTION among published models.** We add a *published* throat blockage `B(M_th)` to
the effective throat area used by `throat_capacity` and `_choke_loss`. Zero adjustable parameters.

**The forbidden line (DO-NOT-FIT §1a):** a *fitted* Cd/discharge coefficient at the throat closes the
measured Cp gap exactly and is indistinguishable from tuning. **Only a published `B(M_th)` with
published coefficients qualifies.** No number is chosen to close a residual.

---

## 2. Candidate list — FROZEN before running (skill §1)

| id | model | source (opened?) | free params | status |
|---|---|---|---|---|
| **D0** | `VanedDiffuser`, Cd=1, no throat blockage | incumbent (control) | 0 | **RUN** |
| **D-GAL** | Galvas throat blockage B5 (1/7-power displacement thickness) reducing effective A_th | Galvas 1973 NASA TN D-7487 p.7; already coded `diffusion_candidates.galvas_throat_blockage` (CANDIDATES `plate_c=0.37`, `re_exponent=0.2`) | 0 | **RUN** |
| **D-RD** | Runstadler–Dean throat blockage B vs inlet Mach | Runstadler, Dolan & Dean, *Diffuser Data Book*, Creare TN-186 (1975) | 0 | **BLOCKED — source not held** (out of print; secondary reproductions are plots, and §1b forbids inventing/curve-reading coefficients). Recorded, not run. Re-open if the Data Book is obtained. |
| **D-Deniz** | Cp = f(inlet flow angle), Mach-independent | Deniz, Greitzer & Cumpsty 2000 (MIT GTL, open dspace thesis) | 0 | **PREDICTION COLUMN (§1a)** — different station (exit *recovery*, not throat *choke*). Tested qualitatively on the diffuser-exit Cp, not scored on TPR70 droop. Fetch pending. |

**The table shrank on reading, as expected.** Two of three named candidates cannot be scored now:
D-RD lacks a held source, D-Deniz targets a different station. **The scored bake-off is D0 vs D-GAL.**

## 3. Metric + band — declared before results (skill §2)

- **Component-level:** measured vaned-diffuser static recovery Cp / loss ω from the ~96-tap diffuser
  static array + `P03` (findings/33 basis), at the settled 70% rows. This is the component the
  candidate acts on — *not* stage TPR70, which is contaminated upstream.
- **Stage cross-check:** TPR70 droop shape per speedline (diagnostic, not the selector).
- **Band = the data's own reproducibility.** Near choke the settled TPR70 scatters 3.4–4.2 at fixed
  `mdot` (100% line) — the band there is ~±0.4 in TPR70. A candidate is not "better" inside that band.
- **Droop scored BOTH ways (maintainer, 2026-07-23):**
  1. **raw DFLAG=1** settled rows (droop −16…−25%);
  2. **steady re-segmented** — the dwell-end tail only (rule 7b), since Agent B established the rig is
     **throttle-limited, never aerodynamically choked**, so the extreme points may be transient. If
     the re-segmented droop is materially smaller, the "model underpredicts droop" gap partly
     dissolves and that is itself a result.

## 4. Held-out transfer (skill §5) — the test that makes it mean something

D-GAL is selected (if it wins) on the **70% vaned line**. That line becomes training data,
permanently. The winner is then re-tested, **same coefficients, no retuning**, on:
- the other vaned speedlines (75, 85, 90, 95, 100, 105%);
- **Eckardt** and **CC3** (other machines).

A blockage that needs different numbers per machine is a **per-machine fit → reported as a transfer
FAILURE**, not a success with a caveat. If held-out fails, D-GAL is not promoted.

## 5. Deliverables (skill §4, §6)

- Each candidate a **new named object**; D0 byte-identical; `CANDIDATES` separate from `FROZEN`.
- A test per candidate reproducing its own source's worked example / analytic limit.
- **Map snapshot before + after** (`map_tracker.py --append`).
- **The TPR70 plot** (measured vs D0 vs D-GAL, 70% + all lines) and the **updated scorecard**.
- All candidates reported, winners AND losers AND blocked-with-reason. **A null is a result.**
- `uv run ruff format my_scripts tests` (never `.`); `git diff --stat turbodesign/` reviewed.

## 6. Pre-committed outcomes

- **W-1** D-GAL reproduces the droop on 70% AND transfers to the other lines/machines with one
  coefficient set → real result; D-GAL promoted; 70% declared as training data.
- **W-2** D-GAL reproduces 70% but needs different blockage on another machine → transfer failure,
  reported as such; NOT promoted.
- **W-3** D-GAL's published blockage is too small to move the droop → sharpened NULL: the rig authors
  agree it is effective-area, and Galvas's published magnitude does not supply the observed collapse.
- **W-4** Steady re-segmentation shrinks the measured droop toward the model's → part of the
  "failure" was a throttle-limited/transient comparison (rule 7b), reported loudly.
