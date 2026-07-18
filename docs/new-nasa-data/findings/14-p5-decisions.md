# 14 — P5 · TWO DECIDE-FORK RESOLUTIONS — bend curvature & the S-duct inlet

**Phase:** P5 (resolve the two open DECIDE forks left standing at the end of P4).
Runs after `13-p4-er13c-result.md`. **Governs nothing** — it reports. This is a
**decision / limitations record**, not a result: it fixes no coefficient, runs no solve, and
restates no figure. Every number lives in `13-p4-er13c-result.md` (generated,
`my_scripts/hecc_er13c.py` / `hecc_stage.py`) — **point at that anchor, never recall or retype.**

> **One-line each:**
> **D1 — Bend curvature/secondary-flow loss:** friction-only is **ACCEPTED as FINAL**, recorded as a
> stated limitation (a lower bound); the curvature term stays omitted until Aungier 1993 is held and
> independently validated.
> **D2 — TD00/TD01 S-duct transition-duct inlet:** kept as a **DOCUMENTED LIMITATION** (inlet not
> modelled); every TD00/TD01 absolute level carries the inlet-not-modelled caveat.

---

## DECISION 1 — Bend curvature / secondary-flow loss: ACCEPT friction-only as FINAL

**Resolution.** The 90° radial-to-axial bend (`turbodesign/centrifugal/diffusion.py :: RadialToAxialBend`)
is modelled **friction-only**, and this is accepted as **final** — recorded here as a **stated
limitation**, not a placeholder to be closed later by tuning.

**What is modelled, and from where (sourced).** The bend dissipates by wall friction as an annular
friction duct per **Agromayor et al. 2019 (IJTPP 4-31, Eq. 21;** τ = C_f·ρV²/2, D_h = b**)**, integrated
along the meridional arc so the passage may turn to axial. The friction coefficient is
**C_f = 0.005 — the SAME frozen value shared with the vaneless space** (`diffuser.bend.cf` =
`diffuser.vaneless.cf` = 0.005, `data/coefficients.md` §10, lines 1028/1032), **not a new fitted knob.**

**What is deliberately OMITTED, and why.** The dedicated **curvature / secondary-flow** loss law lives
in the **un-held Aungier 1993 (ASME 93-GT-101)**. It is **omitted (unsourced)**, so the bend is a
**friction-only LOWER BOUND** on the true loss — marked `# UNVERIFIED` in the code. Omitting an
unsourced term is the honest choice; inventing one to fill the gap is not.

**Why this is FINAL and not a to-do.** Per `docs/DO-NOT-FIT.md` rule 8, **inventing a curvature term
OR shortening the bend arc to close the E-R13c delta is FORBIDDEN.** E-R13c over-predicts the
vaned-vaneless stage-PR delta (~1.4×) in the diffuser-shaped direction — see `13-p4-er13c-result.md`
§2–§3 for the generated figures and the bend-length sensitivity table (delta magnitude ×1.0–1.7 across
bend_len 0.027–0.081 m, with the flowpath-central length used, **not** a delta-closing one). That
result is reported as a **sign + direction** finding with its sensitivity as a **stated LIMIT** — it is
**not** to be tuned away. A curvature term or a shortened arc would both move the delta in exactly the
forbidden direction, so neither is available as a "fix."

**The only path to add the curvature term.** Acquiring **Aungier 1993 (ASME 93-GT-101)** is the sole
route to a *sourced* curvature/secondary-flow law. Until it is **HELD and independently validated on its
own worked example** (its own oracle test, as the friction path was proven in isolation before it scored
— `tests/unit/test_bend.py`, `tests/oracle/test_bend_oracle.py`, `13-p4-er13c-result.md` §0),
**friction-only stands as final.** Holding the paper is not reading it, and reading it is not
validating it; nothing shorter than the full chain re-opens this decision.

---

## DECISION 2 — TD00/TD01 S-duct transition-duct INLET: keep as a DOCUMENTED LIMITATION

**Resolution.** The transition-duct **inlet** (the S-duct upstream of the impeller eye) is **NOT
modelled.** This is kept as a **documented limitation** — recorded here and required at every point a
TD00/TD01 absolute level is shown.

**What the model actually does for tduct configs.** The `tduct` configurations (`vaneless-TD00`,
`vaneless-TD01`) **reuse the shared downstream chain** — the same impeller → bend → EGV → station-7
path as the other vaneless builds (`13-p4-er13c-result.md` §3–§5). The S-duct inlet that physically
distinguishes them is **not represented** in that chain.

**Why the caveat is unavoidable.** The archive data schemas for **TD00 vs TD01 are byte-identical** —
the inlet-hardware difference is **not even captured in the data columns**. So the model has no inlet
term for it *and* the data carries no column that would let one be fit or checked. Consequently the
**absolute levels for TD00/TD01 carry an inlet-not-modelled caveat**: their differential behaviour keys
off the shared downstream chain, but their absolute pressure levels omit whatever the S-duct inlet
contributes.

**The standing requirement.** **Any place TD00/TD01 absolute levels are shown must state this
limitation** — the inlet is not modelled, the schemas are byte-identical between the two, and the
absolute level therefore inherits an unquantified inlet offset. As with D1, this is reported as a limit,
not closed by inventing an inlet loss the data cannot constrain.

---

## What P5 establishes

1. **D1:** friction-only bend loss is **final** — sourced (Agromayor 2019 Eq. 21, C_f = 0.005 shared
   with the vaneless space), curvature term honestly omitted (un-held Aungier 1993), reported as a
   lower bound with its bend-length sensitivity as a stated limit. Re-opening it requires holding **and
   independently validating** Aungier 1993; nothing less.
2. **D2:** the TD00/TD01 S-duct inlet is a **documented limitation** — not modelled, not even
   distinguishable in the archive schema — and every TD00/TD01 absolute level must say so.
3. **Discipline held:** no coefficient changed, no arc shortened, no inlet loss invented; both forks
   resolved as stated limitations rather than tuned away.

Both resolutions are consistent with `docs/DO-NOT-FIT.md` (rule 8 for D1; the general §2.1/§2.5 rule —
report the gap, never invent the number — for D2). Neither re-opens HECC's suspended falsification leg;
each closes a P5 fork by fixing the honest limit in the record.
