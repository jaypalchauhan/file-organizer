import pytest

from file_organizer.core import LOG_FILE, category_for, organize, undo, unique_destination
from pathlib import Path


def make_files(folder, names):
    for name in names:
        (folder / name).write_text("x", encoding="utf-8")


def test_category_for_known_and_unknown_extensions():
    assert category_for(Path("photo.JPG")) == "Images"
    assert category_for(Path("report.pdf")) == "Documents"
    assert category_for(Path("song.mp3")) == "Audio"
    assert category_for(Path("weird.xyz")) == "Others"
    assert category_for(Path("no_extension")) == "Others"


def test_organize_moves_files_into_categories(tmp_path):
    make_files(tmp_path, ["a.jpg", "b.pdf", "c.zip", "d.xyz"])

    moves = organize(tmp_path)

    assert len(moves) == 4
    assert (tmp_path / "Images" / "a.jpg").exists()
    assert (tmp_path / "Documents" / "b.pdf").exists()
    assert (tmp_path / "Archives" / "c.zip").exists()
    assert (tmp_path / "Others" / "d.xyz").exists()


def test_dry_run_moves_nothing(tmp_path):
    make_files(tmp_path, ["a.jpg", "b.pdf"])

    moves = organize(tmp_path, dry_run=True)

    assert len(moves) == 2
    assert (tmp_path / "a.jpg").exists()
    assert not (tmp_path / "Images").exists()
    assert not (tmp_path / LOG_FILE).exists()


def test_subdirectories_and_hidden_files_are_skipped(tmp_path):
    (tmp_path / "existing_folder").mkdir()
    make_files(tmp_path, [".hidden", "a.jpg"])

    moves = organize(tmp_path)

    assert len(moves) == 1
    assert (tmp_path / "existing_folder").is_dir()
    assert (tmp_path / ".hidden").exists()


def test_name_collisions_get_numbered(tmp_path):
    (tmp_path / "Images").mkdir()
    make_files(tmp_path / "Images", ["a.jpg"])
    make_files(tmp_path, ["a.jpg"])

    organize(tmp_path)

    assert (tmp_path / "Images" / "a.jpg").exists()
    assert (tmp_path / "Images" / "a (1).jpg").exists()


def test_unique_destination_counter(tmp_path):
    make_files(tmp_path, ["a.txt", "a (1).txt"])
    assert unique_destination(tmp_path / "a.txt").name == "a (2).txt"


def test_undo_restores_original_layout(tmp_path):
    make_files(tmp_path, ["a.jpg", "b.pdf"])
    organize(tmp_path)
    assert not (tmp_path / "a.jpg").exists()

    restored = undo(tmp_path)

    assert len(restored) == 2
    assert (tmp_path / "a.jpg").exists()
    assert (tmp_path / "b.pdf").exists()
    assert not (tmp_path / "Images").exists()  # empty category dirs removed
    assert not (tmp_path / LOG_FILE).exists()


def test_undo_without_log_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        undo(tmp_path)


def test_organize_rejects_missing_directory(tmp_path):
    with pytest.raises(NotADirectoryError):
        organize(tmp_path / "does-not-exist")
