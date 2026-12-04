"""Command-line entry points for formatting and generating JSON files."""

import argparse
import json
import os
import shutil
import stat
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from .formatting import DEFAULT_WIDTH, format_json
from .generation import generate_json


def _terminal_width() -> int:
    for stream in (sys.stdout, sys.stderr, sys.stdin):
        try:
            if stream.isatty():
                return max(1, os.get_terminal_size(stream.fileno()).columns - 5)
        except (OSError, ValueError):
            pass
    columns = shutil.get_terminal_size((DEFAULT_WIDTH + 5, 24)).columns
    return max(1, columns - 5)


def _replace_file(path: Path, output: str) -> None:
    mode = stat.S_IMODE(path.stat().st_mode)
    temp_file = NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="\n",
        dir=path.parent,
        prefix=".smart-jdump-",
        delete=False,
    )
    temp_path = Path(temp_file.name)
    try:
        with temp_file:
            temp_file.write(output)
        temp_path.chmod(mode)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="smart-jdump",
        description="Compact JSON with optional redaction and truncation.",
        allow_abbrev=False,
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "path", nargs="?", type=Path, metavar="PATH", help="JSON input file."
    )
    source.add_argument(
        "--stdin", action="store_true", help="Read JSON from standard input."
    )
    parser.add_argument(
        "--inplace", action="store_true", help="Overwrite the input file."
    )
    parser.add_argument("--width", type=int, help="Target width for inline JSON.")
    parser.add_argument(
        "-m",
        "--max-string-length",
        type=int,
        metavar="N",
        help="Limit string values to N characters, including the truncation marker.",
    )
    parser.add_argument(
        "-r",
        "--redact",
        action="append",
        default=[],
        metavar="KEY",
        help="Replace values of this key with <redacted>. Repeat for multiple keys.",
    )
    parser.add_argument(
        "--no-compact",
        action="append",
        default=[],
        metavar="KEY",
        help="Exempt strings under this key from truncation. Repeat for multiple keys.",
    )
    args = parser.parse_args(argv)
    if args.inplace and args.stdin:
        parser.error("--inplace requires a file path")
    if args.width is not None and args.width < 1:
        parser.error("--width must be at least 1")
    if args.max_string_length is not None and args.max_string_length < 0:
        parser.error("--max-string-length must be nonnegative")

    path = args.path
    label = "stdin" if args.stdin else str(path)
    try:
        if args.inplace:
            path = path.resolve(strict=True)
            if not path.is_file():
                parser.exit(1, f"{parser.prog}: {label}: expected a regular file\n")

        source_bytes = sys.stdin.buffer.read() if args.stdin else path.read_bytes()
        output = format_json(
            source_bytes,
            width=args.width if args.width is not None else _terminal_width(),
            max_string_length=args.max_string_length,
            redact_keys=args.redact,
            no_compact_keys=args.no_compact,
        )
        if args.inplace:
            _replace_file(path, output + "\n")
        else:
            print(output)
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(1, f"{parser.prog}: {label}: {exc}\n")
    return 0


def generate_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="smart-jdump-generate",
        description="Generate a random JSON test document.",
        allow_abbrev=False,
    )
    parser.add_argument("path", type=Path, metavar="PATH", help="Output JSON file.")
    parser.add_argument(
        "--max-depth", type=int, default=4, help="Maximum nesting depth."
    )
    parser.add_argument(
        "--max-breadth", type=int, default=5, help="Maximum children per container."
    )
    parser.add_argument("--seed", type=int, help="Seed for reproducible generation.")
    args = parser.parse_args(argv)

    try:
        data = generate_json(
            seed=args.seed,
            max_depth=args.max_depth,
            max_breadth=args.max_breadth,
        )
    except ValueError as exc:
        parser.error(str(exc))

    try:
        args.path.parent.mkdir(parents=True, exist_ok=True)
        with args.path.open("w", encoding="utf-8") as output:
            json.dump(data, output, ensure_ascii=False, indent=2)
            output.write("\n")
    except OSError as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"Wrote random JSON test input to {args.path}")
    return 0
