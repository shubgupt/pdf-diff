"""Tests for pdf_diff.side_by_side."""
from __future__ import annotations

import unittest.mock as mock

import pytest
from pdf_diff.extractor import Line
from pdf_diff.differ import DiffBlock
from pdf_diff.side_by_side import format_side_by_side
from pdf_diff import highlighter as hl


def _line(text: str, number: int = 1, page: int = 1) -> Line:
    return Line(number=number, page=page, text=text)


def _block(tag: str, lines1: list[Line], lines2: list[Line]) -> DiffBlock:
    return DiffBlock(tag=tag, lines1=lines1, lines2=lines2)


# ── structural tests ─────────────────────────────────────────────────────────

def test_output_is_string():
    blocks = [_block("replace", [_line("old")], [_line("new")])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=80)
    assert isinstance(out, str)


def test_output_contains_file_names():
    blocks = []
    out = format_side_by_side(blocks, "file_one.pdf", "file_two.pdf", width=80)
    assert "file_one.pdf" in out
    assert "file_two.pdf" in out


def test_divider_present():
    blocks = [_block("replace", [_line("a")], [_line("b")])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=80)
    # Column divider character
    assert "|" in out


def test_summary_line_present():
    blocks = [_block("delete", [_line("gone")], [])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=80)
    assert "difference" in out


def test_summary_plural_for_multiple():
    blocks = [
        _block("replace", [_line("old")], [_line("new")]),
        _block("insert", [], [_line("added")]),
    ]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=80)
    assert "2 differences" in out


def test_summary_singular_for_one():
    blocks = [_block("replace", [_line("x")], [_line("y")])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=80)
    assert "1 difference" in out


# ── content presence ─────────────────────────────────────────────────────────

def test_replace_shows_both_texts():
    blocks = [_block("replace", [_line("old text")], [_line("new text")])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=120)
    assert "old text" in out
    assert "new text" in out


def test_delete_shows_absent_marker():
    blocks = [_block("delete", [_line("deleted")], [])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=120)
    assert "---" in out


def test_insert_shows_absent_marker():
    blocks = [_block("insert", [], [_line("inserted")])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=120)
    assert "---" in out


# ── width control ────────────────────────────────────────────────────────────

def test_explicit_width_respected():
    blocks = [_block("replace", [_line("a")], [_line("b")])]
    out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=60)
    lines = out.split("\n")
    # Every line should fit within width + some ANSI overhead
    for line in lines:
        visible = "".join(
            c for c in line if ord(c) >= 32 or c == "\t"
        )
        # Strip ANSI escape sequences for length check
        import re
        visible = re.sub(r"\x1b\[[0-9;]*m", "", visible)
        assert len(visible) <= 65, f"Line too wide: {visible!r}"


def test_auto_width_used_when_none():
    blocks = []
    with mock.patch("pdf_diff.side_by_side.shutil.get_terminal_size", return_value=mock.MagicMock(columns=100)):
        out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=None)
    assert isinstance(out, str)


# ── highlight integration ────────────────────────────────────────────────────

def test_highlight_mode_does_not_crash():
    blocks = [_block("replace", [_line("hello world")], [_line("hello earth")])]
    with mock.patch.object(hl, "_color_enabled", return_value=True):
        out = format_side_by_side(blocks, "a.pdf", "b.pdf", width=120, highlight=True)
    assert "hello" in out
