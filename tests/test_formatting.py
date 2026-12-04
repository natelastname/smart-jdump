import json
import math

import pytest

from smart_jdump import dumps, format_json, generate_json


def test_redaction_and_truncation_preserve_the_input():
    data = {
        "token": {"value": "secret"},
        "description": ["abcdefghijk", [{"value": "abcdefghijk", "token": "a"}]],
        "both": "secret",
    }

    output = dumps(
        data,
        max_string_length=8,
        redact_keys={"token", "both"},
        no_compact_keys={"description", "both"},
    )

    assert json.loads(output) == {
        "token": "<redacted>",
        "description": ["abcdefghijk", [{"value": "a[...]jk", "token": "<redacted>"}]],
        "both": "<redacted>",
    }
    assert data["token"] == {"value": "secret"}
    assert data["description"][1][0]["value"] == "abcdefghijk"
    assert data["both"] == "secret"


def test_key_options_accept_a_single_key_as_a_string():
    result = dumps(
        {"token": "secret", "message": "unchanged"},
        redact_keys="token",
        no_compact_keys="message",
        max_string_length=1,
    )
    assert json.loads(result) == {"token": "<redacted>", "message": "unchanged"}


def test_format_json_accepts_encoded_input_and_a_zero_limit():
    assert format_json('"😀"'.encode("utf-16"), max_string_length=0) == '""'


def test_inline_width_does_not_change_number_types_or_values():
    data = [9007199254740993, 0.125, -0.0]

    assert "\n" not in dumps(data, width=75)
    narrow = dumps(data, width=10)
    assert "\n" in narrow
    assert not narrow.endswith("\n")

    decoded = json.loads(narrow)
    assert decoded == data
    assert type(decoded[0]) is int
    assert math.copysign(1.0, decoded[-1]) == -1.0


@pytest.mark.parametrize("options", [{"width": 0}, {"max_string_length": -1}])
def test_invalid_format_options_raise_value_error(options):
    with pytest.raises(ValueError):
        dumps({}, **options)


def test_generator_is_reproducible():
    options = {"seed": 42, "max_depth": 2, "max_breadth": 1}
    data = generate_json(**options)
    assert data == generate_json(**options)
    assert isinstance(data, (dict, list))
    assert len(data) == 1
    assert json.loads(dumps(data)) == data
