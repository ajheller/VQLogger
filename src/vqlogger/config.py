# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Validated local configuration; no radio or network side effects."""
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import tempfile

from platformdirs import user_config_path, user_data_path


class ConfigError(ValueError):
    """Configuration cannot be safely loaded or saved."""


def config_path() -> Path:
    return user_config_path("VQLogger", appauthor=False) / "config.json"


def data_path() -> Path:
    return user_data_path("VQLogger", appauthor=False)


@dataclass(frozen=True)
class Settings:
    station_callsign: str = ""
    rig_host: str = "127.0.0.1"
    rig_port: int = 4532
    schema_version: int = 1
    operator_callsign: str = ""

    def __post_init__(self) -> None:
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ConfigError("Unsupported configuration version")
        if not isinstance(self.station_callsign, str):
            raise ConfigError("Station callsign must be text")
        if not isinstance(self.operator_callsign, str):
            raise ConfigError("Operator callsign must be text")
        if not isinstance(self.rig_host, str) or not self.rig_host.strip():
            raise ConfigError("Hamlib host must not be empty")
        if type(self.rig_port) is not int or not 1 <= self.rig_port <= 65535:
            raise ConfigError("Hamlib port must be between 1 and 65535")
        object.__setattr__(self, "station_callsign", self.station_callsign.strip().upper())
        object.__setattr__(self, "operator_callsign", self.operator_callsign.strip().upper())
        object.__setattr__(self, "rig_host", self.rig_host.strip())


def load_settings(path: Path) -> Settings:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ConfigError("Configuration must be a JSON object")
        return Settings(**raw)
    except FileNotFoundError:
        return Settings()
    except (OSError, UnicodeError, ValueError, TypeError) as exc:
        raise ConfigError(f"Cannot load configuration at {path}: {exc}") from exc


def save_settings(path: Path, settings: Settings) -> None:
    """Replace atomically so an interrupted write preserves the previous file."""
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(asdict(settings), stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except OSError as exc:
        raise ConfigError(f"Cannot save configuration at {path}: {exc}") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
