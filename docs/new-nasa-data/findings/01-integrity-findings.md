# What the archive says about work we already shipped

**Status: findings, not conclusions. Two of the three are open. Nothing here is adopted.**

The archive is the first independent check on inputs we have been using for months. It is therefore
first an **audit of us**, and only second a source of new physics. This file is the audit. It is
deliberately the first thing in this directory, because two of the items below can move the paper's
headline number and one of them could move its anchor.

---

## F1 — `data/hecc/map_vaned.csv` is a plot digitisation, not measured data ⚠️ CONFIRMED

**Established by computation against the archive this session.**

| check | result |
|---|---|
| Agreement with the archive's real 100 % Nc line | **< 0.72 % in PR, < 0.62 % in ṁ, < 0.003 in η** — the same physical speedline |
| Rows exactly reproducible from the archive | **0 of 20** |
| Distinct nearest neighbours for 20 repo rows | **16** — three rows collapse onto archive RDG 3303, three more onto RDG 5098 |
| The file's constant `rpm = 21789` | attained by **no** archive row (archive `NCRPM` = 21747.0–21787.2 on that line, mean 21766.0) |
| Provenance header | **none** |
| Repo code referencing it | **zero** |

**Contrast — `flowpath_hub.csv` / `flowpath_shroud.csv` match the archive's design-intent hot
flowpath EXACTLY: 350/350 and 310/310 coordinates at 7 decimal places.** Geometry provenance is
provably clean. The map's is not.

### What this does and does not mean

**It does NOT invalidate the falsification.** The paper's anchor is the HECC *design point* from
Braunscheidel 2014 with a stated ±0.16 % band (`docs/paper/CURRENT-NUMBERS.md` §2) — not
`map_vaned.csv`, which no code reads. The digitisation sits in a file the result does not use.

**It does mean we have been carrying an unprovenanced number file on a branch whose first rule is
"NEVER TYPE A NUMBER".** And the digitisation error (< 0.72 % on PR) is **~4.5× the stated ±0.16 %
band** — so had it been load-bearing, it would have been fatal. It was luck, not discipline.

**Action:** the archive supersedes it — **147 points over 7 speeds vs 20 points on 1 speed**, with
provenance. Replacing it is a strict improvement that touches no result. It is **not** a fitting
decision and needs no pre-registration, *provided* the replacement is a mechanical extraction with a
provenance header and no coefficient moves. Guard it with a test.

---

## F2 — 🛑 IS THE ANCHOR MEASURED, OR IS IT DESIGN INTENT? **OPEN — HIGHEST STAKES IN THIS DIRECTORY**

The entire falsification rests on one comparison (`docs/paper/CURRENT-NUMBERS.md` §2):

> stage PR_tt: model **4.806220575239092** vs measured **4.6847 ± 0.0074** → **+2.59 %, 16.4× the
> 2σ band — FALSIFIED beyond the instrument.**
>
> *(Re-quoted from the generator after W3c F1 `f0c8618`; it read **4.77581004112902, +1.94 %,
> 12.3×** when F2 was opened. F2's question — is the anchor measured or design intent? — is
> untouched by the change.)*
>
> "**PR IS THE ONLY CHANNEL A SOURCE GIVES US A BAND FOR.** […] **The falsification rests on PR —
> the only channel whose band is the source's.**"

But `docs/centrifugal/37-hecc-vaneless-acquisition.md` §2, quoting the held users guide, says the
vaneless design point was **MEASURED** and contrasts it *in the same paragraph* with the vaned
stage's **10.85 lbm/s / PR 4.68 / η 82.1 %, "which ARE Medic's design intent."**

**4.68 is the vaned number. Our anchor is 4.6847.**

> ### If the anchor is design intent rather than an instrument reading, the model is being scored
> ### against a *target*, not a *measurement* — and "FALSIFIED beyond the instrument" is not a
> ### statement the source supports.

This is not a hypothetical: the archive contains the actual measured vaned map (147 rows). **The
anchor is now checkable against the instrument that produced it.** Three outcomes:

- **(a) 4.6847 is measured** → anchor stands, k = 12.3× stands, the paper is unharmed and now
  independently corroborated. Best case, and it costs one query.
- **(b) 4.6847 is design intent, and the measured value is close** → the *number* survives, the
  *claim* must be reworded, and the band must be re-sourced. Moderate.
- **(c) 4.6847 is design intent and the measured value differs materially** → the headline error
  changes. **The paper's central number is wrong.**

**No further work in this directory is worth doing until F2 is resolved.** Everything downstream —
the decomposition, the differential test, the second paper — is denominated in this number.

**Owner:** sources/provenance review, in flight.

---

## F3 — The archive may restate our uncertainty band — in either direction. **OPEN**

`k = err / band` is the paper's verdict function. We use **±0.16 % (2σ), stated, Braunscheidel 2014**.
Doc 37 records **GT2023-103128** stating **±0.55 % on PR** and **±0.78 % on ṁ** for the *vaneless*
configuration — **3.4× wider**.

If the archive's own stated band on the vaned data is wider than ±0.16 %, **k shrinks** and the
falsification weakens — and we must report that against ourselves. If it is the same or tighter, the
result strengthens. **We do not get to pick.** Resolve before `03` is signed.

Related, and already known: `CURRENT-NUMBERS.md` §1 flags that **Eckardt's ±1.5 % band never states
its coverage factor** — "*If it is 1-sigma, this machine is INSIDE its instrument and the sign split
DIES.*" The archive cannot fix Eckardt. That vulnerability is untouched by anything here.

---

## F4 — `TCEXSET − TCEX1 = +3.000 mil exactly`. **OPEN**

Holds in the vaned and vaneless-BMI data; **0.000** in the transition-duct data. If the vaned
"12 mil" line is really ~9 mil, every clearance-sensitive comparison we make is offset — and
clearance is one of the four knobs that could move HECC by ~2 pp. An exact 3.000 smells like a
setpoint-vs-measurement convention, not physics. **Must be resolved from the Read-Me before any
clearance work.** Do not guess.

---

## F5 — Three traps in the archive that fail silently

| trap | consequence if missed |
|---|---|
| Survey filename `TPR` is impeller `TPR30`, **not** stage `TPR70` — verified across all 73 files | up to **26 %** wrong (2.793 vs 3.531) |
| Row 1 of every survey file is `MEAN`, not an immersion | corrupts any survey integration |
| **No torque channel exists in any of the three dictionaries** | **parasitic work cannot be separated from internal loss by measurement.** CLAUDE.md rule 6 says these are different physics; the archive does not break that confound |

F5's third row is a **permanent limit**, not a task. It bounds what `03` may claim.
