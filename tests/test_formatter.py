"""Tests for pdf_diff.formatter."""
from __future__ import annotations

import json
import unittest.mock as mock

import pytest
from pdf_diff.extractor import Line
from pdf_diff.differ import DiffBlock, diff
from pdf_diff import formatter as fmt
from pdf_diff import highlighter as hl


def _line(text: str, number: int = 1, page: int = 1) -> Line:
    return Line(number=number, page=page, text=text)


def _replace_block(old: str, new: str) -> DiffBlock:
    return DiffBlock(tag="replace", lines1=[_line(old, 1)], lines2=[_line(new, 1)])


def _delete_block(text: str) -> DiffBlock:
    return DiffBlock(tag="delete", lines1=[_line(text, 1)], lines2=[])


def _insert_block(text: str) -> DiffBlock:
    return DiffBlock(tag="insert", lines1=[], lines2=[_line(text, 1)])


# ── format_text ──────────────────────────────────────────────────────────────

def test_format_text_includes_file_headers():
    out = fmt.format_text([], "f1.pdf", "f2.pdf")
    assert "f1.pdf" in out
    assert "f2.pdf" in out


def test_format_text_replace_shows_minus_plus():
    blocks = [_replace_block("old line", "new line")]
    out = fmt.format_text(blocks, "a.pdf", "b.pdf")
    assert "old line" in out
    assert "new line" in out
    assert "-" in out
    assert "+" in out


def test_format_text_delete_block():
    blocks = [_delete_block("removed")]
    out = fmt.format_text(blocks, "a.pdf", "b.pdf")
    assert "removed" in out
    assert "-" in out


def test_format_text_insert_block():
    blocks = [_insert_block("added")]
    out = fmt.format_text(blocks, "a.pdf", "b.pdf")
    assert "added" in out
    assert "+" in out


def test_format_text_summary_line():
    blocks = [_replace_block("x", "y")]
    out = fmt.format_text(blocks, "a.pdf", "b.pdf")
    assert "1 difference" in out


def test_format_text_plural_summary():
    blocks = [_replace_block("x", "y"), _insert_block("z")]
    out = fmt.format_text(blocks, "a.pdf", "b.pdf")
    assert "2 differences" in out


def test_format_text_highlight_calls_highlight_inline():
    blocks = [_replace_block("old word", "new word")]
    with mock.patch.object(hl, "_color_enabled", return_value=True):
        out = fmt.format_text(blocks, "a.pdf", "b.pdf", highlight=True)
    # The output exists and contains the texts
    assert "old" in out
    assert "new" in out


# ── format_unified ───────────────────────────────────────────────────────────

def test_format_unified_header():
    out = fmt.format_unified([], "a.pdf", "b.pdf")
    assert out.startswith("--- a.pdf")
    assert "+++ b.pdf" in out


def test_format_unified_hunk_marker():
    blocks = [_replace_block("old", "new")]
    out = fmt.format_unified(blocks, "a.pdf", "b.pdf")
    assert "@@" in out


def test_format_unified_minus_prefix():
    blocks = [_replace_block("old", "new")]
    out = fmt.format_unified(blocks, "a.pdf", "b.pdf")
    assert "-old" in out


def test_format_unified_plus_prefix():
    blocks = [_replace_block("old", "new")]
    out = fmt.format_unified(blocks, "a.pdf", "b.pdf")
    assert "+new" in out


# ── format_json ──────────────────────────────────────────────────────────────

def test_format_json_is_valid_json():
    blocks = [_replace_block("old", "new")]
    out = fmt.format_json(blocks, "a.pdf", "b.pdf")
    data = json.loads(out)
    assert isinstance(data, dict)


def test_format_json_top_level_keys():
    out = fmt.format_json([], "a.pdf", "b.pdf")
    data = json.loads(out)
    assert set(data.keys()) >= {"file1", "file2", "total_differences", "diffs"}


def test_format_json_total_differences():
    blocks = [_replace_block("x", "y"), _delete_block("z")]
    out = fmt.format_json(blocks, "a.pdf", "b.pdf")
    data = json.loads(out)
    assert data["total_differences"] == 2


def test_format_json_diff_type_field():
    out = fmt.format_json([_insert_block("hi")], "a.pdf", "b.pdf")
    data = json.loads(out)
    assert data["diffs"][0]["type"] == "insert"


def test_format_json_content_fields():
    out = fmt.format_json([_replace_block("old", "new")], "a.pdf", "b.pdf")
    data = json.loads(out)
    diff = data["diffs"][0]
    assert diff["content_file1"] == ["old"]
    assert diff["content_file2"] == ["new"]


def test_format_json_empty_blocks():
    out = fmt.format_json([], "a.pdf", "b.pdf")
    data = json.loads(out)
    assert data["diffs"] == []
    assert data["total_differences"] == 0
