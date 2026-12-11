#!/usr/bin/env python3
"""Validate CFAEE JSONL records against schema v0.1.

Usage:
    python scripts/validate.py --data data/dev.sample.jsonl data/test.sample.jsonl

Standard library only. Checks structure, enum membership, required arguments per event
type, relation references, split consistency and id uniqueness.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from common import load_jsonl

REPO_ROOT = Path(__file__).resolve().parent.parent

EXCHANGES = {"SSE", "SZSE", "BSE", "CNINFO", "OTHER"}
SPLITS = {"train", "dev", "test"}

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{4,63}$")
EVENT_ID_RE = re.compile(r"^e[0-9]+$")
HASH_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
STOCK_RE = re.compile(r"^[0-9]{6}$")
DATETIME_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)

ARGUMENT_ROLES = set()


def load_type_space() -> dict:
    with open(REPO_ROOT / "schema" / "event_types.json", encoding="utf-8") as f:
        return json.load(f)


def split_from_filename(filename: str):
    for split in ("train", "dev", "test"):
        if filename.startswith(split + "."):
            return split
    return None


def validate_record(rec: dict, filename: str, types: dict, seen_ids: set, errors: list):
    """Validate one record. Appends human-readable errors and returns counters."""
    counters = {"events": 0, "relations": 0}

    rid = rec.get("id")
    where = f"{filename}:{rid or '<no id>'}"

    def err(msg: str):
        errors.append(f"{where}: {msg}")

    if not isinstance(rid, str) or not ID_RE.match(rid):
        err(f"invalid id {rid!r}")
    elif rid in seen_ids:
        err(f"duplicate id {rid!r}")
    else:
        seen_ids.add(rid)

    if rec.get("schema_version") not in ("0.1", "0.2"):
        err(f"schema_version must be '0.1' or '0.2', got {rec.get('schema_version')!r}")

    source = rec.get("source")
    if not isinstance(source, dict):
        err("source must be an object")
    else:
        if source.get("exchange") not in EXCHANGES:
            err(f"source.exchange must be one of {sorted(EXCHANGES)}")
        for key in ("announcement_id", "title", "date", "stock_code", "url"):
            if not source.get(key):
                err(f"source.{key} is required")
        if source.get("date") and not DATE_RE.match(str(source["date"])):
            err("source.date must be YYYY-MM-DD")
        if source.get("stock_code") and not STOCK_RE.match(str(source["stock_code"])):
            err("source.stock_code must be 6 digits")
        if source.get("url") and not str(source["url"]).startswith(("http://", "https://")):
            err("source.url must start with http:// or https://")

    text = rec.get("text")
    if not isinstance(text, dict):
        err("text must be an object")
    else:
        if not isinstance(text.get("available"), bool):
            err("text.available must be a boolean")
        if not HASH_RE.match(str(text.get("hash", ""))):
            err("text.hash must look like sha256:<64 hex chars>")

    events = rec.get("events")
    event_ids: set = set()
    if not isinstance(events, list) or not events:
        err("events must be a non-empty array")
        events = []

    type_defs = types["event_types"]
    dir_values = types.get("direction_values", {})

    for ev in events:
        if not isinstance(ev, dict):
            err("each event must be an object")
            continue
        eid = ev.get("event_id")
        if not isinstance(eid, str) or not EVENT_ID_RE.match(eid):
            err(f"invalid event_id {eid!r}")
        elif eid in event_ids:
            err(f"duplicate event_id {eid!r} in record")
        else:
            event_ids.add(eid)

        etype = ev.get("type")
        if etype not in type_defs:
            err(f"unknown event type {etype!r}")
            continue
        if not ev.get("trigger"):
            err(f"{eid}: trigger is required")

        args = ev.get("arguments")
        if not isinstance(args, dict):
            err(f"{eid}: arguments must be an object")
            continue

        for role, values in args.items():
            if role not in ARGUMENT_ROLES:
                err(f"{eid}: unknown argument role {role!r}")
            if not isinstance(values, list) or not values:
                err(f"{eid}: argument {role!r} must be a non-empty array")
                continue
            for item in values:
                if not isinstance(item, dict) or not item.get("text"):
                    err(f"{eid}: argument {role!r} items need non-empty 'text'")
                    continue
                if "normalized" not in item:
                    err(f"{eid}: argument {role!r} item missing 'normalized' key")
                elif isinstance(item["normalized"], str) and not item["normalized"].strip():
                    err(f"{eid}: argument {role!r} has empty normalized string")

        for role in type_defs[etype]["required_args"]:
            if role not in args:
                err(f"{eid}: {etype} requires argument {role!r}")

        allowed = dir_values.get(etype)
        if allowed:
            for item in args.get("direction", []):
                norm = item.get("normalized")
                if norm is not None and norm not in allowed:
                    err(f"{eid}: direction {norm!r} not in {allowed}")

        counters["events"] += 1

    relations = rec.get("relations", [])
    if not isinstance(relations, list):
        err("relations must be an array")
        relations = []
    for rel in relations:
        if not isinstance(rel, dict):
            err("each relation must be an object")
            continue
        rtype = rel.get("type")
        if rtype not in types["relation_types"]:
            err(f"unknown relation type {rtype!r}")
        frm = rel.get("from_event")
        if frm not in event_ids:
            err(f"relation from_event {frm!r} not found in this record")
        to = rel.get("to_event")
        target = rel.get("target_announcement_id")
        if to is not None and to not in event_ids:
            err(f"relation to_event {to!r} not found in this record")
        if to is None and not target:
            err("relation needs either to_event or target_announcement_id")
        counters["relations"] += 1

    meta = rec.get("meta")
    if not isinstance(meta, dict):
        err("meta must be an object")
    else:
        if meta.get("split") not in SPLITS:
            err(f"meta.split must be one of {sorted(SPLITS)}")
        for key in ("annotator", "version", "annotated_at"):
            if not meta.get(key):
                err(f"meta.{key} is required")
        if meta.get("annotated_at") and not DATETIME_RE.match(str(meta["annotated_at"])):
            err("meta.annotated_at must be an ISO-8601 date-time with timezone")

    expected = split_from_filename(filename)
    if expected and isinstance(meta, dict) and meta.get("split") not in (None, expected):
        err(f"meta.split={meta.get('split')!r} but filename implies {expected!r}")

    return counters


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate CFAEE JSONL records.")
    parser.add_argument("--data", nargs="+", required=True, help="JSONL file(s) to validate")
    parser.add_argument("--quiet", action="store_true", help="Only print errors and totals")
    args = parser.parse_args()

    types = load_type_space()
    ARGUMENT_ROLES.update(types["argument_roles"].keys())

    errors: list[str] = []
    seen_ids: set = set()
    total_records = 0
    total_events = 0
    total_relations = 0
    type_counts: Counter = Counter()
    split_counts: Counter = Counter()

    for path_str in args.data:
        path = Path(path_str)
        if not path.exists():
            errors.append(f"{path}: file not found")
            continue
        records = load_jsonl(str(path))
        if not args.quiet:
            print(f"== {path} ({len(records)} records)")
        for rec in records:
            counters = validate_record(rec, path.name, types, seen_ids, errors)
            total_records += 1
            total_events += counters["events"]
            total_relations += counters["relations"]
            if isinstance(rec.get("meta"), dict):
                split_counts[rec["meta"].get("split")] += 1
            for ev in rec.get("events") or []:
                type_counts[ev.get("type")] += 1

    if errors:
        print(f"\nFAILED: {len(errors)} error(s)")
        for message in errors:
            print(f"  - {message}")
        return 1

    print("\nOK")
    print(f"  records   : {total_records}")
    print(f"  events    : {total_events}")
    print(f"  relations : {total_relations}")
    print(f"  splits    : {dict(split_counts)}")
    print("  event types:")
    for etype, count in sorted(type_counts.items(), key=lambda kv: (-kv[1], str(kv[0]))):
        print(f"    {etype:<22} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
