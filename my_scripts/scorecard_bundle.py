"""P2b scorecard BUNDLER -- inline the hand-authored front end (index.html + style.css + app.js)
and the derived view-model (scorecard-data.json) into ONE self-contained file:

    docs/new-nasa-data/scorecard.html   (tracked; no CDN, no network, opens by double-click)

    uv run python my_scripts/scorecard_bundle.py                       # rebuild data + bundle
    uv run python my_scripts/scorecard_bundle.py --no-regen            # bundle existing JSON only

The split is the whole point: a design tool edits docs/new-nasa-data/scorecard/{index.html,
style.css,app.js}; this script only STITCHES, it never string-builds markup. The dev files fetch
scorecard-data.json (serve the dir); the bundle instead sets window.__SCORECARD_DATA__ so the
SAME app.js runs with zero network. Nothing is smoothed, summed, or re-decided here -- every flag
already lives in the JSON (scorecard_data.py).

Import convention: my_scripts is NOT a package (git-excluded on purpose). sys.path insertion +
flat imports, same pattern as scorecard_data.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_MY_SCRIPTS = str(REPO / "my_scripts")
if _MY_SCRIPTS not in sys.path:
    sys.path.insert(0, _MY_SCRIPTS)

from scorecard_data import ARCHIVE_DEFAULT, generate_data  # noqa: E402

SCORECARD_DIR = REPO / "docs" / "new-nasa-data" / "scorecard"
BUNDLE_DIR = REPO / "docs" / "new-nasa-data"

RESULTS_DEFAULT = REPO / "my_scripts" / "outputs" / "results.jsonl"

# Per-machine bundle config. The STAGE HECC card lives at the scorecard/ root; a COMPONENT card
# (mit_deniz) lives in its own subdir with its own front end + its own solved *_baseline.json as
# the results source (docs/plans/M5-validation-campaign.md Part 1). Same bundler, same inlining
# contract -- only the front-end dir, the results source and the output file differ.
MACHINES = {
    "hecc_vaned": {
        "frontend": SCORECARD_DIR,
        "results": RESULTS_DEFAULT,
        "out": BUNDLE_DIR / "scorecard.html",
    },
    "mit_deniz": {
        "frontend": SCORECARD_DIR / "mit_deniz",
        "results": REPO / "my_scripts" / "outputs" / "mit_deniz_baseline.json",
        "out": BUNDLE_DIR / "scorecard-mit_deniz.html",
    },
    # Thin single-measurand STAGE cards (kind:"xy"); driver: my_scripts/stage_scorecard.py.
    "eckardt_O": {
        "frontend": SCORECARD_DIR / "eckardt_O",
        "results": REPO / "my_scripts" / "outputs" / "eckardt_O_baseline.json",
        "out": BUNDLE_DIR / "scorecard-eckardt_O.html",
    },
    "cc3": {
        "frontend": SCORECARD_DIR / "cc3",
        "results": REPO / "my_scripts" / "outputs" / "cc3_baseline.json",
        "out": BUNDLE_DIR / "scorecard-cc3.html",
    },
}

# What the dev index.html uses to pull in the external CSS/JS. The bundle replaces these EXACT
# lines with inlined content; if index.html stops emitting them, this raises rather than silently
# shipping a broken (network-dependent) bundle.
LINK_TAG = '<link rel="stylesheet" href="style.css">'
SCRIPT_TAG = '<script src="app.js"></script>'


def _js_safe_json(obj) -> str:
    """JSON as a string safe to embed inside a <script> element: neutralise '<' so no '</script>'
    or '<!--' can terminate the tag early. '\\u003c' is valid JSON and valid JS."""
    return json.dumps(obj).replace("<", "\\u003c")


def bundle(regen: bool, machine: str, results_path: Path, out_path: Path) -> Path:
    frontend = MACHINES[machine]["frontend"]
    index_html = frontend / "index.html"
    style_css = frontend / "style.css"
    app_js_path = frontend / "app.js"
    data_json = frontend / "scorecard-data.json"

    if regen:
        generate_data(results_path, data_json, None, ARCHIVE_DEFAULT, machine)

    for path in (index_html, style_css, app_js_path, data_json):
        if not path.exists():
            raise FileNotFoundError(
                f"{path} is missing -- build the front end first "
                "(scorecard_data.py for the JSON, then author the dir), then bundle."
            )

    html = index_html.read_text(encoding="utf-8")
    css = style_css.read_text(encoding="utf-8")
    app_js = app_js_path.read_text(encoding="utf-8")
    data = json.loads(data_json.read_text(encoding="utf-8"))

    if LINK_TAG not in html:
        raise ValueError(f"index.html no longer contains {LINK_TAG!r} -- cannot inline the CSS")
    if SCRIPT_TAG not in html:
        raise ValueError(f"index.html no longer contains {SCRIPT_TAG!r} -- cannot inline the JS")

    html = html.replace(LINK_TAG, f"<style>\n{css}\n</style>")
    inlined = (
        f"<script>window.__SCORECARD_DATA__ = {_js_safe_json(data)};</script>\n"
        f"<script>\n{app_js}\n</script>"
    )
    html = html.replace(SCRIPT_TAG, inlined)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--machine",
        default="hecc_vaned",
        choices=sorted(MACHINES),
        help="which scorecard to bundle (default hecc_vaned STAGE card; mit_deniz COMPONENT card)",
    )
    parser.add_argument(
        "--results",
        type=Path,
        default=None,
        help="results source (default = the machine's configured results/baseline path)",
    )
    parser.add_argument(
        "-o", "--out", type=Path, default=None, help="output self-contained HTML path"
    )
    parser.add_argument(
        "--no-regen",
        dest="regen",
        action="store_false",
        help="do NOT rebuild scorecard-data.json; bundle whatever is already on disk",
    )
    args = parser.parse_args(argv)

    cfg = MACHINES[args.machine]
    results = args.results or cfg["results"]
    out_path = args.out or cfg["out"]
    out = bundle(args.regen, args.machine, results, out_path)
    kb = out.stat().st_size / 1024
    print(f"wrote {out} ({kb:.0f} KB, self-contained)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
