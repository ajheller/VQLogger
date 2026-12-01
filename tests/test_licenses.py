# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_source_notices():
    sources = [*ROOT.joinpath("src").rglob("*.py"), *ROOT.joinpath("tests").rglob("*.py")]
    sources += [ROOT / "pyproject.toml", *ROOT.joinpath(".github").rglob("*.yml")]
    assert sources
    for path in sources:
        text = path.read_text(encoding="utf-8")
        assert "SPDX-License-Identifier: MPL-2.0" in text, path
        assert "This Source Code Form is subject" in text, path
        assert "https://mozilla.org/MPL/2.0/" in text, path


def test_documentation_notices():
    documents = [*ROOT.glob("*.md"), *ROOT.joinpath("docs").rglob("*.md")]
    for path in documents:
        text = path.read_text(encoding="utf-8")
        assert "<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->" in text, path
        assert "LICENSE-DOCS" in text, path
