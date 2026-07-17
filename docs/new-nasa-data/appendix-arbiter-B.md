# ARBITER B — DI-vs-AM geometry conflict (sources.md vs geometry.md)

Session 2026-07-17. READ-ONLY. All numbers below read/computed this session.

Decisive question: where does NASA's ~0.1 stage PR (~2.2%) DI-vs-AM figure come from —
(a) a same-thermal-state CFD result, (b) an artefact of the hot-vs-cold Table 3 comparison,
or (c) something else?

## Findings (appended incrementally)

### F1. Part 2 (GT2024-125360) pp.2-4, read this session — the ~0.1 IS a CFD result, but the AM geometry is the COLD CAD

- p.3 §3.1, verbatim: "a thorough validation effort was undertaken in part 1 using sections
  extracted from the CAD geometry made publicly available in 2023 [10]. This CAD geometry was
  confirmed to match the manufactured impeller with a coordinate measuring machine. The section
  data extracted from the CAD impeller geometry, which included the fillets definition in the
  coordinates, were thereafter referred to as the As-Manufactured impeller geometry."
  => The "As-Manufactured" CFD geometry in BOTH Part 1 and Part 2 is the CAD of the physical
  part. (Read-Me §4.6: the solid model represents the impeller "at cold, unloaded conditions".)
- p.3 §3.1, verbatim: "The expectation was that these geometries would only contain differences
  in geometry from a hot-cold process. However, as part of the study it was discovered that there
  were differences between the As-Manufactured and Design-Intent geometries that were of a
  magnitude not explainable by a hot-cold process."
  => NASA KNOWINGLY compared DI (hot shape) against AM (cold CAD). No cold-to-hot transformation
  of the AM geometry is mentioned anywhere in §3.1/3.1.1/3.1.2.
- p.4 §3.2, verbatim (the ~0.1 sentence): "It can be immediately observed that the Design-Intent
  simulations are substantially greater in stage TPR, stage TTR, and stage efficiency relative
  to the As-Manufactured results. At the design point (11lbm/sec) the Design-Intent stage
  pressure ratio and stage efficiency are approximately 0.1 and 1% higher than the
  As-Manufactured, respectively."
- p.4 §3.2, verbatim: "Originally it was expected that the Design-Intent and the As-Manufactured
  geometry would have similar performance with any observed differences being attributable to
  cold-to-hot transformation differences. However, the outcome showed a drastic difference
  between Design-Intent and As-Manufactured."
- Solver settings §3.1.2: inlet 14.7 psi / 518.7 R (standard day, not the suppressed rig inlet);
  Code Leo, Wilcox k-w 98; tip clearance constant 0.012 in; identical mesh/settings both cases —
  "the only change being the impeller coordinates."

=> ANSWER SHAPE: (c). The ~0.1 is a REAL CFD-vs-CFD delta (not inferred from Read-Me Table 3),
BUT the two geometries are in DIFFERENT THERMAL STATES (DI = hot design shape, AM = cold CAD),
so the thermal r2 shrinkage (0.020 in at TE, per coordinate sets) is embedded in it.

Quantitative check (run this session, mental arithmetic shown in verdict): thermal r2 deficit
-0.236% -> work ~ -0.47% -> Delta TPR ~ 0.029 at TTR 1.637, PR 4.54 — same order as Part 2's
"Reduced TE Radius" component (0.0245). The TE-radius component of NASA's decomposition is
quantitatively consistent with being pure thermal state, not manufacture.

### F2. Part 2 pp.6-13 — the smoking gun: NASA says the cold-to-hot transform of AM was NEVER DONE

- p.13 §6 Conclusion, verbatim: "Additional simulations by the community are recommended to
  verify the findings of the present work, as well as THE COMPLETION OF A COLD-TO-HOT
  TRANSFORMATION OF THE AS-MANUFACTURED GEOMETRY to gain a more accurate representation of the
  physical geometry at design conditions." [emphasis mine]
  => Direct admission: the AM geometry in Parts 1 & 2 CFD is the COLD CAD, un-transformed.
  The Read-Me's "As-Manufactured Hot" set (Siemens FSI, Read-Me §6.1.3) is that future work,
  done AFTER these papers.
- p.7 §4.2, verbatim: "the TE Radius of the Design-Intent main-blade is approximately 0.014"
  greater than the As-Manufactured, and 0.016" greater in the splitter." Figure 16 y-axis
  reads DI ~8.494-8.491 in vs AM ~8.481-8.480 in — i.e. Part 2's AM TE radius IS the cold
  value (8.480), 0.020 in below the AM-Hot coordinates' 8.500.
- p.10 §5.2: reducing DI TE radius to AM's -> Delta TPR 0.0245 = 18.3% "of the difference in
  pressure rise between the Design-Intent and As-Manufactured geometries."
  (Implied total DI-AM Delta TPR at 11 lbm/s = 0.0245/0.183 = 0.134; also 0.0614/0.4596 and
  0.033/0.2470 both = 0.134. §3.2's "approximately 0.1" is the design-point rounding of this.)
- CONTAMINATION IS NOT LIMITED to the TE component. p.10 §5.3, verbatim: "this geometry will
  not fully isolate differences in the splitter leading edge. This new model will capture the
  effects of the changes to the splitter leading edge, THE PRESENCE OF FILLETS ON THE SPLITTER,
  AND THE REDUCED TRAILING EDGE ON THE SPLITTER." Same for main blade, p.11 §5.4: "this
  geometry will capture the effects of fillets on the main blade and A REDUCED TRAILING EDGE on
  the main blade in addition to the change to the thickness."
  => The splitter (0.0614) and main-blade (0.033) hybrid components each embed the (thermal)
  cold TE radius of that blade. The decomposition cannot cleanly separate manufacture from
  thermal state anywhere.
- p.13 §6, verbatim: "The differences in the geometry noted here are greater than what could be
  expected or accounted for in cold-to-hot transformation procedures." — asserted, but for the
  TE radial coordinate specifically the numbers contradict it (0.014-0.016 in observed vs
  0.020 in actual radial hot-cold growth measured from the archive's own coordinate sets).
- Genuine, thermal-proof differences that survive: splitter LE bow/metal angle (p.7 §4.3,
  max ~0.075 in LE displacement, "significant change to the camber line and leading edge metal
  angle"); main blade thickness "mainly ... on the pressure side" (p.8 §4.4); fillets
  (0.0196, 8%). NASA's identified mechanism, p.11 §5.5: "a positive incidence on the splitter
  in the As-Manufactured geometry is the most notable driver of performance deficit."
- NOTE (task Q4): the splitter/main-blade differences change WORK too, not only loss — §3.2:
  DI is greater "in stage TPR, stage TTR, and stage efficiency"; Fig 22.A shows work-input
  reduction near 30% chord. So "acts on incidence/loss, not Euler work" (Claim B) is only
  approximately right; NASA's CFD books ~0.0614 TPR (~1.3% of stage PR) on the splitter
  difference alone — order-1% through incidence IS plausible per NASA's own result.

### F3. Independent coordinate re-derivation (computed this session, ctx_execute) — Claim B's forensics VERIFIED

Parsed all three coordinate sets (AM_HOT 15 sections, AM_COLD 15, DI_HOT 11; main + splitter):

| quantity (main blade) | AM_HOT | AM_COLD | DI_HOT | Read-Me T3 "AM" | T3 "DI" |
|---|---|---|---|---|---|
| Hub TE R (in)    | 8.5000 | 8.4800 | 8.4938 | 8.480 | 8.494 |
| Shroud TE R (in) | 8.4976 | 8.4815 | 8.4997 | 8.482 | 8.499 |
| LE tip R (in)    | 4.2378 | 4.2372 | 4.2512 | 4.238 | 4.240 |
| Splitter LE hub R| 2.6314 | 2.6295 | 2.6574 | 2.630 | 2.658 |

- Table 3 AM column vs AM_COLD: hub TE d = 0.0 mil, shroud TE d = 0.5 mil. Vs AM_HOT:
  d = 16-20 mil. => Table 3's AM column IS the COLD scan. Its DI column matches DI_HOT
  (8.4938/8.4997; (hub+shroud)/2 = 8.4968 ~ printed 8.497). CLAIM B CONFIRMED on this point.
- Hot-cold TE radial growth (same AM part): hub +0.0200 in, shroud +0.0161 in.
- Like-for-like DI_HOT vs AM_HOT, avg exit R over all sections: 8.4964 vs 8.4969,
  AM - DI = +0.0005 in (+0.006%). The manufacture effect on r2 is nil; the "reported"
  DI-AM exit radius gap (DI_HOT - AM_COLD = +0.0177 in here, Table 3: 0.016) is thermal.
- BUT: splitter LE hub radius DI 2.6574 vs AM 2.6314 (hot) — a 0.026 in difference where
  hot-cold moves only 1.9 mil. The splitter LE placement difference is GENUINE manufacture,
  exactly as Part 2 §4.3 and Claim B both state.

### F4. Part 1 (GT2024-125128) pp.2-6, read this session — the +1.90% verified; CFD geometry = AM (cold CAD)

- Table 3 p.6, "1-D PERFORMANCE PARAMETER AT THE DESIGN POINT FOR BOTH EXPERIMENTAL DATA AND
  AS-MANUFACTURED SIMULATIONS": Stage TPR Experiment 4.544, CFD 4.631, Percent Error 1.90.
  Text p.6, verbatim: "At the design point, the stage total pressure ratio from the simulations
  is higher by 1.90 percent difference which indicates higher losses occurred in the experiment
  vaneless diffuser than were predicted by the simulation."
- The geometry: p.2 §2, verbatim: "blade sections were manually extracted from the 3D model...
  The resultant blade sections are heretofore referred to as the 'as-manufactured' impeller
  geometry. Since the solid model is a high-fidelity representation of the fabricated impeller
  geometry, the as-manufactured blade sections are also considered to be precise and reliable
  representations of the COLD impeller geometry." [caps mine]
- §4.3 p.4: "The simulations used an inlet total pressure and temperature of 14.7-psi and
  518.7-R" (standard day, not the rig's suppressed inlet); "tip clearance ... uniform value of
  12mils."
- Tolerance quote p.2, verbatim: "The greatest documented deviation of the fabricated impeller
  from the solid model occurred at the trailing edge of a main blade and splitter blade pair
  with differences of 0.0021-in 0.0033-in, respectively. At all other directly compared points,
  the fabricated impeller was within the 0.002-in single sided tolerance specification."

=> RESOLUTION OF THE BRIEF'S "TENSION" (item 3): there is NO tension, because its premise is
false. NASA's +1.90% CFD miss used the AS-MANUFACTURED (cold CAD) geometry, not Design-Intent.
The DI-geometry CFD (Part 2) sits ~0.134 TPR higher, i.e. would miss the vaneless experiment by
roughly (4.631+0.134-4.544)/4.544 ~ +4.9%. "AM CFD misses by +1.90%" and "DI is ~2.2-2.9%
higher than AM" are the SAME self-consistent picture. Claim A's sources.md juxtaposition
("NASA's CFD misses by 1.90%, we by 2.05% — same order") compares OUR DI-geometry model against
NASA's AM-geometry CFD; the like-geometry comparator is ~+4.9%, and our meanline is actually
2.4x closer than NASA's DI CFD.
  - Second-order caveat: since the AM CFD ran the COLD shape at 21789 rpm, its r2 is ~0.236%
    under the true hot radius -> its work ~0.47% low -> a properly hot-AM CFD would over-predict
    by MORE than +1.90% (roughly +2.4-2.5%). The +1.90% is itself thermally contaminated,
    in the flattering direction.

### F5. Read-Me pp.10-13, read this session — NASA's counter-statement and the 0.040 in

- §4.6 p.10, Impeller item 1, verbatim: "The physical, manufactured HECC impeller is different
  from the intended design geometry (referred to hereafter as the 'Design-Intent Geometry')
  presented by Medic et al. [1] with significant differences in the splitter leading edge metal
  angle, impeller exit radius, and blade thickness. These differences are too great to be
  attributed to errors in the hot-to-cold transformation process."
- item 2: AM impeller "accurately represented at cold, unloaded conditions by the solid models."
- item 3, verbatim: "Numerical simulations show that the Design-Intent Geometry achieves
  improved performance relative to the As-Manufactured Geometry." — cites Robles Vega [6];
  the Read-Me's performance claim IS the Part 1/2 CFD result, no independent analysis.
- Guidelines p.11, verbatim: "The Design-Intent Geometry was used for the pretest performance
  predictions of HECC. It is the intended shape of the impeller at hot, loaded conditions. It
  is not representative of the physical, tested hardware." / "All experimental results are for
  the As-Manufactured Geometry."
- §6.1.3 p.13, verbatim: "These coordinates were obtained by conducting a fluid-structure
  interaction study with coupled finite element and computational fluid dynamics (CFD) analysis
  to determine the deformation of the As-Manufactured impeller geometry from cold, unloaded
  conditions to hot, loaded conditions. The deformation is most notable near the trailing edge,
  where the total displacement is approximately 0.040 in. The As-Manufactured Hot impeller
  coordinates are recommended for use in numerical simulations of the HECC at 100 percent
  corrected speed." (Transform by Qingyuan Zhuang, Siemens; "forthcoming paper".)

=> TASK ITEM 2 VERDICT: Claim B's rebuttal is SOUND for the exit radius, and conservative.
The listed "impeller exit radius" difference (Table 3: 8.497 vs 8.481, 0.016 in) is DI-hot vs
AM-cold; the measured radial hot-cold growth at the TE is 0.016-0.020 in (F3) and the total FSI
TE displacement is 0.040 in — the radius difference is not merely attributable to thermal state,
it IS the thermal state (hot-vs-hot delta = +0.0005 in). NASA's "too great to be attributed"
sentence is TRUE for the splitter LE metal angle and blade thickness (both survive the hot-hot
comparison, F3 and geometry.md) and FALSE for the exit radius.

### F6. The arithmetic of the ~0.1 (computed this session, ctx_execute)

- Part 2's decomposition percentages imply a common denominator: 0.0245/0.1834 = 0.0614/0.4596
  = 0.033/0.2470 = 0.1336 dTPR = the DI-AM CFD delta at 11 lbm/s. (The fillet row is internally
  inconsistent in Part 2 itself: 0.0196/0.0796 = 0.246, not 0.134.) §3.2's "approximately 0.1"
  is loose prose for this ~0.134.
- 0.1336 / 4.544 (experiment) = 2.94% of stage PR. Implied DI CFD level 4.631 + 0.134 = 4.765
  -> DI-vs-experiment ~ +4.9% (vaneless, standard-day inlet).
- Thermal share: measured mean TE radial growth 0.0181 in (+0.212% r2) -> +0.42% work -> ~0.027
  dTPR via TTR 1.648; Part 2's isolated TE-radius CFD component is 0.0245. The two agree:
  the TE-radius component (~18% of the total) is thermal state, not manufacture.
- GENUINE (thermal-corrected) DI(hot)-vs-AM(hot) delta: ~0.134 - 0.025 = ~0.107-0.109 dTPR
  = ~2.3-2.4% of stage PR. Conservative floor (splitter hybrid alone, itself still embedding
  the splitter's cold TE + fillets): 0.0614 = 1.35%.
- Anchor quoted from docs/paper/CURRENT-NUMBERS.md (grepped this session, lines 30/42):
  "| **stage PR_tt** | **4.780524485318113** | 4.6847 ± 0.0074 *(STATED)* | +0.095824 |
  **12.9×** | **FALSIFIED beyond the instrument** |" — our residual +2.05%, band ±0.16%.
- Even the conservative 1.35% floor is ~8x the ±0.16% band; the central genuine estimate
  (~2.3%) exceeds the entire +2.05% residual.

## ADJUDICATION

Decisive question: **(c)** — neither (a) nor (b) as posed.
- The ~0.1 (~really 0.134) IS a real CFD-vs-CFD result (Part 2 speedlines, identical mesh/
  solver, only impeller coordinates changed). It is NOT inferred from Read-Me Table 3 — the
  papers predate the Read-Me revision, and the Read-Me's performance claim (§4.6 item 3) cites
  the papers, not vice versa. So Claim B's "artefact of the Table 3 comparison" is wrong as a
  causal account of the figure.
- BUT NASA did NOT solve the same thermal state twice. The DI geometry is the hot design shape;
  the AM geometry is the cold CAD (Part 1 p.2 "cold impeller geometry"; Part 2 p.13 recommends
  "the completion of a cold-to-hot transformation of the As-Manufactured geometry" as FUTURE
  work). So Claim A's reading (a clean like-for-like geometry price) is also wrong: ~18% of the
  figure (the TE-radius component) is thermal state, and residual thermal contamination (fillets
  aside, each blade hybrid embeds that blade's cold TE) cannot be fully removed from the rest.
- The thermal-corrected genuine geometry effect is nonetheless LARGE: ~0.107-0.109 dTPR
  (~2.3% of stage PR), dominated by the splitter LE camber/incidence (0.0614) and main-blade
  thickness (0.033) — features verified genuine by the hot-hot coordinate comparison (F3;
  splitter LE hub radius differs 0.026 in where thermal moves 1.9 mil).

Consequence for the stake: **the geometry explanation LIVES** — but through the loss/incidence/
blockage channel, not exit radius. Claim B correctly killed the r2/Euler-work channel (hot-hot
r2 delta +0.0005 in, <=0.16% on work) but then implicitly priced the WHOLE geometry question at
<=0.16%; that bound only ever applied to r2. NASA's own CFD prices the surviving differences at
~1.3-2.4% of stage PR — the size of our +2.05% residual. Transfer caveats (vaneless config,
standard-day inlet, CFD-priced not measured, hybrid contamination) mean this is a PLAUSIBILITY,
not a demonstration; but "FALSIFIED beyond the instrument" cannot be asserted while an input-
geometry effect of the residual's own size stands unexcluded in print.

Also material: the sources.md juxtaposition "NASA 3D RANS misses by +1.90%, we by +2.05%" is
geometry-mismatched — NASA's +1.90% is on AM (cold) geometry; a DI-geometry CFD misses the
vaneless stage by ~+4.9%. Our DI meanline (+2.05%) should be compared to NASA's DI CFD (+4.9%),
which if anything is evidence our model under-prices the DI geometry's optimism.
