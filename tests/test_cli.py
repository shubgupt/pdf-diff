"""End-to-end CLI tests using click's test runner."""
from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

from pdf_diff.cli import main
from tests.conftest import write_pdf


@pytest.fixture
def runner():
    return CliRunner()


# ── identical PDFs ───────────────────────────────────────────────────────────

def test_identical_pdfs_no_diff(runner, identical_pdfs):
    a, b = identical_pdfs
    result = runner.invoke(main, [str(a), str(b)])
    assert result.exit_code == 0
    assert "No differences found" in result.output


# ── different PDFs, text format ──────────────────────────────────────────────

def test_different_pdfs_exit_zero(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, [str(a), str(b)])
    assert result.exit_code == 0


def test_text_output_contains_markers(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, [str(a), str(b)])
    assert "-" in result.output or "+" in result.output


def test_text_output_has_file_headers(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, [str(a), str(b)])
    assert str(a) in result.output or "a.pdf" in result.output


# ── unified format ───────────────────────────────────────────────────────────

def test_unified_format(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, ["--format", "unified", str(a), str(b)])
    assert result.exit_code == 0
    assert "---" in result.output
    assert "+++" in result.output
    assert "@@" in result.output


# ── json format ──────────────────────────────────────────────────────────────

def test_json_format_valid(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, ["--format", "json", str(a), str(b)])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert "diffs" in data
    assert "total_differences" in data


def test_json_identical_has_zero_diffs(runner, identical_pdfs):
    a, b = identical_pdfs
    result = runner.invoke(main, ["--format", "json", str(a), str(b)])
    # identical PDFs print "No differences found." not JSON — handle both
    if result.output.strip().startswith("{"):
        data = json.loads(result.output)
        assert data["total_differences"] == 0
    else:
        assert "No differences" in result.output


# ── side-by-side ─────────────────────────────────────────────────────────────

def test_side_by_side_flag(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, ["-y", "--width", "100", str(a), str(b)])
    assert result.exit_code == 0
    assert "|" in result.output


def test_side_by_side_with_highlight(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, ["-y", "--highlight", "--width", "100", str(a), str(b)])
    assert result.exit_code == 0


# ── ignore options ───────────────────────────────────────────────────────────

def test_ignore_case_makes_identical(runner, tmp_path):
    a = write_pdf(tmp_path / "lo.pdf", ["hello world"])
    b = write_pdf(tmp_path / "up.pdf", ["HELLO WORLD"])
    result = runner.invoke(main, ["--ignore-case", str(a), str(b)])
    assert result.exit_code == 0
    assert "No differences found" in result.output


def test_ignore_whitespace_makes_identical(runner, tmp_path):
    a = write_pdf(tmp_path / "tight.pdf", ["word1 word2"])
    b = write_pdf(tmp_path / "space.pdf", ["word1   word2"])
    result = runner.invoke(main, ["--ignore-whitespace", str(a), str(b)])
    assert result.exit_code == 0
    assert "No differences found" in result.output


# ── output to file ───────────────────────────────────────────────────────────

def test_output_to_file(runner, different_pdfs, tmp_path):
    a, b = different_pdfs
    out_file = tmp_path / "result.txt"
    result = runner.invoke(main, ["-o", str(out_file), str(a), str(b)])
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert len(content) > 0


# ── page range ───────────────────────────────────────────────────────────────

def test_page_range_option(runner, multipage_pdfs):
    a, b, _, _ = multipage_pdfs
    result = runner.invoke(main, ["--page-range", "1-1", str(a), str(b)])
    assert result.exit_code == 0


def test_invalid_page_range_errors(runner, identical_pdfs):
    a, b = identical_pdfs
    result = runner.invoke(main, ["--page-range", "notarange", str(a), str(b)])
    assert result.exit_code != 0


# ── error cases ──────────────────────────────────────────────────────────────

def test_missing_file_errors(runner, identical_pdfs):
    a, _ = identical_pdfs
    result = runner.invoke(main, [str(a), "/no/such/file.pdf"])
    assert result.exit_code != 0


def test_help_flag(runner):
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.output


# ── highlight mode ───────────────────────────────────────────────────────────

def test_highlight_word_mode(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, ["--highlight", "--highlight-mode", "word", str(a), str(b)])
    assert result.exit_code == 0


def test_highlight_char_mode(runner, different_pdfs):
    a, b = different_pdfs
    result = runner.invoke(main, ["--highlight", "--highlight-mode", "char", str(a), str(b)])
    assert result.exit_code == 0
