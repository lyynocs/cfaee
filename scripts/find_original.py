#!/usr/bin/env python3
"""Look up the dataset announcement_id of an earlier announcement referenced by a follow-up.

The local exchange archive has no 公告编号 field, so lookup is by stock + title keywords
and date. Relations may also cite the 公告编号 directly (allowed since schema 0.2).

Usage:
    set ANN_DATA_ROOT=D:\\ann_data
    python scripts/find_original.py --stock 300402 --keywords 中标 关联交易 --before 2025-04-03
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ann-root", default=os.environ.get("ANN_DATA_ROOT"))
    ap.add_argument("--stock", required=True)
    ap.add_argument("--keywords", nargs="+", required=True)
    ap.add_argument("--before", required=True, help="YYYY-MM-DD (inclusive; announcements on or before this date)")
    ap.add_argument("--days", type=int, default=540)
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--any", action="store_true", help="match ANY keyword instead of ALL")
    args = ap.parse_args()

    if not args.ann_root:
        print("error: --ann-root or ANN_DATA_ROOT required", file=sys.stderr)
        return 2
    root = Path(args.ann_root)
    end = date.fromisoformat(args.before)
    start = end - timedelta(days=args.days)
    code = args.stock.zfill(6)

    hits = []
    for exchange in ("sse", "szse"):
        folder = root / exchange
        for p in sorted(folder.glob("*.parquet")):
            if not (start <= date.fromisoformat(f"{p.stem[:4]}-{p.stem[4:6]}-{p.stem[6:]}") <= end):
                continue
            df = pd.read_parquet(p)
            if "code" not in df.columns:
                continue
            sub = df[df["code"].astype(str).str.zfill(6) == code]
            for rec in sub.to_dict("records"):
                title = str(rec.get("title", ""))
                if (any(k in title for k in args.keywords) if args.any else all(k in title for k in args.keywords)):
                    hits.append({
                        "date": str(rec.get("ann_date", ""))[:10],
                        "id": f"{exchange.upper()}-{rec.get('ann_id')}",
                        "title": title,
                        "pdf": rec.get("pdf", ""),
                    })

    hits.sort(key=lambda h: h["date"], reverse=True)
    print(f"{len(hits)} hit(s) for stock={code} keywords={args.keywords} in [{start}, {end})")
    for h in hits[: args.limit]:
        print(f"{h['date']}  {h['id']}  {h['title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
