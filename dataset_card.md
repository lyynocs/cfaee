---
license: cc-by-4.0
language:
  - zh
pretty_name: "CFAEE: Chinese Financial Announcement Event Extraction"
task_categories:
  - text-classification
  - token-classification
tags:
  - financial-nlp
  - event-extraction
  - chinese
  - benchmark
  - announcements
size_categories:
  - n<1K
---

# CFAEE — Chinese Financial Announcement Event Extraction

> 这是 Hugging Face 数据集卡模板。公开仓库只含标注与元数据；公告正文放在独立的
> gated 仓库（`cfaee-text`），申请后人工审批。

## Dataset Summary

CFAEE is a Chinese dataset for event extraction from listed-company announcements:
25 event types (performance forecasts, major contracts, buybacks, share reductions,
regulatory inquiries, …), 16 argument roles with normalized values (amounts in CNY,
ratios as decimals, reporting periods), and 6 cross-announcement relation types
(corrects / supplements / replies_to / progress_of / terminates / supersedes).

Status: **pilot annotation complete** — 210 annotated records (30 trial + 12 relation
follow-up records + 168 batch-1), schema v0.2. The formal v0.1 release (agreement
study, schema freeze, Hugging Face / Zenodo) is in progress.

## Access

- **Annotations, schema, metadata**: public in this repository, CC BY 4.0.
- **Announcement full text**: *not* in this repository. It is available through the gated
  dataset `cfaee-text` under a research-use agreement (no redistribution, follow the
  original source's terms). Every record carries `text.hash` so users can verify the
  exact text version used for annotation.

## Supported Tasks

- Document-level event detection and argument extraction;
- Relation extraction between announcements;
- Event-type classification (title-only baseline).

## Languages

Chinese (Simplified), A-share listed companies (SSE / SZSE).

## Dataset Structure

One JSON object per announcement (JSONL), conforming to `schema/event_schema.json`:

```json
{
  "schema_version": "0.1",
  "id": "CFAEE-2026-000001",
  "source": {"exchange": "SSE", "announcement_id": "…", "title": "…", "date": "2026-01-20",
             "stock_code": "600001", "url": "https://…"},
  "text": {"available": false, "hash": "sha256:…"},
  "events": [{"event_id": "e1", "type": "performance_forecast", "trigger": "业绩预告",
              "arguments": {"subject": [{"text": "…", "normalized": "600001"}]}}],
  "relations": [],
  "meta": {"split": "dev", "annotator": "…", "version": "0.1", "annotated_at": "…"}
}
```

Splits: `train` / `dev` / `test`. The test set is **rolling**: a new unseen slice is added
each year and the previous slice moves to `dev`.

## Usage

```python
from datasets import load_dataset

ds = load_dataset("lyynocs/cfaee")          # annotations, public
# text: request access to lyynocs/cfaee-text, then join on source.announcement_id
```

Evaluation: `python scripts/evaluate.py --gold <gold.jsonl> --pred <pred.jsonl>`
(micro P/R/F1 over event detection, arguments and relations).

## Citation

```bibtex
@misc{cfaee2026,
  title        = {CFAEE: Chinese Financial Announcement Event Extraction Dataset},
  author       = {{CFAEE Contributors}},
  year         = {2026},
  howpublished = {\url{https://github.com/lyynocs/cfaee}},
  note         = {Version 0.1.0}
}
```

## License

Annotations, schema and metadata: CC BY 4.0. Code: Apache-2.0. Announcement texts remain
the copyright of the original companies and are provided only under the gated terms.

## Maintenance

Maintained by CFAEE Contributors. Issues and corrections: GitHub issue tracker.
Yearly release cadence; each release adds a new test slice and documents changes in
`CHANGELOG.md`.
