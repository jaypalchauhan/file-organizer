# file-organizer

Clean up a messy folder in one command. Sorts files into category subfolders
(Images, Documents, Videos, Audio, Archives, Code, Executables, Others) based on
their extension — perfect for that Downloads folder we all neglect.

Safe by design: preview with `--dry-run` first, and every run writes an undo log
so you can revert with `--undo`.

## Features

- Sorts by extension into 8 sensible categories
- `--dry-run` to preview moves without touching anything
- `--undo` to revert the last run completely
- Handles name collisions (`report.pdf` → `report (1).pdf`, never overwrites)
- Skips subfolders and hidden files
- Zero dependencies — pure Python standard library

## Installation

Requires Python 3.9+. Install the latest packaged release directly:

```bash
pip install https://github.com/jaypalchauhan/file-organizer/releases/download/v1.0.0/file_organizer_cli-1.0.0-py3-none-any.whl
```

This gives you a `file-organizer` command. Or run straight from a clone with
`python -m file_organizer` — no install needed.

## Usage

```bash
# preview what would happen
file-organizer "C:\Users\you\Downloads" --dry-run

# actually organize
file-organizer "C:\Users\you\Downloads"

# changed your mind? put everything back
file-organizer "C:\Users\you\Downloads" --undo
```

Example output:

```
moved: invoice-march.pdf  ->  Documents/invoice-march.pdf
moved: screenshot.png     ->  Images/screenshot.png
moved: setup.exe          ->  Executables/setup.exe
moved: backup.zip         ->  Archives/backup.zip

Moved 4 file(s).
Run again with --undo to revert.
```

## How undo works

Each organize run writes a `.file-organizer-log.json` into the target folder
recording every move. `--undo` replays the log in reverse, restores the files,
removes the log and deletes any category folders left empty.

## Running tests

```bash
pip install pytest
pytest
```

## License

MIT — see [LICENSE](LICENSE).
