#!/usr/bin/env python3
"""Resolve announcement PDFs through Eastmoney and extract plain text.

Why not the exchange PDF links directly: the SSE static host serves a JavaScript
anti-bot challenge (HTTP 200, ``text/html``, ~3.8 KB) and SZSE returns 403 to plain
requests. Eastmoney mirrors the same public disclosures and exposes a simple JSON API
plus directly downloadable PDFs, so this script uses it as the resolver.

For each row in candidates.tsv:
  1. query the Eastmoney announcement API for the stock on the announcement date
     (±1 day, since night-time announcements can be filed the next day);
  2. pick the item whose title best matches the candidate title (character ratio ≥ 0.85);
  3. download ``https://pdf.dfcfw.com/pdf/H2_<art_code>_1.pdf``;
  4. extract text in a child process with pypdfium2 (fallback: pdfminer.six), so a
     malformed PDF cannot take down the whole batch;
  5. write texts/<announcement_id>.txt and record the SHA-256 in manifest.tsv.

Texts are kept out of the public repository (see .gitignore). Only the annotations and
metadata are released; full text goes to the gated Hugging Face dataset.

Usage:
    python scripts/fetch_pdf_text.py --candidates data/pilot/candidates.tsv --out data/pilot --limit 5
    python scripts/fetch_pdf_text.py --candidates data/pilot/candidates.tsv --out data/pilot
"""

from __future__ import annotations

import argparse
import csv
import difflib
import hashlib
import json
import random
import ssl
import subprocess
import sys
import unicodedata
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date as date_cls, timedelta
from pathlib import Path

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 CFAEE-research/0.1"
)
EM_API = "https://np-anotice-stock.eastmoney.com/api/security/ann"
EM_PDF = "https://pdf.dfcfw.com/pdf/H2_{art}_1.pdf"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def http_get(url: str, timeout: int = 40, retries: int = 3) -> bytes:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT, "Referer": "https://data.eastmoney.com/"}
            )
            with urllib.request.urlopen(request, timeout=timeout, context=CTX) as response:
                return response.read()
        except Exception as exc:  # noqa: BLE001 - retried below
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise last  # type: ignore[misc]


def norm(text: str) -> str:
    # NFKC folds full-width parentheses/colons/etc. to ASCII, which matters because the
    # exchange and Eastmoney disagree on （） vs ().
    return "".join(unicodedata.normalize("NFKC", str(text)).replace("：", ":").split())


def title_score(want: str, candidate: str) -> float:
    want_n, cand_n = norm(want), norm(candidate)
    core = cand_n.split(":", 1)[1] if ":" in cand_n else cand_n
    if want_n in cand_n or cand_n in want_n or want_n in core or core in want_n:
        return 0.99
    return difflib.SequenceMatcher(None, want_n, core).ratio()


def em_lookup(code: str, day: str, title: str) -> tuple[dict | None, float]:
    """Return (best_item, score) around the announcement date."""
    base = date_cls.fromisoformat(day)
    best_item, best_score = None, 0.0
    for offset in (0, -1, 1):
        d = base + timedelta(days=offset)
        params = (
            f"sr=-1&page_size=100&page_index=1&ann_type=A&client_source=web"
            f"&stock_list={code}&f_node=0&s_node=0"
            f"&begin_time={d.isoformat()}&end_time={d.isoformat()}"
        )
        raw = http_get(f"{EM_API}?{params}")
        payload = json.loads(raw.decode("utf-8"))
        items = (payload.get("data") or {}).get("list") or []
        for item in items:
            score = title_score(title, str(item.get("title", "")))
            if score > best_score:
                best_item, best_score = item, score
        if best_score >= 0.9:
            break
        time.sleep(random.uniform(0.2, 0.5))
    return best_item, best_score


def extract_text(pdf_path: Path, timeout: int = 120) -> str:
    """Run extraction in a child process; native crashes stay contained."""
    tmp = pdf_path.with_suffix(".extract.tmp")
    script = Path(__file__).with_name("pdf_extract.py")
    proc = subprocess.run(
        [sys.executable, str(script), str(pdf_path), str(tmp)],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if proc.returncode != 0 or not tmp.exists():
        detail = (proc.stderr or proc.stdout or "").strip().splitlines()
        raise RuntimeError(detail[-1][:300] if detail else f"extract exit {proc.returncode}")
    try:
        return tmp.read_text(encoding="utf-8")
    finally:
        tmp.unlink(missing_ok=True)


def process(row: dict, out_dir: Path) -> tuple[str, str]:
    announcement_id = row["announcement_id"]
    item, score = em_lookup(row["stock_code"], row["date"], row["title"])
    if item is None or score < 0.85:
        return announcement_id, f"no title match (best={score:.2f})"

    art = item.get("art_code")
    if not art:
        return announcement_id, "matched item has no art_code"

    pdf_dir = out_dir / "pdf"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / f"{announcement_id}.pdf"

    if not pdf_path.exists() or pdf_path.stat().st_size < 1024:
        data = http_get(EM_PDF.format(art=art))
        if not data.startswith(b"%PDF"):
            return announcement_id, f"not a PDF ({len(data)} bytes, art={art})"
        pdf_path.write_bytes(data)
        time.sleep(random.uniform(0.2, 0.6))

    try:
        text = extract_text(pdf_path)
    except Exception as exc:  # noqa: BLE001
        return announcement_id, f"extract error: {exc!r}"

    text = text.replace("\x00", "").strip()
    if len(text) < 80:
        return announcement_id, f"text too short ({len(text)} chars, likely scanned)"

    txt_dir = out_dir / "texts"
    txt_dir.mkdir(parents=True, exist_ok=True)
    (txt_dir / f"{announcement_id}.txt").write_text(text + "\n", encoding="utf-8")
    return announcement_id, ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch announcement text via Eastmoney.")
    parser.add_argument("--candidates", required=True)
    parser.add_argument("--out", default="data/pilot")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=40)
    args = parser.parse_args()

    out_dir = Path(args.out)
    with open(args.candidates, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if args.limit:
        rows = rows[: args.limit]

    txt_dir = out_dir / "texts"
    txt_dir.mkdir(parents=True, exist_ok=True)

    todo = [r for r in rows if not (txt_dir / f"{r['announcement_id']}.txt").exists()]
    print(f"candidates: {len(rows)}, to fetch: {len(todo)}, already present: {len(rows) - len(todo)}")

    fetched, failed = 0, {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(process, row, out_dir): row for row in todo}
        for future in as_completed(futures):
            row = futures[future]
            try:
                announcement_id, error = future.result()
            except Exception as exc:  # noqa: BLE001
                announcement_id, error = row["announcement_id"], f"unexpected: {exc!r}"
            if error:
                failed[announcement_id] = error
                print(f"  FAIL {announcement_id}: {error}")
            else:
                fetched += 1
                print(f"  ok   {announcement_id}")

    manifest_rows = []
    for row in rows:
        path = txt_dir / f"{row['announcement_id']}.txt"
        if path.exists():
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            manifest_rows.append((row["announcement_id"], str(path), "sha256:" + digest))
    manifest = out_dir / "manifest.tsv"
    with open(manifest, "w", encoding="utf-8", newline="") as f:
        f.write("# announcement_id\ttext_path\tsha256\n")
        for announcement_id, path, digest in manifest_rows:
            f.write(f"{announcement_id}\t{path}\t{digest}\n")

    if failed:
        with open(out_dir / "failures.tsv", "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t")
            writer.writerow(["announcement_id", "reason"])
            for announcement_id, reason in sorted(failed.items()):
                writer.writerow([announcement_id, reason])

    print(f"\nfetched: {fetched}, failed: {len(failed)}, manifest: {manifest} ({len(manifest_rows)})")
    if failed:
        print("failed ids:", ", ".join(sorted(failed)[:10]))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
