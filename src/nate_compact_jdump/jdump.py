# -*- coding: utf-8 -*-
"""
Created on 2026-06-28T16:21:03-04:00

@author: nate
"""
import os
import shutil
import sys

from compact_json import Formatter


def term_width(fallback: int = 80) -> int:
    for stream in (sys.stdout, sys.stderr, sys.stdin):
        try:
            if stream.isatty():
                return os.get_terminal_size(stream.fileno()).columns
        except (OSError, ValueError):
            pass
    return shutil.get_terminal_size((fallback, 24)).columns

def nate_jdump(data, max_width: int) -> str:
    fmt = Formatter()
    fmt.indent_spaces = 2
    fmt.max_inline_length = max_width
    return fmt.serialize(data)


def terminal_jdump(data):
    """Use heuristics to infer max_inline_length for optimal terminal viewing."""
    max_width = term_width() - 5
    dumped = nate_jdump(data, max_width=max_width)
    return dumped
