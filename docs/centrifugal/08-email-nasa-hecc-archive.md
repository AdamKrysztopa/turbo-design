# Email draft — HECC Data Archive request

**To:** herbert.harrison@nasa.gov
**Cc:** paht.juangphanich@nasa.gov *(recommended — see notes)*
**Subject:** HECC Data Archive access — validating an open-source 1D meanline centrifugal code

---

Dear Mr. Harrison,

I am writing to request access to the HECC Data Archive described in NASA/TM-20240003692/REV1. The archive URL given in the TM (`storage.googleapis.com/hecc-data/NASA-HECC-Data-Archive.zip`) returns HTTP 403 to anonymous requests, and the storage bucket denies anonymous listing, so I am following the TM's instruction to contact you directly.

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
