# Publishing: journals, authorship, ethics, peer review

Load this when choosing a venue, settling authorship, preparing a submission, or responding to reviewers.
This is process rather than prose — none of it affects how a sentence reads, all of it affects whether
the paper is read.

**Contents:** Journal selection · Reporting standards · Authorship · Ethics and integrity ·
Submission · Peer review · Project mechanics

---

## Journal selection

**Choose the target journal before you start writing**, then read its instructions to authors — word
and figure limits, citation style, abstract type. Formatting to a venue you have not chosen means
formatting twice.

**Match ambition to reality.** "Testing the waters" at a journal well above the work's level costs
months and consumes reviewer goodwill.

**The two guides conflict on rejection strategy, and both are right about something:**
- Pre-declare a ladder (Journal A → B → C → D) so a rejection does not stall the project while you
  deliberate. Rejection is an expected outcome, not a verdict.
- But the reviewer pool within a specialty is *shallow*. Serial resubmission can route your paper back
  to the reviewer who already rejected it — now looking at a manuscript that ignored their critique.

The synthesis: keep the ladder, but treat each rung as a genuine revision that addresses the previous
rejection's substance. A reformat-and-resend is the case the shallow-pool warning is about.

**Consider a pre-submission enquiry.** A short "would you be interested in…" letter to the editor can
save hours of formatting if the fit is poor.

**Prefer one substantial paper to several incremental ones.** Slicing a study into least-publishable
units produces a set of average papers instead of one important one.

**Reader levels — design for all three.** Some readers see only the title; some the title and abstract;
some read for full understanding. This is why the title and abstract must each stand alone, and why the
fractal test in SKILL.md matters.

## Reporting standards

Use the community reporting statement matching the study type. It assures editors and reviewers that
the essential elements were addressed, and it speeds review:

| Study type | Statement |
|---|---|
| Randomized controlled trials | CONSORT |
| Systematic reviews / meta-analyses | PRISMA |
| Observational / epidemiological | STROBE |
| Non-randomized interventions | TREND |
| Diagnostic accuracy | STARD |
| Genetic association | STREGA |

These are clinical and epidemiological instruments. For physical-science, engineering, or computational
work there is usually no mandated equivalent — the load is carried instead by the replicability
standard in Methods, the numerical discipline in SKILL.md §4, and explicit disclosure of analysis and
exclusions.

**Manuscript type** also needs deciding up front — original research, technical report, brief report,
case report, methodological, theoretical, or review (narrative / systematic / meta-analytic). It
determines length, structure, and abstract format.

## Authorship

**Settle authorship and order early** — the guides flag this as commonly and damagingly neglected.
Deciding after the work is done turns a technical question into a political one.

**ICMJE criteria — there are FOUR, and an author must meet all four:**
1. Substantial contribution to conception/design, or to acquisition/analysis/interpretation of data; AND
2. Drafting the work or reviewing it critically for important intellectual content; AND
3. Final approval of the version to be published; AND
4. Agreement to be accountable for all aspects of the work — that questions about the accuracy or
   integrity of any part are appropriately investigated and resolved.

Criterion 4 is the one usually dropped, and dropping it inverts the test: it is what makes authorship
a claim of *responsibility* rather than of contribution. Everyone who meets all four must be listed;
everyone who does not must be acknowledged instead.

Funding, data collection alone, or general supervision do **not** by themselves qualify.

**Order:** the first author should be whoever is most responsible for the work — this is the one
invariant. Last-author-as-senior is a regional convention, not universal, and at least one of the
guides actively discourages it.

**Acknowledgements** should state who did which parts of the experiment and analysis, and who wrote the
paper. Include grant award numbers and funding sources.

## Ethics and integrity

- **Plagiarism** — including paraphrasing another's words too closely, which can qualify. Restate ideas
  in your own words and cite; direct quotation and footnoting are not normal practice in research papers.
  Copying the *formatting style* of published tables and graphs is fine and is not plagiarism.
- **Data integrity** — describe acquisition and analysis fully, including essential parameters in
  captions, and justify every excluded data point.
- **Image processing** — describe any processing applied. Interpolation that misrepresents resolution
  is an integrity issue.
- **AI-generated references must be individually verified** — read each one and confirm it says what
  you claim and is relevant in context. Citing AI-generated material as a primary source is not
  acceptable.

## Disclosing AI and LLM assistance

ICMJE Recommendations §II.A.4 (and the dedicated AI section added January 2026). This is now a
compliance requirement, not a courtesy: **nondisclosure "may require corrective action and may be
construed as misconduct."** Verified against icmje.org, 2026-07-27.

**AI is never an author.** Not an author, not a co-author, and never cited as one. A model cannot be
responsible for the accuracy, integrity, and originality of the work, so it cannot meet criterion 4
above. Humans remain solely accountable for everything submitted, including any text or image the
model produced — and for asserting there is no plagiarism in it.

**Disclose at submission, and the location depends on what the AI did:**

| What the AI was used for | Where it is disclosed |
|---|---|
| Writing assistance, language polishing, translation | Acknowledgements |
| Data collection, analysis, **coding**, classification, **figure generation** | Methods |

Either way it also goes in the **cover letter**. The two locations are not alternatives — describe
the use in the cover letter *and* in the appropriate section of the manuscript.

**The Methods branch is the one quantitative papers get wrong.** "We used an LLM to help write"
lands in acknowledgements and feels like the whole obligation. But a paper whose solver was written,
whose numbers were generated, or whose figures were produced with model assistance has a *methods*
disclosure to make, describing the use specifically enough that a reader can judge it. Check which
branch you are in before writing the acknowledgement and assuming you are done.

Check the target journal's own policy as well — publishers layer their own forms and wording on top
of ICMJE, and some require a named statement section.
- **Conflicts of interest** — disclose. Where an industrial sponsor may veto publication or press for
  changes to conclusions, settle that *before* starting the contracted research.
- **Ethics approval and consent** where applicable, with trial registration number.

## Submission and peer review

- **Never submit to more than one journal simultaneously.**
- **Outcomes:** accept / accept with minor revision / accept with major revision / reject. Most editors
  explain a rejection — use that before resubmitting elsewhere.
- **Formatting errors can sink an otherwise sound paper.** A submission riddled with formatting or
  citation faults may be rejected outright.
- See `references/style-lint.md` for the full rejection-failure-mode list as a self-audit.

## Project mechanics

**Milestones worth naming explicitly:** literature search complete → data analysis complete →
[optional: throwaway abstract draft, as a thinking tool] → manuscript draft → final abstract written
from a blank page → submission in journal format → manuscript revision and resubmission.

(This matches the source guide's own ordering — its early item is a *draft* and its later item is
*abstract revision*, after the manuscript. As a deadline list that is fine; as a writing instruction
it needs SKILL.md §1's mechanism, which is that the final abstract is composed fresh and diffed
against the early draft rather than edited out of it.)

**Deadlines** should be agreed by the group and recorded somewhere referenceable. "Tomorrow" is
variable; deadlines are constant.

**Collaboration order matters.** Shared live documents invite procrastination and produce piecemeal,
incoherent citation placement. Compile the initial rough draft first, *then* move to collaborative
editing for revision. Keep citations in a reference manager throughout.

**Beat writer's block by starting with what you already know** — usually Methods or Introduction. If a
protocol, pre-registration, or grant application exists, draft from it; that text was already written
to describe this work.

**Present the work orally to colleagues before writing.** It gauges whether the work is publishable at
all and reliably reshapes the paper — the questions people ask are the questions reviewers will ask.

**Before starting, know:** the elevator pitch, whether the study is genuinely original, which manuscript
category it belongs in, who can help with analysis (statistician, librarian), how often the team will
review progress, and the backup plan if it is rejected.
