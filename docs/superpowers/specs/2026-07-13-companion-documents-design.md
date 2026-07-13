# Three companion documents to the centrifugal paper

**Date:** 2026-07-13
**Status:** approved, in build

## Why

`docs/paper/tex/main.tex` (81 pp) tells the story. Three things it cannot carry at that length,
and which a reader/referee needs standalone:

1. **Every** equation and correlation, with an explicit USED / NOT-USED verdict on each.
2. **Every** experiment we leaned on, at rig-and-instrument level of detail.
3. A short, blunt statement of what we tried, what came out, and what `turbo-design`
   structurally cannot do — measured against codes documented in the literature we hold.

## Non-negotiable constraints (from the user, verbatim in spirit)

- Facts. No fluff. Engineers, not prosists.
- **A figure is worth 1000 words.** Every document earns its figures.
- **≤ 10 pages each.** Hard.
- LaTeX. Wide tables may go landscape but **must stay in context** — in the section that argues them,
  never dumped at the back.
- Each document tells a story. It is not *Dune*.
- **Every compiled version is reviewed for typographic glitches** — overfull boxes, `??`, orphaned
  floats, broken math, page-count breach.
- **First drafts are written from the CODE and the SOURCE PAPERS, not from the paper's prose.**
  Copying `main.tex` would inherit its omissions. Completeness first; the review loops cut.

## Packaging

```
docs/paper/tex/
  main.tex                 # 81pp paper — UNCHANGED
  refs.bib                 # shared
  generated/numbers.tex    # shared, macro-guarded by tests/validation/test_paper_numbers_tex.py
  companions/
    C1-equations/main.tex    -> C1.pdf   <= 10pp
    C2-experiments/main.tex  -> C2.pdf   <= 10pp
    C3-limitations/main.tex  -> C3.pdf   <= 10pp
    shared/preamble.tex      # one preamble, three documents
    figures/                 # companion-only figures
```

Each companion `\input`s `../../generated/numbers.tex` and cites `../../refs.bib`.
**Never type a number.** The macro guard extends to the companions.

## C1 — Equations and correlations

Source of truth: `turbodesign/centrifugal/{state,geometry,slip,losses,diffusion,components,solver,coefficients}.py`,
`turbodesign/loss/compressor/otac.py`, `data/coefficients.md`. Read the code, not the paper.

Contents:
1. Nomenclature; frame discipline; rothalpy `I = h + W²/2 − U²/2`.
2. The meanline state chain, numbered: inlet → inducer throat → impeller exit (Euler + slip)
   → vaneless → vaned → collector.
3. Slip: Wiesner, Stanitz, Busemann, Qiu — all four written out; exactly one marked USED.
4. Internal losses: incidence (Conrad), skin friction (Jansen), blade loading (Coppage),
   clearance (Jansen), mixing (Aungier), entrance diffusion (Aungier), choke (Aungier).
5. Parasitic losses: disc friction (Daily & Nece), recirculation (Oh), leakage (Aungier).
   State once and enforce: `η = (Δh_Euler − Δh_int) / (Δh_Euler + Δh_par)` — parasitic in the
   *denominator*. Lumping them into `Yp` is the defect, not the fix.
6. Diffusion system: Lieblein `D_eq`, Carter deviation, Stanitz vaneless.
7. **The audit table** (landscape) — the document's spine. Every correlation in the canon and in
   this repo, with a verdict: `USED` / `IMPLEMENTED, NOT USED` / `REJECTED (reason)` /
   `UNREACHABLE UPSTREAM` (the 16 `LossType.Enthalpy` models the compressor solver drops).
8. The frozen coefficient ledger (landscape): value, source, status
   (VERBATIM / DERIVED / UNVERIFIED / PROXY).

## C2 — The experimental database

Full workup — rig figure, meridional geometry, instrumentation **with its stated uncertainty**,
speed lines, every test point, and which measured channel we treat as truth — for:
**Eckardt Rotor O, NASA HECC, NASA CC3.**

Short honest section for **Eckardt Rotor A, LSCC, SRV2**: data held in `data/`, not run, why not.

Figures: crop rig cross-sections/photographs from the NASA reports we hold (public domain —
HECC/CE-18 Braunscheidel, CC3 Skoch, LSCC Hathaway). **Redraw** the Eckardt rig and rotor as our
own vector schematic from published dimensions; Eckardt 1976/1978 is ASME/DLR copyright.

## C3 — What we tried, and where turbo-design stops

1. The chronology, one page.
2. The three signed pressure-ratio errors; why not sharing a sign kills the tuning escape;
   why a non-negative added loss cannot lift the low machine.
3. The structural limits, each paired with how a code documented in the literature we hold
   (Aungier, Oh/Yoon/Chung, Meroni 2018, Zhang 2021, Li 2023, Harrison 2020, Lou 2016) does the
   same thing differently:
   - parasitic work has no currency (`LossType.Enthalpy` → `Yp = 0`, a loss-free impeller);
   - `radeq` integrates in `r` and degenerates at a radial station;
   - `solve()` is non-idempotent (`P0_ratio` is output *and* input);
   - no slip model exists anywhere in the library;
   - the band-area formula adds m³ to m².

No vendor claims. Every comparison traceable to a primary source in `research/papers/`.

## Review loop, per document

Four referees in parallel:
- **physics/units** — dimensional homogeneity, frame, rothalpy, φ=90° validity;
- **provenance** — every equation and coefficient cites a source we actually hold;
- **completeness-against-code** — does any correlation, slip model or coefficient in the repo
  fail to appear in C1? does any machine in `data/` fail to appear in C2?
- **compiled-PDF typography** — overfull boxes, `??`, undefined refs, orphaned floats, ≤10 pp.

Then fix, recompile, re-review. Two rounds minimum; a third if round two lands findings.

## Done means

For each of the three: `latexmk` exit 0, zero LaTeX errors, zero undefined references, zero `??`
in the rendered PDF, zero table overflow, page count ≤ 10, and a referee round that lands nothing.
