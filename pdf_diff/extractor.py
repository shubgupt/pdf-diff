from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Line:
    number: int   # global 1-based line number
    page: int
    text: str


def extract(path: str, page_range: tuple[int, int] | None = None) -> list[Line]:
    try:
        import pdfplumber
    except ImportError:
        raise SystemExit("pdfplumber is required: pip install pdfplumber")

    lines: list[Line] = []
    global_num = 1

    with pdfplumber.open(path) as pdf:
        total = len(pdf.pages)
        start, end = (1, total) if page_range is None else page_range
        start = max(1, start)
        end = min(total, end)

        for page_idx in range(start - 1, end):
            page = pdf.pages[page_idx]
            text = page.extract_text() or ""
            for raw in text.split("\n"):
                lines.append(Line(global_num, page_idx + 1, raw))
                global_num += 1

    return lines
