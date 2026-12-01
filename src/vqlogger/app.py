# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Stage 1 terminal shell and station configuration."""
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Button, Footer, Header, Input, Label, Static

from .config import ConfigError, Settings, save_settings


class VQLoggerApp(App[None]):
    TITLE = "VQLogger"
    SUB_TITLE = "Phone and CW logger"
    BINDINGS = [("ctrl+q", "quit", "Quit"), ("ctrl+s", "save_settings", "Save settings")]
    CSS = """
    VerticalScroll { padding: 1 2; }
    Input { margin-bottom: 1; }
    #status { margin: 1 0; }
    """

    def __init__(self, settings: Settings, path: Path):
        super().__init__()
        self.settings = settings
        self.settings_path = path

    def compose(self) -> ComposeResult:
        yield Header()
        with VerticalScroll():
            yield Static("Stage 1: station setup. QSO logging arrives in Stage 2.")
            yield Static("Radio: offline • QRZ: disabled", id="connection")
            yield Label("Station callsign")
            yield Input(value=self.settings.station_callsign, id="callsign")
            yield Label("Operator callsign (person operating; optional)")
            yield Input(value=self.settings.operator_callsign, id="operator")
            yield Label("Hamlib host (for future CAT connection)")
            yield Input(value=self.settings.rig_host, id="host")
            yield Label("Hamlib port")
            yield Input(value=str(self.settings.rig_port), id="port")
            yield Button("Save settings", id="save", variant="primary")
            yield Static("Settings have not been changed.", id="status", markup=False)
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#callsign", Input).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "save":
            self.action_save_settings()

    def action_save_settings(self) -> None:
        status = self.query_one("#status", Static)
        try:
            port = int(self.query_one("#port", Input).value)
            settings = Settings(
                station_callsign=self.query_one("#callsign", Input).value,
                operator_callsign=self.query_one("#operator", Input).value,
                rig_host=self.query_one("#host", Input).value,
                rig_port=port,
            )
            save_settings(self.settings_path, settings)
        except (ConfigError, ValueError) as exc:
            status.update(f"Settings not saved: {exc}")
            return
        self.settings = settings
        self.query_one("#callsign", Input).value = settings.station_callsign
        self.query_one("#operator", Input).value = settings.operator_callsign
        status.update("Settings saved. Radio remains offline.")
