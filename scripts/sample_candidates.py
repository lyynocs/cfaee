#!/usr/bin/env python3
"""Stratified sampling of announcement candidates from local exchange archives.

Reads the per-day parquet partitions produced by the exchange crawlers
(``D:\\ann_data\\{sse,szse}\\YYYYMMDD.parquet`` by default), assigns each announcement
to a coarse category using title rules, and draws a quota-based sample suitable for the
200-announcement pilot (see docs/pilot_plan.md).

The local archive contains metadata only (title, type, PDF URL, announcement id) — no full
text. Use scripts/fetch_pdf_text.py afterwards to obtain and verify the text.

Usage:
    set ANN_DATA_ROOT=D:\\ann_data
    python scripts/sample_candidates.py --start 20250101 --end 20260630 --total 200 \
        --out data/pilot
"""

from __future__ import annotations

import argparse
import csv
import os
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

# (category, quota, regex). Order is priority: the first match wins.
CATEGORIES = [
    ("relation", 20, r"更正|补充公告|回复.*(问询|关注|监管)|进展公告"),
    ("performance", 30, r"业绩预告|业绩快报|业绩预增|业绩预减|业绩扭亏|年度报告|半年度报告|季度报告"),
    ("contract", 25, r"重大合同|中标|签订.*合同|框架协议"),
    ("buyback_equity", 30, r"回购|减持|增持|股权激励|限制性股票"),
    ("dividend_finance", 25, r"利润分配|分红|派息|非公开发行|可转债|配股|向特定对象发行|担保"),
    ("ma_restructuring", 25, r"收购|重大资产重组|股权转让|协议转让"),
    ("regulatory", 20, r"问询函|关注函|监管函|行政处罚|立案|诉讼|仲裁"),
    ("misc", 25, r"辞职|聘任|选举|停牌|复牌|退市|澄清|变更"),
]

# Procedural announcements that carry no extraction value for v0.1.
EXCLUDE = re.compile(r"股东大会|说明会|投资者关系|路演|网上交流|提示性公告$")


def load_rows(ann_root: Path, start: str, end: str):
    rows = []
    for exchange in ("sse", "szse"):
        folder = ann_root / exchange
        if not folder.is_dir():
            print(f"warning: {folder} not found, skipped")
            continue
        files = sorted(folder.glob("*.parquet"))
        picked = [p for p in files if start <= p.stem <= end]
        print(f"{exchange}: {len(picked)} daily partitions in [{start}, {end}]")
        for i, path in enumerate(picked, 1):
            df = pd.read_parquet(path)
            for rec in df.to_dict("records"):
                rec["_exchange"] = exchange
                rows.append(rec)
            if i % 100 == 0:
                print(f"  {exchange}: {i}/{len(picked)}")
    return rows


def normalise(row) -> dict | None:
    title = row.get("title")
    pdf = row.get("pdf")
    code = row.get("code")
    ann_id = row.get("ann_id")
    if not isinstance(title, str) or not title.strip():
        return None
    if not isinstance(pdf, str) or not pdf.startswith("http"):
        return None
    if ann_id is None or str(ann_id).strip() in ("", "nan"):
        return None
    code_str = str(code).strip()
    if code_str.isdigit() and len(code_str) < 6:
        code_str = code_str.zfill(6)
    date = str(row.get("ann_date", ""))[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        return None
    exchange = row["_exchange"]
    announcement_id = f"{exchange.upper()}-{ann_id}"
    return {
        "announcement_id": announcement_id,
        "exchange": exchange.upper(),
        "stock_code": code_str,
        "company": str(row.get("name", "")).strip(),
        "title": title.strip(),
        "date": date,
        "local_type": str(row.get("type", "")).strip(),
        "pdf_url": pdf.strip(),
    }


def categorise(title: str) -> str:
    for name, _, pattern in CATEGORIES:
        if re.search(pattern, title):
            return name
    return "other"


def main() -> int:
    parser = argparse.ArgumentParser(description="Stratified announcement sampling.")
    parser.add_argument("--ann-root", default=os.environ.get("ANN_DATA_ROOT"),
                        help="Root of the announcement archive (default: $ANN_DATA_ROOT)")
    parser.add_argument("--start", default="20250101", help="YYYYMMDD, inclusive")
    parser.add_argument("--end", default="20260630", help="YYYYMMDD, inclusive")
    parser.add_argument("--total", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/pilot")
    parser.add_argument("--dev-ratio", type=float, default=0.25)
    args = parser.parse_args()

    if not args.ann_root:
        print("error: --ann-root or ANN_DATA_ROOT is required", file=sys.stderr)
        return 2
    ann_root = Path(args.ann_root)
    if not ann_root.is_dir():
        print(f"error: {ann_root} is not a directory", file=sys.stderr)
        return 2

    rows = load_rows(ann_root, args.start, args.end)
    print(f"raw rows: {len(rows)}")

    records, seen = [], set()
    for row in rows:
        rec = normalise(row)
        if rec is None:
            continue
        if EXCLUDE.search(rec["title"]):
            continue
        key = (rec["exchange"], rec["announcement_id"])
        if key in seen:
            continue
        seen.add(key)
        rec["category"] = categorise(rec["title"])
        records.append(rec)

    print(f"eligible rows after cleaning: {len(records)}")
    pool = Counter(r["category"] for r in records)
    print("pool by category:", dict(pool))

    rng = random.Random(args.seed)
    by_category = defaultdict(list)
    for rec in records:
        by_category[rec["category"]].append(rec)
    for items in by_category.values():
        rng.shuffle(items)

    selected, deficit = [], 0
    for name, quota, _ in CATEGORIES:
        take = by_category[name][:quota]
        selected.extend(take)
        if len(take) < quota:
            deficit += quota - len(take)
    if deficit:
        chosen = {r["announcement_id"] for r in selected}
        remaining = [r for r in records if r["announcement_id"] not in chosen]
        rng.shuffle(remaining)
        selected.extend(remaining[:deficit])
        print(f"filled {deficit} shortfall slot(s) from remaining pool")

    # If total is larger than the sum of quotas, trim/extend to the requested total.
    rng.shuffle(selected)
    if len(selected) > args.total:
        selected = selected[:args.total]
    elif len(selected) < args.total:
        print(f"warning: only {len(selected)} records available, requested {args.total}")

    n_dev = max(1, int(round(len(selected) * args.dev_ratio)))
    for i, rec in enumerate(selected):
        rec["split"] = "dev" if i < n_dev else "train"

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = ["announcement_id", "exchange", "stock_code", "company", "title",
              "date", "local_type", "pdf_url", "category", "split"]
    tsv_path = out_dir / "candidates.tsv"
    with open(tsv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for rec in selected:
            writer.writerow({k: rec.get(k, "") for k in fields})

    # Markdown report
    cat_counts = Counter(r["category"] for r in selected)
    ex_counts = Counter(r["exchange"] for r in selected)
    month_counts = Counter(r["date"][:7] for r in selected)
    lines = [
        "# Pilot sampling report",
        "",
        f"- range: {args.start} — {args.end}",
        f"- seed: {args.seed}",
        f"- eligible records: {len(records)}",
        f"- sampled: {len(selected)}",
        f"- splits: train={len(selected) - n_dev}, dev={n_dev}",
        "",
        "## By category",
        "",
        "| category | quota | pool | sampled |",
        "|---|---|---|---|",
    ]
    quota_map = {name: quota for name, quota, _ in CATEGORIES}
    for name, quota, _ in CATEGORIES:
        lines.append(f"| {name} | {quota} | {pool.get(name, 0)} | {cat_counts.get(name, 0)} |")
    lines += [
        "",
        "## By exchange",
        "",
        *[f"- {k}: {v}" for k, v in sorted(ex_counts.items())],
        "",
        "## By month",
        "",
        *[f"- {k}: {v}" for k, v in sorted(month_counts.items())],
        "",
        "## Notes",
        "",
        "- `category` is a coarse pilot stratum from title rules, not the final CFAEE event type.",
        "- Text is not in the archive: run `scripts/fetch_pdf_text.py` before annotating.",
        "- `announcement_id` is prefixed with the exchange to guarantee uniqueness.",
    ]
    (out_dir / "sampling_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nwrote {tsv_path} and {out_dir / 'sampling_report.md'}")
    print("category counts:", dict(cat_counts))
    print("split counts:", dict(Counter(r["split"] for r in selected)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
