from __future__ import annotations

import json
from pathlib import Path

import camelot

from common import build_parser, ensure_dir, parse_pages


def extract_mode(pdf_path: Path, pages: str, flavor: str, out_root: Path) -> dict:
    out_dir = ensure_dir(out_root / flavor)
    summary = {"flavor": flavor, "tables": []}
    try:
        tables = camelot.read_pdf(str(pdf_path), pages=pages, flavor=flavor)
    except Exception as exc:  # noqa: BLE001
        summary["error"] = f"{type(exc).__name__}: {exc}"
        return summary

    for idx, table in enumerate(tables):
        csv_path = out_dir / f"table_{idx:02d}.csv"
        json_path = out_dir / f"table_{idx:02d}.json"
        table.df.to_csv(csv_path, index=False)
        json_path.write_text(table.df.to_json(orient="values"), encoding="utf-8")
        summary["tables"].append(
            {
                "index": idx,
                "shape": list(table.df.shape),
                "csv": str(csv_path),
                "json": str(json_path),
                "page": table.page,
            }
        )

    return summary


def main() -> int:
    parser = build_parser("Extract tables with Camelot")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = ensure_dir(args.out / "camelot")

    if args.pages:
        pages_str = args.pages
    else:
        pages_str = "all"

    summary = {
        "pdf": str(pdf_path),
        "pages": pages_str,
        "results": [],
    }

    for flavor in ["lattice", "stream"]:
        summary["results"].append(extract_mode(pdf_path, pages_str, flavor, out_root))

    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote Camelot outputs to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
