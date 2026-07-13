"""THE SOURCE MANIFEST — generated, canonical, guarded. Writes docs/SOURCES.md.

    uv run python my_scripts/sources_manifest.py

WHY THIS FILE EXISTS
----------------------------------------------------------------------------------------
`docs/BLOCKED.md` listed as "PAYWALLED" or "NOT HELD" **ELEVEN PAPERS THAT WERE SITTING IN
`research/papers/`** — including the two primaries (Aungier 1995, Oh 1997) that turned out
to settle four open questions, and the Oh paper whose Table 6 carried a formula we had
knowingly shipped BROKEN for months "pending the primary".

    A STALE BLOCKER REGISTER IS WORSE THAN NONE: IT TELLS THE NEXT PERSON NOT TO LOOK.

The root cause is the SAME ONE `current_numbers.py` was built to kill:

    "IS THIS PAPER ON DISK?" IS DERIVED STATE, AND IT WAS BEING HAND-MAINTAINED.

Whether a file exists is a fact about the filesystem. A human cannot be trusted to keep a
markdown table in sync with a directory — that is not a discipline problem, it is a design
problem, and the cure is the one already applied to the model's numbers: GENERATE IT, and
GUARD IT WITH A TEST.

    data/coefficients.md          guards the model's INPUTS.
    docs/paper/CURRENT-NUMBERS.md guards the model's OUTPUTS.
    docs/SOURCES.md (this file)   guards the model's PROVENANCE.

The NORMATIVE half of the old BLOCKED.md — "this number DOES NOT EXIST; NEVER FIT IT" —
never went stale and is NOT generated. It lives in `docs/DO-NOT-FIT.md`, by hand, forever.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PAPERS = REPO / "research" / "papers"
OUT_DOC = REPO / "docs" / "SOURCES.md"

# ---------------------------------------------------------------------------------------
# THE REGISTRY. One row per source the MODEL DEPENDS ON.
#
#   filename : the file we expect in research/papers/ (None => we do not hold it)
#
# "held" is NEVER written here -- it is COMPUTED from the filesystem. That is the whole
# point: this table cannot lie about what is on disk.
# ---------------------------------------------------------------------------------------
SOURCES: list[dict] = [
    dict(
        cite="Aungier, R.H. (1995), ASME J. Turbomach. 117(3):360-366",
        filename="aungier_1995_ASME-JTurbo-117_centrifugal-performance.pdf",
        used_for="mixing loss (Eq. 26); choke (21); entrance diffusion (17); leakage (10); **f_c** (31-33)",
        note="**THE ONLY SOURCE IN THE SET THAT PUBLISHES A NUMERIC VALIDITY RANGE:** phi 0.009-0.15, PR <= ~3.5.",
    ),
    dict(
        cite="Oh, Yoon & Chung (1997), Proc. IMechE Part A 211(4):331-338",
        filename="oh_1997_ImechE-A211_loss-model-set.pdf",
        used_for="the loss SET; recirculation (his own); leakage (his Table 6)",
        note="States **NO validity range at all** -- not PR, not phi, not Mach, and **NO bound on alpha2**. His base: 4 impellers, PR <= ~2.5, vaneless, no splitter disclosed.",
    ),
    dict(
        cite="Coppage et al. (1956), WADC TR 55-257",
        filename="coppage_1956_WADC-TR-55-257.pdf",
        used_for="**diffusion-and-blade-loading loss** -- the LARGEST internal loss on all three machines",
        note='p.11: *"experimental results were TOO MEAGER to be of much assistance. The expressions for these losses CAN ONLY BE REGARDED AS HYPOTHESES."* Coefficient (Eq. 2.34, p.16) is *"based on AiResearch experience"*. **NO data, NO figure, NO range.** ⚠️ **The PDF on disk is TRUNCATED (~2.2 MB missing); RE-DOWNLOAD from DTIC.**',
    ),
    dict(
        cite="Jansen (1970), IMechE, Internal Aerodynamics, pp.133-146 (LCCN 72180515)",
        filename=None,
        used_for="skin friction; clearance -- **TWO of the THREE surviving internal terms**",
        note="🛑 **NOT HELD, and the CITATION IS MIS-ATTRIBUTED IN THE LITERATURE: it is NOT in NASA SP-304** (SP-304's only Jansen paper is a BLADE-DESIGN method). Even the universally-cited year **'1967' may be wrong.** ILL only.",
    ),
    dict(
        cite="Wiesner (1967), ASME J. Eng. Power 89:558-572",
        filename="wiesner_1967_ASME-JEngPower-89_slip-factor-review.pdf",
        used_for="slip factor (the DEFAULT)",
        note="A fit to **Busemann's 1928 INVISCID, 2-D, NO-SPLITTER** theory ⇒ **`Z` is UNDEFINED on a splittered impeller.** `Z_eff` is OUR convention.",
    ),
    dict(
        cite="Daily & Nece (1960), ASME J. Basic Eng. 82",
        filename="daily_1960_ASME-JBasicEng-82_enclosed-rotating-disks.pdf",
        used_for="disc friction (parasitic)",
        note="**ENCLOSED ROTATING DISKS** -- applied here to an open impeller back-face. No stated validity range.",
    ),
    dict(
        cite="Lieblein (1959), ASME J. Basic Eng. 81:387-400 (+ NACA RM E53D01, RM E57A28)",
        filename="lieblein_1957_NACA-RM-E57A28_cascade-loss-stall.pdf",
        used_for="the `D_eq = 2` stall threshold",
        note='🛑 **A CALCULATION CHOICE, NOT A MEASUREMENT.** His own word is **"TAKEN"** (*"considerably larger values"* occur). **Low-speed 2-D AXIAL cascade, Re = 2-4.5e5**, applied to a RADIAL impeller. Aungier ADOPTED it into radial machines **by assertion**.',
    ),
    dict(
        cite="Carter (1950), ARC CP-29",
        filename="carter_1950_ARC-CP-29_cascade-low-speed-performance.pdf",
        used_for="deviation rule `m = 0.26` -- sets the exit angle of BOTH stationary radial rows",
        note="A **low-speed AXIAL cascade**. **No stated range for radial use.**",
    ),
    dict(
        cite="Kosuge, Ito & Nakanishi (1982), ASME J. Eng. Power 104:782-787",
        filename="kosuge_1982_ASME-JEngPower-104_stall-surge-limits.pdf",
        used_for="the 1.75 inducer-stall constant",
        note="Aungier Eq. (18) cites the same paper for the same parameter.",
    ),
    dict(
        cite="Galvas, NASA TN D-6729 / TN D-7487",
        filename="galvas_1973_NASA-TN-D-7487_offdesign-centrifugal.pdf",
        used_for="`Cf = 0.004`; the blade-loading `0.05` (verbatim restatement)",
        note="⭐ **The GALVAS/SHOCK argument is REJECTED (F8):** his caveat is conditioned on relative Mach *'appreciably in excess of unity'*; **ours are 0.65 / 0.84 / 0.83 -- ALL SUBSONIC.**",
    ),
    dict(
        cite="Harrison (2020), PhD, Purdue",
        filename="harrison_2020_purdue-phd_slip-work-input.pdf",
        used_for="secondary: blockage discussion; his Table 2.10 mixing loss",
        note='🛑 **HIS BIBLIOGRAPHY IS DEFECTIVE:** he prints *"Aungier, R. H., & Cassin, I. (2003)"* -- a **co-author who does not exist** and a **wrong year** (the monograph is Aungier **2000**, sole author). **DO NOT PROPAGATE.** And **do not promote his hedge**: he wrote *"the only approaches KNOWN TO THE AUTHOR"*, scoped to velocity-triangle blockage.',
    ),
    dict(
        cite="Aungier, R.H. (2000), ASME Press, ISBN 0-7918-0093-8 (THE BOOK)",
        filename=None,
        used_for="(would settle the ONE remaining open provenance question)",
        note="🛑 **NOT HELD.** **Güllü (2015) cites THE BOOK and prints the MERIDIONAL mixing form -- which the 1995 PAPER CONTRADICTS.** Either Güllü mis-transcribed, **or Aungier CHANGED the model between 1995 and 2000.** **WE HOLD 1995. WE DO NOT KNOW WHICH, AND WE DO NOT GUESS.**",
    ),
    dict(
        cite="Kulkarni, Beach & Skoch (2014), Computational Study of the CC3 Impeller",
        filename="kulkarni_2014_AIAA_cc3-vaneless-cfd.pdf",
        used_for="**CC3's ONLY measured performance** -- Fig. 8, DIGITIZED (p.6)",
        note="⚠️ **CC3 publishes NO measurement uncertainty.** Its band is a **DIGITIZATION FLOOR**, and `01-uncertainty.md` rule 2 forbids a SCALED band from ever buying a pass ⇒ **CC3 CAN ONLY FAIL OR BE INCONCLUSIVE. IT CAN NEVER PASS.**",
    ),
    dict(
        cite="McKain & Holbrook (1997), NASA CR-204134 -- CC3 coordinates",
        filename="mckain_1997_NASA-CR-204134_cc3-coordinates.pdf",
        used_for="CC3 blade/flowpath coordinates",
        note="Geometry only. 🛑 **AND NOTHING CAN BE VERIFIED IN IT: THE FILE IS A SCAN WITH NO TEXT LAYER.** The **'DESIGN REQUIREMENTS'** table -- whose CC3 column carries 4.0 / 0.60 / >=86, and **you cannot measure '>=86 %'** -- was attributed HERE. It is NOT here, or at least nobody can show that it is. It IS readable, verbatim, in **Medic (2014) Table 1**, which we hold and can open. **CITE medic2014 FOR THAT CAPTION.** A provenance audit caught this: we were sourcing a verbatim quotation to the one file in the shelf that cannot be read.",
    ),
    dict(
        cite="Braunscheidel et al. (2014) -- NASA HECC",
        filename="braunscheidel_2014_AIAA_hecc-stage-performance.pdf",
        used_for="**HECC's measured stage PR_tt and its STATED uncertainty band**",
        note="**The ONLY machine in the set with a stated band on the exact quantity we score.**",
    ),
    dict(
        cite="Eckardt (1978), NASA TM-75232",
        filename="eckardt_1978_NASA-TM-75232_jet-wake-dissertation.pdf",
        used_for="**Eckardt Rotor O measured impeller-only PR** (Table 6.1); the rig",
        note="⭐ Its throttle ring was **CHOKED BY DESIGN**: *'downstream disturbances cannot react on the bladeless diffuser.'* **HECC's and CC3's rigs were not.** *(A LEAD, NOT A MECHANISM.)*",
    ),
    dict(
        cite="Kovar, Tater, Macak & Vampola (2021), Energies 14(24):8545",
        filename="kovar_2021_energies-14-8545_loss-model-set.pdf",
        used_for="the transcription our loss set was built from",
        note="⚠️ **THE FILENAME ON DISK IS WRONG -- it is NOT Zhang.** 🛑 **His Eq. (45) prints `W_u1xi` -- a station subscript that is NOT IN AUNGIER.** It is an **ADDITION, not a transcription**, and our code was byte-faithful to it. **Cite him as a DATAPOINT ABOUT TRANSCRIPTION, never as an authority for Aungier's equation.**",
    ),
    dict(
        cite="Gambini & Vellini (2021), Springer, Ch. 6",
        filename=None,
        used_for="the `_camberline_length` closure -- feeds skin friction, mixing AND leakage",
        note="**NOT HELD (paywalled). Debt D4.** Its equation number stays `# UNVERIFIED` until the chapter is opened.",
    ),
    dict(
        cite="Eckardt (1979/1980), ASME -- Rotor A data",
        filename=None,
        used_for="(would open the BACKSWEEP axis of the validation matrix)",
        note="**NOT HELD (paywalled).** Rotor A has **no measured PR, eta or map in any held source** ⇒ **Eckardt A stays CANCELLED.**",
    ),
    # ==================================================================================
    # CITED BY THE PAPER, BUT NOT DEPENDED ON BY THE MODEL.
    #
    # These were MISSING from this manifest -- and the paper \citep{}s them. The collector
    # caught it: rule 2 says a citation's status is settled HERE, so a source the paper
    # cites and this file has never heard of CANNOT BE JUSTIFIED FROM THE SHELF, even when
    # the PDF is sitting in research/papers/. The registry was scoped to "sources the MODEL
    # depends on" and the paper quietly outgrew it.
    #
    #     THE MANIFEST GUARDED THE MODEL'S PROVENANCE AND NOT THE PAPER'S.
    #
    # `held` is still COMPUTED FROM THE FILESYSTEM. Adding a row cannot fake possession.
    # ==================================================================================
    dict(
        cite="Medic et al. (2014), NASA/CR-2014-218114/REV1 -- HECC users guide",
        filename="medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf",
        used_for="HECC geometry, the measured impeller-only table (A.5(b)), and **the rating plane** -- the diffuser loss is *'computed from diffuser LE to EGV LE'*, which is what makes E-R9's comparison like-for-like",
        note="**HELD and OPENED.** The rating plane it defines is ASSERTED in code (`my_scripts/hecc_impeller_only.py`), never assumed in prose. ⚠️ Was cited in the paper's §4/§6 with **no entry in refs.bib at all** until the collector caught it.",
    ),
    dict(
        cite="Hathaway et al. (1991), NASA TM-103710 -- LSCC facility",
        filename="hathaway_1991_NASA-TM-103710_lscc-facility.pdf",
        used_for="a REJECTED candidate machine (NASA LSCC) -- cited only to say why it is not in the matrix",
        note="**HELD.** Rejected as a validation case: a **large low-speed** rig, so it does not probe the pressure-ratio axis this work is falsifying on. It is cited for its *rejection*, never as authority for a value.",
    ),
    dict(
        cite="Krain et al., GT2011-46505 -- SRV2 optimisation",
        filename="zangeneh_2011_GT2011-46505_srv2-inverse-design.pdf",
        used_for="a REJECTED candidate machine (SRV2, transonic) -- cited only to say why it is not in the matrix",
        note="**HELD.** Rejected as a validation case. Cited for its *rejection*, never as authority for a value.",
    ),
    dict(
        cite="LUT centrifugal stage, Euroturbo ETC2023-109",
        filename="abd-el-hussein_2023_ETC2023-109_impeller-stress-hydrogen.pdf",
        used_for="a REJECTED candidate machine (LUT) -- cited only to say why it is not in the matrix",
        note='**HELD and OPENED** (`docs/centrifugal/23-lut-not-run.md` quotes its Table 1 and Eq. 1). Rejected: its published measurand is **TOTAL-TO-STATIC, past a VOLUTE** -- and this code has no volute model. ⚠️ **Its stated bands attach to the TOTAL-TO-TOTAL quantities, whose VALUES THE PAPER NEVER PRINTS.** An earlier draft credited LUT with "stated bands on total-pressure ratio" -- **the bands are real and the numbers they would bound are absent.** Cited for its *rejection*, never as authority for a value.',
    ),
]


MIN_EXTRACTABLE_CHARS = 500


def readable_chars(fn: str) -> int:
    """How much text can actually be extracted from the PDF. 0 => the file is UNUSABLE.

    🛑 THIS FUNCTION EXISTS BECAUSE THE GUARD WAS CHECKING `is_file()`.

    `research/papers/coppage_1956_WADC-TR-55-257.pdf` is TRUNCATED -- no %%EOF, and poppler
    cannot extract a single character from it. The manifest marked it ✅ HELD anyway, and
    the paper went on to quote it VERBATIM FOUR TIMES, with a page number and an equation
    number, from a file NOBODY COULD OPEN.

        POSSESSION IS NOT READABILITY.
        A FILE ON DISK IS NOT A SOURCE. A SHELF IS NOT A SEARCH -- AND THE GUARD BUILT TO
        ENFORCE THAT MOTTO COULD NOT EVEN ENFORCE THE SHELF.

    An adversarial provenance audit found this. The guard did not, because it never asked
    the only question that matters: CAN YOU READ IT?
    """
    path = PAPERS / fn
    if not path.is_file():
        return 0
    # A sidecar .txt is how several of these were actually read; count it as readable.
    txt = path.with_suffix(".txt")
    if txt.is_file():
        return len(txt.read_text(errors="ignore"))
    try:
        out = subprocess.run(
            ["pdftotext", str(path), "-"], capture_output=True, timeout=60, check=False
        )
        return len(out.stdout)
    except (FileNotFoundError, subprocess.TimeoutExpired):  # pragma: no cover
        return -1  # pdftotext unavailable -- UNKNOWN, never silently "fine"


def build_document() -> str:
    L: list[str] = []
    w = L.append

    held, missing = [], []
    for s in SOURCES:
        fn = s["filename"]
        on_disk = bool(fn) and (PAPERS / fn).is_file()
        chars = readable_chars(fn) if on_disk else 0
        (held if on_disk else missing).append(
            {**s, "on_disk": on_disk, "chars": chars, "readable": chars >= MIN_EXTRACTABLE_CHARS}
        )

    w("# SOURCES — generated, canonical, guarded")
    w("")
    w("> ## 🛑 DO NOT EDIT THIS FILE BY HAND.")
    w("> Generated by `my_scripts/sources_manifest.py` and enforced by")
    w("> `tests/validation/test_sources_manifest.py`, which **checks the registry against the")
    w("> actual contents of `research/papers/`** and fails if they disagree.")
    w("> ```bash")
    w("> uv run python my_scripts/sources_manifest.py")
    w("> ```")
    w("")
    w("**Why this file is generated.** `docs/BLOCKED.md` once listed as *'PAYWALLED'* or")
    w("*'NOT HELD'* **eleven papers that were sitting in `research/papers/`** — including the two")
    w("primaries that settled four open questions, and the Oh paper whose **Table 6 carried a")
    w("formula we had knowingly shipped BROKEN for months *'pending the primary'*.**")
    w("")
    w(
        "> ### **A STALE BLOCKER REGISTER IS WORSE THAN NONE: IT TELLS THE NEXT PERSON NOT TO LOOK.**"
    )
    w(">")
    w(
        '> *"Is this paper on disk?"* is **derived state**, and it was being **hand-maintained**. That'
    )
    w("> is not a discipline failure — it is a **design** failure, and the cure is the one already")
    w("> applied to the model's numbers: **generate it, and guard it with a test.**")
    w("")
    w("| | guards |")
    w("|---|---|")
    w("| `data/coefficients.md` | the model's **INPUTS** |")
    w("| `docs/paper/CURRENT-NUMBERS.md` | the model's **OUTPUTS** |")
    w("| **`docs/SOURCES.md`** *(this file)* | the model's **PROVENANCE** |")
    w("| `docs/DO-NOT-FIT.md` | **the things that DO NOT EXIST.** *Hand-written. Never stale.* |")
    w("")
    w("---")
    w("")
    unreadable = [s for s in held if not s["readable"]]
    if unreadable:
        w("## 🛑🛑 HELD BUT **UNREADABLE** — THE FILE IS ON DISK AND CANNOT BE OPENED")
        w("")
        w("> ### POSSESSION IS NOT READABILITY.")
        w("> This guard used to check `is_file()`. A **truncated, unopenable PDF passed as**")
        w("> **✅ HELD** — and the paper went on to quote it **verbatim, with a page number**")
        w("> **and an equation number.** *A shelf is not a search — and the guard built to")
        w("> enforce that motto could not even enforce the shelf.*")
        w(">")
        w("> **EVERY QUOTATION AND EVERY PAGE CITE TAKEN FROM A SOURCE BELOW IS UNVERIFIED.**")
        w("> Re-acquire the document, then re-verify each quote against it.")
        w("")
        w("| source | extractable characters | what depends on it |")
        w("|---|---|---|")
        for s in unreadable:
            n = "pdftotext UNAVAILABLE" if s["chars"] < 0 else f"**{s['chars']}**"
            w(f"| **{s['cite']}**<br>`{s['filename']}` | {n} | {s['used_for']} |")
        w("")
        w("---")
        w("")

    w(f"## ✅ HELD — {len(held)} sources present on disk ({len(held) - len(unreadable)} readable)")
    w("")
    w("| source | readable? | used for | what the primary actually says |")
    w("|---|---|---|---|")
    for s in held:
        flag = "✅" if s["readable"] else "🛑 **UNREADABLE**"
        w(f"| **{s['cite']}**<br>`{s['filename']}` | {flag} | {s['used_for']} | {s['note']} |")
    w("")
    w("---")
    w("")
    w(f"## 🛑 NOT HELD — {len(missing)} sources")
    w("")
    w("| source | what it blocks | status |")
    w("|---|---|---|")
    for s in missing:
        w(f"| **{s['cite']}** | {s['used_for']} | {s['note']} |")
    w("")
    w("---")
    w("")
    w("## 🛑 THE STANDING RULES")
    w("")
    w(
        "1. **NEVER cite an equation number to a paper that has not been opened.** *(It happened — R8.)*"
    )
    w(
        "2. **NEVER cite a source you hold but have not read.** *(It happened — the leakage `×U₂` sat"
    )
    w("   in Oh's Table 6 while we cited that same paper for **eight other terms**.)*")
    w("   > ### ***A SHELF IS NOT A SEARCH. HOLDING A SOURCE IS NOT READING IT.***")
    w("3. **A secondary is not a primary.** Kovář's `W_u1ξ` is **not in Aungier** — he added it.")
    w(
        "   **A head-count of secondaries is not evidence:** four of five got the *station* right and"
    )
    w("   three of five got the *algebra* wrong, **in the same equation**.")
    w(
        "4. **Quote the hedge, do not promote it.** Harrison wrote *'the only approaches **known to the"
    )
    w("   author**'*; we printed *'the only'*.")
    w("5. **For what must NEVER be fitted, see `docs/DO-NOT-FIT.md`.**")
    return "\n".join(L) + "\n"


def main() -> None:
    doc = build_document()
    OUT_DOC.write_text(doc)
    n_held = sum(1 for s in SOURCES if s["filename"] and (PAPERS / s["filename"]).is_file())
    print(f"wrote {OUT_DOC.relative_to(REPO)}  ({n_held} held / {len(SOURCES) - n_held} not held)")
    # Fail loudly if a registry row names a file that is NOT on disk -- that is the exact
    # lie BLOCKED.md told, and it must be impossible to commit it again.
    liars = [
        s["filename"] for s in SOURCES if s["filename"] and not (PAPERS / s["filename"]).is_file()
    ]
    if liars:
        print("\n*** REGISTRY NAMES FILES THAT ARE NOT ON DISK: ***", file=sys.stderr)
        for f in liars:
            print(f"    {f}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
