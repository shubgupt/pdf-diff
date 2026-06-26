from __future__ import annotations
import shutil

from .differ import DiffBlock
from .extractor import Line
from .highlighter import bold, dim, red, green, highlight_inline


_ABSENT = dim("(absent)")


def _truncate(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    return text[: width - 1] + "…"


def _cell(line: Line | None, col_width: int, color_fn=None, text_override: str | None = None) -> str:
    if line is None:
        return _ABSENT.ljust(col_width)
    num = f"{line.number:>4}  [p.{line.page}] "
    available = col_width - len(num)
    txt = text_override if text_override is not None else line.text
    txt = _truncate(txt, max(available, 0))
    raw = num + txt
    if color_fn:
        raw = color_fn(raw)
    return raw.ljust(col_width)


def format_side_by_side(
    blocks: list[DiffBlock],
    file1: str,
    file2: str,
    width: int | None = None,
    highlight: bool = False,
    highlight_mode: str = "word",
) -> str:
    terminal_width = width or shutil.get_terminal_size((120, 40)).columns
    divider_width = 3
    col_width = (terminal_width - divider_width) // 2

    header_l = _truncate(f"--- {file1}", col_width)
    header_r = _truncate(f"+++ {file2}", col_width)
    sep = "─" * col_width + "┼" + "─" * col_width

    output = [
        bold(header_l.ljust(col_width)) + " | " + bold(header_r),
        dim(sep),
    ]

    for block in blocks:
        lines1, lines2 = block.lines1, block.lines2
        max_len = max(len(lines1), len(lines2), 1)

        for i in range(max_len):
            l1 = lines1[i] if i < len(lines1) else None
            l2 = lines2[i] if i < len(lines2) else None

            if block.tag == "equal":
                left = _cell(l1, col_width)
                right = _cell(l2, col_width)
            elif block.tag == "replace":
                if highlight and l1 and l2:
                    ht1, ht2 = highlight_inline(l1.text, l2.text, highlight_mode)
                else:
                    ht1 = l1.text if l1 else ""
                    ht2 = l2.text if l2 else ""
                left = _cell(l1, col_width, red, ht1) if l1 else " " * col_width
                right = _cell(l2, col_width, green, ht2) if l2 else " " * col_width
            elif block.tag == "delete":
                left = _cell(l1, col_width, red)
                right = (" " * (col_width // 2 - 4) + dim("[---]")).ljust(col_width)
            elif block.tag == "insert":
                left = (" " * (col_width // 2 - 4) + dim("[---]")).ljust(col_width)
                right = _cell(l2, col_width, green)
            else:
                left = right = " " * col_width

            output.append(left + " | " + right)

    diff_count = sum(1 for b in blocks if b.tag != "equal")
    output.append(dim(sep))
    output.append(dim(f"Summary: {diff_count} difference{'s' if diff_count != 1 else ''} found."))
    return "\n".join(output)
