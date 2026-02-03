from __future__ import annotations

import json
from pathlib import Path

import tabula

from common import build_parser, ensure_dir


def main() -> int:
    parser = build_parser("Extract tables with tabula-py (Java)")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = ensure_dir(args.out / "tabula")
    tables_dir = ensure_dir(out_root / "tables")

    pages_str = args.pages if args.pages else "all"
    summary = {"pdf": str(pdf_path), "pages": pages_str, "tables": []}

    try:
        dfs = tabula.read_pdf(
            str(pdf_path),
            pages=pages_str,
            multiple_tables=True,
            guess=True,
        )
    except Exception as exc:  # noqa: BLE001
        summary["error"] = f"{type(exc).__name__}: {exc}"
        (out_root / "summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Tabula failed: {summary['error']}")
        return 0

    for idx, df in enumerate(dfs):
        csv_path = tables_dir / f"table_{idx:02d}.csv"
        json_path = tables_dir / f"table_{idx:02d}.json"
        df.to_csv(csv_path, index=False)
        json_path.write_text(df.to_json(orient="values"), encoding="utf-8")
        summary["tables"].append(
            {"index": idx, "shape": list(df.shape), "csv": str(csv_path), "json": str(json_path)}
        )

    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote Tabula outputs to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
