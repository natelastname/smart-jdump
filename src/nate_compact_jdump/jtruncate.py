# -*- coding: utf-8 -*-
"""
Created on 2026-06-28T16:25:35-04:00

@author: nate
"""
from typing import Annotated, Any


def truncate_string(value: str, max_string_length: int | None) -> str:
    if max_string_length is None or len(value) <= max_string_length:
        return value

    marker = "[...]"
    if max_string_length <= len(marker):
        return marker[:max_string_length]

    keep_total = max_string_length - len(marker)
    keep_start = keep_total // 2
    keep_end = keep_total - keep_start

    return f"{value[:keep_start]}{marker}{value[-keep_end:]}"


def truncate_strings(
    data: Any,
    max_string_length: int | None,
    no_compact_keys: set[str],
    current_key: str | None = None,
) -> Any:
    if isinstance(data, str):
        if current_key in no_compact_keys:
            return data
        return truncate_string(data, max_string_length)

    if isinstance(data, list):
        return [
            truncate_strings(
                item,
                max_string_length,
                no_compact_keys,
                current_key=current_key,
            )
            for item in data
        ]

    if isinstance(data, tuple):
        return tuple(
            truncate_strings(
                item,
                max_string_length,
                no_compact_keys,
                current_key=current_key,
            )
            for item in data
        )

    if isinstance(data, dict):
        return {
            key: truncate_strings(
                value,
                max_string_length,
                no_compact_keys,
                current_key=key,
            )
            for key, value in data.items()
        }

    return data
