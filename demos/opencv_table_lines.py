from __future__ import annotations

from pathlib import Path

import cv2
import fitz
import numpy as np

from common import build_parser, ensure_dir, parse_pages


def detect_lines(gray: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # Invert for line detection
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Horizontal lines
    horiz = binary.copy()
    horiz_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
    horiz = cv2.erode(horiz, horiz_kernel, iterations=1)
    horiz = cv2.dilate(horiz, horiz_kernel, iterations=1)

    # Vertical lines
    vert = binary.copy()
    vert_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
    vert = cv2.erode(vert, vert_kernel, iterations=1)
    vert = cv2.dilate(vert, vert_kernel, iterations=1)

    return horiz, vert


def main() -> int:
    parser = build_parser("Detect table lines with OpenCV")
    parser.add_argument("--zoom", type=float, default=2.0, help="Render zoom scale.")
    args = parser.parse_args()

    pdf_path: Path = args.pdf
    out_root: Path = ensure_dir(args.out / "opencv_lines")

    doc = fitz.open(pdf_path)
    pages = parse_pages(args.pages, doc.page_count)
    if not pages:
        pages = list(range(doc.page_count))

    mat = fitz.Matrix(args.zoom, args.zoom)

    for page_index in pages:
        page = doc.load_page(page_index)
        page_number = page_index + 1
        pix = page.get_pixmap(matrix=mat)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        horiz, vert = detect_lines(gray)
        grid = cv2.add(horiz, vert)

        # Find contours of the grid to highlight table regions
        contours, _ = cv2.findContours(grid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        annotated = img.copy()
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if w < 50 or h < 20:
                continue
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 0, 255), 2)

        out_path = out_root / f"page_{page_number:03d}.png"
        cv2.imwrite(str(out_path), annotated)

    print(f"Wrote OpenCV line detections to {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
