"""Strict reading of config text: UTF-8 only, no key set twice.

A config file is TOML (comments allowed); `parse_document` reads it. A proposal
on stdin is JSON; `parse_proposal` reads it. Both are pure: they never raise.
"""

from __future__ import annotations

import ast
import json
import re
import tomllib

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


def _as_text(document: bytes | str) -> str | None:
    if isinstance(document, str):
        return document
    try:
        return document.decode("utf-8")
    except UnicodeDecodeError:
        return None


def strip_comments(text: str) -> str:
    """Blank out TOML `#` comments outside strings. Newlines and the length of the
    text are kept, so error positions still match the file. Handles basic ("...")
    and literal ('...') single-line strings; config files do not use multi-line ones."""
    out: list[str] = []
    in_basic = in_literal = False
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if in_basic:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch in '"\n':
                in_basic = False
        elif in_literal:
            out.append(ch)
            if ch == "'" or ch == "\n":
                in_literal = False
        elif ch == '"':
            in_basic = True
            out.append(ch)
        elif ch == "'":
            in_literal = True
            out.append(ch)
        elif ch == "#":
            end = text.find("\n", i)
            end = n if end == -1 else end
            out.append(" " * (end - i))
            i = end
            continue
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def has_comments(document: bytes | str) -> bool:
    """True when the config text holds a TOML comment (a rewrite would lose it)."""
    text = _as_text(document)
    return text is not None and strip_comments(text) != text


_LINE_OF_ERROR = re.compile(r"\(at line (\d+), column \d+\)")


def _repeated_key(text: str, message: str) -> str | None:
    """The key a TOML error says is set twice, named the way the JSON check names it."""
    table = re.search(r"Cannot declare \((.*?)\) twice", message)
    if table is not None:
        return ".".join(ast.literal_eval(f"({table.group(1)},)"))
    line = _LINE_OF_ERROR.search(message)
    if "Cannot overwrite a value" in message and line is not None:
        source = text.splitlines()[int(line.group(1)) - 1]
        return source.split("=", 1)[0].strip().strip('"')
    return None


def parse_document(document: bytes | str) -> Parsed:
    """Parse a config file (TOML; bytes must be UTF-8). tomllib refuses a key set twice."""
    text = _as_text(document)
    if text is None:
        return None, NOT_UTF8
    try:
        return tomllib.loads(text), None
    except tomllib.TOMLDecodeError as exc:
        key = _repeated_key(text, str(exc))
        if key is not None:
            return None, f'sets the key "{key}" more than once'
        return None, f"is not valid TOML: {exc}"


def parse_proposal(document: bytes | str) -> Parsed:
    """Parse a proposal (JSON; bytes must be UTF-8); a key set twice at any depth is an error."""
    text = _as_text(document)
    if text is None:
        return None, NOT_UTF8
    try:
        return json.loads(text, object_pairs_hook=_object_with_unique_keys), None
    except _RepeatedKey as repeated:
        return None, f'sets the key "{repeated.key}" more than once'
    except ValueError as exc:
        return None, f"is not valid JSON: {exc}"
