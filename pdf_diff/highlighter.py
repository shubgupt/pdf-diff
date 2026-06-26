from __future__ import annotations
import difflib
import os
import sys


# ANSI codes
_RED = "\033[41m"
_GREEN = "\033[42m"
_YELLOW = "\033[43m"
_BOLD = "\033[1m"
_DIM = "\033[2m"
_RESET = "\033[0m"


def _color_enabled() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


def bold(text: str) -> str:
    if not _color_enabled():
        return text
    return f"{_BOLD}{text}{_RESET}"


def dim(text: str) -> str:
    if not _color_enabled():
        return text
    return f"{_DIM}{text}{_RESET}"


def red(text: str) -> str:
    if not _color_enabled():
        return text
    return f"{_RED}{text}{_RESET}"


def green(text: str) -> str:
    if not _color_enabled():
        return text
    return f"{_GREEN}{text}{_RESET}"


def _tokenize(text: str, mode: str) -> list[str]:
    if mode == "char":
        return list(text)
    # word mode: split preserving whitespace as separate tokens
    import re
    return re.findall(r'\S+|\s+', text)


def highlight_inline(old: str, new: str, mode: str = "word") -> tuple[str, str]:
    """Return (highlighted_old, highlighted_new) with intra-line diff markup."""
    if not _color_enabled():
        return old, new

    old_tokens = _tokenize(old, mode)
    new_tokens = _tokenize(new, mode)

    matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens, autojunk=False)

    old_out, new_out = [], []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        old_seg = "".join(old_tokens[i1:i2])
        new_seg = "".join(new_tokens[j1:j2])
        if tag == "equal":
            old_out.append(old_seg)
            new_out.append(new_seg)
        elif tag == "replace":
            old_out.append(f"{_YELLOW}{old_seg}{_RESET}")
            new_out.append(f"{_YELLOW}{new_seg}{_RESET}")
        elif tag == "delete":
            old_out.append(f"{_RED}{old_seg}{_RESET}")
        elif tag == "insert":
            new_out.append(f"{_GREEN}{new_seg}{_RESET}")

    return "".join(old_out), "".join(new_out)
