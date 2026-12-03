#!/usr/bin/env python3
"""Align Markdown tables, so a table reads in the source as it does rendered.

A table is a run of lines that start with `|` (after an indent) whose second line is a delimiter row (`| --- | :-: |`).
Each cell is padded to its column's widest cell, measured in display width (a wide East Asian character counts 2, a
combining mark 0); the delimiter row keeps its alignment colons and becomes dashes of the column's width; a row with
fewer cells than the header is completed with empty cells. Fenced code blocks are never touched. Standard library only.

    align_md_tables.py [--check] FILE ...    align the files in place; --check only reports and exits 1
    align_md_tables.py --hook                 Claude Code PostToolUse hook: read the event on stdin, align the edited
                                              .md file, never fail the tool call
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

_ROW = re.compile(r"^(\s*)\|")
_DELIMITER_CELL = re.compile(r"^:?-+:?$")
_UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
_FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


def width(text: str) -> int:
    """The display width of `text` in a monospace font."""
    total = 0
    for char in text:
        if unicodedata.combining(char):
            continue
        total += 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
    return total


def _outside_fences(lines: list[str]) -> set[int]:
    """Indexes of the lines that are neither inside a fenced code block nor a fence line."""
    visible, fence = set(), None
    for i, line in enumerate(lines):
        match = _FENCE.match(line)
        if fence is None:
            if match:
                fence = match.group(1)
                continue
            visible.add(i)
        elif re.match(rf"^\s{{0,3}}{re.escape(fence[0])}{{{len(fence)},}}\s*$", line):
            fence = None
    return visible


def _cells(line: str) -> list[str]:
    body = line.strip()
    body = body[1:] if body.startswith("|") else body
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [cell.strip() for cell in _UNESCAPED_PIPE.split(body)]


def _is_delimiter(line: str) -> bool:
    cells = _cells(line)
    return bool(cells) and all(_DELIMITER_CELL.match(cell) for cell in cells)


def _alignment(cell: str) -> str:
    if cell.startswith(":") and cell.endswith(":"):
        return "center"
    return "right" if cell.endswith(":") else "left"


def _pad(text: str, size: int, how: str) -> str:
    gap = size - width(text)
    if how == "right":
        return " " * gap + text
    if how == "center":
        left = (gap + 1) // 2
        return " " * left + text + " " * (gap - left)
    return text + " " * gap


def _delimiter(size: int, how: str) -> str:
    if how == "center":
        return ":" + "-" * max(size - 2, 1) + ":"
    if how == "right":
        return "-" * max(size - 1, 1) + ":"
    return "-" * size


def _format(lines: list[str]) -> list[str]:
    indent = _ROW.match(lines[0]).group(1)
    header, delimiter, body = _cells(lines[0]), _cells(lines[1]), [_cells(line) for line in lines[2:]]
    columns = len(header)
    hows = [_alignment(cell) for cell in delimiter[:columns]] + ["left"] * (columns - len(delimiter))
    rows = [header] + [row + [""] * (columns - len(row)) if len(row) < columns else row for row in body]
    sizes = []
    for i, how in enumerate(hows):
        widest = max(width(row[i]) for row in rows)
        sizes.append(max(widest, 3 if how == "center" else 2 if how == "right" else 1))

    def render(row: list[str]) -> str:
        padded = [_pad(cell, sizes[i], hows[i]) if i < columns else cell for i, cell in enumerate(row)]
        return indent + "| " + " | ".join(padded) + " |"

    out = [render(header), indent + "| " + " | ".join(_delimiter(sizes[i], hows[i]) for i in range(columns)) + " |"]
    return out + [render(row) for row in rows[1:]]


def _tables(lines: list[str]) -> list[tuple[int, int]]:
    """(first, end) line indexes, end excluded, of every table outside fenced code."""
    visible = _outside_fences(lines)
    found, i = [], 0
    while i < len(lines) - 1:
        if i in visible and i + 1 in visible and _ROW.match(lines[i]) and _is_delimiter(lines[i + 1]):
            end = i + 2
            while end < len(lines) and end in visible and _ROW.match(lines[end]):
                end += 1
            found.append((i, end))
            i = end
        else:
            i += 1
    return found


def align(text: str) -> str:
    """`text` with every table aligned; everything else unchanged."""
    lines = text.split("\n")
    for first, end in reversed(_tables(lines)):
        lines[first:end] = _format(lines[first:end])
    return "\n".join(lines)


def misaligned(text: str) -> list[int]:
    """The line number (1-based) of the first line of each table that `align` would change."""
    lines = text.split("\n")
    return [first + 1 for first, end in _tables(lines) if _format(lines[first:end]) != lines[first:end]]


def _align_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    fixed = align(text)
    if fixed != text:
        path.write_text(fixed, encoding="utf-8")


def hook() -> int:
    """PostToolUse: align the .md file the tool just wrote. Never fails the tool call."""
    try:
        event = json.load(sys.stdin)
        name = (event.get("tool_input") or {}).get("file_path") or ""
        path = Path(name)
        if path.suffix.lower() == ".md" and path.is_file():
            _align_file(path)
    except Exception:  # noqa: BLE001 - a formatter must never break the edit it follows
        pass
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Align the Markdown tables of the given files.")
    parser.add_argument("--check", action="store_true", help="change nothing; list misaligned tables; exit 1 if any")
    parser.add_argument("--hook", action="store_true", help="run as a Claude Code PostToolUse hook (event on stdin)")
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args(argv)
    if args.hook:
        return hook()
    bad = 0
    for path in args.files:
        text = path.read_text(encoding="utf-8")
        if args.check:
            for line in misaligned(text):
                print(f"{path}:{line}: table not aligned")
                bad += 1
        else:
            _align_file(path)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
