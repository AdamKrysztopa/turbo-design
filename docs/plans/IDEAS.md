# IDEAS / BACKLOG — HECC campaign

Forward-looking ideas that are **not** in flight yet. Capture here so they are not lost;
promote to a phase (P5/P6) or a prereg when they become work. Newest at the top.

---

## I1 — A "how every configuration was modelled" table (write-up deliverable)

**Status:** parked for the END of the campaign (write-up, ~P5/P6).

**The idea.** The archive spans **four hardware configurations** — `vaned`, `vaneless-BMI`,
`vaneless-TD00`, `vaneless-TD01` — sharing one impeller behind different downstream hardware.
The paper (and the scorecard) must show, **explicitly and in one place, how each configuration
was CONFIGURED in the model**: the exact component chain solved, the geometry inputs that differ
per config, the rating/measurement plane each channel is scored at, and where a config is
`runnable` vs `blocked` (and why). A reader must be able to see at a glance that no configuration
was quietly modelled with the wrong chain or the wrong rating plane — the same discipline
`appendix-design-space.md` D3/CENSUS started, but consolidated as a single provenance table.

**Why it matters.** E-R13c compares configs against each other (vaned vs vaneless). A
config-by-config "here is the chain, here is the geometry source, here is the rating plane"
table is what makes that comparison auditable instead of asserted — and it is the natural place
to surface the honest asymmetries (e.g. vaned "station 7" = EGV exit with the bend lumped into
diffuser+EGV; vaneless "station 7" reached via an explicit bend). Different design flows
(10.85 vs 11 lbm/s) and different rating radii (r₃/r₂ = 1.072) belong in the same table.

**Rough shape (to be filled at write-up):**

| config | component chain (model) | per-config geometry | rating plane(s) | runnable |
|---|---|---|---|---|
| vaned | Impeller → VanelessSpace(b3=0.559″, →r₃) → VanedDiffuser(→r₄) → **Bend** → EGV | vaned shroud flowpath; bend arc 0.037 m | TPR30 @ r₃; TPR70 @ st.7 (EGV exit) | ✅ |
| vaneless-BMI | Impeller → VanelessSpace(b3=0.480″, →r₃) → VanelessSpace(→~10.55″) → **Bend** → EGV | vaneless shroud (12.1818″); bend arc 0.054 m | TPR30 @ r₃; TPR70 @ st.7 | ✅ (P4) |
| vaneless-TD00 | idem as vaneless-BMI (shared downstream) | **NO tduct flowpath** — S-duct INLET not modelled (upstream of impeller eye) | idem | ✅ (P4, inlet limitation) |
| vaneless-TD01 | idem | idem (modified-hub inlet, also not modelled) | idem | ✅ (P4, inlet limitation) |

*Updated at end of P4:* all four configs are now runnable (bend + EGV are shared hardware; only the
diffuser differs). The vaneless chain uses TWO VanelessSpace segments so r₃ (TPR30) stays exposed as
`stage_states[0]`. The table above is the seed for the full write-up version.

**Do NOT start the write-up now.** It is a consolidation of results that must exist first. Left as a marker.
