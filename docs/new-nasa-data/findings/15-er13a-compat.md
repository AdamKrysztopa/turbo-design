# 15 — E-R13a map-swap compatibility pass (AUDIT ONLY — the swap is NOT performed)

**Scope.** Audit what breaks if `data/hecc/map_vaned.csv` (20 digitised rows, header
`speed_pct,rpm,mdot_corr_kgs,PR_tt,eta_tt,eta_poly`, constant `rpm=21789`, **100 % Nc only**)
is replaced by a mechanical archive extraction (prereg 03 §E-R13a: **147 rows, 7 speeds**,
provenance header, guarded by a test). **No consumer is modified; no replacement CSV is created.**

**Verdict: RISKY — DO NOT SWAP NAIVELY.** The prereg premise *"zero repo code reads it"*
(`01` F1, prereg §E-R13a) **is false and now doubly so**: two `my_scripts` files `open()` the
CSV directly, a third reaches it transitively, **and the generated, test-guarded paper
source-of-truth `docs/paper/CURRENT-NUMBERS.md` consumes it** through `current_numbers.py`.
A drop-in 7-speed file does not merely add rows — it **silently corrupts a scored paper number**
(the HECC choke flow) and produces `KeyError`/garbage in three drivers. Migration is mandatory
before any swap.

---

## The two independent hazards a 7-speed / 147-row file introduces

Everything below reduces to these two facts about the replacement file relative to the current one:

- **H-SPEED — the file stops being 100 %-only.** No consumer filters on `speed_pct` / `rpm`.
  Every consumer solves the model at `RPM=21789` (100 %) for **every** row and takes
  `max(mdot)` as "the choke flow". With 7 speeds present, `max(mdot)` is the **105 % line's**
  top flow, not the 100 % choke. (Proxy `data/hecc/map_vaned_digitized.csv`, 7 speeds:
  per-speed max flow is 2.886 / 3.195 / 3.907 / 4.323 / 4.773 / **5.238** / **5.674** kg/s for
  70…105 %. Current 100 %-only file: `max(mdot)=5.23945`.) A model 100 % speedline gets scored
  against 70–105 % measured points — a category error, and it fails silently.
- **H-SCHEMA — columns and header change.** The prereg mandates a *provenance header* (comment
  lines). `csv.DictReader` has **no comment handling** in either reader; a leading `#…` line
  becomes the field-name row → `KeyError` on `mdot_corr_kgs`. And the archive/digitised column
  set may not carry `eta_poly` (the 121-row proxy has `eta_tt`, **no** `eta_poly`, **no** `rpm`);
  both file readers hard-require `r["eta_poly"]` → `KeyError`.

---

## The 5 consumers — verified line-by-line

Only **2** actually `open()` the file (#1, #2). **#5** reads it transitively via #1.
**#3 and #4 never open it** — they hardcode constants *derived from* its plateau and only cite it
in comments/prints. A **6th consumer the scout missed** — `my_scripts/current_numbers.py`, the
paper's generated source-of-truth — reads it via #1 and is the highest-severity path.

### 1. `my_scripts/hecc_stage.py:275` `nasa_speedline()` — DIRECT READER
```python
with open(REPO/"data"/"hecc"/"map_vaned.csv") as fh:
    rows = list(csv.DictReader(fh))
pts = [(float(r["mdot_corr_kgs"]), float(r["PR_tt"]), float(r["eta_poly"])) for r in rows]
return sorted(pts)
```
- **Reads columns:** `mdot_corr_kgs`, `PR_tt`, `eta_poly`. Ignores `speed_pct`, `rpm`, `eta_tt`.
- **All rows, no filter, sorted by mdot.**
- **Breaks on swap:** (H-SCHEMA) `KeyError: 'eta_poly'` if the column is absent; provenance-header
  `#` line → `KeyError`. (H-SPEED) if it parses, `sorted(pts)` interleaves 7 speeds.
- **Downstream contamination:** feeds #5, #6, and `hecc_stage.main()`'s own plot, where the NASA
  points are drawn as a single connected `"ko-"` line (`:404`) → a 7-speed zigzag, and the model
  is solved at 100 % only. Note `hecc_stage.main()` **also hardcodes** `NASA_CHOKE = 5.24` (`:382`,
  used at `:402/:434/:443`) — that constant is *independent* of the file and would **disagree**
  with a `max(mdot)`-derived choke if the file changed, producing a self-inconsistent figure.

### 2. `my_scripts/hecc_identifiability.py:122` `nasa_map()` — DIRECT READER
```python
with open(REPO/"data"/"hecc"/"map_vaned.csv") as fh:
    rows = list(csv.DictReader(fh))
return sorted((float(r["mdot_corr_kgs"]), float(r["PR_tt"]), float(r["eta_poly"])) for r in rows)
```
- **Reads columns:** identical to #1 (`mdot_corr_kgs`, `PR_tt`, `eta_poly`).
- **Breaks on swap:** same `KeyError`s as #1. (H-SPEED) `score()` (`:198`) calls `stage.solve(mdot=m,
  rpm=21789,…)` for **every** measured row and builds `rms_PR`, `rms_eta` from
  `op/measured − 1`. Scoring a 100 %-speed model against 70–105 % measured PR/eta makes both RMS
  values **meaningless** and changes the reported identifiability spread and the `2 %`-tolerance
  verdict count. The choke term (`TARGET_CHOKE = 5.24`, `:118`) is a **hardcoded constant**, not
  from the file — so the choke arm is unaffected, but the PR/eta arms are corrupted.
- **Also:** row count 20→147 multiplies `stage.solve` calls per Monte-Carlo draw (×~7 rows × 400
  samples) — a runtime blow-up, not a correctness break.

### 3. `my_scripts/extract_hecc_throat_areas.py` — DOES NOT READ THE FILE
- Verified: the only `open()` is the **write** of `throat_areas.csv` (`:473`). Lines `111`, `442`,
  `511` are a **comment**, a **print**, and a **CSV-header comment** citing the file.
- **Hardcoded constants derived from the plateau:** `MDOT_CHOKE_NASA = 5.24` (`:115`),
  `PR_CHOKE = 4.0999` (`:116`, explicitly *"stage PR at the ONSET of that plateau"*),
  `PR_DESIGN = 4.6847` (`:117`).
- **Breaks on swap:** nothing at runtime. **But** these constants are the very numbers the swap
  is meant to re-source, and `PR_CHOKE = 4.0999` is a **single chosen row** of the current file
  (row 7: `mdot 5.23037, PR 4.0999`). Picking the equivalent row from a 147-row archive file is
  **row selection = fitting** (see the constraint below). `PR_CHOKE` feeds `p02_choke` and hence
  the diffuser-throat capacity verdict (`5.17 kg/s vs 5.24`) — a number quoted in `docs/`.

### 4. `my_scripts/choke_probe.py:35` — DOES NOT READ THE FILE
- Verified: no `open()` of `map_vaned.csv`. `:35` is `NASA_CHOKE_KGS = 5.240` (a hardcoded
  constant, cited to the plateau **and** to CR-2014-218114 p.143 "11.5 lbm/s"); `:163` is a print
  string. `NASA_PR_TT = 4.6847` (`:36`) likewise hardcoded.
- **Breaks on swap:** nothing at runtime. The constant `5.240` is **already** dual-sourced to the
  NASA CR text, so it does not depend on the CSV; but if the swap changes the *documented* plateau
  value, `5.240` here would silently disagree with it.

### 5. `my_scripts/figures/fig07_hecc_speedline.py:86` — TRANSITIVE READER (paper figure)
```python
nasa = hecc_stage.nasa_speedline()          # :86
m_choke_nasa = max(p[0] for p in nasa)      # :101
choke_err = 100*(m_choke_model/m_choke_nasa - 1)   # :103
```
- **Reads:** whatever #1 returns. `m_choke_nasa = max(mdot)`.
- **Breaks on swap:** (H-SPEED) `m_choke_nasa` jumps from `5.239` to the **105 % max ≈ 5.67**, so
  the printed and drawn `choke_err` collapses from `+10.7 %` toward `≈ +2 %` — **a false, flattering
  paper number**, drawn on `fig07_hecc_speedline.{pdf,png}` (the paper's F7) and inside its caption
  text (`:320`, `:325`). The measured line itself (`ax1.errorbar`, `ax2.plot`) becomes a 7-speed
  zigzag plotted against a single 100 % model curve. This is a **scored/paper artefact silently
  changing sign of its headline**.

### 6. `my_scripts/current_numbers.py:207` — TRANSITIVE READER **(HIGHEST SEVERITY — missed by the scout)**
```python
nasa_map  = hecc_stage.nasa_speedline()     # :207
choke_nasa = max(p[0] for p in nasa_map)    # :208
```
- `current_numbers.py` **generates `docs/paper/CURRENT-NUMBERS.md`**, the project's *single source
  of truth*, guarded by `tests/validation/test_current_numbers.py` (re-solves and diffs every digit).
- **Breaks on swap:** (H-SCHEMA) `KeyError` via #1 → generator crashes → **all** CURRENT-NUMBERS
  regeneration fails. If the schema is fixed but speed is not (H-SPEED), `choke_nasa` silently
  becomes `≈ 5.67`; the guard test then **fails** (drift), and the "fix" is to regenerate — which
  **bakes the corrupted 5.67 into the paper's canonical file**. This is exactly the failure the
  CLAUDE.md "never type a number / regenerate never retype" rule is meant to prevent, arriving
  through the generator itself. **This is the blocker that makes the swap RISKY, not merely
  NEEDS-MIGRATION.**

---

## What is safe vs. what breaks — summary

| # | Consumer | Opens file? | Breaks on schema (H-SCHEMA) | Breaks on 7-speed (H-SPEED) | Touches a paper/scored number? |
|---|---|---|---|---|---|
| 1 | `hecc_stage.nasa_speedline` | **yes** | `KeyError eta_poly` / header | interleaves speeds | via #5, #6 |
| 2 | `hecc_identifiability.nasa_map` | **yes** | `KeyError eta_poly` / header | RMS PR/eta meaningless | identifiability verdict |
| 3 | `extract_hecc_throat_areas` | no (comments only) | — | — | hardcoded `5.24/4.0999`; `PR_CHOKE` is a chosen row |
| 4 | `choke_probe` | no (comment/const only) | — | — | hardcoded `5.240` (also CR-sourced) |
| 5 | `fig07_hecc_speedline` | via #1 | crashes via #1 | **`choke_err` +10.7 %→≈+2 %** | **YES — F7 figure + caption** |
| 6 | `current_numbers` | via #1 | **generator crash** | **`choke_nasa` 5.24→≈5.67** | **YES — CURRENT-NUMBERS.md (guarded)** |

---

## Migration checklist (what MUST change before a swap)

**M1 — Filter to 100 % Nc, mechanically, in the file readers (#1 and #2).**
Both `nasa_speedline()` and `nasa_map()` must select `speed_pct == 100` (equivalently
`rpm ≈ 21789`, exact criterion pinned to the archive value) **before** returning. The model is
solved only at 100 %; the map must match. This filter is **mechanical** (a fixed speed equality),
not a choice of rows — it is legitimate. *Alternative, cleaner:* keep the on-disk map multi-speed
and add a `speed_pct` argument threaded to the solver's RPM; out of scope for E-R13a housekeeping.

**M2 — Preserve exact column names OR update every reader.** The readers need
`mdot_corr_kgs`, `PR_tt`, **`eta_poly`**. The 121-row proxy carries `eta_tt`, not `eta_poly`.
Either the archive extraction must emit `eta_poly` (mechanically, from the archive), or #1/#2 must
switch to whatever polytropic column the archive provides. **Do not silently substitute `eta_tt`
for `eta_poly`** — they are different quantities (fig07 `:59–61` and `01-uncertainty.md` §1 turn on
exactly this distinction).

**M3 — Make readers skip the provenance header.** `csv.DictReader` must be fed a comment-stripped
stream (e.g. filter lines starting with `#`) in #1 and #2, mirroring how `throat_areas.csv` is
written with a `#` block. Without this, the mandated provenance header is itself the break.

**M4 — Re-derive, do not re-type, the hardcoded constants.** `NASA_CHOKE = 5.24`
(`hecc_stage.py:382`), `NASA_CHOKE_KGS = 5.240` (`choke_probe.py:35`), `TARGET_CHOKE = 5.24`
(`hecc_identifiability.py:118`), `MDOT_CHOKE_NASA = 5.24` / `PR_CHOKE = 4.0999` / `PR_DESIGN =
4.6847` (`extract_hecc_throat_areas.py:115–117`). After the swap, confirm the 100 %-filtered file
still yields these to the digit; if any changes, that is a **result change** and must be reported,
not edited to match.

**M5 — Regenerate and re-inspect the paper artefacts.** Re-run `current_numbers.py` and
`fig07_hecc_speedline.py` and **eyeball `choke_nasa` / `choke_err`**: they must stay `≈5.24` and
`≈+10.7 %`. If they don't, the swap changed a scored number and the swap is wrong, not the number.

**M6 — Reconcile `hecc_stage.main()`'s hardcoded `NASA_CHOKE = 5.24` (`:382`) with the file.**
Post-swap the plot draws both a file-derived NASA line and a literal `5.24` axvline; keep them
consistent or the figure contradicts itself.

## Invariants a guarding test MUST assert (prereg §E-R13a: "guarded by a test")

1. **Schema:** the file exposes exactly the columns the readers require, including `eta_poly`
   (or the readers are updated in lockstep and the test pins the new names).
2. **Speed provenance:** the *100 %-filtered* view has all rows at `speed_pct == 100` /
   `rpm == <archive 100 % value>`, and the filter yields a non-empty, monotone-in-mdot set.
3. **Choke invariant (the load-bearing one):** `max(mdot | speed_pct==100)` and the derived
   `choke_nasa` used by `current_numbers.py` stay within tolerance of `5.24 kg/s`
   (currently `5.23945`). This is the single assertion that would have caught the 7-speed
   `max()` corruption.
4. **Provenance header present and skipped:** the file begins with `#` comment lines and the
   readers still parse (round-trip test).
5. **Row count is recorded, not chosen:** the test asserts the mechanical row count (e.g. 147 /
   the 100 % subset count) as a fixed number, so any future silent re-selection trips it.

## RECORDED CONSTRAINT — mechanical extraction only (prereg 03 §E-R13a, and rule 7b)

The extraction and the 100 % filter must be **purely mechanical**: a fixed `speed_pct`/`rpm`
equality and verbatim column copy. **The moment the migration requires *choosing* which rows are
the settled/steady 100 % choke plateau — or re-deriving `PR_CHOKE` by picking "the onset row" —
that is FITTING and belongs in a pre-registration (03 §E-R13a), not in this housekeeping swap.**
This bites specifically because CLAUDE.md rule 7b requires validating **only settled (end-of-dwell)
points**, and `UFLAG` tracks campaign, not settling — so isolating steady 100 % choke rows from a
147-row multi-speed archive is *exactly* the kind of row selection the constraint forbids doing
silently. If the archive's 100 % speedline is not already the settled tail, stop and prereg it.
