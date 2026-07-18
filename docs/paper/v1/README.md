# Paper v1 — the pre-archive manuscript (FROZEN)

**Frozen 2026-07-18. Superseded by `../v2/`.**

This directory holds the original centrifugal-compressor manuscript as it stood **before the
NASA HECC archive and the P0–P6 validation campaign landed**. It is preserved verbatim as the
historical record. Do not edit it to today's conclusions — that is what `../v2/` is for.

## Why it is obsolete

Its punchline is reversed by the archive campaign (see `../PAPERS-V2-PLAN.md` §1–2 for the full
obsolete-vs-reusable inventory). In particular:

- v1 says *"we could not identify the mechanism"* / *"the mechanism remains unidentified."* The
  archive campaign **localises** the residual to the vaned diffuser (finding O1).
- v1 reconstructs *"an unpublished internal flow path"* and builds gates it later calls *vacuous*.
  The archive supplies **as-manufactured geometry**.
- v1 quotes *"no value"* from a speedline *"behind an HTTP archive."* That archive is exactly the
  one that landed; the **vaneless build** removes the stage-only confound.

## What is reused, not discarded

The v2 papers carry forward v1's method layer: the C1 equations companion, the uncertainty tiers
(`../01-uncertainty.md`), the experiment-register format, the C2 rig descriptions, and the
macro-only numbers pipeline. Only the *conclusion* layer of v1 dies. The inventory of what
survives is in `../PAPERS-V2-PLAN.md` §2.

## Numbers are a frozen snapshot

`tex/generated/numbers.tex` and `tex/refs.bib` here are **copies**, frozen at the freeze date so
this directory stays standalone-buildable (`tex/build-all.sh`). They are **not** regenerated and
will drift from the live model. The live, guarded pipeline lives one level up at
`../CURRENT-NUMBERS.md` and `../tex/generated/numbers.tex`. Never quote a v1 snapshot number as a
current result.
