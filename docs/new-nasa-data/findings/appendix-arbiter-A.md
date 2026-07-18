# ARBITER A — where does NASA's ~0.1 stage PR (~2.2%) geometry figure come from?

Session 2026-07-17. READ-ONLY. Every number below read from a PDF page or computed this session.

## Status
- [ ] Part 2 §3 numerical setup — what geometry/thermal state did the DI and AM CFD use?
- [ ] Part 2 §3.2 — the ~0.1 sentence, verbatim
- [ ] Part 1 Table 3 — +1.90%, and which geometry
- [ ] Read-Me Table 3 AM column: cold or hot? (recompute)
- [ ] Read-Me §4.6 / §6.1.3 — "too great to be attributed" + 0.040 in
- [ ] Splitter LE metal angle — work or loss?

## Findings

### F1. Part 2 §3.1 p.3 — the ~0.1 IS a CFD-vs-CFD result. Same solver, same mesh, ONLY coords changed.

> "The same model configuration was used for all the numerical simulations in all three parts of the
> present study. This was done so that any conclusions would be clearly attributed to the impeller
> geometry differences being explored rather than differences in the mesh counts or flow solver
> settings."

> "For all these simulations the model configuration remained the same with the only change being
> the impeller coordinates."

§3.1.2 p.3: > "The Design-Intent simulations were executed using the same solver settings as the
As-Manufactured model validation in Part I. These settings include an inlet total pressure and total
temperature of **14.7 psi and 518.7°R**. Similarly, both models used the Wilcox K-ω 98 turbulence
model with a variable ratio of specific heats."

§3.1.1 p.3: mesh counts held constant between AM and DI; "A constant tip clearance of 0.012-in was used."

§3.2 p.4, VERBATIM (the sentence Claim A cites — confirmed present and accurate):
> "It can be immediately observed that the Design-Intent simulations are substantially greater in
> stage TPR, stage TTR, and stage efficiency relative to the As-Manufactured results. At the design
> point (11lb_m/sec) the Design-Intent stage pressure ratio and stage efficiency are approximately
> **0.1 and 1% higher** than the As-Manufactured, respectively."

⇒ **The ~0.1 figure is NOT read off Read-Me Table 3. It is the delta between two converged 3-D RANS
speedlines (Fig. 3.A) differing only in impeller coordinates.** Claim B's Table-3 forensics, whatever
its merits, does NOT touch the provenance of this number. Answer (b) is already looking wrong.

### F2. OPEN — the remaining live question: WHICH thermal state is Part 2's "As-Manufactured"?

Part 2 p.3: > "a thorough validation effort was undertaken in part 1 using sections extracted from
the CAD geometry made publicly available in 2023 [10]. This CAD geometry was confirmed to match the
manufactured impeller with a coordinate measuring machine. The section data extracted from the CAD
impeller geometry, **which included the fillets definition in the coordinates**, were thereafter
referred to as the As-Manufactured impeller geometry."

Part 2 p.3: > "The expectation was that these geometries would only contain differences in geometry
from a hot-cold process. However, as part of the study it was discovered that there were differences
between the As-Manufactured and Design-Intent geometries **that were of a magnitude not explainable
by a hot-cold process**."

Part 2 p.2: > "The only differences that were expected to be observed were thought to be explainable
by cold-to-hot transformation differences. However, during the execution of the investigation it was
found not to be the case."

⇒ NASA explicitly considered and rejected hot-cold as the explanation. But it must still be
established whether their AM sections were AM-Hot (FSI-transformed) or AM-Cold (raw CAD scan).
**If AM-Cold, the ~0.1 is contaminated exactly as Claim B alleges — just via the CFD, not Table 3.**

### F3. ⭐ RESOLVED — Part 2's CFD "As-Manufactured" geometry is **COLD**. Computed this session.

Part 2 §4.2 p.7, verbatim: > "Figure 9 shows that on average, the TE Radius of the Design-Intent
main-blade is approximately **0.014" greater** than the As-Manufactured, and **0.016" greater** in
the splitter."

**This is a falsifiable claim about the coordinates. I tested it against BOTH AM sets** (mean over
all sections of max(R) per blade section; DI 11 sections, AM 15):

| comparison | main | splitter | vs NASA's stated +0.014 / +0.016 |
|---|---|---|---|
| **DI(Hot) − AM(HOT)** | **−0.0005 in** | **−0.0005 in** | **wrong sign, ~30× too small** |
| **DI(Hot) − AM(COLD)** | **+0.0177 in** | **+0.0180 in** | **same sign, right order ✅** |
| (hot−cold growth at TE) | +0.0183 in | +0.0185 in | — |

⇒ **NASA's own stated geometric difference is reproducible ONLY against the COLD coordinates, and it
is 97% of the pure thermal growth (0.0177/0.0183).** Part 2's AM geometry is the cold CAD scan.

Corroborated four ways:
1. Part 2 §4.1 p.6: > "the As-Manufactured section data was extracted directly from a **CAD model**
   that was confirmed to match the manufactured impeller with a coordinate measuring machine."
   Read-Me: the archive solid model is the AM impeller "at **cold, unloaded conditions**".
2. Part 2 Fig. 10 + Fig. 12 legends label the AM geometry literally **"CAD"** (vs "Design").
   Fig. 10 caption: "DESIGN-INTENT SPLITTER LE GEOMETRY (GREEN) VS. **CAD** SPLITTER LE GEOMETRY (GRAY)".
3. Part 2 p.2: > "**The only differences that were expected to be observed were thought to be
   explainable by cold-to-hot transformation differences.**" — this sentence is only coherent if the
   two geometries are in DIFFERENT thermal states. If both were hot, no hot-cold difference could
   be expected at all. **This is NASA telling us the comparison is cross-thermal-state.**
4. Timeline: Part 2 is GT2024 (June 2024) and uses "the CAD geometry made publicly available in
   2023". The archive's AM **Hot** set (FSI cold→hot, Q. Zhuang/Siemens) is documented in Read-Me
   REV1, **March 2025** — after Part 2. It did not exist to be used.

⇒ **ANSWER TO THE DECISIVE QUESTION IS (c), not (a) and not (b).**
The ~0.1 is a **genuine CFD-vs-CFD result** (Claim B's "it's the Table 3 artefact" is WRONG — it was
never read off Table 3), **but NASA did NOT solve the same thermal state twice.** They solved
**DI-hot vs AM-cold**. So the figure is real *as a computation* and **partially contaminated** by
thermal growth. The remaining question is: **how much of the 0.1 is the thermal artefact?**

