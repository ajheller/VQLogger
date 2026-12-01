# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

from unittest.mock import patch

import pytest

from vqlogger.config import ConfigError, Settings, load_settings, save_settings


def test_missing_config_has_no_write_side_effect(tmp_path):
    path = tmp_path / "new" / "config.json"
    assert load_settings(path) == Settings()
    assert not path.parent.exists()


def test_round_trip(tmp_path):
    path = tmp_path / "nested" / "config.json"
    settings = Settings(" n0call/p ", "localhost", 5000, operator_callsign=" w1aw ")
    save_settings(path, settings)
    assert load_settings(path) == settings
    assert load_settings(path).station_callsign == "N0CALL/P"
    assert load_settings(path).operator_callsign == "W1AW"


def test_existing_config_without_operator_still_loads(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"station_callsign": "W1AW", "schema_version": 1}')
    settings = load_settings(path)
    assert settings.station_callsign == "W1AW"
    assert settings.operator_callsign == ""


@pytest.mark.parametrize("raw", ["{", "[]", '{"rig_port": true}',
    '{"rig_port": 0}', '{"rig_port": 65536}', '{"rig_host": " "}',
    '{"schema_version": 2}', '{"unexpected": 1}', '{"operator_callsign": null}'])
def test_invalid_config_is_preserved(tmp_path, raw):
    path = tmp_path / "config.json"
    path.write_text(raw)
    with pytest.raises(ConfigError):
        load_settings(path)
    assert path.read_text() == raw


def test_failed_replace_preserves_previous_settings(tmp_path):
    path = tmp_path / "config.json"
    save_settings(path, Settings("W1AW"))
    with patch("vqlogger.config.os.replace", side_effect=OSError("disk failure")):
        with pytest.raises(ConfigError):
            save_settings(path, Settings("N0CALL"))
    assert load_settings(path).station_callsign == "W1AW"
    assert list(tmp_path.iterdir()) == [path]
