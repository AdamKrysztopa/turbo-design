# P2 prerequisite: solve cost + driver shape

Status: in progress (2026-07-17)

## D4 — Convergence and failure (answered from code)

Non-convergence is LOUD, never silent. `turbodesign/centrifugal/solver.py`:
- `Choked(Exception)` — solver.py:33 — raised by name when a station cannot pass mdot at Mm=1
  (raised at solver.py:202,205,241,243). Carries `station`, `mdot`, `mdot_choke`.
- `NotConverged(Exception)` — solver.py:209 — "never returned silently". Raised at
  solver.py:246 (brentq not converged within maxiter) and solver.py:251 (re-evaluated
  residual > `residual_tol=1e-8` relative to mdot, solver.py:222,249-253). The coupled TE
  solve verifies Brent's own converged flag AND re-checks the physical residual at the root.
- So the API already distinguishes: converged (returns `OperatingPoint`) / choked
  (`Choked`) / failed (`NotConverged`). Driver only needs try/except mapping to a
  status field — no solver change required.
- Caveat: `_n_te_iterations` is computed but "not consumed further" (solver.py:577
  comment) — iteration count/final residual is NOT on the return value; recording
  residuals per case needs a small surfacing change (or re-evaluate residual in driver).

## D5 — What one solve returns (`OperatingPoint`, solver.py:71-131)

Fields: `PR` (impeller-only), `psi`, `stations: StationSeries` (impeller_le, impeller_te
ThermoState — solver.py:60-68 hard-codes exactly two impeller stations), `losses:
EvaluatedLosses` (never None), `work_euler`, `work_actual`, `eta_poly` (impeller),
`impeller_eta_is`, `stage_states: tuple` (stationary path states when components
configured), `stage_PR`, `stage_eta_poly`, `stage_eta_poly_realgas`, `stage_exit` property.
ThermoState (state.py:163-186): P0, T0, P, T, P0R, P0R_is, T0R, rothalpy, U, Vm, Vx, Vr,
Vt, W, s — per impeller station. NOT on it: r, b, area, blockage, M, M_m, beta, alpha —
all derivable (M from T; angles from Vm/Vt/W; r/b/area/blockage from the Stage geometry
the driver itself constructs). Stationary `stage_states` are `FlowState` (diffusion.py)
with P, P0, T, T0, Vm, Vt, b, r, rho, s — measured in the benchmark serialization.
EvaluatedLosses (losses.py:304-318): per-model dicts `internal: Dict[str,float]`,
`parasitic: Dict[str,float]` keyed by class name — the rule-6 split is ALREADY the return
shape, never summed across kinds. NOT surfaced: slip sigma (computed at solver.py:392,562,
discarded — recomputable from stage.slip + solved state), TE iteration count/residual
(solver.py:577 `_n_te_iterations` unconsumed). Minimum surfacing change: add sigma +
n_iterations/residual fields to OperatingPoint, or recompute in driver (no repo change).

## D1 — Timings (measured 2026-07-17, bench_solve.py in this scratchpad, 2 fresh
## `uv run python` processes; per-point via time.perf_counter)

- build Stage: 0.0005-0.0010 s
- design-point solve (n=30, after warmup): median 0.0154-0.0157 s, min 0.0149,
  max 0.0166 (run1) / 0.0164 (run2)
- full speedline as scripted (mdot 4.60->choke, step 0.02): 51 converged points +
  1 choke in 0.813 s total (~16 ms/pt)
- easy vs hard spread is NEGLIGIBLE: fastest ok 0.0151 s (mdot 4.90), slowest ok
  0.0169 s (mdot 5.60, last point before choke) — 1.12x, no 10x tail
- low flow (4.20, 4.40 kg/s): 0.0156-0.0159 s, converged — same cost
- failure path is CHEAPER than success: choke detected in 0.0090 s at mdot 5.62
- NOTE: benchmark holds P01/T01 at hecc_stage.py standard-day and sweeps mdot only;
  archive cases vary P00/T00/NCRPM but exercise the identical solve path.

## D2 — Extrapolation

600 cases x ~0.016 s = **~10 s serial** (measured rate; 51 pts / 0.813 s).
Even a 10x pessimism margin for off-design inlet states is ~2 min. A full re-solve
per coefficient change is SECONDS. Driver can be a dumb serial loop; parallelism and
resume are optional; `--baseline` re-render-without-re-solve is a nicety, not essential.

## D3 — Parallelism + determinism

- Deterministic bit-for-bit: two in-process solves identical (float .hex() over every
  OperatingPoint/ThermoState/loss field); two separate processes produced the SAME
  sha256 (c5737cffde58f75b). Consistent with test_current_numbers.py byte-for-byte guard.
- AST scan of turbodesign/centrifugal/*.py module level: no `global` statements (the one
  grep hit is a docstring, losses.py:168), no lru_cache, no RNG, no os.environ, no writes.
  Only file I/O is a read in geometry.py:142. `coefficients.py` FROZEN/CANDIDATES are
  MappingProxyType (immutable, lines 57, 207). NO_LOSSES sentinel never mutated.
  Solver uses scipy brentq only. Stage is a frozen dataclass.
- Verdict: safe for multiprocessing/joblib — but unnecessary at ~10 s serial.

## D4 addendum — the taxonomy gap

Stationary-component choke raises bare `ValueError("no subsonic solution ... CHOKED")`
at diffusion.py:741 (only runtime raise; others are config validation) — NOT the typed
`Choked`. hecc_stage.py:312 therefore catches `except Exception`. The campaign driver
must catch {Choked, NotConverged, ValueError-from-diffusion} and record distinct
statuses; cleanest fix is diffusion raising Choked (one-line, out of scope today).

## D6 — Results file size (measured)

One fully-serialized record (inputs + status + overall + both impeller ThermoStates +
all stage FlowStates + per-model loss dicts) = **2,441 bytes** -> 600 cases ~ **1.46 MB**.
BUT the spec's per-record "coefficient-ledger blob": data/coefficients.md is 132,250
bytes; embedding per record = ~79 MB. Store the ledger ONCE per file (header record) or
as a content hash per record. Committability is moot on this tree: .git/info/exclude
excludes my_scripts/ AND data/ (and docs/centrifugal/, tests/) — results.jsonl is
local-only wherever it lives, and regenerating it costs ~10 s anyway.

## D7 — Recommendation

Minimum viable driver = **dumb serial loop with typed status capture**:
one JSONL record per case (append as-you-go gives crash-resume for free), fields per
06 §2 [2], status in {converged, choked, not_converged, error:<msg>}, ledger stored
once + hashed per record. No multiprocessing, no resume machinery, no baseline cache —
at 10 s/600 cases they solve nothing. What NOT to paint over: (a) keep the per-case
record self-contained JSON so parallelism can be added by chunking later; (b) catch the
three failure types explicitly, never `except Exception: break`; (c) surface sigma +
convergence residual (recompute in driver today; move onto OperatingPoint when a repo
change is in scope).

