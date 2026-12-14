# 试标结果（30 篇 + 12 对关系）

这是 CFAEE 的第一次试标，**不是正式 benchmark 发布**。

## 文件

| 文件 | 说明 |
|---|---|
| `annotations_v0.1.jsonl` | 30 篇主试标标注（schema 0.1），已通过校验 |
| `annotations_pilot_42.jsonl` | 30 篇 + 12 篇关系跟进公告的合并集，42 条，已通过校验 |
| `relations/` | 12 对关系样本：标注、报告、统计 |
| `trial_report.md` | 30 篇试标报告 |
| `annotation_stats.json` | 30 篇统计 |
| `issues.tsv` | 转换问题（仅 1 条 trailing comma 自动修复） |

## 合并集统计

- 42 条记录（21 train / 21 dev），43 个事件、11 条关系；
- schema 版本混合（30 条 0.1，12 条 0.2），校验脚本两者都接受；
- 关系类型：progress_of 6、corrects 2、supplements 2、replies_to 1；
- 1 篇原计划关系因配对错误留空（百川畅银，见关系报告）。

## 质量声明

- **单标注者**，没有双标，kappa 不可用；
- 30 篇试标耗时中位 4.86 分钟/篇；关系试标中位 3.68 分钟/篇；
- 不含公告全文；`text.hash` 对应本地正文，正文不随仓库分发；
- 只用于验证 schema 与流程，不要作为最终数据或评测结果引用。
