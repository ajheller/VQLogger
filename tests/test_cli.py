# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import subprocess
import sys


def test_version():
    result = subprocess.run([sys.executable, "-m", "vqlogger", "--version"],
                            capture_output=True, text=True)
    assert result.returncode == 0
    assert "VQLogger 0.1.0a1" in result.stdout


def test_bad_config_exits_with_readable_error(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{")
    result = subprocess.run([sys.executable, "-m", "vqlogger", "--config", str(path)],
                            capture_output=True, text=True)
    assert result.returncode == 2
    assert "Cannot load configuration" in result.stderr
    assert "Traceback" not in result.stderr
