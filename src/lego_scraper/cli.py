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
from lego_scraper.config import AppConfig, ConfigError, load_config, webhook_for
from lego_scraper.engine import PlatformRunner
from lego_scraper.notifier import ConsoleNotifier, DiscordNotifier
from lego_scraper.sources import RateLimited, SourceError
from lego_scraper.store import Store

log = logging.getLogger("lego-scraper")


def build_source(name: str, config: AppConfig, notifier=None):
    if name == "vinted":
        from lego_scraper.sources.vinted import VintedSource

        return VintedSource(domain=config.platforms.vinted.domain)

    from lego_scraper.sources.leboncoin import LeboncoinSource

    lbc = config.platforms.leboncoin
    webhook = webhook_for(config, "leboncoin", "rejects")

    async def ping_captcha():
        if notifier and webhook:
            await notifier.send(webhook, {
                "title": "🧩 LeBonCoin needs you: solve the CAPTCHA in the bot's browser window",
                "color": 0xFEE75C,
            })

    return LeboncoinSource(config.resolve(lbc.profile_dir), lbc.shippable_only,
                           lbc.captcha_timeout_seconds, on_captcha=ping_captcha)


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
    store = Store(config.resolve(config.paths.database))
    store.prune()
    analyzer = Analyzer(catalog, config, store)
    notifier = ConsoleNotifier() if dry_run else DiscordNotifier(
        config.notifications.username, config.notifications.avatar_url)
    log.info("Lego Scraper %s | %d sets in catalog | platforms: %s%s", __version__, len(catalog),
             ", ".join(platforms), " | DRY RUN" if dry_run else "")

    if not dry_run and not config.web.enabled:
        for p in platforms:
            if not webhook_for(config, p, "deals"):
                log.warning("No deals webhook for %s: set DISCORD_WEBHOOK_%s in .env",
                            p, p.upper())

    sources, runners = [], []
    for p in platforms:
        source = build_source(p, config, notifier)
        await source.start()
        sources.append(source)
        runners.append(PlatformRunner(p, source, analyzer, store, notifier, config,
                                      silent_warmup=not once))

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()

    def restart_for_new_settings() -> None:
        # The process exits cleanly; RUN_LOOP.bat (or any supervisor) starts it again
        # with the new config.yaml a few seconds later.
        log.info("Settings changed: restarting")
        stop.set()

    web = None
    if config.web.enabled and not once:
        from lego_scraper.api import start_web

        vinted = next((s for s in sources if s.name == "vinted"), None)
        try:
            web = await start_web(config, analyzer, store, vinted, config.web.host,
                                  config.web.port, on_config_saved=restart_for_new_settings)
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
        if web is not None:
            web.close()
        await notifier.close()
        for s in sources:
            with contextlib.suppress(Exception):
                await s.close()
        store.close()
    return 0


async def _test_webhooks(config: AppConfig, platforms: list[str]) -> int:
    notifier = DiscordNotifier(config.notifications.username, config.notifications.avatar_url)
    ok = True
    for p in platforms:
        for kind in ("deals", "rejects"):
            url = webhook_for(config, p, kind)
            if not url:
                print(f"  {p:<10} {kind:<8} not configured")
                continue
            sent = await notifier._post(url, {
                "title": f"✅ Lego Scraper test message ({p} {kind})",
                "description": "If you can read this, the webhook works.",
                "color": 0x57F287,
            })
            ok &= sent
            print(f"  {p:<10} {kind:<8} {'OK' if sent else 'FAILED'}")
    await notifier.close()
    return 0 if ok else 1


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
                       help="print alerts in the console instead of posting to Discord")
    p = sub.add_parser("test-webhook", help="post a test message to every configured webhook")
    p.add_argument("--platform", choices=["vinted", "leboncoin"], action="append")
    p = sub.add_parser("stats", help="show recent activity from the local database")
    p.add_argument("--days", type=float, default=1.0)
    sub.add_parser("check-config", help="validate config.yaml and .env")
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
    if args.command in ("run", "once", "test-webhook") and not platforms:
        print("No platform enabled: set platforms.<name>.enabled: true in config.yaml",
              file=sys.stderr)
        return 2

    if args.command == "check-config":
        print(f"config OK | enabled platforms: {', '.join(config.enabled_platforms()) or 'none'}")
        for p in ("vinted", "leboncoin"):
            for kind in ("deals", "rejects"):
                print(f"  {p:<10} {kind:<8} webhook "
                      f"{'set' if webhook_for(config, p, kind) else 'missing'}")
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
    if args.command == "test-webhook":
        return asyncio.run(_test_webhooks(config, platforms))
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
