from __future__ import annotations

import base64
import json
from pathlib import Path

import fitz  # PyMuPDF

from common import build_parser, ensure_dir, parse_pages


def json_safe(obj):  # type: ignore[return-type]
    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [json_safe(v) for v in obj]
    if isinstance(obj, bytes):
        return {"_type": "bytes", "base64": base64.b64encode(obj).decode("ascii"), "length": len(obj)}
    return obj


def main() -> int:
    parser = build_parser("Extract text/blocks/images with PyMuPDF")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = args.out / "pymupdf"
    text_dir = ensure_dir(out_root / "text")
    blocks_dir = ensure_dir(out_root / "blocks")
    images_dir = ensure_dir(out_root / "images")

    doc = fitz.open(pdf_path)
    pages = parse_pages(args.pages, doc.page_count)
    if not pages:
        pages = list(range(doc.page_count))

    summary = {
        "pdf": str(pdf_path),
        "page_count": doc.page_count,
        "pages": [],
    }

    for page_index in pages:
        page = doc.load_page(page_index)
        page_number = page_index + 1

        text = page.get_text("text")
        (text_dir / f"page_{page_number:03d}.txt").write_text(text, encoding="utf-8")

        blocks = page.get_text("dict")
        blocks = json_safe(blocks)
        (blocks_dir / f"page_{page_number:03d}.json").write_text(
            json.dumps(blocks, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        image_entries = []
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            pix = fitz.Pixmap(doc, xref)
            if pix.n - pix.alpha >= 4:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            image_path = images_dir / f"page_{page_number:03d}_img_{img_index:02d}.png"
            pix.save(image_path)
            image_entries.append(str(image_path))

        summary["pages"].append(
            {
                "page": page_number,
                "text_chars": len(text),
                "blocks": len(blocks.get("blocks", [])),
                "images": image_entries,
            }
        )

    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote PyMuPDF outputs to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



