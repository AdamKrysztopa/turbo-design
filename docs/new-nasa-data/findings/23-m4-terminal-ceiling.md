# M4-2 — Terminal result: the de-confounding machine is not accessible with adequate provenance

**Status: M4 TERMINAL 2026-07-18.** This closes the M4 fourth-machine validation leg
(`../../plans/M4-fourth-machine.md`) at step M4-2. It is the **pre-committed terminal outcome** named in
the locked gate (`21-m4-acceptance-gate.md`, scoring rubric) and in the plan (§3 M4-2 STOP condition):
*no accessible machine simultaneously fills an empty quadrant and clears all four data gates.* The
sign-split ceiling is **confirmed structural and unbreakable with available data.**

> This is a **legitimate, publishable** result — **not** a failure to be tuned away and **not** a
> licence to lower the gates (`21-m4-acceptance-gate.md`, "The gate does not move"). The gates stood;
> the data did not clear them.

---

## What M4 asked, and why STOP is the answer

The three held machines lock **blade class** to **PR / Mach / Aungier-validity-range**: Eckardt
(splitter-free / low-PR / in-range) sits alone against {HECC, CC3} (splittered / high-PR / out-of-range)
on *every* axis at once (`../../plans/M4-fourth-machine.md` §1; signed errors in
`docs/paper/CURRENT-NUMBERS.md` — regenerated, never recalled). Breaking that confound needs a fourth
machine in an **empty quadrant**: **Q_A** (splitter-free + high-PR) or **Q_B** (splittered + low-PR).
R12 (`docs/centrifugal/46-r12-result.md`) already refuted slip as the residual's cause — not relitigated.

The M4-1 literature search (`22-m4-candidate-search.md`; deep-research run `wf_4793ddf9-9de`) surfaced
**seven** candidates. M4-2 ran them through the locked five-gate gate (G0–G4).

## M4-2 triage — the deterministic result

Six of seven **hard-fail** the gate; one survives G0 only as an acquisition candidate. Verdicts per
`21-m4-acceptance-gate.md` (full evidence in `22-m4-candidate-search.md`):

| candidate | first failing gate | cause |
|---|---|---|
| Creare 8:1 (NASA CR-134782) | **G1** | design/fab report; only a *calculated* total-to-static — no measured integral (LSCC defect class) |
| NASA 13.65-cm tandem | **G0** | tandem is a *third* blade class — fills no target quadrant, confounds the isolated axis |
| PoliMi GT2011-46223 | **G0** (+G4) | duplicates Eckardt's occupied quadrant; discharges to a volute |
| RWTH/MAN ETC2015-084 | **G0** | duplicates Eckardt's quadrant; full-stage return-channel headline |
| Krain SRV2/SRV4 | **G0** (+prior) | occupied HECC/CC3 quadrant; impeller-only; previously rejected |
| CFD-only (arXiv/Energies) | **G1** | RANS predictions, no physical rig |
| **RADIVER** (RWTH Aachen) | — | **G0 PASS**; data-gates adjudicated below |

**Q_B (splittered + low-PR) is completely empty** — every low-PR machine found is splitter-free
(re-occupying Eckardt's quadrant); every splittered machine found is the already-held high-PR HECC/CC3,
or Krain/SRV, or CFD-only. **Q_A has exactly one non-disqualified lead: RADIVER.**

## RADIVER — the license-free pre-screen (why it does not clear the gate)

Rather than sign the RWTH IST license blind, M4-2 ran a **license-free provenance pre-screen** of the
open, published RADIVER record (deep-research run `wf_fee13c61-da5`, this session: Ziegler/Rohkamm/Gallus
ASME J. Turbomach. 125(1) 2003 Parts I & II abstracts; RWTH IST open-testcases page; open CFD-validation
papers GT2012-69636, GPPS, MDPI *Appl. Sci.* 9(8):1619). The pre-screen **lowers no gate, fits nothing,
and spends nothing** — it gathers provenance to inform the license decision. Per-gate result:

| gate | verdict | open-source basis |
|---|---|---|
| **G0** position | **PASS** | Q_A: splitter-free (15 backswept solid blades), high-PR, out of Aungier range (RWTH IST page; MDPI; GPPS) |
| **G1** full-stage? | **CONFIRMED full-stage** | the *published measured* headline (Π_tt, η) runs inlet → impeller → **23-vane wedge diffuser** → plane 8M — **not** a clean impeller-exit plane (GT2012-69636; GPPS; Ziegler Part I) |
| **G1** impeller-exit provenance | **UNKNOWN-BEHIND-LICENSE** | whether the impeller-exit plane (2M, r/r₂≈1.02) t-t is *directly measured* or *1-D-inverted* is not stated openly; that plane is interrogated by **L2F laser velocimetry (velocity, not total pressure)** — leaning toward reconstruction (Ziegler Part I; MDPI; Springer L2F abstract) |
| **G2** geometry | **PARTIAL** | traceable: blades, 23 vanes, r₂, exit backsweep, tip clearances. **Absent openly: inducer radius, inducer blade angle, exit b₂ (a *scored* input — the b₂ rule), throat area** (GPPS Table 1; MDPI) |
| **G3** band | **FAIL on the public record** | the only quantified experimental band is **±1 % on massflow**; **no numeric band on PR or η** anywhere in the open literature, including the primary-paper abstracts (GT2012-69636; RWTH IST page) |
| **G4** same-measurand / capability | **FAIL** | the clean *measured* quantity is full-stage-through-a-vaned-diffuser — scoring it needs a **vaned-diffuser model this code does not have and the gate forbids adding as a knob** (`21-m4-acceptance-gate.md` G4; `CLAUDE.md` rule 8). Inducer transonic Mach (~0.9) also unconfirmed openly |

### The decisive argument: no license outcome yields all-five-PASS

The pre-screen converts RADIVER from "all data-gates unknown-acquirable" to **determinably below a live
acquisition candidate**, because the failure does not depend on what is behind the license:

1. **G3 fails independently of the license.** No PR/η uncertainty band exists anywhere in the open
   record — only massflow. The gate is explicit: *"without a real band the point can be reported but can
   never pass."* There is no evidence such a band exists to be disclosed.
2. **G4 fails on the measurand RADIVER actually publishes.** The one clean, *measured*, headline
   quantity is a full-stage value through a 23-vane wedge diffuser — the wrong measurand for an
   impeller-focused meanline model, requiring an uncoded vaned-diffuser capability that the gate bars as
   a knob.
3. The *right*-measurand plane (impeller-exit 2M) has **unknown provenance** (likely a velocimetry-based
   reconstruction) — the exact shape of the **LUT rejection** already recorded on this programme
   (`docs/DO-NOT-FIT.md` §1f: the clean t-t "is physically taken and NEVER PRINTED").

Even the best achievable license outcome — 2M turns out to be a directly-measured t-t — still fails G3
(no band) and still needs the invented b₂/throat of G2. **RADIVER cannot reach all-five-PASS.** Per the
rubric: *no candidate reaches all-five-PASS and none is a live acquisition candidate → STOP; do not lower
the gates.*

## Terminal finding

**The de-confounding fourth machine (Q_A or Q_B, measured + traceable + banded + in-capability) is not
accessible with adequate provenance.** Q_B is empty; Q_A's sole lead (RADIVER) fails G3 and G4 on the
public record and cannot be rescued by the licensed data. The class ↔ PR/Mach/validity-range confound
therefore **cannot be broken with data obtainable under this programme's integrity rules.** The
signed-stage-PR sign split across Eckardt / HECC / CC3 (`docs/paper/CURRENT-NUMBERS.md`) stands as a
**structural, unattributed residual** — the model remains falsified on the map under one coefficient
set, and that is the result.

## Integrity ledger (what M4 did NOT do)

- **No coefficient was changed; nothing was fitted.** The frozen set is untouched.
- **Nothing was un-falsified.** The HECC falsification leg stays SUSPENDED.
- **No gate was lowered** to admit a close-but-failing candidate.
- **No license was signed and no money spent** — the adverse verdict was reachable from the open record.
- **No number was typed as a result.** Model errors are cited to `docs/paper/CURRENT-NUMBERS.md`;
  RADIVER's geometry/PR figures are candidate-literature values cited to their open sources.

## Provenance

- Gate: `21-m4-acceptance-gate.md` (LOCKED 2026-07-18). Candidate table: `22-m4-candidate-search.md`.
- M4-1 search: deep-research run `wf_4793ddf9-9de`. RADIVER pre-screen: deep-research run
  `wf_fee13c61-da5` (this session; 5 angles → 15 sources → 25 claims adversarially verified, 20
  confirmed / 5 refuted). Per-agent journal under
  `…/subagents/workflows/wf_fee13c61-da5/journal.jsonl`.
- Open threads deliberately **not** pursued (recorded in `22-m4-candidate-search.md` "Threads worth
  chasing"): a directed Q_B search of older NASA subsonic / university splittered low-PR rigs, and
  whether the Creare 8:1 impeller was ever aero-tested. None is a live acquisition candidate today; a
  future session may reopen M4 if such a machine surfaces with measured + banded provenance.

---

*M4 is closed. Per the master sequence (`../../plans/M4-fourth-machine.md` §"Master sequence"), v2
documentation (Steps 2–3) may now begin, folding this outcome in as the closed de-confounding gap.*
