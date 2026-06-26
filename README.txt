pdf-diff
========

A command-line tool that compares two PDF documents line by line and
shows the differences with line numbers, page references, and optional
colour highlighting.


INSTALLATION
------------

Install the dependencies into your project environment:

    uv pip install pdfplumber click

Or install the whole project (including the pdf-diff script):

    pip install -e .

To generate PDFs in the test suite you also need:

    pip install reportlab


USAGE
-----

Basic comparison (sequential text output):

    pdf-diff document1.pdf document2.pdf

Side-by-side two-column layout:

    pdf-diff -y document1.pdf document2.pdf

Highlight changed words within each line:

    pdf-diff --highlight document1.pdf document2.pdf

Both at once:

    pdf-diff -y --highlight document1.pdf document2.pdf

Unified-patch (git-diff-style) output:

    pdf-diff --format unified document1.pdf document2.pdf

JSON output (machine-readable):

    pdf-diff --format json document1.pdf document2.pdf

Compare only pages 2 through 5:

    pdf-diff --page-range 2-5 document1.pdf document2.pdf

Write results to a file instead of stdout:

    pdf-diff -o diff.txt document1.pdf document2.pdf


OPTIONS
-------

  FILE1 FILE2               Two PDF files to compare (required)

  -o, --output PATH         Write output to a file instead of stdout

  --page-range A-B          Restrict comparison to pages A through B,
                            e.g. --page-range 1-5

  --ignore-whitespace       Collapse whitespace runs before comparing
                            (tabs, multiple spaces, etc.)

  --ignore-case             Case-insensitive comparison

  -C, --context N           Show N unchanged lines of context around
                            each difference block (default: 0)

  --format [text|unified|json]
                            Output format (default: text)
                              text    — human-readable sequential list
                              unified — patch-compatible unified diff
                              json    — machine-readable JSON

  -y, --side-by-side        Two-column layout; implies --format text

  --width N                 Override terminal width for the side-by-side
                            layout (auto-detected by default)

  --highlight               ANSI colour-highlight the changed words or
                            characters within each line.  Disabled
                            automatically when output is not a TTY or
                            the NO_COLOR environment variable is set.

  --highlight-mode [word|char]
                            Granularity of intra-line highlighting
                              word — highlight changed words (default)
                              char — highlight individual characters

  --help                    Show this message and exit


OUTPUT FORMATS
--------------

text (default)
    Human-readable sequential list of differences.  Each block shows
    the location (line numbers and page numbers) followed by removed
    lines prefixed with "-" and added lines prefixed with "+".

unified
    Standard unified-diff format compatible with patch(1) and most
    code-review tools.  Lines removed from FILE1 are prefixed "-",
    lines added in FILE2 are prefixed "+".

json
    Structured JSON object:

        {
          "file1": "path/to/first.pdf",
          "file2": "path/to/second.pdf",
          "total_differences": 3,
          "diffs": [
            {
              "type": "replace",
              "line_file1": 12,
              "line_file2": 12,
              "page_file1": 1,
              "page_file2": 1,
              "content_file1": ["old line text"],
              "content_file2": ["new line text"]
            },
            ...
          ]
        }

    type is one of "replace", "insert", or "delete".


COLOUR HIGHLIGHTING
-------------------

When --highlight is used and output is a terminal:

    Red background    — text that was removed (delete)
    Green background  — text that was added (insert)
    Yellow background — text that changed within a line (replace)

Set the NO_COLOR environment variable to disable all colours:

    NO_COLOR=1 pdf-diff --highlight doc1.pdf doc2.pdf


LIMITATIONS
-----------

* Image-only PDFs (scanned documents without a text layer) will produce
  no extracted text.  Use an OCR tool such as ocrmypdf first.
* Very large PDFs may be slow; use --page-range to limit the scope.
* Line layout depends on pdfplumber's text extraction, which may differ
  from the visual layout for complex multi-column documents.


RUNNING THE TESTS
-----------------

    python3 -m pytest tests/ -v

The test suite generates temporary PDF fixtures at runtime using
reportlab.  No external PDF files are needed.


PROJECT LAYOUT
--------------

    pdf_diff/
        __init__.py       package init
        extractor.py      PDF text extraction (pdfplumber wrapper)
        differ.py         line-level diff (difflib wrapper)
        highlighter.py    ANSI colour helpers and intra-line diff
        formatter.py      text / unified / json output renderers
        side_by_side.py   two-column layout engine
        cli.py            click CLI definition
        __main__.py       entry point (python -m pdf_diff)
    tests/
        conftest.py       shared PDF-generation fixtures
        test_extractor.py tests for PDF text extraction
        test_differ.py    tests for diff logic
        test_highlighter.py tests for colour/intra-line highlighting
        test_formatter.py tests for all output formats
        test_side_by_side.py tests for side-by-side layout
        test_cli.py       end-to-end CLI tests
