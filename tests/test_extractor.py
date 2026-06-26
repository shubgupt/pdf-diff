"""Tests for pdf_diff.extractor."""
from __future__ import annotations

import pytest
from tests.conftest import write_pdf
from pdf_diff.extractor import extract, Line


def test_extract_returns_lines(identical_pdfs):
    a, _ = identical_pdfs
    lines = extract(str(a))
    assert len(lines) > 0
    assert all(isinstance(l, Line) for l in lines)


def test_line_numbers_are_sequential(identical_pdfs):
    a, _ = identical_pdfs
    lines = extract(str(a))
    for i, l in enumerate(lines, 1):
        assert l.number == i


def test_extracted_text_matches_input(tmp_path):
    content = ["Hello world", "Second line", "Third line"]
    p = write_pdf(tmp_path / "t.pdf", content)
    lines = extract(str(p))
    texts = [l.text for l in lines]
    for expected in content:
        assert any(expected in t for t in texts), f"{expected!r} not found in {texts}"


def test_page_numbers_start_at_one(identical_pdfs):
    a, _ = identical_pdfs
    lines = extract(str(a))
    assert lines[0].page == 1


def test_page_range_limits_extraction(multipage_pdfs, tmp_path):
    a, b, _, _ = multipage_pdfs
    all_lines = extract(str(a))
    page_range_lines = extract(str(a), page_range=(1, 1))
    assert len(page_range_lines) < len(all_lines)
    assert all(l.page == 1 for l in page_range_lines)


def test_extract_missing_file_raises():
    with pytest.raises(Exception):
        extract("/nonexistent/path/file.pdf")


def test_line_dataclass_fields():
    l = Line(number=5, page=2, text="hello")
    assert l.number == 5
    assert l.page == 2
    assert l.text == "hello"
