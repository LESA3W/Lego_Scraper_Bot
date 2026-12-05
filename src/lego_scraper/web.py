# ruff: noqa: E501
"""The website: a deals page and a settings page. No build step, no external asset.

The interface is in French: the bot watches French resale sites for a French user.
"""

_HEAD = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f4f1ea">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect x='8' y='30' width='84' height='56' rx='10' fill='%23d01012'/><rect x='22' y='14' width='20' height='20' rx='5' fill='%23d01012'/><rect x='58' y='14' width='20' height='20' rx='5' fill='%23d01012'/></svg>">
<style>
:root {
  --bg: #f4f1ea; --card: #ffffff; --ink: #1d1b16; --muted: #6b665c; --line: #e4dfd3;
  --red: #d01012; --green: #12823b; --green-bg: #e3f4e8; --amber: #9a5800; --amber-bg: #fdf0dc;
  --chip: #ebe6da; --grey: #8d887e; --shadow: 0 1px 2px rgba(0,0,0,.05), 0 4px 14px rgba(0,0,0,.05);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #151412; --card: #201e1b; --ink: #f2efe8; --muted: #a39d91; --line: #34312c;
    --green: #5fd38a; --green-bg: #173523; --amber: #f0b45a; --amber-bg: #3a2a12;
    --chip: #2c2a26; --grey: #5e5a53; --shadow: none;
  }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
  font: 15px/1.4 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; -webkit-font-smoothing: antialiased; }
header { position: sticky; top: 0; z-index: 5; background: var(--bg); border-bottom: 1px solid var(--line); }
.bar { max-width: 1240px; margin: 0 auto; padding: 10px 18px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.logo { margin: 0; font-size: 19px; font-weight: 700; display: flex; align-items: center; gap: 9px; color: inherit; text-decoration: none; }
.brick { width: 22px; height: 15px; background: var(--red); border-radius: 3px; position: relative; top: 2px; }
.brick::before, .brick::after { content: ""; position: absolute; top: -5px; width: 7px; height: 5px; background: var(--red); border-radius: 2px 2px 0 0; }
.brick::before { left: 3px; } .brick::after { right: 3px; }
nav { display: flex; gap: 4px; }
nav a { color: var(--muted); text-decoration: none; padding: 6px 10px; border-radius: 8px; font-weight: 600; }
nav a[aria-current="page"] { color: var(--ink); background: var(--chip); }
.live { display: flex; align-items: center; gap: 6px; color: var(--muted); font-size: 14px; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--green); }
.dot.off { background: var(--red); } .dot.on { animation: pulse 2s infinite; }
@keyframes pulse { 50% { opacity: .35 } }
.spacer { flex: 1; }
.chips { display: flex; gap: 6px; flex-wrap: wrap; }
button.chip { font: inherit; font-size: 14px; border: 0; cursor: pointer; color: var(--ink); background: var(--chip); padding: 6px 12px; border-radius: 999px; }
button.chip[aria-pressed="true"] { background: var(--ink); color: var(--bg); }
button:focus-visible, a:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible { outline: 3px solid var(--red); outline-offset: 2px; }
main { max-width: 1240px; margin: 0 auto; padding: 16px 18px 90px; }
svg.i { width: 16px; height: 16px; vertical-align: -3px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
</style>
"""

_EYE = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>'
_EYE_OFF = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M17.9 17.9A10.4 10.4 0 0 1 12 19c-6.5 0-10-7-10-7a18 18 0 0 1 4.1-5.1M9.9 5.2A9.6 9.6 0 0 1 12 5c6.5 0 10 7 10 7a18 18 0 0 1-2.2 3.2M14.1 14.1a3 3 0 1 1-4.2-4.2M2 2l20 20"/></svg>'


def _header(current: str) -> str:
    def link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f"""<header><div class="bar">
  <a class="logo" href="/"><span class="brick" aria-hidden="true"></span>Lego Affaires</a>
  <nav>{link("/", "Affaires", "deals")}{link("/reglages", "Réglages", "settings")}</nav>
  <div class="live"><span class="dot on" id="dot"></span><span id="status">En direct</span></div>
  <div class="spacer"></div>
  <div id="tools" class="chips"></div>
</div></header>"""


DEALS_PAGE = _HEAD + r"""<title>Lego Affaires</title>
<style>
.stats { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }
.stat { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 9px 14px; min-width: 130px; box-shadow: var(--shadow); }
.stat b { display: block; font-size: 21px; line-height: 1.15; font-variant-numeric: tabular-nums; white-space: nowrap; }
.stat span { color: var(--muted); font-size: 13px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 14px; align-items: stretch; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; box-shadow: var(--shadow); }
.card.fresh { animation: fresh 2.5s ease-out; }
@keyframes fresh { from { box-shadow: 0 0 0 3px var(--green); } }
.card.is-hidden { opacity: .55; }
/* Every photo gets the same frame: cropped to fill it, never taller or shorter. */
.photo { position: relative; height: 170px; background: var(--chip); flex: none; overflow: hidden; }
.photo img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.photo .none { position: absolute; inset: 0; display: grid; place-items: center; font-size: 36px; }
.badge { position: absolute; top: 8px; left: 8px; background: var(--red); color: #fff; font-weight: 700; font-size: 14px; padding: 2px 9px; border-radius: 999px; }
.where { position: absolute; bottom: 8px; left: 8px; background: rgba(0,0,0,.62); color: #fff; font-size: 12px; padding: 2px 8px; border-radius: 999px; }
.seen-tag { position: absolute; bottom: 8px; right: 8px; background: rgba(0,0,0,.62); color: #fff; font-size: 12px; padding: 2px 8px; border-radius: 999px; display: flex; gap: 4px; align-items: center; }
.seen-tag svg.i { width: 13px; height: 13px; vertical-align: 0; }
.hide { position: absolute; top: 8px; right: 8px; border: 0; cursor: pointer; width: 30px; height: 30px; border-radius: 50%; background: rgba(0,0,0,.55); color: #fff; display: grid; place-items: center; }
.hide:hover { background: rgba(0,0,0,.8); }
.body { padding: 10px 12px 12px; display: flex; flex-direction: column; gap: 7px; flex: 1; }
/* Fixed-height rows: whatever the text, buttons land at the same place on every card. */
.set, .meta, .nego { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.set { color: var(--muted); font-size: 13px; height: 18px; }
.title { margin: 0; font-size: 15px; font-weight: 600; line-height: 1.3; height: calc(2 * 1.3em);
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.prices { display: flex; align-items: baseline; gap: 8px; height: 28px; overflow: hidden; white-space: nowrap; }
.price { font-size: 22px; font-weight: 750; letter-spacing: -.01em; font-variant-numeric: tabular-nums; }
.ref { color: var(--muted); text-decoration: line-through; font-size: 14px; }
.drop { color: var(--green); font-weight: 600; font-size: 13px; }
.nego { background: var(--amber-bg); color: var(--amber); border-radius: 9px; padding: 0 10px; height: 30px; line-height: 30px; font-size: 14px; }
.profit { background: var(--green-bg); color: var(--green); border-radius: 9px; padding: 6px 10px; height: 52px; display: grid; grid-template-columns: 1fr 1fr; gap: 0 8px; }
.profit small { display: block; font-size: 12px; opacity: .85; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.profit b { font-size: 17px; font-variant-numeric: tabular-nums; }
.na { background: var(--chip); color: var(--muted); }
.meta { color: var(--muted); font-size: 13px; height: 18px; }
.meta .warn { color: var(--amber); font-weight: 600; }
.actions { margin-top: auto; display: grid; grid-template-columns: 1.4fr 1fr 1fr; gap: 6px; }
.btn { display: flex; align-items: center; justify-content: center; gap: 5px; text-decoration: none; font-weight: 650; font-size: 14px; height: 36px; border-radius: 9px; background: var(--chip); color: var(--ink); white-space: nowrap; }
.btn.main { background: var(--ink); color: var(--bg); }
.btn.main.seen { background: var(--grey); color: #fff; }
.btn[aria-disabled="true"] { opacity: .4; pointer-events: none; }
.btn:hover { filter: brightness(1.08); }
.empty { text-align: center; color: var(--muted); padding: 70px 20px; font-size: 16px; }
.empty b { display: block; color: var(--ink); font-size: 19px; margin-bottom: 4px; }
@media (max-width: 560px) { .bar { padding: 9px 12px; } main { padding: 12px 12px 80px; } .stat { flex: 1; min-width: 0; } .stat b { font-size: 18px; } }
</style>
</head>
<body>
""" + _header("deals") + r"""
<main>
  <div class="stats">
    <div class="stat"><b id="s-deals">0</b><span>affaires en 24 h</span></div>
    <div class="stat"><b id="s-analyzed">0</b><span>annonces analysées en 24 h</span></div>
    <div class="stat"><b id="s-unseen">0</b><span>pas encore vues</span></div>
    <div class="stat"><b id="s-best">-</b><span>meilleur bénéfice affiché</span></div>
  </div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" hidden></div>
</main>
<script>
const EYE = `""" + _EYE + r"""`, EYE_OFF = `""" + _EYE_OFF + r"""`;
const state = { deals: [], lastId: 0, platform: "all", sort: "new", showHidden: false,
  sound: localStorage.getItem("sound") === "1", unseenTab: 0 };
const grid = document.getElementById("grid");
const eur = n => n == null ? "" : n.toLocaleString("fr-FR", { style: "currency", currency: "EUR",
  minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: n % 1 ? 2 : 0 });
const signed = n => (n >= 0 ? "+" : "") + eur(n);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const safeUrl = u => /^https:\/\//.test(u || "") ? u : "";
const CONDITIONS = { new_with_tags: "Neuf avec étiquette", new_without_tags: "Neuf sans étiquette",
  new: "Neuf", very_good: "Très bon état", good: "Bon état", satisfactory: "Satisfaisant" };

function ago(ts) {
  const s = Math.max(0, Date.now() / 1000 - ts);
  if (s < 60) return "à l'instant";
  if (s < 3600) return `il y a ${Math.floor(s / 60)} min`;
  if (s < 86400) return `il y a ${Math.floor(s / 3600)} h`;
  return `il y a ${Math.floor(s / 86400)} j`;
}

function linkBtn(url, label, cls = "", attrs = "") {
  const u = safeUrl(url);
  return u ? `<a class="btn ${cls}" href="${esc(u)}" target="_blank" rel="noopener noreferrer" ${attrs}>${label}</a>`
           : `<a class="btn ${cls}" aria-disabled="true">${label}</a>`;
}

function card(d) {
  const l = d.listing || {}, n = d.negotiation, p = d.profit, set = d.set || {};
  const photo = safeUrl(l.image)
    ? `<img src="${esc(l.image)}" alt="" loading="lazy" referrerpolicy="no-referrer">`
    : `<div class="none" aria-hidden="true">🧱</div>`;
  const meta = [];
  if (d.discount_pct >= 45 && (l.seller_reviews ?? 99) < 10)
    meta.push(`<span class="warn" title="Grosse remise et vendeur avec peu d'avis : vérifie avant de payer">⚠️ À vérifier</span>`);
  if (CONDITIONS[l.condition]) meta.push(esc(CONDITIONS[l.condition]));
  if (l.seller_rating != null) meta.push(`⭐ ${String(l.seller_rating).replace(".", ",")}${l.seller_reviews != null ? ` (${l.seller_reviews})` : ""}`);
  if (l.seller_is_pro) meta.push("Pro");
  if (l.favourites) meta.push(`♥ ${l.favourites}`);
  meta.unshift(ago(d.ts));  // first, so it is never cut off
  const nego = n ? `🤝 Vise <b>${eur(n.target)}</b> (−${n.pct} %) · ouvre à <b>${eur(n.opening)}</b>`
                 : "🤝 Pas d'estimation de négo";
  const profit = p ? `<div class="profit"><div><small>Au prix affiché</small><b>${signed(p.profit_listed)}</b></div>
      <div><small>Négocié · ROI ${p.roi_target} %</small><b>${signed(p.profit_target)}</b></div></div>`
    : `<div class="profit na"><div><small>Bénéfice</small><b>-</b></div><div><small>Négocié</small><b>-</b></div></div>`;
  const hideLabel = d.hidden ? "Réafficher" : "Masquer cette annonce";
  return `<article class="card${d.hidden ? " is-hidden" : ""}" data-id="${d.id}">
    <div class="photo">${photo}
      ${d.discount_pct != null ? `<span class="badge">−${Math.round(d.discount_pct)} %</span>` : ""}
      <span class="where">${l.platform === "leboncoin" ? "LeBonCoin" : "Vinted"}</span>
      ${d.seen ? `<span class="seen-tag">${EYE} Déjà vu</span>` : ""}
      <button class="hide" data-act="${d.hidden ? "unhide" : "hide"}" title="${hideLabel}" aria-label="${hideLabel}">${d.hidden ? EYE : EYE_OFF}</button>
    </div>
    <div class="body">
      <div class="set">${esc(set.name || "Set")}${set.id ? " · " + esc(set.id) : ""}</div>
      <h2 class="title" title="${esc(l.title)}">${esc(l.title)}</h2>
      <div class="prices"><span class="price">${eur(l.price)}</span>
        ${d.reference_price ? `<span class="ref">${eur(d.reference_price)}</span>` : ""}
        ${d.previous_price ? `<span class="drop">était ${eur(d.previous_price)}</span>` : ""}</div>
      <div class="nego${n ? "" : " na"}">${nego}</div>
      ${profit}
      <div class="meta">${meta.join(" · ")}</div>
      <div class="actions">
        ${linkBtn(l.url, d.seen ? `${EYE} Déjà vu` : "Annonce", "main" + (d.seen ? " seen" : ""), 'data-act="seen"')}
        ${linkBtn(set.link, "Set")}
        ${linkBtn(l.seller_url, "Vendeur")}
      </div>
    </div></article>`;
}

function visible() {
  let list = state.deals.filter(d => (state.platform === "all" || d.listing?.platform === state.platform)
    && (state.showHidden ? d.hidden : !d.hidden));
  if (state.sort === "profit") list = [...list].sort((a, b) => (b.profit?.profit_target ?? -1e9) - (a.profit?.profit_target ?? -1e9));
  return list;
}

function render(freshIds = new Set()) {
  const list = visible();
  grid.innerHTML = list.map(card).join("");
  freshIds.forEach(id => grid.querySelector(`[data-id="${id}"]`)?.classList.add("fresh"));
  const empty = document.getElementById("empty");
  empty.hidden = list.length > 0;
  empty.innerHTML = state.showHidden ? "<b>Aucune annonce masquée</b>"
    : "<b>Aucune affaire pour l'instant</b>Les nouvelles affaires s'affichent ici toutes seules.";
  const shown = state.deals.filter(d => !d.hidden);
  const best = Math.max(...shown.map(d => d.profit?.profit_target ?? -Infinity));
  document.getElementById("s-best").textContent = isFinite(best) ? signed(best) : "-";
  document.getElementById("s-unseen").textContent = shown.filter(d => !d.seen).length;
  renderTools();
}

async function act(id, what) {
  const d = state.deals.find(x => x.id === id);
  if (!d) return;
  if (what === "seen") { if (d.seen) return; d.seen = true; }
  if (what === "hide") d.hidden = true;
  if (what === "unhide") d.hidden = false;
  render();
  try {
    const r = await fetch(`/api/deals/${id}/${what}`, { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: "{}" });
    if (!r.ok) throw new Error(r.status);
  } catch (e) { setLive(false); }
}

grid.addEventListener("click", e => {
  const el = e.target.closest("[data-act]");
  if (!el) return;
  const id = Number(el.closest(".card").dataset.id);
  if (el.dataset.act !== "seen") e.preventDefault();
  // Let the browser open the listing first, then redraw the card.
  setTimeout(() => act(id, el.dataset.act), 0);
});
grid.addEventListener("auxclick", e => {  // middle click on "Annonce" also counts as seen
  const el = e.target.closest('[data-act="seen"]');
  if (el && e.button === 1) act(Number(el.closest(".card").dataset.id), "seen");
});

function beep() {
  try {
    const ctx = new AudioContext(), o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.value = 880; g.gain.setValueAtTime(.15, ctx.currentTime);
    g.gain.exponentialRampToValueAtTime(.001, ctx.currentTime + .35);
    o.connect(g).connect(ctx.destination); o.start(); o.stop(ctx.currentTime + .35);
  } catch (e) {}
}

function chip(label, pressed, onclick) {
  const b = document.createElement("button");
  b.className = "chip"; b.textContent = label; b.setAttribute("aria-pressed", pressed); b.onclick = onclick;
  return b;
}

function renderTools() {
  document.getElementById("tools").replaceChildren(
    ...[["all", "Tout"], ["vinted", "Vinted"], ["leboncoin", "LeBonCoin"]].map(([k, label]) =>
      chip(label, state.platform === k, () => { state.platform = k; render(); })),
    chip("Récentes", state.sort === "new", () => { state.sort = "new"; render(); }),
    chip("Meilleur bénéfice", state.sort === "profit", () => { state.sort = "profit"; render(); }),
    chip(`Masquées (${state.deals.filter(d => d.hidden).length})`, state.showHidden, () => { state.showHidden = !state.showHidden; render(); }),
    chip(state.sound ? "🔔 Son" : "🔕 Son", state.sound, () => {
      state.sound = !state.sound; localStorage.setItem("sound", state.sound ? "1" : "0");
      if (state.sound) beep(); renderTools(); }),
  );
}

async function poll() {
  try {
    const r = await fetch("/api/deals?limit=500", { cache: "no-store" });
    if (!r.ok) throw new Error(r.status);
    const data = await r.json();
    const fresh = data.deals.filter(d => d.id > state.lastId);
    const firstLoad = state.lastId === 0;
    state.deals = data.deals;
    if (fresh.length) {
      state.lastId = Math.max(state.lastId, ...fresh.map(d => d.id));
      if (!firstLoad) {
        if (state.sound) beep();
        if (document.hidden) state.unseenTab += fresh.length;
      }
    }
    render(firstLoad ? new Set() : new Set(fresh.map(d => d.id)));
    document.getElementById("s-deals").textContent = data.last_24h.deals;
    document.getElementById("s-analyzed").textContent = data.last_24h.analyzed.toLocaleString("fr-FR");
    document.title = (state.unseenTab ? `(${state.unseenTab}) ` : "") + "Lego Affaires";
    setLive(true);
  } catch (e) { setLive(false); }
}

function setLive(ok) {
  document.getElementById("dot").className = "dot " + (ok ? "on" : "off");
  document.getElementById("status").textContent = ok ? "En direct" : "Bot injoignable, nouvel essai...";
}

document.addEventListener("visibilitychange", () => {
  if (!document.hidden) { state.unseenTab = 0; document.title = "Lego Affaires"; }
});
poll();
setInterval(poll, 15000);
</script>
</body>
</html>
"""


SETTINGS_PAGE = _HEAD + r"""<title>Réglages · Lego Affaires</title>
<style>
main { max-width: 860px; }
h1 { font-size: 22px; margin: 4px 0 4px; }
.lead { color: var(--muted); margin: 0 0 16px; }
section { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 14px 16px 6px; margin-bottom: 14px; box-shadow: var(--shadow); }
section h2 { font-size: 16px; margin: 0 0 8px; }
.row { display: grid; grid-template-columns: 1fr 240px; gap: 14px; align-items: center; padding: 9px 0; border-top: 1px solid var(--line); }
section h2 + .row { border-top: 0; }
.row label { font-weight: 600; }
.row .help { display: block; color: var(--muted); font-size: 13px; font-weight: 400; }
input[type=text], input[type=number], select, textarea { width: 100%; font: inherit; color: var(--ink); background: var(--bg); border: 1px solid var(--line); border-radius: 8px; padding: 7px 9px; }
textarea { min-height: 64px; resize: vertical; }
.checks { display: flex; flex-direction: column; gap: 4px; }
.checks label { font-weight: 400; display: flex; gap: 7px; align-items: center; }
.switch { justify-self: start; width: 44px; height: 26px; margin: 0; appearance: none; background: var(--grey); border-radius: 999px; position: relative; cursor: pointer; transition: background .15s; }
.switch::after { content: ""; position: absolute; top: 3px; left: 3px; width: 20px; height: 20px; border-radius: 50%; background: #fff; transition: transform .15s; }
.switch:checked { background: var(--green); } .switch:checked::after { transform: translateX(18px); }
.savebar { position: fixed; left: 0; right: 0; bottom: 0; background: var(--card); border-top: 1px solid var(--line); }
.savebar div { max-width: 860px; margin: 0 auto; padding: 10px 18px; display: flex; gap: 12px; align-items: center; }
.savebar button { font: inherit; font-weight: 700; border: 0; border-radius: 10px; padding: 10px 20px; cursor: pointer; background: var(--ink); color: var(--bg); }
.savebar button:disabled { opacity: .5; cursor: default; }
#msg { color: var(--muted); }
#msg.ok { color: var(--green); } #msg.err { color: var(--red); }
@media (max-width: 600px) { .row { grid-template-columns: 1fr; gap: 6px; } }
</style>
</head>
<body>
""" + _header("settings") + r"""
<main>
  <h1>Réglages du bot</h1>
  <p class="lead">Les changements sont enregistrés dans config.yaml, puis le bot redémarre tout seul. Les liens Discord restent dans le fichier .env.</p>
  <form id="form"></form>
</main>
<div class="savebar"><div><button id="save" disabled>Enregistrer</button><span id="msg">Chargement...</span></div></div>
<script>
const CONDITIONS = [["new_with_tags", "Neuf avec étiquette"], ["new_without_tags", "Neuf sans étiquette"], ["new", "Neuf"],
  ["very_good", "Très bon état"], ["good", "Bon état"], ["satisfactory", "Satisfaisant"]];
// [path in config.yaml, label, type, help, options]
const SECTIONS = [
  ["Affaires", [
    ["filters.discount.min", "Remise minimum (%)", "int", "En dessous, l'annonce n'est pas une affaire."],
    ["filters.discount.max", "Remise maximum (%)", "int", "Au-dessus, c'est sûrement une arnaque."],
    ["filters.discount.max_by_reference", "Plafond selon le prix du set", "dict", "Prix du set à partir duquel : remise max. Ex : 150: 65, 400: 50"],
    ["filters.discount.basis", "Prix de référence", "select", "", [["retail", "Prix neuf"], ["market", "Médiane du marché"], ["best", "Le plus favorable"]]],
    ["filters.discount.include_fees", "Compter les frais acheteur", "bool", "Compare le prix que tu paies vraiment."],
    ["filters.discount.enabled", "Filtrer par remise", "bool"],
    ["deal.min_profit", "Bénéfice minimum (€)", "optfloat", "Vide = pas de minimum."],
  ]],
  ["Négociation et revente", [
    ["deal.base_negotiation_pct", "Négo de base par site (%)", "dict", "Ex : vinted: 10, leboncoin: 15"],
    ["deal.max_negotiation_pct", "Négo maximum (%)", "int"],
    ["deal.shipping_cost", "Livraison à l'achat (€)", "float"],
    ["deal.leboncoin_buyer_fee", "Frais acheteur LeBonCoin (€)", "float", "Les frais Vinted sont calculés exactement."],
    ["deal.resale_undercut_pct", "Revendre sous la médiane (%)", "float", "Pour vendre vite."],
    ["deal.retail_resale_pct", "Revente sans données (% du prix neuf)", "int"],
    ["deal.resale_fee_pct", "Frais vendeur à la revente (%)", "float"],
    ["deal.resale_shipping_cost", "Livraison payée à la revente (€)", "float"],
  ]],
  ["Vinted", [
    ["platforms.vinted.enabled", "Activé", "bool"],
    ["platforms.vinted.searches", "Recherches", "lines", "Une recherche par ligne."],
    ["platforms.vinted.allowed_conditions", "États acceptés", "conditions"],
    ["platforms.vinted.domain", "Site", "text"],
  ]],
  ["LeBonCoin", [
    ["platforms.leboncoin.enabled", "Activé", "bool", "Demande un navigateur et parfois un CAPTCHA à faire toi-même."],
    ["platforms.leboncoin.searches", "Recherches", "lines", "Une recherche par ligne."],
    ["platforms.leboncoin.allowed_conditions", "États acceptés", "conditions"],
    ["platforms.leboncoin.shippable_only", "Seulement les annonces livrables", "bool"],
    ["platforms.leboncoin.captcha_timeout_seconds", "Attente du CAPTCHA (s)", "int"],
  ]],
  ["Filtres anti-arnaque", [
    ["filters.banned_words", "Rejeter les annonces douteuses", "bool", "Incomplet, boîte vide, custom, lot, figurine seule..."],
    ["filters.extra_banned_words", "Mots interdits en plus", "lines", "Un mot ou une expression par ligne."],
    ["filters.multiple_sets", "Annonce avec 3 sets ou plus", "select", "", [["reject", "Rejeter (lot)"], ["best", "Garder le meilleur set"]]],
    ["filters.seller.enabled", "Vérifier le vendeur", "bool"],
    ["filters.seller.min_rating", "Note minimum du vendeur (/5)", "float"],
    ["filters.seller.min_reviews", "Avis minimum du vendeur", "int"],
    ["filters.seller.allow_pro", "Accepter les vendeurs pros", "bool"],
    ["filters.market.window_days", "Médiane du marché sur (jours)", "int"],
    ["filters.market.min_samples", "Annonces minimum pour une médiane", "int"],
  ]],
  ["Scan", [
    ["scan.interval_seconds", "Pause entre deux scans (s)", "int", "20 minimum."],
    ["scan.jitter_seconds", "Délai aléatoire en plus (s)", "int"],
    ["scan.max_enrich_per_cycle", "Fiches annonce ouvertes par scan", "int", "Pour lire la description et le vendeur."],
    ["scan.deep_scan_every", "Pages en plus tous les N scans", "int"],
    ["scan.deep_pages", "Pages en plus", "ints", "Ex : 2, 3"],
    ["scan.backoff_start", "Pause après une erreur (s)", "int"],
    ["scan.backoff_max", "Pause maximum après erreurs (s)", "int"],
  ]],
  ["Discord (facultatif)", [
    ["notifications.username", "Nom du bot", "text"],
    ["notifications.avatar_url", "Image du bot (lien)", "opttext"],
    ["notifications.rejects", "Annonces rejetées", "select", "", [["off", "Ne rien envoyer"], ["each", "Un message par rejet"], ["digest", "Un résumé"]]],
    ["notifications.digest_minutes", "Résumé toutes les (min)", "int"],
    ["notifications.price_drop_min_pct", "Réalerter si le prix baisse de (%)", "float"],
  ]],
];

let config = null;
const form = document.getElementById("form"), msg = document.getElementById("msg"), save = document.getElementById("save");
const fid = path => "f-" + path.replaceAll(".", "-");
const get = (o, path) => path.split(".").reduce((x, k) => x?.[k], o);
const put = (o, path, v) => { const ks = path.split("."), last = ks.pop(); ks.reduce((x, k) => x[k], o)[last] = v; };
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dictText = o => Object.entries(o || {}).map(([k, v]) => `${k}: ${v}`).join(", ");

function input(path, type, value, options) {
  const id = fid(path);
  switch (type) {
    case "bool": return `<input class="switch" type="checkbox" id="${id}" ${value ? "checked" : ""}>`;
    case "int": case "float": return `<input type="number" id="${id}" step="${type === "int" ? 1 : "any"}" value="${esc(value)}">`;
    case "optfloat": return `<input type="number" id="${id}" step="any" value="${value == null ? "" : esc(value)}" placeholder="aucun">`;
    case "select": return `<select id="${id}">${options.map(([k, l]) => `<option value="${k}" ${k === value ? "selected" : ""}>${l}</option>`).join("")}</select>`;
    case "lines": return `<textarea id="${id}">${esc((value || []).join("\n"))}</textarea>`;
    case "ints": return `<input type="text" id="${id}" value="${esc((value || []).join(", "))}">`;
    case "dict": return `<input type="text" id="${id}" value="${esc(dictText(value))}">`;
    case "conditions": return `<div class="checks" id="${id}">${CONDITIONS.map(([k, l]) =>
      `<label><input type="checkbox" value="${k}" ${(value || []).includes(k) ? "checked" : ""}> ${l}</label>`).join("")}</div>`;
    default: return `<input type="text" id="${id}" value="${value == null ? "" : esc(value)}">`;
  }
}

function read(path, type) {
  const el = document.getElementById(fid(path));
  const v = (el.value ?? "").trim();
  switch (type) {
    case "bool": return el.checked;
    case "int": return v === "" ? NaN : Number.parseInt(v, 10);
    case "float": return v === "" ? NaN : Number(v.replace(",", "."));
    case "optfloat": return v === "" ? null : Number(v.replace(",", "."));
    case "lines": return el.value.split("\n").map(s => s.trim()).filter(Boolean);
    case "ints": return v.split(/[,\s]+/).filter(Boolean).map(Number);
    case "dict": return Object.fromEntries(v.split(",").map(s => s.split(":").map(x => x.trim())).filter(p => p[0]).map(([k, x]) => [k, Number(x)]));
    case "conditions": return [...el.querySelectorAll("input:checked")].map(i => i.value);
    case "opttext": return v === "" ? null : v;
    default: return v;
  }
}

function build() {
  form.innerHTML = SECTIONS.map(([title, fields]) => `<section><h2>${title}</h2>${fields.map(([path, label, type, help, options]) =>
    `<div class="row"><label for="${fid(path)}">${label}${help ? `<span class="help">${help}</span>` : ""}</label>${input(path, type, get(config, path), options)}</div>`).join("")}</section>`).join("");
}

function setLive(ok) {
  document.getElementById("dot").className = "dot " + (ok ? "on" : "off");
  document.getElementById("status").textContent = ok ? "En ligne" : "Bot injoignable";
}

async function load() {
  const r = await fetch("/api/config", { cache: "no-store" });
  const data = await r.json();
  config = data.config;
  build();
  save.disabled = false;
  msg.className = "";
  msg.textContent = data.can_restart ? "" : "Après avoir enregistré, relance le bot pour appliquer.";
  setLive(true);
}

async function started() {
  try { return (await (await fetch("/health", { cache: "no-store" })).json()).started; } catch (e) { return null; }
}

function say(text, cls = "") { msg.className = cls; msg.textContent = text; }

save.onclick = async e => {
  e.preventDefault();
  const next = structuredClone(config);
  for (const [, fields] of SECTIONS) for (const [path, label, type] of fields) {
    const v = read(path, type);
    if (Number.isNaN(v) || (Array.isArray(v) && v.some(Number.isNaN)) || (v && typeof v === "object" && Object.values(v).some(Number.isNaN)))
      return say(`« ${label} » : nombre vide ou invalide.`, "err");
    put(next, path, v);
  }
  save.disabled = true;
  say("Enregistrement...");
  const before = await started();
  try {
    const r = await fetch("/api/config", { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: JSON.stringify({ config: next }) });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || r.status);
    config = next;
    if (!data.restarting) { save.disabled = false; return say("Enregistré.", "ok"); }
    say("Enregistré. Le bot redémarre (il finit d'abord son scan en cours)...");
    for (let i = 0; i < 120; i++) {
      await new Promise(res => setTimeout(res, 2000));
      const now = await started();
      setLive(!!now);
      if (now && now !== before) { await load(); return say("Enregistré, le bot tourne avec les nouveaux réglages.", "ok"); }
    }
    say("Le bot n'est pas revenu après 4 minutes : regarde bot.log sur le serveur.", "err");
  } catch (err) {
    say(String(err.message || err), "err");
    save.disabled = false;
  }
};

load().catch(() => { say("Impossible de charger les réglages.", "err"); setLive(false); });
</script>
</body>
</html>
"""
