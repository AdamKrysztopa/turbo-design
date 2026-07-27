---
name: scientific-paper-writing-skills
description: Plan, draft, revise, and audit scientific manuscripts. Use whenever the user is working on a paper, manuscript, abstract, preprint, thesis chapter, or conference submission; drafting or rewriting any IMRAD section (introduction, methods, results, discussion, conclusion); writing or fixing figure captions, equations, notation, or reference lists; reporting measurements, uncertainties, or model-vs-data comparisons in prose; settling authorship or disclosing AI/LLM assistance; responding to reviewers; or asked to review, tighten, proofread, or "make this sound more scientific." Use it even for a single paragraph or caption — most of the damage in a manuscript is done one sentence at a time.
---

# Scientific Paper Writing

Synthesized from six guides: Hoffman (Harvard, LaTeX/physics — the most operational of the six),
Delvin/Pillay/Newman (eJIFCC 2014), Ecarnot et al. (Eur Geriatr Med 2015), Zhang et al. (Cureus
2018), Nadim (ASJOG 2005), Lee (Baylor 2019). Where they disagree, this skill says so and explains
the tradeoff rather than picking silently — see "Where the guides conflict" at the end.

## Start here: which mode are you in?

**Planning a paper that doesn't exist yet** → §1, then `references/sections.md`.
**Drafting or rewriting a section** → §2 gates, then `references/sections.md` for that section's shape.
**Revising / auditing / "make this better"** → run §3, then `references/style-lint.md` as a checklist.
**LaTeX, figures, equations, bibliography** → `references/latex-figures-refs.md`.
**Journal choice, authorship, ethics, peer review, reporting standards** → `references/publishing.md`.
**Disclosing AI/LLM assistance** → `references/publishing.md`. Required, and the section it goes in
depends on what the model did — writing help is acknowledgements, analysis or figure generation is Methods.

Don't read all four reference files. Load the one the task actually needs.

---

## 1. Before writing a word

**The abstract that ships is written from the finished paper — from a blank page.** Every guide here
agrees on that endpoint. It is also cheaper than it sounds: by then the abstract is largely *assembled*
rather than composed. A sentence or two from the introduction carries the justification, the results
come nearly verbatim from the results section, and the conclusion is the take-home message you have
already had to state. If that assembly is hard, the difficulty is in the paper, not the abstract
(Ecarnot). The hard part is usually only cutting to the word limit.

**Drafting a throwaway abstract early is a legitimate thinking tool** — Hoffman opens with it
specifically "to clarify in your own head the purpose of your paper," and it doubles as the template
for the intro's "Here we show…" paragraph. The danger is not writing it; it is *keeping* it. An
abstract written before the results exist states claims about work not yet done, and it is unusually
durable — it rides into the final manuscript with those claims intact, because editing it feels like
revision and nothing forces the check that would catch the drift.

So the safeguard is mechanical: **at the end, write the real abstract from a blank page**, with the
finished paper in front of you and the early draft closed. Then open the early draft and diff it
against what you wrote. That comparison is diagnostic, and it is the whole reason the early draft
earns its keep — the claims you *expected* to make and didn't are either results worth discussing or
promises the paper still implies but no longer supports. Both are worth knowing before a reviewer
finds them. What you must not do is *edit* the early draft into the final one; that is the path where
stale claims survive.

**Sketch the figures before the body text.** Decide what plots and images exist and how panels are
arranged. Figures are the load-bearing structure; prose is written around them, not the reverse.

**Outline at the paragraph level.** Estimate the paragraph count from the target format (~200 words
each; a 4-page letter is roughly 13 paragraphs). Then tell the entire story in that many stand-alone
sentences — *story, not numbers*. Each becomes the first sentence of a paragraph, and only details
supporting that sentence go in it. Details that turn out to be about a figure belong in its caption.

**Keep a short bold title on every paragraph while drafting** (Hoffman uses a `\ptitle{}` macro; a
LaTeX comment or Markdown bold works as well). Skimming only those titles should reveal the paper's
logical flow with no intervening prose. Hide them before submission — but keep them in the source,
because they make the inevitable revision tractable. This is the single most useful drafting scaffold
in any of the six guides: it makes "this paragraph does two things" visible instead of latent.

**Read one full paper in the target journal** before drafting, for content and style calibration.

Also settle before drafting: target journal, authorship and order, and — if the study isn't done yet —
consider writing the paper *before* running it (Babbs & Tacker). That is pre-registration as a writing
method: it forces the design to confront its own analysis plan while the design is still changeable.

## 2. Two gates that apply to every section

**Gate A — Lang's four reader questions.** Run these before drafting a section and again after:
1. What do readers *already know*? (which terms need no definition)
2. What do they *want* to know? (they read only to learn something new)
3. What do they *need* to know? (include it even when it feels obvious to you)
4. What do they *think they know that is not so*?

Question 4 is the one people skip, and it is the one that matters most when your result contradicts
a widely held belief. Correcting a misconception is a *persuasion* task that needs dedicated text —
reporting the contradicting number and moving on will not do it.

**Gate B — the fractal test.** A reader with one minute reads only the abstract and must get the main
idea. Five minutes: the figures carry more of it. Ten minutes: introduction, first sentence of each
paragraph, and conclusion tell the whole story. If any of those three passes leaves a reader without
the point, that layer is broken — usually the first-sentences layer, and usually because paragraphs
are doing two jobs each.

## 3. Revision passes

Run these as distinct passes. Combining them means each is done badly.

1. **Methods ↔ Results reconciliation.** Every method has exactly one reported result and every result
   has a stated method. No orphans in either direction. Then reorder Methods to match the order of
   Results — Results order is the master, because Results is what the paper is judged on.
2. **Numerical audit.** See §4. Do this as its own pass; it is mechanical and easy to botch while
   also thinking about prose.
3. **Prose lint.** `references/style-lint.md` — banned phrases, voice, tense, acronym budget.
4. **Redundancy sweep.** Remove overlap between body text and captions. When in doubt the information
   belongs in the caption, not the text.
5. **The out-loud test.** State in 1–2 sentences the actual new fact established — what is known now
   that was not known before. Say it aloud, rehearse until it is concise, write it down. If this
   cannot be done, the problem is not the prose. Fuzzy writing reflects fuzzy thinking; inability to
   state the result plainly is evidence of an unresolved question, not a wording problem.

## 4. Numerical reporting discipline

This is where quantitative papers actually fail, and it is largely absent from generic writing advice.

- **Report every quantity consistently across the whole manuscript.** Do not give an exact value in one
  place, a rounded-to-100 value in another, and an exaggerated one in a third. Pick a rounding and hold it.
- **Every number carries units.** Every axis is labelled with units.
- **Space between number and unit**, and around operators: `B = 5 T`, never `B=5T` or `B = 5T`.
- **Abbreviate units only when attached to a numeral.** `2 mm`, `10 min` — but in prose, spell out:
  "we measured length in millimetres." Temperature units are the standard exception.
- **Reasonable significant figures; report uncertainties; state how error was determined.** Explain the
  origin of every error bar, in the figure caption rather than the body text.
- **Never write "significantly" unless it is meant in the statistical sense and can be backed
  quantitatively.** Same for "successfully" — state what happened and let it stand.
- **Check dimensional consistency of every equation.**
- **Disclose all analysis applied to data**, including in captions, and justify every excluded point.
  Excluding points silently is a data-integrity failure, not a style choice.
- **Discriminate what you present — but never suppress conflicting data.** Present representative data
  rather than endless repetition; that licence does not extend to dropping results that disagree.

## 5. Presenting negative, null, or falsifying results

A well-conducted study that does not yield the expected result is a genuine contribution, and the
guides are unanimous that it is publishable. It advances the field by calling widely held ideas into
question, challenging previous findings, or hardening a small body of conflicting data that was
previously dismissed as anecdotal. A sound design means the finding is valid — negative or not.

Practical consequences when the result is a refutation:

- **Reader question 4 governs the framing.** You are asking readers to give up a belief, so the paper
  must engage the belief directly rather than merely reporting the number that contradicts it.
- **State the new fact flatly.** Resist the pull toward hedging your own finding into vagueness. "The
  model does not reproduce X" is a result; "further work may be needed to explore X" is an evasion.
- **Report the falsification as the finding, not as a shortfall.** Framing a refutation as a failure
  invites the reviewer to read it as an incomplete study rather than a completed one.
- **Explain discrepancies with prior work — don't just tabulate them.** Where your result disagrees
  with the literature, the disagreement itself needs a mechanism or an explicit "we cannot presently
  distinguish between these causes," which is an honest and publishable statement.
- **Limitations work in your favour here.** Enumerating them shows the reviewer you know your own
  shortcomings *and* gives you the floor to argue why a given limitation does not undermine the result.
- Caution in the other direction: an experiment nobody has reported is not automatically worth
  reporting. Absence of prior work is not by itself a justified gap — argue the interest, not just
  the vacancy.

## 6. Text, table, or figure?

Default to **text**, and escalate only when prose becomes cumbersome. This inverts the usual instinct,
especially for anyone who can generate plots cheaply.

- One or a few values, or a finding statable in 1–2 lines → text.
- Same variables across two or more groups, structured comparisons, baseline characteristics → table.
- Trends, relationships, or data too complex to interpret in prose → figure.
- Never duplicate in prose what a table or figure already shows. Summarize the finding instead.

Every figure and table must stand alone with its caption. A descriptive title says *why the figure
matters*, not merely what is plotted. Every mark on a figure is explained in the caption — no
unexplained arrows.

## Where the guides conflict

Encoded deliberately, because a rule you can't reason about is a rule you'll misapply.

- **Abstract timing** — this conflict is mostly apparent. Cureus says "always save the abstract for
  last"; Hoffman says "start by drafting your abstract." But Hoffman's step 10 is *"Rewrite your
  abstract"*, and Cureus's own milestone list runs draft → manuscript → abstract revision. Both
  describe the same loop, and every guide agrees the *shipped* abstract is written after the results.
  The only real question is whether an early throwaway is worth writing, and the answer is yes if it
  helps you find your point. §1 resolves it on the mechanism that makes it safe: the final abstract is
  written from a blank page, never edited out of the early one. Note the guides' own verb — Hoffman
  writes "rewrite," not "revise."
- **Journal strategy** — Cureus advises pre-declaring a rejection ladder (Journal A → B → C → D);
  eJIFCC warns that the reviewer pool within a specialty is shallow, so serial resubmission can land
  you with the same reviewer who already rejected you. Both are true. Pre-declare the ladder so
  rejection doesn't stall the work, but treat each rung as a real re-think — addressing the first
  rejection's substance — rather than a reformat-and-resend.
- **Hedging** — Ecarnot endorses softened phrasing ("Smith's study *may* have been underpowered");
  Hoffman bans hedging and demands flat declaratives. These apply to different targets: soften when
  criticizing *others'* work, stay flat when stating *your own* finding. When comparing, prefer
  framing your own strength ("our study had sufficient power to detect…") over attacking theirs —
  the implication lands without the antagonism.
