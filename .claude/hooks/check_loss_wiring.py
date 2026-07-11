#!/usr/bin/env python3
"""Guard against loss models that are configured but silently contribute nothing.

Real defect this catches (found 2026-07):
  All 14 centrifugal loss models in turbodesign/loss/compressor/otac.py declare
  `LossType.Enthalpy`. But compressor_math.py handles only Pressure / Polytropic /
  Entropy -- Enthalpy falls through to `row.Yp[:] = 0`.

  Result: attaching ImpellerVarious() to a rotor produced a LOSS-FREE, ISENTROPIC
  impeller. No error. No warning. The entire centrifugal loss suite was dead code.

This hook cross-references every LossType a model DECLARES against the LossTypes each
solver actually CONSUMES, and reports any that would be silently dropped to zero.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOSS_DIR = ROOT / "turbodesign" / "loss"
SOLVERS = {
    "compressor": ROOT / "turbodesign" / "compressor_math.py",
    "turbine": ROOT / "turbodesign" / "turbine_math.py",
}

DECL_RE = re.compile(r"super\(\)\.__init__\(\s*LossType\.(\w+)")
CLASS_RE = re.compile(r"^class\s+(\w+)")
HANDLED_RE = re.compile(r"LossType\.(\w+)")


def declared_loss_types() -> dict[str, list[str]]:
    """class name -> LossType declared, for every loss model on disk."""
    out: dict[str, list[str]] = {}
    if not LOSS_DIR.exists():
        return out
    for path in LOSS_DIR.rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        current = None
        for line in path.read_text(errors="ignore").splitlines():
            m = CLASS_RE.match(line)
            if m:
                current = m.group(1)
            d = DECL_RE.search(line)
            if d and current:
                out.setdefault(d.group(1), []).append(f"{path.relative_to(ROOT)}::{current}")
    return out


def handled_loss_types(solver: Path) -> set[str]:
    if not solver.exists():
        return set()
    return set(HANDLED_RE.findall(solver.read_text(errors="ignore")))


def main() -> int:
    try:
        json.load(sys.stdin)  # hook payload; we re-scan the tree regardless
    except Exception:
        pass

    declared = declared_loss_types()
    if not declared:
        return 0

    problems: list[str] = []
    for solver_name, solver_path in SOLVERS.items():
        handled = handled_loss_types(solver_path)
        if not handled:
            continue
        for lt, owners in sorted(declared.items()):
            if lt in handled:
                continue
            relevant = [o for o in owners if f"/{solver_name}/" in o.replace("\\", "/")]
            if not relevant:
                continue
            problems.append(
                f"  LossType.{lt} is DECLARED by {len(relevant)} model(s) but is NOT handled "
                f"by {solver_path.relative_to(ROOT)}.\n"
                f"    -> These models will silently contribute Yp = 0 (no loss, no error):\n"
                + "".join(f"       - {o}\n" for o in relevant[:6])
                + (f"       ... and {len(relevant) - 6} more\n" if len(relevant) > 6 else "")
            )

    if problems:
        sys.stderr.write(
            "\n[physics guard] SILENT DEAD LOSS MODEL(S) DETECTED\n\n"
            + "\n".join(problems)
            + "\nA loss model that is configured but contributes nothing is worse than one that\n"
            "errors: it produces a loss-free machine that looks converged.\n"
            "Fix: implement the missing LossType branch in the solver, or change the model's\n"
            "declared LossType to one the solver consumes.\n"
            "See CLAUDE.md and docs/centrifugal/00-root-cause-analysis.md (defect D).\n"
        )
        return 2  # surface to Claude

    return 0


if __name__ == "__main__":
    sys.exit(main())
