# Worked cases

Two cases from this project where the rule in `SKILL.md` was learned the expensive way. Read the one
that matches the step you are on; neither is needed to follow the procedure.

**Contents:** A defect fix that turned out to be a published law · A source with no equation that
still decided something

---

## A "defect fix" that was actually a published law

*Case: W3c C1, 2026-07-22. Applies to `SKILL.md` §0.*

The finding: "the diffuser brackets continuity on the exit annulus, not its own throat." The exit
annulus was 4.11× larger than the geometric throat, while `throat_area` sat populated and unread.
Clearly category 1 — the code did not implement what it claimed, no coefficient involved.

The fix wrote this into the code:

```
ṁ = A_th · ρ₀ · a₀ · [2/(γ+1)]^((γ+1)/(2(γ−1)))
```

That is **Dixon & Hall Eq. (7.60)**, and Galvas 1973 independently prescribes the same criterion.
**Neither source had been opened when the fix shipped.** Two real consequences:

1. **The code owed a citation it did not have.** The no-magic-numbers rule applies to any formula
   that turns out to have a source — not only to a fitted constant.
2. **A candidate collapsed into the incumbent.** The bake-off had listed Dixon §7.13 as a separate
   candidate "D3". After the fix, scoring D0+D3 against D0 would have been scoring the code against
   itself. The matrix shrank — and that was found by *reading*, not by running.

**It stays a defect fix** (it added no adjustable quantity). But where a published *alternative* to
the fix exists, choosing between them is category-2 selection and owes §2–§6.

The transferable lesson: before calling a change novel or purely mechanical, ask where the formula
you are about to write comes from.

---

## A source with no equation that still decided something

*Case: Kurz et al. 2013. Applies to `SKILL.md` §1a.*

Kurz supplies no closed form at all — its only equations are a thrust balance and a surge-margin
definition. Inadmissible as a candidate model, and under a naive reading, worthless.

But it asserts that *"vaneless diffusers offer no particular challenge for operations in choke"*,
while vaned diffusers choke at high negative incidence. That is a falsifiable qualitative claim, and
the archive already held **both builds** — so a paper that could not be scored handed over a free
held-out discriminator that no amount of running would have produced.

This is why predictions get their own column rather than being discarded or scored numerically.
