"""Core logic: classify files, move them, and keep an undo log."""

import json
import shutil
from pathlib import Path

LOG_FILE = ".file-organizer-log.json"

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md", ".odt", ".csv"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm", ".flv"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".iso"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".cs", ".go", ".rs", ".json", ".xml", ".sql", ".sh", ".bat", ".ps1"},
    "Executables": {".exe", ".msi", ".apk", ".deb", ".dmg"},
}

OTHER = "Others"


def category_for(path):
    """Return the category folder name for a file based on its extension."""
    ext = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return OTHER


def unique_destination(dest):
    """If dest already exists, append ' (1)', ' (2)', ... before the extension."""
    if not dest.exists():
        return dest
    counter = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({counter}){dest.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def organize(directory, dry_run=False):
    """Sort files in `directory` into category subfolders.

    Returns a list of (source, destination) pairs. When dry_run is True
    nothing is moved and no log is written.
    """
    directory = Path(directory)
    if not directory.is_dir():
        raise NotADirectoryError(f"{directory} is not a directory")

    moves = []
    for item in sorted(directory.iterdir()):
        if item.is_dir() or item.name.startswith(".") or item.name == LOG_FILE:
            continue
        category = category_for(item)
        dest = unique_destination(directory / category / item.name)
        moves.append((item, dest))

    if not dry_run:
        for src, dest in moves:
            dest.parent.mkdir(exist_ok=True)
            shutil.move(str(src), str(dest))
        if moves:
            _write_log(directory, moves)

    return moves


def undo(directory):
    """Move files back to where they were before the last organize run.

    Returns the list of restored paths.
    """
    directory = Path(directory)
    log_path = directory / LOG_FILE
    if not log_path.exists():
        raise FileNotFoundError(f"No undo log found in {directory}")

    entries = json.loads(log_path.read_text(encoding="utf-8"))
    restored = []
    for entry in entries:
        src = directory / entry["to"]
        original = directory / entry["from"]
        if src.exists():
            shutil.move(str(src), str(unique_destination(original)))
            restored.append(original)

    log_path.unlink()
    _remove_empty_category_dirs(directory)
    return restored


def _write_log(directory, moves):
    entries = [
        {"from": str(src.relative_to(directory)), "to": str(dest.relative_to(directory))}
        for src, dest in moves
    ]
    (directory / LOG_FILE).write_text(json.dumps(entries, indent=2), encoding="utf-8")


def _remove_empty_category_dirs(directory):
    for name in list(CATEGORIES) + [OTHER]:
        folder = directory / name
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
