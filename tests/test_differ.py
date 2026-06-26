"""Tests for pdf_diff.differ."""
from __future__ import annotations

import pytest
from pdf_diff.extractor import Line
from pdf_diff.differ import diff, DiffBlock


def _lines(texts: list[str], page: int = 1) -> list[Line]:
    return [Line(number=i + 1, page=page, text=t) for i, t in enumerate(texts)]


def test_identical_texts_produce_no_blocks():
    l1 = _lines(["a", "b", "c"])
    l2 = _lines(["a", "b", "c"])
    assert diff(l1, l2) == []


def test_single_replacement():
    l1 = _lines(["same", "old", "same"])
    l2 = _lines(["same", "new", "same"])
    blocks = diff(l1, l2)
    assert len(blocks) == 1
    assert blocks[0].tag == "replace"
    assert blocks[0].lines1[0].text == "old"
    assert blocks[0].lines2[0].text == "new"


def test_deletion_detected():
    l1 = _lines(["a", "b", "c"])
    l2 = _lines(["a", "c"])
    blocks = diff(l1, l2)
    assert any(b.tag == "delete" for b in blocks)


def test_insertion_detected():
    l1 = _lines(["a", "c"])
    l2 = _lines(["a", "b", "c"])
    blocks = diff(l1, l2)
    assert any(b.tag == "insert" for b in blocks)


def test_blocks_are_diffblock_instances():
    l1 = _lines(["x"])
    l2 = _lines(["y"])
    blocks = diff(l1, l2)
    assert all(isinstance(b, DiffBlock) for b in blocks)


def test_empty_vs_nonempty():
    l1 = []
    l2 = _lines(["inserted"])
    blocks = diff(l1, l2)
    assert len(blocks) == 1
    assert blocks[0].tag == "insert"


def test_nonempty_vs_empty():
    l1 = _lines(["deleted"])
    l2 = []
    blocks = diff(l1, l2)
    assert len(blocks) == 1
    assert blocks[0].tag == "delete"


def test_multiple_diff_regions():
    l1 = _lines(["same", "old1", "same", "old2", "same"])
    l2 = _lines(["same", "new1", "same", "new2", "same"])
    blocks = diff(l1, l2)
    assert len(blocks) == 2
    assert all(b.tag == "replace" for b in blocks)


def test_diff_block_lines_preserved():
    l1 = _lines(["alpha", "beta"])
    l2 = _lines(["alpha", "gamma"])
    blocks = diff(l1, l2)
    assert blocks[0].lines1[0].text == "beta"
    assert blocks[0].lines2[0].text == "gamma"
