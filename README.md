# pdf-diff

![Architecture](docs/architecture.svg)

A command-line PDF utility with two subcommands:

| Command | Description |
|---|---|
| `pdf-diff read` | Extract and print the text content of a single PDF |
| `pdf-diff diff` | Compare two PDF documents line by line |

## Installation

Requires Python ≥ 3.10.

```bash
pip install -e .
```

Or with [uv](https://github.com/astral-sh/uv):

```bash
uv sync
```

## Usage

### `read` — extract text from a PDF

```bash
# Print all text
pdf-diff read document.pdf

# Print with line numbers
pdf-diff read -n document.pdf

# Read only pages 2–4
pdf-diff read --page-range 2-4 document.pdf

# Write output to a file
pdf-diff read -o extracted.txt document.pdf
```

**Options**

| Option | Description |
|---|---|
| `-n, --line-numbers` | Prefix each line with its global line number |
| `--page-range A-B` | Read only pages A through B, e.g. `2-4` |
| `-o, --output PATH` | Write output to a file instead of stdout |

---

### `diff` — compare two PDFs

```bash
# Basic comparison
pdf-diff diff document1.pdf document2.pdf

# Side-by-side two-column layout
pdf-diff diff -y document1.pdf document2.pdf

# Highlight changed words
pdf-diff diff --highlight document1.pdf document2.pdf

# Both at once
pdf-diff diff -y --highlight document1.pdf document2.pdf

# Unified patch format
pdf-diff diff --format unified document1.pdf document2.pdf

# JSON output
pdf-diff diff --format json document1.pdf document2.pdf

# Restrict to pages 2–5
pdf-diff diff --page-range 2-5 document1.pdf document2.pdf

# Write to file
pdf-diff diff -o diff.txt document1.pdf document2.pdf
```

**Options**

| Option | Description |
|---|---|
| `--format [text\|unified\|json]` | Output format (default: `text`) |
| `-y, --side-by-side` | Two-column layout |
| `--width N` | Terminal width for side-by-side (auto-detected by default) |
| `--highlight` | ANSI colour-highlight changed words/characters |
| `--highlight-mode [word\|char]` | Granularity of highlighting (default: `word`) |
| `--ignore-whitespace` | Collapse whitespace before comparing |
| `--ignore-case` | Case-insensitive comparison |
| `-C, --context N` | Show N unchanged lines around each diff block |
| `--page-range A-B` | Compare only pages A through B |
| `-o, --output PATH` | Write output to a file instead of stdout |

## Output formats

**`text`** (default) — human-readable sequential list with line and page references.

**`unified`** — standard unified-diff format compatible with `patch(1)`.

**`json`** — structured JSON:

```json
{
  "file1": "doc1.pdf",
  "file2": "doc2.pdf",
  "total_differences": 2,
  "diffs": [
    {
      "type": "replace",
      "line_file1": 12,
      "line_file2": 12,
      "page_file1": 1,
      "page_file2": 1,
      "content_file1": ["old line text"],
      "content_file2": ["new line text"]
    }
  ]
}
```

`type` is one of `replace`, `insert`, or `delete`.

## Colour highlighting

When `--highlight` is active and output is a terminal:

| Colour | Meaning |
|---|---|
| Red background | Text removed |
| Green background | Text added |
| Yellow background | Text changed within a line |

Disable with the `NO_COLOR` environment variable:

```bash
NO_COLOR=1 pdf-diff diff --highlight doc1.pdf doc2.pdf
```

## Limitations

- **Image-only PDFs** (scanned without a text layer) produce no output. Use [ocrmypdf](https://github.com/ocrmypdf/OCRmyPDF) first.
- Line layout depends on pdfplumber's extraction, which may differ from the visual layout for complex multi-column documents.

## Running the tests

Requires `reportlab` (generates PDF fixtures at runtime — no external PDF files needed):

```bash
uv sync --dev
uv run pytest tests/ -v
```

## Project layout

```
pdf_diff/
    __init__.py         package init
    extractor.py        PDF text extraction (pdfplumber wrapper)
    differ.py           line-level diff (difflib wrapper)
    highlighter.py      ANSI colour helpers and intra-line diff
    formatter.py        text / unified / json output renderers
    side_by_side.py     two-column layout engine
    cli.py              click CLI (read + diff subcommands)
    __main__.py         entry point (python -m pdf_diff)
tests/
    conftest.py         shared PDF-generation fixtures
    test_extractor.py
    test_differ.py
    test_highlighter.py
    test_formatter.py
    test_side_by_side.py
    test_cli.py
```

## License

MIT — see [LICENSE](LICENSE).
