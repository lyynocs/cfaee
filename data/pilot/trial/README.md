# CFAEE 30 篇试标包

生成时间：2026-12-10 ｜ 抽样种子：42

## 内容

| 文件 | 用途 |
|---|---|
| `trial_candidates.tsv` | 30 条候选：ID、类别、标题、正文路径、标题规则猜测、长度、是否截断 |
| `labelstudio_tasks.json` | Label Studio 导入文件（正文截断到 20,000 字符） |
| `labeling_config.xml` | 与 tasks 对应的 Label Studio 标注配置 |
| `annotation_sheet.csv` | Excel 备用表（UTF-8 BOM，一篇文章一行，多事件可复制行） |

类别分布：{'buyback_equity': 4, 'contract': 4, 'dividend_finance': 4, 'ma_restructuring': 3, 'misc': 4, 'performance': 4, 'regulatory': 3, 'relation': 4}

正文长度（字节）：中位 4967，最大 459250；
截断阈值 20,000 字符，`trial_candidates.tsv` 的 `truncated` 列标出。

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
- 正文截断到 20,000 字符，长文档只看前 20k；如果关键信息在后面，记进 `notes`；
- 不要在试标中修改 schema；发现不够用，先记录，试标结束后统一改 v0.2。
