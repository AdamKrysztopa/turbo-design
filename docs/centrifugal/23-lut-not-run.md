# LUT — **NOT RUN.** The measured quantity cannot be modelled, and the geometry to try does not exist.

**Pre-registered outcome.** `21-prereg.md` §6: *"A machine whose geometry cannot be traced to a
published table is reported as NOT RUN, never estimated."* This is that. **No driver was written, and
`my_scripts/lut_stage.py` will not be written** unless a second source appears.

Source: **ETC2023-109** (Abd-El-Hussein et al., 2023), held as PDF + text. Full trace:
`research/notes/08-lut.md`.

---

## 1. The measured quantity is one the model cannot produce

Table 1's headline numbers are **π_t1−s5 = 2.34** and **η_p,t1−s5 = 0.794**. Read the subscripts:

| | what the matrix assumed | **what the source says** |
|---|---|---|
| pressure ratio | total-to-total | **TOTAL-TO-STATIC** |
| span | impeller (vaneless ⇒ isolation) | **STAGE INLET → STAGE OUTLET, station 1 → station 5** |
| station 5 | (not considered) | **DOWNSTREAM OF THE VOLUTE** |
| efficiency | ±0.70 % / ±0.75 % | those are the **total-to-TOTAL** bands; the **t-s** values carry **±0.07 % / ±0.62 %** |

`19-validation-matrix.md` listed LUT as *"✅ VANELESS → validates the impeller in isolation"*. **It does
not.** The published measurand runs through the vaneless diffuser **and a volute**, to a **static**
outlet condition, with η defined (Eq. 1) as `(∫v dp − c_in²/2)/Δh_t` and **"kinetic energy at the
diffuser outlet is neglected."**

**This codebase has no volute model.** Producing `π_t1−s5` would mean inventing one, then inventing the
geometry it needs. The comparison is not available.

*(The `2.55` "total pressure ratio of the baseline geometry" that appears on p. 8 is **not** this: it is
a **CFD** value from the paper's **hydrogen** Mach-similarity study at ~106 000 rpm. Different fluid,
different speed, computed not measured. It is not a validation target and must never be quoted as one.)*

## 2. And the inputs to try anyway are not published

To build even an impeller-only LUT model we would have to **invent** every one of these:

| meanline input | status in the source |
|---|---|
| **impeller axial length** `Lz` | **UNKNOWN** — no axial-length row in Table 1, none in the prose. *The flowpath builder cannot start without it.* |
| **inducer LE blade angles** (hub / RMS / shroud) | **UNKNOWN** — β₁ appears only as an *optimisation parameter* on a schematic (Fig. 3); no baseline value in degrees. *Incidence loss cannot be computed at all.* |
| **blade lengths** `Lm`, `Le` | **UNKNOWN** — would fall back to the `# UNVERIFIED` Gambini closure |
| **diffuser exit radius** `r₃`, radius ratio, pinch | **UNKNOWN** — only the height `b₃ = 12.7 mm` is given |
| **station map** (what stations 2/3/4 physically are) | **UNKNOWN** — only 1 and 5 are named |
| **inlet total P₀ / T₀** | **AMBIGUOUS** — the only numbers (20 bar / 300 K) are a **CFD boundary condition**, and the same pair is re-used for the H₂ study. The source does not say it is the air rig's measured inlet condition. |
| meridional flowpath | figure only (schematic), not a coordinate table |

**Six invented inputs plus a missing component.** A number produced that way would be a statement about
our assumptions, not about LUT.

## 3. Why this is reported and not worked around

Every one of these gaps is individually "fillable" with a plausible guess, and the model would run and
print a number. **That number would be uninterpretable**, and — worse — it would enter the multi-machine
map as if it were evidence. The whole contribution of this campaign is that **every input is traceable
to a published table**. LUT's are not.

**This is the fourth machine in a row whose published performance number turned out not to be what the
project's own summary said it was:**

| machine | what our summary said | what the source said |
|---|---|---|
| **LSCC** | measured PR 1.17, ±0.042 % | **"Estimated"** — a design prediction. **CANCELLED.** |
| **Eckardt** | measured PR 2.683 @ 18 000 rpm | **1969 Daimler-Benz DESIGN-CODE output.** (Its Table 6.1 *is* measured — Eckardt ran, but only because the caption was read.) |
| **LUT** | measured PR_tt 2.34, vaneless ⇒ impeller in isolation | **total-to-STATIC, past a VOLUTE.** **NOT RUN.** |
| **CC3** | PR_tt 4.0, ψ 0.60 | attributed to *Medic* — a **HECC** report. Under verification. |

*Verify against the source, not against our own summary — and the summary was ours.*

## 4. What would unblock it

A second LUT source giving the impeller-exit measurement the paper says it **takes but never
tabulates**: p. 3 lists *"total pressure, total temperature, and static pressure at the **impeller
outlet**"* among the measured quantities. **A total-to-total impeller PR is measured on this rig; its
value is simply not printed** — the same shape as LSCC's unprinted swirl angle. Its uncertainty even
appears (±0.70 % on the total pressure ratio, attributed to the impeller-outlet Kiel probe). **The
number exists. The paper does not give it.**

⇒ Acquisition target: the LUT group's earlier air-rig papers, or a request to the authors. Until then
LUT contributes **nothing** to the map, and **no claim in this campaign rests on it.**

## 5. Consequence for the matrix

The **vaneless / impeller-in-isolation** cell was LUT's whole justification, and **Eckardt O already
fills it** — measured, tabulated, impeller-only, and with no splitters. LUT's *unique* contribution
would have been **splitters at low Mach** (9+9), which is exactly the axis the Eckardt result now points
at (`22-eckardt-result.md` §6). **Losing LUT costs us the one machine that could have isolated the
splitter branch at low Mach.** That is a real cost, and it is stated rather than papered over.
