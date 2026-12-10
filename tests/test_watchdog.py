import asyncio
import time

from lego_scraper import engine
from lego_scraper.watchdog import EXIT_CODE, Watchdog


def test_watchdog_exits_when_nothing_progresses():
    exits = []
    dog = Watchdog(timeout=0.05, check_every=0.02, exit=exits.append).start()
    time.sleep(0.2)
    dog.stop()
    assert exits == [EXIT_CODE]


def test_watchdog_stays_quiet_while_beating():
    exits = []
    dog = Watchdog(timeout=0.15, check_every=0.02, exit=exits.append).start()
    for _ in range(10):
        dog.beat()
        time.sleep(0.03)
    dog.stop()
    assert exits == []


class HangingSource:
    name = "vinted"

    async def search(self, query, page):
        await asyncio.sleep(3600)  # a connection that never answers


async def test_a_hung_cycle_is_abandoned_and_the_loop_goes_on(analyzer, store, config, monkeypatch):
    monkeypatch.setattr(engine, "CYCLE_TIMEOUT", 0.05)
    config.scan.backoff_start = 1
    beats, stop = [], asyncio.Event()
    r = engine.PlatformRunner("vinted", HangingSource(), analyzer, store, config,
                              silent_warmup=False, on_progress=lambda: beats.append(1))

    async def stop_soon():
        await asyncio.sleep(0.2)
        stop.set()

    await asyncio.gather(r.run_forever(stop), stop_soon())
    assert beats  # the loop kept beating instead of freezing
