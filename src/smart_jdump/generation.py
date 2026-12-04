"""Shape-driven random JSON generation for testing redaction and truncation."""

import random
from typing import Any

type Shape = dict[str, Any]
type JSONValue = str | int | float | bool | None | list[JSONValue] | dict[
    str, JSONValue
]


def random_string(rng: random.Random, max_len: int = 200) -> str:
    """Generate a random string of up to ``max_len`` characters."""
    length = rng.randint(0, max_len)
    alphabet = (
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "0123456789"
        " _-!@#$%^&*()"
    )
    return "".join(rng.choice(alphabet) for _ in range(length))


def random_key(rng: random.Random) -> str:
    """Generate a key name, biased toward a few common keys."""
    base_keys = ["password", "token", "description", "name", "id", "meta"]
    if rng.random() < 0.5:
        return rng.choice(base_keys)
    return random_string(rng, max_len=16)


# Key pools for semantic roles. These are useful to exercise redaction and
# no-compact behavior in the main CLI.
REDACT_KEYS = [
    "password",
    "token",
    "secret",
    "auth",
    "api_key",
]

NOCOMPACT_KEYS = [
    "description",
    "details",
    "message",
    "stacktrace",
    "comment",
]

NEUTRAL_KEYS = [
    "id",
    "name",
    "meta",
    "created_at",
    "updated_at",
    "status",
    "user",
    "email",
]


def weighted_choice(rng: random.Random, items: list[tuple[str, float]]) -> str:
    """Return one of the values from ``items`` using their weights."""

    total = sum(weight for _, weight in items)
    r = rng.random() * total
    upto = 0.0
    for value, weight in items:
        upto += weight
        if r <= upto:
            return value
    # Fallback in case of floating point drift.
    return items[-1][0]


def choose_key_for_role(rng: random.Random, role: str) -> str:
    """Pick a key name appropriate for the given semantic role."""

    if role == "redact":
        pool = REDACT_KEYS
    elif role == "no_compact":
        pool = NOCOMPACT_KEYS
    else:
        pool = NEUTRAL_KEYS

    # Prefer a known key most of the time, but sometimes invent a new one
    # to keep things varied.
    if pool and rng.random() < 0.8:
        return rng.choice(pool)

    return random_key(rng)


def generate_scalar_shape(rng: random.Random) -> Shape:
    """Generate a scalar shape.

    Strings are marked as long or short to better exercise truncation.
    """

    scalar_type = rng.choice(["string", "int", "float", "bool", "null"])
    long_string = scalar_type == "string" and rng.random() < 0.4
    return {"kind": "scalar", "scalar_type": scalar_type, "long_string": long_string}


def generate_object_shape(
    rng: random.Random,
    *,
    depth: int,
    max_depth: int,
    max_breadth: int,
) -> Shape:
    """Generate an object (dict) shape with semantic key roles."""

    field_count = rng.randint(1, max_breadth)
    fields = []
    for _ in range(field_count):
        r = rng.random()
        if r < 0.25:
            role = "redact"
        elif r < 0.5:
            role = "no_compact"
        else:
            role = "neutral"

        key = choose_key_for_role(rng, role)
        child_shape = generate_shape(
            rng,
            depth=depth + 1,
            max_depth=max_depth,
            max_breadth=max_breadth,
        )
        fields.append({"key": key, "role": role, "shape": child_shape})

    return {"kind": "object", "fields": fields}


def generate_array_shape(
    rng: random.Random,
    *,
    depth: int,
    max_depth: int,
    max_breadth: int,
) -> Shape:
    """Generate an array (list) shape with a shared element shape."""

    element_shape = generate_shape(
        rng,
        depth=depth + 1,
        max_depth=max_depth,
        max_breadth=max_breadth,
    )

    # Allow empty arrays but bias toward having at least one element.
    if depth == 0:
        min_items = 1
    else:
        min_items = 0
    max_items = max(1, max_breadth)

    return {
        "kind": "array",
        "element_shape": element_shape,
        "min_items": min_items,
        "max_items": max_items,
    }


def generate_shape(
    rng: random.Random,
    *,
    depth: int,
    max_depth: int,
    max_breadth: int,
) -> Shape:
    """Recursively generate a shape for a JSON value.

    The probabilities for objects/arrays/scalars depend on depth to keep
    structures reasonably sized while still exercising nesting.
    """

    if depth >= max_depth:
        return generate_scalar_shape(rng)

    if depth == 0:
        choices = [("object", 0.6), ("array", 0.3), ("scalar", 0.1)]
    elif depth >= max_depth - 1:
        choices = [("object", 0.2), ("array", 0.2), ("scalar", 0.6)]
    else:
        choices = [("object", 0.4), ("array", 0.3), ("scalar", 0.3)]

    kind = weighted_choice(rng, choices)

    if kind == "object":
        return generate_object_shape(
            rng,
            depth=depth,
            max_depth=max_depth,
            max_breadth=max_breadth,
        )
    if kind == "array":
        return generate_array_shape(
            rng,
            depth=depth,
            max_depth=max_depth,
            max_breadth=max_breadth,
        )

    return generate_scalar_shape(rng)


def generate_root_shape(
    rng: random.Random,
    *,
    max_depth: int,
    max_breadth: int,
) -> Shape:
    """Generate a non-trivial root shape (never a bare scalar)."""

    # Force the root to be an object or array so that we always get a
    # structured document with at least one non-root node.
    if rng.random() < 0.6:
        return generate_object_shape(
            rng,
            depth=0,
            max_depth=max_depth,
            max_breadth=max_breadth,
        )
    return generate_array_shape(
        rng,
        depth=0,
        max_depth=max_depth,
        max_breadth=max_breadth,
    )


def realize_scalar(rng: random.Random, shape: Shape) -> JSONValue:
    """Realize a scalar shape into a concrete JSON value."""

    scalar_type = shape["scalar_type"]
    long_string = bool(shape.get("long_string", False))

    if scalar_type == "string":
        if long_string:
            length = rng.randint(150, 400)
        else:
            length = rng.randint(0, 40)
        return random_string(rng, max_len=length)

    if scalar_type == "int":
        return rng.randint(-10_000, 10_000)
    if scalar_type == "float":
        return rng.uniform(-10_000, 10_000)
    if scalar_type == "bool":
        return bool(rng.getrandbits(1))
    if scalar_type == "null":
        return None

    # Fallback to a short string if the type is unknown.
    return random_string(rng, max_len=32)


def realize_shape(rng: random.Random, shape: Shape) -> JSONValue:
    """Realize a full shape tree into a concrete JSON value."""

    kind = shape["kind"]

    if kind == "scalar":
        return realize_scalar(rng, shape)

    if kind == "array":
        min_items = int(shape["min_items"])
        max_items = int(shape["max_items"])
        if max_items <= min_items:
            length = min_items
        else:
            length = rng.randint(min_items, max_items)
        element_shape = shape["element_shape"]
        return [realize_shape(rng, element_shape) for _ in range(length)]

    if kind == "object":
        result: dict[str, JSONValue] = {}
        for field in shape["fields"]:
            key = field["key"]
            child_shape = field["shape"]
            result[key] = realize_shape(rng, child_shape)
        return result

    # Unknown kind; fall back to a scalar.
    return realize_scalar(rng, generate_scalar_shape(rng))


def generate_json(
    *,
    seed: int | None = None,
    max_depth: int = 4,
    max_breadth: int = 5,
) -> JSONValue:
    """Generate a JSON object or array with optional reproducibility via a seed."""
    if max_depth < 1:
        raise ValueError("max_depth must be at least 1")
    if max_breadth < 1:
        raise ValueError("max_breadth must be at least 1")

    rng = random.Random(seed)
    shape = generate_root_shape(rng, max_depth=max_depth, max_breadth=max_breadth)
    return realize_shape(rng, shape)
