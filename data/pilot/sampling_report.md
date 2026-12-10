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
| performance | 30 | 40745 | 30 |
| contract | 25 | 2003 | 25 |
| buyback_equity | 30 | 37582 | 30 |
| dividend_finance | 25 | 33867 | 25 |
| ma_restructuring | 25 | 4107 | 25 |
| regulatory | 20 | 3689 | 20 |
| misc | 25 | 30838 | 25 |

## By exchange

- SSE: 71
- SZSE: 129

## By month

- 2025-01: 10
- 2025-02: 4
- 2025-03: 5
- 2025-04: 28
- 2025-05: 10
- 2025-06: 11
- 2025-07: 5
- 2025-08: 14
- 2025-09: 9
- 2025-10: 18
- 2025-11: 11
- 2025-12: 14
- 2026-01: 14
- 2026-02: 6
- 2026-03: 5
- 2026-04: 22
- 2026-05: 6
- 2026-06: 8

## Notes

- `category` is a coarse pilot stratum from title rules, not the final CFAEE event type.
- Text is not in the archive: run `scripts/fetch_pdf_text.py` before annotating.
- `announcement_id` is prefixed with the exchange to guarantee uniqueness.
