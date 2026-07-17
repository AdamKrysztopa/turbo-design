# P1 Task E - Splitter-LE Station Design

Status: in progress

## Verified facts (file:line)

- `StationSeries.__init__(self, impeller_le, impeller_te)` solver.py:63; `__iter__` yields exactly
  the 2-tuple solver.py:67-68; constructed once at solver.py:770.
- Consumers read stations BY NAME (`.impeller_le` / `.impeller_te`) at ~30 sites across
  tests/ and my_scripts/. Adding a third NAMED attribute breaks none of them.
- ONE consumer iterates: `tests/unit/test_slice1_impeller.py:134` `for st in op.stations:`
  (asserts Vm^2 == Vx^2+Vr^2 per station). A third station would be ADDITIVE there and
  the assertion should hold for it too.
- `Impeller.splitter_le_r` ALREADY EXISTS (components.py:57) and `l_splitter_m` too.
  Today they feed ONLY `Z_eff` (components.py:~250-266). The splitter LE radius is
  already a plumbed, measured input with no station attached.
- geometry.Station.area = 2*pi*r_mean*b*(1-blockage) (geometry.py:53-55); `with_blockage`
  geometry.py:57-64. Blockage is per-Station, so a STEP at r_s is representable with no
  new machinery and no branch on station type (rule 4 satisfied).
- `station_at_radius` (geometry.py:184) returns hub/shroud cut at r: r_mean, b, phi, area.
  It gives GEOMETRY ONLY. It does NOT give: beta_blade at r, blade thickness at r,
  throat area at r, or any thermodynamic state.
- PRECEDENT INSIDE OUR OWN MODULE: `VanedDiffuser` handles splitter VANES with NO station
  (diffusion.py:437-580) -- length-weighted `Z_eff,vd` for loading, full count for
  deviation, and diffusion.py:498-500 argues the splitters DO NOT BLOCK the throat.

## ⭐ REFUTED: "the machinery exists (station_at_radius)" -- 05 §5.1(ii) is WRONG

Run read-only against the shipped HECC flowpath:

    station_at_radius(0.0675) -> ValueError: target 0.0675 outside curve range
                                 [0.1069377084, 0.3125468476]

The SHROUD's minimum radius is 0.10694 m. `Impeller.splitter_le_r = 0.0675`
(my_scripts/hecc_stage.py:54) is a **HUB** radius (05:104 "Splitter LE hub radius: DI
2.6574 in" = 0.0675 m). **No constant-radius cut at the splitter LE exists.** The
splitter LE is a spanwise line from r=0.0675 (hub) to a much larger shroud radius.
`station_at_radius` -- the mechanism 05 §5.1(ii) names -- CANNOT build this station.

### And `station_at_x` is not valid there either

    hub r=0.0675 sits at x = 0.069018 m
    station_at_x(0.069018) -> phi = 31.35 deg, b = 0.060709 m, area = 0.037326 m2

phi = 31.35 deg is MID-BEND. Both constructors are limit-case constructors:
`station_at_radius` is exact as phi->90 (TE: phi = 86.48 deg), `station_at_x` is exact
as phi->0 (eye: phi = -0.85 deg, cos = 0.999889, error 0.011% -- invisible).
At the splitter LE, cos(31.35) = 0.8540: the x=const disc area OVERSTATES the
flow-normal area by 14.6% (0.037326 vs 0.031877 m2), because continuity through an
x=const surface carries Vx = Vm*cos(phi), not Vm -- and solver.py:324-342 identifies
Cx == Vm precisely because phi ~ 0 at the eye.

**geometry.py:9-12 promises "one formula, valid at any phi. Never branch on whether a
station looks axial." The Station.area FORMULA keeps that promise (geometry.py:53-55).
The two CONSTRUCTORS do not.** The splitter LE lands exactly in the gap between them.
A splitter station therefore needs a THIRD, genuinely quasi-orthogonal primitive
(`station_at_m`) -- new code in geometry.py, a root-find for the hub/shroud pair whose
connecting line is normal to the local mean streamline, plus its own tests.
14.6% on A_s goes straight into Cm_s -> W_s -> dh_inc,s ~ W_s^2.

## 1. THE DESIGN

### Where the two-station assumption actually lives (grepped)

**NOT in `StationSeries`.** ~30 consumers read stations BY NAME (`.impeller_le` /
`.impeller_te`); exactly ONE iterates (tests/unit/test_slice1_impeller.py:134). Adding
`impeller_splitter_le: Optional[ThermoState] = None` plus a 3-tuple `__iter__` is ~5
lines and breaks no named consumer. `StationSeries` IS a deep module.

**It lives in `ImpellerLossState`** (losses.py:~100-250): a hard two-station struct
carrying `r1h, r1s, U1, Vm1, T1, rho1` and `r2, b2, U2, Cm2, Vt2, W2, T2, rho2`, read by
14 loss models and built at TWO sites (solver.py:435-486 and 615-665). The file's own
comments call missing one of those two sites "the exact bug class this project keeps
finding (Z_le, then Z_exit/has_splitters, now blockage2)" (solver.py:474-478, 651-657).
A third station's fields would have to land on both, correctly, or reproduce that bug.

**And in the pressure chain**: solver.py:531/594 `P0R2_is = P0R1*(T0R2/T0R1)**n`
references station 1 DIRECTLY.

### The architecture that keeps it deep: NO new station in the series

Entropy is additive and the isentropic reference is path-independent, so chaining
1 -> s -> 2 is ALGEBRAICALLY IDENTICAL to leaving solver.py:594 alone and adding one
more entry to the `internal` dict (solver.py:539-541, `ds_internal = sum(internal)/T2`).
The only difference is the reference T in ds = dh/T -- and the shipped code ALREADY takes
every internal loss at T2, including `ImpellerIncidenceConrad`, which is an LE loss. So a
splitter loss taken at T2 is **no less consistent than what ships today**.

**Precedent, inside our own module:** `throat_relative_velocity` (losses.py:1222-1248)
already solves a rothalpy-consistent LE->throat SUB-STATION *inside a loss model*, with no
entry in `StationSeries`. (Marked `# UNVERIFIED -- paper NOT HELD`, losses.py:1244.)
And `VanedDiffuser` (diffusion.py:437-580) handles splitter VANES with no station at all.

=> **Recommended shape (if built at all): `ImpellerIncidenceSplitter(kind="internal")`,
owning its own `station_at_m(r_s_hub)` cut and its own sub-state.** `StationSeries` gains
one optional named attribute for INSPECTABILITY only; nothing in the solve order depends
on it. Solve order becomes: 1 (unchanged) -> [s, side-calculation] -> 2 (unchanged except
one more term in `internal`). No caller learns a third station exists.

### What `station_at_radius` gives you and what it does not

Gives: NOTHING at this station -- it raises (see above). Even the working
`station_at_x` gives geometry ONLY: r_mean, b, phi, area. It does NOT give beta_blade(r),
blade thickness t(r), throat area at r, blockage(r), or any thermodynamic state.

## 2. WHAT PHYSICS THE STATION NEEDS

### What sets beta_flow at r_s -- and why this is the trap, not the incidence angle

Inside the main-blade passage the flow is GUIDED. Under the model's own perfect-guidance
assumption (the `self.slip is None` branch, solver.py:390-391, and the same logic that
gives `Vt2 = sigma*U2 + Cm2*tan(beta2b)`), Vt_s = U_s + Cm_s*tan(beta_b,main(r_s)),
so beta_flow,s == beta_b,main(r_s) IDENTICALLY, and

    i_s = beta_b,main(r_s) - beta_b,splitter(r_s)      -- PURELY GEOMETRIC, operating-point
                                                          INDEPENDENT

That is defensible and costs ZERO fitted parameters: both angles come from NASA's
coordinate sections, and the DI-vs-AM splitter shift is then computable directly.
dh_inc,s = f_inc,s * 0.5 * (W_s*sin|i_s_opt|)^2 still varies along a speedline through
W_s -- but the ANGLE does not. So this term cannot produce incidence-driven rollover; it
is close to a fixed efficiency offset.

To make i_s move with flow you need a mid-passage DEVIATION distribution. **CLAUDE.md
rule 7: slip is a TE phenomenon; with the derivation's own geometry absent at r_s, a slip
model there is an error, not an approximation.** No source in our set publishes a
mid-passage deviation distribution. Any such delta_s is FITTED.

### Continuity closure at r_s -- and the loss-distribution hole

A genuinely loss-consistent station s needs P0R_s, which needs the FRACTION of skin
friction / blade loading / clearance accrued by r_s. **Every loss model in losses.py
returns ONE lumped dh for the whole impeller. There is no loss distribution along the
meridian in this model, and no source in our set publishes one.** So station s must be
solved ISENTROPICALLY from station 1 (P0R_s,is = P0R1*(T0R_s/T0R1)**n) -- defensible,
no new knob, mildly optimistic in rho_s -- or the split fraction is FITTED, and it is
the worst kind: it moves rho_s -> Cm_s -> W_s -> dh_inc,s itself.

### Blockage step (rule 4)

`Station.area = 2*pi*r_mean*b*(1-blockage)` (geometry.py:53-55) and `with_blockage`
(geometry.py:57-64) are PER-STATION, so a step at r_s is representable with no new
machinery and no branch on station type. **Rule 4 is satisfied by the area formula.**
But the model owns exactly ONE scalar `Impeller.blockage` (components.py:56), applied
ONLY at the TE (solver.py:370-371). There is no blockage(r) schedule. Representable
!= known: what blockage_s IS remains an input, and see §3.

### Rule 5 -- meridional Mach / a new throat

Choke today is bounded on STATION areas at 1 and 2 via `_sonic_meridional_velocity`
(solver.py:332, 550/574) -- correctly on Ma_m. A station at s adds a THIRD Mm=1 bound
FREE and correctly. **But A_s is the ANNULUS area, not the 30-blade THROAT area.** The
15->30 step halves the pitch and is a real restriction; `Impeller.throat_area = 0.020525`
(hecc_stage.py:82) is explicitly "min-distance between adjacent MAIN blades; 15 passages"
and feeds only `ImpellerChokeAungier` (A_th, solver.py:455). A splitter throat is a NEW
measurement (extractable from coordinates, as `throat_area` was) or a guess. The annulus
bound would NOT catch a splitter-throat choke.

### Rule 3 -- rothalpy

Guarded today: `test_rothalpy_is_conserved_across_the_impeller`
(tests/unit/test_slice1_impeller.py:115-118), `te.rothalpy == approx(le.rothalpy,
rel=1e-9)` -- **on the LOSSLESS fixture only, LE->TE only.** A station s built with the
SAME algebra (T0s = T01 + U_s*Vt_s/cp; T_s = T0s - V_s^2/2cp; I_s = cp*T_s + W_s^2/2 -
U_s^2/2) satisfies I_s == I_1 identically by construction. Adding a station does NOT risk
rothalpy -- PROVIDED the station is built that way and not by interpolating between 1
and 2. The test should be extended to `for st in op.stations` and it would pass.

## 3. ⭐ THE FITTING TRAP

| # | parameter | class | can it be pinned? |
|---|---|---|---|
| 1 | `beta_b,splitter(r_s)` | **MEASURED** | archive splitter sections; parallel task extracting |
| 2 | `beta_b,main(r_s)` | **MEASURED** | same extractor; `blade_angles.csv` today has only LE/TE cols (`span_pct,r_le_m,beta1b_deg,r_te_m,beta2b_deg`) -- schema change, data exists |
| 3 | `r_s` (hub) | **MEASURED** | `splitter_le_r=0.0675` already shipped, hecc_stage.py:54 |
| 4 | **splitter LE SHROUD point** | **MEASURED-if-extracted** | NEW: needed because station_at_radius raises (§above). Not in any current CSV |
| 5 | `f_inc,s` (Conrad coeff at splitter) | **FITTED** | Conrad/Kovar 0.6 is fitted to INDUCER incidence on a near-axial LE (losses.py:744-750). Reusing it at phi=31 deg mid-passage is **outside its fitted range = an error, not an extrapolation** (CLAUDE.md). I know of NO published splitter incidence coefficient -- **I have not opened such a paper and will not cite one.** `# UNVERIFIED` |
| 6 | `t_s` (splitter LE tangential thickness) | **FITTED** | THE KNOWN 65x KNOB. hecc_stage.py:76-97, verbatim: the LE thickness "is not a measurement -- it is a CHOICE OF STATION... it moves the incidence loss 65x (260 -> 4 J/kg) while moving psi by 0.001 and eta by 0.0006. NO TEST CAN SEE IT." At the MAIN LE it was pinned to the inducer throat. **At the splitter LE there is no independently-located throat to pin it to** -- unless we define one (param 8), which is itself the choice |
| 7 | `blockage_s` (the 15->30 step) | **FITTED** | metal part is computable from t(r_s) -- i.e. from param 6, so it inherits the 65x knob. Aerodynamic part is measured nowhere; this project already KILLED a 5% aero blockage default as circular (components.py:~33-43) |
| 8 | splitter throat area | **FITTED unless extracted** | extractable like `throat_area` was; a guess otherwise |
| 9 | mid-passage deviation `delta_s` | **FITTED** | only needed if you want i_s to move with flow (§2). Rule 7 forbids a slip model here |
| 10 | loss-split fraction 1->s | **FITTED** | avoidable ONLY by solving s isentropically from 1 |

### The Z = 15 -> 30 transition location -- the brief's question, answered

**It does NOT become fittable, and this is the one place the design is clean.** `Z_eff`
(components.py:256) feeds ONLY slip (slip.py:284), a TE quantity, and for HECC it takes
the PREFERRED branch: measured `l_main_m=0.209875` / `l_splitter_m=0.145580`
(hecc_stage.py:61) -> Z_eff = 25.4048, not the `splitter_le_r` radial proxy. A station at
r_s does not change that definition. r_s is already an `Impeller` field and already
measured.

**The hazard is DOUBLE-COUNTING, not fitting**: two independent representations of "where
the splitter starts" (Z_eff's length ratio, and the new station's r_s) would then exist,
and a later "improvement" keying Z_eff to the station -- or a loss model reading Z=30
upstream of r_s -- silently changes slip. Guard with a test that Z_eff is unchanged by
the station's presence.

### The count, plainly

**MEASURED: 3 shipped + 1-2 extractable = 4-5. FITTED: 5-6 (params 5,6,7 unavoidable;
8,9,10 avoidable at a cost in physics).** Best case, being generous and assuming the
parallel extraction task delivers and the splitter throat is extracted: **4 measured
vs 3 unavoidable fitted (f_inc,s, t_s, blockage_s).**

**And param 6 alone has 65x demonstrated leverage on the very term being added, with no
test able to see it.** That is not a tie -- that is a design where the dominant knob is
fitted and invisible.

## 4. THE ALTERNATIVES

### (b) area-weighted effective blade angle -- REJECT, and on stronger grounds than 05's

05 calls it "a pure fitting knob". It is worse than that: it is a **bug this module has
already fixed and would be reintroducing**. Blending the splitter angle into `beta1b` at
the inducer eye puts splitter metal at a station where **the splitter does not exist**.
That is exactly the Z_le defect, losses.py:141 verbatim: "with Z_eff = 25.4 instead of
Z = 15 overstates the blockage by 69% and made the impeller look shockless at design",
and solver.py:440-442 / 620-622: "MAIN blades only at the LE -- the splitters start
downstream and cannot block the inducer eye." **No defensible version exists.**

### (c) blockage-only -- REJECT on MECHANISM, not on fitting

Two independent kills:
1. **Double-counting.** `Impeller.blockage` at the TE is ALREADY documented as "EXIT (TE)
   METAL BLOCKAGE -- SOLID METAL" (hecc_stage.py:~98), i.e. all 30 blades. The splitter's
   blockage is already in the model at the station where it acts.
2. **Wrong physics for the named mechanism.** Blockage moves area -> Cm -> pressure. It
   carries NO angle. NASA's mechanism is *"a positive incidence on the splitter"*
   (Part 2 §5.5, quoted 05:108-109). A knob that cannot represent an incidence cannot
   test an incidence hypothesis -- it can only absorb the residual. **No defensible
   version exists.**

### (d) THE ALTERNATIVE NOBODY LISTED -- report the geometric delta, build no station

Under the model's own perfect-guidance assumption, i_s = beta_b,main(r_s) -
beta_b,splitter(r_s) is **purely geometric** (§2). So the DI-vs-AM splitter incidence
difference is computable **from the archive coordinates alone -- zero model, zero solver
change, zero fitted parameters**:

> "NASA's As-Manufactured splitter LE carries +X deg incidence relative to Design-Intent,
>  computed from the archive's own three coordinate sets."

That **excludes-or-owns the input effect** -- which is precisely what 05 §6 demands
("Phase 1 must now exclude it or own it") -- without buying a single fitted knob. It is
the same character as 05 §7's publishable finding: checkable by anyone, independent of us,
and it survives whatever happens to our result. Optionally bracket the pressure half with
a one-off script (the `MeridionalPath` wrapper pattern in
`my_scripts/geometry_sensitivity.py:131-135` already exists), reported as a BOUND, not
shipped as a model.

### Published precedent -- HONEST ANSWER

**I do not know of a published meanline splitter-incidence treatment, and I have not
opened a paper that contains one. I will not cite an equation to one.**

What I CAN report from this repo: upstream's `otac.py` -- the Oh/Galvas/Aungier-lineage
transcription -- takes `splitter_le` as a **length fraction** and folds it into
`mean_blades = Z/2 + (Z/2)*(1 - splitter_le)` (otac.py:228-235, 460-473, 505-518,
596-609), i.e. an **effective blade count**, and `Kbl = 0.75 if splitter_le == 0 else 0.6`
(otac.py:271, 662) -- a coefficient switch. **Nowhere a splitter station, nowhere a
splitter incidence term.** Our own `VanedDiffuser` reaches the same shape independently
(diffusion.py:437-580). That is circumstantial evidence that the published lineage treats
splitters by effective blade count only -- it is NOT proof that no such model exists, and
I have not read the primary sources to check.

## 5. COST AND RISK

### Turbine regression -- VERIFIED, cannot happen

`turbodesign/centrifugal/` imports **nothing** outside itself: every import is relative
(`.state`, `.geometry`, ...) or stdlib/scipy/numpy. And the core imports **nothing** from
`centrifugal` (both greps empty). geometry.py:13-16 states the non-import of
`turbodesign.passage`/`flow_math` deliberately. **CLAUDE.md's separation claim holds.
A third station cannot regress the turbine cases.**

### TDD plan (if built)

1. `station_at_m` quasi-orthogonal primitive in geometry.py + tests: reduces to
   `station_at_x` at phi=0 and `station_at_radius` at phi=90 (bit-identical at the eye and
   TE) -- that equivalence IS the test.
2. Fixture from the extracted splitter/main angles at r_s; a test that i_s is
   operating-point INVARIANT (it is, by §2) -- which is itself the honest statement of the
   term's limit.
3. Rothalpy: extend test_slice1_impeller.py:115-118 to `for st in op.stations`.
4. Z_eff invariance test (the double-counting guard, §3).
5. `# UNVERIFIED` + `docs/SOURCES.md` entries for f_inc,s / t_s / blockage_s.

### Tests at risk (current state verified: **415 passed, 2 skipped, 6 xfailed**)

- test_slice1_impeller.py:134 `for st in op.stations` -- additive, would pass.
- `docs/paper/CURRENT-NUMBERS.md` is GENERATED and guarded; `tests/validation/
  test_paper_numbers_tex.py` reads `op.stations.impeller_te`. Any PR change regenerates
  both. Real but bounded churn.
- No test breaks structurally. **The cost is not the tests. The cost is the knobs.**

## 6. THE HONEST RECOMMENDATION

### DO NOT BUILD THE STATION. Build (d): the geometric delta, reported.

Four independent reasons, any one of which is sufficient:

1. **The ceiling halves the prize.** Incidence is internal (`w = U2*Vt2` solver.py:523,584;
   `work_actual = work_euler + parasitic_total` solver.py:715; "internal loss adds no work
   term, ever" solver.py:419-423, guarded by test). A splitter station reaches the PRESSURE
   half and never the WORK half. NASA reports DI higher in stage TTR as well as TPR
   (05:120-121).

2. **The dominant knob is fitted AND invisible.** `t_s` moves this exact loss **65x**
   (hecc_stage.py:76-97, the project's own measurement at the main LE) while moving psi by
   0.001 and eta by 0.0006 -- **NO TEST CAN SEE IT**. At the main LE it was pinnable to the
   inducer throat. **At the splitter LE there is nothing to pin it to.** A term whose
   dominant parameter is invisible to every test, added to explain a residual, is a term
   that will explain the residual whatever the truth is. **A model that cannot be wrong
   cannot be evidence** -- losses.py:764, this module's own words.

3. **The count is not favourable.** 4-5 measured (2 of them not yet extracted) vs 3
   unavoidable fitted, with the largest-leverage parameter on the fitted side. CLAUDE.md's
   test -- more fittable than measured makes it worse than doing nothing -- is met on
   LEVERAGE even where it is nearly a tie on COUNT.

4. **The angle does not move with flow anyway** (§2). Under the model's own perfect-
   guidance assumption i_s is a geometric constant, so the term is close to a fixed
   efficiency offset. It cannot produce rollover, and rollover is what a speedline tests.
   Making it move requires a mid-passage deviation model that rule 7 forbids and no source
   provides.

### What (d) buys, for a fraction of the cost

The geometric delta i_s(AM) - i_s(DI) from the archive coordinates is **zero-model,
zero-knob, and checkable by anyone.** It discharges 05 §6's actual requirement -- *exclude
it or own it* -- by **owning** it: the input effect is quantified in the units NASA states
its mechanism in (degrees of splitter incidence), without pretending our meanline can
price it in PR. And per 05 §5.1(iii) the honest headline was always the structural one:

> Every channel by which a meanline method could represent NASA's stated mechanism is
> either refuted (slip, R12) or structurally absent (work).

Building a half-reaching, fitted-knob station **weakens** that claim by making it look
like an implementation gap we chose not to close. Reporting the method's structural limit,
with the geometric delta measured and published, is the stronger and the more defensible
result.

### If overruled: the reduced version

`ImpellerIncidenceSplitter` as a self-contained loss model (NOT a StationSeries entry),
station solved isentropically from 1, `f_inc,s = f_inc` and `t_s`/`blockage_s` all marked
`# UNVERIFIED`, and **reported as a one-sided BOUND, never as a calibrated number.** Plus
`station_at_m` first -- without it the area at phi=31.35 deg is 14.6% wrong and the whole
term is garbage.
