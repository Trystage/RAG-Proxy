"""分块策略：token（默认）/ 段落 / 标题层级 / 纯标题。"""
from __future__ import annotations

import re
from typing import Callable

from ..utils.token_estimate import estimate_tokens  # noqa: F401


def chunk_by_token(
    text: str, chunk_size: int, overlap: int, token_fn: Callable[[str], int] | None = None
) -> list[str]:
    token_fn = token_fn or estimate_tokens
    if chunk_size <= 0:
        chunk_size = 800
    if overlap >= chunk_size:
        overlap = max(0, chunk_size // 5)
    if token_fn(text) <= chunk_size:
        return [text.strip()] if text.strip() else []

    chunks: list[str] = []
    start = 0
    n = len(text)
    while start < n:
        # 从 start 开始向后取到接近 chunk_size
        lo, hi = start, n
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if token_fn(text[start:mid]) <= chunk_size:
                lo = mid
            else:
                hi = mid - 1
        end = lo
        if end <= start:
            end = min(n, start + chunk_size * 4)  # 兜底
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        start = max(end - overlap, start + 1)
    return chunks


def chunk_by_paragraph(text: str, chunk_size: int, overlap: int) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    buf = ""
    for p in paragraphs:
        if not buf:
            buf = p
        elif estimate_tokens(buf) + estimate_tokens(p) <= chunk_size:
            buf += "\n\n" + p
        else:
            chunks.append(buf)
            buf = p
    if buf:
        chunks.append(buf)
    # 超长段再按 token 切
    final: list[str] = []
    for c in chunks:
        if estimate_tokens(c) > chunk_size:
            final.extend(chunk_by_token(c, chunk_size, overlap))
        else:
            final.append(c)
    return final


_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*$")


def _heading_sections(text: str) -> list[tuple[str, str]]:
    """Return (ancestor heading chain, own body); ignore headings in fences.

    Empty parents contribute their title to descendants, not standalone chunks.
    Preamble and empty leaf sections are preserved.
    """
    sections: list[tuple[str, str]] = []
    stack: list[tuple[int, str]] = []
    body: list[str] = []
    fence_char = ""
    fence_len = 0
    pending_leaf = False
    for line in text.splitlines():
        fence = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence_char:
            body.append(line)
            if fence and fence[1][0] == fence_char and len(fence[1]) >= fence_len and not fence[2].strip():
                fence_char = ""
            continue
        if fence:
            fence_char, fence_len = fence[1][0], len(fence[1])
            body.append(line)
            continue
        heading = _HEADING_RE.match(line)
        if not heading:
            body.append(line)
            continue
        level = len(heading[1])
        prefix = "\n".join(title for _, title in stack)
        content = "\n".join(body).strip()
        if content or (pending_leaf and stack and level <= stack[-1][0]):
            sections.append((prefix, content))
        body = []
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, line.strip()))
        pending_leaf = True
    prefix = "\n".join(title for _, title in stack)
    content = "\n".join(body).strip()
    if content or pending_leaf:
        sections.append((prefix, content))
    return sections


def chunk_by_heading(text: str, chunk_size: int, overlap: int, *, pure: bool = False) -> list[str]:
    """Preserve ancestor titles on every chunk; pure mode never splits a body.

    In bounded mode, heading chains are mandatory context and may alone exceed
    chunk_size; reserve at least one body token to guarantee forward progress.
    """
    chunks: list[str] = []
    for prefix, body in _heading_sections(text):
        budget = max(1, (chunk_size if chunk_size > 0 else 800) - estimate_tokens(prefix + "\n\n"))
        pieces = [body] if pure or not body else chunk_by_token(body, budget, overlap)
        for piece in pieces:
            chunk = (prefix + "\n\n" + piece).strip()
            if chunk:
                chunks.append(chunk)
    return chunks


def chunk_text(text: str, strategy: str, chunk_size: int, overlap: int) -> list[str]:
    strategy = (strategy or "token").lower()
    if strategy == "paragraph":
        return chunk_by_paragraph(text, chunk_size, overlap)
    if strategy == "heading":
        return chunk_by_heading(text, chunk_size, overlap)
    if strategy == "heading_only":
        return chunk_by_heading(text, chunk_size, overlap, pure=True)
    return chunk_by_token(text, chunk_size, overlap)
