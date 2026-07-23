"""C4 companion — ONE slide per diffuser study, all drawn through ``c4_style`` so the visual
language is identical across the whole wave.

    uv run python my_scripts/c4_study_slides.py

Each study gets the SAME idiom: test (measured, markers) / base (incumbent D0) / experiment
(the study candidate, red). Nothing is typed — every array is read from a tracked JSON that a
driver produced from a solve:

    my_scripts/outputs/w3d_bakeoff.json       D-GAL throat-blockage bake-off (hecc_w3d_bakeoff.py)
    my_scripts/outputs/w3c_bakeoff.json       D1 Galvas-Cp recovery bake-off (w3c_cp_bakeoff_json.py)
    my_scripts/outputs/w3c_reachability.json  loss-term reachability diagnostic (hecc_reachability.py)

A study whose JSON is absent is SKIPPED with a printed note, never faked. Figures land in
docs/paper/v3/tex/figures/ (the C4 preamble's graphicspath).
"""

from __future__ import annotations

import json
from pathlib import Path

import c4_style as st

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "my_scripts" / "outputs"
FIGDIR = REPO / "docs" / "paper" / "v3" / "tex" / "figures"


def _load(name: str):
    p = OUT / name
    if not p.exists():
        print(f"(skip) {name} not found — run its driver first")
        return None
    return json.loads(p.read_text())


def slide_dgal_tpr70(data) -> None:
    """Study D-GAL, in the plane it MOVES: the full TPR70 map, test/base/experiment."""

    def series(nc):
        recs = sorted(data["speeds"][nc]["rows"], key=lambda r: r["mdot"])
        x = [r["mdot"] for r in recs]
        return (
            x,
            [r["meas_tpr70"] for r in recs],
            [r["d0_tpr70"] for r in recs],
            [r["dgal_tpr70"] for r in recs],
        )

    path = st.map_slide(
        FIGDIR / "c4_slide_dgal_tpr70.png",
        title=(
            "D-GAL — Galvas throat blockage: stage $TPR_{70}$ map\n"
            "test (o), base D0 (--), experiment D-GAL (:). One colour per Nc. No coefficient tuned."
        ),
        xlabel="corrected mass flow, kg/s",
        ylabel=r"stage $TPR_{70}$",
        speeds=list(data["speeds"].keys()),
        series=series,
        study_label="experiment (D-GAL)",
    )
    print(f"wrote {path.relative_to(REPO)}")


def _cp_slide(rows, fname, title, study_key, study_label):
    rows = sorted(rows, key=lambda r: r["phi"])
    st.study_slide(
        FIGDIR / fname,
        title=title,
        xlabel=r"flow coefficient $\phi$ (70% Nc sweep, surge $\to$ choke)",
        ylabel=r"diffuser $C_p=(P_{TE}-P_3)/(P_{03}-P_3)$",
        x=[r["phi"] for r in rows],
        meas=[r["cp_meas"] for r in rows],
        base=[r["cp_d0"] for r in rows],
        study=[r.get(study_key) for r in rows],
        study_label=study_label,
    )
    print(f"wrote {(FIGDIR / fname).relative_to(REPO)}")


def slide_dgal_cp(data) -> None:
    """Study D-GAL, in the Cp plane it was ALSO scored — shows it collapses onto the base."""
    _cp_slide(
        data["component_cp_70"],
        "c4_slide_dgal_cp.png",
        "D-GAL — diffuser $C_p$, 70% Nc: test / base D0 / experiment D-GAL",
        "cp_dgal",
        "experiment (D-GAL)",
    )


def slide_galvas_cp(data) -> None:
    """Study D1 — Galvas 1973 recovery law, the plane it was SCORED in (component Cp)."""
    _cp_slide(
        data["speeds"]["70"]["rows"],
        "c4_slide_galvas_cp.png",
        "D1 — Galvas 1973 recovery law: diffuser $C_p$, 70% Nc\ntest / base D0 / experiment D1",
        "cp_d1",
        "experiment (D1 Galvas $C_p$)",
    )


def slide_reachability(data) -> None:
    """Three reachability slides — one per internal loss term inflated on its own.

    Each shows: can inflating THIS term alone reproduce the measured collapse? All three fail,
    each for its own reason (incidence: hits a hard ceiling; friction: scales not tilts;
    blockage: single value cannot span the sweep).
    """
    rows = data["rows"]
    _cp_slide(
        rows,
        "c4_slide_reachability.png",
        (
            "Incidence inflation — at its ceiling: diffuser $C_p$, 70% Nc\n"
            r"test / base D0 / experiment ($f_{inc}=1.0$, the fraction-of-KE ceiling)"
        ),
        "cp_finc_ceiling",
        r"experiment ($f_{inc}{=}1.0$)",
    )
    if all("cp_cf_study" in r for r in rows):
        _cp_slide(
            rows,
            "c4_slide_friction.png",
            (
                "Friction inflation — one $C_f$ that closes the choke row: diffuser $C_p$, 70% Nc\n"
                "test / base D0 / experiment (it scales, does not tilt)"
            ),
            "cp_cf_study",
            r"experiment (inflated $C_f$)",
        )
    if all("cp_kbl_study" in r for r in rows):
        _cp_slide(
            rows,
            "c4_slide_blockage.png",
            (
                "Blockage inflation — one $k_{bl}$ that closes the choke row: diffuser $C_p$, 70% Nc\n"
                "test / base D0 / experiment (single value cannot span the sweep)"
            ),
            "cp_kbl_study",
            r"experiment (inflated $k_{bl}$)",
        )


def main() -> None:
    FIGDIR.mkdir(parents=True, exist_ok=True)
    w3d = _load("w3d_bakeoff.json")
    if w3d:
        slide_dgal_tpr70(w3d)
        slide_dgal_cp(w3d)
    w3c = _load("w3c_bakeoff.json")
    if w3c:
        slide_galvas_cp(w3c)
    reach = _load("w3c_reachability.json")
    if reach:
        slide_reachability(reach)


if __name__ == "__main__":
    main()
