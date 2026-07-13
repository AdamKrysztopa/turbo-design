"""GUARD: THE DRIVERS THAT BACK CLAIMS IN THE PAPER MUST STILL RUN.

    NOTHING IN THIS PROJECT RAN THE DRIVERS.

So `my_scripts/hecc_slip_blade_count.py` -- the probe behind assumption A13 (Wiesner's blade
count is undefined on a splittered impeller; `Z_eff` is a convention WE invented) -- sat
BROKEN for weeks:

    TypeError: FixedZWiesner.sigma() got an unexpected keyword argument 'dbeta_dm'

Its local slip override pinned an argument list, the `SlipModel` protocol later grew a
`dbeta_dm` parameter (the Qiu-slip work), and the probe stopped executing. The paper went on
citing its result. A reproducibility referee found it by the simple expedient of RUNNING it.

    A PROBE THAT NO LONGER RUNS CANNOT SUPPORT A CLAIM.
    AND A CLAIM WHOSE PROBE NOBODY RUNS IS A CLAIM NOBODY IS CHECKING.

This guard executes each driver that backs a claim in the paper, in a subprocess, and fails
if it crashes. It does not check the ANSWER -- the other guards do that. It checks the far
more basic thing nobody was checking: THAT THE THING STILL EXECUTES AT ALL.

NO `pytest.mark.validation`: that marker is skipped by default, and a guard that does not
run is not a guard.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "my_scripts"

# Drivers whose OUTPUT is cited in the paper. Each must execute cleanly.
# (Excluded: the figure scripts -- test_figure_numbers.py already guards their artefacts --
#  and flowpath_builder.py, which is a CLI tool and takes arguments.)
DRIVERS = [
    "hecc_slip_blade_count.py",  # A13: the Z_eff convention. WAS BROKEN.
    "hecc_which_loss_is_missing.py",  # the parasitic-scaling diagnostic. Had a hard-coded path.
    "hecc_impeller_only.py",  # E-R9: the diffusion-system gate
    "correlation_audit.py",  # the parameter each correlation keys on
    "preadoption_control.py",  # the adoption counterfactual
    "aungier_range_check.py",  # who is inside Aungier's published range
]


@pytest.mark.parametrize("driver", DRIVERS)
def test_driver_still_executes(driver: str) -> None:
    path = SCRIPTS / driver
    assert path.is_file(), f"{driver} is cited by the paper and is NOT IN THE REPO."

    proc = subprocess.run(
        [sys.executable, str(path)],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert proc.returncode == 0, (
        f"\n*** {driver} NO LONGER RUNS. ***\n\n"
        "This driver backs a claim in the paper. If it does not execute, that claim is not\n"
        "reproducible and nobody is checking it -- which is exactly how the A13 slip probe\n"
        "rotted for weeks behind a changed method signature while the paper kept citing it.\n\n"
        f"--- stderr (last 40 lines) ---\n" + "\n".join(proc.stderr.strip().splitlines()[-40:])
    )


def test_no_driver_hard_codes_an_absolute_path() -> None:
    """A path to one person's laptop is not a reproducible artefact."""
    offenders = []
    for py in sorted(SCRIPTS.rglob("*.py")):
        for n, line in enumerate(py.read_text().splitlines(), 1):
            if 'Path("/' in line and "__file__" not in line and not line.strip().startswith("#"):
                offenders.append(f"{py.relative_to(REPO)}:{n}: {line.strip()[:90]}")
    assert not offenders, (
        "*** A DRIVER HARD-CODES AN ABSOLUTE PATH. ***\n"
        "Nobody else can run it, and the paper's numbers come out of these files.\n"
        "Derive the repo root from __file__.\n\n" + "\n".join(offenders)
    )
