from __future__ import annotations
import sys
import click

from .extractor import extract
from .differ import diff
from .formatter import format_text, format_unified, format_json
from .side_by_side import format_side_by_side


def _parse_page_range(value: str | None) -> tuple[int, int] | None:
    if value is None:
        return None
    parts = value.split("-")
    if len(parts) != 2:
        raise click.BadParameter("Use format A-B, e.g. 1-5")
    try:
        return int(parts[0]), int(parts[1])
    except ValueError:
        raise click.BadParameter("Page range must be integers, e.g. 1-5")


@click.command()
@click.argument("file1", type=click.Path(exists=True))
@click.argument("file2", type=click.Path(exists=True))
@click.option("--output", "-o", default=None, help="Write results to a file.")
@click.option("--page-range", default=None, help="Compare only pages A-B, e.g. 1-5.")
@click.option("--ignore-whitespace", is_flag=True, help="Treat whitespace runs as equivalent.")
@click.option("--ignore-case", is_flag=True, help="Case-insensitive comparison.")
@click.option("--context", "-C", default=0, type=int, help="Show N unchanged lines around each diff block.")
@click.option("--format", "fmt", default="text", type=click.Choice(["text", "unified", "json"]), show_default=True)
@click.option("--side-by-side", "-y", "side_by_side", is_flag=True, help="Two-column layout.")
@click.option("--width", default=None, type=int, help="Terminal width for side-by-side (auto-detected by default).")
@click.option("--highlight", is_flag=True, help="Highlight differing words/characters.")
@click.option("--highlight-mode", default="word", type=click.Choice(["word", "char"]), show_default=True)
def main(file1, file2, output, page_range, ignore_whitespace, ignore_case, context, fmt, side_by_side, width, highlight, highlight_mode):
    """Compare two PDF documents line by line."""

    page_range_parsed = _parse_page_range(page_range)

    # extract
    try:
        lines1 = extract(file1, page_range_parsed)
        lines2 = extract(file2, page_range_parsed)
    except Exception as e:
        click.echo(f"Error reading PDFs: {e}", err=True)
        sys.exit(1)

    if not lines1 and not lines2:
        click.echo("Warning: no text extracted. PDFs may be image-only (no text layer).", err=True)
        sys.exit(2)

    # normalise for comparison
    def normalise(text: str) -> str:
        import re
        if ignore_whitespace:
            text = re.sub(r"\s+", " ", text).strip()
        if ignore_case:
            text = text.lower()
        return text

    if ignore_whitespace or ignore_case:
        from copy import copy
        from .extractor import Line as L
        lines1 = [L(l.number, l.page, normalise(l.text)) for l in lines1]
        lines2 = [L(l.number, l.page, normalise(l.text)) for l in lines2]

    # diff
    blocks = diff(lines1, lines2)

    if not blocks:
        result = "No differences found."
    elif side_by_side and fmt == "text":
        result = format_side_by_side(blocks, file1, file2, width=width, highlight=highlight, highlight_mode=highlight_mode)
    elif fmt == "unified":
        result = format_unified(blocks, file1, file2)
    elif fmt == "json":
        result = format_json(blocks, file1, file2)
    else:
        result = format_text(blocks, file1, file2, highlight=highlight, highlight_mode=highlight_mode)

    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(result + "\n")
    else:
        click.echo(result)
