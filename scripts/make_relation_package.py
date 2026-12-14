#!/usr/bin/env python3
"""Build the relation annotation package (12 follow-up announcements).

Only the follow-up announcement is annotated; the original announcement is referenced
through `target_announcement_id` and shown as context in the task.

Outputs (data/pilot/relations/trial/):
    labelstudio_tasks.json   (contains truncated text, gitignored)
    labeling_config.xml
    README.md

Usage:
    python scripts/make_relation_package.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPE_DEFS = json.loads((ROOT / "schema" / "event_types.json").read_text(encoding="utf-8"))["event_types"]
EVENT_TYPES = list(TYPE_DEFS)
TRUNCATE = 20_000

REL = ROOT / "data" / "pilot" / "relations"
OUT = REL / "trial"


def load_tsv(path: Path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def labeling_config() -> str:
    choices = "\n".join(
        f'    <Choice value="{t}" alias="{TYPE_DEFS[t]["zh"]}" html="{TYPE_DEFS[t]["zh"]}"/>'
        for t in EVENT_TYPES
    )
    return f"""<View>
  <Header value="CFAEE 关系试标 — 原公告 + 跟进公告"/>
  <Text name="title" value="$title"/>
  <Text name="meta" value="ID: $announcement_id | $exchange | $date | 关系: $relation_type"/>
  <Text name="pair" value="$pair_info"/>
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
    pairs = load_tsv(REL / "pairs.tsv")
    candidates = {r["announcement_id"]: r for r in load_tsv(REL / "candidates.tsv")}
    OUT.mkdir(parents=True, exist_ok=True)

    tasks = []
    for pair in pairs:
        aid = pair["followup_id"]
        row = candidates[aid]
        text_path = REL / "texts" / f"{aid}.txt"
        if not text_path.exists():
            print(f"warning: missing text for {aid}, skipped")
            continue
        text = text_path.read_text(encoding="utf-8", errors="ignore")
        pair_info = (
            f"关系: {pair['relation_type']} | 原公告: {pair['original_id']} "
            f"（{pair['original_date']}）{pair['original_title']} | "
            f"标注时 target_announcement_id 填 {pair['original_id']}"
        )
        tasks.append({
            "data": {
                "announcement_id": aid,
                "exchange": row["exchange"],
                "stock_code": row["stock_code"],
                "company": row["company"],
                "title": row["title"],
                "date": row["date"],
                "category": "relation",
                "predicted_type": pair["base_type"],
                "relation_type": pair["relation_type"],
                "pair_id": pair["pair_id"],
                "original_id": pair["original_id"],
                "original_title": pair["original_title"],
                "original_date": pair["original_date"],
                "pair_info": pair_info,
                "text": text[:TRUNCATE],
                "truncated": "yes" if len(text) > TRUNCATE else "no",
            }
        })

    (OUT / "labelstudio_tasks.json").write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "labeling_config.xml").write_text(labeling_config(), encoding="utf-8")

    readme = f"""# 关系试标包（{len(tasks)} 篇跟进公告）

数据来自 `pairs.tsv`；只标注**跟进公告**，原公告只作为 `target_announcement_id` 参照。

| 文件 | 用途 |
|---|---|
| `labelstudio_tasks.json` | Label Studio 导入任务（正文截断 {TRUNCATE:,} 字符） |
| `labeling_config.xml` | 标注配置：25 类下拉 + 事件/关系 JSON + notes |

## 标注规则

1. 每篇先标**跟进公告本身的事件**（如回购进展 → `buyback`）；
2. 在 `relations_json` 里写：
   ```json
   [{{"type": "progress_of", "from_event": "e1", "target_announcement_id": "原公告 ID"}}]
   ```
   类型按 `pairs.tsv` 的 `relation_type`；
3. `target_announcement_id` 直接用任务里显示的 `original_id`；
4. 每篇 notes 记耗时（`耗时: X min`）；
5. 如果发现配对不对（原公告不是被指向的那篇），note 写清楚，关系留空。

## 预期

- {len(tasks)} 篇，覆盖 progress / corrects / supplements / replies 四类；
- 每篇至少 1 个事件 + 1 条关系。
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    print(f"wrote {len(tasks)} tasks to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
