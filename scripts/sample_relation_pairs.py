#!/usr/bin/env python3
"""Find (original, follow-up) announcement pairs for relation annotation.

Scans the local exchange archive for follow-up announcements (progress / correction /
supplement / reply) that have an earlier announcement of the same underlying event in
the same stock, so both ends of a relation exist locally.

Outputs:
    data/pilot/relations/pairs.tsv
    data/pilot/relations/candidates.tsv   (same schema as data/pilot/candidates.tsv)
    data/pilot/relations/README.md

Usage:
    set ANN_DATA_ROOT=D:\\ann_data
    python scripts/sample_relation_pairs.py --start 20250101 --end 20260630
"""

from __future__ import annotations

import argparse
import csv
import os
import random
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

BASE_PATTERNS = [
    ("performance_forecast", r"业绩预告"),
    ("periodic_report", r"年度报告|半年度报告|季度报告"),
    ("buyback", r"回购"),
    ("shareholder_change", r"减持|增持"),
    ("major_contract", r"重大合同|中标"),
    ("restructuring", r"重组"),
    ("ma", r"收购"),
    ("guarantee", r"担保"),
    ("refinancing", r"可转债|向特定对象发行|非公开发行|配股"),
    ("equity_incentive", r"股权激励|限制性股票"),
    ("dividend", r"利润分配|分红"),
    ("equity_transfer", r"股权转让"),
    ("regulatory", r"问询函|关注函|监管函"),
]

FOLLOWUP_PATTERNS = [
    ("progress_of", r"进展"),
    ("corrects", r"更正|修正"),
    ("supplements", r"补充公告|补充说明|补充更正"),
    ("replies_to", r"回复.*(问询|关注|监管)|问询.*回复"),
]

FOLLOWUP_TYPES = {name for name, _ in FOLLOWUP_PATTERNS}
FOLLOWUP_RE = re.compile("|".join(f"(?:{p})" for _, p in FOLLOWUP_PATTERNS))


def base_type(title: str) -> str | None:
    for name, pattern in BASE_PATTERNS:
        if re.search(pattern, title):
            return name
    return None


def followup_type(title: str) -> str | None:
    for name, pattern in FOLLOWUP_PATTERNS:
        if re.search(pattern, title):
            return name
    return None


def load_rows(root: Path, start: str, end: str):
    rows = []
    for exchange in ("sse", "szse"):
        folder = root / exchange
        files = sorted(folder.glob("*.parquet"))
        picked = [p for p in files if start <= p.stem <= end]
        print(f"{exchange}: {len(picked)} partitions")
        for path in picked:
            df = pd.read_parquet(path)
            for rec in df.to_dict("records"):
                title = rec.get("title")
                if not isinstance(title, str) or not title.strip():
                    continue
                code = str(rec.get("code")).strip()
                if code.isdigit() and len(code) < 6:
                    code = code.zfill(6)
                ann_id = rec.get("ann_id")
                pdf = rec.get("pdf")
                if not ann_id or not isinstance(pdf, str) or not pdf.startswith("http"):
                    continue
                day = str(rec.get("ann_date", ""))[:10]
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
                    continue
                rows.append({
                    "announcement_id": f"{exchange.upper()}-{ann_id}",
                    "exchange": exchange.upper(),
                    "stock_code": code,
                    "company": str(rec.get("name", "")).strip(),
                    "title": title.strip(),
                    "date": day,
                    "pdf_url": pdf.strip(),
                    "local_type": str(rec.get("type", "")).strip(),
                })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Sample relation pairs from local archive.")
    parser.add_argument("--ann-root", default=os.environ.get("ANN_DATA_ROOT"))
    parser.add_argument("--start", default="20250101")
    parser.add_argument("--end", default="20260630")
    parser.add_argument("--out", default="data/pilot/relations")
    parser.add_argument("--pairs", type=int, default=12)
    args = parser.parse_args()

    if not args.ann_root:
        print("error: --ann-root or ANN_DATA_ROOT required", file=sys.stderr)
        return 2

    rows = load_rows(Path(args.ann_root), args.start, args.end)
    random.Random(42).shuffle(rows)
    print("rows:", len(rows))

    by_stock = defaultdict(list)
    for row in rows:
        by_stock[row["stock_code"]].append(row)
    for items in by_stock.values():
        items.sort(key=lambda r: r["date"])

    pairs = []
    used_originals = set()
    for row in rows:
        ftype = followup_type(row["title"])
        if not ftype:
            continue
        btype = base_type(row["title"])
        if not btype:
            continue
        cutoff = date.fromisoformat(row["date"]) - timedelta(days=540)
        candidates = [
            r for r in by_stock[row["stock_code"]]
            if r["date"] < row["date"]
            and date.fromisoformat(r["date"]) >= cutoff
            and base_type(r["title"]) == btype
            and not followup_type(r["title"])
        ]
        if not candidates:
            continue
        candidates.sort(key=lambda r: r["date"], reverse=True)
        original = candidates[0]
        if original["announcement_id"] in used_originals:
            continue
        used_originals.add(original["announcement_id"])
        pairs.append({
            "pair_id": f"P{len(pairs) + 1:03d}",
            "relation_type": ftype,
            "base_type": btype,
            "followup_id": row["announcement_id"],
            "original_id": original["announcement_id"],
            "followup_title": row["title"],
            "original_title": original["title"],
            "followup_date": row["date"],
            "original_date": original["date"],
            "stock_code": row["stock_code"],
            "exchange": row["exchange"],
            "_followup": row,
            "_original": original,
        })

    # take up to N pairs, keeping type diversity
    by_type = defaultdict(list)
    for p in pairs:
        by_type[p["relation_type"]].append(p)
    selected = []
    quotas = {"progress_of": 6, "corrects": 3, "supplements": 2, "replies_to": 2}
    for rtype, quota in quotas.items():
        selected.extend(by_type.get(rtype, [])[:quota])
    if len(selected) < args.pairs:
        chosen = {p["pair_id"] for p in selected}
        selected.extend([p for p in pairs if p["pair_id"] not in chosen][: args.pairs - len(selected)])
    selected = selected[: args.pairs]

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "pairs.tsv", "w", encoding="utf-8", newline="") as f:
        fields = ["pair_id", "relation_type", "base_type", "followup_id", "original_id",
                  "followup_date", "original_date", "stock_code", "exchange",
                  "followup_title", "original_title"]
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for p in selected:
            w.writerow({k: p[k] for k in fields})

    cand_fields = ["announcement_id", "exchange", "stock_code", "company", "title",
                   "date", "local_type", "pdf_url", "category", "split"]
    with open(out / "candidates.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cand_fields, delimiter="\t")
        w.writeheader()
        seen = set()
        for p in selected:
            for key in ("_followup", "_original"):
                r = p[key]
                if r["announcement_id"] in seen:
                    continue
                seen.add(r["announcement_id"])
                w.writerow({
                    **{k: r.get(k, "") for k in cand_fields},
                    "category": "relation",
                    "split": "dev",
                })

    readme = f"""# 关系样本（{len(selected)} 对）

每对 = 原公告 + 跟进公告（进展/更正/补充/回复）。`pairs.tsv` 是配对关系，
`candidates.tsv` 是两端的公告（可直接喂 `scripts/fetch_pdf_text.py`）。

## 标什么

只标**跟进公告**（`followup_id`）的事件和关系；原公告只作为 `target_announcement_id`
的参照，不需要重复标。

关系类型按 `pairs.tsv` 的 `relation_type`：
- `progress_of`：进展公告；
- `corrects`：更正公告；
- `supplements`：补充公告；
- `replies_to`：问询回复。

`target_announcement_id` 填 `original_id`（本数据集内，直接用 `交易所-公告ID`）。

## 预期

- 12 对左右，覆盖 4 种关系；
- 每篇跟进公告至少 1 个事件 + 1 条关系；
- 关系目标必须能在本批里找到，保证可评测。
"""
    (out / "README.md").write_text(readme, encoding="utf-8")

    from collections import Counter
    print("pairs:", len(selected), "types:", dict(Counter(p["relation_type"] for p in selected)))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
