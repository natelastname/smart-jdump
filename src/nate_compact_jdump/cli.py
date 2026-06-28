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

from loguru import logger

from .jdump import terminal_jdump
from .jredact import redact_keys
from .jtruncate import truncate_strings


def nate_jdumps_compact(
    path: Path,
    max_string_length: int | None,
    redact_keys: set[str],
    no_compact_keys: set[str],
) -> str:
    with path.open() as file_handle:
        data = json.load(file_handle)

    if redact_keys:
        data = redact_keys(data, redact_keys)

    data = truncate_strings(data, max_string_length, no_compact_keys)
    dumped = terminal_jdump(data)
    return dumped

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
        help="Truncate strings above this many charachters long.",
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
