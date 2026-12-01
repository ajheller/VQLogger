<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Stage 1 verification and capability notes

The foundation is implemented. Hosted CI, non-macOS platform checks, and physical
radio verification are pending; the full platform acceptance gate is not closed.

## Local environment

- macOS on Apple Silicon; Python 3.12.16.
- Textual 1.0.0, platformdirs 4.14.9.
- pytest 9.2.0, pytest-asyncio 1.5.0, build 1.6.1, hatchling 1.33.0.
- Hamlib 4.7.2, FT-710 backend 20241118.7, model ID 1049.

## Reproducible checks

Local results: 18 tests passed; source distribution and wheel built successfully
from the source distribution using `python -m build --no-isolation`; the wheel
installed into a clean temporary environment and passed version reporting and
headless startup/quit from outside the repository.

- `python -m pytest -q`: configuration round-trip, invalid-file preservation,
  atomic-write failure, keyboard setup/save/quit, CLI error handling, and licenses.
- `python -m build`: source distribution and wheel packaging.
- Install the wheel into a fresh virtual environment and run `vqlogger --version`
  and a headless application startup/quit from outside the source checkout.
- CI repeats tests, builds, and clean-wheel installation on Windows, macOS, and
  Linux with Python 3.11–3.14. No remote is configured yet, so no hosted run exists.

Tests do not read personal configuration, connect to CAT, transmit, or call QRZ.
Actual Raspberry Pi startup and terminal-key behavior on other OSes are pending.

## FT-710 capability investigation

The local read-only command `rigctl -m 1049 -u` reports frequency/mode reads,
CW sending, CW wait, voice sending, and KEYSPD control (4–60 WPM).
It reports **no generic Morse stop support**. This is backend metadata, not
evidence that any command has worked on the user's radio.

Inspection of the
[Hamlib 4.7.2 Yaesu backend](https://github.com/Hamlib/Hamlib/blob/4.7.2/rigs/yaesu/newcat.c)
shows `newcat_send_voice_mem` constructing `PB0` plus the memory number. Channel
zero therefore provides a candidate stop path through Hamlib, to verify in Stage 5.

The same backend's `newcat_send_morse` uses a radio message memory for multi-character
text and contains special handling for single-character input. It is not safe to
assume arbitrary keyboard text is a transparent streaming operation: memory
overwrites, length handling, FT-710 channel selection, and cancellation require
focused investigation before Stage 6. No radio memory was modified in Stage 1.
If needed, investigate supported passthrough through the existing Hamlib connection
or a Hamlib backend correction. Do not silently use a competing serial connection.

The installed CLI advertises `send_voice_mem`, `stop_voice_mem`, `send_morse`, and
`stop_morse`; CLI availability alone does not establish backend support.
See the [rigctld reference](https://hamlib.sourceforge.net/html/rigctld.1.html) and
the [FT-710 CAT manual](https://www.yaesu.com/Files/4CB893D7-1018-01AF-FA97E9E9AD48B50C/FT-710_CAT_OM_ENG_2306-C.pdf).

Documentation: [CC BY-SA 4.0](../LICENSE-DOCS).
