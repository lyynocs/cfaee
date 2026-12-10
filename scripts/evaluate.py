#!/usr/bin/env python3
"""Evaluate CFAEE predictions against gold annotations.

Usage:
    python scripts/evaluate.py --gold data/dev.sample.jsonl --pred data/dev.pred.example.jsonl

Reports micro P/R/F1 for:
  * event detection        (announcement_id, event_type)
  * argument extraction    (announcement_id, event_type, role, normalized value)
  * cross-announcement relations (announcement_id, relation_type, from_type, to_type)

Standard library only.
"""

from __future__ import annotations

import argparse
import sys

from common import load_jsonl, normalize_value


def detection_set(records: list[dict]) -> set:
    return {
        (rec["id"], ev["type"])
        for rec in records
        for ev in rec.get("events") or []
    }


def argument_set(records: list[dict]) -> set:
    out = set()
    for rec in records:
        for ev in rec.get("events") or []:
            for role, values in (ev.get("arguments") or {}).items():
                for item in values:
                    value = normalize_value(item.get("normalized"))
                    if value is None:
                        continue
                    out.add((rec["id"], ev["type"], role, repr(value)))
    return out


def relation_set(records: list[dict]) -> set:
    out = set()
    for rec in records:
        by_id = {ev["event_id"]: ev for ev in rec.get("events") or []}
        for rel in rec.get("relations") or []:
            frm = by_id.get(rel.get("from_event"), {})
            from_type = frm.get("type", "?")
            if rel.get("to_event"):
                to_type = by_id.get(rel["to_event"], {}).get("type", "?")
            else:
                to_type = f"external:{rel.get('target_announcement_id')}"
            out.add((rec["id"], rel["type"], from_type, to_type))
    return out


def prf(gold: set, pred: set):
    tp = len(gold & pred)
    precision = tp / len(pred) if pred else 0.0
    recall = tp / len(gold) if gold else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return tp, len(gold), len(pred), precision, recall, f1


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate CFAEE predictions.")
    parser.add_argument("--gold", required=True, help="Gold JSONL file")
    parser.add_argument("--pred", required=True, help="Prediction JSONL file")
    args = parser.parse_args()

    gold_records = load_jsonl(args.gold)
    pred_records = load_jsonl(args.pred)

    gold_ids = {rec["id"] for rec in gold_records}
    pred_ids = {rec["id"] for rec in pred_records}
    missing = sorted(gold_ids - pred_ids)
    extra = sorted(pred_ids - gold_ids)
    if missing:
        print(f"warning: {len(missing)} gold record(s) without prediction, e.g. {missing[:5]}")
    if extra:
        print(f"warning: {len(extra)} prediction record(s) not in gold, e.g. {extra[:5]}")

    tasks = [
        ("event detection", detection_set(gold_records), detection_set(pred_records)),
        ("arguments", argument_set(gold_records), argument_set(pred_records)),
        ("relations", relation_set(gold_records), relation_set(pred_records)),
    ]

    print(f"gold: {args.gold} ({len(gold_records)} records)")
    print(f"pred: {args.pred} ({len(pred_records)} records)\n")
    header = f"{'task':<18}{'gold':>6}{'pred':>6}{'tp':>5}{'P':>8}{'R':>8}{'F1':>8}"
    print(header)
    print("-" * len(header))
    for name, gold, pred in tasks:
        tp, n_gold, n_pred, p, r, f1 = prf(gold, pred)
        print(f"{name:<18}{n_gold:>6}{n_pred:>6}{tp:>5}{p:>8.3f}{r:>8.3f}{f1:>8.3f}")

    # Per-type detection breakdown, useful when one or two types dominate the errors.
    gold_det = detection_set(gold_records)
    pred_det = detection_set(pred_records)
    types = sorted({etype for _, etype in gold_det | pred_det})
    if types:
        print("\nper-type detection (gold / pred / tp / F1):")
        for etype in types:
            g = {key for key in gold_det if key[1] == etype}
            p = {key for key in pred_det if key[1] == etype}
            tp, _, _, _, _, f1 = prf(g, p)
            print(f"  {etype:<22}{len(g):>4}{len(p):>6}{tp:>4}{f1:>8.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
