# TDD plan — slices S0–S7

**Phase 6 deliverable.** Each slice: **RED** (a test that fails for the right reason) → **GREEN**
(the smallest change that passes it) → **REPORT** (the number, committed verbatim, whatever it is).

Style follows `02-tdd-plan.md`. Every slice states **what would REFUTE it** — a test that cannot fail
is not a test (`15-experiments-prereg.md`).

**Invariants asserted after EVERY slice:**
```bash
git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'   # MUST be empty
uv run pytest -q                                                    # no new failures
```

Plus the tooling-attribution check: no tracked file may name the AI assistant used to write it
(provenance belongs to the source, not to the tool). The repo's own check is a case-insensitive
`git grep` for the vendor name; it must return nothing.

**Rule for this whole plan: no two numeric-affecting slices share a commit.** S1 raises PR; S5 lowers
it. Bundled, they read as "no change" and **hide both** — the exact pattern that hid the −37.5°
backsweep for the life of the project.

---

## S0 — Truth-up. Output-invariant.

**RED** — `tests/unit/test_ledger_truth.py`
- `test_hecc_design_point_is_bit_identical_after_s0` — pin (ψ, PR, η, choke) to the shipped baseline
  at full float precision. **This test must pass BEFORE and AFTER S0.** It is the guard that a
  docs-only slice stayed docs-only.

**GREEN** — docstrings and `data/coefficients.md` only. D3 resolved (Qiu's Appendix derivation
carries the 2; the body is a typo). Half of D1 resolved (Δσ_passage = 0 is *Qiu's own practice*). D4
lineage found (Gambini & Vellini 2021; equation number **UNVERIFIED**). Citation fixed (Yang, Liu &
Zhao — **not** "Li et al."). `ln(1−Df)` claim **retracted as UNVERIFIED**.

**REFUTED IF** any number moves. Then the change was not docs-only.

---

## S1 — The camberline bug. **Alone, and first.**

**RED** — `tests/unit/test_camberline_length.py`
```
test_Lz_cannot_exceed_the_impeller_diameter          # shipped: L_z = 0.580 m > D2 = 0.432 m. FAILS TODAY.
test_camberline_uses_the_global_flow_coefficient     # phi_t = 0.0608, NOT Vm1/U1 = 0.759
test_blade_length_matches_nasa_appendix_c            # l_blade_m ~ 0.2925 m +- 5%
test_skin_friction_at_hecc_design_point              # 1430 +- 100 J/kg  (shipped: 2580)
test_leakage_uses_the_meridional_length_not_the_blade_length   # audit S7.2 — two DIFFERENT quantities
```
The first test is the one that matters: **the shipped code believes the impeller is longer than it is
wide.** That is a falsifiable statement about geometry, and it fails today.

**GREEN**
- Unify the **two** copies of the closure (`_camberline_length` + the inline duplicate in
  `ImpellerSkinFrictionJansen`) into one helper.
- Add `Impeller.l_blade_m`; thread `L_blade` and `L_meridional` through `ImpellerLossState` (**both**
  construction sites in `solver.py`).
- Prefer **measured** lengths; fall back to the **corrected** closure (global φ, marked `# UNVERIFIED`
  — equation number unconfirmed). **The 0.759-φ form must be unreachable.**

**REPORT (pre-registered):** ψ 0.8235 → **0.8281 (+2.23 %)**; stage PR 4.9222 → **4.9795 (+6.29 %)**.
**Agreement gets WORSE by 1.22 points.**

**REFUTED IF** PR does not rise by ≥1.0 pt, or Δh_sf does not fall by ≥900 J/kg. Then the loss is not
scaling as `Δh_sf = 2·Cf·(L̃/d_h)·W̄²` requires and the bug is not where we think.

---

## S2 — Galvas's (Z₃, K_BL). **The one coefficient change.**

**RED** — `tests/unit/test_diffusion_factor_provenance.py`
```
test_splittered_impeller_uses_Galvas_splitter_constant   # K_BL = 0.6, not 0.75. FAILS TODAY.
test_blade_count_in_Df_is_an_integer_exit_count          # Z3 = 30, not the fractional 25.4. FAILS TODAY.
test_unsplittered_impeller_is_bit_identical              # n_splitters=0 -> 0.75, Z=n_blades. Eckardt SAFE.
test_Df_at_hecc_design_point                             # 0.5240 +- 0.005  (shipped: 0.5418)
```
The third test is the load-bearing one: it proves **Eckardt is untouched by this change**, which the
pre-registration depends on.

**GREEN** — `ImpellerLossState.Z_exit` (integer) + `K_BL = 0.75 if n_splitters == 0 else 0.6`, cited
to Galvas TN D-7487 Eq. B59 / FORTRAN `CONST1`.

**REPORT (pre-registered):** ψ → ≈ +1.95 % (better); **stage PR → ≈ +6.5 % (WORSE).**

**REFUTED IF** ψ and PR move in the **same** direction. They must move oppositely — that is the
signature of D_f driving one *internal* and one *parasitic* loss. If they move together, our
internal/parasitic split is broken and rule 6 is not being enforced.

---

## S3 — The inducer throat goes live.

**RED** — `tests/unit/test_inducer_throat.py`
```
test_throat_relative_velocity_at_hecc_design_point    # W_th = 217.4 +- 1 m/s   (Meroni Eqs. 3-5)
test_entrance_diffusion_is_zero_at_design             # 0 +- 50 J/kg -- the throat is MATCHED (0.3%)
test_entrance_diffusion_fires_off_design              # >300 J/kg at 80% flow. IDENTICALLY ZERO TODAY.
test_entrance_diffusion_does_not_fire_on_acceleration # the UNGUARDED Kovář et al. Eq. 22 gives ~1700 J/kg. Guard it.
test_kosuge_stall_ratio_at_design                     # W1s/W_th = 1.33 +- 0.05  (criterion: > 1.75)
test_inducer_loss_is_continuous_through_the_guard     # near-choke sweep: no step, no double-count
```

**GREEN** — a `_throat_relative_velocity` helper (1-D subsonic root solve, same pattern as
`solve_vm_from_continuity`); wire it into `ImpellerEntranceDiffusionAungier`; guard on
`W₁ξ > W_th` (**UNVERIFIED** against Aungier's primary — say so in code). Keep `− Δh_inc` (it is the
double-count guard: `Δh_inc + Δh_edf = max(Δh_inc, 0.4·(W₁ξ−W_th)²)`).

**REPORT:** design point **unchanged to 4 s.f.** — *by prediction*.

**REFUTED IF** the loss exceeds 200 J/kg at design (⇒ our throat area or the closure is wrong, since
NASA's geometry says the throat is matched to 0.3 %), **or** it fails to exceed 300 J/kg at 80 % flow
(⇒ the fix bought nothing).

> This is a test **designed to produce zero** at the design point. A term that cannot fire cannot be
> caught being wrong; now it can.

---

## S4 — Metal blockage + the mixing-A₂ fix. **One commit. Inseparable.**

**RED** — `tests/unit/test_exit_blockage.py`
```
test_te_metal_blockage_from_appendix_c        # 0.016 +- 0.002, independent read within 1% (the t1 standard)
test_mixing_loss_tracks_the_state_blockage    # A2 = 2*pi*r2*b2*(1-B). HARDCODED GEOMETRIC TODAY -> FAILS.
test_zero_blockage_is_bit_identical           # B=0 reproduces today exactly
```
The second test is the whole reason this is one commit: **ship the blockage without it and the mixing
loss silently decouples** from the blocked triangle — audit §7.4's exact prediction.

**GREEN** — `ImpellerLossState.blockage2`, populated from `te_geom` at **both** `solver.py`
construction sites; mixing uses the blocked `A₂`. HECC fixture sets `blockage = 0.016` (**DERIVED
geometry, per-machine — NOT a coefficient**). The field default stays **0.0**.

**REPORT:** ψ ≈ −0.27 pt, PR ≈ −0.36 pt.

**REFUTED IF** a zero-blockage run is not bit-identical to today. **The aerodynamic-blockage door
stays CLOSED** (Eckardt TM-75232: the wake is momentum-rich, so one-zone blockage over-corrects work
by construction). This slice adds **metal only**.

---

## S5 — The vaned diffuser's station-dependent vane count.

**RED** — `tests/unit/test_diffuser_vane_count.py`
```
test_deviation_uses_all_40_vanes_at_the_TE           # LEGAL — splitters DO reach the TE. Must not change.
test_loading_loss_uses_the_length_weighted_count     # Z_eff,vd ~ 33.4, NOT 40. FAILS TODAY.
test_diffuser_p0_loss_does_not_exceed_the_measurement # <= 7.17% (NASA Table A.5). THE CAP.
test_splitterless_diffuser_is_bit_identical
```

**GREEN** — split the cascade view: **40 for deviation** (a TE quantity), **length-weighted for
Df/loading** (an LE→TE quantity), chords from Appendix C. Same `Z_le`/`Z_eff` discipline as the
impeller, one component downstream.

**REPORT:** impeller bit-identical; stage PR **−0.3 to −1.2 pt**.

> **REFUTED IF the converged diffuser P₀ loss exceeds ~7.2 %.** That is not a tolerance — **it is
> NASA's measurement.** A "fix" that pushes past it is **manufacturing a compensating error** to
> absorb the impeller's excess. **The correct outcome is a PARTIAL improvement (~0.9 pt of P₀) that
> leaves most of the gap OPEN.**

Also refuted if the diffuser-exit flow angle or the −4.4° vane-LE incidence move away from NASA's
measured values — those are independently constrained and must not become collateral damage.

---

## S6 — Qiu's real dβ/dm. **Delete the proxy. Do NOT adopt Qiu.**

**RED** — `tests/unit/test_qiu_slip.py`
```
test_sigma_rises_with_flow_coefficient_when_dbeta_dm_is_negative   # Qiu S3.2. THE PROXY INVERTS THIS.
test_sigma_at_hecc_with_real_geometry            # 0.9327 +- 0.005  (Z=30, dbeta/dm = -3.5 rad/m)
test_the_wrong_signed_proxy_is_unreachable       # no code path returns it
test_no_gradient_reduces_to_the_radial_term      # Qiu's own treatment of unavailable gradients
test_shipped_outputs_are_bit_identical           # Qiu is UNUSED -- Wiesner stays the default
```
The first test is the oracle, and it is **independent of HECC**: Eckardt rotor A (the same S-shaped
blade family) has a **measured** slip factor that **rises** with φ₂. The proxy makes it fall.

**GREEN** — `Impeller.dbeta_dm_te` (signed, rad/m); implement
`Δσ_turn = F·s₂·φ₂·(dβ/dm)₂ / (4·cos β₂b)`, `s₂ = 2πr₂/Z`. **Delete the proxy — no fallback.** Absent
`dβ/dm`, `Δσ_turn = 0`.

**REPORT:** shipped outputs **bit-identical**. With the real geometry Qiu gives ψ +6.4 %, PR +8.9 % —
**substantially worse than Wiesner. Wiesner remains the default**, and the reason is recorded: *no
model is adopted or rejected for what it does to the answer.*

**REFUTED IF** `dσ/dφ₂ ≤ 0` with the real dβ/dm — that would contradict Qiu §3.2 *and* Eckardt A's
measurement.

---

## S7 — Re-baseline, then FREEZE.

**RED** — `tests/validation/test_frozen_coefficients.py`
```
test_every_coefficient_matches_the_ledger    # byte-for-byte vs data/coefficients.md
```
Covers: K_BL {0.75, 0.6}, Cf 0.004, blade-loading 0.05, clearance 0.6, recirculation 8e-5/3.5,
f_inc 0.6, entrance-diffusion 0.4, the choke constants, the Daily & Nece set, leakage 0.816, Carter
0.26, vaneless Cf 0.005.

**GREEN** — update `test_slice5_full_loss_set.py` expectations to the new honest numbers **by
re-derivation, never by widening a band**. **The ψ strict-xfail stays an xfail if it still misses.**

Then, and only then, execute `14-multi-machine-validation.md` §5 Commit 1 (frozen test + prereg doc,
with the coefficient-file git hash). **After that commit, nothing in S0–S6 may be revisited without
invalidating the pre-registration.**

---

## The pre-registered end state

| after | ψ | stage PR |
|---|---|---|
| baseline | +1.67 % | **+5.07 %** |
| S1 | +2.23 % | **+6.29 %** |
| S2 | +1.95 % | +6.5 % |
| S3 | — | — |
| S4 | +1.7 % | +6.1 % |
| S5 | — | **+5.0 to +5.9 %** |
| S6 | bit-identical | bit-identical |

> **Six correct changes, and the gap does not close. That is the prediction.**
>
> **If it DOES close, something has gone wrong** — an offsetting pair has been introduced — and the
> burden is on us to find it. We already know from five independent falsifications that nothing in
> this model can supply the missing 6–7 kJ/kg. **Improvement is the suspicious outcome.**

Then S8 = Eckardt (`14-multi-machine-validation.md`), which is the only experiment that can tell us
whether the physics is wrong, the geometry is wrong, **or the rig is.**
