# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Console and python -m entry points."""
import argparse
from pathlib import Path

from . import __version__
from .app import VQLoggerApp
from .config import ConfigError, config_path, load_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="VQLogger terminal logger")
    parser.add_argument("--version", action="version", version=f"VQLogger {__version__}")
    parser.add_argument("--config", type=Path, default=None, help="Override configuration file")
    args = parser.parse_args()
    path = args.config if args.config is not None else config_path()
    try:
        settings = load_settings(path)
    except ConfigError as exc:
        parser.error(str(exc))
    VQLoggerApp(settings, path).run()


if __name__ == "__main__":
    main()
