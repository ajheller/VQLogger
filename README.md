<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# VQLogger

VQLogger is a planned keyboard-driven amateur radio logger for phone and CW,
written in Python with a Textual terminal interface and Hamlib CAT control.

Target platforms are Windows, macOS, Linux, and Raspberry Pi OS.

## Project status

Initial planning and specification. The application has not been implemented yet;
there are no installation or run commands at this stage.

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

