# smart-jdump

`smart-jdump` formats JSON for easier reading. It keeps short, simple arrays
and objects on one line and expands larger structures with two-space
indentation. You can also redact fields by key and shorten long string values
before printing or saving the result.

## Install

Use Python 3.12 or 3.13. From a checkout, run `python -m pip install .` to install
the library and both commands. To work on the checkout with uv, run `uv sync`
and prefix the commands below with `uv run`.

## Command line

Save this JSON as `request.json`.

```json
{"service":"billing","retry_delays":[1,2,5],"request":{
"headers":{"Authorization":"Bearer demo-token","Accept":"application/json"},
"credentials":{"user":"sam","password":"demo-password"},
"message":"Request accepted and queued for overnight processing."}}
```

Run the formatter with the keys you want to redact.

```sh
smart-jdump request.json --width 76 \
  --redact Authorization --redact credentials \
  --max-string-length 26
```

The command prints this JSON.

```json
{
  "service": "billing",
  "retry_delays": [1, 2, 5],
  "request": {
    "headers": {"Authorization": "<redacted>", "Accept": "application/json"},
    "credentials": "<redacted>",
    "message": "Request ac[...]processing."
  }
}
```

The retry delays stay on one line, and the larger request object expands.
The string limit includes the `[...]` marker. When space allows, truncation
keeps text from both ends of the original string.

### How redaction works

Redaction is opt-in. Each `--redact KEY` (or `-r KEY`) matches an exact,
case-sensitive property name at any depth, including inside objects in arrays.
The key stays in the output, and its entire value becomes the JSON string
`"<redacted>"`. In the example, this replaces the authorization header string
and the whole credentials object. Repeat the flag to select more keys.
The redaction marker stays intact when truncation is enabled.

### Other ways to run it

```sh
smart-jdump request.json
smart-jdump --stdin --redact Authorization < request.json
smart-jdump request.json --max-string-length 80 --no-compact message
smart-jdump request.json --inplace --width 100
smart-jdump-generate sample.json --seed 42
```

The formatter writes to standard output by default. Redirect it with
`> formatted.json` to save a separate copy. Use `--inplace` to replace the input
file. The CLI uses your terminal width by default. `--width` sets the target
width for inline containers, and long individual values may exceed it.

Repeat `--no-compact KEY` to exempt more than one key from truncation. An exempt
key protects its string value or the strings in its array value, including
nested arrays. Each key in a nested object controls its own exemption.

`python -m smart_jdump` runs the same formatter. `smart-jdump-generate` writes a
sample document with optional `--max-depth` and `--max-breadth` limits.

## Python library

```python
from smart_jdump import dumps, format_json, generate_json

dumps(
    {"name": "example", "token": "secret"},
    width=80,
    redact_keys={"token"},
)
format_json('{"message": "A long message"}', max_string_length=10)
generate_json(seed=42, max_depth=3, max_breadth=4)
```

`dumps` accepts an already parsed Python JSON value. `format_json` takes
JSON text or bytes. Both functions return a string without a final newline,
default to a fixed width of 75 columns, and share the same keyword options.
`generate_json` returns a Python value.

## Emacs

Put `smart-jdump.el` on your load path, evaluate `(require 'smart-jdump)`,
and run `M-x smart-jdump-menu`. Use `smart-jdump-region` or
`smart-jdump-buffer` for direct invocation. Customize `smart-jdump-program`
if the installed executable lives outside your Emacs `exec-path`.

## License

MIT
