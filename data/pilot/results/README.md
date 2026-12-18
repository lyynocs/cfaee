# 试标结果（累计 100 条）

这是 CFAEE 的试标阶段，**不是正式 benchmark 发布**。

## 文件

| 文件 | 说明 |
|---|---|
| `annotations_v0.1.jsonl` | 30 篇主试标标注（schema 0.1），已通过校验 |
| `relations/` | 12 对关系样本：标注、报告、统计（schema 0.2） |
| `batch1/` | 第二批进行中：已标 58 / 168 篇（schema 0.2），已通过校验 |
| `annotations_pilot_42.jsonl` | 30 + 12 合并集（42 条），已通过校验 |
| `annotations_pilot_100.jsonl` | 30 + 12 + 58 合并集（**100 条**），已通过校验 |
| `trial_report.md`、`annotation_stats.json`、`issues.tsv` | 30 篇试标报告与统计 |

## 合并集统计（100 条）

- 100 条记录（无重复 ID），train 39 / dev 61；
- **111 个事件、24 条关系**（progress_of 19、corrects 2、supplements 2、replies_to 1）；
- schema 版本混合（30 条 0.1，70 条 0.2），校验脚本两者都接受；
- 第二批（58 条）：68 个事件、13 条关系，耗时中位 2.88 分钟/篇；
- 1 篇原计划关系因配对错误留空（百川畅银，见关系报告）。

## 质量声明

- **单标注者**，没有双标，kappa 不可用；
- 耗时中位：30 篇试标 4.86 分钟/篇、关系试标 3.68、第二批 2.88；
- 不含公告全文；`text.hash` 对应本地正文，正文不随仓库分发；
- 只用于验证 schema 与流程，不要作为最终数据或评测结果引用。
