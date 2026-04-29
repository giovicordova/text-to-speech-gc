"""
Turn Claude's markdown reply into something natural to listen to.

Strip code (fenced + inline), headings, link/image syntax, bare URLs,
emoji, and table pipes. Collapse whitespace. Soft-cap at MAX_CHARS at
the last sentence boundary, with a "more on screen" suffix when truncated.
"""
from __future__ import annotations

import re

DEFAULT_MAX_CHARS = 600
TRUNCATION_SUFFIX = " …and more on screen."

_FENCED_CODE = re.compile(r"```.*?```", re.DOTALL)
_INDENTED_CODE = re.compile(r"(?:^|\n)(?: {4}|\t).*", re.MULTILINE)
_INLINE_CODE = re.compile(r"`[^`\n]*`")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+", re.MULTILINE)
_BLOCKQUOTE = re.compile(r"^\s{0,3}>\s?", re.MULTILINE)
_LIST_BULLET = re.compile(r"^\s*[-*+]\s+", re.MULTILINE)
_LIST_NUM = re.compile(r"^\s*\d+\.\s+", re.MULTILINE)
_HORIZONTAL_RULE = re.compile(r"^\s{0,3}(?:[-*_]\s*){3,}\s*$", re.MULTILINE)
_IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_BARE_URL = re.compile(r"https?://\S+|www\.\S+")
_BOLD_ITALIC = re.compile(r"(\*{1,3}|_{1,3})(.+?)\1")
_STRIKETHROUGH = re.compile(r"~~(.+?)~~")
_TABLE_PIPE = re.compile(r"\s*\|\s*")
_TABLE_DIVIDER = re.compile(r"^\s*:?-+:?(\s*\|\s*:?-+:?)+\s*$", re.MULTILINE)
_HTML_TAG = re.compile(r"<[^>]+>")
_EMOJI = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F900-\U0001F9FF"
    "\U0001F600-\U0001F64F"
    "\U0001F1E6-\U0001F1FF"
    "]+",
    flags=re.UNICODE,
)
_MULTI_SPACE = re.compile(r"[ \t]+")
_MULTI_NEWLINE = re.compile(r"\n{2,}")
_SENTENCE_END = re.compile(r"[.!?](?:\s|$)")


def strip_markdown(text: str) -> str:
    if not text:
        return ""

    out = text
    out = _FENCED_CODE.sub(" ", out)
    out = _INDENTED_CODE.sub(" ", out)
    out = _INLINE_CODE.sub(" ", out)
    out = _TABLE_DIVIDER.sub("", out)
    out = _HORIZONTAL_RULE.sub("", out)
    out = _IMAGE.sub(r"\1", out)
    out = _LINK.sub(r"\1", out)
    out = _BARE_URL.sub("", out)
    out = _STRIKETHROUGH.sub(r"\1", out)
    out = _BOLD_ITALIC.sub(r"\2", out)
    out = _HEADING.sub("", out)
    out = _BLOCKQUOTE.sub("", out)
    out = _LIST_BULLET.sub("", out)
    out = _LIST_NUM.sub("", out)
    out = _HTML_TAG.sub(" ", out)
    out = _EMOJI.sub("", out)
    out = _TABLE_PIPE.sub(" ", out)

    out = _MULTI_SPACE.sub(" ", out)
    out = _MULTI_NEWLINE.sub("\n\n", out)
    out = "\n".join(line.strip() for line in out.splitlines())
    return out.strip()


def soft_cap(text: str, max_chars: int = DEFAULT_MAX_CHARS) -> str:
    """Cut at the last sentence boundary <= max_chars; append suffix if cut."""
    if len(text) <= max_chars:
        return text

    window = text[:max_chars]
    cut = -1
    for match in _SENTENCE_END.finditer(window):
        cut = match.end()
    if cut <= 0:
        cut = window.rfind(" ")
    if cut <= 0:
        cut = max_chars

    return text[:cut].rstrip() + TRUNCATION_SUFFIX


def prepare_for_speech(text: str, max_chars: int = DEFAULT_MAX_CHARS) -> str:
    return soft_cap(strip_markdown(text), max_chars)
