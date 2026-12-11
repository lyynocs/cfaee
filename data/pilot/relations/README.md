# 关系样本（12 对）

每对 = 原公告 + 跟进公告（进展/更正/补充/回复）。`pairs.tsv` 是配对关系，
`candidates.tsv` 是两端的公告（可直接喂 `scripts/fetch_pdf_text.py`）。

## 标什么

只标**跟进公告**（`followup_id`）的事件和关系；原公告只作为 `target_announcement_id`
的参照，不需要重复标。

关系类型按 `pairs.tsv` 的 `relation_type`：
- `progress_of`：进展公告；
- `corrects`：更正公告；
- `supplements`：补充公告；
- `replies_to`：问询回复。

`target_announcement_id` 填 `original_id`（本数据集内，直接用 `交易所-公告ID`）。

## 预期

- 12 对左右，覆盖 4 种关系；
- 每篇跟进公告至少 1 个事件 + 1 条关系；
- 关系目标必须能在本批里找到，保证可评测。
