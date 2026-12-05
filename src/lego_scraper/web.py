# ruff: noqa: E501
"""The deals website: one self-contained page, no build step, no external asset."""

DEALS_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f4f1ea">
<title>Lego deals</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect x='8' y='30' width='84' height='56' rx='10' fill='%23e3000b'/><rect x='22' y='14' width='20' height='20' rx='5' fill='%23e3000b'/><rect x='58' y='14' width='20' height='20' rx='5' fill='%23e3000b'/></svg>">
<style>
:root {
  --bg: #f4f1ea; --card: #ffffff; --ink: #1d1b16; --muted: #6b665c; --line: #e4dfd3;
  --red: #d01012; --green: #12823b; --green-bg: #e3f4e8; --amber: #a15c00; --amber-bg: #fdf0dc;
  --chip: #ebe6da; --shadow: 0 1px 2px rgba(0,0,0,.05), 0 4px 16px rgba(0,0,0,.05);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #151412; --card: #201e1b; --ink: #f2efe8; --muted: #a39d91; --line: #34312c;
    --green: #5fd38a; --green-bg: #173523; --amber: #f0b45a; --amber-bg: #3a2a12;
    --chip: #2c2a26; --shadow: none;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--bg); color: var(--ink);
  font: 17px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
}
header {
  position: sticky; top: 0; z-index: 5; background: var(--bg);
  border-bottom: 1px solid var(--line);
}
.bar {
  max-width: 1180px; margin: 0 auto; padding: 14px 20px;
  display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
}
h1 { margin: 0; font-size: 24px; letter-spacing: -.01em; display: flex; align-items: center; gap: 10px; }
.brick { width: 26px; height: 18px; background: var(--red); border-radius: 4px; position: relative; top: 3px; }
.brick::before, .brick::after {
  content: ""; position: absolute; top: -6px; width: 8px; height: 6px;
  background: var(--red); border-radius: 2px 2px 0 0;
}
.brick::before { left: 4px; } .brick::after { right: 4px; }
.live { display: flex; align-items: center; gap: 8px; color: var(--muted); font-size: 16px; }
.dot { width: 10px; height: 10px; border-radius: 50%; background: var(--green); }
.dot.off { background: var(--red); }
.dot.on { animation: pulse 2s infinite; }
@keyframes pulse { 0%, 100% { opacity: 1 } 50% { opacity: .35 } }
.spacer { flex: 1; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; }
button.chip {
  font: inherit; font-size: 16px; border: 0; cursor: pointer; color: var(--ink);
  background: var(--chip); padding: 8px 14px; border-radius: 999px;
}
button.chip[aria-pressed="true"] { background: var(--ink); color: var(--bg); }
button.chip:focus-visible { outline: 3px solid var(--red); outline-offset: 2px; }
main { max-width: 1180px; margin: 0 auto; padding: 20px; }
.stats { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 20px; }
.stat {
  background: var(--card); border: 1px solid var(--line); border-radius: 14px;
  padding: 12px 18px; min-width: 150px; box-shadow: var(--shadow);
}
.stat b { display: block; font-size: 28px; line-height: 1.1; font-variant-numeric: tabular-nums; white-space: nowrap; }
.stat span { color: var(--muted); font-size: 16px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 18px; }
.card {
  background: var(--card); border: 1px solid var(--line); border-radius: 18px;
  overflow: hidden; display: flex; flex-direction: column; box-shadow: var(--shadow);
}
.card.fresh { animation: fresh 2.5s ease-out; }
@keyframes fresh { from { box-shadow: 0 0 0 4px var(--green); } to { box-shadow: var(--shadow); } }
.photo { position: relative; aspect-ratio: 4 / 3; background: var(--chip); }
.photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
.photo .none { position: absolute; inset: 0; display: grid; place-items: center; color: var(--muted); font-size: 44px; }
.badge {
  position: absolute; top: 12px; left: 12px; background: var(--red); color: #fff;
  font-weight: 700; font-size: 18px; padding: 4px 12px; border-radius: 999px;
}
.where {
  position: absolute; top: 12px; right: 12px; background: rgba(0,0,0,.62); color: #fff;
  font-size: 15px; padding: 4px 10px; border-radius: 999px;
}
.body { padding: 16px 18px 18px; display: flex; flex-direction: column; gap: 12px; flex: 1; }
.set { color: var(--muted); font-size: 16px; }
.title { margin: 0; font-size: 18px; font-weight: 600; line-height: 1.3;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.prices { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
.price { font-size: 30px; font-weight: 750; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }
.ref { color: var(--muted); text-decoration: line-through; font-size: 17px; }
.drop { color: var(--green); font-weight: 600; font-size: 16px; }
.box { border-radius: 12px; padding: 10px 14px; font-size: 17px; }
.nego { background: var(--amber-bg); color: var(--amber); }
.nego b, .profit b { font-variant-numeric: tabular-nums; }
.profit { background: var(--green-bg); color: var(--green); display: grid; grid-template-columns: 1fr 1fr; gap: 4px 12px; }
.profit small { display: block; font-size: 15px; opacity: .85; }
.profit b { font-size: 22px; }
.meta { display: flex; gap: 8px 16px; flex-wrap: wrap; color: var(--muted); font-size: 16px; }
.warn { color: var(--amber); font-size: 16px; }
.open {
  margin-top: auto; display: block; text-align: center; text-decoration: none;
  background: var(--ink); color: var(--bg); font-weight: 650; padding: 12px; border-radius: 12px;
}
.open:hover { opacity: .88; }
.open:focus-visible { outline: 3px solid var(--red); outline-offset: 2px; }
.empty { text-align: center; color: var(--muted); padding: 80px 20px; font-size: 19px; }
.empty b { display: block; color: var(--ink); font-size: 22px; margin-bottom: 6px; }
@media (max-width: 560px) {
  .bar { padding: 12px 14px; } main { padding: 14px; }
  .grid { grid-template-columns: 1fr; }
  .stat { flex: 1; min-width: 0; padding: 10px 12px; }
  .stat b { font-size: 21px; }
}
</style>
</head>
<body>
<header>
  <div class="bar">
    <h1><span class="brick" aria-hidden="true"></span>Lego deals</h1>
    <div class="live"><span class="dot on" id="dot"></span><span id="status">Live</span></div>
    <div class="spacer"></div>
    <div class="chips" role="group" aria-label="Platform">
      <button class="chip" data-platform="all" aria-pressed="true">All</button>
      <button class="chip" data-platform="vinted" aria-pressed="false">Vinted</button>
      <button class="chip" data-platform="leboncoin" aria-pressed="false">LeBonCoin</button>
    </div>
    <div class="chips" role="group" aria-label="Sort">
      <button class="chip" data-sort="new" aria-pressed="true">Newest</button>
      <button class="chip" data-sort="profit" aria-pressed="false">Best profit</button>
    </div>
    <button class="chip" id="sound" aria-pressed="false" title="Play a sound on new deals">🔕 Sound</button>
  </div>
</header>
<main>
  <div class="stats">
    <div class="stat"><b id="s-deals">0</b><span>deals in 24 h</span></div>
    <div class="stat"><b id="s-analyzed">0</b><span>listings analyzed</span></div>
    <div class="stat"><b id="s-best">-</b><span>best profit shown</span></div>
  </div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" hidden><b>No deal yet</b>New deals show up here by themselves.</div>
</main>
<script>
const state = { deals: [], lastId: 0, platform: "all", sort: "new", sound: false, unseen: 0 };
const grid = document.getElementById("grid");
const eur = n => n == null ? "" : n.toLocaleString("en-IE", {
  style: "currency", currency: "EUR", maximumFractionDigits: n % 1 ? 2 : 0 });
const signed = n => (n >= 0 ? "+" : "") + eur(n);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;",
  ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const safeUrl = u => /^https:\/\//.test(u || "") ? u : "#";
const CONDITIONS = { new_with_tags: "New with tags", new_without_tags: "New without tags",
  new: "New", very_good: "Very good", good: "Good", satisfactory: "Satisfactory" };

function ago(ts) {
  const s = Math.max(0, Date.now() / 1000 - ts);
  if (s < 60) return "just now";
  if (s < 3600) return Math.floor(s / 60) + " min ago";
  if (s < 86400) return Math.floor(s / 3600) + " h ago";
  return Math.floor(s / 86400) + " d ago";
}

function card(d) {
  const l = d.listing || {}, n = d.negotiation, p = d.profit, set = d.set || {};
  const where = l.platform === "leboncoin" ? "LeBonCoin" : "Vinted";
  const photo = l.image
    ? `<img src="${esc(safeUrl(l.image))}" alt="" loading="lazy" referrerpolicy="no-referrer">`
    : `<div class="none" aria-hidden="true">🧱</div>`;
  const meta = [];
  if (l.condition && CONDITIONS[l.condition]) meta.push(CONDITIONS[l.condition]);
  if (l.seller_rating != null) meta.push(`⭐ ${l.seller_rating}${l.seller_reviews != null ? ` (${l.seller_reviews})` : ""}`);
  if (l.seller_is_pro) meta.push("Pro seller");
  if (l.favourites) meta.push(`♥ ${l.favourites}`);
  meta.push(ago(d.ts));
  const scam = d.discount_pct >= 45 && (l.seller_reviews ?? 99) < 10;
  return `<article class="card" data-id="${d.id}">
    <div class="photo">${photo}
      ${d.discount_pct != null ? `<span class="badge">−${Math.round(d.discount_pct)}%</span>` : ""}
      <span class="where">${where}</span></div>
    <div class="body">
      ${set.name || set.id ? `<div class="set">${esc(set.name || "Set")} · ${esc(set.id || "")}</div>` : ""}
      <h2 class="title">${esc(l.title)}</h2>
      <div class="prices"><span class="price">${eur(l.price)}</span>
        ${d.reference_price ? `<span class="ref">${eur(d.reference_price)}</span>` : ""}
        ${d.previous_price ? `<span class="drop">was ${eur(d.previous_price)}</span>` : ""}</div>
      ${n ? `<div class="box nego">🤝 Aim for <b>${eur(n.target)}</b> (−${n.pct}%) · open at <b>${eur(n.opening)}</b></div>` : ""}
      ${p ? `<div class="box profit">
          <div><small>Profit as listed</small><b>${signed(p.profit_listed)}</b></div>
          <div><small>Negotiated · ROI ${p.roi_target}%</small><b>${signed(p.profit_target)}</b></div>
        </div>` : ""}
      ${scam ? `<div class="warn">⚠️ Big discount from a seller with few reviews: check before paying.</div>` : ""}
      <div class="meta">${meta.map(esc).join("<span aria-hidden='true'>·</span>")}</div>
      <a class="open" href="${esc(safeUrl(l.url))}" target="_blank" rel="noopener noreferrer">Open listing</a>
    </div></article>`;
}

function render(freshIds = new Set()) {
  let list = state.deals.filter(d => state.platform === "all" || d.listing?.platform === state.platform);
  if (state.sort === "profit") list = [...list].sort((a, b) =>
    (b.profit?.profit_target ?? -1e9) - (a.profit?.profit_target ?? -1e9));
  grid.innerHTML = list.map(card).join("");
  freshIds.forEach(id => grid.querySelector(`[data-id="${id}"]`)?.classList.add("fresh"));
  document.getElementById("empty").hidden = list.length > 0;
  const best = Math.max(...list.map(d => d.profit?.profit_target ?? -Infinity));
  document.getElementById("s-best").textContent = isFinite(best) ? signed(best) : "-";
}

function beep() {
  try {
    const ctx = new AudioContext(), o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.value = 880; g.gain.setValueAtTime(.15, ctx.currentTime);
    g.gain.exponentialRampToValueAtTime(.001, ctx.currentTime + .35);
    o.connect(g).connect(ctx.destination); o.start(); o.stop(ctx.currentTime + .35);
  } catch (e) {}
}

async function poll() {
  try {
    const r = await fetch(`/api/deals?after=${state.lastId}&limit=200`, { cache: "no-store" });
    if (!r.ok) throw new Error(r.status);
    const data = await r.json();
    const fresh = data.deals.filter(d => d.id > state.lastId);
    const firstLoad = state.lastId === 0;
    if (fresh.length) {
      state.deals = [...fresh, ...state.deals].slice(0, 500);
      state.lastId = Math.max(state.lastId, ...fresh.map(d => d.id));
      if (!firstLoad) {
        if (state.sound) beep();
        if (document.hidden) { state.unseen += fresh.length; }
      }
    }
    render(firstLoad ? new Set() : new Set(fresh.map(d => d.id)));
    document.getElementById("s-deals").textContent = data.last_24h.deals;
    document.getElementById("s-analyzed").textContent = data.last_24h.analyzed.toLocaleString("en-US");
    document.title = (state.unseen ? `(${state.unseen}) ` : "") + "Lego deals";
    setLive(true);
  } catch (e) { setLive(false); }
}

function setLive(ok) {
  document.getElementById("dot").className = "dot " + (ok ? "on" : "off");
  document.getElementById("status").textContent = ok ? "Live" : "Bot unreachable, retrying";
}

document.addEventListener("visibilitychange", () => {
  if (!document.hidden) { state.unseen = 0; document.title = "Lego deals"; }
});
document.querySelectorAll("[data-platform]").forEach(b => b.onclick = () => {
  state.platform = b.dataset.platform;
  document.querySelectorAll("[data-platform]").forEach(x => x.setAttribute("aria-pressed", x === b));
  render();
});
document.querySelectorAll("[data-sort]").forEach(b => b.onclick = () => {
  state.sort = b.dataset.sort;
  document.querySelectorAll("[data-sort]").forEach(x => x.setAttribute("aria-pressed", x === b));
  render();
});
const soundBtn = document.getElementById("sound");
soundBtn.onclick = () => {
  state.sound = !state.sound;
  soundBtn.setAttribute("aria-pressed", state.sound);
  soundBtn.textContent = state.sound ? "🔔 Sound" : "🔕 Sound";
  if (state.sound) beep();
};
setInterval(() => grid.querySelectorAll(".card").length && render(), 60000);
poll();
setInterval(poll, 15000);
</script>
</body>
</html>
"""
