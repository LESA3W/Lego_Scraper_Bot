# Lego Scraper Bot

> Bot that continuously scans **Vinted** and **LeBonCoin** for underpriced
> Lego sets (Star Wars, Harry Potter, Ninjago, Technic, Icons, Ideas,
> Botanicals) while
> filtering out scams. Shows the deals live on its own website: matched set,
> discount, negotiation target and resale profit.

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Tests](https://img.shields.io/badge/tests-132%20passing-brightgreen)
![License](https://img.shields.io/badge/license-PolyForm--NC--1.0.0-orange)

## Demo

The deals site, served by the bot itself (French interface):

<img src="docs/screenshots/deals-site.png" alt="Deals site: cards with price, discount, negotiation target and resale profit">

Every option can be changed from the settings page, which validates the
values, saves `config.yaml` and restarts the bot:

<img src="docs/screenshots/settings-page.png" alt="Settings page">

<sub>Demo data, without listing photos.</sub>

## Why

Used Lego sets on French resale sites are mispriced constantly. Most sellers
have no idea what their set is worth, while collectors hunt for discounts
across **Vinted** and **LeBonCoin**.

The bot scans both platforms around the clock, identifies the exact set in
each listing against a reference database of 2,103 sets from seven themes
(prices refreshed weekly from Avenue de la Brique) and shows only the real
deals. Just as important is what it refuses to post:
empty boxes, incomplete sets, custom builds, bulk lots, minifigures sold as
if they were the full set and discounts so steep they are almost certainly
a scam.

## How it works

```mermaid
flowchart LR
    subgraph Sources
        V[Vinted<br/>RSC flight over plain HTTP]
        L[LeBonCoin<br/>real browser, persistent profile]
    end

    subgraph Pass1[Pass 1: search results only]
        ID[Set identification]
        F1[Scam keywords · condition · discount]
    end

    subgraph Pass2[Pass 2: survivors only]
        D[Open the listing page]
        F2[Full description · seller rating]
    end

    DB[(SQLite<br/>seen listings · price history · deals)]
    W[Deals site<br/>live page · settings]

    V --> ID
    L --> ID
    ID --> F1 -->|needs details| D --> F2
    F1 -->|decided| DB
    F2 --> DB
    DB --> W
```

- **Two-pass analysis.** Everything that can be decided from search results
  is decided there. A detail page is opened only for the few listings that
  survive and still lack information. On a typical cycle that is 15 page
  loads instead of 96.
- **Set identification.** Every 4 to 7 digit number is a candidate, but
  prices ("75 €"), piece counts ("1351 pièces"), phone numbers and postal
  codes are discarded. That last one matters: Paris postal codes 75001 to
  75020 are also real Star Wars set numbers. A number found only in the
  description must be introduced ("réf", "set", "#") or come with words
  from the set name. Three or more sets in one listing means a bulk lot.
- **Scam and junk filter.** Whole-word matching on normalized text, in
  French plus English, German, Italian, Spanish and Dutch, because Vinted
  France shows listings from all those countries. Reassurances are removed
  before matching, so "ne manque rien", "manque de place" or "frais réduits
  si achat en lot" do not reject a good listing. BrickLink minifigure codes
  in a title ("sw1138") flag a figure sold on its own.
- **Too good to be true.** A discount above a plausible ceiling is rejected
  as a likely scam instead of being shown as a deal. The ceiling drops as
  the set gets more expensive: 80% by default, 65% from 150 € and 50% from
  400 €. Seen live: a 999.99 € Death Star UCS listed at 298 €.
- **Free and donated sets.** A set given away (0 €, Vinted's 1 € floor, or
  "don", "gratuit", "à donner" in the title) skips every price rule but must
  still be the right set, new, without junk words.
- **Negotiation target.** Every deal says what to offer and where to open.
  The estimate starts from a platform baseline and moves with what the bot
  can observe: "prix ferme" or "à débattre" in the text, a seller in a
  hurry, how long the listing has been online, a price already dropped,
  the number of likes, a professional or very experienced seller, how cheap
  it already is and round prices. The reasons are printed under the number.
- **Resale profit.** Profit at the listed price and at the negotiated price,
  after Vinted's buyer protection fee (computed exactly: 0.70 € + 5%) and
  shipping. The resale price comes from a live search: for each deal the bot
  looks up that exact set number among new listings, drops the deal itself
  and the absurd prices, and takes the median of the rest. Without enough
  comparables, it falls back to the market median the bot has observed for
  the set when it has enough data, otherwise the median for its theme (Icons
  sells near the shop price, Ninjago far below), and only then a fixed share
  of the reference price. Set
  `deal.min_profit` to only see deals above a given profit.
- **Reference price.** The lowest current price on Avenue de la Brique, the
  French Lego price comparator: the best shop price for a set still on sale,
  the going rate for a retired one. Refreshed weekly. The bot also records
  every comparable price it sees, so after a while it can compare against
  the **market median** of the last 60 days instead (`basis: market`).
- **Seller checks.** Minimum rating and number of reviews, optional
  rejection of professional sellers.
- **Price drops.** A listing already shown comes back only if its price
  drops by at least 5%.
- **First run is silent.** The first cycle records what is already online
  without showing it, so the site does not fill with old listings.

## Quick start

```bash
git clone https://github.com/lesa3w/Lego_Scraper_Bot.git
cd Lego_Scraper_Bot

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e .

cp config.example.yaml config.yaml

lego-scraper check-config          # validates config.yaml
lego-scraper once --dry-run        # one scan, deals printed in the console
lego-scraper run                   # scan forever, deals on http://127.0.0.1:8091
```

LeBonCoin is optional and needs a browser:

```bash
pip install -e ".[leboncoin]"
playwright install chromium
```

Then set `platforms.leboncoin.enabled: true`. A Chromium window opens with
its own profile kept in `.browser/`. If LeBonCoin shows a CAPTCHA, the bot
pauses and the deals site shows an orange banner: open it, and do the
CAPTCHA on the live screenshot of the browser, from any device. Your own
clicks and drags are replayed in the browser; nothing is solved automatically. The bot does not try to solve it itself.

## Commands

| Command | What it does |
|---|---|
| `lego-scraper run` | Scan all enabled platforms forever |
| `lego-scraper once` | Run a single cycle (useful with `--dry-run`) |
| `lego-scraper stats --days 7` | Accepted and rejected counts, top rejection reasons |
| `lego-scraper check-config` | Validate the configuration |
| `lego-scraper api` | Serve the local JSON API on port 8091 |
| `lego-scraper update-catalog` | Refresh reference prices and add new sets from Avenue de la Brique (also done weekly by `run`) |

`--platform vinted` limits any command to one platform.

## Deals website

`lego-scraper run` also serves a live page of the deals at
`http://127.0.0.1:8091`. It is the bot's only output.

- Every deal as a card of the same size: photo cropped to a fixed frame, set,
  price against the reference price, the negotiation target and the profit
  as listed and negotiated.
- Buttons to the listing, the set's reference page and the seller. A listing
  you opened turns grey and is labeled "Déjà vu". Any card can be hidden.
- New deals appear by themselves within 15 seconds, with an optional sound
  and a counter in the tab title.
- Filters: theme, search, price range, minimum profit and discount, platform,
  seen or not. Sort by newest, profit, discount or price. Light and dark mode,
  readable on a phone.
- A settings page (`/reglages`) for every option, including a minimum listing
  price and the built-in banned words (each one can be switched off). It edits
  `config.yaml` with validation, keeps the
  previous file as `config.yaml.bak` and restarts the bot to apply it.

The interface is in French, like the sites it watches.

To open it from your phone, keep `host: 127.0.0.1` and publish the port on
your private network, for example with `tailscale serve --bg 8091`.

## JSON API

Vinted no longer has a public JSON API. `lego-scraper api` gives you one: the
same data and analysis as the bot, served as JSON on `http://127.0.0.1:8091`.

| Endpoint | Returns |
|---|---|
| `GET /vinted/search?q=lego+star+wars&page=1` | The newest listings: price, total with fees, condition, likes, photo, seller |
| `GET /vinted/items/{id}` | Description, condition, seller name, rating and reviews |
| `GET /vinted/deals?q=lego+star+wars&enrich=10` | Deals sorted by profit, each with its set, discount, negotiation target and resale profit, plus a count of rejections by reason |
| `GET /api/deals?after=0` | Deals posted by the bot, newest first, with 24 h stats |
| `GET /health` | Status and version |

```bash
lego-scraper api                      # http://127.0.0.1:8091
curl "http://127.0.0.1:8091/vinted/deals?q=lego+star+wars"
```

The `/vinted` endpoints are read-only: they never mark a listing as seen, so `lego-scraper api` can run next to the bot. `enrich` is how many listing pages it may open
to check descriptions and sellers (40 at most). Use `--host 0.0.0.0` to reach
it from another machine.

## Configuration

Everything is in `config.yaml`, also editable from the settings page. See
[`config.example.yaml`](config.example.yaml) for every option with its
default. The schema is strict: an unknown or misspelled key stops the bot at
startup instead of being silently ignored.

| Key | Default | Purpose |
|---|---|---|
| `scan.interval_seconds` | 90 | Time between two scans of a platform |
| `filters.discount.min` / `max` | 30 / 80 | Deal window; above `max` is treated as a scam |
| `filters.discount.basis` | retail | `retail`, `market` (median seen by the bot) or `best` |
| `filters.discount.include_fees` | true | Use the price the buyer pays (Vinted protection fee) |
| `filters.seller.min_rating` / `min_reviews` | 4.0 / 3 | Seller quality bar |
| `filters.min_price` | none | Reject listings under this price (free ones excepted) |
| `platforms.*.searches` | one per theme | One or more search queries |
| `platforms.*.allowed_conditions` | new only | `new_with_tags`, `new_without_tags`, `new`, `very_good`... |

## Project layout

```
src/lego_scraper/
├── cli.py          commands
├── api.py          deals website server and JSON API
├── web.py          the deals and settings pages
├── refresh.py      reference prices from Avenue de la Brique
├── engine.py       scan loop, one asyncio task per platform
├── analyzer.py     two-pass decision logic
├── catalog.py      reference set database and set-number extraction
├── filters.py      multilingual scam and junk detection
├── store.py        SQLite state and price history
├── config.py       strict config schema
└── sources/        vinted.py, leboncoin.py
tests/              132 tests, real listing titles as fixtures
data/legos.json     reference database (2,103 sets, refreshed weekly)
```

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check src tests
```

## What changed in v2

- Vinted's old JSON endpoints now return 404, so the v1 Vinted bot had
  silently stopped finding anything. The site moved to the Next.js App
  Router: the data the browser receives when you navigate is the React
  Server Components flight. v2 reads that flight (28% lighter than the
  page, plain JSON) with the full page as a fallback. No browser, no token,
  an honest User-Agent.
- Every deal carries a negotiation target and the resale profit with and
  without negotiation.
- A live deals website with settings replaces the Discord channels.
- Seven themes instead of Star Wars only, with prices kept current.
- One process runs both platforms concurrently instead of two copies of the
  same loop.
- Detail pages are loaded for a handful of candidates instead of every
  listing.
- The keyword filter no longer rejects "Lothal", "Starship Collection" or
  "achat en lot". It now understands five more languages.
- SQLite replaces `seen.json`, which was rewritten in full after every
  listing and never pruned.
- A set with no reference price no longer crashes the whole cycle.
- 132 tests, strict config, a real CLI, a deals website and a local JSON API.

## Learnings

- **Scrapers rot silently.** The v1 Vinted bot kept running and logging
  "fetched 0 items" after its endpoint disappeared. A source that suddenly
  returns nothing now raises an error instead of looking like a quiet day.
- **Most of the work is saying no.** On a live Vinted cycle of 96 listings,
  3 were deals. Getting the other 93 right (and not losing the 3) is what
  the tests are about.
- **Keyword filters need context.** A plain substring search for "lot"
  rejected a sealed set because its description offered cheaper shipping
  "si achat en lot". Whole words plus a list of safe phrases fixed it.
- **Cheap checks first.** Opening a listing page costs seconds and goodwill
  with the site. Deciding on search data whenever possible cut page loads by
  more than 80%.

## Limitations & roadmap

- The reference database covers Star Wars, Harry Potter, Ninjago, Technic,
  Icons, Ideas and Botanicals. Its prices are the lowest current price on Avenue de la Brique,
  refreshed weekly (`lego-scraper update-catalog`).
- The LeBonCoin source was ported to the new architecture but needs a human
  for CAPTCHAs and was not re-tested live during the v2 rewrite.
- Vinted's page structure can change at any time. The parser fails loudly
  when it does. The tests pin the expected shape.
- The market median only becomes useful after the bot has run for a while.

## License

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/).
Source-available, not open source. Personal, academic, research, hobby and
non-profit use is permitted. Commercial use is not. See [LICENSE](LICENSE)
for the full text.
