# Finding 39 — M5 Step 2B: corroboration attempts, and the roster limit they expose

**Date:** 2026-07-23 · **Branch:** `feat/nasa-hecc` · **Follows:** finding 38 (the HECC transfer double null).

The transfer test (finding 38) established the double null on **one** held vaned-diffuser stage
(HECC vaned). This step asked whether the other held datasets corroborate it. The honest answer:
**they cannot extend the vaned-diffuser recovery test, and the one paper thought to corroborate the
range limit does not.** That limit is itself the result — it says what must be acquired next.

## 1. The roster gives only ONE held vaned-diffuser stage

A vaned-diffuser **recovery** transfer test needs a machine with a vaned diffuser. Of the held set:

| machine | diffuser | vaned-diffuser recovery transfer? |
|---------|----------|-----------------------------------|
| **HECC vaned** | vaned (20 vane/splitter pairs) | ✓ — done (finding 38) |
| HECC vaneless | vaneless | ✗ — no vaned diffuser |
| CC3 (scored build) | vaneless | ✗ — no vaned diffuser; and no measured band (DO-NOT-FIT §1c) |
| Eckardt O | vaneless | ✗ — no vaned diffuser |

**The Cp-recovery transfer is roster-limited to HECC vaned.** CC3, Eckardt and the HECC vaneless
build are all vaneless — swapping a vaned-diffuser recovery law into them is undefined, not a test.
The double null therefore rests on one component rig (MIT) selecting, and one held stage (HECC)
testing. Broadening it requires an **acquirable vaned-diffuser stage** — Hayami 1990 (transonic,
vaned-vs-vaneless), Kang 2002 (three channel diffusers), Yoshinaga 1980 (16 diffusers) — all
paywalled, none held. That is the concrete acquisition the transfer test needs, not a model change.

## 2. Kosuge 1982 does NOT corroborate the MIT α_crit — it is an inducer paper

`data/experiments/index.yaml` listed Kosuge, Ito & Nakanishi 1982 (ASME J. Eng. Power 104) as
"measured stall/surge limit observations on a centrifugal stage with a VANED diffuser … cross-checks
the MIT α_crit collapse." **Reading the held PDF corrects this.** The paper's analysis and data are
about **inducer stall and impeller surge** — critical inducer-tip incidence, critical inducer throat
Mach number, impeller-tip/inducer-tip velocity ratios. "Vaned diffuser stall" appears only once, in
the introduction's taxonomy of five stall mechanisms (inducer / impeller / vaneless-diffuser
instability / vaned-diffuser stall / combinations); the paper does not measure or report a
vaned-diffuser stall **angle**. It therefore provides **no** α_crit to compare against MIT's
70.5 ± 0.5°. Recorded here as a provenance correction; the roster's `kosuge_1982` verdict should be
downgraded from "cross-checks the MIT α_crit" to "inducer/impeller stall-surge; not a vaned-diffuser
range source."

## 3. P2 (Kurz) — the vaned-vs-vaneless choke discriminator — is orthogonal, not run

HECC holds both a vaned and a vaneless build of the same impeller, which Kurz 2013 makes a free
discriminator (vaneless "no particular challenge in choke"; vaned chokes at high negative incidence).
This corroborates a claim about **choke behaviour**, not about the **Cp recovery** the double null
concerns — the vaned build's geometric-throat choke is already the subject of C4 / the W3d bake-off
(the throat model chokes the machine at the vaned diffuser, as measured). It is not re-run here: it
cannot overturn or extend the opposite-sign recovery result, and adds no new coefficient.

## 4. What this leaves

The M5 MIT-diffuser leg's result stands as the double null (findings 36→37→38), now with its scope
stated exactly: **selected on one open component rig (MIT), tested on the one held vaned-diffuser
stage (HECC), where the component winner fails to transfer.** Extending the test — more held-out
vaned-diffuser stages, and the blocked candidates D1/D2/D3 — is an **acquisition** problem
(paywalled papers), not a modelling one. No coefficient was moved; `turbodesign/` is byte-identical
across the entire leg.
