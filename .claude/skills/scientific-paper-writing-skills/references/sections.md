# Section-by-section templates

Load this when drafting or restructuring a specific IMRAD section.

**Contents:** Title · Abstract · Introduction · Methods · Results · Discussion · Conclusions ·
Tense reference table · The one-formulation rule

---

## The one-formulation rule (applies across every section)

Choose one phrasing of your objective and use it in the introduction, methods, results, discussion,
abstract, and partially in the title. Do not vary it for stylistic freshness. Repetition here is not
a flaw — it demonstrates you know what you are talking about and eliminates the reader's suspicion
that two slightly different phrasings mean two different things. The instinct to avoid repeating
yourself is the enemy of clarity in technical writing.

---

## Title

- Precise, accurate, specific, truthful. No jargon or abbreviations — the title drives indexing and search.
- State the main finding directly ("X reduces Y") rather than framing it ("a report of...", "a study on...").
- Lead with the most distinctive element if that is what differentiates the work.
- Generic terms, not brand or commercial names.

## Abstract

**Written from the finished paper, on a blank page.** Drafting a throwaway abstract early is fine and
often useful, but the final one is composed fresh and then diffed against the early draft — never
edited out of it. See SKILL.md §1: a draft written before the results exist carries claims the results
may never support, and it is unusually good at surviving revision with those claims intact.

Assembly, not composition: the justification reuses a sentence or two from the introduction, the
results come nearly verbatim from the results section, the conclusion is the take-home message. If
that is hard, the problem is in the paper.

Self-contained: it must work for a reader with no access to the full text. Many readers will read
nothing else.

**Five content slots:** justification for the study → objectives → basic methods → specific results →
major conclusions. Give a result for every method mentioned; primary endpoint first, then secondary.

**Length is journal-dependent** and the guides disagree, so check the target:
- descriptive, ~150 words, single paragraph — theoretical, methodological, or review articles
- informative, 150–250 words, unstructured — most common
- structured, 250–300 words, headed sections

**Prohibitions:** no references; no figures, tables, or illustrations; no discussion or judgemental
statements ("surprisingly, we observed…"); no lengthy literature framing. Abbreviations only if
defined — and each definition costs space that more important information could occupy, so prefer
spelling out.

**Mechanical check:** conclusions in the abstract must match the conclusions in the full report. This
is a direct comparison you can perform, and a common failure.

## Introduction

**Canonical three-paragraph shape (physics/engineering):**
1. General pedagogy and motivation — why this area matters, applications.
2. Literature review — what is known, and the *crucial gap*.
3. "Here we show…" — close to the abstract, possibly with additional detail.

**Equivalent four-part formulation (clinical/general):** background (present tense) → problem statement
(the specific gap, citing conflicting or incomplete prior data) → activity statement (hypothesis and
what you did, past tense) → forecasting statement (what the reader will learn).

Some guides additionally require the principal results to appear in the introduction. Follow the
target journal's convention; when in doubt, include them — it costs little and the fractal test rewards it.

**The named failure mode:** poorly defined background and problem setting are the two most common
weaknesses in introductions. Both stem from the false assumption that peer readers already know what
the issue is and why solving it is necessary. If the problem is not stated in an understandable way,
the reader has no interest in your solution.

**Citation density is venue-dependent.** Clinical journals: cite only what establishes the rationale
and protocol. Basic-science journals may justify a longer introduction when the work combines several
approaches each needing its own background. Either way — not an exhaustive review.

Budget realistically: a thorough literature search can take a focused week per introduction paragraph.
Use placeholder citation keys while drafting and resolve them later rather than breaking flow.

## Methods

Enough detail that a competent peer can replicate the work from the paper alone.

**Order:** study design → population/subjects/samples (inclusion, exclusion, selection) → primary and
secondary endpoints and how each was measured → materials and equipment (supplier and location) →
statistics.

- **Published method** → cite it and give a brief account. Cite the *original* paper, not a review that
  mentions the method without describing it.
- **Modified method** → detail the modification *and* validate its accuracy, precision, and repeatability.
- **Proxies and surrogate endpoints** → demonstrate validity or cite a study that established it.
- **Ethics** (where applicable): approval body, informed consent, trial registration number.

**Statistics paragraph — five required components:** how data are reported (mean/median/centiles);
how subjects were assigned to groups; which comparison tools and why (parametric vs non-parametric,
paired vs unpaired); the power calculation used to size the sample, *together with the α level*; the
software package used.

Consult a statistician when devising the protocol, not after the data exist.

**N placement:** retrospective studies report final N in Methods (it describes the data source);
prospective studies report it in Results (it is an outcome).

**Final-draft step:** reorder Methods to match the order of Results. Methods ordering is slaved to
Results ordering, not the reverse.

## Results

The new information — everything else in the paper is judged against it. The Introduction and Methods
explain why and how you got these; the Discussion explains what they mean.

- **Open with the big picture**, then detail. Do not restate method details here.
- **Report findings only.** No interpretation. No "surprisingly," "interestingly," "notably" — these
  are Discussion moves and read as out of place here.
- **Same order and subheadings as Methods.** One result per method, one method per result.
- **Order the data as a trail of investigation** — walk the reader down the same mental path you took.
  The diagnostic: if a reader cannot see why a given measurement was taken at the point it appears,
  the ordering is wrong.
- **Report unanticipated events, protocol deviations, and missing data**, with explanations. Losses
  of participants, reagent substitutions, and lost data belong here, disclosed — not silently absorbed.
- Past tense throughout.

## Discussion

The hardest section to write, and a common basis for rejection. There is no correct length.

**Six-slot ordering template:**
1. Summarize the main results in one or two paragraphs, and how they bear on the hypothesis — using
   the same wording as the stated objective.
2. Interpret the results and show how they fit into an overall scheme.
3. Compare with other investigators' results, and **explain the differences observed** — a bare
   tabulation of disagreement is not an explanation.
4. Discuss what new hypotheses or experiments the results motivate.
5. State how the work advanced understanding of the problem posed (may sit in concluding remarks).
6. State limitations and the steps taken to reduce them (may sit in concluding remarks).

**Rules:**
- Do not simply restate the Results.
- Do not over-generalize. "20 of 25 subjects experienced X" does **not** license "80% of subjects
  experience X" — that shift betrays the original data. "Our results indicate X may have significant
  adverse effects" is the honest form.
- Keep theoretical projections proportionate to the scope of the work. Leave most speculation to the reader.
- Criticize prior work by framing your own strength rather than their weakness: "our study had
  sufficient power to detect…" rather than "Smith's study was underpowered." The implication lands
  and the antagonism does not.
- Present a summary of evidence for each major finding.
- End with succinct concluding statements — this is often what readers remember.

**Limitations paragraph** — write it deliberately. It shows reviewers you are aware of your own
shortcomings, and it gives you the floor to argue why a supposed limitation may not undermine the
result. Omitting it does not hide the limitation; it just lets the reviewer raise it first.

## Conclusions

Include one even when the journal's structure does not demand it, and even in methodological reports.
Do not extend conclusions beyond what the results directly support.

---

## Tense reference table

| Purpose | Tense | Example |
|---|---|---|
| Current state of knowledge | Present | "Cancer is a common disease" |
| Others' published observations | Past | "Smith et al. showed that drug A reduced…" |
| Process begun, not complete | Present perfect | "Several researchers have investigated…" |
| Something not yet done | Present perfect | "It has not yet been determined whether…" |
| Hypothesis | Past + present | "We hypothesized that drug A increases the risk of bleeding" |
| Objective | Past | "We aimed to measure…" |
| Methods | Past | "We performed…", "we recorded…" |
| Results | Past | "Serum creatinine was correlated with…" |

Note the wide scope of the past tense: use it for everything you actually did, **including statements
of your expectations or hypotheses**, and for the work of others you cite.
