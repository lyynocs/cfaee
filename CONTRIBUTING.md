# Contributing to CFAEE

Thanks for helping. There are three ways to contribute, in order of usefulness.

## 1. Report a data error

Open an issue with the **Data error** template and include:

- the record `id` and, if applicable, the `event_id`;
- what is wrong (wrong type, missing argument, wrong normalization, bad relation);
- the evidence (quote the title or the relevant sentence, plus the announcement ID);
- the version you used (`schema_version`, and the dataset release tag).

Do not paste the full announcement text into the issue. A short quote is enough.

## 2. Propose a schema change

Open an issue with the **Schema change** template. Schema changes are expensive once
annotations exist, so describe:

- the problem with the current label space (with 3+ real examples);
- the proposed change (new type / new role / changed required arguments);
- how existing annotations would be migrated;
- the effect on inter-annotator agreement, if known.

Schema changes are batched into minor releases. Breaking changes require a major
version and a migration script.

## 3. Contribute annotations

Annotation contributions are welcome once the guideline reaches v1.0 (planned for the
200-announcement pilot). Before that, the label space is still moving.

If you want to annotate:

- read `guidelines/annotation_guideline_v0.1.md`;
- annotate 30 items first as a qualification round; we compare against gold and report
  agreement before granting write access;
- double-annotate 10–20% of your batch with another contributor (or with yourself after
  a two-week gap, for intra-annotator consistency);
- follow the JSON schema exactly; run `python scripts/validate.py --data <your file>`
  before opening a pull request.

## Pull request checklist

- [ ] `python scripts/validate.py --data <changed files>` passes;
- [ ] no announcement full text, no personal data, no scraped pages;
- [ ] `CHANGELOG.md` updated;
- [ ] if labels changed, the guideline and `schema/event_types.json` updated together;
- [ ] if metrics are reported, state the split and the version used.

## What we cannot accept

- Full announcement text in any form (including long verbatim excerpts);
- data obtained from sources whose terms forbid redistribution;
- annotations without the corresponding metadata (source ID, date, hash);
- changes that silently alter an existing label definition without a migration note.

## Licensing of contributions

By submitting a pull request you agree that your contribution is licensed under
CC BY 4.0 (data, documentation) or Apache-2.0 (code), matching the repository.
