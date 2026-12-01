# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import pytest
from textual.widgets import Input, Static

from vqlogger.app import VQLoggerApp
from vqlogger.config import Settings, load_settings


@pytest.mark.parametrize("size", [(80, 24), (120, 40)])
async def test_keyboard_setup_save_and_exit(tmp_path, size):
    path = tmp_path / "config.json"
    app = VQLoggerApp(Settings(), path)
    async with app.run_test(size=size) as pilot:
        await pilot.press("n", "0", "c", "a", "l", "l", "tab", "w", "1", "a", "w", "ctrl+s")
        assert load_settings(path).station_callsign == "N0CALL"
        assert load_settings(path).operator_callsign == "W1AW"
        assert app.query_one("#operator", Input).value == "W1AW"
        assert app.query_one("#callsign", Input).value == "N0CALL"
        await pilot.press("ctrl+q")
    assert app.return_code == 0
    reopened = VQLoggerApp(load_settings(path), path)
    async with reopened.run_test(size=size):
        assert reopened.query_one("#operator", Input).value == "W1AW"


async def test_validation_preserves_input_and_disk(tmp_path):
    path = tmp_path / "config.json"
    app = VQLoggerApp(Settings(), path)
    async with app.run_test() as pilot:
        app.query_one("#callsign", Input).value = "W1AW"
        app.query_one("#port", Input).value = "70000"
        await pilot.press("ctrl+s")
        assert not path.exists()
        assert app.query_one("#callsign", Input).value == "W1AW"
        assert "not saved" in str(app.query_one("#status", Static).render())
