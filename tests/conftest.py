"""Shared fixtures.

Validation tests hit published rig data and are slow; they are opt-in:
    uv run pytest                    # unit + oracle only
    uv run pytest -m validation      # the rig matrix
"""

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"


@pytest.fixture(scope="session")
def data_dir() -> Path:
    return DATA


def pytest_collection_modifyitems(config, items):
    """Skip validation tests unless -m validation is given."""
    if config.getoption("-m"):
        return
    skip = pytest.mark.skip(reason="validation: run with `-m validation`")
    for item in items:
        if "validation" in item.keywords:
            item.add_marker(skip)
