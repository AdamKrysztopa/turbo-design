"""Decode NASA HECC archive filenames into physical configuration.

The archive's own names are not self-explaining and MUST NOT be shown raw or
parsed inline: three different "12 mil" conventions exist (vaned mean 10.552 mil,
BMI 10.821 mil, tduct ~12.0 mil -- 13.8% apart). Every convention lives in
data/hecc/archive_decoder.json and nowhere else.
See docs/new-nasa-data/inputs/08-design-space.md Sec 6.

Table entries carry "_comment"/"_source" fields (JSON has no comments) holding
the Read-Me citations; the loader strips them before building ConfigSpec.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ConfigSpec:
    key: str
    label: str
    diffuser: str
    inlet: str
    clearance_convention: str
    b3_in: float


class Decoder:
    def __init__(self, configs: dict):
        self._configs = configs

    def config_of(self, source_file: str) -> ConfigSpec:
        name = Path(source_file).name
        if name not in self._configs:
            raise KeyError(
                f"{name!r} is not in the decoder table. Add it to "
                f"data/hecc/archive_decoder.json with its Read-Me citation. "
                f"Never guess a convention."
            )
        fields = {k: v for k, v in self._configs[name].items() if not k.startswith("_")}
        return ConfigSpec(**fields)

    def source_files(self) -> list:
        return sorted(self._configs)


def load_decoder(path: Path) -> Decoder:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    return Decoder(raw["configs"])
