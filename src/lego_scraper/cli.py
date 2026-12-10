"""Command line entry point: ``lego-scraper <command>``."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import logging
import signal
import sys
from logging.handlers import RotatingFileHandler

from lego_scraper import __version__
from lego_scraper.analyzer import REASONS, Analyzer
from lego_scraper.catalog import LegoCatalog
from lego_scraper.config import AppConfig, ConfigError, load_config
from lego_scraper.engine import PlatformRunner
from lego_scraper.models import Verdict
from lego_scraper.sources import RateLimited, SourceError
from lego_scraper.store import Store

log = logging.getLogger("lego-scraper")


def build_source(name: str, config: AppConfig):
    if name == "vinted":
        from lego_scraper.sources.vinted import VintedSource

        return VintedSource(domain=config.platforms.vinted.domain)

    from lego_scraper.sources.leboncoin import LeboncoinSource

    lbc = config.platforms.leboncoin
    return LeboncoinSource(config.resolve(lbc.profile_dir), lbc.shippable_only,
                           lbc.captcha_timeout_seconds)


def print_deal(v: Verdict) -> None:
    """--dry-run output: one deal per block, in the console."""
    li, s = v.listing, v.match.set
    lines = [f"\nDEAL {s.id} {s.name}: {li.price:.2f} EUR"
             + (f" ({v.discount}% off {v.reference_price:.2f})" if v.discount is not None else ""),
             f"    {li.title}", f"    {li.url}"]
    if v.negotiation and not v.extra.get("free"):
        lines.append(f"    aim for {v.negotiation.target:.0f} EUR (-{v.negotiation.pct}%)")
    if v.profit:
        p = v.profit
        lines.append(f"    profit {p.profit_listed:+.2f} / {p.profit_target:+.2f} EUR")
    print("\n".join(lines))


async def _refresh_if_stale(path) -> bool:
    """Update the reference prices from Avenue de la Brique when they are a week old."""
    from lego_scraper.refresh import is_stale, refresh_catalog

    if not is_stale(path):
        return False
    try:
        await asyncio.to_thread(refresh_catalog, path)
        return True
    except Exception as e:  # never stop the bot for this: the current file still works
        log.warning("Could not refresh the catalog from Avenue de la Brique: %s", e)
        return False


async def _keep_catalog_fresh(path, analyzer: Analyzer, stop: asyncio.Event) -> None:
    while not stop.is_set():
        with contextlib.suppress(TimeoutError):
            await asyncio.wait_for(stop.wait(), timeout=6 * 3600)
        if not stop.is_set() and await _refresh_if_stale(path):
            analyzer.catalog = LegoCatalog.load(path)


async def _run(config: AppConfig, platforms: list[str], *, once: bool, dry_run: bool) -> int:
    catalog_path = config.resolve(config.paths.catalog)
    if not once:
        await _refresh_if_stale(catalog_path)
    catalog = LegoCatalog.load(catalog_path)
    # A dry run leaves the real database (and so the deals site) untouched.
    store = Store(":memory:" if dry_run else config.resolve(config.paths.database))
    store.prune()
    analyzer = Analyzer(catalog, config, store)
    log.info("Lego Scraper %s | %d sets in catalog | platforms: %s%s", __version__, len(catalog),
             ", ".join(platforms), " | DRY RUN" if dry_run else "")

    # Longer than the slowest normal loop (scan + longest error pause), so it only fires on a hang.
    watchdog = None
    if not once:
        from lego_scraper.watchdog import Watchdog

        scan = config.scan
        watchdog = Watchdog(timeout=max(1800, 2 * (scan.backoff_max + scan.interval_seconds
                                                   + scan.jitter_seconds) + 600)).start()

    sources = []
    for p in platforms:
        source = build_source(p, config)
        await source.start()
        sources.append(source)
    vinted = next((s for s in sources if s.name == "vinted"), None)
    runners = [PlatformRunner(s.name, s, analyzer, store, config, silent_warmup=not once,
                              on_deal=print_deal if dry_run else None,
                              on_progress=watchdog.beat if watchdog else None,
                              market_source=vinted)
               for s in sources]

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()

    def restart_for_new_settings() -> None:
        # The process exits cleanly; RUN_LOOP.bat (or any supervisor) starts it again
        # with the new config.yaml a few seconds later.
        log.info("Settings changed: restarting")
        stop.set()

    web = None
    if config.web.enabled and not once and not dry_run:
        from lego_scraper.api import start_web

        try:
            web = await start_web(config, analyzer, store, vinted, config.web.host,
                                  config.web.port, on_config_saved=restart_for_new_settings,
                                  leboncoin=next((s for s in sources if s.name == "leboncoin"),
                                                 None))
        except OSError as e:
            log.error("Deals site not started (port %d: %s). The bot keeps scanning.",
                      config.web.port, e)

    for sig in (signal.SIGINT, signal.SIGTERM):
        with contextlib.suppress(NotImplementedError, RuntimeError):
            loop.add_signal_handler(sig, stop.set)

    try:
        if once:
            for r in runners:
                try:
                    report = await r.run_cycle(cycle=1)
                except (RateLimited, SourceError) as e:
                    log.error("%s: cycle stopped: %s", r.platform, e)
                    continue
                log.info("%s: %s", r.platform, report.summary())
        else:
            await asyncio.gather(*(r.run_forever(stop) for r in runners),
                                 _keep_catalog_fresh(catalog_path, analyzer, stop))
    except (KeyboardInterrupt, asyncio.CancelledError):
        log.info("Stopping...")
    finally:
        if watchdog is not None:
            watchdog.stop()
        if web is not None:
            web.close()
        for s in sources:
            with contextlib.suppress(Exception):
                await s.close()
        store.close()
    return 0


def _print_stats(config: AppConfig, days: float) -> int:
    store = Store(config.resolve(config.paths.database))
    s = store.stats(days)
    print(f"Last {days:g} day(s)")
    for platform, kinds in s["by_platform"].items():
        print(f"  {platform:<10} accepted={kinds.get('accepted', 0)} "
              f"rejected={kinds.get('rejected', 0)}")
    if s["rejections"]:
        print("Rejections")
        for reason, n in s["rejections"].items():
            print(f"  {n:>6}  {REASONS.get(reason or '', reason)}")
    print(f"Listings tracked: {s['listings_tracked']} | price points: {s['price_points']}")
    store.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    with contextlib.suppress(AttributeError):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(prog="lego-scraper", description=__doc__)
    parser.add_argument("--config", default="config.yaml", help="path to config.yaml")
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("--log-file", help="write logs to this file (rotated at 5 MB, 3 kept)")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    for name, help_text in (("run", "scan forever"), ("once", "run a single scan cycle")):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--platform", choices=["vinted", "leboncoin"], action="append",
                       help="limit to one platform (repeatable)")
        p.add_argument("--dry-run", action="store_true",
                       help="print deals in the console, leave the database and the site alone")
    p = sub.add_parser("stats", help="show recent activity from the local database")
    p.add_argument("--days", type=float, default=1.0)
    sub.add_parser("check-config", help="validate config.yaml")
    p = sub.add_parser("api", help="serve the local JSON API (search, item details, deals)")
    p.add_argument("--host", default="127.0.0.1",
                   help="0.0.0.0 to reach it from other machines (needs a firewall rule)")
    p.add_argument("--port", type=int, default=8091)
    sub.add_parser("update-catalog",
                   help="refresh reference prices and add new sets from Avenue de la Brique")

    args = parser.parse_args(argv)
    handlers: list[logging.Handler] = []
    if args.log_file:
        handlers.append(RotatingFileHandler(args.log_file, maxBytes=5_000_000, backupCount=3,
                                            encoding="utf-8"))
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(name)-9s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S" if args.log_file else "%H:%M:%S",
        handlers=handlers or None,
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)

    try:
        config = load_config(args.config)
    except ConfigError as e:
        print(f"Config error: {e}", file=sys.stderr)
        return 2

    platforms = getattr(args, "platform", None) or config.enabled_platforms()
    if args.command in ("run", "once") and not platforms:
        print("No platform enabled: set platforms.<name>.enabled: true in config.yaml",
              file=sys.stderr)
        return 2

    if args.command == "check-config":
        print(f"config OK | enabled platforms: {', '.join(config.enabled_platforms()) or 'none'}")
        return 0
    if args.command == "stats":
        return _print_stats(config, args.days)
    if args.command == "update-catalog":
        from lego_scraper.refresh import refresh_catalog

        try:
            print(refresh_catalog(config.resolve(config.paths.catalog)).summary())
        except Exception as e:
            print(f"Catalog refresh failed: {e}", file=sys.stderr)
            return 1
        return 0
    if args.command == "api":
        from lego_scraper.api import serve

        try:
            return asyncio.run(serve(config, args.host, args.port))
        except KeyboardInterrupt:
            return 0
    try:
        return asyncio.run(_run(config, platforms, once=args.command == "once",
                                dry_run=args.dry_run))
    except KeyboardInterrupt:
        return 0
