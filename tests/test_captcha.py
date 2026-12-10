import asyncio

import pytest

from lego_scraper import engine
from lego_scraper.api import Api, HttpError, Jpeg
from lego_scraper.sources import WaitingForHuman


class FakeLbc:
    name = "leboncoin"

    def __init__(self):
        self.captcha_since = 123.0
        self.received = []

    @property
    def captcha_pending(self):
        return self.captcha_since is not None

    async def screenshot(self):
        return b"\xff\xd8jpeg"

    async def human_input(self, events):
        self.received.append(events)
        self.captcha_since = None  # the person got it right
        return False


async def test_captcha_state_screen_and_gestures(config, analyzer, store):
    lbc = FakeLbc()
    api = Api(config, None, analyzer, store, leboncoin=lbc)
    assert (await api.handle("/api/captcha", {}))["pending"] is True
    screen = await api.handle("/api/captcha/screen", {})
    assert isinstance(screen, Jpeg) and bytes(screen).startswith(b"\xff\xd8")
    events = [{"type": "down", "x": 10, "y": 20, "t": 0},
              {"type": "move", "x": 200, "y": 22, "t": 300},
              {"type": "up", "x": 210, "y": 22, "t": 350}]
    result = await api.handle_post_async("/api/captcha/input", {"events": events})
    assert result == {"ok": True, "pending": False} and lbc.received == [events]
    assert (await api.handle("/api/captcha", {}))["pending"] is False


async def test_captcha_routes_without_leboncoin(config, analyzer, store):
    api = Api(config, None, analyzer, store)
    assert (await api.handle("/api/captcha", {}))["running"] is False
    with pytest.raises(HttpError):
        await api.handle_post_async("/api/captcha/input", {"events": [{"type": "down"}]})


class CaptchaSource:
    name = "leboncoin"

    async def search(self, query, page):
        raise WaitingForHuman(0.01)


async def test_waiting_for_a_person_does_not_grow_the_back_off(analyzer, store, config):
    config.scan.backoff_start = 30
    config.platforms.leboncoin.searches = ["lego star wars"]
    beats, stop = [], asyncio.Event()
    r = engine.PlatformRunner("leboncoin", CaptchaSource(), analyzer, store, config,
                              silent_warmup=False, on_progress=lambda: beats.append(1))

    async def stop_soon():
        await asyncio.sleep(0.3)
        stop.set()

    await asyncio.gather(r.run_forever(stop), stop_soon())
    assert len(beats) > 5  # checked again every 0.01 s, not after a 30 s back-off
