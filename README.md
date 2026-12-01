<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# VQLogger

VQLogger is a planned keyboard-driven amateur radio logger for phone and CW,
written in Python with a Textual terminal interface and Hamlib CAT control.

Target platforms are Windows, macOS, Linux, and Raspberry Pi OS.

## Project status

Stage 1 provides a runnable terminal shell and saved station/Hamlib connection
settings. QSO logging, CAT connections, transmit controls, and QRZ uploads are
planned for later stages. See [Stage 1 verification](docs/STAGE1.md).

Station settings distinguish the on-air station/club callsign from the individual
operator callsign. Leave the optional operator field blank if unspecified.

## Development setup

Use Python 3.11–3.14. Create a virtual environment with `python -m venv .venv`
and activate it (`source .venv/bin/activate` on macOS/Linux, or
`.venv\Scripts\Activate.ps1` in Windows PowerShell).

Install with `python -m pip install -e ".[dev]"`, then run `vqlogger` or
`python -m vqlogger`. Use Ctrl+S to save settings and Ctrl+Q to quit.
Stage 1 does not require Hamlib, a radio, or a QRZ account.

Configuration is saved only on request, in the platform's per-user configuration
directory (`VQLogger/config.json`). Use `vqlogger --config PATH` to select a
different file. Invalid configuration is reported without overwriting it.
The planned database will use a separate per-user data directory.

Run regression checks with `python -m pytest -q` and build distributions with
`python -m build`. Tests use temporary configuration files and no live services.
CI is configured for Windows, macOS, and Linux; Raspberry Pi requires a separate
device check. See [architecture](docs/ARCHITECTURE.md) for module boundaries.

## First-version scope

- General QSO logging with editable records and local SQLite storage.
- Automatic frequency, mode, and supported logging data through Hamlib.
- Keyboard CW, configurable CW messages, and sending-speed control.
- Playback of the Yaesu FT-710's five internal voice-message memories.
- Mode-aware F1–F5 message shortcuts and Escape to stop sending.
- ADIF and CSV export.
- Optional automatic QRZ Logbook uploads when online, with persistent offline queuing.
- Manual logging when the radio is unavailable.

The design will allow later support for contest exchanges, serial numbers,
state QSO parties, and Cabrillo export.

## Planned architecture

The Textual application will communicate with Hamlib's `rigctld`, running locally
or on a networked computer. Hamlib owns the radio connection. SQLite storage and
radio communication will be separate from the interface so slow CAT operations
do not block typing or saving contacts.

The FT-710 is the initial radio integration target. Basic support for other rigs
will depend on their Hamlib capabilities; voice and CW features must be checked
per radio and Hamlib version.

See [SPEC.md](SPEC.md) for requirements, implementation decisions, and acceptance
criteria.

See [ROADMAP.md](ROADMAP.md) for staged implementation milestones, regression
testing, and release acceptance gates.

QRZ uploads require a Logbook API key and a qualifying QRZ subscription
(currently XML or higher). Local logging works without a QRZ account or internet
connection. See [QRZ's API requirements](https://www.qrz.com/docs/logbook30/api).

## Licenses

- Source code, tests, and code examples are licensed under the
  [Mozilla Public License 2.0](LICENSE) (`MPL-2.0`).
- Documentation, including this README, the specification, and user/developer
  guides, is licensed under
  [Creative Commons Attribution-ShareAlike 4.0 International](LICENSE-DOCS)
  (`CC-BY-SA-4.0`). Code examples embedded in documentation remain under MPL-2.0
  and must be explicitly marked.

See the [licensing requirements in SPEC.md](SPEC.md#licenses) for source-file
notices and documentation marking. Third-party materials retain their own licenses.

