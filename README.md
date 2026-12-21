# CFAEE — Chinese Financial Announcement Event Extraction

**Status: pilot annotation complete — 210 records, schema v0.2. The formal v0.1 release is in progress.**

CFAEE is an open, versioned Chinese dataset for extracting events from listed-company
announcements (公告): performance forecasts, major contracts, buybacks, share reductions,
regulatory inquiry letters, and so on — plus the relations between announcements
(corrections, supplements, replies, progress updates).

It is designed to be small enough for one maintainer to annotate well, and structured
enough to be used as a benchmark: fixed splits, a released evaluation script, normalized
arguments, and a rolling test set that is refreshed every year instead of being saturated
once and forgotten.

## Why this dataset

- Public Chinese financial event datasets are mostly static collections from 2019–2022
  (CCKS 2019–2022 and related shared tasks), usually with application-only access and no
  maintenance after the competition ends.
- Announcements are template-heavy, which makes high-quality annotation feasible for an
  individual or a very small team — unlike open-domain corpora.
- Relations between announcements (a correction of an earlier forecast, a reply to an
  inquiry letter, a progress update on a contract) are almost never labeled in public data,
  yet they are exactly what downstream systems need.

## What is released, and under what terms

| Item | License | Where |
|---|---|---|
| Schema, annotation guideline, code, splits, gold annotations | CC BY 4.0 (code: Apache-2.0) | this repository |
| Announcement IDs, titles, dates, stock codes, SHA-256 hashes | CC BY 4.0 | this repository |
| Announcement full text | **not redistributed publicly**; gated access on Hugging Face under a research-use agreement | Hugging Face (gated) |

The full text is the copyright of the listed company. To keep the dataset usable without
republishing it, CFAEE follows a **split-license / gated-text** model:

1. Annotations and metadata are fully open (CC BY 4.0) and can be reused, including commercially.
2. Full text is available only through a gated Hugging Face dataset that users must request
   and agree to use for research only, without redistribution.
3. `text.hash` lets anyone verify that the text they obtained matches the version that was annotated.

If you cannot accept the gated terms, you can still use the annotations and fetch the text
yourself from the exchange under the exchange's own terms.

## Task

Given one announcement (title + body), output:

- **Events**: `type`, `trigger`, and arguments with normalized values (amounts in CNY,
  ratios as decimals, periods as `YYYY` / `YYYYH1` / `YYYYQ1`…);
- **Relations**: `corrects` / `supplements` / `replies_to` / `progress_of` / `terminates` / `supersedes`.

See [`docs/task_definition.md`](docs/task_definition.md) for the formal definition, label
space, splits and metrics, and [`guidelines/annotation_guideline_v0.1.md`](guidelines/annotation_guideline_v0.1.md)
for the human annotation rules.

## Quickstart

No third-party dependencies are required for validation, evaluation or the rule baseline.

```bash
python scripts/validate.py --data data/dev.sample.jsonl data/test.sample.jsonl
python scripts/evaluate.py --gold data/dev.sample.jsonl --pred data/dev.pred.example.jsonl
python scripts/baseline.py --data data/dev.sample.jsonl
```

### Pilot sampling (maintainer workflow)

The pilot reads the local exchange archive (`sse/` + `szse/` daily parquet files) and
fetches the matching full text through Eastmoney's mirror of the same public disclosure
(the exchange PDF links themselves are behind a JavaScript challenge / 403).

```bash
set ANN_DATA_ROOT=D:\ann_data
python scripts/sample_candidates.py --start 20250101 --end 20260630 --total 200 --out data/pilot
python scripts/fetch_pdf_text.py --candidates data/pilot/candidates.tsv --out data/pilot
```

`candidates.tsv` and the sampling report are committed; `data/pilot/texts/` and
`data/pilot/pdf/` are gitignored (full text stays out of the public repository).

The sample files are **synthetic** (fictional companies) and exist only to demonstrate the
format and the tooling. They are not part of the benchmark.

To use your own copy of the full text:

```bash
python scripts/fetch_text.py --manifest data/text_manifest.example.tsv \
    --records data/dev.sample.jsonl --out data/texts
```

`fetch_text.py` never downloads anything: you obtain the text from the exchange under its
terms, list it in the manifest, and the script verifies each file against `text.hash` before
copying it into the working directory.

## Repository layout

```
cfaee/
├── README.md
├── LICENSE                  # annotations & docs: CC BY 4.0
├── LICENSE-CODE             # code: Apache-2.0
├── CITATION.cff
├── dataset_card.md          # Hugging Face dataset card (template)
├── schema/
│   ├── event_schema.json    # JSON Schema for one record
│   └── event_types.json     # event types, argument roles, required arguments
├── guidelines/
│   └── annotation_guideline_v0.1.md
├── data/
│   ├── dev.sample.jsonl     # synthetic demo records
│   ├── test.sample.jsonl
│   ├── dev.pred.example.jsonl
│   ├── text_manifest.example.tsv
│   └── pilot/               # candidates.tsv + sampling report (no text)
├── scripts/
│   ├── common.py
│   ├── validate.py
│   ├── evaluate.py
│   ├── baseline.py
│   ├── fetch_text.py
│   ├── sample_candidates.py    # stratified sampling from the local archive
│   └── fetch_pdf_text.py       # Eastmoney resolver + PDF text extraction
├── docs/
│   ├── task_definition.md
│   ├── gap_analysis.md
│   ├── pilot_plan.md
│   └── distribution.md
└── .github/
    ├── ISSUE_TEMPLATE/
    └── workflows/validate.yml
```

## Roadmap

| Version | Target | Content |
|---|---|---|
| v0.0.1 | 2026-12 | Schema v0.1, tooling, pilot plan, synthetic samples |
| v0.1 | 2027-01 | 200-announcement pilot, guideline v1.0, schema freeze |
| v0.5 | 2027-Q2 | 1,000 dev/test announcements, two-annotator agreement report |
| v1.0 | 2027-Q4 | 3,000–5,000 announcements, leaderboard, HF gated text, Zenodo DOI |

The test set is **rolling**: each year a new unseen slice is added and the previous year's
slice becomes part of dev, so reported numbers stay comparable but the benchmark does not
saturate.

## Citation

Once the first DOI is minted, this section will contain the BibTeX entry. Until then:

```bibtex
@misc{cfaee2026,
  title        = {CFAEE: Chinese Financial Announcement Event Extraction Dataset},
  author       = {{CFAEE Contributors}},
  year         = {2026},
  howpublished = {\url{https://github.com/lyynocs/cfaee}},
  note         = {Version 0.0.1, schema and pilot release}
}
```

## Contributing

Corrections, schema proposals and annotation contributions are welcome. Please read
[`CONTRIBUTING.md`](CONTRIBUTING.md) first. Do not open a pull request that contains
announcement full text.

## License

- Annotations, metadata, schema and documentation: **CC BY 4.0** — see [`LICENSE`](LICENSE).
- Code: **Apache-2.0** — see [`LICENSE-CODE`](LICENSE-CODE).
- Announcement full text: remains with the original listed company; not covered by either
  license; gated use only. See [`NOTICE`](NOTICE) for the exact exception.

---

## 中文说明

CFAEE 是一个面向**中文上市公司公告**的开放事件抽取数据集：覆盖业绩预告、重大合同、回购、
减持、监管问询等事件，并对金额、比例、报告期做归一化，同时标注公告之间的关系
（更正、补充、回复、进展等）。

设计目标有三个：

1. **一个人也能标完**：公告模板化程度高，规则 + LLM 预标注可以显著降低成本；
2. **能被引用**：固定 split、官方评测脚本、leaderboard、滚动测试集（每年新增未公开样本，避免饱和）；
3. **版权干净**：标注与元数据完全开放（CC BY 4.0），公告正文不放公开仓库，只通过
   Hugging Face 门控（gated）提供，用户须同意仅用于研究、不再分发；用 `text.hash`
   保证正文版本可核验。

当前状态：试标标注完成（210 条 = 30 主试标 + 12 关系试标 + 168 第二批，schema v0.2）；
正式 v0.1 发布（双标一致性报告、schema 冻结、Hugging Face / Zenodo）进行中。
欢迎通过 issue 提数据错误和 schema 建议。**请勿在 PR 中提交公告全文。**
