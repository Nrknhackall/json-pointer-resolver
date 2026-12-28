"""Resolve an RFC 6901 JSON Pointer against a JSON value."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def _unescape(token: str) -> str:
    if re.search(r"~(?![01])", token):
        raise ValueError(f"invalid JSON Pointer escape in token {token!r}")
    return token.replace("~1", "/").replace("~0", "~")


def resolve(document: Any, pointer: str) -> Any:
    """Return the value addressed by a JSON Pointer string."""
    if pointer == "":
        return document
    if not pointer.startswith("/"):
        raise ValueError("JSON Pointer must be empty or start with '/'")
    current = document
    for raw_token in pointer[1:].split("/"):
        token = _unescape(raw_token)
        if isinstance(current, dict):
            if token not in current:
                raise ValueError(f"object has no member {token!r}")
            current = current[token]
        elif isinstance(current, list):
            if not token or any(char < "0" or char > "9" for char in token) or (len(token) > 1 and token.startswith("0")):
                raise ValueError(f"invalid array index {token!r}")
            maximum = str(len(current) - 1)
            if not current or len(token) > len(maximum) or (len(token) == len(maximum) and token > maximum):
                raise ValueError(f"array index {token!r} is out of range")
            index = int(token)
            current = current[index]
        else:
            raise ValueError(f"cannot traverse into {type(current).__name__}")
    return current


def _json_text(value: Any) -> str:
    """Serialize JSON while keeping lone surrogates escaped and other Unicode readable."""
    serialized = json.dumps(value, ensure_ascii=False, indent=2)
    return "".join(
        f"\\u{ord(char):04x}" if 0xD800 <= ord(char) <= 0xDFFF else char
        for char in serialized
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resolve an RFC 6901 JSON Pointer from a JSON file.")
    parser.add_argument("file", help="UTF-8 JSON document")
    parser.add_argument("pointer", help="JSON Pointer, or empty string for the root")
    args = parser.parse_args(argv)
    try:
        document = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
        result = resolve(document, args.pointer)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"json-pointer-resolver: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(_json_text(result) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
