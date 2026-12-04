"""Marketplace sources. Each one turns a search query into normalized ``Listing`` objects."""

from __future__ import annotations

from typing import Protocol

from lego_scraper.models import Listing


class SourceError(Exception):
    """A fetch failed; the engine backs off and retries next cycle."""


class RateLimited(SourceError):
    def __init__(self, retry_after: float = 60.0):
        super().__init__(f"rate limited, retry after {retry_after:.0f}s")
        self.retry_after = retry_after


class Source(Protocol):
    name: str

    async def start(self) -> None: ...

    async def search(self, query: str, page: int) -> list[Listing]: ...

    async def enrich(self, listing: Listing) -> Listing: ...

    async def close(self) -> None: ...
