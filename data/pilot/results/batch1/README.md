# 第二批试标（进行中：108 / 168）

- 标注来源：Label Studio project 7（CFAEE 试标 第二批 168 篇）；
- 已标注 108 条，全部通过 `scripts/validate.py`（schema 0.2）；
- 事件 132 个、关系 21 条（全部 progress_of）；
- 耗时中位 2.82 分钟/篇，平均 3.45，最长 19.94；
- 覆盖 20 类事件。

## 文件

| 文件 | 说明 |
|---|---|
| `annotations_batch1_v0.2.jsonl` | 108 条标注（schema 0.2） |
| `batch1_stats.json` | 统计 |

## 验收时修掉的 5 条（2026-12-18，前 58 条）

- 两篇 `ma` 的 `amount` 行尾缺逗号（华塑控股、宁波建工）；
- 菲利华：两个 JSON 数组未合并；
- 英诺特：两个事件重复使用 `event_id: e1`，第二个改为 e2；
- 陕西建工：`relations_json` 误填成说明文字，改为 `[]` 并把文字移入 notes。

## 验收修正（2026-12-20，新增 50 条手工标注）

通过 API 修掉的结构问题 8 条：

- 隆鑫通用：`events_json` 补 `counterparty` 后逗号；关系目标 `SSE-临 2025-051` → `SSE-临2025-051`；
- 中机认检：删 e2 尾逗号、清 `"301508"` 里的零宽字符、subject 半角括号 → 全角；
- 常熟银行：`normalized` 中文引号 → `"601128"`；
- 广东明珠：`normalized` 中文引号 → `"600382"`；关系 `from_event` → `progress_of`，目标 → `SSE-临2024-059`；
- 百川股份：direction `预盈` → `扭亏`；
- 何氏眼科：direction `预盈` → `扭亏`；
- 瑞晨环保：direction `预亏` → `首亏`；
- 东方雨虹：第二个事件 `e1` → `e2`；subject 补「北」；amount 改为原文片段（约 1.1666 亿 + 约 3.2661 亿人民币 / 约 0.9875 亿人民币）。

作者手工修订：江苏索普 / 九州一轨 / 华润三九的 direction / reason 文本改为原文；昊海生科 trigger 改为繁体「收購」；中机认检 subject 括号改全角；双元科技、洁特生物关系目标改 `SSE-` 前缀；ST明诚、广东明珠关系目标去空格；数字认证删除正文无依据的 `SZSE-2025-023` 关系；世荣兆业 subject / counterparty 改为上市公司与大横琴安居；久日新材 counterparty 改为天津瑞兴投资管理有限公司。

剩余 60 篇待标。
