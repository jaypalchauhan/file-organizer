"""Command line interface for file-organizer."""

import argparse
import sys

from .core import organize, undo


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="file-organizer",
        description="Sort the files in a folder into category subfolders (Images, Documents, ...).",
    )
    parser.add_argument("directory", help="folder to organize, e.g. your Downloads folder")
    parser.add_argument("--dry-run", action="store_true", help="show what would be moved without moving anything")
    parser.add_argument("--undo", action="store_true", help="revert the last organize run in this folder")
    args = parser.parse_args(argv)

    try:
        if args.undo:
            restored = undo(args.directory)
            print(f"Restored {len(restored)} file(s) to their original location.")
            return 0

        moves = organize(args.directory, dry_run=args.dry_run)
        if not moves:
            print("Nothing to organize — folder is already clean.")
            return 0

        for src, dest in moves:
            arrow = "would move" if args.dry_run else "moved"
            print(f"{arrow}: {src.name}  ->  {dest.parent.name}/{dest.name}")
        verb = "Would move" if args.dry_run else "Moved"
        print(f"\n{verb} {len(moves)} file(s).")
        if not args.dry_run:
            print("Run again with --undo to revert.")
        return 0
    except (NotADirectoryError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
