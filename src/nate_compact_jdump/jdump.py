# -*- coding: utf-8 -*-
"""
Created on 2026-06-02T20:35:43-04:00

@author: nate
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Annotated, Any

from compact_json import Formatter
from loguru import logger


def _term_width(fallback: int = 80) -> int:
    for stream in (sys.stdout, sys.stderr, sys.stdin):
        try:
            if stream.isatty():
                return os.get_terminal_size(stream.fileno()).columns
        except (OSError, ValueError):
            pass

    return shutil.get_terminal_size((fallback, 24)).columns

def _truncate_string(value: str, max_string_length: int | None) -> str:
    if max_string_length is None or len(value) <= max_string_length:
        return value

    marker = "[...]"
    if max_string_length <= len(marker):
        return marker[:max_string_length]

    keep_total = max_string_length - len(marker)
    keep_start = keep_total // 2
    keep_end = keep_total - keep_start

    return f"{value[:keep_start]}{marker}{value[-keep_end:]}"


def _truncate_strings(
    data: Any,
    max_string_length: int | None,
    no_compact_keys: set[str],
    current_key: str | None = None,
) -> Any:
    if isinstance(data, str):
        if current_key in no_compact_keys:
            return data
        return _truncate_string(data, max_string_length)

    if isinstance(data, list):
        return [
            _truncate_strings(
                item,
                max_string_length,
                no_compact_keys,
                current_key=current_key,
            )
            for item in data
        ]

    if isinstance(data, tuple):
        return tuple(
            _truncate_strings(
                item,
                max_string_length,
                no_compact_keys,
                current_key=current_key,
            )
            for item in data
        )

    if isinstance(data, dict):
        return {
            key: _truncate_strings(
                value,
                max_string_length,
                no_compact_keys,
                current_key=key,
            )
            for key, value in data.items()
        }

    return data

def _redact_keys(data: Any, redact_keys: set[str]) -> Any:
    if isinstance(data, list):
        return [_redact_keys(item, redact_keys) for item in data]

    if isinstance(data, dict):
        return {
            key: "<redacted>" if key in redact_keys else _redact_keys(value, redact_keys)
            for key, value in data.items()
        }

    return data

def nate_jdumps_compact(
    path: Path,
    max_string_length: int | None,
    redact_keys: set[str],
    no_compact_keys: set[str],
) -> str:
    with path.open() as file_handle:
        data = json.load(file_handle)

    if redact_keys:
        data = _redact_keys(data, redact_keys)

    data = _truncate_strings(
        data,
        max_string_length,
        no_compact_keys
    )

    formatter = Formatter()
    formatter.indent_spaces = 2
    formatter.max_inline_length = _term_width() - 5

    return formatter.serialize(data)

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "path",
        type=Path,
        help="Path to JSON file",
    )

    parser.add_argument(
        "-m",
        "--max-string-length",
        type=int,
        default=None,
        help="Maximum string length before truncation",
    )

    parser.add_argument(
        "-r",
        "--redact",
        action="append",
        default=[],
        metavar="KEY",
        help="Redact a JSON key. May be specified multiple times.",
    )

    parser.add_argument(
        "--no-compact",
        action="append",
        default=[],
        metavar="KEY",
        help="Do not truncate values for this JSON key. May be specified multiple times.",
    )

    return parser


def main() -> int:
    args = build_parser().parse_args()

    print(
        nate_jdumps_compact(
            path=args.path,
            max_string_length=args.max_string_length,
            redact_keys=set(args.redact),
            no_compact_keys=set(args.no_compact),
        )
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
