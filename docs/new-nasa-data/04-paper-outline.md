# The second paper — short, and it must own the correction

**Status: SKELETON. Sections 1–3 are writable now. Section 4 is a BLANK WITH PREDICTIONS and must
stay blank until E-R13 runs.**

---

## 0. Why the structure is the pre-registration

The agreed shape is: **what we assumed → what it is now → what we changed → what the impact is.**

Three of those four are knowable **today**. Only the fourth is not. That asymmetry is the whole
design of this document:

> **If we let ourselves draft §4 before running, §3 stops being a record of what we changed and
> becomes a story fitted to how it turned out.** Writing §1–3 now, and committing them, is what makes
> §3 falsifiable. It is the same discipline as `03-prereg-r13.md`, in the paper's own voice.

**Therefore: §1–3 are written and committed BEFORE the first solve. §4 is filled in afterwards, and
never edits §1–3.** If §3 needs changing once §4 is known, that change is itself a finding and gets
reported, not absorbed.

---

## 1. What we assumed

The first paper's HECC case rests on inputs we had, at the time, no way to check. Named honestly:

| # | assumption | why it was reasonable then |
|---|---|---|
| 1 | **Design-intent geometry** (hot, no fillets) is an adequate stand-in for the tested hardware | it was the only geometry NASA had published |
| 2 | **Nominal 12 mil exit clearance** | the setpoint was documented; the as-built was not |
| 3 | The **anchor PR = 4.6847 ± 0.0074** is a measurement with a stated band | Braunscheidel 2014 — **⚠️ under verification, `01` F2** |
| 4 | Design-intent **inlet conditions** | no survey was in hand |
| 5 | Seal/leakage flow is negligible or absorbed into the loss set | no data |
| 6 | The **stage** measurand is the only HECC channel available — hence the stage-vs-impeller-only confound the first paper had to *argue around* | the impeller-only data was HTTP-403'd |

**Assumption 6 is the one the first paper flagged as its own worst confound** (doc 37 §5:
*"HECC is currently a STAGE measurand while Eckardt and CC3 are impeller-only — the confound the
paper has to argue around"*).

## 2. What it is now

The archive replaces assumptions 1–6 with instrument readings. **We did not go looking for a
friendlier dataset; we asked NASA for this one in writing, on the record
(`docs/centrifugal/08-email-nasa-hecc-archive-sent.md`), for exactly these reasons, before we knew
what it would say.** That email is the paper's honesty defence and should be cited.

| # | now |
|---|---|
| 1 | As-manufactured (hot, with fillets) coordinates + two inspection reports |
| 2 | As-built clearance — **and a 3.000 mil setpoint/measurement discrepancy** (`01` F4) |
| 3 | The measured vaned map, 147 rows, 7 speeds — **the anchor is checkable against its own instrument** |
| 4 | Stage inlet flow-angle surveys |
| 5 | Backface labyrinth seal ΔP channels, incl. a CLSDP≈0 set |
| 6 | **`TPR30` / `ETA30` — impeller-only, measured, on every row.** Assumption 6 is retired. |

**Plus:** a vaneless build of the *same impeller* — a second, independent stage-level measurement of
one impeller.

**Minus, permanently:** **no torque channel.** Parasitic work cannot be separated from internal loss
by measurement. CLAUDE.md rule 6 stands unaided. **Say so in the paper.**

## 3. What we changed

<!-- To be filled from 03-prereg-r13.md §2-3 AS DECIDED, before running. The four input upgrades are
     a BLOCK, adopted or rejected together on physics grounds (02 §2.1). Record the decision and its
     physics justification HERE, with the date, BEFORE §4 exists. -->

Two changes are certain and need no adjudication:

- **`map_vaned.csv` replaced.** It was a plot digitisation — 20 rows, no provenance, `rpm = 21789`
  attained by no real reading, agreeing with the instrument to < 0.72 % (**~4.5× the ±0.16 % band it
  would have been scored against**). **It was load-bearing for nothing, and that was luck.** Now 147
  provenanced rows. **We report this against ourselves.**
- **The stage-vs-impeller-only confound is retired** on HECC.

The four input upgrades (geometry / clearance / inlet / seal) — **decision recorded here before the
run, per `02` §2.1.**

## 4. What the impact is

> # 🛑 BLANK BY CONSTRUCTION. DO NOT WRITE THIS SECTION UNTIL E-R13 HAS RUN.
> Filling it early is the failure mode this entire directory exists to prevent.

**Pre-committed predictions** (from `03` §4, signed in ignorance):

- **We predict the archive LOCALISES the residual and does NOT remove it** (outcome **O1**:
  residual in the diffuser, impeller within band). Basis: STATUS.md's 400-sample Monte-Carlo over
  the published parameter box found **no point** reproducing the measured speedline — best sample
  missed PR by **15.4 % RMS**. The residual is structural.
- **If O1: the paper's claim strengthens and sharpens** — "structural but unlocalised" becomes
  "structural, and it lives in the diffuser." That is a better paper than the first one.
- **If HECC crosses zero: we withdraw.** Pre-committed wording from `03` §4:
  > *A model that matches after four input changes, each of whose sign we could predict in advance,
  > has not been validated. It has been fitted through a side channel.* The honest write-up is that
  > **the falsification was contingent on inputs we had assumed rather than measured** — a retraction
  > of the claim's strength, not a vindication of the model.
- **If the anchor turns out to be design intent** (`01` F2): **that is the paper.** "We scored a
  model against a target and called it an instrument" is a more useful contribution to the field than
  anything else in this directory, and it is the one outcome we would most like not to be true —
  which is precisely why it is written down here, first, before we know.

---

## 5. What this paper is *for*

Not "we got more data and did more runs." The contribution is:

**A falsification is only as good as the inputs it is denominated in — and we went and checked ours.**
The first paper claimed a structural residual on assumed geometry, an assumed clearance, and an
anchor whose provenance we had not verified. This paper reports what happened when every one of those
assumptions was replaced with a measurement **that we requested before we knew what it would say.**

That is worth writing whichever way it comes out. **It is the only kind of paper that is.**
