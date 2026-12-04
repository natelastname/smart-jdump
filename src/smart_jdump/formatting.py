import json
from collections.abc import Iterable

from compact_json import Formatter

DEFAULT_WIDTH = 75
REDACTED = "<redacted>"
TRUNCATION_MARKER = "[...]"


def _key_set(keys: Iterable[str]) -> frozenset[str]:
    return frozenset((keys,)) if isinstance(keys, str) else frozenset(keys)


def _truncate(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    if limit <= len(TRUNCATION_MARKER):
        return TRUNCATION_MARKER[:limit]

    kept = limit - len(TRUNCATION_MARKER)
    head = kept // 2
    tail = kept - head
    return f"{value[:head]}{TRUNCATION_MARKER}{value[-tail:]}"


def _transform(
    data: object,
    limit: int | None,
    redactions: frozenset[str],
    exemptions: frozenset[str],
    skip_truncation: bool = False,
) -> object:
    if isinstance(data, dict):
        return {
            key: (
                REDACTED
                if key in redactions
                else _transform(value, limit, redactions, exemptions, key in exemptions)
            )
            for key, value in data.items()
        }
    if isinstance(data, (list, tuple)):
        return [
            _transform(value, limit, redactions, exemptions, skip_truncation)
            for value in data
        ]
    if isinstance(data, str) and limit is not None and not skip_truncation:
        return _truncate(data, limit)
    return data


def dumps(
    data: object,
    *,
    width: int = DEFAULT_WIDTH,
    max_string_length: int | None = None,
    redact_keys: Iterable[str] = (),
    no_compact_keys: Iterable[str] = (),
) -> str:
    """Format a Python JSON value without modifying it or adding a final newline.

    Width controls when containers can be kept inline. Redaction replaces the
    entire value of each matching object key with "<redacted>". Both key
    options accept a single key or an iterable of keys. Truncation
    counts characters, including the marker, and applies to string values only.
    An exempt key protects its own string and strings in nested arrays under it.
    Within a nested object, each key determines its own exemption.
    """
    if width < 1:
        raise ValueError("width must be at least 1")
    if max_string_length is not None and max_string_length < 0:
        raise ValueError("max_string_length must be nonnegative")
    redactions = _key_set(redact_keys)
    if redactions or max_string_length is not None:
        data = _transform(
            data,
            max_string_length,
            redactions,
            _key_set(no_compact_keys),
        )

    formatter = Formatter()
    formatter.indent_spaces = 2
    formatter.max_inline_length = width
    # Decimal alignment can turn a large integer into a lossy JSON float.
    formatter.dont_justify_numbers = True
    formatter.omit_trailing_whitespace = True
    return formatter.serialize(data)


def format_json(
    source: str | bytes | bytearray,
    *,
    width: int = DEFAULT_WIDTH,
    max_string_length: int | None = None,
    redact_keys: Iterable[str] = (),
    no_compact_keys: Iterable[str] = (),
) -> str:
    """Parse and format a JSON document. Malformed JSON raises JSONDecodeError."""
    return dumps(
        json.loads(source),
        width=width,
        max_string_length=max_string_length,
        redact_keys=redact_keys,
        no_compact_keys=no_compact_keys,
    )
