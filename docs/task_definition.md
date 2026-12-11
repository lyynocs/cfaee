# Task definition

## 1. Problem

Given one Chinese listed-company announcement (title + body), extract:

1. **Events** — each with a type, a trigger span, and arguments whose values are normalized;
2. **Relations** — links between this announcement's events and events in other announcements
   (or, when both are in the same announcement, between its own events).

This is a document-level information extraction task, not sentence-level: the evidence for an
event can be spread across the title, the body and an attached table.

## 2. Input

- `title` (string), `date` (ISO date), `stock_code` (6 digits), `exchange`;
- full text (UTF-8), normally obtained by the user (see the repository README);
- the record metadata (`id`, `source.announcement_id`, `text.hash`).

The full text is **not** redistributed in the public repository.

## 3. Output

One JSON object per announcement, conforming to `schema/event_schema.json`
(schema version `0.1`). Minimal example:

```json
{
  "schema_version": "0.1",
  "id": "CFAEE-2026-000001",
  "source": {
    "exchange": "SSE",
    "announcement_id": "90000001",
    "title": "……业绩预告",
    "date": "2026-01-20",
    "stock_code": "600001",
    "company": "……股份有限公司",
    "url": "https://example.com/announcements/90000001"
  },
  "text": {"available": false, "hash": "sha256:…"},
  "events": [
    {
      "event_id": "e1",
      "type": "performance_forecast",
      "trigger": "业绩预告",
      "arguments": {
        "subject": [{"text": "……股份有限公司", "normalized": "600001"}],
        "report_period": [{"text": "2026年度", "normalized": "2026"}],
        "direction": [{"text": "预增", "normalized": "预增"}],
        "amount": [{"text": "1.2亿元至1.5亿元", "normalized": 120000000}]
      }
    }
  ],
  "relations": [],
  "meta": {"split": "dev", "annotator": "…", "version": "0.1", "annotated_at": "2026-12-10T10:00:00+08:00"}
}
```

Label space: 25 event types (`schema/event_types.json`), 16 argument roles, 6 relation types.
Required arguments per type are enforced by `scripts/validate.py`.

## 4. Normalization

| Field | Canonical form |
|---|---|
| `amount` | CNY yuan, float; 亿 → ×1e8, 万 → ×1e4; range → lower bound; "不超过 X" → X |
| `ratio` | decimal in [0, 1]; 2% → 0.02 |
| `shares` | integer number of shares |
| `price` | yuan per share |
| `report_period` | `YYYY`, `YYYYH1`, `YYYYQ1`…`YYYYQ4` |
| `direction` | closed enum per event type (`schema/event_types.json`) |
| `subject` / listed `counterparty` | 6-digit stock code |
| `currency` | ISO 4217 |
| free-text roles | `normalized: null`; `text` keeps the original span |

## 5. Splits

| Split | Purpose | Policy |
|---|---|---|
| `train` | development / training | grows over time |
| `dev` | model selection, error analysis | fixed per release |
| `test` | headline numbers | **locked**; never used for training or prompt tuning |

**Rolling test set.** The financial domain shifts every year (new disclosure rules, new
announcement templates). Instead of letting the benchmark saturate, each yearly release adds a
new unseen slice to `test` and moves the previous slice to `dev`. Numbers across releases are
comparable only within the same `dataset_version` and `test_slice_year`.

Contamination rules:

- test announcements must not appear in any public training corpus we know of (check before release);
- no prompt-tuning or few-shot example selection on `test`;
- if a model was trained on data that includes the test slice, report it.

## 6. Evaluation

`scripts/evaluate.py` computes micro P/R/F1 for three levels:

1. **Event detection** — a prediction is correct if `(announcement_id, event_type)` matches a gold pair.
   Multi-event documents are handled naturally by the set comparison.
2. **Arguments** — a prediction is correct if `(announcement_id, event_type, role, normalized_value)`
   matches a gold tuple. Null-normalized (free-text) values are excluded from this metric; they are
   covered by the human agreement report instead.
3. **Relations** — `(announcement_id, relation_type, from_event_type, to_event_type_or_external_target)`.

`target_announcement_id` may reference a record in this dataset, or an external exchange
announcement id / announcement number (e.g. `2025-003`); only relations with no identifiable
target at all should be left out.

A partial-match metric for argument spans is planned for v1.0. Until then, report the set-based
numbers and say that span F1 is not measured.

## 7. Baseline

`scripts/baseline.py` is a deterministic title-rule classifier: one event type per announcement,
no arguments, no relations. It exists to provide a floor and to make the first release
reproducible. It must not be reported as a competitive result.

## 8. Submission format

Same JSONL schema as gold. Submit one record per test announcement, in any order.
Extra records and missing records are reported by the evaluator and count against you.

## 9. Known limitations

- Announcement text is not public; this makes the benchmark harder to reproduce than text-public
  datasets. The gated release and `text.hash` mitigate but do not remove the issue.
- Annotation is single-maintainer in v0.1; inter-annotator agreement will be reported per release.
- Relation coverage depends on the announcement linking its own predecessors; many announcements
  do not, so relation recall is bounded by what is stated in the text.
- Tables and scanned attachments are excluded in v0.1.
