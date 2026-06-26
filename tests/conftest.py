"""Shared fixtures: generate minimal PDF files in a temp directory."""
from __future__ import annotations

import io
import tempfile
from pathlib import Path

import pytest


def _make_pdf(lines: list[str]) -> bytes:
    """Return PDF bytes containing the given lines using reportlab."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import LETTER

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=LETTER)
    y = 750
    for line in lines:
        c.drawString(50, y, line)
        y -= 14
        if y < 50:
            c.showPage()
            y = 750
    c.save()
    return buf.getvalue()


def write_pdf(path: Path, lines: list[str]) -> Path:
    path.write_bytes(_make_pdf(lines))
    return path


@pytest.fixture
def tmp_dir(tmp_path):
    return tmp_path


@pytest.fixture
def identical_pdfs(tmp_path):
    lines = ["Line one", "Line two", "Line three"]
    a = write_pdf(tmp_path / "a.pdf", lines)
    b = write_pdf(tmp_path / "b.pdf", lines)
    return a, b


@pytest.fixture
def different_pdfs(tmp_path):
    lines_a = ["Alpha line", "Same line", "Old line", "Only in A"]
    lines_b = ["Alpha line", "Same line", "New line", "Only in B", "Extra in B"]
    a = write_pdf(tmp_path / "a.pdf", lines_a)
    b = write_pdf(tmp_path / "b.pdf", lines_b)
    return a, b


@pytest.fixture
def multipage_pdfs(tmp_path):
    # 80 lines forces a second page at reportlab's default spacing
    lines_a = [f"Page content line {i}" for i in range(80)]
    lines_b = lines_a[:40] + ["CHANGED LINE"] + lines_a[41:]
    a = write_pdf(tmp_path / "mp_a.pdf", lines_a)
    b = write_pdf(tmp_path / "mp_b.pdf", lines_b)
    return a, b, lines_a, lines_b
