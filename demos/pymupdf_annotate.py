from __future__ import annotations

from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image, ImageDraw

from common import build_parser, ensure_dir, parse_pages


def main() -> int:
    parser = build_parser("Annotate layout blocks with PyMuPDF")
    parser.add_argument("--zoom", type=float, default=2.0, help="Render zoom scale.")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = ensure_dir(args.out / "pymupdf_annotate")

    doc = fitz.open(pdf_path)
    pages = parse_pages(args.pages, doc.page_count)
    if not pages:
        pages = list(range(doc.page_count))

    mat = fitz.Matrix(args.zoom, args.zoom)

    for page_index in pages:
        page = doc.load_page(page_index)
        page_number = page_index + 1

        pix = page.get_pixmap(matrix=mat)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        draw = ImageDraw.Draw(img)

        blocks = page.get_text("dict").get("blocks", [])
        for block in blocks:
            bbox = block.get("bbox")
            if not bbox:
                continue
            x0, y0, x1, y1 = [v * args.zoom for v in bbox]
            block_type = block.get("type")
            if block_type == 0:
                color = "#2e7d32"  # text
            elif block_type == 1:
                color = "#1565c0"  # image
            else:
                color = "#6a1b9a"
            draw.rectangle([x0, y0, x1, y1], outline=color, width=2)

        out_path = out_root / f"page_{page_number:03d}.png"
        img.save(out_path)

    print(f"Wrote annotated images to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
