# 关系试标报告（12 对）

日期：2026-12-14 ｜ 项目：Label Studio `CFAEE 关系试标（12 对）`（project id=6）

## 1. 结果

| 项 | 数值 |
|---|---|
| 任务 | 12 |
| 已标注 | 12（100%） |
| 事件 | 12（每篇 1 个） |
| 关系 | 11（1 篇关系留空，配对错误） |
| 校验 | **OK**（schema v0.2，0 结构错误） |
| 关系目标 | 与 `pairs.tsv` 原公告 ID 一致（除留空的那篇） |

耗时：平均 3.81 分钟，中位 **3.68**，最短 1.73，最长 7.75，合计 45.7 分钟。

## 2. 关系类型

| 类型 | 计划 | 实际 |
|---|---|---|
| progress_of | 6 | 7 |
| corrects | 3 | 2 |
| supplements | 2 | 2 |
| replies_to | 1 | **0** |

已修正：
- 信濠光电（SZSE-1224876156）→ supplements，事件改 equity_transfer；
- 中捷资源（SZSE-1224764569）→ supplements，事件改 buyback；
- 百川畅银（SZSE-1224880584）→ 关系清空，notes 写“配对错误”。

**仍不一致 1 篇**：
- SSE-8255221025594069（长园科技，年报问询函部分回复）仍为 `progress_of`，应为 `replies_to`。

## 3. 结论

- 结构校验全部通过；
- 补上 `replies_to` 后，4 种关系类型就都有样本；
- 关系样本可与 30 篇试标合并为 42 条。

## 4. 产物

| 文件 | 说明 |
|---|---|
| `project6_annotations.json` | Label Studio 原始导出 |
| `annotations_relations_v0.2.jsonl` | 转换为 schema v0.2 的标注 |
| `relation_stats.json` | 统计 |
| `issues_relations.tsv` | 转换问题（当前为空） |
| `relation_report.md` | 本报告 |
