# Prose lint and pre-submission checklist

Load this when revising, tightening, or auditing a draft. Most items are mechanically checkable —
work through them as a checklist rather than reading for general impression.

**Contents:** Banned phrases · Voice and precision · Grammar traps · Acronym budget ·
Notation formatting · Pre-submission checklist · Rejection failure modes

---

## Banned phrases

**Amplifiers — delete them outright:** remarkably, very, incredibly, enormously, successfully, unique.

Real facts stand on their own merit without subjective decoration. Worse, hyperbolic language is a
*red flag to editors and reviewers* that you are not confident in the importance of your own work —
it signals the opposite of what it intends.

**Vague claims of non-specific accomplishment — replace with 1–2 factual sentences stating the actual
discovery:** pave the way, shed light on, provide insight into, unveil.

This language signals that you have not yet worked out the conclusion of your own research. If you
have not figured out your conclusion, the reader certainly will not do it for you.

**"Significantly"** — only in the true statistical sense, and only when you can back it quantitatively.

**"Surprisingly," "interestingly," "notably"** — out of place in Results entirely; they are
interpretation, which belongs in the Discussion.

## Voice and precision

- **Active voice.** Beyond concision, this is an *ethics* issue: with passive voice a reader cannot tell
  what you personally did from what you are citing as a prior result. Active voice is a component of
  correct credit attribution.
- **Passive-verb detector:** grep for `is`, `was`, `has`, `have`, `had`. Heavy use is hard to read and
  almost always uses more words to say the same thing.
- **Avoid pronouns where a noun will serve.** Not "that" but "that voltage signal."
- **Add adjectives where there is any doubt.** Not "the modulation" but "the z modulation."
- **Parallel structure in lists and "and" statements** — each item the same part of speech and the same
  category of thing. Not "we demonstrated apples and the observation of bananas" but "we demonstrated
  apples and bananas."
- **No contractions.** "do not," not "don't."
- **Do not reach for unusual words to impress.** Many published papers do this and are worse for it.
- **Every paragraph has a clear topic sentence** and content that supports it.
- **A critical function of technical terminology is economy** — saying a lot in few words. Calibrate
  jargon to the venue: a specialist journal earns technical vocabulary; a general-science audience does not.
- Readers are not looking for elegant prose. They want your findings. Aim for precision, clarity, economy.

## Grammar traps

- **"Only"** is ambiguous by position — place it immediately before what it modifies. "I only bought
  groceries at the store" means I did not also dance there. "I bought only groceries" means I bought
  nothing else.
- **which vs that** — if the sentence does not need the clause, use *which*; if it does, use *that*.
- **fewer** (discrete) vs **less** (continuous).
- **its** (possessive) vs **it's** (it is).
- **affect** (verb) vs **effect** (noun).

## Acronym budget

- Count them. Keep the total small — roughly 5–10 at most. Each one adds reader load.
- Define at first use. Prefer spending a few extra words to writing out a non-standard acronym at all.
- **Do not capitalize a term just to manufacture an acronym.** Not "Scanning Tunneling Microscopy (STM)"
  but "scanning tunneling microscopy (STM)". Not "liquid Mercury (Hg)" but "liquid mercury (Hg)".

## Notation formatting

Incorrect → correct:

| Incorrect | Correct |
|---|---|
| *cos θ* (italic operator) | `cos θ` — upright operator, thin space |
| *T*<sub>*sample*</sub> (italic word subscript) | `T_sample` — upright word subscript |
| `V (rms)` | `V_rms` — upright `rms` |
| "x direction" | "*x* direction" — italic variable, in prose too |
| `Sb2Te3` | Sb₂Te₃ — true subscripts |
| upright `d` in derivatives | italic variables, roman `d`: d*I*/d*V* |
| `B=5T`, `B = 5T` | `B = 5 T` — space between number and unit, spaces around `=` |
| `1st`, `2nd` | 1ˢᵗ, 2ⁿᵈ — consistent superscript ordinals |

Define every symbol either in a previous equation or in the surrounding text, at first use. None of
the six guides advocates a separate nomenclature table — local definition is the recommended practice.

## Pre-submission checklist

**Numerical**
- [ ] Every quantity reported consistently throughout — one rounding, no exaggeration in one place and precision in another.
- [ ] Every number has units; every axis labelled with units.
- [ ] Sensible significant figures; uncertainties reported; method of error determination stated.
- [ ] Origin of every error bar explained, in the caption.
- [ ] Every equation dimensionally correct.
- [ ] All analysis steps disclosed; every excluded data point justified.

**Structure**
- [ ] Every result has a method; every method has a result; orders match.
- [ ] Abstract conclusions match the paper's conclusions.
- [ ] The objective is phrased identically across title, abstract, introduction, discussion.
- [ ] Fractal test passes at one, five, and ten minutes.
- [ ] Redundancy between body text and captions removed.

**Prose**
- [ ] Banned-phrase list swept.
- [ ] Acronyms counted, defined at first use, kept low.
- [ ] Tenses match the reference table in `sections.md`.
- [ ] Paragraph titles reviewed, then hidden (not deleted).

**References and figures**
- [ ] Every reference verified against the original source, not copied from another paper's citation list.
- [ ] Citation style matches the target journal exactly.
- [ ] Figures meet the vector / font-size / colorblind checklist in `latex-figures-refs.md`.
- [ ] Every mark on every figure is explained in its caption.

**Process**
- [ ] AI/LLM use disclosed — cover letter, plus acknowledgements (writing help) *or* Methods
      (analysis, coding, figure generation). No AI listed or cited as an author.
- [ ] Authorship tested against all **four** ICMJE criteria, including accountability.
- [ ] Target journal's author instructions read and every formatting requirement matched.
- [ ] A colleague — ideally outside the immediate group — has read it and pushed back on anything unclear.
- [ ] You can state in 1–2 spoken sentences the actual new fact established.

**On coauthors:** think critically about their claims as well as your own. If you do not understand
something a coauthor wrote, push back until you do, then propose clearer phrasing. Not understanding
your own paper's sentences is a defect regardless of who typed them.

**On LLM assistance:** useful as a "low-pass filter" for grammar and sentence streamlining, fed a few
sentences at a time. It cannot be trusted to structure paragraphs or logical arguments. If any
references were AI-generated, read every one — verify the paper says what the citation claims and
that it is genuinely relevant in context.

Using it at all creates a **disclosure obligation**, and the required location depends on what it
did: writing help goes in acknowledgements, but analysis, coding, or figure generation goes in
**Methods**. See `publishing.md` → "Disclosing AI and LLM assistance". Nondisclosure can be treated
as misconduct, so this is a checklist item, not a judgement call.

## Rejection failure modes

A pre-submission self-audit. Compiled across the guides:

- No important scientific question was addressed.
- The study was not original — the same or similar work already exists.
- The study did not actually test the stated hypothesis.
- A different type of study should have been done.
- The sample was too small, uncontrolled, or inadequately controlled.
- Statistical analysis incorrect or inappropriate.
- Conclusions unjustified by the data.
- Practical difficulties led to compromising the original protocol.
- Undisclosed conflict of interest.
- Writing so poor the science is incomprehensible.
- Formatting and reference errors — i.e. failure to follow directions. A submission riddled with these
  can be rejected outright, regardless of merit.
