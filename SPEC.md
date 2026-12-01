<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# VQLogger specification

Status: Stage 1 foundation implemented; logging and integrations remain planned.

## Licenses

Source code, tests, and code examples use the Mozilla Public License 2.0
(`MPL-2.0`); see [LICENSE](LICENSE). Every project source file must include the
SPDX identifier and the MPL Exhibit A notice, using the file's comment syntax.
For Python, use this header (after a shebang or encoding declaration, if present):

```python
# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
```

The header example above is licensed under MPL-2.0. Package metadata must identify
the software license as `MPL-2.0`. Preserve third-party notices and licenses.

Documentation, including this specification, README, and user/developer guides,
uses Creative Commons Attribution-ShareAlike 4.0 International
(`CC-BY-SA-4.0`); see [LICENSE-DOCS](LICENSE-DOCS) and the
[license summary](https://creativecommons.org/licenses/by-sa/4.0/).
Each Markdown documentation file must carry
`<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->` and a visible license notice or
link. Code examples embedded in documentation are MPL-2.0 and must be explicitly
marked to distinguish them from the surrounding prose. License texts themselves
are reproduced unchanged under their respective terms.

## Purpose

Build a simple, keyboard-driven logger for amateur radio phone and CW operation.
Prioritize fast contact entry, reliable local storage, and integrated radio
messages. Start with general logging while allowing future contest and QSO-party
workflows.

## Confirmed scope

- Python implementation with a Textual terminal interface.
- Windows, macOS, Linux, and Raspberry Pi OS support.
- Hamlib for CAT control.
- Automatic collection of frequency, mode, and other supported logging data.
- Keyboard CW and programmable CW messages.
- Yaesu FT-710 internal voice-message playback and stop controls.
- ADIF and CSV export in the first version.
- Optional automatic QRZ Logbook uploads, with durable offline queuing.
- Contest exchanges, state QSO parties, and Cabrillo export in later versions.

The following sections describe proposed implementation defaults. Hardware
behavior and platform packaging must be verified during implementation.

## General logging

Each QSO has a stable identifier and stores:

| Field | Behavior |
| --- | --- |
| Callsign | Required; normalize case and surrounding whitespace. |
| Start and end time | UTC from the computer; editable for corrections and back-entry. |
| Frequency | Store integer Hz; populate from CAT when available. |
| Band | Derived from frequency using an explicit amateur-band mapping. |
| Mode and submode | Preserve enough detail for correct ADIF export, including USB/LSB and CW variants. |
| Sent and received reports | Editable defaults of 59 for phone and 599 for CW. |
| Name and QTH | Optional manually entered text. |
| Notes | Optional free text. |
| Station identity | On-air station/club callsign and optional station grid, retained with the contact. |
| Operator callsign | Separate callsign of the person operating, retained with each contact. |
| TX frequency and split | Capture when supported and applicable. |
| Configured TX power | Optional, with units; do not confuse configured power with measured RF output. |

Allow creation, browsing, searching, and editing of contacts. Show previous
contacts matching the entered callsign. Commit a saved QSO immediately to SQLite
and preserve the current draft across temporary radio disconnections.

Capture a radio snapshot when a new contact is started and retain it with the
draft. Refreshing that snapshot must be explicit once contact entry is underway,
so tuning away does not silently change the logged contact. Allow manual overrides.
The exact start/save keyboard workflow will be refined during interface work.

For club activations, station and operator callsigns are distinct settings. Capture
both in each new QSO draft; an operator change applies to subsequent contacts and
must not rewrite existing contacts or an active draft. Allow explicit correction
of a QSO's operator. A blank operator means unspecified, not the club callsign.
Export the station and operator separately in ADIF (`STATION_CALLSIGN`, `OPERATOR`)
and CSV (`station_callsign`, `operator_callsign`); omit an unspecified ADIF operator.
Preserve the distinction in QRZ payloads, keeping the destination tied to the
station logbook when operators change.

## Terminal interface

- Show connection state, current frequency, mode, and CW speed in a status area.
- Provide a contact-entry form and a recent-contact list.
- Use Tab and Shift+Tab for field navigation.
- Provide an explicit save action; Enter in the final field may save a valid QSO.
- Show validation errors without clearing entered data.
- Provide keyboard-accessible configuration, search, edit, and export actions.
- Keep typing and database operations responsive during CAT delays or failures.
- Avoid reliance on platform-specific terminal keys without configurable alternatives.

## CAT integration

Use Hamlib's `rigctld` as the radio service. Support configurable host and port
for local or remote services. Document platform-specific Hamlib installation and
serial-port setup when runnable software exists. Automatic daemon startup is
not required for the first version.

Hamlib is the sole owner of the configured radio connection; the application
must not open a competing direct serial connection for special commands.

- Poll frequency and mode asynchronously at a configurable interval.
- Read active VFO, split/TX frequency, and configured power where supported.
- Distinguish unsupported data from unavailable or stale data.
- Display a disconnected/stale indicator and reconnect automatically.
- Continue to permit manual logging without CAT.
- Use bounded timeouts and serialize radio commands appropriately.
- Identify supported capabilities rather than assuming all Hamlib rigs provide
  the FT-710 feature set.

If a radio-specific operation needs CAT passthrough, verify that the installed
Hamlib supports it through the same connection. Otherwise report the feature as
unavailable rather than silently bypassing Hamlib.

## CW operation

- Send explicitly submitted keyboard text through a supported Hamlib CW path.
- Provide editable message templates and configurable sending speed in WPM.
- Initially support substitutions for station callsign, contacted callsign,
  and sent signal report.
- Validate required substitutions before sending.
- In CW mode, F1–F5 send the corresponding CW messages.
- Escape cancels pending application messages and requests that the radio stop
  sending; radio-buffer cancellation must be verified on the FT-710.
- Do not replay queued transmit commands after a reconnect.
- Show unsupported CW capabilities clearly.

Keyboard CW means submitting text for transmission, not implementing precise
Morse timing in the Textual event loop. Verify the Hamlib backend's text sending,
speed control, and cancellation behavior on actual hardware.

## FT-710 voice memories

Use the radio's existing internal message recordings; computer audio recording
and playback are outside the initial scope.

- In supported phone modes, F1–F5 trigger internal message memories 1–5.
- Escape requests playback stop.
- Allow descriptive labels for memories in the interface.
- Show the active shortcut mapping for the current mode.
- Disable transmission shortcuts when mode or connection state is unknown.
- Never trigger playback merely by focusing a field, changing mode, or reconnecting.

The FT-710 CAT reference documents `PB01;` through `PB05;` for starting message
memories and `PB00;` for stopping playback/recording. These are radio commands,
not a guarantee that every Hamlib release exposes playback through a generic API.
Verify the installed Hamlib route and actual on-air playback/stop behavior.

## Storage and export

Use SQLite with schema versioning and migrations. Keep user data and configuration
in appropriate per-user application directories, outside the source checkout.
Provide a documented backup/restore approach; automatic backup policy will be
defined during implementation.

### ADIF

- Export interoperable QSO records with correct UTC, frequency units, mode,
  submode, and report fields.
- Export optional supported fields when present.
- Handle Unicode and ADIF field lengths according to the selected ADIF version.
- Validate exports with representative records and an independent reader.

### CSV

- Export UTF-8 CSV with a stable, documented header.
- Use explicit units in frequency and power column names.
- Use unambiguous UTC timestamps.
- Correctly quote commas, quotes, and multiline notes.

Allow export of the full log or a selected date range. Export must not modify
stored contacts. ADIF import is a candidate follow-up, not a confirmed first-version
requirement. Cabrillo export is deferred until contest support exists.

## QRZ Logbook uploads

Provide an opt-in, one-way upload integration for newly saved QSOs. Save locally
first; internet access and QRZ availability must never be required to log a contact.
When enabled, persist the QSO and its pending upload in the same SQLite transaction.
A background worker uploads pending records when QRZ is reachable and resumes
after application restarts. Earlier contacts are uploaded only through an explicit
backfill action with a selected range and record count.

### Configuration and API

- Configure the API key for the intended QRZ logbook and verify the station identity
  matches that destination before uploading.
- QRZ currently requires an XML-level or higher subscription for API access; show
  actionable setup, invalid-key, and subscription errors.
- Use HTTPS POST to `https://logbook.qrz.com/api` with the Logbook API key,
  `ACTION=INSERT`, and the QSO encoded as ADIF. Reuse the ADIF export mapping.
- Store credentials through an OS credential store where available; provide a
  documented environment-variable option for headless systems. Never include
  keys in logs, exports, the QSO database, or version control.
- Provide enable/disable, connection validation, and retry-pending actions.

### Delivery and failure behavior

- Track pending, uploading, uploaded, failed, and needs-review states per QSO and
  destination, with attempt time, uploaded revision, remote ID when returned,
  and a redacted error description.
- Retry transient network/server failures with bounded timeouts and capped
  exponential backoff. Pause automatic retries for authentication/subscription
  errors; retain queued records until configuration is fixed.
- Do not mark a QSO uploaded until QRZ acknowledges it. A timeout after submission
  has an uncertain outcome: reconcile against the destination before resending,
  or mark it for review if equivalence cannot be established.
- Handle duplicate responses without blindly treating them as successful matches.
  Never enable automatic `REPLACE`: QRZ warns that replacement can affect confirmed
  contacts. The initial integration does not overwrite or delete remote records.
- If a pending QSO is edited, upload its latest revision. If edited during or after
  an upload, preserve the uploaded revision and flag the difference for review.
- Disabling uploads stops new submissions and retains pending work for later.
- Show a queue count and per-QSO status without interrupting contact entry.

Two-way synchronization, confirmation downloads, and automatic remote updates
are outside the initial scope. The local database remains the primary log.

## Future contest and QSO-party support

Keep contest/session definitions and exchange data separate from the core QSO
record. Preserve structured sent and received exchanges rather than placing them
only in notes. Future additions should support:

- Contest-specific required fields and validation.
- Serial-number allocation and persistence.
- State, province, county, and other exchange components.
- Contest-specific duplicate checks, scoring, and multipliers.
- Station/session metadata and Cabrillo export.

General logging must remain usable without selecting a contest. Implement schema
migrations as these features arrive; the first version does not need a contest engine.

## Verification and acceptance criteria

- Launch and complete a manual QSO on each target operating-system family.
- Verify Raspberry Pi operation on a documented Raspberry Pi OS/architecture.
- Use a simulated radio service for repeatable CAT success, timeout, unsupported
  operation, and disconnect scenarios.
- Confirm live FT-710 frequency and mode capture and relevant optional fields.
- Confirm CW text, speed changes, macros, and stop behavior on actual hardware.
- Confirm all five FT-710 voice-memory shortcuts and stop behavior on hardware.
- Verify that disconnect/reconnect never causes delayed messages to transmit.
- Save, restart, search, and edit contacts without losing committed records.
- Verify ADIF and CSV exports with phone, CW, split, Unicode, and multiline-note cases.
- Confirm CAT failures do not freeze the interface or prevent manual logging.
- Verify QRZ upload success, offline queue persistence across restarts, reconnect
  recovery, invalid credentials, subscription errors, and transient failures.
- Verify uncertain submissions and duplicates do not cause blind overwrites,
  and edits during/after upload remain visibly distinguishable from uploaded data.
- Verify disabling uploads prevents new requests and credentials are redacted.

Hardware-dependent features must not be described as verified based only on mocks.
Exact supported Python, Hamlib, Textual, and OS versions will be recorded once the
implementation and platform checks establish them.

## References

- [Hamlib project](https://github.com/Hamlib/Hamlib)
- [Hamlib FT-710 backend](https://github.com/Hamlib/Hamlib/blob/master/rigs/yaesu/ft710.c)
- [Yaesu FT-710 CAT reference](https://www.yaesu.com/Files/4CB893D7-1018-01AF-FA97E9E9AD48B50C/FT-710_CAT_OM_ENG_2306-C.pdf)
- [Textual documentation](https://textual.textualize.io/)
- [QRZ Logbook API developer guide](https://www.qrz.com/docs/logbook/QRZLogbookAPI.html)
- [QRZ Logbook API access requirements](https://www.qrz.com/docs/logbook30/api)

