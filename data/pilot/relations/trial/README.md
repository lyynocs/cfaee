# 关系试标包（12 篇跟进公告）

数据来自 `pairs.tsv`；只标注**跟进公告**，原公告只作为 `target_announcement_id` 参照。

| 文件 | 用途 |
|---|---|
| `labelstudio_tasks.json` | Label Studio 导入任务（正文截断 20,000 字符） |
| `labeling_config.xml` | 标注配置：25 类下拉 + 事件/关系 JSON + notes |

## 标注规则

1. 每篇先标**跟进公告本身的事件**（如回购进展 → `buyback`）；
2. 在 `relations_json` 里写：
   ```json
   [{"type": "progress_of", "from_event": "e1", "target_announcement_id": "原公告 ID"}]
   ```
   类型按 `pairs.tsv` 的 `relation_type`；
3. `target_announcement_id` 直接用任务里显示的 `original_id`；
4. 每篇 notes 记耗时（`耗时: X min`）；
5. 如果发现配对不对（原公告不是被指向的那篇），note 写清楚，关系留空。

## 预期

- 12 篇，覆盖 progress / corrects / supplements / replies 四类；
- 每篇至少 1 个事件 + 1 条关系。
