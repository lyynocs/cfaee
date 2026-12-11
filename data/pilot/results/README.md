# 30 篇试标结果（2026-12-11）

这是 CFAEE 的**第一次试标**，不是正式 benchmark 发布。

## 内容

| 文件 | 说明 |
|---|---|
| `annotations_v0.1.jsonl` | 30 条标注，已通过 `scripts/validate.py`（schema v0.1） |
| `trial_report.md` | 试标报告：耗时、类型分布、v0.2 修改点 |
| `annotation_stats.json` | 原始统计 |
| `issues.tsv` | 转换过程中的问题（仅 1 条 trailing comma 自动修复） |

## 质量声明

- **单标注者**，没有双标，kappa 不可用；
- 30 篇、31 个事件、**0 条关系**（关系样本设计问题，见报告）；
- 耗时中位 **4.86 分钟/篇**，高于 3 分钟目标；
- 不含公告全文；`text.hash` 对应本地正文，正文不随仓库分发。

## 用途

只用于验证 schema 与流程、指导 v0.2 修改；不要把它当作最终数据或评测结果引用。
