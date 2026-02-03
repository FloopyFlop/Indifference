from __future__ import annotations

import json
from pathlib import Path

from common import build_parser, ensure_dir


def main() -> int:
    parser = build_parser("Partition PDF with unstructured")
    parser.add_argument("--strategy", type=str, default="fast", help="fast or hi_res")
    args = parser.parse_args()

    try:
        from unstructured.partition.pdf import partition_pdf
    except Exception as exc:  # noqa: BLE001
        msg = f"unstructured import failed: {type(exc).__name__}: {exc}"
        out_root = ensure_dir(args.out / "unstructured")
        (out_root / "summary.json").write_text(json.dumps({"error": msg}, indent=2), encoding="utf-8")
        print(msg)
        return 0

    out_root = ensure_dir(args.out / "unstructured")

    elements = partition_pdf(filename=str(args.pdf), strategy=args.strategy)
    data = [e.to_dict() for e in elements]

    (out_root / "elements.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    summary = {"pdf": str(args.pdf), "elements": len(data), "strategy": args.strategy}
    (out_root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote unstructured outputs to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
