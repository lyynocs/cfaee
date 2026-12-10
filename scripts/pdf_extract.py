#!/usr/bin/env python3
"""Extract text from one PDF. Run as a subprocess so a malformed PDF cannot crash
the batch fetcher (pypdfium2 is a native library and can segfault on bad input).

Usage:
    python scripts/pdf_extract.py <input.pdf> <output.txt>
"""

from __future__ import annotations

import sys
from pathlib import Path


def extract(pdf_path: Path) -> str:
    try:
        import pypdfium2 as pdfium
    except ImportError:
        pdfium = None
    if pdfium is not None:
        doc = pdfium.PdfDocument(str(pdf_path))
        try:
            return "\n".join(page.get_textpage().get_text_range() for page in doc)
        finally:
            doc.close()

    from pdfminer.high_level import extract_text

    return extract_text(str(pdf_path))


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: pdf_extract.py <input.pdf> <output.txt>", file=sys.stderr)
        return 2
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    text = extract(src)
    dst.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
