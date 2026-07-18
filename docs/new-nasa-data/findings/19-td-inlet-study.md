# 19 — TD00-vs-TD01 transition-duct INLET study (a bound on the unmodelled inlet)

**Date:** 2026-07-18. **Scope:** quantify what MOVES in the *measurements* between the two
transition-duct inlets (TD00, TD01) at matched corrected flow/speed and matched clearance, and
confirm quantitatively that the *model* produces essentially no TD00-vs-TD01 difference — because
the S-duct inlet is not modelled and both configs reuse the same downstream chain.

This is a **LOCATE-only** finding. Nothing is fitted, no coefficient is touched, no inlet is
modelled. It supplements P5 Decision 2 (`14-p5-decisions.md` §D2) and `13-p4-er13c-result.md`
§3–§5 by putting a **number** on the documented inlet limitation: the measured delta below is a
**bound on what the unmodelled S-duct inlet contributes.**

Every number here is generated. Reproduce with:

```bash
uv run python /private/tmp/claude-501/-Users-adamkrysztopa-projects-aviation-turbo-design/b253f5f8-dd23-41bd-9de8-752539cb9bc5/scratchpad/td_inlet_study.py
```

(The model side calls `hecc_campaign._stage_for_config` / `Stage.solve` and reads the committed
`my_scripts/outputs/results.jsonl` — the same driver that produced the P4 scorecard.)

---

## The controlled comparison

Two transition-duct inlets, **matched at 12 mil exit clearance**, sharing ONE impeller and
**identical downstream hardware** (vaneless diffuser → 90° bend → EGV → station 7). The only
physical difference is the S-duct inlet: **TD01 has a modified hub** (`TDFLAG=1`); TD00 is the
baseline plastic inlet (`TDFLAG=0`). The archive schemas are **byte-identical** — the inlet
difference is not even a data column — so both files carry `b3_in=0.480`, `diffuser=vaneless`,
`clearance_convention=tduct_concentric` in the decoder; they differ ONLY in the (model-unused)
`inlet` field (`transition_duct_td00` vs `transition_duct_td01`).

- TD00: `HECCtductData_TD00_12MilExitClearance.csv` — 64 rows, DFLAG=1 steady, Apr–May 2022.
- TD01: `HECCtductData_TD01_12MilExitClearance.csv` — 66 rows, DFLAG=1 steady, Sep 2022.

Both hold the same five corrected speedlines (75/85/90/95/100% Nc). Deltas are formed by
interpolating each channel onto the **common MDOTC overlap** of the two speedlines, so every
comparison is at matched corrected flow AND matched corrected speed. Measured clearance (`TCEX1`)
is ~12.0 mil on both sides of every speedline (11.95–12.06 mil), so this is genuinely a
matched-clearance, inlet-only contrast.

Channels (archive NASA reduction): `TPR70`/`ETA70` = stage total-pressure ratio / adiabatic
efficiency at station 7; `TPR30`/`ETA30` = impeller-exit (station 3).

---

## 1. MEASURED Δ(TD01 − TD00) — what actually moves

Per-speedline mean of the interpolated delta (generated):

| Nc % | TPR70 dAbs | TPR70 dRel | ETA70 dAbs | ETA70 dRel | TPR30 dAbs | ETA30 dAbs |
|---|---|---|---|---|---|---|
| 75  | +0.0073 | +0.29% | −0.0030 | −0.36% | +0.0097 | −0.0015 |
| 85  | +0.0063 | +0.20% | −0.0046 | −0.55% | +0.0108 | −0.0024 |
| 90  | −0.0025 | −0.07% | −0.0039 | −0.47% | −0.0003 | −0.0027 |
| 95  | −0.0024 | −0.06% | −0.0031 | −0.37% | −0.0000 | −0.0025 |
| 100 | −0.0147 | −0.34% | −0.0021 | −0.25% | −0.0217 | −0.0025 |

Pooled over all five speedlines (all overlap grid points):

| channel | dAbs mean | dAbs \|max\| | dRel mean | dRel \|max\| |
|---|---|---|---|---|
| TPR70 (stage PR)   | −0.0012 | 0.0400 | +0.00% | 0.97% |
| ETA70 (stage eta)  | −0.0033 | 0.0055 | −0.40% | 0.66% |
| TPR30 (imp PR)     | −0.0003 | 0.0395 | +0.04% | 0.82% |
| ETA30 (imp eta)    | −0.0023 | 0.0045 | −0.26% | 0.52% |

**Reading:**

- **Pressure ratio (TPR70/TPR30):** the sign of the delta *flips with speed* — TD01 slightly
  higher at 75–85%, slightly lower at 90–100% — so the pooled mean is ≈0, with a bound of
  **|Δ| ≤ ~1.0% (≤ ~0.04 in PR)** at the extreme (100% Nc, near design flow).
- **Efficiency (ETA70/ETA30):** **TD01 is consistently LOWER on every speedline**, by
  **~0.3–0.5% relative (~0.003–0.006 points absolute)**. This is the one directionally coherent
  signal — the modified-hub inlet trades a small efficiency deficit across the whole map.

So the measured TD00→TD01 move is small but real: **stage PR within ~±1%, stage efficiency
~0.3–0.5% lower for TD01.**

---

## 2. MODEL Δ — essentially zero, and provably inlet-blind

**Control (1) — identical BC through both config builds → Δ = 0 exactly.**
The model `Stage` for `tduct_td00_12` and `tduct_td01` is built by the SAME code path
(`hecc_campaign._stage_for_config`); the decoder `inlet` field is never consumed, and
`diffuser`/`b3_in` are identical (`vaneless`/`0.48`). Feeding BOTH builds one synthetic matched
BC (mdot = 4.9895 kg/s, rpm = 21000, clearance = 12 mil):

| build | stage_PR | stage_eta | imp_PR | imp_eta |
|---|---|---|---|---|
| TD00 | 4.15354321 | 0.85794914 | 4.63739881 | 0.92434067 |
| TD01 | 4.15354321 | 0.85794914 | 4.63739881 | 0.92434067 |
| **Δ** | **0.00e+00** | **0.00e+00** | 0.00e+00 | 0.00e+00 |

Bit-identical. The model attributes **exactly nothing** to the inlet — there is no inlet in it.

**Control (2) — the committed `results.jsonl` outputs, interpolated the same way as §1.**
The only channel through which the model can produce ANY TD00-vs-TD01 difference is the
per-row **clearance** column (`TCEX1`, a modelled input) — never the inlet:

| channel | model dAbs mean | model dAbs \|max\| |
|---|---|---|
| stage_PR  | +0.006024 | 0.014733 |
| stage_eta | −0.000266 | 0.000894 |
| imp_PR    | +0.007500 | 0.018583 |
| imp_eta   | −0.000221 | 0.000918 |

The residual model "delta" (≤0.015 in PR, ≤0.001 in eta) is entirely the tiny row-to-row
clearance drift between the two files; by Control (1) the inlet contributes zero. In particular
the model shows **no coherent efficiency deficit** for TD01 (model stage_eta Δ mean ≈ −0.0003,
i.e. ~0), whereas the *measured* stage-eta deficit is a coherent ~−0.003 to −0.006 on every
speedline. The model cannot reproduce that sign because the mechanism (the S-duct hub) is
upstream of everything it resolves.

---

## 3. Verdict — the measured delta is INSIDE the inlet-not-modelled limitation

At matched corrected flow, matched corrected speed and matched 12-mil clearance:

- **Measured Δ(TD01−TD00):** stage PR moves within **~±1% (≤ ~0.04 in PR, pooled mean ≈ 0)**;
  stage efficiency is **consistently ~0.3–0.5% lower for TD01** (~0.003–0.006 pts). Impeller-exit
  channels mirror this.
- **Model Δ(TD01−TD00):** **exactly 0** at matched clearance (Control 1); at most ~0.15% on PR
  from clearance drift alone (Control 2), with **no** coherent efficiency signal.

The model, by construction (shared downstream chain; inlet not modelled — `14-p5-decisions.md`
§D2, `13-p4-er13c-result.md` §3–§5), **cannot attribute** this measured delta to anything. The
entire measured TD00-vs-TD01 difference therefore falls **inside the documented
inlet-not-modelled limitation.** It is a **bound on what the unmodelled S-duct inlet contributes:
O(1%) on stage PR and O(0.3–0.5%) on stage efficiency.** It is reported as a measured bound, not
closed by inventing an inlet loss the byte-identical schema cannot constrain.

---

## Provenance / discipline

- Frozen coefficient set unchanged (`data/coefficients.md` §10); no fit, no tune, no inlet model.
- Every number is generated by the driver above (measured side straight from the two archive
  CSVs; model side from `hecc_campaign` builds + committed `results.jsonl`).
- The physics-guard dead-loss warning printed on write is the documented upstream property
  (CLAUDE.md rule 2), not a defect of this analysis.
