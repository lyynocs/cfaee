#!/usr/bin/env python3
"""Prepare local announcement texts for annotation, verified by SHA-256.

The script never downloads anything. You obtain each text from the exchange (or the
gated Hugging Face release) under the source's terms, record it in a manifest, and the
script checks that the file matches the hash stored in the annotation record before
copying it into the working directory. Hash mismatch usually means a different version
of the announcement (e.g. a correction was published later).

Manifest format (TSV, one line per announcement, '#' comments allowed):

    <announcement_id>\t<path-to-text-file>

Usage:
    python scripts/fetch_text.py \
        --manifest data/text_manifest.example.tsv \
        --records data/dev.sample.jsonl \
        --out data/texts
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

from common import load_jsonl

REPO_ROOT = Path(__file__).resolve().parent.parent


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify and stage announcement texts.")
    parser.add_argument("--manifest", required=True, help="TSV file: announcement_id<TAB>path")
    parser.add_argument("--records", required=True, help="JSONL records with text.hash")
    parser.add_argument("--out", default="data/texts", help="Output directory (default: data/texts)")
    args = parser.parse_args()

    records = {rec["source"]["announcement_id"]: rec for rec in load_jsonl(args.records)}
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    entries: list[tuple[str, str]] = []
    with open(args.manifest, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                print(f"manifest:{lineno}: expected at least 2 tab-separated columns, got {len(parts)}")
                return 2
            entries.append((parts[0].strip(), parts[1].strip()))

    ok, missing, mismatch, unknown = 0, [], [], []
    for announcement_id, rel_path in entries:
        rec = records.get(announcement_id)
        if rec is None:
            unknown.append(announcement_id)
            continue

        src = Path(rel_path)
        if not src.is_absolute():
            src = REPO_ROOT / src
        if not src.exists():
            missing.append(f"{announcement_id} -> {src}")
            continue

        expected = rec["text"]["hash"]
        actual = sha256_of(src)
        if actual != expected:
            mismatch.append(f"{announcement_id}: expected {expected[:19]}… got {actual[:19]}…")
            continue

        shutil.copyfile(src, out_dir / f"{announcement_id}.txt")
        ok += 1

    print(f"staged   : {ok}")
    print(f"missing  : {len(missing)}")
    print(f"mismatch : {len(mismatch)}")
    print(f"unknown  : {len(unknown)}")
    for label, items in (("missing", missing), ("mismatch", mismatch), ("unknown", unknown)):
        for item in items:
            print(f"  {label}: {item}")

    if mismatch:
        print("\nA hash mismatch means the text differs from the annotated version.")
        print("Do not annotate it: find the correct version, or flag the record for review.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
