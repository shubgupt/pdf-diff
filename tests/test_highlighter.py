"""Tests for pdf_diff.highlighter."""
from __future__ import annotations

import os
import unittest.mock as mock

import pytest
from pdf_diff import highlighter as hl


def _with_color(fn):
    """Run fn with color forced on."""
    with mock.patch.object(hl, "_color_enabled", return_value=True):
        return fn()


def _without_color(fn):
    """Run fn with color forced off."""
    with mock.patch.object(hl, "_color_enabled", return_value=False):
        return fn()


# ── color_enabled ────────────────────────────────────────────────────────────

def test_color_disabled_by_no_color_env(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    assert hl._color_enabled() is False


def test_color_disabled_when_not_tty(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    with mock.patch("sys.stdout") as m:
        m.isatty.return_value = False
        assert hl._color_enabled() is False


def test_color_enabled_when_tty(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    with mock.patch("sys.stdout") as m:
        m.isatty.return_value = True
        assert hl._color_enabled() is True


# ── helper wrappers ──────────────────────────────────────────────────────────

def test_bold_adds_codes():
    result = _with_color(lambda: hl.bold("text"))
    assert hl._BOLD in result and hl._RESET in result


def test_bold_passthrough_when_no_color():
    result = _without_color(lambda: hl.bold("text"))
    assert result == "text"


def test_red_adds_codes():
    result = _with_color(lambda: hl.red("x"))
    assert hl._RED in result


def test_green_adds_codes():
    result = _with_color(lambda: hl.green("x"))
    assert hl._GREEN in result


def test_dim_adds_codes():
    result = _with_color(lambda: hl.dim("x"))
    assert hl._DIM in result


# ── highlight_inline ─────────────────────────────────────────────────────────

def test_highlight_inline_no_color_returns_originals():
    result = _without_color(lambda: hl.highlight_inline("old text", "new text"))
    assert result == ("old text", "new text")


def test_highlight_inline_identical_strings_no_markup():
    old, new = _with_color(lambda: hl.highlight_inline("same", "same"))
    # Equal segments get no color codes
    assert hl._YELLOW not in old
    assert hl._RED not in old
    assert hl._GREEN not in new


def test_highlight_inline_changed_word_marked_yellow():
    old, new = _with_color(lambda: hl.highlight_inline("hello world", "hello earth"))
    assert hl._YELLOW in old
    assert hl._YELLOW in new


def test_highlight_inline_deleted_word_marked_red():
    old, new = _with_color(lambda: hl.highlight_inline("alpha beta", "alpha"))
    assert hl._RED in old


def test_highlight_inline_inserted_word_marked_green():
    old, new = _with_color(lambda: hl.highlight_inline("alpha", "alpha beta"))
    assert hl._GREEN in new


def test_highlight_inline_char_mode():
    old, new = _with_color(lambda: hl.highlight_inline("cat", "car", mode="char"))
    assert hl._YELLOW in old or hl._RED in old or hl._GREEN in new


def test_highlight_inline_preserves_unchanged_text():
    old, new = _with_color(lambda: hl.highlight_inline("hello world", "hello earth"))
    # "hello" is unchanged — should appear literally in both outputs
    assert "hello" in old
    assert "hello" in new
