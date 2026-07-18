# 16 — Steady-state segmentation audit

**Date:** 2026-07-18. **Scope:** verify that CLAUDE.md rule 7b (validate only settled points;
segment per continuous test session; do not use `UFLAG` as the settling flag) is actually
enforced in the code that produces the scorecard — not merely asserted in prose.

**Verdict: PASS on the numbers scored today, with ONE LATENT GAP.**
Every scored row is a settled steady-state recording, `UFLAG` is genuinely unused, and nothing
in the current code lets a comparison cross the 18-month vaned rebuild. But that last property
holds **by the absence of any cross-campaign operation, not by an enforced guard**, and the
manifest carries **no campaign field at all** — so the safeguard rule 7b describes does not
exist; it is simply not yet needed.

Everything below was executed, not recalled. Reproduce the flag census with the Python block in
§1.

---

## What was checked, against what

- `my_scripts/hecc_cases.py` — `read_map_rows` (the manifest source), `census`, `bcs_of`.
- `my_scripts/scorecard_data.py` — `build_cases`, `build_case`, `convergence_kpis`,
  `clearance_slope`, `build_context` (the `steady` flag at line 999–1001).
- `data/NASA-HECC-Data-Archive/…` — the 6 map CSVs, read directly for DFLAG/UFLAG values.
- `docs/new-nasa-data/inputs/08-design-space.md` and
  `docs/new-nasa-data/inputs/appendix-sources.md:1205` — the DFLAG/UFLAG definitions.

---

## 1. Claim: only the SETTLED tail of each dwell is scored — CONFIRMED

**DFLAG=1 means "steady-state speedline recording"** (NASA Read-Me Table 3 p.14 for vaned,
Table 9 p.19 for tduct; recorded in `appendix-sources.md:1205`). The integer meanings differ
between data sets — vaned `8` = stage inlet survey, tduct `5` = impeller exit survey — so DFLAG
is what distinguishes a speedline point from a survey.

**The real exclusion is done by a file whitelist, not a DFLAG test.** The manifest is built by
`read_map_rows` (`hecc_cases.py:36`), which reads **only** the 6 files in `_MAP_FILES`
(`hecc_cases.py:22–33`). The 73 survey files are **not in that tuple**, so survey rows
(DFLAG=8 / DFLAG=5) never enter the scored matrix in the first place. `build_cases`
(`scorecard_data.py:706`) then turns every manifest row into a case and **omits none** ("a
missing row is a lie").

**Direct census of the 6 map files** (run against `data/NASA-HECC-Data-Archive/`):

| file | rows | DFLAG | UFLAG |
|---|---|---|---|
| vaned 12mil | 147 | `{1:147}` | `{1:56, 0:89, -1:2}` |
| vaneless-BMI 12mil | 50 | `{1:50}` | `{1:50}` |
| tduct TD00 12mil | 64 | `{1:64}` | `{1:64}` |
| tduct TD00 all | 193 | `{1:193}` | `{1:193}` |
| tduct TD00 12mil CLSDP0 | 54 | `{1:54}` | `{1:54}` |
| tduct TD01 12mil | 66 | `{1:66}` | `{1:66}` |
| **TOTAL** | **574** | **all 1** | — |

Reproduce:

```python
import csv
from collections import Counter
# cwd = data/NASA-HECC-Data-Archive
for f in [...the 6 _MAP_FILES paths...]:
    rows = list(csv.DictReader(open(f, newline="")))
    print(len(rows), Counter(r["DFLAG"] for r in rows), Counter(r["UFLAG"] for r in rows))
```

**All 574 scored rows carry DFLAG=1.** There are no non-steady rows inside the scored set to
reveal — so the scorecard's `steady = {"all": True, "flag": "DFLAG=1", "n_total": 574}`
(`scorecard_data.py:999–1001`) is an **honest label of a property that holds by file
selection**, not the output of an active filter.

**On the "settled tail" specifically.** Rule 7b's hazard — the rig walks the throttle, pauses,
and only the last reading(s) before the next move have reached the pressure the instrument is
chasing — is resolved **upstream, by NASA at reduction time**: each RDG is one already-reduced
steady point (Braunscheidel 2015: 2-min dwell, 20-scan average per point). The map files do not
ship multiple raw readings per throttle setting for us to trim down to the tail; they ship one
settled point per setting. So "score only the settled tail" is satisfied because the archive
contains only settled points, confirmed row-by-row by DFLAG=1.

**Status of this claim:** as verified as the sources allow. The guarantee rests on (a) the
`_MAP_FILES` whitelist excluding surveys and (b) NASA's DFLAG=1 on every remaining row —
confirmed empirically above. It is not merely asserted.

---

## 2. Claim: segmentation is per CONTINUOUS TEST SESSION (no comparison crosses the 18-month
## vaned rebuild) — HOLDS TODAY, BUT NOT ENFORCED (latent gap)

**The vaned file is the two-campaign file, and the data corroborates it.** The census table
above shows the vaned map is the **only** file whose `UFLAG` varies (`{1:56, 0:89, -1:2}`); all
five vaneless/tduct files are uniformly `UFLAG=1`. That is exactly the fingerprint 08 and
CLAUDE.md describe: the vaned map is two campaigns ~18 months apart, and `UFLAG` is
campaign-correlated on that build.

**No code performs any cross-campaign matching.** Verified by reading every cross-row site:

- **Per-row scoring** (`build_case`, `scorecard_data.py:443`): each `(source_file, RDG)` becomes
  a self-contained case — its own measured BCs (`bcs_of`), its own model run, its own
  `Δ = true − model`. No row is compared to, matched with, or interpolated against any other
  row. The 18-month rebuild cannot contaminate a per-row Δ because no per-row Δ looks at a
  second row.
- **The one cross-row aggregation** is `clearance_slope` (`scorecard_data.py:780`), an OLS across
  rows. It is **hard-restricted** to `config_key="tduct_td00_sweep"` (line 780 default; the
  `group` filter at 792–798). That is the single-campaign tduct sweep (all 193 rows TDFLAG=0,
  DFLAG=1, one continuous test — `appendix-tduct-runnable.md:133–134`). It **never touches the
  two-campaign vaned data.**
- **`convergence_kpis`** (line 730) only counts statuses per config; no matching.
- **No "last reading at this speed", no `groupby`, no speed-matched interpolation across test
  points exists anywhere.** (`grep` for match/interp/groupby/tail/campaign across `my_scripts`
  returns only geometry-extraction interpolation — blade arc-length tables in
  `extract_hecc_*` and `cc3_stage` — never test-point matching.) The `nasa-hecc.py` driver
  builds design-intent speedlines and does no archive-row matching either.

**Why this is a GAP and not a clean PASS.** The property "a matched-speed comparison can't cross
the rebuild" is true **only because no matched-speed comparison exists.** It is moot, not
enforced. Two facts make that fragile:

1. **The manifest schema carries no campaign / session field** (08 §6 lists `case_id`,
   `source_file`, `RDG`, `config`, `sweep`, BCs, targets — nothing that segments the vaned file
   into its two sessions). The code has **no way to tell a 2013-campaign vaned row from a
   post-rebuild one.**
2. **The only per-row signal that tracks campaign — `UFLAG` — is deliberately unused and marked
   `# UNVERIFIED`** (see §3). So the one column that could segment the vaned map is off-limits.

⇒ If a future change ever adds a vaned speedline aggregation, a peak-efficiency anchor across
vaned speeds, or any "pick the settled point per speed" step, **nothing in the code would stop
it silently spanning both campaigns** — precisely the "the last reading at this speed is the
2014 rebuild" trap rule 7b warns about. The guard rule 7b calls for does not exist; today it is
simply not exercised.

**This matches, and slightly sharpens, what the UI already says.** `scorecard.html:564–575`
states the toggle is "ON and satisfied — all 574 archive points are steady-state (DFLAG=1)" and
that `UFLAG` is campaign-correlated and not wired to anything. That prose is accurate. What it
does **not** say is that campaign segmentation is un-carried in the schema — so the "satisfied"
framing reads as "enforced" when the honest state is "not yet violated because nothing
aggregates vaned rows."

---

## 3. Claim: UFLAG is NOT used as the settling flag — CONFIRMED

`grep -rn "UFLAG" turbodesign/ my_scripts/` returns matches only in **comments and
documentation strings**:

- `scorecard_data.py:997` — a comment explaining UFLAG is "campaign-correlated and UNVERIFIED,
  NOT the steady flag".
- `scorecard.html:570–574` / `docs/new-nasa-data/scorecard/index.html:172–175` — the same
  explanation in the rendered page.

**No executable statement reads `UFLAG`.** `bcs_of` (`hecc_cases.py:100`) reads
`P00, T00, NCRPM, TCEX1, TCEXSET, CLSDP` and nothing else; `build_case` reads channel values;
neither branches on `UFLAG`. The steady flag surfaced to the UI is `DFLAG=1` (§1), never
`UFLAG`. Confirmed.

---

## Bottom line

| rule-7b requirement | state | basis |
|---|---|---|
| Score only settled points | **PASS** | `_MAP_FILES` whitelist excludes all 73 surveys; all 574 remaining rows are DFLAG=1 (verified); each is a NASA-reduced 2-min-dwell steady point |
| Segment per continuous session | **LATENT GAP** | holds today only because no cross-campaign matching exists; not enforced, and the manifest carries no campaign field, so a future vaned aggregation could silently cross the 18-month rebuild |
| UFLAG not used as settling flag | **PASS** | UFLAG appears only in comments/docs; no code reads it |

**Recommended follow-up (do NOT do in this task):** either (a) state explicitly in the schema
and UI that campaign segmentation is *unenforced and moot because no vaned aggregation exists*,
or (b) carry a per-row `campaign`/`session` field on the vaned file (resolving UFLAG's meaning
with NASA first, since it is currently UNVERIFIED) so any future aggregation can be forced to
segment. Nothing scored today is wrong; the gap is in what protects future changes.
