#!/usr/bin/env python3
"""Build the 30-announcement trial annotation package.

Reads data/pilot/candidates.tsv + fetched texts, draws a small stratified trial set
(3-4 per pilot category), and writes:

  data/pilot/trial/
  ├── trial_candidates.tsv     # the 30 selected records (with text paths)
  ├── labelstudio_tasks.json   # Label Studio import tasks (text truncated to 20k chars)
  ├── labeling_config.xml      # matching Label Studio labeling config
  ├── annotation_sheet.csv     # spreadsheet fallback (UTF-8 with BOM for Excel)
  └── README.md                # how to run the trial, what to record

The `predicted_type` field is a title-rule guess, NOT gold. Trial annotators must
override it whenever the body says otherwise.

Usage:
    python scripts/make_trial_package.py --pilot data/pilot --out data/pilot/trial
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from baseline import predict as predict_type

QUOTAS = {
    "performance": 4,
    "contract": 4,
    "buyback_equity": 4,
    "dividend_finance": 4,
    "ma_restructuring": 3,
    "regulatory": 3,
    "misc": 4,
    "relation": 4,
}

TRUNCATE = 20_000

EVENT_TYPES = [
    "performance_forecast", "performance_express", "periodic_report", "major_contract",
    "investment", "ma", "restructuring", "equity_transfer", "shareholder_change",
    "buyback", "equity_incentive", "dividend", "refinancing", "guarantee", "litigation",
    "regulatory", "management_change", "trading_halt", "delisting_risk", "clarification",
    "correction", "related_party", "fund_use_change", "commitment", "other",
]

SHEET_FIELDS = [
    "announcement_id", "category", "split", "date", "stock_code", "company", "title",
    "text_path", "event_type", "trigger", "subject", "counterparty", "amount", "ratio",
    "report_period", "direction", "reason", "content", "relation_type", "relation_target",
    "notes", "minutes",
]


def load_rows(pilot: Path):
    with open(pilot / "candidates.tsv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def pick(rows, texts, seed: int):
    by_cat = defaultdict(list)
    for row in rows:
        if row["announcement_id"] in texts:
            by_cat[row["category"]].append(row)

    rng = random.Random(seed)
    selected, shortfall = [], 0
    for category, quota in QUOTAS.items():
        pool = by_cat.get(category, [])
        rng.shuffle(pool)
        take = pool[:quota]
        selected.extend(take)
        shortfall += quota - len(take)

    if shortfall:
        chosen = {r["announcement_id"] for r in selected}
        spare = [r for r in rows if r["announcement_id"] in texts and r["announcement_id"] not in chosen]
        rng.shuffle(spare)
        selected.extend(spare[:shortfall])

    selected.sort(key=lambda r: (r["category"], r["date"], r["announcement_id"]))
    return selected


def labeling_config() -> str:
    choices = "\n".join(f'    <Choice value="{t}"/>' for t in EVENT_TYPES)
    return f"""<View>
  <Header value="CFAEE pilot trial — 公告事件抽取"/>
  <Text name="title" value="$title"/>
  <Text name="meta" value="ID: $announcement_id | $exchange | $date | pilot category: $category"/>
  <Text name="hint" value="标题规则猜测：$predicted_type（仅供参考，以正文为准；可多事件）"/>
  <Text name="text" value="$text" granularity="word"/>

  <Choices name="doc_type" toName="text" choice="single" required="true">
{choices}
  </Choices>

  <TextArea name="events_json" toName="text" rows="8"
    placeholder='[{{"event_id":"e1","type":"performance_forecast","trigger":"业绩预告","arguments":{{"subject":[{{"text":"…","normalized":"600001"}}]}}}}]'/>
  <TextArea name="relations_json" toName="text" rows="3"
    placeholder='[{{"type":"corrects","from_event":"e1","target_announcement_id":"…"}}]'/>
  <TextArea name="notes" toName="text" rows="2" placeholder="歧义、弃标原因、截断影响"/>
</View>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the 30-doc trial package.")
    parser.add_argument("--pilot", default="data/pilot")
    parser.add_argument("--out", default="data/pilot/trial")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    pilot = Path(args.pilot)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = load_rows(pilot)
    texts = {p.stem: p for p in (pilot / "texts").glob("*.txt")}
    selected = pick(rows, texts, args.seed)
    print(f"selected {len(selected)} docs from {len(texts)} with text")

    # trial_candidates.tsv
    fields = ["announcement_id", "exchange", "stock_code", "company", "title", "date",
              "category", "split", "text_path", "predicted_type", "full_length", "truncated"]
    with open(out / "trial_candidates.tsv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in selected:
            text = (texts[row["announcement_id"]]).read_text(encoding="utf-8", errors="ignore")
            writer.writerow({
                **{k: row.get(k, "") for k in fields if k in row},
                "text_path": str(texts[row["announcement_id"]]),
                "predicted_type": predict_type(row["title"]),
                "full_length": len(text),
                "truncated": "yes" if len(text) > TRUNCATE else "no",
            })

    # labelstudio_tasks.json
    tasks = []
    for row in selected:
        text = (texts[row["announcement_id"]]).read_text(encoding="utf-8", errors="ignore")
        truncated = len(text) > TRUNCATE
        tasks.append({
            "data": {
                "announcement_id": row["announcement_id"],
                "exchange": row["exchange"],
                "stock_code": row["stock_code"],
                "company": row["company"],
                "title": row["title"],
                "date": row["date"],
                "category": row["category"],
                "predicted_type": predict_type(row["title"]),
                "text": text[:TRUNCATE],
                "truncated": "yes" if truncated else "no",
            }
        })
    (out / "labelstudio_tasks.json").write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # annotation_sheet.csv (one row per document; duplicate rows for multi-event docs)
    with open(out / "annotation_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SHEET_FIELDS)
        writer.writeheader()
        for row in selected:
            writer.writerow({
                "announcement_id": row["announcement_id"],
                "category": row["category"],
                "split": row["split"],
                "date": row["date"],
                "stock_code": row["stock_code"],
                "company": row["company"],
                "title": row["title"],
                "text_path": str(texts[row["announcement_id"]]),
            })

    (out / "labeling_config.xml").write_text(labeling_config(), encoding="utf-8")

    # README
    cat_counts = Counter(r["category"] for r in selected)
    lengths = sorted(len(texts[r["announcement_id"]].read_text(encoding="utf-8").encode("utf-8"))
                     for r in selected)
    readme = f"""# CFAEE 30 篇试标包

生成时间：2026-12-10 ｜ 抽样种子：{args.seed}

## 内容

| 文件 | 用途 |
|---|---|
| `trial_candidates.tsv` | 30 条候选：ID、类别、标题、正文路径、标题规则猜测、长度、是否截断 |
| `labelstudio_tasks.json` | Label Studio 导入文件（正文截断到 {TRUNCATE:,} 字符） |
| `labeling_config.xml` | 与 tasks 对应的 Label Studio 标注配置 |
| `annotation_sheet.csv` | Excel 备用表（UTF-8 BOM，一篇文章一行，多事件可复制行） |

类别分布：{dict(sorted(cat_counts.items()))}

正文长度（字节）：中位 {int(statistics.median(lengths))}，最大 {max(lengths)}；
截断阈值 {TRUNCATE:,} 字符，`trial_candidates.tsv` 的 `truncated` 列标出。

## Label Studio 用法

1. 新建项目 → Labeling Setup → 粘贴 `labeling_config.xml`；
2. Import → 上传 `labelstudio_tasks.json`；
3. 每篇先看标题和 `predicted_type`（标题规则猜测），**以正文为准**；
4. 事件写在 `events_json`，关系写在 `relations_json`，字段严格按
   `schema/event_schema.json`；
5. 每篇在 `notes` 记：歧义点、弃标原因、是否因截断看不到关键信息。

## Excel 用法

`annotation_sheet.csv` 一行一篇；一篇多个事件就复制该行、改 `event_type` 等列。
`text_path` 指向本地正文（`data/pilot/texts/…`）。金额/比例/报告期按
`guidelines/annotation_guideline_v0.1.md` 归一化。

## 试标要记录的三件事

1. **单篇耗时**（分钟）——填 `minutes` 列；
2. **歧义/弃标**——`notes` 写清是哪条规则不够用；
3. **10 篇双标**：间隔至少一天重标 10 篇，算类型 kappa（目标 ≥ 0.70）。

## 门槛（不过就改规范，不扩量）

| 指标 | 门槛 |
|---|---|
| 类型覆盖 | 25 类中 ≥ 20 类出现 |
| 无法确定类型 | < 15% |
| 单篇耗时（截断后） | ≤ 3 分钟 |
| 类型 kappa | ≥ 0.70 |
| 论元 F1（双标） | ≥ 0.80 |

## 注意

- `predicted_type` 是标题规则输出，**不是金标**，只用来加速；
- 正文截断到 {TRUNCATE:,} 字符，长文档只看前 20k；如果关键信息在后面，记进 `notes`；
- 不要在试标中修改 schema；发现不够用，先记录，试标结束后统一改 v0.2。
"""
    (out / "README.md").write_text(readme, encoding="utf-8")

    print(f"wrote package to {out}")
    print("category counts:", dict(cat_counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
