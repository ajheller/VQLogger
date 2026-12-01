<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Application boundaries

`src/vqlogger` uses a small package layout:

- `__main__.py`: command-line parsing, configuration load, app startup.
- `app.py`: Textual presentation and user actions.
- `config.py`: validated settings, platform paths, atomic configuration writes.
- `domain/`: future QSO models and validation, independent of Textual.
- `storage/`: future SQLite repositories and schema migrations.
- `exports/`: future ADIF/CSV serializers shared with online delivery.
- `radio/`: future asynchronous Hamlib client and message control.
- `online/`: future QRZ delivery service and persistent queue coordination.

The last five packages reserve boundaries, not implemented interfaces. Add
abstractions when the corresponding stage establishes actual requirements.
UI code must not implement serial protocols, database schema logic, or Morse
timing. Radio and online workers must not block contact entry. Configuration
loading creates no directories; only an explicit save writes configuration.

Python 3.11 is the initial minimum. The initial dependency ranges select Textual
1.x and platformdirs 4.x; upgrades require the accumulated regression suite.
CI targets Python 3.11–3.14. Passing local checks does not qualify other platforms.

Documentation: [CC BY-SA 4.0](../LICENSE-DOCS). Source and code examples: MPL-2.0.
