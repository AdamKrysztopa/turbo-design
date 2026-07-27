# LaTeX, figures, and bibliography

Load this when typesetting equations, producing figures, or managing references.
Almost all of this comes from Hoffman (Harvard), the only one of the six guides written for
LaTeX-based physical-science manuscripts.

**Contents:** Equations · Spacing and hyphenation · Figure production · Captions and legends ·
Bibliography and BibTeX · File and version hygiene

---

## Equations

- **Number all equations.** But do not separately number each line of a multi-line equation — number
  the final line only.
- **Label and reference everything:** `\label{eqn:name}` / `\ref{eqn:name}`, `\label{tab:name}`,
  `\label{fig:name}` — with the figure label placed *inside* the caption.
- **Punctuate equations as sentence elements.** An equation ending a sentence takes a period.
- **After a mid-paragraph equation, begin the following line with `\noindent`** — otherwise LaTeX
  starts a new visual paragraph where the prose is in fact continuing.
- **Define every symbol** in a previous equation or in the surrounding text.
- **Check dimensional correctness** of every equation. This is on the pre-submission checklist for a
  reason — dimensional errors survive review surprisingly often.

Note: none of the guides mentions `siunitx`, `cleveref`, `subcaption`, or float-placement specifiers.
Unit spacing is enforced by hand (`B = 5 T`). If your project already uses `siunitx`, prefer it — it
enforces the same spacing rule mechanically, which is strictly better than remembering it.

## Spacing and hyphenation

A period mid-sentence makes LaTeX insert a wider sentence-space. Escape it:

| Incorrect | Correct |
|---|---|
| `e.g. correct` | `e.g.\ correct` |
| `Fig. 2` | `Fig.\ 2` or `Fig.~2` |

Use `~` instead of `\ ` where you also want to prevent a line break.

**Check hyphenation in the compiled PDF.** LaTeX sometimes breaks a single letter off the start or end
of a word. Defaults are `\righthyphenmin=3` and `\lefthyphenmin=2`, but these can get reset and allow
dangling single letters.

## Figure production

**Decide the final printed width first,** then build the figure inside a frame of exactly that width.
Starting at the target width is what keeps features legible; building large and scaling down is what
makes 4pt axis labels. Scaling temporarily *up* while working is fine.

**Vector format, with raster data kept raster.** For plots containing image data, use
`rasterized=True` inside `imshow` and save as PDF: annotations, scale bars, axis labels, and lines
stay vector, while image data retains its true pixelation.

**Preserve genuine pixelation — do not let software interpolate.** This is framed as *data integrity*,
not aesthetics: interpolation performed by presentation software is a dishonest representation of the
measurement. Process figures in tools that do not silently resample.

**Fonts:** minimum size 6 in the *final published* dimensions. Sans-serif. Prefer **Arial** over
Helvetica — Helvetica is licensed and installed for a minority of readers, so it may render
incorrectly for most of them; Arial is free and cross-platform.

**Tufte metrics, both to be maximized:**
- data-ink ratio = data-ink / total ink = 1 − (fraction erasable without losing information)
- data density = number of entries in the data matrix / area of the graphic

**Avoid:**
- chart-junk, especially hatching patterns that interact with eye motion to create the perception of
  vibration in a static graphic
- excessive colour
- red-green as the sole encoding — 5–10% of readers are red-green colourblind

**Put words directly on the graphic,** concise and horizontally oriented, so the reader is not forced
to dig through a long caption or the body text to identify the components.

## Captions and legends

- **Every figure and table stands alone with its caption.** Present the information as if the caption
  were all the reader would ever see for that point.
- **A descriptive title says why the figure matters,** not merely what is plotted.
- **The caption describes all sub-parts in order.** Every mark is explained — no mysterious arrows or
  unlabelled features.
- **Every plot needs a legend** covering all symbols and lines; **every image a numerically labelled
  scale bar**; **every image a labelled colorbar with units.**
  - Some journals discourage superimposing the numerical length on the image. Clarity is the goal, and
    journals generally accept the argument for keeping the number on the image.
- **Waterfall plots:** state the offset explicitly, or draw a zero-reference line per trace.
- **Error bars:** explain their origin in the caption, not the body text.
- **Analysis disclosure:** if the data are not raw, all analysis steps go in the caption.
- **Cite copied figures or data in the caption.**
- When deciding whether a detail belongs in the text or the caption: usually the caption.

## Bibliography and BibTeX

**One `refs.bib` for the whole project** — shared by main text and supplement. Separate bib files let
the same paper acquire two different keys and appear twice in the reference list.

**Citation key convention: `AuthorJournalYear`.** Not `Huang2016a` / `Huang2016b` but `HuangNanoLett2016`,
`HuangPRB2016` — recognizable and editable directly from the `.tex` source.

**Alphabetize entries by first author surname** so duplicates become visible.

**Per-entry requirements:**
- Valid DOI on every entry.
- **Delete the `URL` field** unless citing an actual website — exported URLs often carry institutional
  proxy prefixes that break for everyone outside your university.
- **Full author list.** Some reference managers export `{Author1 and Author2 and Author3 and others}`
  and silently drop the rest.
- **Brace-protect capitalization and special characters:** `S\'{a}nchez`;
  `title = {Quantum Anomalous {H}all Effect}`; chemical formulas as `{Bi$_2$Se$_3$}`. Keep chemical
  formatting simple — subscripts in `$$`, nothing more elaborate.
- Strip exported `abstract` and `keywords` fields to keep the file readable.

**Style mechanics:**
- Use the `longbibliography` option so titles appear in the reference list.
- Superscript citations go *outside* punctuation; bracketed citations go *inside*.
- With superscript style, a citation immediately after a number or chemical formula is ambiguous —
  use `Ref.~\onlinecite{Key}` instead, e.g. "…in NdFeAsO₁₋ₓFₓ (Ref. 16)."
- **Check the compiled PDF**: authors, titles, and hyperlinks all correct.

**Sourcing rules (from the clinical guides, but universal):**
- Cite the original research article, not a review that mentions it.
- If a paper you want to cite is itself citing someone else for that idea, go to the original, verify
  it says what you think, and cite that.
- Prefer peer-reviewed sources; avoid web pages, personal communications, and unpublished data.
- Universal truths need no citation; anything not yours and not universal does.
- It is not the journal's job to format or verify your references.

## File and version hygiene

- Fixed filenames: `main.tex`, `supp.tex`, `refs.bib`. **Do not keep multiple versions of the main text.**
- Retire obsolete drafts by renaming with a date (`main-2024-08-01.tex`) and moving them to an
  `obsolete/` folder.
- Use a reference manager, but treat its export as a draft — automated bib output needs manual review.
