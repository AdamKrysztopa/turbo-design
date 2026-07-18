"""Solve every HECC archive case. Record; never judge.

The driver writes a typed status and moves on. It NEVER decides whether a case
counts -- that decision is the scorecard's, made visibly, by a human. If the
model fails to converge on 90% of the design space, that IS the result, and a
driver that dropped those cases would render a tidy scorecard over a model that
barely runs. See docs/new-nasa-data/plans/06-campaign-design.md Sec 2a.

The driver must catch ``Exception`` only (a blanket ``except`` already turned
real failures into map-truncation in hecc_stage.py:312, and ``BaseException``
would make a 574-case run un-interruptible) -- but ``classify`` itself is total
over ``BaseException``, so whatever the driver caught is classifiable.
"""

from __future__ import annotations

import dataclasses
import functools
import hashlib
import json
import math
import sys
from enum import Enum
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_MY_SCRIPTS = str(REPO / "my_scripts")
if _MY_SCRIPTS not in sys.path:
    sys.path.insert(0, _MY_SCRIPTS)

import hecc_stage  # noqa: E402
from hecc_cases import bcs_of, read_map_rows  # noqa: E402
from hecc_decoder import load_decoder  # noqa: E402

from turbodesign.centrifugal.solver import Choked, InletState, NotConverged  # noqa: E402

_DECODER_PATH = REPO / "data" / "hecc" / "archive_decoder.json"

# MDOTC is LBM/S (docs/new-nasa-data/inputs/appendix-inventory.md); converted here, the
# I/O boundary for this quantity (bcs_of/hecc_cases.py owns P00/T00/NCRPM/clearance/
# CLSDP, but not the mass-flow column -- it is not a boundary CONDITION).
LBM_TO_KG = 0.45359237  # exact, NIST


class Status(str, Enum):
    CONVERGED = "converged"
    CHOKED = "choked"
    NOT_CONVERGED = "not_converged"
    ERROR = "error"


def classify(exc: BaseException | None) -> Status:
    """Map a solve outcome to a status. Absence is NOT a status."""
    if exc is None:
        return Status.CONVERGED
    if isinstance(exc, Choked):
        return Status.CHOKED
    if isinstance(exc, NotConverged):
        return Status.NOT_CONVERGED
    # Stationary-row and inducer-throat chokes now raise the typed Choked (handled above),
    # so ERROR is reserved for genuinely UNFORESEEN failures. Recorded, never swallowed.
    return Status.ERROR


# --------------------------------------------------------------------- the driver
#
# hecc_stage.build(backsweep) returns ONE hardcoded Stage: the vaned-diffuser
# machine (VanelessSpace -> VanedDiffuser -> ExitGuideVanes, b3=0.559in). But the
# archive's 574 rows span 4 decoder configs -- vaned (stage-runnable) plus three
# vaneless/tduct configs that have NO vaned diffuser or EGV installed at all, and
# no 90-degree bend model exists yet to reach a full stage exit for them (that is
# P4, a later phase). 08-design-space.md's census already settled what IS runnable
# for those configs: impeller + vaneless space to the TPR30 plane (r=9.1074in,
# "TPR30's plane is r=9.108in", independent of what sits further downstream).
#
# So every config shares the SAME impeller geometry (HECC is one impeller behind
# different diffuser hardware) via dataclasses.replace, but `components` differs:
# vaned gets the full diffusion_system(); every other config gets ONLY a
# VanelessSpace built with ITS OWN decoder b3_in (0.480, never the vaned 0.559
# borrowed for a machine that doesn't have that pinch). One Stage per config,
# built once and memoized -- never per row, which is what keeps the flowpath CSV
# read (geometry.py:142, MeridionalPath.from_csv) out of the 574-case loop.
_STAGE_CACHE: dict[str, "hecc_stage.Stage"] = {}


@functools.lru_cache(maxsize=1)
def _decoder():
    return load_decoder(_DECODER_PATH)


def _stage_for_config(cfg) -> "hecc_stage.Stage":
    if cfg.key not in _STAGE_CACHE:
        base = hecc_stage.build(hecc_stage.BACKSWEEP)
        if cfg.diffuser == "vaned":
            stage = base
        else:
            # P4: the vaneless build is now a FULL STAGE -- vaneless diffuser -> 90-deg bend
            # -> EGV -> station 7 (Harrison 2024: bend + EGV are shared hardware, only the
            # diffuser is swapped). Its own b3 (0.480 in), never the vaned 0.559 pinch. The
            # transition-duct configs (TD00/TD01) share this downstream chain -- they differ
            # only in the INLET hub, upstream of the impeller eye, which the meanline does not
            # resolve; that is a documented limitation, not a per-config retune.
            components = tuple(hecc_stage.vaneless_diffusion_system(cfg.b3_in * hecc_stage.IN))
            stage = dataclasses.replace(base, components=components)
        _STAGE_CACHE[cfg.key] = stage
    return _STAGE_CACHE[cfg.key]


@functools.lru_cache(maxsize=1)
def _ledger_hash() -> str:
    """sha256 of a canonical JSON dump of the frozen coefficient set, computed ONCE
    per process -- never embedded per record (06 Sec[2]: 132 KB blob x 574 records
    would cost ~79 MB for ~1.2 MB of real data). ``run()`` also writes the full
    ledger once, alongside the results file.
    """
    from turbodesign.centrifugal.coefficients import FROZEN

    canon = json.dumps(dict(FROZEN), sort_keys=True)
    return hashlib.sha256(canon.encode()).hexdigest()


def _slip_factor(op, stage) -> float:
    """sigma, inverted from ``Vt2 = sigma*U2 + Cm2*tan(beta2b)`` (solver.py:379-400,
    docs/PHYSICS-RULES.md rule 7) using ONLY what ``OperatingPoint`` already returns --
    ``op.stations.impeller_te`` (Vt, Vm, U) and ``stage.impeller.backsweep_deg``.
    ``sigma`` itself (solver.py:392,562) is a local inside ``Stage.solve`` and never
    reaches ``OperatingPoint``; this reconstructs it rather than patching upstream to
    return it (turbodesign/ stays at zero lines changed).
    """
    te = op.stations.impeller_te
    tan_b2b = math.tan(math.radians(stage.impeller.backsweep_deg))
    return (te.Vt - te.Vm * tan_b2b) / te.U


def _te_residual(op, stage, mdot: float) -> float:
    """Mass-flux residual at the CONVERGED impeller-exit Cm2, mirroring
    ``te_residual`` (solver.py:509-544, 577): ``rho2*Cm2*A2 - mdot``. Recomputed from
    ``op.stations.impeller_te``'s static P/T (rho2 = P/(R*T), ideal gas) and the same
    blocked exit area the solver used (``Station.area``, geometry.py:52-54). The
    solver's own ``_n_te_iterations``/residual are local and discarded (solver.py:577's
    comment: "not consumed further"); this is the closest reconstruction available
    from the returned state, and is the per-case convergence QUALITY signal
    ``converged`` alone does not give.
    """
    te = op.stations.impeller_te
    rho2 = te.P / (stage.fluid.R * te.T)
    te_geom = stage.path.station_at_radius(stage.impeller.r_te).with_blockage(
        stage.impeller.blockage
    )
    return rho2 * te.Vm * te_geom.area - mdot


def _model_dict(op, stage, mdot: float) -> dict:
    """A plain, JSON-safe dict of OperatingPoint's fields (solver.py:71-131), plus two
    values the solver computes internally and discards: the slip factor sigma and the
    TE continuity residual (06 Sec 2b; P2a Task 6). Both are RECOMPUTED here from
    ``op``/``stage``/``mdot`` -- never read off a private solver local -- so
    ``turbodesign/`` stays untouched.

    Losses stay split internal/parasitic (EvaluatedLosses, losses.py:309-310) and
    are NEVER summed into one number -- CLAUDE.md rule 6: internal losses destroy
    P0 without changing work, parasitic losses add work without a pressure
    signature, and lumping them erases exactly the distinction the efficiency
    split needs. No "total" key is emitted.
    """
    return {
        "slip_factor": _slip_factor(op, stage),
        "te_residual": abs(_te_residual(op, stage, mdot)),
        "PR": op.PR,
        "psi": op.psi,
        "eta_poly": op.eta_poly,
        "impeller_eta_is": op.impeller_eta_is,
        "work_euler": op.work_euler,
        "work_actual": op.work_actual,
        "stations": {
            "impeller_le": dataclasses.asdict(op.stations.impeller_le),
            "impeller_te": dataclasses.asdict(op.stations.impeller_te),
        },
        "stage_states": [dataclasses.asdict(s) for s in op.stage_states],
        "stage_PR": op.stage_PR,
        "stage_eta_poly": op.stage_eta_poly,
        "stage_eta_poly_realgas": op.stage_eta_poly_realgas,
        "losses": {
            "internal": dict(op.losses.internal),
            "parasitic": dict(op.losses.parasitic),
        },
    }


# Standard-day reference (14.696 psia / 518.67 R). MDOTC and NCRPM are corrected TO this
# reference (metaData: "corrected to inlet conditions (station 0)"), so a corrected-flow /
# corrected-speed solve must run at THIS inlet -- never the rig-actual plenum P00/T00.
STD_DAY_P0 = 101325.0
STD_DAY_T0 = 288.15

# Flow convention. The archive gives BOTH a physical flow (MDOT) and a corrected flow (MDOTC),
# and both a physical and a corrected speed. A solve must be INTERNALLY CONSISTENT:
#   "corrected" -- MDOTC + NCRPM (both corrected) at STANDARD-DAY inlet. Matches hecc_stage.py's
#                  design-point solve and the corrected map the rig data is plotted on. DEFAULT.
#   "physical"  -- MDOT + physical shaft speed (NCRPM*sqrt(T00/288.15)) at the rig-actual P00/T00.
# The prior code mixed them -- corrected MDOTC/NCRPM at the rig-actual inlet -- which overstates
# the physical flow at the rig's reduced inlet pressure and MANUFACTURES chokes. See docs.
DEFAULT_CONVENTION = "corrected"


def _flow_and_inlet(bcs, row: dict, convention: str) -> tuple[float, float, InletState]:
    """(mdot_kg_s, rpm, inlet) for one case under a self-consistent flow convention."""
    if convention == "corrected":
        mdot = float(row["MDOTC"]) * LBM_TO_KG
        return mdot, bcs.n_rpm, InletState(P0=STD_DAY_P0, T0=STD_DAY_T0)
    if convention == "physical":
        mdot = float(row["MDOT"]) * LBM_TO_KG
        rpm_phys = bcs.n_rpm * math.sqrt(bcs.t0_k / STD_DAY_T0)  # NCRPM is corrected -> un-correct
        return mdot, rpm_phys, InletState(P0=bcs.p0_pa, T0=bcs.t0_k)
    raise ValueError(f"unknown flow convention {convention!r} (expected 'corrected' or 'physical')")


def _solve(bcs, row: dict, convention: str = DEFAULT_CONVENTION) -> dict:
    cfg = _decoder().config_of(row["source_file"])
    stage = _stage_for_config(cfg)
    impeller = dataclasses.replace(stage.impeller, tip_clearance=bcs.clearance_mean_m)
    stage = dataclasses.replace(stage, impeller=impeller)
    mdot_kg_s, rpm, inlet = _flow_and_inlet(bcs, row, convention)
    op = stage.solve(mdot=mdot_kg_s, rpm=rpm, inlet=inlet)
    return _model_dict(op, stage, mdot_kg_s)


def solve_case(row: dict, convention: str = DEFAULT_CONVENTION) -> dict:
    bcs = bcs_of(row)
    record = {
        "case_id": f"{row['source_file']}::{row['RDG']}",
        "source_file": row["source_file"],
        "row_index": row["row_index"],
        "RDG": row["RDG"],
        "bcs": dataclasses.asdict(bcs),
        # The flow convention this case was SOLVED under (see _flow_and_inlet). The prior code
        # silently ran corrected flow at the rig-actual inlet -- inconsistent, and it fabricated
        # chokes. Recording it makes the convention auditable per case.
        "convention": convention,
        # The corrected-flow map coordinate (MDOTC, lbm/s -> kg/s), recorded on EVERY case so a
        # speedline can be reconstructed. This is the x-axis the measured map is plotted on,
        # independent of which convention the solve used.
        "mdot_kg_s": float(row["MDOTC"]) * LBM_TO_KG,
        "status": None,
        "model": None,
        "error": None,
        # Structured choke result: a choked case is NOT a null. The requested mdot IS the
        # measured rig flow, so mdot_choke < mdot_requested means the MODEL under-predicts
        # flow capacity -- it chokes where the rig ran. This margin is the P3 signal and is
        # promoted here (from the Choked exception) so choke flow can be plotted vs measured.
        "choke": None,
        "coeff_ledger_hash": _ledger_hash(),
    }
    try:
        model = _solve(bcs, row, convention)
    except Exception as exc:  # noqa: BLE001 -- classify(), never swallow
        # Exception, NOT BaseException: every solver failure (Choked from the
        # impeller stations, the inducer throat, and the stationary rows;
        # NotConverged; any unforeseen ValueError) is an Exception. BaseException
        # would also swallow KeyboardInterrupt -- un-interruptible across 574 cases.
        record["status"] = classify(exc).value
        record["error"] = f"{type(exc).__name__}: {exc}"
        if isinstance(exc, Choked):
            # margin < 0 always for a genuine choke; its magnitude is how far the model's
            # capacity falls short of the flow the rig actually passed at this point.
            record["choke"] = {
                "station": exc.station,
                "mdot_requested_kg_s": exc.mdot,
                "mdot_choke_kg_s": exc.mdot_choke,
                "margin_frac": (exc.mdot_choke - exc.mdot) / exc.mdot,
            }
    else:
        record["status"] = Status.CONVERGED.value
        record["model"] = model
    return record


def run(archive: Path, out: Path, convention: str = DEFAULT_CONVENTION) -> int:
    """Solve every manifest row; append one JSON record per case to ``out``.

    Dumb serial loop (0.0154-0.0157 s/case measured, no hard-case tail, bit-for-bit
    deterministic -- 06 Sec[2]): no parallelism, no resume machinery needed.
    Append-as-you-go gives crash-resume for free. The coefficient ledger is
    written ONCE, next to ``out``; each record carries only its hash.
    """
    rows = read_map_rows(archive, _decoder())

    from turbodesign.centrifugal.coefficients import FROZEN

    ledger_path = out.with_name(out.name + ".ledger.json")
    ledger_path.write_text(json.dumps(dict(FROZEN), indent=2, sort_keys=True))

    n = 0
    with open(out, "w") as fh:
        for row in rows:
            fh.write(json.dumps(solve_case(row, convention)) + "\n")
            fh.flush()
            n += 1
    return n
