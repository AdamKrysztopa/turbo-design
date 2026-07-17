# What is "the meanline"? — research log

Task: establish the literature definition of the meanline / mean radius in 1-D
turbomachinery analysis; quantify RMS vs 50% span vs mass-averaged for HECC inducer;
check what our correlations assume.

Status: IN PROGRESS

## Log
- Read CLAUDE.md.
- research/papers/ holds ~51 PDFs (Aungier 1995, Wiesner 1967, Galvas 1972/73, Oh 1997,
  Coppage 1956, Daily 1960, Carter 1950, Lieblein 1953/57, Harrison 2020/2023/2024,
  Braunscheidel 2014, NASA SP-36 1965, Eckardt, Hathaway LSCC, McKain CC3, ...).
  NOTE: no Dixon & Hall, no Japikse, no Cumpsty, no Whitfield & Baines, no Came & Robinson
  textbook PDFs present.

## FINDING 1 — the numbers (computed this session from data/hecc/blade_angles.csv)

HECC inducer LE: r_hub = 0.040484 m, r_tip = 0.107981 m (span 0 / span 100 rows).

| definition                     | r (m)    | span %  | beta1b (deg) |
|--------------------------------|----------|---------|--------------|
| RMS  sqrt((rh^2+rt^2)/2)       | 0.081544 | 56.88   | 45.455       |
| 50 % span (file's own param)   | 0.077088 | 50.00   | 43.860       |
| arithmetic mid-radius          | 0.074232 | 45.92   | 42.954       |
| mass-avg, uniform Vx           | 0.081544 | 56.88   | 45.455       |
| mass-avg, 1/7-power-law BL     | 0.080335 | 55.01   | 45.022       |
| mass-avg, 1/9-power-law BL     | 0.080577 | 55.38   | 45.109       |

RMS reproduces `inducer_blade_angle_deg = 45.46` exactly -> extraction pipeline confirmed RMS.

### THE IDENTITY (this is the crux)
For uniform axial velocity and uniform density, the radius splitting the annulus into
equal mass flow satisfies  r^2 - rh^2 = (rt^2 - rh^2)/2  =>  r = sqrt((rh^2+rt^2)/2) = r_RMS.
**The RMS radius IS the mass-averaged (equal-mass-split) streamline, exactly, by construction.**
It is not an approximation to it. Confirmed numerically above (delta = 0.0000 mm).

With a realistic 1/7-power-law boundary layer on both walls the mass-split radius moves
only -1.21 mm (-0.43 deg in beta1b). So RMS is robust to the velocity profile assumption.

Spread that MATTERS: RMS vs 50 % span = **1.60 deg** in beta1b (45.455 vs 43.860).

## FINDING 2 — Galvas (NASA), the closest primary source we hold. OPENED.

`research/papers/galvas_1972_NASA-TN-D-6729_specific-speed-geometry.pdf` and
`galvas_1973_NASA-TN-D-7487_offdesign-centrifugal.pdf` — NASA's own centrifugal-compressor
meanline off-design program. Both define the MEAN-FLOW subscript as the RMS diameter.

Galvas 1972, NOMENCLATURE, Subscripts (verbatim):
> "MF       root-mean-square"

Galvas 1972, Appendix B, after eqs (B1)-(B2) (verbatim):
> "where D1MF is the root-mean-square inlet diameter."

Galvas 1973, NOMENCLATURE, Subscripts (verbatim):
> "MF       rms"

Galvas 1973, p.1, list of required compressor data (verbatim):
> "inducer inlet tip diameter, inducer inlet hub-tip diameter ratio, **inducer inlet blade angle
>  at the root-mean-square diameter**, inducer blade blockage at the rms diameter, inducer
>  inlet hub and tip wall slopes, ... inlet solid-body swirl angle at the rms diameter, ..."

Galvas 1973, "Inducer incidence loss" (verbatim):
> "The optimum incidence angle is calculated from the inlet velocity diagram characteristics
>  and blade blockage at the rms diameter assuming an incompressible working fluid."

Galvas 1973, inducer choke (verbatim):
> "Reference 9 presented data on inducer choking incidence levels as functions of relative Mach
>  number and **blade angle at the rms diameter** ..."

Galvas 1973, sample input (verbatim):
> "Inducer inlet blade angle at the rms diameter, B1MFb, deg from meridional ... 49.0"

=> NASA's symbol for the meanline station is **MF = "mean flow"**, and its DEFINITION is the
**root-mean-square diameter**. The incidence loss — our 65x lever — is fitted and evaluated
by Galvas AT THE RMS DIAMETER. Our `inducer_blade_angle_deg = 45.46` at RMS is the SAME
convention as the source. This is a match, not a defect.

## FINDING 3 — Oh, Yoon & Chung (1997). OPENED.

`oh_1997_ImechE-A211_loss-model-set.pdf`, NOMENCLATURE, Subscripts (verbatim):
> "m        root mean squared position"

Oh's is THE standard centrifugal meanline loss-model-set paper, and `data/coefficients.md`
cites it for eight of our terms. Its "mean" subscript IS the RMS position.
(Oh's equations are image-rendered; pdftotext cannot lift them. The nomenclature line is
text and is quoted verbatim above.)

## FINDING 4 — Kovar, Novotny & Skoda (2021). OPENED. **THE ONE THAT BINDS US.**

`kovar_2021_energies-14-8545_loss-model-set.pdf` — this is the source `losses.py`'s
`ImpellerIncidenceConrad` (`f_inc = 0.6`, Eq. 13) actually cites.

NOMENCLATURE, subscripts (verbatim):
> "( )s,h,xi        Blade positions (shroud, hub, root mean square), respectively"

Section 3.1.1 Incidence Loss (verbatim):
> "The optimum flow angle is obtained from the inlet velocity triangle and from the blade
>  characteristics including the **blade thickness at the root mean square diameter**."

and its Eqs (11)-(13) — every symbol carries the xi (= RMS) subscript:
> "W* = W1xi * sin|beta_opt - beta_1xi|"                                    (11)
> "beta_opt = arctan( (pi*D1xi / (pi*D1xi - Z*t1xi)) * tan(betae_1xi) )"    (12)
> "dh_in = sigma * W*^2 / 2,  sigma in (0.5-0.7)"  ... "common value for sigma being 0.6"  (13)

**Our code's `t_1xi` / `beta_1xi` naming IS Kovar's xi subscript, and Kovar defines xi as the
root-mean-square position.** So evaluating beta1b at RMS is not merely defensible — it is
byte-faithful to the correlation's own stated station. The 65x `t_1xi` lever is a station
choice WITHIN the RMS streamline (chord-wise), not a hub-to-shroud span choice.

### Kovar on AUNGIER's incidence — an important complication
> "Later, Aungier in [12] developed following equations which are applied at the hub, shroud,
>  and root mean square diameter. ... The three incidence losses are then combined in a
>  weighted average, with the **mean streamline value weighted 10 times as heavy** as the hub
>  and shroud value."
>     dh_in = (dh_in,h + 10*dh_in,xi + dh_in,s) / 12                        (17)

So even Aungier's "mean streamline" IS the RMS diameter (i = {h, xi, s} with xi = rms) — but
Aungier does NOT evaluate on it alone; he takes a 3-point 1:10:1 weighted average across span.
That is a *spanwise-averaged loss*, not a single-streamline loss. We call Conrad, not Aungier's
3-point form, so this does not bite us today — but it shows the literature already treats
"the meanline" as a weighting question, not purely a geometric-streamline question.

## FINDING 5 — DIXON & HALL (7th ed., 2014). OPENED. **THE TEXTBOOK STATEMENT.**

Obtained: https://dl.icdst.org/pdfs/files3/78256836a74743b12293cba5e27e4dc3.pdf
Ch. 4 "Axial-Flow Turbines: Mean-Line Analysis and Design", section "Blade height and mean
radius", pp. 134-135, immediately after Eq. (4.24). VERBATIM:

> "This equation is only approximate since it assumes the mean radius is exactly midway
>  between the hub and tip, i.e., rm = (rt + rh)/2. **To be precise, the mean radius should be
>  the radius that divides the annulus into two equal areas, i.e., rm^2 = (rt^2 + rh^2)/2.**
>  However, for high hub-to-tip radius ratios these definitions of mean radius are equivalent."

and Ch. 4 opening, p.119 (verbatim):
> "The simplest approach to their analysis is to assume that the flow conditions at a mean
>  radius, called the pitchline, represent the flow at all radii."

**This is the RMS radius, named as the PRECISE definition, with mid-height named as the
APPROXIMATION.** Under D&H's own stated constant-axial-velocity/constant-density premise
(their Eq. 4.23), "divides the annulus into two equal areas" IS "divides it into equal mass
flow" — which closes the loop with FINDING 1's identity.

### D&H's caveat is the whole story for HECC
"equivalent ... for HIGH hub-to-tip radius ratios". HECC's inducer: rh/rt = **0.3749** — the
LOW end. Divergence of r_rms from r_mid, computed this session:

| rh/rt | r_rms/rt | r_mid/rt | r_rms vs r_mid |
|-------|----------|----------|----------------|
| 0.375 (**HECC**) | 0.7552 | 0.6875 | **+9.85 %** |
| 0.600 | 0.8246 | 0.8000 | +3.08 % |
| 0.900 | 0.9513 | 0.9500 | +0.14 % |

So HECC's inducer sits precisely where D&H say the definitions are NOT interchangeable.
The 1.60 deg beta1b spread is that non-equivalence made visible.

## FINDING 6 — turbigen (Cambridge, J. Brind), modern meanline code. OPENED.
https://turbigen.org/meanline.html — prose is VAGUE, API is CONCRETE:
> "We consider an axisymmetric streamsurface at an **intermediate position between hub and
>  casing** ... we can calculate the outputs of annulus areas, **mean radii** and flow angles"
but the `MeanLineDesigner.forward()` return contract names that quantity:
> "rrms: (2*nrow,) array — **Mean radii** at all stations [m]."
and the axial_turbine config key is `rrms: # **Root-mean-square radius** [m]`.
=> "mean radius" and "rms radius" are the SAME variable. Supporting, not load-bearing (docs).

## FINDING 7 — WHAT THE CORRELATIONS STATE (per-correlation traceability audit)

| correlation (as we call it)      | does the author state the mean station? | station |
|----------------------------------|------------------------------------------|---------|
| **Conrad** incidence (`f_inc=0.6`), via Kovar 2021 Eq. 13 | **YES, explicitly** | **RMS** (xi) |
| **Aungier** incidence (not called by us) | **YES**, via Kovar Eq. 14-17 | hub+**RMS**+shroud, 1:10:1 |
| **Aungier 1995** (mixing, entrance diffusion, general) | 🛑 **NO — THE AUTHOR DOES NOT STATE IT** | — |
| **Oh, Yoon & Chung 1997** (8 of our terms) | **YES**, nomenclature | **RMS** ("m") |
| **Galvas 1972 / 1973** (NASA) | **YES**, nomenclature + prose | **RMS** ("MF") |
| **Wiesner 1967** (slip) | NO statement found (0 hits) | n/a — slip is at r2 |
| **Daily & Nece 1960** (disc friction) | NO statement found (0 hits) | n/a — r2-based |
| **Jansen** (skin friction, clearance) | **NOT HELD** — cannot check | UNKNOWN |
| **Coppage 1956** | **NOT OBTAINED** — scanned PDF, no text layer | UNKNOWN |
| **NASA SP-36 1965** | **NOT OBTAINED** — scanned PDF, no text layer | UNKNOWN |

### The Aungier gap is notable, not fatal
`aungier_1995_ASME-JTurbo-117_centrifugal-performance.pdf` is **titled** "**Mean Streamline**
Aerodynamic Performance Analysis of Centrifugal Compressors" and uses the phrase in title,
abstract, intro (x3) and nomenclature ("L = blade mean streamline meridional length") — and
**never defines where the mean streamline is.** He defers:
> "Whitfield and Baines (1990) and Cumpsty (1989) contain good recent overviews of mean
>  streamline methods."
(Neither is held.) Kovar 2021 Eq. (14) supplies the missing station for Aungier's incidence
term (xi = RMS), so the gap is filled by a secondary, not by Aungier himself.

## VERDICT

Our RMS evaluation point is **CORRECT, and it is the source-traceable choice** — not arbitrary.

1. **The hypothesis is CONFIRMED-with-a-twist.** "Meanline" DOES properly denote the
   mass-averaged station — and for uniform axial velocity that station **IS the RMS radius,
   identically** (FINDING 1). RMS is not a rival to mass-averaging; it is its closed form.
   So the premise "if the method's meanline is mass-averaged, is RMS right?" resolves to: yes,
   RMS *is* the mass-averaged streamline. The rival that loses is **50 % span**.
2. **It is NOT the 50 % span.** Dixon & Hall name mid-height explicitly as the *approximation*
   and RMS as the *precise* definition; the two coincide only at high hub-tip ratio, and
   HECC's inducer (rh/rt = 0.3749) is nowhere near that regime.
3. **Every correlation author who states a station states RMS** (Galvas/NASA, Oh, Kovar-for-
   Conrad-and-Aungier). Crucially, the incidence loss — the 65x lever — is specified at the
   RMS diameter by BOTH NASA (Galvas 1973, verbatim) and our actually-cited source (Kovar
   2021 Eq. 11-13, xi = rms). Evaluating beta1b at RMS is what those correlations were fitted
   at. **There is no source-traceability defect here.** Had we used 50 % span, there WOULD be.
4. **Where the literature IS inconsistent:** it is inconsistent in *rigour*, not in *answer*.
   Aungier — whose paper is titled for the mean streamline — never defines it; turbigen's
   prose says "intermediate position between hub and casing" while its API says `rrms`. Nobody
   found says 50 % span. So: the term is used loosely and often left undefined, but **no primary
   source we opened contradicts RMS**, and the two that define it precisely (Dixon & Hall;
   Galvas) both say RMS.
5. **Robustness:** a 1/7-power-law BL moves the true mass-averaged radius only -1.21 mm
   (-0.43 deg beta1b) off RMS — an order of magnitude smaller than the 1.60 deg RMS-vs-50%-span
   gap. The RMS choice is insensitive to the velocity-profile assumption. The uniform-Vx
   idealisation is doing no real work.

### TWO SECONDARY FINDINGS (not defects in the number; flagging for the record)
- **`my_scripts/hecc_stage.py:59` comment says "RMS streamline (60.8% span)".** 60.8 % is the
  **radius fraction** (r-rh)/(rt-rh). On `blade_angles.csv`'s OWN `span_pct` column, r_rms sits
  at **56.88 %**. The csv's span_pct is not linear in radius (span_pct=50 -> r=0.077088, but
  radius-fraction 50 % -> r=0.074232). The ANGLE 45.46 is right (beta was interpolated against
  r_le, which is correct); only the parenthetical span label is ambiguous. Two different
  meanings of "span" are in play in this repo and the comment does not say which.
- **The NASA-survey comparison risk in the task brief is REAL and now sharper.** Our model's
  state is at RMS = the mass-averaged streamline. If NASA's row-1 `MEAN` is an arithmetic mean
  over probe immersions, it is a different quantity, and at rh/rt = 0.375 the two are ~10 %
  apart in radius. That confound cannot be dismissed as second-order here. (Establishing
  NASA's side is the parallel task's job — NOT concluded by this one.)


