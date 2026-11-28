"""Strict reading of config text: UTF-8 only, valid JSON, no key set twice.

Pure: never raises. Every document the resolver reads -- a proposal on
stdin, a config file, a file in the chain -- goes through parse_document.
"""

from __future__ import annotations

import json

# (parsed value, None), or (None, reason). The reason completes a sentence
# whose subject is the document: f"Proposal {reason}", f"{path} {reason}".
Parsed = tuple[object, str | None]

NOT_UTF8 = "is not valid UTF-8 text"


class _RepeatedKey(Exception):
    def __init__(self, key: str) -> None:
        super().__init__(key)
        self.key = key


def _object_with_unique_keys(pairs: list[tuple[str, object]]) -> dict:
    """object_pairs_hook: build the object, refusing a key it has already seen."""
    unique: dict = {}
    for key, value in pairs:
        if key in unique:
            raise _RepeatedKey(key)
        unique[key] = value
    return unique


def strip_comments(text: str) -> str:
    """Blank out `//` and `/* */` comments outside strings (JSONC). Newlines and
    the length of the text are kept, so error positions still match the file."""
    out: list[str] = []
    i, n = 0, len(text)
    in_string = False
    while i < n:
        ch = text[i]
        if in_string:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
        elif ch == '"':
            in_string = True
            out.append(ch)
            i += 1
        elif text.startswith("//", i):
            end = text.find("\n", i)
            end = n if end == -1 else end
            out.append(" " * (end - i))
            i = end
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            end = n if end == -1 else end + 2
            out.extend("\n" if c == "\n" else " " for c in text[i:end])
            i = end
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def has_comments(document: bytes | str) -> bool:
    """True when the text holds a JSONC comment (so a rewrite would lose it)."""
    text = _as_text(document)
    return text is not None and strip_comments(text) != text


def _as_text(document: bytes | str) -> str | None:
    if isinstance(document, str):
        return document
    try:
        return document.decode("utf-8")
    except UnicodeDecodeError:
        return None


def parse_document(document: bytes | str) -> Parsed:
    """Parse JSONC text (bytes must be UTF-8; comments are allowed); a key set twice
    at any depth is an error."""
    text = _as_text(document)
    if text is None:
        return None, NOT_UTF8
    try:
        return json.loads(strip_comments(text), object_pairs_hook=_object_with_unique_keys), None
    except _RepeatedKey as repeated:
        return None, f'sets the key "{repeated.key}" more than once'
    except ValueError as exc:
        return None, f"is not valid JSON: {exc}"
