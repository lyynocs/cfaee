#!/usr/bin/env python3
"""Shared helpers for CFAEE tooling.

Standard library only, so that validation and evaluation work on a bare Python install.
"""

from __future__ import annotations

import json
import re


def load_jsonl(path: str) -> list[dict]:
    """Load a JSONL file, raising a readable error on the first bad line."""
    records: list[dict] = []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{lineno}: invalid JSON: {exc}") from exc
    return records


def dump_jsonl(records: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


_NUM_RE = re.compile(r"([+-]?\d+(?:\.\d+)?)\s*(亿|万)?\s*(元|股|%)?")


def normalize_value(value):
    """Canonicalise an annotation value for comparison.

    Numbers are rounded to 4 decimals; strings with Chinese units are converted to a
    base number (亿元 -> yuan, 万 -> 1e4, % -> fraction). Everything else is kept as a
    stripped string. ``None`` stays ``None`` and should be skipped by evaluators.
    """
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return round(float(value), 4)

    text = str(value).strip().replace(",", "").replace("，", "")
    if not text:
        return None

    match = _NUM_RE.fullmatch(text)
    if match:
        number = float(match.group(1))
        unit = match.group(2)
        percent = match.group(3) == "%"
        if unit == "亿":
            number *= 1e8
        elif unit == "万":
            number *= 1e4
        if percent:
            number /= 100
        return round(number, 4)

    return text
