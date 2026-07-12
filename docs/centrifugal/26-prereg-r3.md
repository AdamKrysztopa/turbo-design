# Pre-registration R3 — the two transcription defects

**Written and COMMITTED BEFORE the code is changed.** Governs experiment **E-R3**: repairing the two
transcription defects that Phase B confirmed (`docs/paper/03-phase-b-findings.md` §4).

This **breaks the freeze deliberately.** `OhLossSet`'s shipped values change, so the ledger blob
changes. By `21-prereg.md` §0/§7 that **invalidates the previous pre-registration's numbers and
requires a new one**. That is the correct behaviour, not an obstacle — *"a coefficient changed to
rescue a case has hidden something, not fixed it,"* and neither of these is being changed to rescue a
case. **One of them makes agreement WORSE.**

---

## 0. ⚠️ WHAT IS AND IS NOT BLIND HERE — stated first, because this project has faked a prereg before

**NOT BLIND.** The **single-defect HECC deltas are ALREADY MEASURED** — that measurement is *how the
defects were confirmed* (`03-phase-b-findings.md` §4, PI-verified by monkeypatch re-solve):

| defect | HECC, measured during confirmation |
|---|---|
| D1 Jansen `d_h` factor 2 | PR 4.9558 → **4.9691**, error +5.79 % → **+6.06 %** |
| D2 vaneless friction ODEs | PR **−0.729 %**, error +5.79 % → **≈ +5.02 %** |

**Presenting those as predictions would be a lie.** They are inputs.

**WHAT IS GENUINELY UNMEASURED, and is what this document pre-registers:**
1. the **COMBINED** effect of both fixes (they interact through the coupled continuity/loss solve);
2. the effect on **Eckardt and CC3** (only HECC was re-solved during confirmation);
3. whether **H_doctrine survives** — i.e. whether the opposite signs survive both fixes;
4. ψ, η, and the choke flow.

---

## 1. The two defects (both CONFIRMED, both REPORTED, neither invented)

### D1 — `ImpellerSkinFrictionJansen`, `losses.py:583`: a factor 2 the source does not have

    shipped :  term1 = cos_b2 / (Z/π + 2.0 * D2 * cos_b2 / b2)
    Kovář et al. 2021 Eq. (29) :  denominator is  z/π + D₂·cos(β̃₂)/b₂     ← NO 2

The adjacent `term2` (the inlet counterpart) carries **no such factor**, so the code is inconsistent
**with itself**. The ledger row declares this transcription **"VERBATIM"**. **It is not.**

⚠️ **Caveat, against our own interest:** **Jansen (1967) is NOT HELD.** It is possible Jansen carries
the 2 and Kovář et al. dropped it. But **the declared source of record is Kovář et al.**, the ledger
claims VERBATIM *against that source*, and the code contradicts it. **That is the defect, whatever
Jansen turns out to say.** If Jansen is ever acquired and *does* carry the 2, this experiment is
reversed and **that reversal is reported, not buried.**

### D2 — `VanelessSpace`, `diffusion.py:220-221`: the two friction ODEs disagree by exactly 2

    shipped :  d_rVt = -Cf * r * V * Vt / (b * Vm)          ← torque
               dP0   = -Cf * rho * V**3 / (2.0 * b * Vm)    ← dissipation

Both must descend from the **same wall shear**. With τ = C_f·ρV²/2 on two walls:

    d(rVt)/dr = -Cf·V·Vt·r / (Vm·b)      ← matches the shipped torque line. CORRECT.
    dP0/dr    = -Cf·ρ·V³   / (Vm·b)      ← the shipped line has an extra 1/2.

**The RATIO of the two ODEs is `ρV²/(r·Vt)`, and it is INDEPENDENT of the C_f convention.** The
shipped ratio is exactly **half** of it. **No definition of C_f can make both lines right.** The
dissipation line applies **half** the friction the swirl-decay line applies.

**The fix raises `dP0` to the torque line's convention** (i.e. removes the `/2`), because the torque
line is the one that matches the derivation. C_f = 0.005 is itself `# UNVERIFIED` (Japikse, NOT HELD),
so *which* line is wrong is formally open — **but that they DISAGREE is not.**

---

## 2. PRE-REGISTERED PREDICTIONS

| # | prediction | falsified if |
|---|---|---|
| **P1** | **HECC combined lands near +5.3 %** (baseline +5.79, D1 ≈ +0.27 pp, D2 ≈ −0.77 pp ⇒ linear superposition +5.29 %). Band: **+5.0 % to +5.6 %**. | outside that band ⇒ the two defects **interact non-linearly through the coupled solve**, which is itself a reportable finding about the solver, not about the loss models |
| **P2** | **⭐ H_doctrine SURVIVES. Eckardt stays NEGATIVE; HECC and CC3 stay POSITIVE.** | **ANY sign flips.** If Eckardt goes positive or HECC/CC3 go negative, **H_doctrine is DEAD**, the whole three-machine result collapses, and *that is the headline* — reported immediately, and the paper is rewritten around it |
| **P3** | **Eckardt moves LESS than HECC in total.** D2 is ≈0 on Eckardt (3.4 mm vaneless gap); D1 moves it ≈ +0.11 pp. Predicted Eckardt: **−4.4 % to −4.5 %** (from −4.57 %). | Eckardt moves > 1 pp ⇒ the vaneless model matters more on a 3.4 mm gap than its geometry allows ⇒ a bug in the gap handling |
| **P4** | **CC3 moves MORE than HECC on D2** (its measurand includes a vaneless run to r/r₂ = 1.18, vs HECC's short gap). Predicted CC3: **+18.5 % to +20 %** (from +20.94 %). | CC3 moves less than HECC ⇒ the vaneless integration is not doing what its station map says |
| **P5** | **The net of D1+D2 moves HECC TOWARD NASA** (D2's −0.77 pp beats D1's +0.27 pp). **This would be the FIRST net-improving correction since S5.** | net moves away ⇒ report it as the **eighth** "honest sourcing made it worse" |
| **P6** | `tests/validation/test_frozen_coefficients.py` **stays green** after the ledger is updated to the new values (it enforces ledger==code both ways). | red ⇒ the ledger and code disagree ⇒ **STOP**, a control is contaminated |

### What is NOT claimed

- **These fixes are NOT expected to close the gap, and MUST NOT be presented as doing so.** The
  residual is structural (D1 Monte-Carlo: no point in the published coefficient box fits).
- **P5 is a prediction, not a goal.** If the net moves *away* from NASA, that is the result, and it
  strengthens the paper's spine rather than weakening it.
- **Neither fix is tuned.** Both are transcription repairs against a held source (D1) and an internal
  consistency derivation (D2). **No coefficient VALUE is chosen; a factor of 2 is removed in each.**

---

## 3. The rules that do not move

- **The freeze is broken DELIBERATELY and RE-DECLARED**, with a new blob, in a commit that says so.
  It is **never** a quiet edit that makes a case go green — and it cannot be, since **D1 makes HECC
  worse.**
- **One coefficient set. All machines.** Both fixes apply to **all three machines simultaneously**.
  No per-machine value. If one machine needs a different treatment, **the doctrine is falsified more
  deeply** and that is the finding.
- **Failures are REPORTED, never tuned away.**
- **The result is reported WHATEVER IT SAYS**, including if it kills H_doctrine (P2).
