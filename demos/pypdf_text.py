from __future__ import annotations

import json
from pathlib import Path

from pypdf import PdfReader

from common import build_parser, ensure_dir, parse_pages


def main() -> int:
    parser = build_parser("Extract text with pypdf")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = ensure_dir(args.out / "pypdf")
    text_dir = ensure_dir(out_root / "text")

    reader = PdfReader(str(pdf_path))
    pages = parse_pages(args.pages, len(reader.pages))
    if not pages:
        pages = list(range(len(reader.pages)))

    summary = {"pdf": str(pdf_path), "pages": []}

    for page_index in pages:
        page = reader.pages[page_index]
        page_number = page_index + 1
        text = page.extract_text() or ""
        (text_dir / f"page_{page_number:03d}.txt").write_text(text, encoding="utf-8")
        summary["pages"].append({"page": page_number, "text_chars": len(text)})

    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote pypdf outputs to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
