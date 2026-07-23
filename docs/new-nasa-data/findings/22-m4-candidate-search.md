# M4-1 — Fourth-Machine Literature Search: ranked candidate table

**Status: SEARCH COMPLETE 2026-07-18. Scored against the LOCKED gate `21-m4-acceptance-gate.md`.**
This is the M4-1 deliverable (`../../plans/M4-fourth-machine.md` §3). It ranks every candidate the search
surfaced against G0–G4 and hands the **M4-2 pick-one-or-STOP decision** to the PI. **No pick is made
here** — M4-2 is a separate, PI-visible decision (per the firing instruction).

**Method.** Deep-research harness: 6 search angles → 20 sources fetched → 70 claims extracted →
25 adversarially verified (2-of-3 refute to kill); 25 confirmed, 0 refuted. Pools swept: NASA TM/CR
(HECC/CC3/LSCC lineage + older rigs), Eckardt family, Krain/SRV, RWTH Aachen / Whittle / Lyon /
Darmstadt / Purdue / Notre Dame, ERCOFTAC, open ASME/IGTI. Full transcript + per-agent journal under
`…/subagents/workflows/wf_4793ddf9-9de/`.

> **Gate reminder (do not move it).** A candidate is pickable only if it passes **all** of G0–G4.
> "not found" is a legitimate terminal outcome (`21-m4-acceptance-gate.md`). The PR/Mach coordinates
> below are candidate machines' **literature design values, cited to source** — not model outputs.

---

## Ranked candidate table

| # | machine (source) | class | design PR | Mach regime | Aungier PR≤3.5 | quadrant | G0 pos | G1 measured PR+η | G2 traceable geom | G3 real band | G4 in-capability / t-t not volute | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **RADIVER** — RWTH Aachen IST open test case (Ziegler 2003; IST Open-Testcases page) | splitter-free (15 backswept solid blades) | impeller total PR ~4.07 | transonic inducer, rel. Mach ~0.9 | **out** | **Q_A** | **PASS** | **UNKNOWN** — full-stage perf. measured, but impeller-exit t-t is via 1-D wall-pressure inversion (Traupel), not printed; behind license | **UNKNOWN** — geometry behind signed RWTH license | **UNKNOWN** — behind license | **CONCERN** — headline is full-stage through vaneless diffuser + cross-over bend + **vaned return channel**; clean impeller t-t plane unconfirmed | **ACQUISITION CANDIDATE — the only live lead** |
| 2 | **Creare 8:1** — NASA CR-134782 (Creare, 1975) | splitter-free (19 full blades, 30° backsweep) | 8:1 (design) | transonic inducer, rel. Mach ~1.2 | **out** | **Q_A** | **FAIL** — design/fabrication report; only calculated **total-to-static 77 %**, no measured integral | PASS (geometry published) | **FAIL** — none | **FAIL** — t-s not t-t; transonic needs unvalidated shock path | **HARD FAIL (G1) — ideal geometry, no data (LSCC defect class)** |
| 3 | **NASA 13.65-cm tandem-bladed** — NTRS 19780003059 | **tandem-bladed** (distinct 3rd class) | 6 (design); PR 5.9 measured near surge | transonic | out | **neither** | **FAIL** — tandem is a 3rd blade class; confounds the very axis being isolated | (measured PR exists, off-design near-surge only) | — | — | **HARD FAIL (G0) — fills no target quadrant** |
| 4 | **PoliMi rig** — GT2011-46223 | splitter-free (16 blades) | Π_tt 1.605 | low (Mu 0.775) | in | Eckardt-O (**occupied**) | **FAIL** — no new axis | — | — | probe band only, no integral band | discharges into **volute/plenum** (G4 FAIL) | **FAIL (G0) — duplicates Eckardt quadrant** |
| 5 | **RWTH/MAN process-gas** — ETC2015-084 | splitter-free (15 3-D blades, shrouded) | Π_tt 1.57 | low (Mu 0.87) | in | Eckardt-O (**occupied**) | **FAIL** — no new axis | full-stage return-channel headline | — | — | full-stage, not clean impeller t-t | **FAIL (G0) — duplicates Eckardt quadrant** |
| 6 | **Krain SRV2 / SRV4** — 89-GT-159; J.Turbomach 139(10) | splittered, transonic | π_t12 4.7 (design) | transonic | out | HECC/CC3 (**occupied**) | **FAIL** — no new axis | impeller-only LDV flow-field; design PR, no measured integral | — | **none** (prior rejection reconfirmed) | impeller-only, no stage t-t | **FAIL (G0 + prior) — do not re-propose** |
| 7 | **CFD-only** — arXiv 2404.11828 (pipe-diffuser); Energies 2022,15,181 (low-Φ V&V) | (n/a) | 4.42/4.33 predicted; low-Φ stages | — | — | — | — | **FAIL (G1)** — no physical rig, RANS predictions only | — | — | — | **HARD FAIL (G1) — CFD, not measured** |

**Legend.** PASS / FAIL / UNKNOWN(-pending-acquisition), per `21-m4-acceptance-gate.md` scoring rubric.

---

## The two empty cells after the search

- **Q_A (splitter-free + high-PR)** has exactly **one** non-disqualified lead: **RADIVER**. It clears
  the discriminating gate G0 cleanly, but **every data gate (G1–G4) is UNKNOWN behind a signed RWTH
  license** and cannot be verified from open sources. There is a real **structural risk** that mirrors
  the LUT rejection: RADIVER's published headline is a **full-stage** value through a vaned return
  channel, with the impeller-only total-to-total obtained by a **1-D wall-pressure inversion model**,
  not a direct measurement — so a *clean bladed-stage t-t plane with a published band* (G1, G3, G4)
  may not exist even after paying for the license. **Whether it does is the M4-2 question.**

- **Q_B (splittered + low-PR) is completely empty.** The search returned **no** splittered low-PR
  research stage. Every low-PR machine found is splitter-free (re-occupying Eckardt's quadrant); every
  splittered machine found is the already-held high-PR HECC/CC3 or Krain/SRV or CFD-only.

---

## M4-2 decision surface (for the PI — no pick made here)

Two admissible readings, both consistent with the locked gate:

1. **Pursue RADIVER as an acquisition candidate (→ M4-3).** It is the only lead that passes G0. This
   commits to signing the RWTH IST license, then verifying — *before any solve* — that the licensed
   dataset actually exposes (a) a clean impeller-exit **total-to-total** PR and η, (b) full traceable
   geometry (radii, inducer + exit backsweep, b₂, tip clearance, throat), and (c) a **published
   measurement uncertainty band**. If any of those three is absent, RADIVER fails G1/G3/G4 on
   inspection and the outcome reverts to reading (2). **Leave-one-out holds: it enters as a pure test
   point; the frozen set stays frozen; no capability is added to make it fit** (a validated
   high-subsonic path and confirmation the return-channel measurand is separable would each be their
   own sourced sub-project, `../../plans/M4-fourth-machine.md` §3 M4-3).

2. **Declare the terminal "ceiling" finding (→ STOP).** No open-access machine simultaneously fills an
   empty quadrant **and** clears all four data gates. If the licensing + measurand risk on RADIVER is
   judged too high to clear with adequate provenance, the M4 deliverable is the pre-committed terminal
   result: *"the de-confounding machine is not accessible with adequate provenance"* — the sign-split
   ceiling is confirmed structural and unbreakable with available data. **This is legitimate and
   publishable; it is not a licence to lower the gates.**

**The gate does not bend for RADIVER.** Reading (1) is only admissible because G0 passes and the
data-gates are *acquirable-unknown*, not *failed* — it is an acquisition path, not a softened gate.

---

## Threads worth chasing IF M4-2 picks reading (1) or wants to widen before STOP

(Recorded so a future session need not re-run the sweep. None is a pick; each is an open question.)

- **RADIVER licensed dataset** — does it expose a clean impeller-exit bladed-stage t-t + η with a
  published band + full geometry? (the G1/G3/G4 verification that decides reading 1 vs 2).
- **Creare 8:1** — was the fabricated splitter-free 8:1 impeller **ever aero-tested** in a later
  NASA/Creare LSM report with a measured t-t integral? Would convert ideal Q_A geometry into data.
- **Q_B directed search** — no general-pool splittered low-PR stage exists; a *directed* search of
  older NASA subsonic centrifugal rigs and Darmstadt/Purdue/Notre Dame low-speed splittered rigs is
  the only untried route to the empty cell.
- **"Came stage B"** — a transonic backswept impeller named as a 4th case alongside SRV2-O/CC3/Eckardt-A
  in AIAA JPP 37(1) 2021 (10.2514/1.B37731); uncharacterized here — provenance unknown.

---

*Sources: deep-research run `wf_4793ddf9-9de` (this session). Primary citations per row above; RADIVER
suitability on G1–G4 is UNCONFIRMED pending the licensed dataset (search caveat, logged).*
