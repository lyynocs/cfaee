#!/usr/bin/env python3
"""Deterministic title-rule baseline for CFAEE.

This is a floor, not a benchmark: it maps announcement-title keywords to one event type
per announcement. It exists so that the dataset ships with a reproducible number from
day one and so contributors can see how much room there is.

Usage:
    python scripts/baseline.py --data data/dev.sample.jsonl
"""

from __future__ import annotations

import argparse
import re
import sys

from common import load_jsonl
from evaluate import detection_set, prf

# Ordered: the first matching rule wins. More specific rules must come first.
RULES = [
    ("correction", r"更正"),
    ("clarification", r"澄清"),
    ("delisting_risk", r"退市风险|终止上市"),
    ("trading_halt", r"停牌|复牌"),
    ("performance_express", r"业绩快报"),
    ("performance_forecast", r"业绩预告|业绩预增|业绩预减|业绩扭亏"),
    ("major_contract", r"重大合同|中标|签订.*合同"),
    ("buyback", r"回购"),
    ("shareholder_change", r"减持|增持"),
    ("regulatory", r"问询函|关注函|监管函|行政处罚|立案调查"),
    ("dividend", r"利润分配|分红|派息"),
    ("guarantee", r"担保"),
    ("management_change", r"辞职|聘任|选举|董事长|总经理|董事会秘书"),
    ("related_party", r"关联交易"),
    ("restructuring", r"重大资产重组"),
    ("ma", r"收购"),
    ("investment", r"对外投资|增资"),
    ("refinancing", r"非公开发行|可转债|配股|向特定对象发行"),
    ("equity_incentive", r"股权激励|限制性股票"),
    ("equity_transfer", r"股权转让|协议转让"),
    ("fund_use_change", r"募集资金"),
    ("periodic_report", r"年度报告|半年度报告|季度报告"),
    ("commitment", r"承诺"),
]

COMPILED = [(etype, re.compile(pattern)) for etype, pattern in RULES]


def predict(title: str) -> str:
    for etype, pattern in COMPILED:
        if pattern.search(title):
            return etype
    return "other"


def main() -> int:
    parser = argparse.ArgumentParser(description="Rule baseline for CFAEE event types.")
    parser.add_argument("--data", nargs="+", required=True, help="Gold JSONL file(s)")
    args = parser.parse_args()

    gold_records = []
    pred_records = []
    for path in args.data:
        records = load_jsonl(path)
        gold_records.extend(records)
        for rec in records:
            pred = dict(rec)
            title = rec.get("source", {}).get("title", "")
            pred["events"] = [{"event_id": "e1", "type": predict(title),
                               "trigger": title[:30], "arguments": {"subject": [
                                   {"text": rec.get("source", {}).get("company", "?"),
                                    "normalized": rec.get("source", {}).get("stock_code")}]}}]
            pred["relations"] = []
            pred_records.append(pred)

    gold = detection_set(gold_records)
    pred = detection_set(pred_records)
    tp, n_gold, n_pred, p, r, f1 = prf(gold, pred)

    print(f"rule baseline on {len(gold_records)} record(s)")
    print(f"  gold events : {n_gold}")
    print(f"  predicted   : {n_pred}")
    print(f"  tp          : {tp}")
    print(f"  P / R / F1  : {p:.3f} / {r:.3f} / {f1:.3f}")

    exact = sum(
        1
        for g, p_rec in zip(gold_records, pred_records)
        if {ev["type"] for ev in g["events"]} == {ev["type"] for ev in p_rec["events"]}
    )
    print(f"  exact type-set match: {exact}/{len(gold_records)}")
    print("\nNote: title rules cannot extract arguments or relations; use the numbers as a floor.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
