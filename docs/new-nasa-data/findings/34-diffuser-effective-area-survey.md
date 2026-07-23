# 34 — W3c · **DIFFUSER EFFECTIVE AREA / BLOCKAGE-vs-MACH: a literature survey**

> **EXPLORATORY — literature + web survey. NOTHING IS ADOPTED.** No coefficient is changed, no
> library code is touched, `diffusion.py` is untouched, `git diff --stat turbodesign/` is **EMPTY**.
> This document maps what the published literature does and does not supply for the object
> `findings/33` identified as missing. It scores no candidate on `Cp` and validates nothing
> (`plans/27` §0.1 binds: the three-machine falsification stands, **M4 is terminal**).

---

## 0. THE QUESTION THIS SERVES

`findings/33` showed the HECC vaned-diffuser static-pressure-recovery collapse is very likely an
**effective-area / aerodynamic-blockage** problem, not a loss-coefficient one: the measured exit
static forces a **model-free minimum EXIT blockage of 0.37–0.43** (`findings/33` §2.3, at the
Carter exit angle), equivalently an **effective exit area of ~33–63 % of geometric** and an
**effective area ratio of at most ≈ 2.0 against a geometric 3.30 / 4.11** (`findings/33` §2.4).
**No candidate in the `findings/32` bake-off carries an exit-area degree of freedom at all** —
every candidate examined was a *recovery* law; Galvas's `B5` is a *throat* blockage **input**, and
D0 has no blockage state whatsoever (`findings/33` §5.1).

The maintainer's specific request: **find every published correlation that gives a vaned- or
channel-diffuser THROAT or EXIT aerodynamic blockage / effective-area ratio as a function of inlet
dynamic conditions** — inlet Mach number, diffuser-inlet (= impeller-exit) velocity, diffusion
ratio, or area ratio. The classic "diffuser throat blockage vs inlet Mach number" literature.

### HECC operating point (from the ledger / tracked findings — never typed from memory)

| quantity | value | source |
|---|---|---|
| impeller-exit absolute Mach | ~1.0–1.3 | `findings/33` intro / ledger |
| diffuser-inlet absolute Mach | ~0.9 | `findings/33` |
| diffuser THROAT Mach, across all vaned lines | **0.479 – 0.829** | `findings/32` §7.1 |
| throat Mach at φ=1.000, 70 % Nc (the collapse rows) | **0.810 / 0.814** | `findings/32` §0, §7.1 |
| geometric AR (`A₆/A₅`, Galvas) / (annulus) | **3.2965 / 4.1120** | `findings/33` §2.4 |
| channel L/W | **2.528** | `findings/33` §2.4 |
| Galvas throat blockage `B5` on 70 % line | **0.02577 → 0.02021** | `findings/32` §4.2 |
| **required EXIT blockage** (model-free lower bound) | **0.372 – 0.425** | `findings/33` §2.3 |
| **required `A_eff/A_geom`** | **0.33 – 0.63** | `findings/33` §2.2–2.4 |

**Note the two-order-of-magnitude gap that frames the whole survey:** the throat blockage the
literature computes (`B5 ≈ 0.02`) and the exit blockage the measurement demands (`≈ 0.4`) are not
the same quantity, and no source found bridges them with a Mach-driven law.

---

## 0.1 THE SHARPENED TARGET: a DISCHARGE COEFFICIENT `Cd = A_eff/A_geom = f(M)` — and its two framings

The object wanted is a **discharge coefficient / effective-area ratio as a function of Mach**:

```
Cd = A_eff / A_geom = f(M_throat)        equivalently   B = 1 − Cd = f(M_throat)
```

with `M` the diffuser-inlet / throat Mach number. This is exactly the Runstadler & Dean 1969
"throat blockage vs inlet Mach number" form, so **that source is priority #1** (§2.2).

**TWO PHYSICAL FRAMINGS — the same thing from two ends, not competitors:**

1. **`Cd = f(M)` — Mach is the TABULATING variable.** This is how the channel-diffuser data is
   *published*: `Cp` maps drawn for fixed throat Mach, blockage, aspect ratio (Runstadler/Kenny/
   Reneau). The blockage/`Cd` is read against a Mach axis.
2. **`A_eff = f(incidence, β_flow − β_vane)` — incidence is the MECHANISM.** The effective throat
   area is set by how far the incoming flow is off the vane. The relevant theory is **"unique
   incidence"** for a transonic/started vaned-diffuser (or cascade) throat: once the throat is
   choked/started, the inlet flow angle is essentially *fixed* by the throat's capacity, so
   incidence and throat Mach are **coupled — as flow rises, incidence goes more negative AND Mach
   rises together.** Framing (1) and (2) are two coordinates on one curve.

> ### 🔑 THE RECONCILIATION WITH `findings/33` — why an effective-area law has the right shape where a loss term did not
> `findings/33` M4/§1 **refuted incidence as a LOSS term**: as a loss it is capped at `f_inc ≤ 1`
> (it can destroy at most 100 % of the incidence kinetic energy), and the droop needed **24–55×**
> that ceiling. **But the SAME incidence, read as an EFFECTIVE-AREA driver, has NO such ceiling** —
> `Cd` can fall to ~0.3 (blockage ~0.7) with no conservation violation, because closing off
> effective area does not require destroying more energy than the flow carries. **This is the one
> mechanism with the correct SHAPE (monotone with flow/Mach/incidence) and no artificial magnitude
> cap.** It is why `findings/33` §2 lands on an effective-area reading rather than a loss one, and
> why the sharpened target is a `Cd = f(M or incidence)` law rather than another `Yp`.

**RANGE ANCHOR (the admission bar for this specific question).** Aggressive diffusers have been
reported with `Cd` as low as **~0.3** (blockage ~0.7); `findings/33` independently forced HECC's
exit effective area to **33–63 % of geometric (`Cd` 0.33–0.63)**. **A correlation is only
interesting here if it REACHES `Cd ≈ 0.3–0.6` at high Mach / high incidence.** A law that bottoms
out at `Cd ≈ 0.9` (blockage ≤ 0.12) **does not cover this operating point** — and this is exactly
where the canonical channel-diffuser data falls short (§2.2): its blockage axis stops at 0.12.

> ### 🛑 DISCIPLINE (DO-NOT-FIT.md §1a) — computed-from-a-correlation is category-2, chosen-to-close is tuning
> `DO-NOT-FIT.md` §1a forbids a throat `Cd` **CHOSEN** to close a gap: it records that a
> `Cd = 0.9066` *"would close the choke gap exactly … IT IS NOT ADOPTED. Cd = 1 throughout"*, and
> that fitting it *"would have hidden an 11.9 % pressure error behind a plausible number."* **That
> prohibition is about a *chosen* number.** A `Cd` **COMPUTED from a published `f(M)` / `f(incidence)`
> correlation** (evaluated from the live flow state, like Galvas's `B5`) is **category-2 model
> selection, NOT tuning** — the same category as running any bake-off candidate. This survey looks
> only for the latter; it proposes no chosen `Cd`. **§1a is not being violated, and this note exists
> so a future reader does not mistake a computed correlation for a fitted constant.** Indeed §1a's
> own conclusion — the discharge-coefficient correlations *"are not available in the open
> literature"* and Harrison *"simply assumes a constant"* — is exactly what this survey confirms for
> the **diffuser** station, one station downstream of the inducer §1a was written about.

---

## 1. THE ADMITTED / BLOCKED TABLE (model-bakeoff §1 four-part standard)

A correlation is **USABLE** only if the source supplies all four: **(1)** the equation or chart,
from a source *actually opened*; **(2)** published coefficients; **(3)** a stated validity range
and whether HECC is inside it; **(4)** something reproducible. Anything failing one is **BLOCKED
with the reason.** Geometry-class mismatch (2-D or conical/pipe data applied to a radial cascade)
is flagged, never silently accepted.

| # | Source | Held? | What it actually supplies | 4-part verdict |
|---|---|---|---|---|
| S1 | **Galvas 1973** (`galvas_1973_NASA-TN-D-7487`), D1 in the bake-off | ✅ opened | `Cp = f(M_th, B_th)` table (digitized from Runstadler N-88) **plus** `B_th` from a flat-plate displacement-thickness estimate. Blockage is a **throat** BL-growth quantity, `≈0.02`, **not** `f(Mach)` and **not an exit area**. | ⛔ **BLOCKED as an effective-area law.** Already the **B4 null** (`findings/32`). Carries no exit-area DOF; its blockage is the wrong quantity *and* the wrong order of magnitude vs the required 0.37–0.43. |
| S2 | **Runstadler & Dean 1969**, *Straight Channel Diffuser Performance at High Inlet Mach Numbers*, ASME J. Basic Eng. **91**(4):397–422 = Galvas ref 8 (Creare Rep. N-88) — **PRIORITY #1** | ❌ ASME PDF 403; **NOT render-confirmed** — description from web + the held Galvas digitization | `Cp` **maps** vs geometry for **fixed** throat Mach `M_t`, throat blockage `B`, aspect ratio `AS`. Ranges: `M_t` `0.2 →` choke; `AS` 0.25 and 1.0; **throat blockage `B` = 0.03–0.12** (i.e. **`Cd` 0.88–0.97**). | ⛔ **BLOCKED. Wrong object, range too shallow, not render-confirmed.** Blockage is an **INPUT axis**, not `f(M)`. **Its `Cd` floor 0.88 never reaches HECC's 0.33–0.63** (§0.1 anchor). Only reachable second-hand via S1. 2-D single-plane-divergence square-throat **geometry-class flag**. |
| S3 | **Runstadler, Dolan & Dean 1975**, *Diffuser Data Book*, Creare TN-186 | ❌ **not held** (WorldCat/Google Books only) | The compiled design-chart edition of S2: `Cp(M_t, B, AR, L/W)` charts, same `B` = 0.03–0.12 axis. | ⛔ **BLOCKED. Not obtained.** Same input-blockage structure and shallow `Cd` axis as S2. Canonical, but a book we do not hold and cannot read. |
| S4 | **Deniz, Filipenco, Johnston, Greitzer & Cumpsty 2000**, *Effects of Inlet Flow-Field Conditions… Part 2 — Straight-Channel Diffuser*, ASME J. Turbomach. **122**(1):11 | ❌ ASME 403; **abstract/summary only** | Argues radial vaned-diffuser `Cp` correlates **uniquely to momentum-averaged inflow ANGLE** (with an availability-averaged inlet total pressure), and that **designing for low inlet blockage confers no advantage**. | ⛔ **BLOCKED as a blockage law — but the most consequential source found (see §2.4).** It argues the object sought is *not* the controlling variable; no equation obtained; the quantity is *inlet* blockage's effect on `Cp`, not *exit* effective area. |
| S5 | **Reneau, Johnston & Kline 1967**, *Performance and Design of Straight, Two-Dimensional Diffusers*, ASME J. Basic Eng. **89**(1):141 | ❌ **abstract only** | 2-D straight-diffuser `Cp` and stability maps vs geometry and **inlet boundary-layer blockage**. | ⛔ **BLOCKED. 2-D geometry-class mismatch, low-speed** (no high-Mach axis), abstract only. Blockage is an inlet input, not `f(M)`. |
| S6 | **Kenny 1969** (pipe/discrete-passage diffuser), ASME J. Eng. Power | ❌ **abstract only** | `Cp` maps vs throat Mach, throat blockage, aspect ratio for **pipe** diffusers. | ⛔ **BLOCKED. Pipe/discrete-passage geometry class**, blockage-as-input, abstract only. |
| S7 | **Cho et al. 2002**, *Development of a performance prediction method for centrifugal compressor channel diffusers*, KSME Int. J. **16**:1144–1153 | ❌ **abstract only** (subscription) | Hybrid method: 4 subregions, 1-D core + **boundary-layer calculation** + incidence loss + empirical residuary `Cp`. | ⛔ **BLOCKED. Abstract only; BL-calculation approach** (same family as Galvas's `B5`), no closed `B=f(M)` law. |
| S8 | **Pampreen 1981** (`pampreen_1981_ASME-JEngPower-103`) — *A Blockage Model for Centrifugal Compressor Impellers* | ✅ opened | **IMPELLER** gross blockage vs a diffusion + curvature + Coriolis parameter, then Richardson number in the radial part; `±6` percentage-point scatter. | ⛔ **BLOCKED. Wrong component.** It is an *impeller* blockage model (blockages at min-velocity point and rotor exit), not a diffuser law; no diffuser-inlet-Mach dependence. |
| S9 | **medic_2017** (`…hecc-rotorcraft`, NASA/CR-2014-218114/REV1) — the HECC design report | ✅ opened | Uses a **fixed assumed blockage `B = 0.95`** at impeller exit (eq. 14); CFD shows performance is **sensitive to aerodynamic blockage near the shroud**; cites S3 (Creare Data Book) in its reference list. | ⛔ **BLOCKED as a law.** `B=0.95` is an assumed constant with no Mach dependence. Valuable as the **HECC-specific confirmation** that exit blockage matters and is *not* modeled by a law. |
| S10 | **agromayor_2019** (`…annular-diffuser-model`), IJTPP 4:31 | ✅ opened | **Vaneless annular** diffuser model; two-zone (Dubitsky–Japikse), Johnston–Dean; global skin friction `0.005–0.010`. | ⛔ **BLOCKED. Vaneless geometry**, not a vaned/channel exit-blockage-vs-Mach law. |
| S11 | **Aungier** 1990 vaned-diffuser paper / 2000 book chapter | ❌ **not held** | His blockage/effective-area treatment lives in the 1990 paper and the 2000 book (and Aungier & Cassin 2003). | ⛔ **BLOCKED. Not held.** The held `aungier_1995` paper is **impeller-only by its own scope statement** (`findings/30` §"Aungier's 1990 vaned-diffuser paper"). Confirmed: no diffuser blockage law in what we hold. |
| S12 | **harrison_2020** (`…slip-work-input`, Purdue PhD) | ✅ opened | Not a candidate — a **negative-result witness**: vaned-diffuser loss/blockage models are "generally proprietary and unavailable in the literature"; blockage modeling is "fundamentally inconsistent with the meanline approach (Japikse 1996)"; blockage "was not considered." | — supports the §3 gap verdict; not scored. |

**No source is ADMITTED as a usable effective-area / blockage-vs-Mach law.** The only source that
is even structurally implementable and already in the model — S1/Galvas — is the B4 null and
carries the wrong quantity (throat, not exit) at the wrong magnitude.

---

## 2. THE PRIMARY SOURCES ACTUALLY OPENED

### 2.1 Galvas 1973 — the Cp table, and why its blockage is not the missing object

Galvas's vaned-diffuser recovery is the `LININT` subroutine: *"interpolates a value of maximum
pressure recovery coefficient `Cp` from a table of vaned diffuser throat Mach numbers and
aerodynamic blockage given as input"* (opened, TN-D-7487 p.33). Blockage `Y1` is an **input axis**
alongside throat Mach `X1`; the table body is `Cp(M_th, B_th)`. The `Cp`-map source is Galvas's
**reference 8 = Runstadler N-88** (see §2.2), *"performance maps reported for single-plane
divergence diffusers with square throats"* (p. of the "Vaned diffuser loss" section).

The throat blockage itself Galvas **estimates from displacement-thickness growth on the vaneless
end walls** — the flat-plate `δ = 0.37·x/Re_x^0.2`, `δ* = δ/8`, `B5 = 2δ*/b` chain already closed
in `findings/32` §4.2. On the 70 % line `B5 = 0.02577 → 0.02021`. **This is a boundary-layer growth
estimate, weakly state-dependent through `Re_x`; it is not a `B = f(Mach)` law, and it produces a
THROAT blockage of order 0.02 — an order of magnitude below the ≈0.4 EXIT blockage the measurement
demands** (`findings/33` §2.3). Galvas is therefore the closest thing to an implementable candidate
and simultaneously the proof that the implementable candidate does not carry the missing degree of
freedom.

### 2.2 Runstadler & Dean 1969 / the Creare Diffuser Data Book — the canonical source, reached only second-hand

`findings/30`/`32` already trace Galvas's `Cp` table to **ref 8: Runstadtler [sic], Peter W., Jr.,
"Pressure Recovery Performance of Straight-Channel, Single-Plane Divergence Diffusers [at] High
Mach Numbers," Rep. N-88, Creare, Inc.** (confirmed on the opened TN-D-7487 reference list, p.).

**Render-confirmation status — reported honestly.** The maintainer asked for the actual chart
confirmed on a **render**, not the abstract. **I could not obtain it:** the ASME full-text PDF
returned **HTTP 403**, and no open full-text copy was reachable. **No equation or chart is
transcribed from the primary.** What *is* render-confirmed is the **held Galvas digitization** of
it (TN-D-7487, opened): Galvas's `BARR` blockage axis is **0.02–0.12** (`findings/32` §4.2) — which
matches the primary's stated blockage axis and is the strongest first-hand statement available.

Web search + one open secondary establish the form and — critically — the **ranges** (description
level; the primary itself is not render-confirmed):

- **Runstadler, P.W. & Dean, R.C., 1969**, *Straight Channel Diffuser Performance at High Inlet
  Mach Numbers*, ASME **J. Basic Eng. 91**(4):397–422. `Cp` presented as **maps vs geometry for
  fixed throat Mach `M_t`, throat blockage `B`, aspect ratio `AS`**. Stated ranges: `M_t` **0.2 →
  choke**; `AS` **0.25 and 1.0**; a range of `L/W` and divergence angle; **throat blockage `B` =
  0.03–0.12.** Notable finding: *no "critical" subsonic inlet Mach above which recovery drops
  drastically.*
- **Runstadler, P.W., Dolan, F.X. & Dean, R.C., 1975**, *Diffuser Data Book*, Creare Inc. TN-186
  (vi + 88 pp. of charts) — **not held**; the compiled design-chart edition of the above.
- **Independent corroboration of the range** from an open 2025 secondary (GPPS-TC-2025 paper 127,
  fetched and read): it uses the sister **conical**-diffuser dataset (Dolan & Runstadler Jr. 1973,
  *Pressure recovery performance of conical diffusers at high subsonic Mach*) and reports the
  **inlet blockage varied 0.03–0.12**, that **blockage is "the most significant parameter
  controlling diffuser pressure recovery"** (a `Cp` loss of 0.15–0.2 across `B` 0.03→0.12), at
  throat Mach levels 0.4 and 0.8. Three reachable descriptions (two web + this) agree the Creare
  blockage axis is **0.03–0.12**.

**Why this does not answer `findings/33`, on THREE counts:**
1. **Wrong object.** In all editions **blockage is an independent INPUT parameter** (each `Cp` map
   is drawn for a *fixed* `B`); nothing predicts `B` — or `Cd`, or exit `A_eff` — *from* Mach. A map
   that returns `Cp` *given* `B` cannot supply the `B` the measurement is missing.
2. **Range too shallow.** The blockage axis stops at **`B = 0.12` (`Cd` = 0.88)**. HECC needs
   `Cd` **0.33–0.63** (`B` 0.37–0.67). **The canonical dataset's floor is ~3–6× too high in `Cd`**
   to reach HECC's operating point — it covers HECC's throat *Mach* (0.479–0.829 inside 0.2–choke)
   but not HECC's *blockage*. Per the §0.1 anchor, that is a miss.
3. **Geometry class + reachability.** 2-D single-plane-divergence square-throat (and the conical
   sister set) vs HECC's radial cascade — a geometry-class flag; and the primary reaches us only
   through Galvas's digitization, which is the **B4 null**. **Primary not render-confirmed.**

### 2.3 Pampreen 1981 — a real blockage model we hold, and it is the wrong component

Opened in full. *"A Blockage Model for Centrifugal Compressor **Impellers**."* It correlates the
gross blockage accumulation of four impellers — at the point of minimum velocity in the blade
channel and at **rotor exit** — against a parameter combining diffusion, flowpath curvature, and
blade-curvature/Coriolis acceleration, with Richardson number governing the radial portion;
scatter `±6` percentage points. **It contains no vaned-diffuser term and no diffuser-inlet-Mach
dependence.** It is a genuine aerodynamic-blockage correlation, but for the impeller — so it is
BLOCKED here on component, not on the four-part standard. (Its `Cp`-recovery cross-references —
Rothe & Johnston rotating-diffuser data, Johnston & Eide — are rotating-channel work, not a
stationary vaned-diffuser blockage law.)

### 2.4 Deniz / Filipenco / Johnston / Greitzer / Cumpsty 2000 — the source that reframes the question

Not held; ASME 403; **abstract/summary level only, no equation obtained.** But it is the single
most consequential find, because it is the modern authority on *exactly* HECC's diffuser class
(straight-channel / wedge-vane) and it argues that **the object `findings/33` is chasing may be the
wrong one**: radial vaned-diffuser `Cp` **correlates uniquely to the momentum-averaged inflow
angle** (with an availability-averaged inlet total pressure), and **designing for low inlet
blockage has no advantage** provided the diffuser runs at an appropriate mean inflow angle. If that
holds, then the controlling inlet variable is **flow angle**, not blockage or Mach — which both (a)
explains why a blockage-vs-Mach law is scarce in the literature and (b) is consistent with
`findings/33` §3's observation that HECC's blade loading runs backwards. **It is BLOCKED as a
blockage law** (no equation reachable; and it concerns *inlet* blockage's effect on `Cp`, not the
*exit* effective area the measurement demands) — but it belongs in any acquisition decision.

### 2.5 medic_2017 — the HECC design report's own answer: a constant

Opened. HECC's design/CFD report computes the impeller-exit radial velocity with `B` as **a fixed
assumed blockage of 0.95** (eq. 14), and separately reports that CFD peak efficiency is **sensitive
to aerodynamic blockage downstream of the impeller, especially near the shroud** (a restagger study
was the only case that reproduced the measured negative diffuser loading). It **cites the Creare
Diffuser Data Book (S3)** in its reference list but uses no `B=f(M)` law. **This is the HECC-specific
confirmation that exit/aerodynamic blockage is a first-order lever here and that even the machine's
own design study modeled it as a constant, not a correlation.**

### 2.6 The incidence / "unique-incidence" framing — the mechanism, and its own gap

The second framing of §0.1 says the effective area is set by flow-to-vane incidence, with a
transonic/started throat coupling incidence to Mach. Searching this explicitly (**"unique
incidence" vaned diffuser / started throat / supersonic cascade**) surfaced the *physics* but **no
implementable closed law `A_eff = f(incidence)` reaching `Cd ≈ 0.3`, and nothing past abstracts**:

- The vaned-diffuser throat flow angle is standardly written `≈ arcsin(A_th/A₃)` and the incidence
  as `β_flow − β_vane` — but that is the **incidence-LOSS** geometry (`findings/33` already tested
  it and it is capped at `f_inc ≤ 1`), **not** an effective-area law. The `arcsin(A_th/A₃)`
  relation *describes* the throat kinematics; it does not *predict* how much area detaches.
- The transonic-cascade "unique incidence" concept (Starken / Lichtfuß lineage for supersonic
  cascades; applied to centrifugal vaned/pipe diffusers) is real theory: once the throat is
  started, inlet angle is fixed by throat capacity, so **incidence and throat Mach move together**
  as flow changes — consistent with the §0.1 coupling. **But no source reachable here converts it
  into a published `A_eff(incidence)` or `Cd(M)` curve with coefficients and a validity range that
  reaches HECC's `Cd` 0.33–0.63.** The modern reviews restate the mechanism qualitatively.

So the mechanism framing is **physically the right shape** (it is precisely why an effective-area
reading has no `f_inc ≤ 1` ceiling, §0.1) **but it, too, is an unmet gap at the level of an
implementable, range-covering correlation.** It is reported as mechanism, not as a candidate.

---

## 3. VERDICT

**Is there a published effective-area / blockage-vs-Mach law that (a) is implementable from what we
can obtain and (b) covers HECC's operating point and predicts the required ~0.37–0.43 exit
blockage?**

> ## 🛑 **NO. This is a mapped gap, and the gap is the result.**

1. **The canonical source treats blockage as an INPUT, not an output.** Runstadler & Dean 1969 /
   the Creare Diffuser Data Book (and Kenny, and Reneau–Johnston–Kline) present `Cp(M, B, AR)` maps
   in which blockage is a *fixed axis*. None predicts `B` — or exit `A_eff` — *from* Mach. They
   answer "given `B` and `M`, what is `Cp`?"; `findings/33` needs "what is the effective exit area?"
   The primary Creare sources are **not held** and the ASME full text is **not reachable past the
   abstract** — so even the object they *do* supply is only reachable second-hand, through Galvas's
   digitization, which is already the **B4 null**.

2. **The blockage the reachable data covers is the wrong quantity, the wrong magnitude, AND too
   shallow a range.** Galvas's computed `B5 ≈ 0.02` is a *throat* boundary-layer displacement
   thickness; the measurement demands an *exit* aerodynamic blockage of ≈0.4 (`findings/33` §2.3).
   And the canonical Runstadler/Creare `Cp` maps — the only published `Cp(M,B)` data reachable —
   have a **blockage INPUT axis that stops at `B` = 0.12, i.e. `Cd` = 0.88**, whereas HECC needs
   `Cd` **0.33–0.63**. Even used ideally, the canonical dataset's floor is ~3–6× too high in `Cd` to
   reach this operating point. No source found supplies a law that both *predicts* `Cd` from Mach
   and *reaches* `Cd ≈ 0.3–0.6`.

3. **Geometry class is a standing flag.** Every channel-diffuser `Cp` dataset in the reachable
   literature is 2-D single-plane-divergence square-throat (Runstadler, Reneau) or pipe/discrete
   (Kenny) — applied to HECC's radial cascade, that is a geometry-class mismatch, exactly the caveat
   `plans/32` §5 already raised about "equivalent 2θ."

4. **The modern authority argues the premise itself.** Deniz/Filipenco 2000 finds straight-channel
   `Cp` correlates to **momentum-averaged inflow angle**, with **inlet blockage a non-advantage** —
   i.e., a blockage-vs-Mach law is not merely missing, it may be the wrong closure. The controlling
   inlet variable in the published straight-channel record is **angle**, not blockage.

**Consistent with `findings/32` B4 and `findings/33` §5.1:** the second clause of B4 —
*no published law covers `Cp` at this operating range* — is sharpened, not retracted. The reason is
now precise: **the object that is missing is an effective-area / exit-blockage closure that no
reachable published source expresses as a function of inlet Mach at all.** Nothing here rescues,
scores, or adopts any candidate; **`git diff --stat turbodesign/` is EMPTY**; M4 remains terminal.

---

## 4. WHAT WOULD BE WORTH ACQUIRING (and the honest limit of acquisition)

| Priority | Source | What it would add | Would it close `findings/33`? |
|---|---|---|---|
| 1 | **Deniz/Filipenco Part 2 (2000), J. Turbomach. 122(1):11** (+ Part 1, 122(1):1) | The straight-channel diffuser's actual inflow-**angle** correlation and its stated Mach/blockage ranges — potentially a *different* and better-posed closure than blockage-vs-Mach. | **Partly.** It could redirect the closure from blockage to inflow angle. It does **not** predict exit effective area. |
| 2 | **Creare Diffuser Data Book (Runstadler, Dolan & Dean 1975, TN-186)** + **Runstadler & Dean 1969** — get an actual render of the `Cp(M,B,AR)` charts | The primary charts first-hand, replacing Galvas's second-hand digitization; lets us read HECC's throat Mach directly off the maps and confirm the `B` axis on a render. | **No — and now we know *why* in advance.** Blockage stays an INPUT axis, and its published axis **stops at `B` = 0.12 (`Cd` = 0.88)**, well short of HECC's `Cd` 0.33–0.63. It cannot supply the exit `A_eff`. Refines S1; does **not** close the gap. |
| 3 | **Aungier 1990 vaned-diffuser paper / 2000 book chapter** | Aungier's explicit vaned-diffuser blockage/effective-area model (the one absent from the held 1995 impeller-only paper). Publishes a numeric validity range (`PR ≤ ~3.5`) elsewhere — HECC is *outside* it, per CLAUDE.md. | **Unlikely, and range-flagged.** Worth reading to confirm whether his blockage closure is Mach-driven; expect a stated-limit failure at HECC's `PR`. |

**The honest ceiling:** the true missing object — **exit effective area as a function of
impeller-exit Mach for a partially/fully-stalled radial channel diffuser** — does not appear to
exist as a published closed-form law in the reachable literature. The best acquisitions would
*reframe* the closure (angle, per Deniz/Filipenco) or *firm up* the incumbent (Creare charts behind
Galvas); **neither is expected to hand over the `0.37–0.43` exit blockage directly.** The gap is
real and publishable as mapped.

---

## 5. PROVENANCE

- Held papers opened via `pdftotext -layout` and read: `galvas_1973_NASA-TN-D-7487`,
  `pampreen_1981_ASME-JEngPower-103`, `medic_2017_NASA-CR-2014-218114-REV1`,
  `harrison_2020_purdue-phd_slip-work-input`, `agromayor_2019_IJTPP-4-31`. Galvas ref 8 identity and
  the `LININT` `Cp(M_th, B_th)` structure read directly off the TN-D-7487 text.
- Web sources (WebSearch; full-text fetch attempted and **failed / 403** for the ASME primaries and
  the MDPI 2025 review, so those are reported at **abstract/summary level only**): Runstadler & Dean
  1969 (ASME J. Basic Eng. 91(4)); Runstadler, Dolan & Dean 1975 (Creare TN-186, WorldCat/Google
  Books); Kenny 1969; Reneau, Johnston & Kline 1967 (ASME J. Basic Eng. 89(1)); Deniz/Filipenco/
  Johnston/Greitzer/Cumpsty 2000 (ASME J. Turbomach. 122(1):1 and :11); Cho et al. 2002 (KSME Int.
  J. 16:1144, abstract via Springer).
- **No equation was transcribed from any source read only via OCR-lossy conversion or reached only
  at abstract level.** Where the primary was unreachable past the abstract it is marked "abstract
  only — form not obtained," per the task's hard rule.
- HECC numbers quoted are from `findings/32` and `findings/33` (themselves from the tracked ledger
  and the D1 driver), never recomputed or typed from memory.
- Nothing adopted; no coefficient changed; `turbodesign/` untouched; not committed.
