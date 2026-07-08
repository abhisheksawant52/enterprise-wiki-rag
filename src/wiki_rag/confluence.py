"""Confluence wiki client.

Pages through a Confluence space's content over HTTP. The underlying
``httpx`` client is created lazily so importing this module (or
constructing :class:`ConfluenceClient`) never triggers a network call.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from wiki_rag.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class WikiPage:
    """A single Confluence page fetched from the wiki."""

    id: str
    title: str
    body: str
    space: str
    url: str


class ConfluenceClient:
    """Thin HTTP client for paging through a Confluence space's content.

    The ``httpx.Client`` is only created on first use so constructing this
    object never makes a network call, which keeps it safe to instantiate
    at import time (e.g. in tests or app startup).
    """

    def __init__(
        self,
        base_url: str,
        token: str,
        space: str,
        timeout: float = 30.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._token = token
        self._space = space
        self._timeout = timeout
        self._client: httpx.Client | None = None

    @property
    def client(self) -> httpx.Client:
        """Return the lazily constructed HTTP client."""
        if self._client is None:
            headers = {"Accept": "application/json"}
            if self._token:
                headers["Authorization"] = f"Bearer {self._token}"
            self._client = httpx.Client(
                base_url=self._base_url,
                headers=headers,
                timeout=self._timeout,
            )
        return self._client

    def fetch_pages(self, limit: int = 25) -> list[WikiPage]:
        """Fetch pages from the configured space, paging until exhausted.

        Parameters
        ----------
        limit:
            Page size requested per HTTP call.
        """
        pages: list[WikiPage] = []
        start = 0
        while True:
            batch = self._fetch_page_batch(start=start, limit=limit)
            if not batch:
                break
            pages.extend(batch)
            if len(batch) < limit:
                break
            start += limit
        logger.info("fetched %d pages from space %s", len(pages), self._space)
        return pages

    def _fetch_page_batch(self, start: int, limit: int) -> list[WikiPage]:
        """Fetch a single page of Confluence content results."""
        params = {
            "spaceKey": self._space,
            "start": start,
            "limit": limit,
            "expand": "body.storage",
        }
        response = self.client.get("/rest/api/content", params=params)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        results = payload.get("results", [])
        return [self._to_wiki_page(item) for item in results]

    def _to_wiki_page(self, item: dict[str, Any]) -> WikiPage:
        """Convert a raw Confluence API result into a :class:`WikiPage`."""
        body = item.get("body", {}).get("storage", {}).get("value", "")
        return WikiPage(
            id=str(item.get("id", "")),
            title=item.get("title", ""),
            body=body,
            space=self._space,
            url=f"{self._base_url}/pages/{item.get('id', '')}",
        )

    def close(self) -> None:
        """Close the underlying HTTP client if it was created."""
        if self._client is not None:
            self._client.close()
            self._client = None
