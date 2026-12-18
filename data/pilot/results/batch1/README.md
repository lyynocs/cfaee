# 第二批试标（进行中：58 / 168）

- 标注来源：Label Studio project 7（CFAEE 试标 第二批 168 篇）；
- 已标注 58 条，全部通过 `scripts/validate.py`（schema 0.2）；
- 事件 68 个、关系 13 条（全部 progress_of）；
- 耗时中位 2.88 分钟/篇，平均 3.60，最长 11.16；
- 覆盖 17 类事件。

## 文件

| 文件 | 说明 |
|---|---|
| `annotations_batch1_v0.2.jsonl` | 58 条标注（schema 0.2） |
| `batch1_stats.json` | 统计 |

## 验收时修掉的 5 条

- 两篇 `ma` 的 `amount` 行尾缺逗号（华塑控股、宁波建工）；
- 菲利华：两个 JSON 数组未合并；
- 英诺特：两个事件重复使用 `event_id: e1`，第二个改为 e2；
- 陕西建工：`relations_json` 误填成说明文字，改为 `[]` 并把文字移入 notes。

剩余 110 篇待标。
