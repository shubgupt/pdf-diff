from __future__ import annotations
import difflib
from dataclasses import dataclass

from .extractor import Line


@dataclass
class DiffBlock:
    tag: str          # "replace" | "insert" | "delete"
    lines1: list[Line]
    lines2: list[Line]


def diff(lines1: list[Line], lines2: list[Line]) -> list[DiffBlock]:
    texts1 = [l.text for l in lines1]
    texts2 = [l.text for l in lines2]

    matcher = difflib.SequenceMatcher(None, texts1, texts2, autojunk=False)
    blocks: list[DiffBlock] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        blocks.append(DiffBlock(
            tag=tag,
            lines1=lines1[i1:i2],
            lines2=lines2[j1:j2],
        ))

    return blocks


def diff_with_context(
    lines1: list[Line],
    lines2: list[Line],
    context: int,
) -> list[tuple[str, list[Line], list[Line]]]:
    """Return opcodes including equal blocks for context lines."""
    texts1 = [l.text for l in lines1]
    texts2 = [l.text for l in lines2]

    matcher = difflib.SequenceMatcher(None, texts1, texts2, autojunk=False)
    result = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal" and context > 0:
            seg1 = lines1[i1:i2]
            seg2 = lines2[j1:j2]
            if len(seg1) <= 2 * context:
                result.append(("equal", seg1, seg2))
            else:
                result.append(("equal", seg1[:context], seg2[:context]))
                result.append(("equal", seg1[-context:], seg2[-context:]))
        elif tag != "equal":
            result.append((tag, lines1[i1:i2], lines2[j1:j2]))

    return result
