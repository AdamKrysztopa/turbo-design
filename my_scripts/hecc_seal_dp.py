"""P5 STUDY -- backface seal ΔP (CLSDP): LOCATE, propose, hold out (findings/18).

A sensitivity probe: does the UNMODELLED backface seal ΔP move the measured map, and does
that show up as a residual the frozen model cannot see? It does NOT adopt, fit, or add a
CLSDP term -- no coefficient is touched; the solve runs the frozen set. **Governs nothing --
it reports. Re-run, never recall.**

Self-contained: this REPLACES the earlier uncommitted ``scratchpad/seal_dp_study.py``. It
reads only the committed archive + decoder and re-solves live through the frozen model
(``hecc_campaign.solve_case``), so the guarded macro generator can quote the null on a clean
checkout. Reproduces ``findings/18`` exactly (43 pairs, dRES_TPR30 mean/SEM = -0.63).

Method (findings/18 §0-2, LOCKED):
  * Sign convention throughout: Δ = true - model;  d(x) = x(CLSDP≈0.5) - x(CLSDP≈0).
  * The seal isolate is  dRES = (measured - model)|0.5 - (measured - model)|0 -- it subtracts
    off exactly the part the model CAN see (flow, clearance, P0/T0), leaving what it cannot.
  * Matching: within each shared speedline, each CLSDP≈0 point is paired to its nearest
    CLSDP≈0.5 point in corrected flow MDOTC, one-to-one, |Δṁ| ≤ 0.05 lbm/s, both converged.
    The two files are byte-identical in header, same 12-mil exit clearance, same TD00 inlet,
    same impeller -- they differ ONLY in seal ΔP and in which points were walked.

LOCKED CAVEAT (findings/18 §3, and the E-R13d SUM caveat): the one channel where seal-ΔP is
statistically resolvable is efficiency (~+0.12-0.15 pt), but vaneless η is not scoreable
(±5-10 % band), the model carries no independent η at these planes, and with NO torque
channel parasitic-vs-internal is inseparable. Efficiency is reported qualitatively only; the
PR null is what this driver quantifies.

Run:  uv run python my_scripts/hecc_seal_dp.py
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "my_scripts"))

import scorecard_data as sd  # noqa: E402

# The purpose-built matched pair (findings/18 §0). CLSDP is generated PSID.
FILE_HI = "HECCtductData_TD00_12MilExitClearance.csv"  # CLSDP ≈ 0.5
FILE_LO = "HECCtductData_TD00_12MilExitClearance_CLSDP0.csv"  # CLSDP ≈ 0
MDOTC_MATCH_TOL = 0.05  # lbm/s -- the pre-registered one-to-one nearest-flow window


def _res(case: dict, channel: str) -> float | None:
    """Model residual Δ = x_true - x_model for one channel, or None if either is absent."""
    ch = case["channels"][channel]
    if ch["x_true"] is None or ch["x_model"] is None:
        return None
    return ch["x_true"] - ch["x_model"]


def _solve_pair_cases() -> tuple[list[dict], list[dict]]:
    """Live-solve both CLSDP files; return (converged CLSDP≈0.5, converged CLSDP≈0) cases."""
    import hecc_campaign as hc  # noqa: PLC0415
    from hecc_cases import read_map_rows  # noqa: PLC0415

    decoder = sd.load_decoder(sd.DECODER_PATH)
    archive_index = sd.load_archive_index(sd.ARCHIVE_DEFAULT, decoder)
    rows = read_map_rows(sd.ARCHIVE_DEFAULT, decoder)
    want = [r for r in rows if r["source_file"] in (FILE_HI, FILE_LO)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # correlation-range warnings; keep the guard output clean
        records = [hc.solve_case(r) for r in want]
    cases = sd.build_cases(records, archive_index, decoder)
    conv = [c for c in cases if c["status"] == "converged"]
    hi = [c for c in conv if c["source_file"] == FILE_HI]
    lo = [c for c in conv if c["source_file"] == FILE_LO]
    return hi, lo


def _speedline(case: dict) -> int | None:
    """Shared-speedline key: the ~100/95/... corrected-speed cluster. round(NC) separates the
    four nominal speedlines cleanly (verified against findings/18's 43-pair count)."""
    return round(case["NC"]) if case["NC"] is not None else None


def _pair(hi: list[dict], lo: list[dict]) -> list[tuple[dict, dict]]:
    """One-to-one nearest-MDOTC pairing within each shared speedline (findings/18 §1). Greedy
    over lo in file order; deterministic. The two lowest 0.5-file speedlines have no CLSDP0
    partner and drop out -- a recorded consequence of the archive's row sets, not a filter."""
    used: set[int] = set()
    pairs: list[tuple[dict, dict]] = []
    for c0 in lo:
        s = _speedline(c0)
        if s is None or c0["MDOTC"] is None:
            continue
        cands = [
            c
            for c in hi
            if id(c) not in used
            and _speedline(c) == s
            and c["MDOTC"] is not None
            and abs(c["MDOTC"] - c0["MDOTC"]) <= MDOTC_MATCH_TOL
        ]
        if not cands:
            continue
        best = min(cands, key=lambda c: abs(c["MDOTC"] - c0["MDOTC"]))
        used.add(id(best))
        pairs.append((c0, best))
    return pairs


def _stats(vals: list[float]) -> dict:
    a = np.array(vals, dtype=float)
    n = len(a)
    sd_ = float(a.std(ddof=1))
    sem = sd_ / np.sqrt(n)
    return {
        "n": n,
        "mean": float(a.mean()),
        "sd": sd_,
        "sem": float(sem),
        "mean_over_sem": float(a.mean() / sem) if sem > 0 else float("nan"),
    }


def seal_dp_null() -> dict:
    """The seal-ΔP isolate on pressure ratio, per findings/18. Returns dRES stats for TPR30
    (impeller) and TPR70 (stage) plus the flow-offset confound dMDOTC. The headline is
    ``tpr30['mean_over_sem'] = -0.63``: buried in the point scatter -- seal-ΔP is NOT a
    candidate explanation for the structural residual."""
    hi, lo = _solve_pair_cases()
    pairs = _pair(hi, lo)
    out: dict[str, dict] = {"n_hi": {"n": len(hi)}, "n_lo": {"n": len(lo)}}
    for ch in ("TPR30", "TPR70"):
        dres = []
        for c0, c5 in pairs:
            r0, r5 = _res(c0, ch), _res(c5, ch)
            if r0 is not None and r5 is not None:
                dres.append(r5 - r0)
        out[ch] = _stats(dres)
    out["dMDOTC"] = _stats([c5["MDOTC"] - c0["MDOTC"] for c0, c5 in pairs])
    out["n_pairs"] = len(pairs)
    return out


def main() -> int:
    r = seal_dp_null()
    print("=== seal-ΔP (CLSDP) null -- LOCATE, propose, hold out (findings/18) ===")
    print(
        f"  converged: CLSDP≈0.5 n={r['n_hi']['n']}  CLSDP≈0 n={r['n_lo']['n']}  pairs={r['n_pairs']}"
    )
    for key, label in (
        ("dMDOTC", "dMDOTC (lbm/s) -- the flow confound"),
        ("TPR30", "dRES_TPR30 -- seal isolate, impeller"),
        ("TPR70", "dRES_TPR70 -- seal isolate, stage"),
    ):
        s = r[key]
        print(
            f"  {label:38s} mean {s['mean']:+.5f}  sd {s['sd']:.5f}  "
            f"SEM {s['sem']:.5f}  mean/SEM {s['mean_over_sem']:+.2f}  n {s['n']}"
        )
    print("  reading: |mean/SEM| < 1 on dRES_TPR30 -> seal-ΔP leaves NO resolvable residual on PR.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
