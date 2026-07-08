"""Unit tests for the pure text-chunking logic."""

from __future__ import annotations

import pytest

from wiki_rag.chunking import chunk_text, clean_text


def test_clean_text_strips_tags_and_collapses_whitespace() -> None:
    raw = "<p>Hello   world</p>\n\n<div>again</div>"
    assert clean_text(raw) == "Hello world again"


def test_chunk_text_respects_chunk_size() -> None:
    text = "a" * 2000
    chunks = chunk_text(text, chunk_size=800, chunk_overlap=100)
    assert all(len(chunk.text) <= 800 for chunk in chunks)


def test_chunk_text_overlaps_consecutive_chunks() -> None:
    text = "a" * 2000
    chunks = chunk_text(text, chunk_size=800, chunk_overlap=100)
    assert len(chunks) > 1
    first_tail = chunks[0].text[-100:]
    second_head = chunks[1].text[:100]
    assert first_tail == second_head


def test_chunk_text_empty_input_returns_no_chunks() -> None:
    assert chunk_text("   ", chunk_size=800, chunk_overlap=100) == []


def test_chunk_text_rejects_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        chunk_text("hello world", chunk_size=10, chunk_overlap=10)
