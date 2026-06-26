from __future__ import annotations
import json

from .differ import DiffBlock
from .extractor import Line
from .highlighter import bold, dim, green, red, highlight_inline


# ── helpers ──────────────────────────────────────────────────────────────────

def _loc(lines: list[Line], side: int) -> str:
    if not lines:
        return ""
    pages = sorted({l.page for l in lines})
    page_str = f"p.{pages[0]}" if len(pages) == 1 else f"p.{pages[0]}-{pages[-1]}"
    nums = [l.number for l in lines]
    num_str = str(nums[0]) if len(nums) == 1 else f"{nums[0]}–{nums[-1]}"
    return f"Line{'s' if len(nums) > 1 else ''} {num_str} [{page_str}]"


def _prefix_lines(lines: list[Line], prefix: str, color_fn, highlight_partner: list[Line] | None, mode: str) -> list[str]:
    out = []
    for i, line in enumerate(lines):
        if highlight_partner and i < len(highlight_partner):
            text, _ = highlight_inline(line.text, highlight_partner[i].text, mode)
        else:
            text = line.text
        out.append(f"  {color_fn(prefix)} {text}")
    return out


# ── text (sequential) ────────────────────────────────────────────────────────

def format_text(
    blocks: list[DiffBlock],
    file1: str,
    file2: str,
    highlight: bool = False,
    highlight_mode: str = "word",
) -> str:
    lines = [
        f"{bold('---')} {file1}",
        f"{bold('+++')} {file2}",
        "",
    ]

    for block in blocks:
        loc1 = _loc(block.lines1, 1)
        loc2 = _loc(block.lines2, 2)

        if block.tag == "replace":
            label = loc1 or loc2
            lines.append(bold(label + ":"))
            if highlight:
                partner1 = block.lines2
                partner2 = block.lines1
            else:
                partner1 = partner2 = None
            for i, l in enumerate(block.lines1):
                txt = l.text
                if highlight and i < len(block.lines2):
                    txt, _ = highlight_inline(txt, block.lines2[i].text, highlight_mode)
                lines.append(f"  {red('-')} {txt}")
            for i, l in enumerate(block.lines2):
                txt = l.text
                if highlight and i < len(block.lines1):
                    _, txt = highlight_inline(block.lines1[i].text, txt, highlight_mode)
                lines.append(f"  {green('+')} {txt}")

        elif block.tag == "delete":
            lines.append(bold(f"{loc1} (deleted in file2):"))
            for l in block.lines1:
                lines.append(f"  {red('-')} {l.text}")

        elif block.tag == "insert":
            lines.append(bold(f"{loc2} (inserted in file2):"))
            for l in block.lines2:
                lines.append(f"  {green('+')} {l.text}")

        lines.append("")

    total = len(blocks)
    lines.append(dim(f"---\nSummary: {total} difference{'s' if total != 1 else ''} found."))
    return "\n".join(lines)


# ── unified ──────────────────────────────────────────────────────────────────

def format_unified(blocks: list[DiffBlock], file1: str, file2: str) -> str:
    lines = [f"--- {file1}", f"+++ {file2}"]
    for block in blocks:
        nums1 = [l.number for l in block.lines1]
        nums2 = [l.number for l in block.lines2]
        start1 = nums1[0] if nums1 else 0
        start2 = nums2[0] if nums2 else 0
        count1, count2 = len(nums1), len(nums2)
        lines.append(f"@@ -{start1},{count1} +{start2},{count2} @@")
        for l in block.lines1:
            lines.append(f"-{l.text}")
        for l in block.lines2:
            lines.append(f"+{l.text}")
    return "\n".join(lines)


# ── json ─────────────────────────────────────────────────────────────────────

def format_json(blocks: list[DiffBlock], file1: str, file2: str) -> str:
    diffs = []
    for block in blocks:
        entry = {
            "type": block.tag,
            "line_file1": block.lines1[0].number if block.lines1 else None,
            "line_file2": block.lines2[0].number if block.lines2 else None,
            "page_file1": block.lines1[0].page if block.lines1 else None,
            "page_file2": block.lines2[0].page if block.lines2 else None,
            "content_file1": [l.text for l in block.lines1],
            "content_file2": [l.text for l in block.lines2],
        }
        diffs.append(entry)
    return json.dumps({
        "file1": file1,
        "file2": file2,
        "total_differences": len(blocks),
        "diffs": diffs,
    }, indent=2)
