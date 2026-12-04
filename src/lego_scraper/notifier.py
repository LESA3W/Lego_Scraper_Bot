"""Discord webhook notifications.

Messages go through one queue per webhook and a background worker that honors
Discord's rate limits (HTTP 429 + ``retry_after``), so a burst of alerts never
blocks scanning and never gets silently dropped.

Emojis are intentional here: this text is rendered inside Discord embeds.
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections import Counter
from datetime import UTC, datetime

import httpx

from lego_scraper.analyzer import REASONS
from lego_scraper.models import Verdict

log = logging.getLogger("notifier")

COLORS = {"vinted": 0x007782, "leboncoin": 0xF56B2A}
REJECT_COLOR = 0xED4245
DIGEST_COLOR = 0x5865F2
PLATFORM_LABELS = {"vinted": "Vinted", "leboncoin": "LeBonCoin"}


def euros(value: float | None) -> str:
    return "?" if value is None else f"{value:,.2f} €".replace(",", " ")


def signed(value: float) -> str:
    return f"{'+' if value >= 0 else '−'}{euros(abs(value))}"


def _seller_line(v: Verdict) -> str:
    li = v.listing
    name = li.seller_name or "Seller"
    parts = [name]
    if li.seller_rating is not None:
        reviews = f" | {li.seller_reviews}" if li.seller_reviews is not None else ""
        parts.append(f"[({li.seller_rating}/5){reviews}]")
    if li.seller_is_pro:
        parts.append("🏢 pro")
    text = " ".join(parts)
    return f"[{text}]({li.seller_url})" if li.seller_url else text


def deal_embed(v: Verdict) -> dict:
    li = v.listing
    lego = v.match.set
    lines = []
    if lego.link:
        lines.append(f"### [ [ORIGINAL]({lego.link}) ]")
    if v.previous_price:
        lines.append(f"🔻 **Price drop:** ~~{euros(v.previous_price)}~~ → {euros(li.price)}")
    lines.append(f"**👤 {_seller_line(v)}**")
    if li.location:
        lines.append(f"📍 {li.location}")
    if v.match.ambiguous:
        lines.append("⚠️ Several set numbers in this listing, double-check the set.")
    if (v.discount or 0) >= 45 and (li.seller_reviews or 0) < 10:
        lines.append("⚠️ Big discount from a seller with few reviews: pay only through the "
                     "platform, never by transfer or outside the app.")

    fields = [
        {"name": " ", "value": f"**💸 {euros(li.price)}**", "inline": True},
        {"name": " ", "value": f"**🏷️ {euros(v.reference_price)}**", "inline": True},
        {"name": " ", "value": f"**📉 {v.discount} %**", "inline": True},
        {"name": " ", "value": f"**📦 {li.condition.label}**", "inline": True},
    ]
    if li.total_price and li.total_price != li.price:
        fields.append({"name": " ", "value": f"🧾 {euros(li.total_price)} with fees",
                       "inline": True})
    if v.market_median is not None and v.reference_label == "retail":
        fields.append({"name": " ",
                       "value": f"📊 Market {euros(v.market_median)} (n={v.market_samples})",
                       "inline": True})
    elif v.reference_label != "retail":
        fields.append({"name": " ", "value": f"📊 vs {v.reference_label}", "inline": True})

    nego = v.negotiation
    if nego is not None:
        if nego.pct > 0:
            line = (f"Aim for **{euros(nego.target)}** (−{nego.pct} %)"
                    f" · open at **{euros(nego.opening)}**")
        else:
            line = f"Little room: offer **{euros(nego.target)}** at most"
        if nego.reasons:
            line += f"\n*{', '.join(nego.reasons)}*"
        fields.append({"name": "🤝 Negotiation", "value": line[:1024], "inline": False})

    profit = v.profit
    if profit is not None:
        line = (f"Resale ~**{euros(profit.resale)}** ({profit.resale_basis})\n"
                f"{signed(profit.profit_listed)} at listed price · "
                f"**{signed(profit.profit_target)}** negotiated (ROI {profit.roi_target} %)\n"
                f"*buy cost {euros(profit.cost_target)} incl. fees and shipping*")
        fields.append({"name": "💰 Profit if resold", "value": line[:1024], "inline": False})

    now = datetime.now()
    embed = {
        "title": f"{lego.name} [{lego.id}]"[:256],
        "url": li.url,
        "description": "\n".join(lines),
        "color": COLORS.get(li.platform, DIGEST_COLOR),
        "fields": fields,
        "footer": {"text": f"📅 {now:%d/%m/%y} | 🕐 {now:%I:%M %p} | "
                           f"{PLATFORM_LABELS.get(li.platform, li.platform)} {li.id}"},
    }
    if li.image:
        embed["image"] = {"url": li.image}
    return embed


def reject_embed(v: Verdict) -> dict:
    li = v.listing
    reason = REASONS.get(v.reason or "", v.reason or "?")
    detail = f" ({v.detail})" if v.detail else ""
    lines = [f"👤 {li.seller_name or 'Seller'}"]
    if li.location:
        lines.append(f"📍 {li.location}")
    lines += ["", f"**Reason:** {reason}{detail}"]
    fields = [
        {"name": " ", "value": f"💸 {euros(li.price)}", "inline": True},
        {"name": "📦", "value": li.condition.label, "inline": True},
    ]
    if v.match:
        fields.append({"name": "🧱 Set", "value": f"{v.match.set.id}", "inline": True})
    return {
        "title": f"🚫 REJECTED: {li.title}"[:256],
        "url": li.url,
        "description": "\n".join(lines),
        "color": REJECT_COLOR,
        "fields": fields,
        "footer": {"text": f"{PLATFORM_LABELS.get(li.platform, li.platform)} {li.id}"},
        "timestamp": datetime.now(UTC).isoformat(),
    }


def digest_embed(platform: str, verdicts: list[Verdict], minutes: int) -> dict:
    counts = Counter(v.reason for v in verdicts)
    lines = [f"`{n:>4}` {REASONS.get(r or '', r)}" for r, n in counts.most_common()]
    near = sorted(
        (v for v in verdicts if v.reason == "discount" and v.discount is not None),
        key=lambda v: -(v.discount or 0),
    )[:5]
    if near:
        lines += ["", "**Closest misses**"]
        lines += [
            f"• [{v.match.set.name} [{v.match.set.id}]]({v.listing.url}) "
            f"{euros(v.listing.price)} → {v.discount}%"
            for v in near
        ]
    return {
        "title": f"🧹 {PLATFORM_LABELS.get(platform, platform)}: "
                 f"{len(verdicts)} listings rejected in the last {minutes} min",
        "description": "\n".join(lines)[:4000],
        "color": DIGEST_COLOR,
        "timestamp": datetime.now(UTC).isoformat(),
    }


class DiscordNotifier:
    def __init__(self, username: str, avatar_url: str | None = None, max_retries: int = 5):
        self.username = username
        self.avatar_url = avatar_url
        self.max_retries = max_retries
        self._client = httpx.AsyncClient(timeout=15)
        self._queues: dict[str, asyncio.Queue] = {}
        self._workers: list[asyncio.Task] = []

    async def send(self, webhook: str | None, embed: dict) -> None:
        if not webhook:
            return
        queue = self._queues.get(webhook)
        if queue is None:
            queue = self._queues[webhook] = asyncio.Queue()
            self._workers.append(asyncio.create_task(self._worker(webhook, queue)))
        await queue.put(embed)

    async def _worker(self, webhook: str, queue: asyncio.Queue) -> None:
        while True:
            embed = await queue.get()
            try:
                await self._post(webhook, embed)
            except Exception:
                log.exception("Unexpected error while posting to Discord")
            finally:
                queue.task_done()

    async def _post(self, webhook: str, embed: dict) -> bool:
        payload = {"username": self.username, "embeds": [embed]}
        if self.avatar_url:
            payload["avatar_url"] = self.avatar_url
        for attempt in range(1, self.max_retries + 1):
            try:
                r = await self._client.post(webhook, json=payload)
            except httpx.HTTPError as e:
                log.warning("Discord unreachable (%s), retry %d/%d", e, attempt, self.max_retries)
                await asyncio.sleep(2 * attempt)
                continue
            if r.status_code in (200, 204):
                remaining = r.headers.get("X-RateLimit-Remaining")
                if remaining == "0":
                    await asyncio.sleep(float(r.headers.get("X-RateLimit-Reset-After", 1)))
                return True
            if r.status_code == 429:
                try:
                    retry = float(r.json().get("retry_after", 1))
                except (ValueError, json.JSONDecodeError):
                    retry = float(r.headers.get("Retry-After", 2))
                await asyncio.sleep(retry + 0.25)
                continue
            if r.status_code >= 500:
                await asyncio.sleep(2 * attempt)
                continue
            log.error("Discord rejected the message (HTTP %s): %s. Is the webhook URL valid?",
                      r.status_code, r.text[:200])
            return False
        log.error("Gave up posting to Discord after %d attempts", self.max_retries)
        return False

    async def close(self) -> None:
        for queue in self._queues.values():
            try:
                await asyncio.wait_for(queue.join(), timeout=30)
            except TimeoutError:
                log.warning("Some Discord messages were not sent before shutdown")
        for w in self._workers:
            w.cancel()
        await self._client.aclose()


class ConsoleNotifier:
    """Dry-run notifier: prints what would be posted instead of calling Discord."""

    def __init__(self):
        self.sent: list[dict] = []

    async def send(self, webhook: str | None, embed: dict) -> None:
        self.sent.append(embed)
        target = "deals" if not embed.get("title", "").startswith(("🚫", "🧹")) else "rejects"
        print(f"\n[dry-run -> {target}] {embed.get('title')}")
        for f in embed.get("fields", []):
            print(f"    {f['value']}")
        if embed.get("url"):
            print(f"    {embed['url']}")

    async def close(self) -> None:
        return None
