# Email draft — HECC Data Archive request

> ## ⚠️ ADDRESSES — every one below is VERIFIED. None is guessed.
>
> | Address | Where it is documented | Confidence |
> |---|---|---|
> | `paht.juangphanich@nasa.gov` | **`pyproject.toml`** (the package's own author metadata) **and `docs/conf.py:49`**, committed by him Feb 2026 | ✅ **His published project contact — use this** |
> | `paht.juangphanich@gmail.com` | 217 of 218 of his git commits | ✅ Verified (personal; his commit address) |
> | `herbert.harrison@nasa.gov` | Printed verbatim **3×** in NASA/TM-20240003692/REV1 | ⚠️ Documented, but the TM is 19 months old — **liveness unverified** |
>
> **THE DATA HOST IS DEAD — verified independently:**
>
> | URL | Result |
> |---|---|
> | `storage.googleapis.com/heccdata` — **the URL printed in the TM** | **404 `NoSuchBucket`** |
> | `storage.googleapis.com/hecc-data` — where NTRS now points | **403 `AccessDenied`** |
>
> The bucket was renamed and its public-read access did not survive the move.
>
> **This reframes the ask entirely.** It is not *"please send me your data archive."* It is
> *"a published NASA TM points at a dead link — one object needs re-sharing."* That is a favour
> **to** them, not a request **from** them, and far cheaper to say yes to. **The draft now leads
> with it.**
>
> **If Harrison's mailbox bounces, do NOT guess a replacement.** Non-guessing routes: Paht (above),
> the GRC co-authors (Welch, Braunscheidel), the NASA STI/NTRS help desk — this is a *records*
> problem, a published report with a broken link — or a public issue on
> `github.com/nasa/turbo-design`, which reaches Paht directly and leaves a visible record.

**To:** herbert.harrison@nasa.gov *(documented in the TM; liveness unverified)*
**Cc:** paht.juangphanich@nasa.gov *(his published project contact — `pyproject.toml`)*
**Subject:** Broken link in NASA/TM-20240003692 (HECC Data Archive) — and a defect in turbo-design's compressor path

---

Dear Mr. Harrison,

**The download link published in NASA/TM-20240003692/REV1 for the HECC Data Archive is broken.** The URL given in the TM (`storage.googleapis.com/heccdata/…`) returns `NoSuchBucket` — that bucket no longer exists. The bucket the current NTRS record points to (`hecc-data`, hyphenated) does exist but returns `403 AccessDenied` to anonymous requests. It looks as though the archive was renamed at some point and its public-read access did not survive the move.

I am flagging this because the archive is genuinely useful and, as published, it is currently unreachable. I would also like to request access to two items from it, if that is possible.

**Who I am.** I am a PhD physicist and a former GE Aerospace engineer, where I led heat-transfer and secondary-flow design on the GE Catalyst, ATP and CF6 programs. I now work on physics-based modelling and industrial AI (mechai.pl).

**What I am doing.** I am extending NASA's own open-source `turbo-design` library (github.com/nasa/turbo-design) to handle centrifugal compressors. The library today supports axial machines; I am adding a centrifugal meanline capability — slip models, a proper internal/parasitic loss split, and a rothalpy-consistent relative-frame closure — using HECC as the primary validation case. The work is open source and I intend to contribute it back upstream.

**Why I am asking.** In the course of this I found several defects in the existing compressor path that are invisible for axial machines and silently wrong for radial ones. The most consequential is in `compressor_math.py`, which takes the ideal exit relative total pressure to equal the inlet value (`P0R₂,is = P0R₁`) — an identity that holds only when U₁ = U₂. For a machine like HECC (U₁ ≈ 186 m/s, U₂ ≈ 492 m/s) this discards a factor of roughly 2.8 in relative total pressure and collapses the predicted impeller pressure ratio, with no change in work input: the work goes in and the pressure never comes out. I plan to submit these fixes to the repository.

This is consistent with the note in the repository's own `entropy_based_efficiency.md` that classical efficiency definitions "break down for radial and mixed-flow machines."

**What I need from the archive.** From the public NTRS record I already have the Design-Intent Hot coordinates (Medic et al., NASA/CR-2014-218114/REV1, Appendix C) and the measured design point and 100% Nc speedline (Appendix A). Two gaps remain that I cannot close from public sources:

1. **As-Manufactured Impeller Coordinates (Hot, With Fillets)** — TM §6.1.3.
   All of the experimental data is for the as-manufactured geometry, and the reported differences (splitter LE metal angle, impeller exit radius, blade thickness) are too large to ignore. Validating measured performance against Design-Intent geometry means comparing two different machines.

2. **HECC Vaneless Diffuser Data Set** — TM §7, including the impeller exit surveys (§7.5) and the tip-clearance data (§6.2.1, §7.4).
   Because the impeller is unchanged between the vaneless and vaned configurations, this is the only way to validate the impeller *in isolation*. Without it, agreement at the stage level could be two compensating errors, and I would have no way to tell.

If it is simpler, I would be glad to receive just those items rather than the full archive.

I will cite the archive and the associated reports properly, and I am happy to share the validation results — including where the meanline model fails. Given that HECC's own design CFD missed the measured efficiency by around 2.7 points, I expect a 1D method to have genuine difficulty at a work factor of 0.81, and an honest account of where meanline modelling breaks down on this machine may itself be of some use to you.

Thank you for making this data set public. The level of documentation in the TM is well above what is typical, and it has already made this work possible.

Best regards,

Adam Krysztopa
PhD Physicist · MechAI
https://mechai.pl

---

## Notes before you send

**Keep the bug paragraph.** It is what turns this from *"a stranger wants your data"* into *"an
engineer found a defect in your code and is fixing it."* That is the reason this email is likely
to get a reply at all. Your GE Aerospace background does similar work — it tells Harrison
immediately that you know what a compressor rig is and will not waste his time.

**Cc Paht Juangphanich.** He maintains `turbo-design`, the defect is in his code, and his unmerged
`compressor-efficiency-fixes` branch already carries the comment that the isentropic formula "is
dominated by the frame change for centrifugal compressors." He was working on exactly this problem
in February and stopped. This email may be more interesting to him than to Harrison, and cc'ing
him turns "I intend to contribute back" from a promise into something he can check.

**The offer to report failures is deliberate.** It signals validation rather than marketing, which
is what makes a researcher willing to hand over data. Cut it if you dislike it — the ask survives —
but I would keep it.

**The ask is deliberately narrow** (two items, not the whole archive). Easier to say yes to, and it
demonstrates you have actually read the TM.

**If no reply in ~2 weeks:** send a short follow-up, or open a public issue on
`github.com/nasa/turbo-design`. A public issue creates a visible record and reaches Paht directly.

**Fallback if the archive stays closed:** chase Harrison, McNichols & Blaha, *"a review of the
vaneless diffuser performance"* (cited as ref. [3] in the TM). It may be public on NTRS and could
unblock the impeller-alone validation without needing the archive at all.
