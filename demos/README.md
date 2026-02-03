# PDF layout/OCR demos

This folder contains multiple extraction demos against a PDF (default: `data/JAC2980051.pdf`).

## Quick run (all demos)

```bash
uv run python demos/run_all.py
```

## Individual demos

```bash
uv run python demos/pymupdf_extract.py
uv run python demos/pymupdf_annotate.py
uv run python demos/pdfplumber_tables.py --debug-images
uv run python demos/camelot_tables.py
uv run python demos/tabula_tables.py
uv run python demos/pypdf_text.py
uv run python demos/opencv_table_lines.py
uv run python demos/ocr_tesseract.py
uv run python demos/unstructured_partition.py --strategy fast
```

## External dependencies (some demos)

- `camelot-py` may require Ghostscript for lattice extraction.
- `tabula-py` requires a Java runtime.
- `ocr_tesseract.py` requires:
  - `tesseract` executable
  - `pdftoppm` from Poppler

If a dependency is missing, the script will write an error into its `summary.json` under `outputs/`.

## Outputs

Outputs are written under `outputs/` with one subfolder per demo:

- `outputs/pymupdf/` text, blocks JSON, extracted images
- `outputs/pymupdf_annotate/` annotated layout images
- `outputs/pdfplumber_tables/` tables JSON, optional debug images
- `outputs/camelot/` tables CSV/JSON
- `outputs/tabula/` tables CSV/JSON
- `outputs/pypdf/` text extraction
- `outputs/opencv_lines/` line/table detections
- `outputs/tesseract/` OCR text + TSV
