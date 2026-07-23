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

**FILLED 2026-07-18, after E-R13 ran** (`../new-nasa-data/findings/17-er13d-result.md`,
`../new-nasa-data/findings/13-p4-er13c-result.md`). The pre-committed predictions below were written in `03` §4
*before any number was computed*; they are left **verbatim** as the pre-registration record, and
§4's closing subsection reports which one realised. **§1–3 are unchanged by this fill.**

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

### What happened — outcome **O1** (residual localised, not removed)

E-R13 has run. The archive **localised** the residual and did **not** remove it — the pre-committed
**O1** branch — on three independent legs:

- **E-R13b** (diffuser decomposition, computed during the residual-tool build): the residual sits in
  the **vaned diffuser**; the impeller is within band.
- **E-R13c** (P4, `../new-nasa-data/findings/13-p4-er13c-result.md`): the *same impeller* behind two diffusers — the
  vaned−vaneless PR delta is **over-predicted ≈1.40×, in the diffuser-shaped direction** ("right
  impeller, wrong diffuser"). The 90° bend did **not** rescue the model, exactly as pre-registered.
- **E-R13d** (`../new-nasa-data/findings/17-er13d-result.md`): the clearance slope reproduces the **committed blind
  sign** `d(PR)/d(clearance) < 0`, but its **magnitude is too shallow (D3)** — model ≈ **0.54–0.55×**
  the measured slope, 95 % CIs non-overlapping. **Locked caveat:** with no torque channel this scores
  the clearance-loss **+ leakage SUM** only, and attributes to **neither** mechanism alone.

**HECC did not cross zero.** The pre-committed *withdrawal* wording — *"a model that matches after four
input changes … has been fitted through a side channel"* — is therefore **not invoked**; it stands as
the commitment it was, unused because the outcome it guards against did not occur.

So the claim **strengthens and sharpens**, as pre-committed: "structural but unlocalised" becomes
**"structural, and it lives in the diffuser"** — with the near-design clearance-SUM response shown,
independently, to be **too shallow**.

**The verdict, folded in.** HECC's falsification leg remains **SUSPENDED** (G0, input-side): the
Phase-0 geometry verdict closed *against* us — NASA's design-intent-vs-as-manufactured figure is a
real CFD result (≈2.3 % of stage PR, commensurate with the residual), so the anchor may itself carry
design intent (assumption 3 / `01` F2). P0–P4 **localise and corroborate** the residual; they do
**not** re-open the three-machine sign-split claim. That claim stays where the first paper's own
record leaves it — **confounded** across machine class, Mach number, loading and Aungier's validity
range, breakable only by a **fourth machine we do not hold**; R12 already **refuted slip** as the
cause. What survives — and what this paper reports — is a **localised, thrice-corroborated structural
residual on HECC**, denominated for the first time in **measured** inputs: not a clean falsification,
and honestly not a vindication.

---

## 5. What this paper is *for*

Not "we got more data and did more runs." The contribution is:

**A falsification is only as good as the inputs it is denominated in — and we went and checked ours.**
The first paper claimed a structural residual on assumed geometry, an assumed clearance, and an
anchor whose provenance we had not verified. This paper reports what happened when every one of those
assumptions was replaced with a measurement **that we requested before we knew what it would say.**

That is worth writing whichever way it comes out. **It is the only kind of paper that is.**
