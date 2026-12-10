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


class WaitingForHuman(RateLimited):
    """A CAPTCHA is on screen and a person has to solve it. The engine checks again
    after ``retry_after`` seconds, without growing its error back-off."""

    def __init__(self, retry_after: float = 20.0):
        super().__init__(retry_after)
        self.args = (f"waiting for a person to solve the CAPTCHA, checking again in "
                     f"{retry_after:.0f}s",)


class Source(Protocol):
    name: str

    async def start(self) -> None: ...

    async def search(self, query: str, page: int) -> list[Listing]: ...

    async def enrich(self, listing: Listing) -> Listing: ...

    async def close(self) -> None: ...
