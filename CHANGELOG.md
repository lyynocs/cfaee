# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
semantic versioning for the dataset (schema + data + tooling together).

## [Unreleased] — schema 0.2

### Changed

- `restructuring` no longer requires `amount`: planning-stage restructuring
  announcements often do not disclose consideration.
- `target_announcement_id` may now be an exchange announcement id or an announcement
  number (e.g. `2025-003`), not only a CFAEE record id.
- `doc_type` is documented as a UI-only field: when the labeling config uses Chinese
  aliases, exports may contain the Chinese label and must be mapped back to the English
  event type before validation.

### Added

- `schema_version` now accepts both `0.1` and `0.2`; existing annotations remain valid.

## [0.0.1] - 2026-12-10

### Added

- Schema v0.1: `schema/event_schema.json` (JSON Schema) and `schema/event_types.json`
  (25 event types, argument roles, required arguments, relation types).
- Annotation guideline v0.1 (`guidelines/annotation_guideline_v0.1.md`).
- Tooling with no third-party dependencies:
  - `scripts/validate.py` — structural and semantic checks for JSONL records;
  - `scripts/evaluate.py` — detection / argument / relation P-R-F1;
  - `scripts/baseline.py` — deterministic title-rule baseline;
  - `scripts/fetch_text.py` — manifest-based, hash-verified local text preparation
    (never downloads).
- Synthetic sample data (`data/*.sample.jsonl`) to demonstrate the format only.
- Pilot tooling:
  - `scripts/sample_candidates.py` — stratified sampling from the local exchange archive
    (`D:\ann_data` style daily parquet partitions), 200 candidates with train/dev split;
  - `scripts/fetch_pdf_text.py` — Eastmoney-based PDF resolver and text fetcher, with a
    subprocess-isolated extractor (`scripts/pdf_extract.py`) so malformed PDFs cannot
    crash the batch;
  - pilot candidate list, sampling report and status (`data/pilot/`, no full text).
- Trial package (`scripts/make_trial_package.py`): 30-doc stratified trial with Label
  Studio tasks, labeling config, and an Excel-ready annotation sheet. The Label Studio
  task file embeds truncated announcement text and is therefore gitignored; regenerate
  it locally with the script.
- Documents: task definition, gap analysis, pilot plan, distribution plan.
- GitHub Actions workflow validating the samples on every push and pull request.

### Notes

- No real announcement text is included in this repository.
- Test data in v0.0.1 is synthetic and must not be used for evaluation claims.

## Planned

- v0.1 (2027-01): 200-announcement pilot, two-annotator agreement report, schema freeze.
- v0.5 (2027-Q2): 1,000 dev/test announcements, first public baseline numbers.
- v1.0 (2027-Q4): 3,000–5,000 announcements, leaderboard, gated text on Hugging Face,
  Zenodo DOI, rolling test set.
