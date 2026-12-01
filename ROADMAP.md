<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# VQLogger implementation roadmap

Status: Stage 1 foundation implemented; see [verification](docs/STAGE1.md) for
local results and pending platform/hardware checks. Stages 2–8 remain planned.

This roadmap implements [SPEC.md](SPEC.md) in small, usable increments. Each stage
adds regression coverage to protect earlier behavior. Stage completion requires
working software, passing applicable checks, and updated setup/use documentation.
Record unavailable platform or hardware checks as pending, never as passed.

## Milestones

| Stage | Deliverable | Depends on |
| --- | --- | --- |
| 1 | Runnable application skeleton and test infrastructure | None |
| 2 | Usable offline logger with durable storage | 1 |
| 3 | ADIF/CSV export and backup/restore | 2 |
| 4 | Live Hamlib frequency/mode capture | 2 |
| 5 | FT-710 voice-memory playback | 4 |
| 6 | Keyboard CW and message macros | 5 |
| 7 | Optional QRZ uploads with persistent queue | 3, 4 |
| 8 | Cross-platform release candidate | 1–7 |
| Later | Contests, QSO parties, Cabrillo | Stable general logger |

Work in the listed order by default. Read-only logging remains usable while
transmit features and QRZ integration are developed. A hardware verification delay
may leave a feature pending while independent work continues.

## Stage 1 — Foundation and capability investigation

Create the Python package, command-line entry point, minimal Textual screen,
per-user configuration paths, and a documented development environment. Separate
QSO/domain logic, persistence, radio access, exports, online services, and UI.
Choose and record supported dependency versions during implementation.

Set up pytest, Textual headless interaction tests, and CI on Windows, macOS, and
Linux. Include source-license header checks, documentation license checks, and
package build/install checks. Keep tests isolated from real radios, credentials,
and personal log databases by default.

Investigate the installed Hamlib FT-710 capabilities early: frequency/mode reads,
voice playback through the Hamlib connection, CW text/speed, and cancellation.
Record command support and any hardware checks still needed. Do not promise that
a successful mock proves radio support or open a second serial connection.

**Exit gate:** a clean installation launches and exits, configuration round-trips,
headless tests pass, and the supported-platform CI jobs run. Raspberry Pi startup
is checked on an available device or recorded as pending for the release gate.

## Stage 2 — Offline logging

Implement SQLite schema versioning, station settings, QSO validation, UTC times,
frequency/band/mode fields, reports, and optional contact details. Add the entry
form, recent contacts, callsign history, search, and editing. Settle and document
the new-contact/start-time/save keyboard workflow here.

Capture separate station/club and operator callsigns per QSO. Test operator changes
between contacts, preservation of active drafts and older QSOs, explicit corrections,
and separate identity fields in Stage 3 exports and Stage 7 QRZ payloads.

**Regression coverage:** save/reopen/edit persistence, validation without lost
input, report defaults, UTC date boundaries, station identity retained per QSO,
and failed writes that do not report success. Exercise keyboard-only entry and
search through headless UI tests using temporary databases.

**Exit gate:** enter phone and CW contacts without a radio or network, restart,
find and edit them, and verify committed data is intact. This is the first usable
logger milestone.

## Stage 3 — Export and data recovery

Implement shared ADIF field mapping and UTF-8 CSV export for all contacts or a
date range. Define the supported ADIF version and CSV column schema. Provide
consistent SQLite backups, documented restore steps, and an explicit automatic
backup policy before introducing later schema migrations.

**Regression coverage:** independently parse exported ADIF; parse CSV using a
standard reader. Include phone/CW modes, split frequencies, optional fields,
Unicode according to the chosen ADIF format, multiline notes, quoting, and UTC
range boundaries. Verify exports leave source records unchanged. Restore a backup
and compare saved records; keep versioned database fixtures for migration tests.

**Exit gate:** representative records export correctly and a restored database
opens with the same QSOs. All Stage 2 logging tests still pass.

## Stage 4 — Hamlib read integration

Connect asynchronously to local or remote `rigctld`. Add polling, capability
handling, serialized commands, bounded timeouts, reconnects, and visible stale
state. Populate frequency/mode and supported optional fields. Freeze the QSO radio
snapshot once entry starts, with explicit refresh and manual overrides.

**Regression coverage:** a fake TCP service supplies realistic responses, partial
reads, errors, delays, unsupported fields, and dropped connections. Verify tuning
does not silently change a draft and CAT delays do not block typing or local
saves. Also run integration checks against a real Hamlib dummy backend; it does
not replace FT-710 validation.

**Exit gate:** verify live FT-710 frequency/mode against its display, disconnect
and reconnect it, and retain a usable offline logger throughout. Record firmware,
Hamlib version, connection settings, and optional capabilities actually verified.

## Stage 5 — FT-710 voice memories

Add memory labels, mode-aware F1–F5 playback, configurable alternative shortcuts,
and Escape stop. Build a common message-control layer for the next stage. Prevent
stale or unknown mode from enabling playback; reconnect never replays transmit
commands. Give stop requests priority over queued ordinary commands, with bounded
in-flight operations.

**Regression coverage:** correct memory selection, stop dispatch, mode changes,
unsupported operation, stale state, connection loss, and queue cancellation.
Verify playback failure leaves the QSO draft and local logging usable.

**Exit gate:** verify all five memories and stop on the FT-710 in a controlled
operator-supervised test. Record observed stop limitations; do not claim that
software can guarantee immediate cessation after the CAT link is lost.

## Stage 6 — CW text and macros

Add explicitly submitted text, WPM control, and editable F1–F5 CW messages with
station callsign, contacted callsign, and sent-report substitutions. Reuse the
message-control layer for mode routing and cancellation. Validate templates and
missing values before submission.

**Regression coverage:** substitutions, invalid input, WPM validation, mode-aware
shortcut routing, queued-text cancellation, disconnect/reconnect, and unsupported
CW capabilities. Re-run voice-memory checks when shared dispatch changes.

**Exit gate:** FT-710 tests confirm text, speed, macros, and cancellation, including
radio-buffer behavior. Phone and CW logging plus exports continue to pass.

## Stage 7 — QRZ uploads

Add opt-in destination/key configuration, credential storage, and a transactional
upload queue. Save locally before background delivery and resume pending work
after restart. Reuse Stage 3 ADIF mapping. Add per-QSO status, retry controls, and
explicit historical backfill with a selected range and count.

Implement authentication-error pauses, transient-failure backoff, uncertain-result
reconciliation or review, and revision tracking for edits. Do not automatically
replace or delete remote contacts. Disabling the integration stops new submissions.

**Regression coverage:** use a fake HTTP service and controllable clock for
success, offline saves, restart recovery (including interrupted uploads), timeout
after remote acceptance, duplicates, authentication/subscription failure, edits
during upload, and destination changes. Verify atomic QSO/queue writes, key
redaction, and no requests when disabled. Re-run export and migration tests.

**Exit gate:** all offline/network-failure scenarios pass. Validate a live upload
using an operator-selected genuine QSO and configured QRZ account; routine CI
must never create synthetic contacts in a live logbook. Record live validation
as pending when credentials or a suitable QSO are unavailable.

## Stage 8 — Release qualification

Build and install the distributable package on clean Windows, macOS, Linux, and
Raspberry Pi OS environments. Document tested Python/Hamlib/Textual versions,
Pi architecture, terminal requirements, serial setup, and network `rigctld` setup.
Confirm function-key alternatives and credential configuration on each platform.

Run the accumulated suite plus an operator workflow: enter contacts, use radio
messages, edit/search, export, lose and restore CAT/network connections, restart,
recover pending uploads, and restore a backup. Check responsiveness with a
representative larger log, and perform a multi-hour polling/reconnect session.
Record measured behavior rather than inventing performance guarantees.

**Exit gate:** no unresolved data-loss, duplicate-transmission, credential-exposure,
or migration failures; platform and hardware acceptance results are documented.
Any untested feature/platform is clearly identified as such rather than presented
as verified support. Publish installation, upgrade, backup, and troubleshooting
instructions with the release candidate.

## Regression process throughout

1. Define observable acceptance cases before implementing each stage.
2. Add focused tests for new behavior and a reproducer for each meaningful bug.
3. During development, run the relevant tests; at each stage boundary, run the
   accumulated automated suite and platform CI. Re-run affected hardware checks
   when radio commands, cancellation, or shared dispatch behavior changes.
4. Keep deterministic fixtures for QSOs, exports, database versions, CAT replies,
   and QRZ responses. Test public behavior and failure recovery, not internal
   method names or incidental layout details.
5. Record commands, pass/fail results, environment versions, and pending manual
   checks in a stage verification note. Fix regressions before declaring the
   stage complete, update documentation, and create a focused Git checkpoint.

Do not write feature tests for documentation-only edits. Unit and simulated
integration tests run without external services; hardware and live QRZ tests are
explicitly separated. Testing cannot substitute for actual platform qualification.

## Later milestones

After the general logger is stable, add contest/session metadata and structured
exchange storage with migration coverage. Then add one selected contest or state
QSO party end-to-end, including serial persistence, exchange validation,
duplicates, and scoring fixtures. Add Cabrillo using that event's requirements
and validate against an independent reader or submission checker. Expand the
event catalog only after preserving the existing general-logging regression suite.

ADIF import and two-way online synchronization remain separate follow-up decisions.

## License

This document is licensed under
[Creative Commons Attribution-ShareAlike 4.0 International](LICENSE-DOCS)
(`CC-BY-SA-4.0`).
