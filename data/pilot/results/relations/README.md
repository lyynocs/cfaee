# 关系试标结果（12 对）

12 篇跟进公告（原公告只作为关系目标），全部提交并通过 schema v0.2 校验。

| 项 | 值 |
|---|---|
| 标注 | 12 / 12 |
| 事件 | 12 |
| 关系 | 11（1 篇配对错误留空） |
| 类型 | progress_of 6、corrects 2、supplements 2、replies_to 1 |
| 耗时中位 | 3.68 分钟/篇 |

## 文件

| 文件 | 说明 |
|---|---|
| `annotations_relations_v0.2.jsonl` | 12 条标注（schema 0.2） |
| `relation_report.md` | 完整报告 |
| `relation_stats.json` | 统计 |
| `issues_relations.tsv` | 转换问题（空） |

## 注意

- 单标注者；
- 原公告只作为 `target_announcement_id` 参照，不重复标注；
- 百川畅银（SZSE-1224880584）“转股价格向下修正”不是更正，配对有误，关系留空并在 notes 说明；
- 不含公告全文，正文不随仓库分发。
