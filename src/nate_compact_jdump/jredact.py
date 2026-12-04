# -*- coding: utf-8 -*-
"""
Created on 2026-06-28T16:25:52-04:00

@author: nate
"""
from typing import Annotated, Any


def redact_keys(data: Any, keys_to_redact: set[str]) -> Any:
    if isinstance(data, list):
        return [redact_keys(item, keys_to_redact) for item in data]

    if isinstance(data, dict):
        return {
            key: "<redacted>" if key in keys_to_redact else redact_keys(value, keys_to_redact)
            for key, value in data.items()
        }
    return data
