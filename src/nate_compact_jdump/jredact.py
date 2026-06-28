# -*- coding: utf-8 -*-
"""
Created on 2026-06-28T16:25:52-04:00

@author: nate
"""
from typing import Annotated, Any


def redact_keys(data: Any, redact_keys: set[str]) -> Any:
    if isinstance(data, list):
        return [redact_keys(item, redact_keys) for item in data]

    if isinstance(data, dict):
        return {
            key: "<redacted>" if key in redact_keys else redact_keys(value, redact_keys)
            for key, value in data.items()
        }
    return data
