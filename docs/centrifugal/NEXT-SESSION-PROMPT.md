# Next-session prompt (copy the block below verbatim into a fresh session)

---

Project: `/Users/adamkrysztopa/projects/aviation/turbo-design`, branch `feat/nasa-hecc`.

**Read `docs/PHYSICS-RULES.md` FIRST — it is binding.** Then `docs/centrifugal/STATUS.md` and
`data/coefficients.md`. Suite: `uv run pytest -q` → **155 passed, 3 xfailed** (every xfail is a real
documented defect, `strict=True`). Upstream `turbodesign/` is **byte-identical to `main`** — verify
with `git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'` (must be empty) and keep it
that way. `git grep -il claude` returns nothing; keep it that way.

## Where the work stands

The centrifugal meanline model is complete end-to-end (inducer → impeller → vaneless → vaned
diffuser → EGV, with real throats). Every geometric input is derived from NASA's own Appendix C
coordinates or Figure 18. **No coefficient is tuned.** Design point vs NASA measured:

| | model | NASA | error |
|---|---|---|---|
| ψ | 0.8235 | 0.8100 | **+1.7 %** |
| stage PR_tt | 4.9222 | 4.6847 | **+5.1 %** |
| η_poly (real-gas) | 0.8609 | 0.8553 | **+0.7 %** |
| choke | 5.72 kg/s | 5.24 | **+9 %** |

**The model is FALSIFIED on the map, and that is the result — not a failure to be tuned away.**
Three independent falsifications:

1. **Monte-Carlo identifiability** (`my_scripts/hecc_identifiability.py`): 400 samples over the
   physically-admissible box (every bound a *published* range). **No point fits.** Best still misses
   PR by 14.4 % RMS, η by 9.8 %, choke by +6.5 % against a 2 % tolerance. *Caveat, stated against our
   own interest: the box contains no recirculation coefficient, because Oh (1997) publishes a value
   with no range.*
2. **Parasitic probe** (`my_scripts/hecc_which_loss_is_missing.py`): deleting Oh's recirculation
   entirely — **90.1 % of all parasitic work** — moves PR by **0.2 %**. That is rule 6: parasitic
   adds work, not pressure. **⇒ ψ and PR have DIFFERENT causes.**
3. **Slip-Z probe** (`my_scripts/hecc_slip_blade_count.py`): the blade count fed to Wiesner is a
   **free knob** (Wiesner was fitted on impellers with NO splitters). It moves *all four* outputs —
   but **no value of Z reconciles them**, and Z = 30 (the physically correct reading: both blade rows
   reach the TE) makes ψ, PR and choke **all worse**.

**The recurring finding: sourcing the geometry more honestly makes the model agree WORSE.** It
happened with the Figure-18 backsweep (−37.5 unsourced gave the best ψ *and* PR; the sourced −36.0 is
worse on both) and again with slip's Z. **The model's Euler work is genuinely too high, and neither
slip nor the parasitic budget is the escape hatch.**

**The one live question: the +5.1 % PR excess ⇒ missing INTERNAL loss, or excess EULER WORK.** The
+9 % capacity error is NOT independent — it follows P₀₂, which follows PR. (The diffuser throat is
geometrically CORRECT: splitter LE at r = 0.2488 m sits downstream of the throat cut at r = 0.2416 m;
at the correct choke-onset P₀₂ that throat passes 5.18 kg/s vs NASA's 5.24.)

Five bugs found, all of the same class — **a term that cannot fire cannot be caught being wrong**:
an identically-zero incidence loss; a dimensionally-wrong choke loss missing its square; `Z_eff`
measured from the shaft centerline; and `Z_eff` (splitter-aware, 25.4) used to block the **inlet**,
where only the 15 main blades exist — which **manufactured a spuriously "shockless" design point**
and would have been written up as a triumph. Six free knobs found; five closed, one (Oh recirculation,
debt D7) named and open.

## Your task — six phases, in order. Do not skip ahead.

**Phase 1 — DEEP DIVE (you, Opus, in the main loop).** Read the centrifugal implementation in full:
`turbodesign/centrifugal/{solver,losses,slip,components,diffusion,geometry,state}.py`. Build a
complete map of the physics as implemented: every station, every velocity triangle, every loss, where
each coefficient enters, and — critically — **every place a quantity valid at one station is used at
another** (that is the bug class that has bitten us five times). Produce a written model description
with equations. Do not fix anything yet.

**Phase 2 — LITERATURE REVIEW (fable subagents, fan out).** Against the model from Phase 1, review
the literature for what we should be doing differently, focusing on the ONE live question: *why is
the Euler work / delivered pressure too high?* Candidates to test, not assume: slip models beyond
Wiesner (Qiu 2011 is implemented but unused; its `dβ/dm` proxy is debt D1); exit blockage /
aerodynamic vs geometric; deviation *in addition to* slip; the vaned-diffuser Df = 1.07 separation
(beyond every published correlation — Lieblein's wake law contains `ln(1−Df)` and is UNDEFINED at
Df ≥ 1); two-zone jet/wake (already investigated and REJECTED — see `docs/centrifugal/10-two-zone.md`,
do not re-litigate). **If a source is missing, dispatch sonnet subagents to find it, then review
again.** Papers live in `research/papers/` (gitignored). **Every claim must cite author/year/equation.
Anything not traceable is marked UNVERIFIED.**

**Phase 3 — WRITE the literature-review chapter** into `docs/centrifugal/` — with equations, honest
about what is NOT settled in the literature itself (e.g. NASA's own sources disagree on CC3 backsweep;
Qiu's paper contradicts itself on the F-factor between body and appendix).

**Phase 4 — PLAN THE CODE UPDATE (fable).** What changes, where, and why. Respect the module
boundary: **the centrifugal work stays in `turbodesign/centrifugal/`; the axial core is not a
scratchpad.**

**Phase 5 — PLAN THE EXPERIMENTS (you, Opus).** Each candidate must be a *falsifiable* test with a
pre-registered prediction — what number moves, in what direction, by how much, and **what result
would refute the hypothesis**. A test that cannot fail is not a test.

**Phase 6 — FORGE INTO TDD PLANS (you, Opus).** Only when 1–5 are done. Follow the existing style in
`docs/centrifugal/02-tdd-plan.md` and `docs/axial-upstream/01-defect-A-and-D.md`.

## Standing rules — non-negotiable

- **Failures are reported, never tuned away.** A coefficient changed to rescue a case has hidden
  something, not fixed it.
- **One coefficient set. All machines. No per-machine retuning.**
- **No magic numbers.** Every empirical coefficient cites author/year/equation, or is marked
  `# UNVERIFIED`.
- **A model that returns zero is not conservative — it is untestable.** If a term cannot fire, it
  cannot be caught being wrong. That pattern hid five bugs here.
- **Before trusting any formula, ask: is this still true when U₁ ≠ U₂, or when φ = 90°?** And now
  also: **is this blade count / radius / area valid at the station where it is being used?**
- **Verify against the source, not against our own summary.** Line numbers drift; a reformatted tree
  already produced one wrong citation. Baseline for upstream is `git show main:<path>`.
- **Numbers over adjectives.**

Do NOT start the squash or the paper — those are deferred.

---

*(Also still open, unrelated to the above: the branch squash to a clean series on a new branch, and
two decisions in `docs/axial-upstream/` — a `build_mattingly_9_1()` fixture collision, and whether
Defect G's scope includes the three stator sites as well as the three rotor ones.)*
