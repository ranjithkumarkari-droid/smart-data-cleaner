"""Command line interface."""
import argparse
import csv
import json
from pathlib import Path
from zipfile import BadZipFile
from . import __version__
from .core import CleanOptions, clean_table, profile_table
from .io import read_table, write_table


def _parser():
    parser = argparse.ArgumentParser(prog="smart-clean", description="Clean CSV and XLSX locally.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("profile", "clean"):
        cmd = commands.add_parser(name)
        cmd.add_argument("input", type=Path)
        cmd.add_argument("--delimiter", default=",", help="CSV separator (default: comma)")
        cmd.add_argument("--encoding", default="utf-8-sig", help="CSV input encoding")
        cmd.add_argument("--sheet", help="XLSX worksheet name (default: active)")
    clean = commands.choices["clean"]
    clean.add_argument("output", type=Path)
    clean.add_argument("--report", type=Path, help="Write an aggregate JSON report")
    clean.add_argument("--no-trim", action="store_true")
    clean.add_argument("--keep-headers", action="store_true")
    clean.add_argument("--keep-empty", action="store_true")
    clean.add_argument("--deduplicate", action="store_true")
    clean.add_argument("--missing-token", action="append", default=[], help="Treat this text as missing; repeatable")
    missing = clean.add_mutually_exclusive_group()
    missing.add_argument("--fill-missing")
    missing.add_argument("--drop-missing", action="store_true")
    clean.add_argument("--force", action="store_true", help="Allow overwriting existing outputs, never the input")
    return parser


def _check_paths(args):
    paths = [args.input, args.output] + ([args.report] if args.report else [])
    for i, p in enumerate(paths):
        for q in paths[:i]:
            if p.resolve() == q.resolve() or (p.exists() and q.exists() and p.samefile(q)):
                raise ValueError("Input, output, and report must be distinct files.")
    for p in paths[1:]:
        if not args.force and p.exists():
            raise FileExistsError(f"Output already exists: {p}")


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "clean":
            _check_paths(args)
        headers, rows = read_table(args.input, delimiter=args.delimiter,
                                   encoding=args.encoding, sheet=args.sheet)
        if args.command == "profile":
            print(json.dumps(profile_table(headers, rows), indent=2, ensure_ascii=False))
            return 0
        result = clean_table(headers, rows, CleanOptions(
            trim=not args.no_trim, normalize_headers=not args.keep_headers,
            drop_empty=not args.keep_empty, deduplicate=args.deduplicate,
            missing_tokens=tuple(args.missing_token), fill_missing=args.fill_missing,
            drop_missing=args.drop_missing,
        ))
        write_table(args.output, result.headers, result.rows,
                    delimiter=args.delimiter, force=args.force)
        if args.report:
            with args.report.open("w" if args.force else "x", encoding="utf-8") as file:
                json.dump(result.report, file, indent=2, ensure_ascii=False)
                file.write("\n")
        print(f"Rows: {len(rows)} -> {len(result.rows)}. Output: {args.output}")
        return 0
    except (OSError, ValueError, LookupError, csv.Error, BadZipFile) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
