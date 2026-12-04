# smart-jdump

Format JSON using compact, two-space-indented layouts. You can redact selected
keys and shorten long strings before displaying or writing the result.

## Install

Use Python 3.12 or 3.13. From a checkout, run `python -m pip install .` to install
the library and both commands. To work on the checkout with uv, run `uv sync`
and prefix the commands below with `uv run`.

## Command line

```sh
smart-jdump input.json
smart-jdump input.json --inplace --width 100
cat input.json | smart-jdump --stdin --redact password --redact token
smart-jdump input.json --max-string-length 80 --no-compact description
smart-jdump-generate fixtures/sample.json --seed 42
```

The formatter writes to stdout unless you pass `--inplace`. It detects the
terminal width by default. `--width` sets the target width for inline
containers. Long individual values can exceed that width.
`python -m smart_jdump` runs the same formatter.

Redaction matches exact, case-sensitive keys at any depth and replaces
their values with `"<redacted>"`. The redaction marker stays intact when
truncation is enabled. Truncation keeps both ends of a shortened string
around `[...]` when space allows. A `--no-compact` key protects its string
value and strings in arrays under that key. Inside a nested object, each
key controls its own exemption. Both key options can be repeated.

The generator writes a sample JSON document. Use `--max-depth` and
`--max-breadth` to limit nesting and children per container.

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
