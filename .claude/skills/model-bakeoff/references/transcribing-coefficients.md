# Transcribing tabulated coefficients from a scan

Read this when a candidate's coefficients come off a scanned table and a digit is disputed —
OCR mangles them, and the temptation is to resolve the ambiguity by argument rather than by looking.

## The procedure

1. **Render the page at high resolution, crop, magnify, and read the glyph.** This is the whole
   method. Everything below is about what to do with what you see.
2. **If the scan disagrees with the plausibility argument, the scan wins.** Transcribe as published,
   and document the anomaly next to the value.
3. **Distrust the value that makes the table look right.** "It should be monotone" is an expectation.
   Silently correcting a primary source to match an expectation is fitting — performed in the one
   place no reviewer thinks to check.
4. **Before trusting a monotonicity argument at all, check the neighbouring arrays.** The premise is
   often simply false, and checking is cheap.

## Why an argument is not evidence here

A plausibility argument (monotonicity, smoothness, a uniform step) is a claim about what the original
author *should* have published. The transcription step is supposed to record what they *did* publish.
Substituting one for the other moves a free parameter into the data itself, where no later validation
can see it — the candidate now carries a number you chose, while being reported as a published model
with zero free parameters. That is the specific failure this procedure exists to prevent.

## Worked case — Galvas `PREC3`

Blockage 0.10 / M_th 0.2. OCR read `.652`; the expectation was `.642`, defended as "the
monotone-consistent value".

- The 300 dpi scan reads **`.652`**.
- `PREC4` and `PREC5` both *decrease* with Mach, so a non-monotone row is unremarkable — two of the
  five sibling arrays ran the other way and the monotonicity premise was false.

`.652` was transcribed as published, and the anomaly was written down rather than smoothed.
