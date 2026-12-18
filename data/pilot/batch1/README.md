# CFAEE 试标（第二批：168 篇）

排除已标注的 30 篇后，剩余有正文的 168 篇。

| 文件 | 用途 |
|---|---|
| `labelstudio_tasks.json` | Label Studio 导入任务（正文截断 20,000 字符） |
| `labeling_config.xml` | 标注配置（25 类中文下拉 + 事件/关系 JSON + notes） |

## 规则

- `doc_type`：本篇主事件类型；
- `events_json`：事件数组，`type` 用英文 ID，`arguments` 按 schema；
- `relations_json`：有更正/补充/回复/进展/终止就写，目标填数据集 ID 或交易所公告编号；
- `notes`：歧义、截断、**耗时**（`耗时: X min`）。

完整规则见 `guidelines/annotation_guideline_v0.1.md` 与 `docs/annotation_cheatsheet`（本地）。
