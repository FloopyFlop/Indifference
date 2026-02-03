from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> int:
    print("\n$", " ".join(cmd))
    return subprocess.call(cmd)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run all PDF extraction demos")
    parser.add_argument("--pdf", type=Path, default=Path("data/JAC2980051.pdf"))
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    parser.add_argument("--pages", type=str, default=None)
    args = parser.parse_args()

    scripts = [
        "pymupdf_extract.py",
        "pymupdf_annotate.py",
        "pdfplumber_tables.py",
        "camelot_tables.py",
        "tabula_tables.py",
        "pypdf_text.py",
        "opencv_table_lines.py",
        "ocr_tesseract.py",
    ]

    base = Path(__file__).parent
    code = 0
    for script in scripts:
        cmd = [sys.executable, str(base / script), "--pdf", str(args.pdf), "--out", str(args.out)]
        if args.pages:
            cmd += ["--pages", args.pages]
        code = run(cmd)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
