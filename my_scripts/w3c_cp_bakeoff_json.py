"""W3c vaned-diffuser Cp bake-off → JSON dump (D0 incumbent vs D1 Galvas 1973).

Regenerates the per-speed, per-row Cp bake-off by delegating EVERY number to
``w3c_bakeoff.score_line`` and writes it to ``my_scripts/outputs/w3c_bakeoff.json``.

    uv run python my_scripts/w3c_cp_bakeoff_json.py

This driver TYPES NO Cp/phi/mdot literal — all values are read off the frozen
``Score`` dataclass. It scores nothing new and changes no coefficient; it only
serialises the existing bake-off for the figure generator.
"""

from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

# The physics-guard hook prints a LossType.Enthalpy warning on import/solve; it is
# expected upstream noise (CLAUDE.md), so silence it around the import and all calls.
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import w3c_bakeoff as w  # noqa: E402

SPEED_FRACS = (0.70, 0.75, 0.85, 0.90, 0.95, 1.00, 1.05)
SELECTION_SPEED = "70"
OUT_PATH = REPO / "my_scripts" / "outputs" / "w3c_bakeoff.json"


def _row_dict(s) -> dict:
    return {
        "rdg": s.rdg,
        "campaign": s.campaign,
        "phi": s.phi,
        "mdot_c": s.mdot_c,
        "cp_meas": s.cp_meas,
        "spread": s.spread,
        "cp_d0": s.cp_d0,
        "cp_d1": s.cp_d1,
        "d1_status": s.d1_status,
        "m_th": s.m_th,
        "b5": s.b5,
    }


def _speed_entry(frac: float) -> dict:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        scores = w.score_line(frac, "vaned")
    scores = sorted(scores, key=lambda s: s.phi)
    rows = [_row_dict(s) for s in scores]
    d1_in_band = sum(
        1 for s in scores if s.cp_d1 is not None and abs(s.cp_d1 - s.cp_meas) <= s.spread
    )
    d1_scoreable = sum(1 for s in scores if s.cp_d1 is not None)
    d0_in_band = sum(
        1 for s in scores if s.cp_d0 is not None and abs(s.cp_d0 - s.cp_meas) <= s.spread
    )
    return {
        "rows": rows,
        "d1_in_band": d1_in_band,
        "d1_scoreable": d1_scoreable,
        "d0_in_band": d0_in_band,
        "n_rows": len(rows),
    }


def main() -> None:
    speeds: dict[str, dict] = {}
    errored: list[str] = []
    for frac in SPEED_FRACS:
        key = str(round(frac * 100))
        try:
            entry = _speed_entry(frac)
            if not entry["rows"]:
                # Not an exception, but no scoreable rows — still a valid (empty) entry.
                pass
            speeds[key] = entry
        except Exception as exc:  # noqa: BLE001 — one bad speed must not kill the dump
            speeds[key] = {"rows": [], "error": str(exc)}
            errored.append(key)

    data = {"selection_speed": SELECTION_SPEED, "speeds": speeds}

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(data, indent=2))

    print(f"wrote {OUT_PATH}")
    sel = speeds.get(SELECTION_SPEED, {})
    sel_rows = sel.get("rows", [])
    print(f"selection speed {SELECTION_SPEED}: {len(sel_rows)} rows")
    if sel_rows:
        print(f"  first row: {json.dumps(sel_rows[0])}")
        print(f"  last  row: {json.dumps(sel_rows[-1])}")
    if errored:
        print(f"ERRORED speeds: {', '.join(errored)}")


if __name__ == "__main__":
    main()
