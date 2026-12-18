#!/usr/bin/env python3
"""Build the batch annotation package for the remaining pilot announcements.

Reads data/pilot/candidates.tsv + texts and excludes announcements already annotated
(ids taken from a Label Studio JSON export), then writes:

    data/pilot/batch1/labelstudio_tasks.json
    data/pilot/batch1/labeling_config.xml
    data/pilot/batch1/README.md

Usage:
    python scripts/make_batch_package.py --annotated D:\\...\\project3_annotations.json
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPE_DEFS = json.loads((ROOT / "schema" / "event_types.json").read_text(encoding="utf-8"))["event_types"]
EVENT_TYPES = list(TYPE_DEFS)
TRUNCATE = 20_000

from baseline import predict as predict_type


def labeling_config() -> str:
    choices = "\n".join(
        f'    <Choice value="{t}" alias="{TYPE_DEFS[t]["zh"]}" html="{TYPE_DEFS[t]["zh"]}"/>'
        for t in EVENT_TYPES
    )
    return f"""<View>
  <Header value="CFAEE 试标（第二批）— 公告事件抽取"/>
  <Text name="title" value="$title"/>
  <Text name="meta" value="ID: $announcement_id | $exchange | $date | 类别: $category"/>
  <Text name="hint" value="标题规则猜测：$predicted_type（仅供参考，以正文为准；可多事件）"/>
  <Text name="text" value="$text" granularity="word"/>

  <Choices name="doc_type" toName="text" choice="single" required="true">
{choices}
  </Choices>

  <TextArea name="events_json" toName="text" rows="8"
    placeholder='[{{"event_id":"e1","type":"buyback","trigger":"回购","arguments":{{"subject":[{{"text":"…","normalized":"600001"}}]}}}}]'/>
  <TextArea name="relations_json" toName="text" rows="3"
    placeholder='[{{"type":"progress_of","from_event":"e1","target_announcement_id":"…"}}]'/>
  <TextArea name="notes" toName="text" rows="2" placeholder="歧义、弃标原因、截断影响、耗时"/>
</View>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", default="data/pilot")
    parser.add_argument("--annotated", required=True, help="Label Studio JSON export with done ids")
    parser.add_argument("--out", default="data/pilot/batch1")
    args = parser.parse_args()

    pilot = Path(args.pilot)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    done = {t["data"]["announcement_id"] for t in json.loads(Path(args.annotated).read_text(encoding="utf-8"))}
    texts = {p.stem: p for p in (pilot / "texts").glob("*.txt")}
    with open(pilot / "candidates.tsv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    tasks = []
    for row in rows:
        aid = row["announcement_id"]
        if aid in done or aid not in texts:
            continue
        text = texts[aid].read_text(encoding="utf-8", errors="ignore")
        tasks.append({
            "data": {
                "announcement_id": aid,
                "exchange": row["exchange"],
                "stock_code": row["stock_code"],
                "company": row["company"],
                "title": row["title"],
                "date": row["date"],
                "category": row["category"],
                "predicted_type": predict_type(row["title"]),
                "text": text[:TRUNCATE],
                "truncated": "yes" if len(text) > TRUNCATE else "no",
            }
        })

    (out / "labelstudio_tasks.json").write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "labeling_config.xml").write_text(labeling_config(), encoding="utf-8")

    readme = f"""# CFAEE 试标（第二批：{len(tasks)} 篇）

排除已标注的 {len(done)} 篇后，剩余有正文的 {len(tasks)} 篇。

| 文件 | 用途 |
|---|---|
| `labelstudio_tasks.json` | Label Studio 导入任务（正文截断 {TRUNCATE:,} 字符） |
| `labeling_config.xml` | 标注配置（25 类中文下拉 + 事件/关系 JSON + notes） |

## 规则

- `doc_type`：本篇主事件类型；
- `events_json`：事件数组，`type` 用英文 ID，`arguments` 按 schema；
- `relations_json`：有更正/补充/回复/进展/终止就写，目标填数据集 ID 或交易所公告编号；
- `notes`：歧义、截断、**耗时**（`耗时: X min`）。

完整规则见 `guidelines/annotation_guideline_v0.1.md` 与 `docs/annotation_cheatsheet`（本地）。
"""
    (out / "README.md").write_text(readme, encoding="utf-8")
    print(f"excluded {len(done)} annotated; wrote {len(tasks)} tasks to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
