from __future__ import annotations

import json
from pathlib import Path

import pdfplumber

from common import build_parser, ensure_dir, parse_pages


def main() -> int:
    parser = build_parser("Extract tables with pdfplumber")
    parser.add_argument("--debug-images", action="store_true", help="Write table debug images.")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = ensure_dir(args.out / "pdfplumber_tables")
    tables_dir = ensure_dir(out_root / "tables")
    debug_dir = ensure_dir(out_root / "debug_images")

    summary = {"pdf": str(pdf_path), "pages": []}

    with pdfplumber.open(pdf_path) as pdf:
        pages = parse_pages(args.pages, len(pdf.pages))
        if not pages:
            pages = list(range(len(pdf.pages)))

        for page_index in pages:
            page = pdf.pages[page_index]
            page_number = page_index + 1
            page_tables = []

            tables = page.find_tables()
            for t_index, table in enumerate(tables):
                data = table.extract()
                table_path = tables_dir / f"page_{page_number:03d}_table_{t_index:02d}.json"
                table_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                page_tables.append({"table": t_index, "rows": len(data), "file": str(table_path)})

            if args.debug_images:
                im = page.to_image(resolution=200)
                im.draw_rects([t.bbox for t in tables], stroke="red", fill=None)
                debug_path = debug_dir / f"page_{page_number:03d}.png"
                im.save(debug_path)

            summary["pages"].append(
                {"page": page_number, "tables": page_tables, "table_count": len(page_tables)}
            )

    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote pdfplumber outputs to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
