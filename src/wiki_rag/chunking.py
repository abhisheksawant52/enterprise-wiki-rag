"""Text chunking utilities.

Pure functions that split page text into overlapping chunks so that each
chunk fits within an embedding model's context window while preserving
enough surrounding context across chunk boundaries.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Chunk:
    """A single chunk of text derived from a source page."""

    text: str
    index: int
    start: int
    end: int


def clean_text(text: str) -> str:
    """Collapse whitespace and strip simple HTML tags from page text."""
    without_tags = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", without_tags).strip()


def chunk_text(text: str, chunk_size: int = 800, chunk_overlap: int = 100) -> list[Chunk]:
    """Split ``text`` into overlapping chunks of at most ``chunk_size`` characters.

    Parameters
    ----------
    text:
        The source text to split.
    chunk_size:
        Maximum number of characters per chunk.
    chunk_overlap:
        Number of trailing characters repeated at the start of the next
        chunk, to preserve context across chunk boundaries.

    Raises
    ------
    ValueError:
        If ``chunk_size`` is not positive or ``chunk_overlap`` is negative
        or greater than or equal to ``chunk_size``.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size")

    cleaned = clean_text(text)
    if not cleaned:
        return []

    chunks: list[Chunk] = []
    start = 0
    index = 0
    step = chunk_size - chunk_overlap
    text_length = len(cleaned)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunks.append(Chunk(text=cleaned[start:end], index=index, start=start, end=end))
        if end == text_length:
            break
        start += step
        index += 1

    return chunks
