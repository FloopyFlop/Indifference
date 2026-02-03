from __future__ import annotations

import argparse
from pathlib import Path


def parse_pages(pages: str | None, max_pages: int | None = None) -> list[int]:
    if not pages:
        if max_pages is None:
            return []
        return list(range(max_pages))
    pages = pages.strip()
    result: list[int] = []
    for part in pages.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start = int(start_s)
            end = int(end_s)
            if end < start:
                start, end = end, start
            result.extend(range(start, end + 1))
        else:
            result.append(int(part))
    # convert to 0-based indexes
    zero_based = sorted({p - 1 for p in result if p > 0})
    if max_pages is not None:
        zero_based = [p for p in zero_based if p < max_pages]
    return zero_based


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def build_parser(desc: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=desc)
    parser.add_argument(
        "--pdf",
        type=Path,
        default=Path("data/JAC2980051.pdf"),
        help="Path to PDF.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("outputs"),
        help="Output directory.",
    )
    parser.add_argument(
        "--pages",
        type=str,
        default=None,
        help="1-based pages list, e.g. '1-3,7'. Default: all pages.",
    )
    return parser
