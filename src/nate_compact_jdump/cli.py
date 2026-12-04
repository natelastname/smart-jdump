# -*- coding: utf-8 -*-
"""
Created on 2026-06-02T20:35:43-04:00

@author: nate
"""
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Annotated, Any

import typer
from loguru import logger

from .jdump import terminal_jdump
from .jredact import redact_keys as redact_keys_func
from .jtruncate import truncate_strings


def nate_jdumps_compact(
    path: Path,
    max_string_length: int | None,
    redact_keys: set[str],
    no_compact_keys: set[str],
) -> str:
    with path.open() as file_handle:
        data = json.load(file_handle)

    return process_data(
        data=data,
        max_string_length=max_string_length,
        redact_keys=redact_keys,
        no_compact_keys=no_compact_keys,
    )


def process_data(
    data: Any,
    max_string_length: int | None,
    redact_keys: set[str],
    no_compact_keys: set[str],
) -> str:
    if redact_keys:
        data = redact_keys_func(data, redact_keys)

    data = truncate_strings(data, max_string_length, no_compact_keys)
    dumped = terminal_jdump(data)
    return dumped


app = typer.Typer()


@app.command()
def main(
    path: Annotated[
        Path | None,
        typer.Argument(
            help="Path to JSON file.",
        ),
    ] = None,
    stdin: Annotated[
        bool,
        typer.Option(
            "--stdin",
            help="Read JSON from standard input instead of a file.",
        ),
    ] = False,
    inplace: Annotated[
        bool,
        typer.Option(
            "--inplace",
            help="Overwrite the input file with the compacted JSON.",
        ),
    ] = False,
    max_string_length: Annotated[
        int | None,
        typer.Option(
            "-m",
            "--max-string-length",
            help="Truncate strings above this many charachters long.",
        ),
    ] = None,
    redact: Annotated[
        list[str],
        typer.Option(
            "-r",
            "--redact",
            metavar="KEY",
            help="Redact a JSON key. May be specified multiple times.",
        ),
    ] = [],
    no_compact: Annotated[
        list[str],
        typer.Option(
            "--no-compact",
            metavar="KEY",
            help=(
                "Do not truncate values for this JSON key. "
                "May be specified multiple times."
            ),
        ),
    ] = [],
) -> None:
    """Command-line interface for nate_compact_jdump."""

    if stdin and path is not None:
        raise typer.BadParameter("Provide either PATH or --stdin, not both.")

    if not stdin and path is None:
        raise typer.BadParameter("Provide a PATH or use --stdin.")

    if inplace and stdin:
        raise typer.BadParameter("--inplace cannot be used with --stdin.")

    if stdin:
        try:
            data = json.load(sys.stdin)
        except json.JSONDecodeError as exc:
            raise typer.BadParameter(f"Invalid JSON on stdin: {exc}") from exc

        output = process_data(
            data=data,
            max_string_length=max_string_length,
            redact_keys=set(redact),
            no_compact_keys=set(no_compact),
        )
        typer.echo(output)
        return

    output = nate_jdumps_compact(
        path=path,  # type: ignore[arg-type]
        max_string_length=max_string_length,
        redact_keys=set(redact),
        no_compact_keys=set(no_compact),
    )

    if inplace:
        assert path is not None
        temp_path = path.with_suffix(path.suffix + ".tmp")
        temp_path.write_text(output + "\n", encoding="utf-8")
        temp_path.replace(path)
    else:
        typer.echo(output)


if __name__ == "__main__":
    app()


