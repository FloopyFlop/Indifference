from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytesseract
from pdf2image import convert_from_path

from common import build_parser, ensure_dir, parse_pages


def main() -> int:
    parser = build_parser("OCR with Tesseract (requires tesseract + poppler)")
    parser.add_argument("--dpi", type=int, default=300, help="Render DPI for OCR.")
    parser.add_argument("--lang", type=str, default="eng", help="Tesseract language.")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = ensure_dir(args.out / "tesseract")
    text_dir = ensure_dir(out_root / "text")
    tsv_dir = ensure_dir(out_root / "tsv")

    if not shutil.which("tesseract"):
        msg = "Missing tesseract executable. Install it and re-run."
        (out_root / "summary.json").write_text(json.dumps({"error": msg}, indent=2), encoding="utf-8")
        print(msg)
        return 0
    if not shutil.which("pdftoppm"):
        msg = "Missing poppler (pdftoppm). Install it and re-run."
        (out_root / "summary.json").write_text(json.dumps({"error": msg}, indent=2), encoding="utf-8")
        print(msg)
        return 0

    # First render all pages or the selected set
    # pdf2image expects 1-based page numbers
    pages = parse_pages(args.pages, None)
    first_page = None
    last_page = None
    if pages:
        first_page = min(pages) + 1
        last_page = max(pages) + 1

    images = convert_from_path(
        str(pdf_path),
        dpi=args.dpi,
        first_page=first_page,
        last_page=last_page,
        fmt="png",
    )

    summary = {"pdf": str(pdf_path), "pages": [], "dpi": args.dpi, "lang": args.lang}

    for idx, image in enumerate(images):
        page_number = (first_page + idx) if first_page else (idx + 1)
        text = pytesseract.image_to_string(image, lang=args.lang)
        tsv = pytesseract.image_to_data(image, lang=args.lang, output_type=pytesseract.Output.DATAFRAME)

        (text_dir / f"page_{page_number:03d}.txt").write_text(text, encoding="utf-8")
        tsv_path = tsv_dir / f"page_{page_number:03d}.tsv"
        tsv.to_csv(tsv_path, sep="\t", index=False)

        summary["pages"].append({"page": page_number, "text_chars": len(text), "tsv": str(tsv_path)})

    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote Tesseract OCR outputs to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
