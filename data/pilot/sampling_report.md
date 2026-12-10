# Pilot sampling report

- range: 20250101 — 20260630
- seed: 42
- eligible records: 608511
- sampled: 200
- splits: train=150, dev=50

## By category

| category | quota | pool | sampled |
|---|---|---|---|
| relation | 20 | 29156 | 20 |
| performance | 30 | 6453 | 30 |
| contract | 25 | 2003 | 25 |
| buyback_equity | 30 | 37582 | 30 |
| dividend_finance | 25 | 33872 | 25 |
| ma_restructuring | 25 | 4107 | 25 |
| regulatory | 20 | 3988 | 20 |
| misc | 25 | 30879 | 25 |

## By exchange

- SSE: 69
- SZSE: 131

## By month

- 2025-01: 21
- 2025-02: 9
- 2025-03: 9
- 2025-04: 16
- 2025-05: 7
- 2025-06: 12
- 2025-07: 18
- 2025-08: 11
- 2025-09: 12
- 2025-10: 7
- 2025-11: 14
- 2025-12: 6
- 2026-01: 14
- 2026-02: 6
- 2026-03: 10
- 2026-04: 12
- 2026-05: 9
- 2026-06: 7

## Notes

- `category` is a coarse pilot stratum from title rules, not the final CFAEE event type.
- Text is not in the archive: run `scripts/fetch_pdf_text.py` before annotating.
- `announcement_id` is prefixed with the exchange to guarantee uniqueness.
