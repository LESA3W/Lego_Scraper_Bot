# ruff: noqa: E501
"""The website: a deals page and a settings page. No build step.

The interface is in French: the bot watches French resale sites for a French user.
Fonts come from Google Fonts with system fallbacks, everything else is inline.
"""

from lego_scraper.assets import EBAY_LOGO, FACEBOOK_LOGO, LEBONCOIN_LOGO, VINTED_LOGO

_ICONS = {
    "tag": '<path d="M12.6 2.6A2 2 0 0 0 11.2 2H4a2 2 0 0 0-2 2v7.2a2 2 0 0 0 .6 1.4l8.7 8.7a2.4 2.4 0 0 0 3.4 0l6.6-6.6a2.4 2.4 0 0 0 0-3.4z"/><circle cx="7.5" cy="7.5" r="1.2" fill="currentColor" stroke="none"/>',
    "star": '<path d="m12 2.8 2.8 5.7 6.3.9-4.6 4.4 1.1 6.2L12 17l-5.6 3 1.1-6.2L2.9 9.4l6.3-.9z"/>',
    "heart": '<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7Z"/>',
    "alert": '<path d="m21.7 18-8-14a2 2 0 0 0-3.4 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.7-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "bell": '<path d="M10.3 21a2 2 0 0 0 3.4 0"/><path d="M3.3 15.3A1 1 0 0 0 4 17h16a1 1 0 0 0 .7-1.7C19.4 14 18 12.5 18 8A6 6 0 0 0 6 8c0 4.5-1.4 6-2.7 7.3"/>',
    "bell-off": '<path d="M10.3 21a2 2 0 0 0 3.4 0"/><path d="M17 17H4a1 1 0 0 1-.7-1.7C4.6 14 6 12.5 6 8a6 6 0 0 1 .3-1.7"/><path d="m2 2 20 20"/><path d="M8.7 3A6 6 0 0 1 18 8c0 2.7.8 4.7 1.7 6"/>',
    "external": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    "box": '<path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4a2 2 0 0 0 1-1.7Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "note": '<path d="M12 20h9"/><path d="M16.4 3.6a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "pause": '<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>',
    "play": '<path d="M6 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L7.5 3.64A1 1 0 0 0 6 4.5Z"/>',
    "copy": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M4 16V5a2 2 0 0 1 2-2h11"/>',
    "download": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    "ban": '<circle cx="12" cy="12" r="10"/><path d="m4.9 4.9 14.2 14.2"/>',
    "lego-head": '<rect x="8" y="2" width="8" height="3" rx="1"/><rect x="4" y="5" width="16" height="13" rx="3.5"/><rect x="7" y="18" width="10" height="3.5" rx="1"/><circle cx="9.5" cy="10.5" r=".9" fill="currentColor" stroke="none"/><circle cx="14.5" cy="10.5" r=".9" fill="currentColor" stroke="none"/><path d="M9.2 13.6c1.6 1.3 4 1.3 5.6 0"/>',
    "user": '<circle cx="12" cy="8" r="5"/><path d="M20 21a8 8 0 0 0-16 0"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "eye-off": '<path d="M17.9 17.9A10.4 10.4 0 0 1 12 19c-6.5 0-10-7-10-7a18 18 0 0 1 4.1-5.1M9.9 5.2A9.6 9.6 0 0 1 12 5c6.5 0 10 7 10 7a18 18 0 0 1-2.2 3.2M14.1 14.1a3 3 0 1 1-4.2-4.2M2 2l20 20"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "trend-down": '<path d="M16 17h6v-6"/><path d="m22 17-8.5-8.5-5 5L2 7"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "sliders": '<path d="M10 5H3"/><path d="M12 19H3"/><path d="M14 3v4"/><path d="M16 17v4"/><path d="M21 12h-9"/><path d="M21 19h-5"/><path d="M21 5h-7"/><path d="M8 10v4"/><path d="M8 12H3"/>',
    "gear": '<path d="M12.2 2h-.4a2 2 0 0 0-2 2v.2a2 2 0 0 1-1 1.7l-.4.3a2 2 0 0 1-2 0l-.2-.1a2 2 0 0 0-2.7.7l-.2.4a2 2 0 0 0 .7 2.7l.2.1a2 2 0 0 1 1 1.7v.5a2 2 0 0 1-1 1.7l-.2.1a2 2 0 0 0-.7 2.7l.2.4a2 2 0 0 0 2.7.7l.2-.1a2 2 0 0 1 2 0l.4.3a2 2 0 0 1 1 1.7v.2a2 2 0 0 0 2 2h.4a2 2 0 0 0 2-2v-.2a2 2 0 0 1 1-1.7l.4-.3a2 2 0 0 1 2 0l.2.1a2 2 0 0 0 2.7-.7l.2-.4a2 2 0 0 0-.7-2.7l-.2-.1a2 2 0 0 1-1-1.7v-.5a2 2 0 0 1 1-1.7l.2-.1a2 2 0 0 0 .7-2.7l-.2-.4a2 2 0 0 0-2.7-.7l-.2.1a2 2 0 0 1-2 0l-.4-.3a2 2 0 0 1-1-1.7V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
    "gift": '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5A4.8 8 0 0 1 12 8a4.8 8 0 0 1 4.5-5 2.5 2.5 0 0 1 0 5"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.7 9a1 1 0 0 1-.6 0C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.2-2.7a1.2 1.2 0 0 1 1.6 0C14.5 3.8 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.1 10.4A6 6 0 1 1 10.3 18"/><path d="M7 6h1v4"/><path d="m16.7 13.9.7.7-2.8 2.8"/>',
    "refresh": '<path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/>',
    "store": '<path d="m2 7 4.4-4.4A2 2 0 0 1 7.8 2h8.4a2 2 0 0 1 1.4.6L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M2 7h20"/>',
    "chev": '<path d="m9 18 6-6-6-6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
}


def _icon(name: str, cls: str = "i") -> str:
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{_ICONS[name]}</svg>'


_ICONS_JS = "const ICONS = {" + ",".join(
    f'"{k}": `{_icon(k)}`' for k in _ICONS) + "};\nconst ic = n => ICONS[n];\n"

_HEAD = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f1e7" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#141210" media="(prefers-color-scheme: dark)">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect x='8' y='30' width='84' height='56' rx='10' fill='%23c8102e'/><rect x='22' y='14' width='20' height='20' rx='5' fill='%23c8102e'/><rect x='58' y='14' width='20' height='20' rx='5' fill='%23c8102e'/></svg>">
<style>
:root {
  --paper: #f6f1e7; --paper-2: #efe8da; --card: #fffdf8; --ink: #1b1813; --muted: #5f594e; --faint: #8a8376;
  --line: #e3dccd; --red: #c8102e; --red-ink: #ffffff; --yellow: #ffcd00; --yellow-soft: #fff3c2;
  --green: #0f7a3d; --green-soft: #e2f3e8; --amber: #8a5300; --amber-soft: #fdefd6;
  --seen: #7d776b; --chip: #ebe3d3; --green-solid: #13893f;
  --shadow-1: 0 1px 0 rgba(27,24,19,.04), 0 1px 3px rgba(27,24,19,.06);
  --shadow-2: 0 2px 4px rgba(27,24,19,.06), 0 12px 28px -8px rgba(27,24,19,.18);
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
  --display: "Bricolage Grotesque", ui-rounded, "Segoe UI", system-ui, sans-serif;
  --body: "Instrument Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: #141210; --paper-2: #1b1916; --card: #1f1c18; --ink: #f3eee4; --muted: #b0a898; --faint: #857e71;
    --line: #322e28; --yellow-soft: #3a3010; --green: #5fd38a; --green-soft: #15301f;
    --amber: #f2b65c; --amber-soft: #36270f; --seen: #5c574f; --chip: #2a2621;
    --shadow-1: none; --shadow-2: 0 12px 28px -10px rgba(0,0,0,.6);
  }
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 15px/1.45 var(--body);
  -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility; }
header { position: sticky; top: 0; z-index: 20; background: color-mix(in srgb, var(--paper) 85%, transparent);
  backdrop-filter: saturate(1.4) blur(12px); -webkit-backdrop-filter: saturate(1.4) blur(12px); border-bottom: 1px solid var(--line); }
.bar { max-width: 1280px; margin: 0 auto; padding: 12px 20px; display: flex; align-items: center; gap: 16px; }
.logo { display: flex; align-items: center; gap: 11px; color: inherit; text-decoration: none; border-radius: 10px;
  font: 800 21px/1 var(--display); letter-spacing: -.025em; transition: opacity 150ms ease; }
.logo:hover { opacity: .8; }
.logo .mark { width: 30px; height: 22px; position: relative; top: 2px; background: var(--red); border-radius: 5px; box-shadow: inset 0 -3px 0 rgba(0,0,0,.2); }
.logo .mark::before, .logo .mark::after { content: ""; position: absolute; top: -6px; width: 9px; height: 7px; background: var(--red); border-radius: 3px 3px 0 0; box-shadow: inset 0 -2px 0 rgba(0,0,0,.12); }
.logo .mark::before { left: 4px; } .logo .mark::after { right: 4px; }
.logo em { font-style: normal; color: var(--red); }
.iconbtn { width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center; color: var(--muted); text-decoration: none;
  border: 1px solid var(--line); background: var(--card); box-shadow: var(--shadow-1);
  transition: color 150ms ease, background-color 150ms ease, transform 160ms var(--ease-out); }
.iconbtn:hover { color: var(--ink); }
.iconbtn:active { transform: scale(.95); }
.iconbtn svg.i { width: 20px; height: 20px; transition: transform 400ms var(--ease-out); }
@media (hover: hover) and (pointer: fine) { .iconbtn:hover svg.i { transform: rotate(45deg); } }
.iconbtn[aria-current="page"] { color: var(--paper); background: var(--ink); border-color: var(--ink); }
.live { padding: 6px 11px 6px 9px; border-radius: 999px; background: var(--card); border: 1px solid var(--line); }
.live { display: flex; align-items: center; gap: 7px; color: var(--muted); font-size: 13px; font-weight: 500; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--green); position: relative; }
.dot.on::after { content: ""; position: absolute; inset: -4px; border-radius: 50%; border: 2px solid var(--green); opacity: 0; animation: ping 2.4s var(--ease-out) infinite; }
.dot.off { background: var(--red); }
.dot.pause { background: var(--amber); }
.botctl { position: relative; }
button.live { cursor: pointer; font: inherit; font-size: 13px; transition: background-color 150ms ease, transform 160ms var(--ease-out); }
button.live:active { transform: scale(.97); }
@media (hover: hover) and (pointer: fine) { button.live:hover { background: var(--paper-2); } }
button.live svg.i { width: 14px; height: 14px; transform: rotate(90deg); transition: transform 200ms var(--ease-out); }
button.live[aria-expanded="true"] svg.i { transform: rotate(-90deg); }
.botmenu { position: absolute; top: calc(100% + 8px); left: 0; z-index: 70; width: 270px; padding: 6px; border-radius: 14px;
  background: var(--card); border: 1px solid var(--line); box-shadow: 0 12px 32px rgba(20,18,16,.22);
  transform-origin: top left; animation: menu-in 150ms var(--ease-out); }
@keyframes menu-in { from { opacity: 0; transform: scale(.96) translateY(-4px); } }
.botmenu button { display: flex; align-items: center; gap: 12px; width: 100%; border: 0; background: transparent; cursor: pointer;
  padding: 10px 12px; border-radius: 10px; font: 600 15px/1.2 var(--body); color: var(--ink); text-align: left; }
.botmenu button:hover, .botmenu button:focus-visible { background: var(--paper-2); outline: none; }
.botmenu button[hidden] { display: none; }
.botmenu svg.i { width: 18px; height: 18px; flex: none; }
.botmenu small { display: block; color: var(--muted); font-weight: 500; font-size: 12.5px; margin-top: 2px; }
.botmenu [data-bot="pause"] svg.i { color: var(--amber); }
.botmenu [data-bot="resume"] svg.i { color: var(--green); }
@keyframes ping { 0% { transform: scale(.5); opacity: .7; } 100% { transform: scale(1.4); opacity: 0; } }
.spacer { flex: 1; }
.chips { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
.chip { font: 600 13px/1 var(--body); border: 1px solid transparent; cursor: pointer; color: var(--ink); background: var(--chip);
  padding: 0 12px; height: 32px; border-radius: 999px; display: inline-flex; align-items: center; gap: 6px;
  transition: background-color 150ms ease, color 150ms ease, transform 160ms var(--ease-out); }
.chip[aria-pressed="true"] { background: var(--ink); color: var(--paper); }
.chip:active { transform: scale(.97); }
.chip .n { font-variant-numeric: tabular-nums; opacity: .7; }
.sep { width: 1px; height: 20px; background: var(--line); margin: 0 2px; }
:focus-visible { outline: 3px solid var(--yellow); outline-offset: 2px; border-radius: 6px; }
main { max-width: 1280px; margin: 0 auto; padding: 20px 20px 100px; }
svg.i { width: 16px; height: 16px; flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.toast { position: fixed; left: 50%; bottom: 20px; z-index: 40; transform: translate(-50%, 0); display: flex; align-items: center; gap: 14px;
  background: var(--ink); color: var(--paper); padding: 10px 10px 10px 16px; border-radius: 12px; box-shadow: var(--shadow-2); font-weight: 500;
  transition: transform 240ms var(--ease-out), opacity 240ms var(--ease-out); }
.toast[hidden] { display: flex; opacity: 0; transform: translate(-50%, 140%); pointer-events: none; transition-duration: 160ms; }
.toast button { font: 700 13px/1 var(--body); border: 0; cursor: pointer; border-radius: 8px; padding: 9px 12px; background: var(--yellow); color: #1b1813;
  transition: transform 160ms var(--ease-out); }
.toast button:active { transform: scale(.97); }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 1ms !important; animation-iteration-count: 1 !important; }
  .toast, .toast[hidden] { transition-property: opacity; }
}
</style>
"""


def _header(current: str) -> str:
    on = ' aria-current="page"' if current == "settings" else ""
    return f"""<header><div class="bar">
  <a class="logo" href="/" aria-label="Lego Scraper, les affaires"><span class="mark" aria-hidden="true"></span>Lego <em>Scraper</em></a>
  <div class="botctl"><button class="live" id="live" type="button" aria-haspopup="menu" aria-expanded="false" title="Mettre en pause ou redémarrer le bot"><span class="dot on" id="dot"></span><span id="status" role="status">En direct</span>{_icon("chev")}</button>
  <div class="botmenu" id="botmenu" role="menu" hidden>
    <button type="button" role="menuitem" data-bot="pause">{_icon("pause")}<span>Mettre en pause<small>Le scan s'arrête, le site reste en ligne</small></span></button>
    <button type="button" role="menuitem" data-bot="resume">{_icon("play")}<span>Relancer le scan<small>Reprend là où il s'était arrêté</small></span></button>
    <button type="button" role="menuitem" data-bot="restart">{_icon("refresh")}<span>Redémarrer le bot<small>Environ 30 secondes</small></span></button>
  </div></div>
  <div class="spacer"></div>
  <a class="iconbtn" href="/reglages" title="Réglages" aria-label="Réglages"{on}>{_icon("gear")}</a>
</div></header>"""


_BOT_SCRIPT = r"""<script>
// Bot controls in the header, shared by both pages. The page calls setLive(ok) after each poll.
(() => {
  const btn = document.getElementById("live"), menu = document.getElementById("botmenu");
  const label = document.getElementById("status").textContent;
  let busy = "";
  window.botOk = true; window.botPaused = false;
  window.paintBot = () => {
    const ok = window.botOk, paused = window.botPaused;
    document.getElementById("dot").className = "dot " + (busy || paused ? "pause" : ok ? "on" : "off");
    document.getElementById("status").textContent = busy || (!ok ? "Bot injoignable" : paused ? "En pause" : label);
    menu.querySelector('[data-bot="pause"]').hidden = paused;
    menu.querySelector('[data-bot="resume"]').hidden = !paused;
  };
  const health = async () => { try { return await (await fetch("/health", { cache: "no-store" })).json(); } catch (e) { return null; } };
  const refresh = async () => { const h = await health(); if (h) { window.botPaused = !!h.paused; } window.botOk = !!h; window.paintBot(); return h; };
  const close = () => { menu.hidden = true; btn.setAttribute("aria-expanded", "false"); };
  btn.addEventListener("click", () => {
    const open = menu.hidden;
    menu.hidden = !open; btn.setAttribute("aria-expanded", String(open));
    if (open) { refresh(); menu.querySelector("button:not([hidden])")?.focus(); }
  });
  document.addEventListener("pointerdown", e => { if (!menu.hidden && !e.target.closest(".botctl")) close(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !menu.hidden) { close(); btn.focus(); } });
  const post = what => fetch(`/api/bot/${what}`, { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: "{}" });
  menu.addEventListener("click", async e => {
    const b = e.target.closest("[data-bot]"); if (!b) return;
    close();
    const what = b.dataset.bot;
    if (what === "restart") {
      const before = (await health())?.started;
      busy = "Redémarrage..."; window.paintBot();
      try { if (!(await post("restart")).ok) throw 0; } catch (err) { busy = ""; await refresh(); return; }
      for (let i = 0; i < 60; i++) {
        await new Promise(r => setTimeout(r, 2000));
        const h = await health();
        if (h && h.started !== before) break;
      }
      busy = ""; await refresh();
      return;
    }
    try { if (!(await post(what)).ok) throw 0; window.botPaused = what === "pause"; window.botOk = true; }
    catch (err) { window.botOk = false; }
    window.paintBot();
  });
  refresh(); setInterval(refresh, 15000);
})();
</script>
"""


DEALS_PAGE = _HEAD + r"""<title>Lego Scraper</title>
<style>
.stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 14px; }
.toolbar { display: flex; align-items: center; gap: 10px; margin-bottom: 18px; flex-wrap: wrap; }
.toolbar .count { font: 700 15px/1 var(--display); color: var(--muted); }
.toolbar .count b { color: var(--ink); }
.stat { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 12px 16px; box-shadow: var(--shadow-1); }
.stat b { display: block; font: 800 26px/1.1 var(--display); letter-spacing: -.02em; font-variant-numeric: tabular-nums; white-space: nowrap; }
.stat span { color: var(--muted); font-size: 13px; font-weight: 500; }
.stat.hot b { color: var(--green); }
.grid { position: relative; display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 18px; }
.card { position: relative; background: var(--card); border: 1px solid var(--line); border-radius: 16px; overflow: hidden;
  display: flex; flex-direction: column; box-shadow: var(--shadow-1);
  transition: box-shadow 200ms ease, transform 200ms var(--ease-out), border-color 200ms ease; }
@media (hover: hover) and (pointer: fine) { .card:hover { box-shadow: var(--shadow-2); transform: translateY(-2px); } }
.card.enter { animation: card-in 320ms var(--ease-out) both; animation-delay: calc(var(--i, 0) * 45ms); }
@keyframes card-in { from { opacity: 0; transform: translateY(10px) scale(.98); } }
.card.fresh { border-color: var(--yellow); box-shadow: 0 0 0 3px var(--yellow), var(--shadow-1); }
.card.leaving { position: absolute; margin: 0; z-index: 1; pointer-events: none; animation: card-out 170ms var(--ease-out) forwards; }
@keyframes card-out { to { opacity: 0; transform: scale(.95); } }
@media (prefers-reduced-motion: reduce) {
  @keyframes card-in { from { opacity: 0; } }
  @keyframes card-out { to { opacity: 0; } }
  .card:hover { transform: none; }
}
/* Same frame for every photo: cropped to fill, so every card has the same shape. */
.photo { position: relative; height: 200px; flex: none; background: var(--paper-2); overflow: hidden; }
.photo .track { position: absolute; inset: 0; display: flex; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; overscroll-behavior-x: contain; }
.photo .track::-webkit-scrollbar { display: none; }
.photo img.shot { flex: 0 0 100%; width: 100%; height: 100%; object-fit: cover; scroll-snap-align: start; opacity: 0; transition: opacity 300ms ease; }
.photo .nav { position: absolute; top: 50%; width: 30px; height: 30px; margin-top: -15px; border: 0; border-radius: 50%; cursor: pointer;
  display: grid; place-items: center; background: rgba(255,255,255,.92); color: #1b1813; box-shadow: 0 2px 8px rgba(0,0,0,.25);
  opacity: 0; transition: opacity 150ms ease, transform 160ms var(--ease-out); }
.photo .nav svg.i { width: 18px; height: 18px; stroke-width: 2.4; }
.photo .nav.prev { left: 8px; } .photo .nav.prev svg.i { transform: rotate(180deg); }
.photo .nav.next { right: 8px; }
.photo .nav:active { transform: scale(.9); }
.photo .nav[disabled] { opacity: 0 !important; pointer-events: none; }
@media (hover: hover) and (pointer: fine) { .photo:hover .nav { opacity: 1; } }
.photo .dots { position: absolute; left: 50%; bottom: 12px; transform: translateX(-50%); display: flex; gap: 5px; padding: 4px 6px;
  border-radius: 999px; background: rgba(20,18,16,.45); pointer-events: none; }
.photo .dots span { width: 6px; height: 6px; border-radius: 50%; background: rgba(255,255,255,.55); transition: background-color 150ms ease, transform 150ms ease; }
.photo .dots span.on { background: #fff; transform: scale(1.2); }
.preview { position: fixed; z-index: 55; padding: 8px; border-radius: 16px; background: var(--card); border: 1px solid var(--line);
  box-shadow: 0 18px 48px rgba(20,18,16,.3); pointer-events: none; opacity: 0; transform: scale(.96);
  transition: opacity 140ms ease, transform 160ms var(--ease-out); }
.preview.on { opacity: 1; transform: none; }
.preview img { display: block; width: 100%; height: 100%; object-fit: contain; border-radius: 10px; background: #fff; }
.preview .count { position: absolute; right: 16px; bottom: 16px; font: 700 12px/1 var(--body); color: #fff; background: rgba(20,18,16,.6);
  padding: 5px 8px; border-radius: 999px; }
@media (prefers-reduced-motion: reduce) { .preview { transition: none; } }
.photo img.shot.ok { opacity: 1; }
.photo .none { position: absolute; inset: 0; display: grid; place-items: center; color: var(--faint); }
.photo .none svg { width: 44px; height: 44px; stroke-width: 1.5; }
.sealed { position: absolute; top: 48px; left: 10px; background: rgba(20,18,16,.72); color: #fff; font: 700 12px/1 var(--body);
  padding: 5px 8px; border-radius: 999px; backdrop-filter: blur(4px); }
.off.free { background: var(--yellow); color: #1b1813; box-shadow: 0 2px 8px rgba(180,140,0,.4); }
.off { position: absolute; top: 10px; left: 10px; background: var(--green-solid); color: #fff; font: 800 15px/1 var(--display);
  padding: 7px 10px; border-radius: 999px; letter-spacing: -.01em; box-shadow: 0 2px 8px rgba(10,90,45,.35); }
.src { position: absolute; bottom: 10px; left: 10px; width: 30px; height: 30px; border-radius: 8px; box-shadow: 0 0 0 2px rgba(255,255,255,.9), 0 2px 8px rgba(0,0,0,.3); }
.src-text { position: absolute; bottom: 10px; left: 10px; font: 700 12px/1 var(--body); padding: 6px 9px; border-radius: 999px; background: #ec5a13; color: #fff; }
/* "Déjà vu" grows out of the hide button: one dark capsule, one shadow. */
.ctl { position: absolute; top: 10px; right: 10px; display: flex; align-items: center; height: 36px; border-radius: 999px;
  background: rgba(20,18,16,.62); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px); box-shadow: 0 2px 8px rgba(0,0,0,.25); color: #fff; }
.seen-tag { display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; overflow: hidden; font: 700 12px/1 var(--body);
  max-width: 0; opacity: 0; padding-left: 0; transition: max-width 260ms var(--ease-out), opacity 180ms ease, padding-left 260ms var(--ease-out); }
.seen-tag svg.i { width: 14px; height: 14px; }
.card.is-seen .seen-tag { max-width: 90px; opacity: 1; padding-left: 12px; }
.fav { position: absolute; bottom: 10px; right: 10px; width: 38px; height: 38px; border: 0; cursor: pointer; border-radius: 50%;
  display: grid; place-items: center; color: #fff; background: rgba(20,18,16,.62); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  box-shadow: 0 2px 8px rgba(0,0,0,.25);
  transition: background-color 150ms ease, transform 160ms var(--ease-out), color 150ms ease; }
@media (hover: hover) and (pointer: fine) { .fav:hover { background: rgba(20,18,16,.78); } }
.fav:active { transform: scale(.9); }
.fav svg.i { width: 18px; height: 18px; transition: transform 220ms var(--ease-out); }
.finds { display: flex; gap: 6px; flex: none; margin-left: auto; }
.find { width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center; color: #fff;
  transition: transform 160ms var(--ease-out), filter 150ms ease; }
.find svg.i { width: 14px; height: 14px; stroke-width: 2.6; }
.find.vt { background: #09a5ae; }
.find.lbc { background: #ec5a13; }
@media (hover: hover) and (pointer: fine) { .find:hover { filter: brightness(.92); } }
.find:active { transform: scale(.9); }
.card.is-fav .fav { color: var(--yellow); background: rgba(20,18,16,.78); }
.card.is-fav .fav svg.i { fill: var(--yellow); transform: scale(1.08); }
.hide { width: 36px; height: 36px; border: 0; cursor: pointer; border-radius: 50%; display: grid; place-items: center; color: #fff; background: transparent;
  transition: background-color 150ms ease, transform 160ms var(--ease-out); }
.hide:hover { background: rgba(255,255,255,.14); }
.hide:active { transform: scale(.92); }
.hide svg.i { width: 18px; height: 18px; }
.body { padding: 14px 16px 12px; display: flex; flex-direction: column; gap: 9px; flex: 1; }
/* Fixed-height rows: whatever the text, buttons land at the same place on every card. */
.set, .meta, .nego { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.set { color: var(--muted); font-size: 12px; font-weight: 600; letter-spacing: .02em; text-transform: uppercase; height: 26px;
  display: flex; align-items: center; gap: 8px; }
.set .set-name { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.set b { color: var(--ink); font-weight: 700; }
.set .theme { color: var(--red); font-weight: 800; margin-right: 6px; }
.title { margin: 0; font: 600 16px/1.3 var(--body); height: calc(2 * 1.3em);
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.prices { display: flex; align-items: baseline; gap: 9px; height: 32px; overflow: hidden; white-space: nowrap; }
.price { font: 800 28px/1 var(--display); letter-spacing: -.03em; font-variant-numeric: tabular-nums; color: var(--green); }
.ref { color: var(--faint); text-decoration: line-through; font-size: 14px; font-variant-numeric: tabular-nums; }
.drop { color: var(--green); font-weight: 700; font-size: 12px; display: inline-flex; align-items: center; gap: 3px; }
.drop svg.i { width: 13px; height: 13px; }
.shop { display: flex; align-items: center; gap: 7px; height: 20px; font-size: 13px; color: var(--muted);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.shop svg.i { width: 15px; height: 15px; flex: none; }
.shop b { color: var(--ink); font-weight: 700; font-variant-numeric: tabular-nums; }
.shop .sep { opacity: .45; }
.shop.na { background: none; color: var(--faint); }
.nego { display: flex; align-items: center; gap: 8px; background: var(--amber-soft); color: var(--amber); border-radius: 10px;
  padding: 0 12px; height: 36px; font-size: 14px; font-weight: 500; }
.nego b { font-weight: 700; font-variant-numeric: tabular-nums; }
.profit { background: var(--green-soft); color: var(--green); border-radius: 10px; height: 58px; padding: 8px 12px; overflow: hidden; }
.profit small { display: block; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; opacity: .85; }
.profit b { font: 800 21px/1.25 var(--display); letter-spacing: -.02em; font-variant-numeric: tabular-nums; white-space: nowrap; }
.profit .to { opacity: .55; font-weight: 600; margin: 0 6px; }
.na { background: var(--paper-2); color: var(--faint); }
.profit { position: relative; }
.profit.clickable { cursor: pointer; transition: filter 150ms ease, transform 160ms var(--ease-out); }
.profit.clickable:hover { filter: brightness(.97); }
.profit.clickable:active { transform: scale(.985); }
.profit .see { position: absolute; right: 10px; bottom: 8px; display: inline-flex; align-items: center; gap: 2px; font: 700 12px/1 var(--body); opacity: .8; }
.profit .see svg.i { width: 14px; height: 14px; }
.captcha-banner { display: flex; align-items: center; gap: 14px; width: 100%; margin: 0 0 14px; padding: 12px 16px; border: 0; border-radius: 14px; cursor: pointer;
  background: #ec5a13; color: #fff; text-align: left; font: 500 14px/1.35 var(--body); box-shadow: 0 6px 18px -6px rgba(236,90,19,.6);
  animation: captcha-in 260ms var(--ease-out); transition: transform 160ms var(--ease-out); }
.captcha-banner[hidden] { display: none; }
.captcha-banner:active { transform: scale(.99); }
.captcha-banner img { width: 38px; height: 38px; border-radius: 10px; flex: none; }
.captcha-banner b { display: block; font: 800 16px/1.2 var(--display); }
.captcha-banner svg.i { margin-left: auto; width: 22px; height: 22px; }
@keyframes captcha-in { from { opacity: 0; transform: translateY(-6px); } }
.captcha-box { width: min(980px, 100%); }
.captcha-screen { position: relative; padding: 10px; overflow: auto; }
.captcha-screen img { display: block; width: 100%; height: auto; border-radius: 10px; touch-action: none; user-select: none; cursor: crosshair; background: var(--paper-2); }
.captcha-state { position: absolute; left: 22px; top: 22px; background: rgba(20,18,16,.75); color: #fff; font: 700 13px/1 var(--body); padding: 7px 10px; border-radius: 999px; }
.captcha-state:empty { display: none; }
/* Comparables window. */
.sheet { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center; padding: 16px;
  background: rgba(20,18,16,.45); opacity: 0; pointer-events: none; transition: opacity 160ms ease; }
.sheet.open { opacity: 1; pointer-events: auto; transition-duration: 200ms; }
.sheet .box { width: min(680px, 100%); max-height: min(82vh, 900px); display: flex; flex-direction: column; background: var(--card);
  border-radius: 18px; box-shadow: var(--shadow-2); overflow: hidden; transform: translateY(14px) scale(.98);
  transition: transform 160ms var(--ease-out); }
.sheet.open .box { transform: none; transition-duration: 240ms; }
@media (prefers-reduced-motion: reduce) { .sheet .box, .sheet.open .box { transform: none; } }
.sheet header { position: static; backdrop-filter: none; background: none; padding: 16px 18px 12px; border-bottom: 1px solid var(--line); }
.sheet h3 { margin: 0 34px 4px 0; font: 800 19px/1.2 var(--display); }
.sheet .sum { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.sheet .kpi { background: var(--paper-2); border-radius: 10px; padding: 6px 10px; font-size: 12px; color: var(--muted); }
.sheet .kpi b { display: block; color: var(--ink); font: 800 17px/1.2 var(--display); }
.sheet .kpi.main { background: var(--green-soft); color: var(--green); }
.sheet .kpi.main b { color: var(--green); }
.sheet .note { color: var(--muted); font-size: 12.5px; margin: 10px 0 0; }
.sheet .x { position: absolute; top: 12px; right: 12px; width: 34px; height: 34px; border: 0; border-radius: 50%; background: var(--chip);
  color: var(--ink); cursor: pointer; display: grid; place-items: center; transition: transform 160ms var(--ease-out); }
.sheet .x:active { transform: scale(.94); }
.sheet .head-wrap { position: relative; }
.sheet .list { overflow: auto; padding: 6px 8px 10px; }
.cmp { display: grid; grid-template-columns: 52px minmax(0, 1fr) auto; gap: 12px; align-items: center; padding: 8px 10px; border-radius: 12px;
  text-decoration: none; color: inherit; transition: background-color 150ms ease; }
.cmp:hover { background: var(--paper-2); }
.cmp img, .cmp .noimg { width: 52px; height: 52px; border-radius: 10px; object-fit: cover; background: var(--paper-2); }
.cmp .t { display: block; font-weight: 600; font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: inherit; text-decoration: none; }
.cmp .t:hover { text-decoration: underline; text-underline-offset: 3px; }
.cmp .end { display: flex; flex-direction: column; align-items: flex-end; gap: 6px; }
.go-link { display: inline-flex; align-items: center; gap: 4px; font: 700 12px/1 var(--body); color: var(--ink); text-decoration: none;
  background: var(--chip); padding: 6px 9px; border-radius: 8px; transition: background-color 150ms ease, transform 160ms var(--ease-out); }
.go-link:hover { background: color-mix(in srgb, var(--chip) 80%, var(--ink)); }
.go-link:active { transform: scale(.96); }
.go-link svg.i { width: 13px; height: 13px; }
.cmp .s { color: var(--muted); font-size: 12px; }
.sell-box { width: min(760px, 100%); }
.sell-body { padding: 14px 18px 18px; display: flex; flex-direction: column; gap: 16px; }
.photos { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.ph { display: flex; flex-direction: column; gap: 6px; }
.ph .frame { aspect-ratio: 1; border-radius: 12px; background: #fff; border: 1px solid var(--line); display: grid; place-items: center; overflow: hidden; }
.ph img { width: 100%; height: 100%; object-fit: contain; }
.ph .cap { font: 700 13px/1.2 var(--body); }
.ph .cap small { color: var(--muted); font-weight: 600; margin-right: 4px; }
.fld { display: flex; flex-direction: column; gap: 6px; }
.fld .lab { display: flex; align-items: center; justify-content: space-between; gap: 8px; font: 700 14px/1 var(--body); }
.fld input[type=text], .fld textarea { width: 100%; font: 500 15px/1.45 var(--body); color: var(--ink); background: var(--paper);
  border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; }
.fld textarea { min-height: 300px; resize: vertical; }
.fld input:focus, .fld textarea:focus { outline: 2px solid var(--ink); outline-offset: 1px; }
.copy { display: inline-flex; align-items: center; gap: 5px; border: 0; cursor: pointer; background: var(--chip); color: var(--ink);
  font: 700 13px/1 var(--body); padding: 8px 11px; border-radius: 8px; transition: background-color 150ms ease, transform 160ms var(--ease-out); }
.copy:active { transform: scale(.96); }
.copy svg.i { width: 14px; height: 14px; }
.copy.done { background: var(--green-soft); color: var(--green); }
.retired { display: flex; align-items: center; gap: 10px; font: 600 15px/1.3 var(--body); cursor: pointer; }
.retired input { width: 20px; height: 20px; accent-color: var(--ink); }
.retired small { display: block; color: var(--muted); font-weight: 500; font-size: 12.5px; }
.go-lbc { display: flex; align-items: center; justify-content: center; gap: 8px; height: 48px; border-radius: 12px; background: #ec5a13;
  color: #fff; font: 800 16px/1 var(--body); text-decoration: none; transition: filter 150ms ease, transform 160ms var(--ease-out); }
.go-lbc:hover { filter: brightness(.95); }
.go-lbc:active { transform: scale(.98); }
.go-lbc svg.i { width: 18px; height: 18px; }
.tip { margin: 0; color: var(--muted); font-size: 13.5px; }
.fld .count { color: var(--faint); font-size: 12.5px; }
.seo { margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; font-size: 14.5px; line-height: 1.4; }
.seo b { font-weight: 700; }
@media (max-width: 560px) { .photos { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; } .ph .cap { font-size: 12px; } }
.cmp .pr { font: 800 17px/1 var(--display); font-variant-numeric: tabular-nums; }
.cmp.out { opacity: .5; }
.cmp.out .pr { text-decoration: line-through; }
.cmp.med { box-shadow: inset 3px 0 0 var(--green); }
.actions { margin-top: auto; display: grid; grid-template-columns: 1.5fr 1fr 1fr; gap: 8px; }
.btn { display: flex; align-items: center; justify-content: center; gap: 6px; height: 40px; border-radius: 10px;
  text-decoration: none; font: 700 14px/1 var(--body); background: var(--chip); color: var(--ink); white-space: nowrap; cursor: pointer;
  transition: background-color 200ms ease, color 200ms ease, transform 160ms var(--ease-out); }
.btn:active { transform: scale(.97); }
@media (hover: hover) and (pointer: fine) { .btn:hover { background: color-mix(in srgb, var(--chip) 80%, var(--ink)); } }
.btn.main { background: var(--ink); color: var(--paper); }
.btn.adlb { background: #f16d26; color: #fff; }
.ctx { position: fixed; z-index: 60; min-width: 220px; max-width: 300px; padding: 6px; border-radius: 12px; background: var(--card);
  border: 1px solid var(--line); box-shadow: 0 12px 32px rgba(20,18,16,.22); transform-origin: top left;
  animation: ctx-in 140ms var(--ease-out); }
@keyframes ctx-in { from { opacity: 0; transform: scale(.96); } }
.ctx button { display: flex; align-items: center; gap: 10px; width: 100%; border: 0; background: transparent; cursor: pointer;
  padding: 10px 12px; border-radius: 8px; font: 600 14px/1.2 var(--body); color: var(--red); text-align: left; }
.ctx button:hover, .ctx button:focus-visible { background: var(--paper-2); outline: none; }
.ctx button svg.i { width: 18px; height: 18px; flex: none; }
.ctx small { display: block; color: var(--muted); font-weight: 500; font-size: 12px; margin-top: 2px; }
@media (hover: hover) and (pointer: fine) { .btn.adlb:hover { background: #d85a16; } }
@media (hover: hover) and (pointer: fine) { .btn.main:hover { background: color-mix(in srgb, var(--ink) 85%, var(--red)); } }
.card.is-seen .btn.main { background: var(--seen); color: #fff; }
.btn[aria-disabled="true"] { opacity: .38; pointer-events: none; }
.meta { display: flex; align-items: center; gap: 12px; color: var(--muted); font-size: 12.5px; height: 18px; }
.meta span { display: inline-flex; align-items: center; gap: 4px; flex: none; }
.meta svg.i { width: 13px; height: 13px; }
.meta .warn { color: var(--amber); font-weight: 700; }
.note-btn { margin-left: auto; display: inline-flex; align-items: center; gap: 5px; min-width: 0; max-width: 150px; border: 0; cursor: pointer;
  background: transparent; color: var(--muted); font: 600 13px/1 var(--body); padding: 4px 7px; border-radius: 8px;
  transition: background-color 150ms ease, transform 160ms var(--ease-out); }
.meta .note-btn { flex: 0 1 auto; }
.meta .note-btn span { flex: 0 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.meta .resell { flex: none; }
.note-btn svg.i { width: 14px; height: 14px; flex: none; }
.note-btn:hover { background: var(--paper-2); color: var(--ink); }
.note-btn:active { transform: scale(.96); }
.note-btn.has { background: var(--yellow-soft); color: #5c4700; font-weight: 700; }
.meta .note-btn + .resell { margin-left: 0; }
.notepop { position: fixed; z-index: 60; width: 300px; padding: 12px; border-radius: 14px; background: var(--card);
  border: 1px solid var(--line); box-shadow: 0 12px 32px rgba(20,18,16,.22); display: flex; flex-direction: column; gap: 10px;
  transform-origin: bottom right; animation: ctx-in 150ms var(--ease-out); }
.notepop b { font: 800 15px/1.2 var(--display); }
.notepop textarea { width: 100%; min-height: 96px; resize: vertical; font: 500 15px/1.4 var(--body); color: var(--ink);
  background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 9px 11px; }
.notepop textarea:focus { outline: 2px solid var(--ink); outline-offset: 1px; }
.notepop .row2 { display: flex; gap: 8px; justify-content: flex-end; }
.notepop button { border: 0; cursor: pointer; border-radius: 9px; padding: 9px 14px; font: 700 14px/1 var(--body);
  transition: transform 160ms var(--ease-out), filter 150ms ease; }
.notepop button:active { transform: scale(.96); }
.notepop .save { background: var(--ink); color: var(--paper); }
.notepop .del { background: transparent; color: var(--red); margin-right: auto; }
.notepop small { color: var(--faint); font-size: 12px; }
.resell { margin-left: auto; display: inline-flex; align-items: center; gap: 5px; border: 0; background: transparent; cursor: pointer;
  font: 700 13px/1 var(--body); color: var(--ink); padding: 4px 6px; margin-right: -6px; border-radius: 8px;
  transition: background-color 150ms ease, transform 160ms var(--ease-out); }
.resell:hover { background: var(--paper-2); }
.resell:active { transform: scale(.96); }
.resell svg.i { width: 14px; height: 14px; }
.empty { text-align: center; color: var(--muted); padding: 80px 20px; }
.empty b { display: block; color: var(--ink); font: 800 22px/1.2 var(--display); margin-bottom: 6px; }
.empty button { margin-top: 14px; }
/* Filters panel: anchored under its button, scales from there. */
.fwrap { position: relative; }
.badge { min-width: 18px; height: 18px; padding: 0 5px; border-radius: 999px; background: var(--red); color: #fff; font-size: 11px; display: inline-grid; place-items: center; }
.panel { position: absolute; right: 0; top: calc(100% + 8px); z-index: 30; width: min(380px, calc(100vw - 28px)); background: var(--card); color: var(--ink);
  border: 1px solid var(--line); border-radius: 16px; box-shadow: var(--shadow-2); padding: 16px; transform-origin: top right;
  transition: transform 180ms var(--ease-out), opacity 180ms var(--ease-out); }
.panel[hidden] { display: block; opacity: 0; transform: scale(.96) translateY(-4px); pointer-events: none; visibility: hidden;
  transition: transform 120ms var(--ease-out), opacity 120ms var(--ease-out), visibility 0s 120ms; }
.panel h3 { margin: 0 0 12px; font: 800 17px/1 var(--display); }
.f { display: grid; gap: 6px; margin-bottom: 14px; }
.f > label, .f > .lbl { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); }
.f input, .f select { width: 100%; font: 500 15px/1.3 var(--body); color: var(--ink); background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 9px 11px; }
.f input:focus, .f select:focus { outline: none; border-color: var(--ink); box-shadow: 0 0 0 3px color-mix(in srgb, var(--yellow) 60%, transparent); }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.seg { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; background: var(--chip); padding: 3px; border-radius: 10px; gap: 2px; }
.seg button { font: 600 13px/1 var(--body); border: 0; height: 32px; border-radius: 8px; background: transparent; color: var(--muted); cursor: pointer;
  transition: background-color 150ms ease, color 150ms ease; }
.seg button[aria-pressed="true"] { background: var(--card); color: var(--ink); box-shadow: var(--shadow-1); }
.panel-foot { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding-top: 4px; }
.link { font: 700 13px/1 var(--body); border: 0; background: none; color: var(--muted); cursor: pointer; padding: 8px 0; text-decoration: underline; text-underline-offset: 3px; }
.go { font: 700 14px/1 var(--body); border: 0; border-radius: 10px; height: 38px; padding: 0 16px; background: var(--ink); color: var(--paper); cursor: pointer; transition: transform 160ms var(--ease-out); }
.go:active { transform: scale(.97); }
@media (max-width: 760px) { .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 560px) {
  body { font-size: 16px; } .bar { padding: 9px 14px; } main { padding: 14px 14px 100px; }
  .stat b { font-size: 21px; } .grid { grid-template-columns: 1fr; }
  .f input, .f select { font-size: 16px; }
}
</style>
</head>
<body>
""" + _header("deals") + _BOT_SCRIPT + r"""
<main>
  <button class="captcha-banner" id="captcha-banner" type="button" hidden>
    <img src="" alt="" id="captcha-logo"><span><b>LeBonCoin attend un CAPTCHA</b>Les recherches LeBonCoin sont en pause. Touche ici pour le faire.</span>""" + _icon("chev") + r"""
  </button>
  <section class="stats" aria-label="Résumé">
    <div class="stat hot"><b id="s-best">-</b><span>meilleur bénéfice négocié</span></div>
    <div class="stat"><b id="s-unseen">0</b><span>pas encore vues</span></div>
    <div class="stat"><b id="s-deals">0</b><span>affaires en 24 h</span></div>
    <div class="stat"><b id="s-analyzed">0</b><span>annonces analysées en 24 h</span></div>
  </section>
  <div class="toolbar"><span class="count" id="count"></span><div class="spacer"></div><div id="tools" class="chips"></div></div>
  <div class="grid" id="grid" aria-live="polite"></div>
  <div class="empty" id="empty" hidden></div>
</main>
<div class="sheet" id="sheet" aria-hidden="true"><div class="box" role="dialog" aria-modal="true" aria-labelledby="sheet-title">
  <div class="head-wrap"><header><h3 id="sheet-title"></h3><div class="sum" id="sheet-sum"></div><p class="note" id="sheet-note"></p></header>
  <button class="x" type="button" id="sheet-x" aria-label="Fermer">""" + _icon("x") + r"""</button></div>
  <div class="list" id="sheet-list"></div></div></div>
<div class="sheet" id="sell-sheet" aria-hidden="true"><div class="box sell-box" role="dialog" aria-modal="true" aria-labelledby="sell-title">
  <div class="head-wrap"><header><h3 id="sell-title">Revendre</h3><div class="sum" id="sell-sum"></div><p class="note" id="sell-note"></p></header>
  <button class="x" type="button" id="sell-x" aria-label="Fermer">""" + _icon("x") + r"""</button></div>
  <div class="list sell-body" id="sell-body"></div></div></div>
<div class="sheet" id="captcha-sheet" aria-hidden="true"><div class="box captcha-box" role="dialog" aria-modal="true" aria-labelledby="captcha-title">
  <div class="head-wrap"><header><h3 id="captcha-title">CAPTCHA LeBonCoin</h3>
  <p class="note" id="captcha-note">Fais le CAPTCHA directement sur l'image : glisse ou touche comme dans un vrai navigateur. Tes gestes sont rejoués tels quels dans le navigateur du bot.</p></header>
  <button class="x" type="button" id="captcha-x" aria-label="Fermer">""" + _icon("x") + r"""</button></div>
  <div class="captcha-screen"><img id="captcha-img" alt="Navigateur LeBonCoin du bot" draggable="false"><span class="captcha-state" id="captcha-state"></span></div>
</div></div>
<div class="toast" id="toast" role="status" hidden><span id="toast-text"></span><button id="toast-btn" type="button">Annuler</button></div>
<script>
""" + _ICONS_JS + r"""
const VINTED = """ + '"' + VINTED_LOGO + '"' + r""";
const LBC = """ + '"' + LEBONCOIN_LOGO + '"' + r""", EBAY = """ + '"' + EBAY_LOGO + '"' + r""", FB = """ + '"' + FACEBOOK_LOGO + '"' + r""";
const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;
const DEFAULT_FILTERS = { q: "", theme: "all", platform: "all", seen: "all", priceMin: "", priceMax: "", profitMin: "", discountMin: "", sort: "new" };
const saved = (() => { try { return JSON.parse(localStorage.getItem("filters") || "{}"); } catch (e) { return {}; } })();
const pendingFav = new Set();  // star clicks not yet saved on the server
const state = { deals: [], lastId: 0, showHidden: false, showFav: false, sound: localStorage.getItem("sound") === "1", unseenTab: 0,
  f: { ...DEFAULT_FILTERS, ...saved }, panelOpen: false };
const grid = document.getElementById("grid");
const nodes = new Map();  // deal id -> { el, sig }
const eur = n => n == null ? "" : n.toLocaleString("fr-FR", { style: "currency", currency: "EUR",
  minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: n % 1 ? 2 : 0 });
const signed = n => (n >= 0 ? "+" : "−") + eur(Math.abs(n));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const safeUrl = u => /^https:\/\//.test(u || "") ? u : "";
const norm = s => String(s ?? "").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();
const num = v => v === "" || v == null ? null : Number(String(v).replace(",", "."));

function ago(ts) {
  const s = Math.max(0, Date.now() / 1000 - ts);
  if (s < 60) return "à l'instant";
  if (s < 3600) return `${Math.floor(s / 60)} min`;
  if (s < 86400) return `${Math.floor(s / 3600)} h`;
  return `${Math.floor(s / 86400)} j`;
}

function linkBtn(url, inner, cls = "", attrs = "") {
  const u = safeUrl(url);
  return u ? `<a class="btn ${cls}" href="${esc(u)}" target="_blank" rel="noopener noreferrer" ${attrs}>${inner}</a>`
           : `<a class="btn ${cls}" aria-disabled="true">${inner}</a>`;
}

// New listings of the same set, newest first, on each platform.
// Number only: sellers write the name in French, English or not at all, so the name hides listings.
const setQuery = set => `lego ${set.id}`;
const vintedSearch = set => `https://www.vinted.fr/catalog?search_text=${encodeURIComponent(setQuery(set))}&status_ids[]=1&status_ids[]=6&order=newest_first`;
const lbcSearch = set => `https://www.leboncoin.fr/recherche?category=41&text=${encodeURIComponent(setQuery(set))}&shippable=1&item_condition=1&sort=time&order=desc`;

function cardHtml(d) {
  const l = d.listing || {}, n = d.negotiation, p = d.profit, set = d.set || {};
  const imgs = (l.images && l.images.length ? l.images : [l.image]).filter(u => safeUrl(u));
  const photo = imgs.length
    ? `<div class="track">${imgs.map((u, i) => `<img class="shot" src="${esc(u)}" alt="" loading="${i ? "lazy" : "eager"}" decoding="async" referrerpolicy="no-referrer" onload="this.classList.add('ok')">`).join("")}</div>`
      + (imgs.length > 1 ? `<button class="nav prev" type="button" data-act="prev" aria-label="Photo précédente" disabled>${ic("chev")}</button><button class="nav next" type="button" data-act="next" aria-label="Photo suivante">${ic("chev")}</button>
        <div class="dots" aria-hidden="true">${imgs.map((_, i) => `<span${i ? "" : ' class="on"'}></span>`).join("")}</div>` : "")
    : `<div class="none">${ic("box")}</div>`;
  const src = l.platform === "leboncoin" ? `<img class="src" src="${LBC}" alt="LeBonCoin" title="LeBonCoin">`
    : `<img class="src" src="${VINTED}" alt="Vinted" title="Vinted">`;
  // Condition and seller rating are still used by the filters, just not shown.
  const meta = [`<span>${ic("clock")}<span class="ago">${ago(d.ts)}</span></span>`];
  if (l.favourites) meta.push(`<span>${ic("heart")}${l.favourites}</span>`);
  if (d.discount_pct >= 45 && (l.seller_reviews ?? 99) < 10)
    meta.push(`<span class="warn" title="Grosse remise et vendeur avec peu d'avis : vérifie avant de payer">${ic("alert")}À vérifier</span>`);
  const nego = d.free ? `${ic("gift")}<span><b>Gratuit ou don</b> : écris vite au vendeur</span>`
    : n ? `${ic("tag")}<span>Vise <b>${eur(n.target)}</b> (−${n.pct} %) · ouvre à <b>${eur(n.opening)}</b></span>`
                 : `${ic("tag")}<span>Pas d'estimation de négo</span>`;
  const sh = d.shop;
  const when = sh && sh.checked_at ? new Date(sh.checked_at * 1000).toLocaleString("fr-FR", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "";
  const shop = sh && (sh.best_total || sh.lego_price)
    ? `<div class="shop" title="Avenue de la Brique, vu le ${esc(when)}${sh.best_shop ? ` · le moins cher : ${esc(sh.best_shop)}` : ""}">${ic("store")}<span>${sh.best_total ? `Neuf dès <b>${eur(sh.best_total)}</b> livré` : "Plus en boutique"}${sh.lego_price ? `<span class="sep"> · </span>LEGO <b>${eur(sh.lego_price)}</b>` : ""}</span></div>`
    : `<div class="shop na">${ic("store")}<span>Prix boutique pas vérifié</span></div>`;
  const profit = p
    ? `<div class="profit${d.market_live ? " clickable" : ""}" ${d.market_live ? 'data-act="market" role="button" tabindex="0"' : ""} title="Sans négo – avec négo, si tu revends ~${eur(Math.round(p.resale))}${d.market_live ? ` : médiane ${eur(d.market_median)} des autres annonces neuves de ce set sur Vinted, sans celle-ci` : ""}"><small>Bénéfice${p.resale ? ` · revente ~${eur(Math.round(p.resale))}` : ""}</small><b>${d.free || p.profit_listed === p.profit_target ? signed(p.profit_target) : `${signed(p.profit_listed)}<span class="to">–</span>${signed(p.profit_target)}`}</b>${d.market_live && d.market_samples ? `<span class="see">${d.market_samples} annonces ${ic("chev")}</span>` : ""}</div>`
    : `<div class="profit na"><small>Bénéfice</small><b>-</b></div>`;
  return `
    <div class="photo">${photo}
      ${d.sealed ? `<span class="sealed">Scellé</span>` : ""}
      ${d.free ? `<span class="off free">Gratuit</span>` : d.discount_pct != null ? `<span class="off">−${Math.round(d.discount_pct)} %</span>` : ""}
      ${src}
      <button class="fav" type="button" data-act="toggle-fav">${ic("star")}</button>
      <div class="ctl"><span class="seen-tag">${ic("eye")}Déjà vu</span><button class="hide" type="button" data-act="toggle-hide"></button></div>
    </div>
    <div class="body">
      <div class="set"><span class="set-name">${set.theme && set.theme !== "Star Wars" ? `<span class="theme">${esc(set.theme)}</span>` : ""}<b>${esc(set.id || "")}</b>${set.id ? " · " : ""}${esc(set.name || "Set")}</span>${set.id ? `<div class="finds">
        <a class="find vt" href="${esc(vintedSearch(set))}" target="_blank" rel="noopener noreferrer" title="Chercher ce set neuf sur Vinted" aria-label="Chercher ce set neuf sur Vinted">${ic("search")}</a>
        <a class="find lbc" href="${esc(lbcSearch(set))}" target="_blank" rel="noopener noreferrer" title="Chercher ce set neuf sur LeBonCoin" aria-label="Chercher ce set neuf sur LeBonCoin">${ic("search")}</a>
</div>` : ""}</div>
      <h2 class="title" title="${esc(l.title)}">${esc(l.title)}</h2>
      <div class="prices"><span class="price">${eur(l.price)}</span>
        ${d.reference_price ? `<span class="ref">${eur(d.reference_price)}</span>` : ""}
        ${d.previous_price ? `<span class="drop">${ic("trend-down")}${eur(d.previous_price)}</span>` : ""}</div>
      ${shop}
      <div class="nego${n ? "" : " na"}">${nego}</div>
      ${profit}
      <div class="actions">
        ${linkBtn(l.url, `${ic("external")}Annonce`, "main", 'data-act="seen"')}
        ${linkBtn(set.link, `${ic("lego-head")}Set`, "adlb", 'title="Voir le set sur Avenue de la Brique"')}
        ${linkBtn(l.seller_url, `${ic("user")}Vendeur`, "seller", 'title="Clic droit : bloquer ce vendeur"')}
      </div>
      <div class="meta">${meta.join("")}<button class="note-btn${d.note ? " has" : ""}" type="button" data-act="note" title="${d.note ? esc(d.note) : "Ajouter une note"}">${ic("note")}<span>${d.note ? esc(d.note) : "Note"}</span></button><button class="resell" type="button" data-act="sell">${ic("tag")}Revendre</button></div>
    </div>`;
}

// What decides whether a card must be rebuilt. Seen, hidden and the age are patched in place,
// so their transitions can play.
const sigOf = d => JSON.stringify([d.listing, d.negotiation, d.profit, d.set, d.discount_pct, d.reference_price, d.previous_price, d.free, d.sealed, d.market_samples, d.shop, d.note]);

function patch(el, d) {
  el.classList.toggle("is-seen", !!d.seen);
  el.classList.toggle("is-fav", !!d.fav);
  const fav = el.querySelector(".fav");
  const favLabel = d.fav ? "Retirer des favoris" : "Mettre en favori";
  if (fav.getAttribute("aria-label") !== favLabel) { fav.setAttribute("aria-label", favLabel); fav.title = favLabel; }
  const hide = el.querySelector(".hide");
  const label = d.hidden ? "Réafficher cette annonce" : "Masquer cette annonce";
  if (hide.getAttribute("aria-label") !== label) {
    hide.setAttribute("aria-label", label); hide.title = label;
    hide.innerHTML = d.hidden ? ic("eye") : ic("eye-off");
  }
  el.querySelector(".ago").textContent = ago(d.ts);
}

function activeFilters() {
  const f = state.f;
  return ["q", "priceMin", "priceMax", "profitMin", "discountMin"].filter(k => String(f[k]).trim() !== "").length
    + (f.platform !== "all") + (f.seen !== "all") + (f.theme !== "all");
}

function visible() {
  const f = state.f, q = norm(f.q.trim());
  const pMin = num(f.priceMin), pMax = num(f.priceMax), gain = num(f.profitMin), off = num(f.discountMin);
  let list = state.deals.filter(d => {
    const l = d.listing || {};
    if (state.showFav) { if (!d.fav) return false; }
    else if (state.showHidden ? !d.hidden : d.hidden) return false;
    if (f.platform !== "all" && l.platform !== f.platform) return false;
    if (f.theme !== "all" && (d.set?.theme || "Star Wars") !== f.theme) return false;
    if (f.seen === "unseen" && d.seen) return false;
    if (f.seen === "seen" && !d.seen) return false;
    if (pMin != null && !(l.price >= pMin)) return false;
    if (pMax != null && !(l.price <= pMax)) return false;
    if (gain != null && !((d.profit?.profit_target ?? -Infinity) >= gain)) return false;
    if (off != null && !((d.discount_pct ?? -Infinity) >= off)) return false;
    if (q && !norm(`${l.title} ${d.set?.id ?? ""} ${d.set?.name ?? ""} ${d.note ?? ""}`).includes(q)) return false;
    return true;
  });
  const by = {
    profit: (a, b) => (b.profit?.profit_target ?? -1e9) - (a.profit?.profit_target ?? -1e9),
    discount: (a, b) => (b.discount_pct ?? -1e9) - (a.discount_pct ?? -1e9),
    "price-asc": (a, b) => (a.listing?.price ?? 1e9) - (b.listing?.price ?? 1e9),
    "price-desc": (a, b) => (b.listing?.price ?? -1e9) - (a.listing?.price ?? -1e9),
  }[f.sort];
  return by ? [...list].sort(by) : list;
}

function render({ stagger = false, fresh = new Set() } = {}) {
  const list = visible();
  const before = new Map();
  if (!REDUCED) for (const [id, n] of nodes) before.set(id, n.el.getBoundingClientRect());
  const keep = new Set(list.map(d => d.id));
  const gridBox = grid.getBoundingClientRect();
  for (const [id, n] of nodes) {
    if (keep.has(id)) continue;
    // Leaving cards stay where they were, out of the flow, while they fade out.
    const r = before.get(id) || n.el.getBoundingClientRect();
    Object.assign(n.el.style, { left: `${r.left - gridBox.left}px`, top: `${r.top - gridBox.top}px`, width: `${r.width}px`, height: `${r.height}px` });
    n.el.classList.add("leaving");
    n.el.addEventListener("animationend", () => n.el.remove(), { once: true });
    if (REDUCED) n.el.remove();
    nodes.delete(id);
  }
  let prev = null, born = 0;
  list.forEach(d => {
    const sig = sigOf(d);
    let n = nodes.get(d.id);
    if (!n || n.sig !== sig) {
      const el = document.createElement("article");
      el.className = "card"; el.dataset.id = d.id; el.innerHTML = cardHtml(d);
      if (!n) {
        el.classList.add("enter");
        el.style.setProperty("--i", stagger ? Math.min(born++, 12) : 0);
        el.addEventListener("animationend", () => el.classList.remove("enter"), { once: true });
      }
      if (n) n.el.replaceWith(el);
      n = { el, sig }; nodes.set(d.id, n);
    }
    patch(n.el, d);
    if (fresh.has(d.id)) { n.el.classList.add("fresh"); setTimeout(() => n.el.classList.remove("fresh"), 6000); }
    const target = prev ? prev.nextElementSibling : grid.firstElementChild;
    if (n.el !== target) grid.insertBefore(n.el, target);
    prev = n.el;
  });
  // FLIP: cards that moved because another one left or arrived glide to their new place.
  for (const [id, n] of nodes) {
    const a = before.get(id);
    if (!a) continue;
    const b = n.el.getBoundingClientRect();
    const dx = a.left - b.left, dy = a.top - b.top;
    if (Math.abs(dx) > 1 || Math.abs(dy) > 1)
      n.el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: "none" }], { duration: 320, easing: "cubic-bezier(0.77, 0, 0.175, 1)" });
  }
  document.getElementById("count").innerHTML = state.showFav
    ? `<b>${list.length}</b> favori${list.length > 1 ? "s" : ""}`
    : state.showHidden
    ? `<b>${list.length}</b> masquée${list.length > 1 ? "s" : ""}`
    : `<b>${list.length}</b> affaire${list.length > 1 ? "s" : ""}`;
  const empty = document.getElementById("empty");
  empty.hidden = list.length > 0;
  if (!list.length) {
    const filtered = activeFilters() > 0;
    empty.innerHTML = state.showFav ? "<b>Aucun favori</b>Touche l'étoile d'une carte pour la garder ici."
      : state.showHidden ? "<b>Aucune annonce masquée</b>Les annonces que tu masques arrivent ici."
      : filtered ? `<b>Aucune affaire avec ces filtres</b>Élargis les filtres pour en voir plus.<br><button class="go" type="button" id="clear">Effacer les filtres</button>`
      : "<b>Aucune affaire pour l'instant</b>Les nouvelles affaires s'affichent ici toutes seules.";
    document.getElementById("clear")?.addEventListener("click", clearFilters);
  }
  const shown = state.deals.filter(d => !d.hidden);
  const best = Math.max(...shown.map(d => d.profit?.profit_target ?? -Infinity));
  document.getElementById("s-best").textContent = isFinite(best) ? signed(best) : "-";
  document.getElementById("s-unseen").textContent = shown.filter(d => !d.seen).length;
  renderTools();
}

let toastTimer = null;
function toast(text, undo) {
  const t = document.getElementById("toast"), b = document.getElementById("toast-btn");
  document.getElementById("toast-text").textContent = text;
  b.hidden = !undo; b.onclick = () => { hideToast(); undo(); };
  t.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(hideToast, 5000);
}
function hideToast() { document.getElementById("toast").hidden = true; }

async function send(id, what) {
  try {
    const r = await fetch(`/api/deals/${id}/${what}`, { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: "{}" });
    if (!r.ok) throw new Error(r.status);
  } catch (e) { setLive(false); toast("Le bot ne répond pas, réessaie dans un instant."); }
}

async function post(path, body) {
  const r = await fetch(path, { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) throw new Error(r.status);
  return r.json();
}

let ctx = null;
function closeCtx() { ctx?.remove(); ctx = null; }
["scroll", "resize", "blur"].forEach(ev => addEventListener(ev, closeCtx));
document.addEventListener("keydown", e => { if (e.key === "Escape") closeCtx(); });
document.addEventListener("pointerdown", e => { if (ctx && !ctx.contains(e.target)) closeCtx(); });

grid.addEventListener("contextmenu", e => {
  const btn = e.target.closest(".btn.seller");
  if (!btn) return;
  const d = state.deals.find(x => x.id === Number(btn.closest(".card").dataset.id));
  const url = d?.listing?.seller_url;
  if (!url) return;
  e.preventDefault(); closeCtx();
  const name = d.listing.seller_name || "ce vendeur";
  const count = state.deals.filter(x => x.listing?.seller_url === url).length;
  ctx = document.createElement("div");
  ctx.className = "ctx"; ctx.setAttribute("role", "menu");
  ctx.innerHTML = `<button type="button" role="menuitem">${ic("ban")}<span>Bloquer ${esc(name)}<small>Ses annonces ne s'afficheront plus${count > 1 ? ` (${count} ici)` : ""}</small></span></button>`;
  document.body.append(ctx);
  const w = ctx.offsetWidth, h = ctx.offsetHeight;
  ctx.style.left = Math.min(e.clientX, innerWidth - w - 8) + "px";
  ctx.style.top = Math.min(e.clientY, innerHeight - h - 8) + "px";
  const item = ctx.querySelector("button");
  item.focus();
  item.onclick = () => { closeCtx(); blockSeller(d, url, name); };
});

async function blockSeller(d, url, name) {
  const theirs = state.deals.filter(x => x.listing?.seller_url === url && !x.hidden);
  try {
    await post("/api/sellers/block", { url, name: d.listing.seller_name || "", platform: d.listing.platform || "" });
  } catch (e) { setLive(false); toast("Le bot ne répond pas, réessaie dans un instant."); return; }
  theirs.forEach(x => { x.hidden = true; });
  render();
  toast(`${d.listing.seller_name ? `${d.listing.seller_name} bloqué` : "Vendeur bloqué"}${theirs.length > 1 ? ` · ${theirs.length} annonces masquées` : ""}`, async () => {
    try { await post("/api/sellers/unblock", { url }); } catch (e) { toast("Le bot ne répond pas, réessaie dans un instant."); return; }
    theirs.forEach(x => { x.hidden = false; send(x.id, "unhide"); });
    render();
  });
}

const pendingNote = new Map();  // notes typed but not yet saved on the server
let notePop = null;
function closeNote() { notePop?.remove(); notePop = null; }
document.addEventListener("pointerdown", e => { if (notePop && !notePop.contains(e.target) && !e.target.closest(".note-btn")) closeNote(); });
addEventListener("resize", closeNote);

function openNote(d, btn) {
  closeNote(); closeCtx();
  notePop = document.createElement("div");
  notePop.className = "notepop"; notePop.setAttribute("role", "dialog"); notePop.setAttribute("aria-label", "Note sur l'annonce");
  notePop.innerHTML = `<b>Ta note</b><textarea maxlength="1000" placeholder="Ex : vendeur contacté, propose 70 €"></textarea>
    <div class="row2">${d.note ? `<button type="button" class="del">Supprimer</button>` : ""}<button type="button" class="save">Enregistrer</button></div>
    <small>Ctrl + Entrée pour enregistrer</small>`;
  document.body.append(notePop);
  const ta = notePop.querySelector("textarea");
  ta.value = d.note || "";
  const r = btn.getBoundingClientRect(), w = notePop.offsetWidth, h = notePop.offsetHeight;
  notePop.style.left = Math.max(8, Math.min(r.right - w, innerWidth - w - 8)) + "px";
  notePop.style.top = (r.top - h - 8 > 8 ? r.top - h - 8 : Math.min(r.bottom + 8, innerHeight - h - 8)) + "px";
  ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length);
  const save = async text => {
    closeNote();
    const before = d.note || "";
    d.note = text.trim(); pendingNote.set(d.id, d.note); render();
    try { await post(`/api/deals/${d.id}/note`, { note: d.note }); toast(d.note ? "Note enregistrée" : "Note supprimée"); }
    catch (e) { d.note = before; render(); setLive(false); toast("Le bot ne répond pas, la note n'est pas enregistrée."); }
    finally { pendingNote.delete(d.id); }
    btn.isConnected && btn.focus();
  };
  notePop.querySelector(".save").onclick = () => save(ta.value);
  notePop.querySelector(".del")?.addEventListener("click", () => save(""));
  ta.addEventListener("keydown", e => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); save(ta.value); }
    if (e.key === "Escape") { e.stopPropagation(); closeNote(); btn.focus(); }
  });
}

// ---- Photos: swipe or arrows through all of them, a large full view on hover -------------
const slideOf = t => Math.round(t.scrollLeft / Math.max(1, t.clientWidth));
function syncPhoto(ph) {
  const t = ph.querySelector(".track");
  if (!t) return;
  const i = slideOf(t), n = t.children.length;
  ph.querySelectorAll(".dots span").forEach((s, k) => s.classList.toggle("on", k === i));
  const prev = ph.querySelector(".nav.prev"), next = ph.querySelector(".nav.next");
  if (prev) prev.disabled = i === 0;
  if (next) next.disabled = i >= n - 1;
  if (pvPhoto === ph) showPreview(ph);
}
grid.addEventListener("scroll", e => { if (e.target.classList?.contains("track")) syncPhoto(e.target.closest(".photo")); }, true);

const pv = document.createElement("div");
pv.className = "preview"; pv.innerHTML = `<img alt=""><span class="count"></span>`;
document.body.append(pv);
let pvPhoto = null, pvTimer = null;
function showPreview(ph) {
  const t = ph.querySelector(".track");
  const img = t?.children[slideOf(t)];
  if (!img) return;
  const r = ph.getBoundingClientRect(), gap = 12;
  const size = Math.min(460, innerHeight - 24, Math.max(r.left, innerWidth - r.right) - gap - 8);
  if (size < 240) return;  // no room beside the card (small screen): the card photo is enough
  const left = innerWidth - r.right - gap >= size ? r.right + gap : r.left - gap - size;
  const top = Math.max(12, Math.min(r.top + r.height / 2 - size / 2, innerHeight - size - 12));
  Object.assign(pv.style, { width: size + "px", height: size + "px", left: left + "px", top: top + "px" });
  const big = pv.querySelector("img");
  if (big.getAttribute("src") !== img.src) big.src = img.src;
  const n = t.children.length;
  pv.querySelector(".count").textContent = n > 1 ? `${slideOf(t) + 1} / ${n}` : "";
  pv.querySelector(".count").hidden = n < 2;
  pv.classList.add("on");
}
function hidePreview() { clearTimeout(pvTimer); pvPhoto = null; pv.classList.remove("on"); }
grid.addEventListener("pointerover", e => {
  if (e.pointerType !== "mouse") return;
  const ph = e.target.closest(".photo");
  if (!ph || !ph.querySelector(".track") || ph === pvPhoto) return;
  clearTimeout(pvTimer);
  pvPhoto = ph;
  pvTimer = setTimeout(() => { if (pvPhoto === ph) showPreview(ph); }, 180);
});
grid.addEventListener("pointerout", e => {
  const ph = e.target.closest(".photo");
  if (ph && !ph.contains(e.relatedTarget)) hidePreview();
});
addEventListener("scroll", hidePreview, { passive: true });

function setHidden(d, hidden) { d.hidden = hidden; render(); send(d.id, hidden ? "hide" : "unhide"); }

grid.addEventListener("click", e => {
  const el = e.target.closest("[data-act]");
  if (!el) return;
  const d = state.deals.find(x => x.id === Number(el.closest(".card").dataset.id));
  if (!d) return;
  if (el.dataset.act === "prev" || el.dataset.act === "next") {
    const t = el.closest(".photo").querySelector(".track");
    t.scrollBy({ left: (el.dataset.act === "next" ? 1 : -1) * t.clientWidth, behavior: "smooth" });
    return;
  }
  if (el.dataset.act === "market") { openMarket(d, el); return; }
  if (el.dataset.act === "sell") { openSell(d, el); return; }
  if (el.dataset.act === "note") { openNote(d, el); return; }
  if (el.dataset.act === "toggle-fav") {
    e.preventDefault();
    d.fav = !d.fav; render(); pendingFav.add(d.id);
    send(d.id, d.fav ? "fav" : "unfav").finally(() => pendingFav.delete(d.id));
    toast(d.fav ? "Ajouté aux favoris" : "Retiré des favoris");
    return;
  }
  if (el.dataset.act === "seen") {
    if (!d.seen) { d.seen = true; setTimeout(() => { render(); send(d.id, "seen"); }, 0); }
    return;  // the link opens normally
  }
  e.preventDefault();
  const hidden = !d.hidden;
  setHidden(d, hidden);
  toast(hidden ? "Annonce masquée" : "Annonce réaffichée", () => setHidden(d, !hidden));
});
const sheet = document.getElementById("sheet");
let sheetReturn = null;
function closeSheet() {
  sheet.classList.remove("open"); sheet.setAttribute("aria-hidden", "true");
  sheetReturn?.focus?.();
}
async function openMarket(d, from) {
  sheetReturn = from;
  const set = d.set || {};
  document.getElementById("sheet-title").textContent = `${set.id || ""} · ${set.name || "Set"}`;
  document.getElementById("sheet-sum").innerHTML = "";
  document.getElementById("sheet-note").textContent = "Chargement...";
  document.getElementById("sheet-list").innerHTML = "";
  sheet.classList.add("open"); sheet.setAttribute("aria-hidden", "false");
  document.getElementById("sheet-x").focus();
  try {
    const r = await fetch(`/api/deals/${d.id}/market`, { cache: "no-store" });
    if (!r.ok) throw new Error(r.status);
    const m = await r.json();
    const used = m.items.filter(i => i.used), out = m.items.filter(i => !i.used);
    document.getElementById("sheet-sum").innerHTML = `
      <div class="kpi main"><b>${eur(m.median)}</b>médiane</div>
      <div class="kpi"><b>${eur(m.p25)}</b>1 sur 4 sous ce prix</div>
      <div class="kpi"><b>${m.count}</b>annonces neuves utilisées</div>
      <div class="kpi"><b>${eur(d.listing.price)}</b>cette annonce (exclue)</div>`;
    document.getElementById("sheet-note").textContent =
      `Recherches Vinted, neuf avec ou sans étiquette, plus récentes d'abord : ${(m.queries || []).map(q => `« ${q} »`).join(" et ")}.`
      + (out.length ? ` ${out.length} prix aberrant${out.length > 1 ? "s" : ""} écarté${out.length > 1 ? "s" : ""} (barré${out.length > 1 ? "s" : ""}).` : "");
    const conds = { new_with_tags: "Neuf avec étiquette", new_without_tags: "Neuf sans étiquette", new: "Neuf" };
    const medianId = used.length ? used[Math.floor((used.length - 1) / 2)].id : null;
    document.getElementById("sheet-list").innerHTML = [...used, ...out].map(i => `
      <div class="cmp${i.used ? "" : " out"}${i.id === medianId ? " med" : ""}">
        ${safeUrl(i.image) ? `<img src="${esc(i.image)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : `<span class="noimg"></span>`}
        <span><a class="t" href="${esc(safeUrl(i.url) || "#")}" target="_blank" rel="noopener noreferrer">${esc(i.title || "Annonce")}</a><span class="s">${esc(conds[i.condition] || "")}${i.used ? "" : " · écarté"}</span></span>
        <span class="end"><span class="pr">${eur(i.price)}</span><a class="go-link" href="${esc(safeUrl(i.url) || "#")}" target="_blank" rel="noopener noreferrer">Voir ${ic("external")}</a></span></div>`).join("");
  } catch (e) {
    document.getElementById("sheet-note").textContent = "Pas de détail pour cette affaire (trouvée avant la recherche du marché).";
  }
}

// ---- Put a bought set back on sale -----------------------------------------------------
const sellSheet = document.getElementById("sell-sheet");
let sellReturn = null;
const frNum = n => Number(n).toLocaleString("fr-FR", { minimumFractionDigits: Number.isInteger(n) ? 0 : 2, maximumFractionDigits: 2 });
const FANS = { "Star Wars": "Star Wars", "Harry Potter": "Harry Potter", "Ninjago": "Ninjago", "Technic": "LEGO Technic" };

function sellText(s, retired) {
  const en = s.name_en && s.name_fr && s.name_en.toLowerCase() !== s.name_fr.toLowerCase() ? ` (${s.name_en})` : "";
  const name = `« ${s.name_fr || s.name_en || "Set"} »${en}`;
  const lines = ["Bonjour,", "",
    "✅ BOÎTE NEUVE EN PARFAIT ÉTAT, SCELLÉS D'ORIGINE INTACTS ✅", "",
    `Je vends ce LEGO ${s.theme ? s.theme + " " : ""}${s.set_id} ${name}`,
    "Neuf, boîte scellée, jamais ouverte. Non fumeur.", ""];
  if (retired) lines.push("Set retiré de chez LEGO");
  if (s.best_total) lines.push(`Prix neuf le plus bas disponible aujourd'hui en magasin : ${frNum(s.best_total)}€ livraison comprise.`);
  if (retired || s.best_total) lines.push("");
  if (s.pieces) lines.push(`- ${s.pieces} pièces`);
  if (s.released) lines.push(`- Sorti en ${s.released}`);
  if (s.minifigs) lines.push(`- ${s.minifigs} minifigurine${s.minifigs > 1 ? "s" : ""}`);
  if (s.pieces || s.released || s.minifigs) lines.push("");
  lines.push(`Parfait pour les fans de ${FANS[s.theme] || "LEGO"}, les collectionneurs ou comme cadeau à offrir.`,
    "Envoi soigné et bien protégé, ou remise en main propre possible.",
    "Photos officielles du set : photos réelles de la boîte sur simple demande.", "",
    // Search engine of the site matches words of the text too: every name a buyer may type.
    `Réf. LEGO ${s.set_id}${s.name_fr ? " · " + s.name_fr : ""}${s.name_en ? " · " + s.name_en : ""}${s.theme ? " · LEGO " + s.theme : ""}`);
  return lines.join("\n");
}

// The number and the French name come first: they are what buyers type, and the start of a
// title is what the results list shows. The English name follows while it fits.
function sellTitle(s) {
  const base = `LEGO ${s.set_id} ${s.name_fr || s.name_en || ""} Neuf Scellé`.replace(/\s+/g, " ").trim();
  const more = [s.theme, s.name_fr && s.name_en && s.name_en.toLowerCase() !== s.name_fr.toLowerCase() ? s.name_en : ""].filter(Boolean).join(" ");
  return more && base.length + more.length + 3 <= 100 ? `${base} - ${more}` : base.slice(0, 100);
}

async function copyText(text, btn) {
  try { await navigator.clipboard.writeText(text); }
  catch (e) {  // the site is plain http on the tailnet: no Clipboard API, use the old way
    const t = document.createElement("textarea");
    t.value = text; t.style.position = "fixed"; t.style.opacity = "0";
    document.body.append(t); t.select(); document.execCommand("copy"); t.remove();
  }
  btn.classList.add("done"); btn.lastChild.textContent = "Copié";
  setTimeout(() => { btn.classList.remove("done"); btn.lastChild.textContent = "Copier"; }, 1600);
}

async function downloadPhoto(url, name) {
  const r = await fetch(`/api/photo?u=${encodeURIComponent(url)}`);
  if (!r.ok) throw new Error(r.status);
  const a = document.createElement("a");
  a.href = URL.createObjectURL(await r.blob()); a.download = name;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

function closeSell() { sellSheet.classList.remove("open"); sellSheet.setAttribute("aria-hidden", "true"); sellReturn?.focus?.(); }
sellSheet.addEventListener("click", e => { if (e.target === sellSheet) closeSell(); });
document.getElementById("sell-x").onclick = closeSell;
document.addEventListener("keydown", e => { if (e.key === "Escape" && sellSheet.classList.contains("open")) closeSell(); });

async function openSell(d, from) {
  sellReturn = from;
  const set = d.set || {};
  document.getElementById("sell-title").textContent = `Revendre · ${set.id || ""} ${set.name || ""}`;
  document.getElementById("sell-sum").innerHTML = "";
  document.getElementById("sell-note").textContent = "Lecture du prix boutique du jour...";
  const body = document.getElementById("sell-body");
  body.innerHTML = "";
  sellSheet.classList.add("open"); sellSheet.setAttribute("aria-hidden", "false");
  document.getElementById("sell-x").focus();
  let s;
  try {
    const r = await fetch(`/api/deals/${d.id}/sell`, { cache: "no-store" });
    if (!r.ok) throw new Error(r.status);
    s = await r.json();
  } catch (e) { document.getElementById("sell-note").textContent = "Le bot ne répond pas, réessaie dans un instant."; return; }
  const kpi = (v, t, main) => v ? `<div class="kpi${main ? " main" : ""}"><b>${eur(v)}</b>${t}</div>` : "";
  document.getElementById("sell-sum").innerHTML = kpi(s.ask, "prix conseillé", true) + kpi(s.floor, "ne descends pas sous")
    + kpi(s.best_total, "boutique, livré") + kpi(s.lego_price, "prix LEGO");
  document.getElementById("sell-note").textContent = s.market_median
    ? `Médiane de ${s.market_samples || "plusieurs"} annonces neuves Vinted : ${eur(s.market_median)}. Le prix conseillé laisse de la place pour négocier jusqu'à elle.`
    : "Pas de médiane Vinted pour ce set : prix conseillé tiré de la revente estimée.";
  const likelyRetired = s.best_total && s.lego_price && s.best_total >= 1.4 * s.lego_price;
  const photos = [["front", "Devant de la boîte"], ["built", "Set construit"], ["back", "Dos de la boîte"]];
  const fileOf = (k, i) => `${s.set_id}-${i + 1}-${({ front: "devant", built: "construit", back: "dos" })[k]}.jpg`;
  const title = sellTitle(s);
  body.innerHTML = `
    <div class="fld"><div class="lab">Photos, dans cet ordre<button class="copy" type="button" id="dl-all">${ic("download")}<span>Tout télécharger</span></button></div>
      <div class="photos">${photos.map(([k, label], i) => `<div class="ph"><div class="frame">${s.photos[k] ? `<img src="/api/photo?u=${encodeURIComponent(s.photos[k])}" alt="${label}" loading="lazy">` : ic("box")}</div>
        <div class="cap"><small>${i + 1}</small>${label}</div></div>`).join("")}</div>
      <p class="tip">La description dit que ce sont les photos officielles : garde ta boîte sous la main pour envoyer des photos réelles si on te les demande.</p></div>
    <div class="fld"><div class="lab"><label for="sell-t">Titre</label><button class="copy" type="button" data-copy="sell-t">${ic("copy")}<span>Copier</span></button></div>
      <input type="text" id="sell-t" maxlength="100" value="${esc(title)}"><small class="count" id="sell-tc"></small></div>
    <div class="fld"><div class="lab"><label for="sell-p">Prix</label><button class="copy" type="button" data-copy="sell-p">${ic("copy")}<span>Copier</span></button></div>
      <input type="text" id="sell-p" inputmode="numeric" value="${s.ask || ""}"></div>
    <label class="retired"><input type="checkbox" id="sell-r" ${likelyRetired ? "checked" : ""}><span>Set retiré de chez LEGO<small>${likelyRetired ? "Coché car la boutique la moins chère est bien au-dessus du prix LEGO. Vérifie avant de publier." : "À cocher seulement si tu l'as vérifié."}</small></span></label>
    <div class="fld"><div class="lab"><label for="sell-d">Description</label><button class="copy" type="button" data-copy="sell-d">${ic("copy")}<span>Copier</span></button></div>
      <textarea id="sell-d"></textarea></div>
    <div class="fld"><div class="lab">Pour remonter dans les recherches</div>
      <ul class="seo">
        <li><b>Catégorie</b> Jeux &amp; Jouets, état <b>Neuf</b> : les acheteurs filtrent dessus.</li>
        <li><b>Active la livraison</b> : beaucoup filtrent « livrable uniquement », sans elle tu n'apparais pas.</li>
        <li>Publie <b>entre 18 h et 21 h</b>, ou le dimanche : la liste est triée par date, tu restes en haut quand le monde regarde.</li>
        <li>Garde le numéro <b>${esc(s.set_id)}</b> et le nom dans le titre : c'est ce qu'on tape.</li>
        <li>Réponds vite aux messages : les vendeurs réactifs sont mieux vus par les acheteurs.</li>
      </ul></div>
    <a class="go-lbc" href="https://www.leboncoin.fr/deposer-une-annonce" target="_blank" rel="noopener noreferrer">${ic("external")}Déposer l'annonce sur LeBonCoin</a>`;
  const desc = document.getElementById("sell-d"), retired = document.getElementById("sell-r");
  const tIn = document.getElementById("sell-t"), tCount = document.getElementById("sell-tc");
  const countTitle = () => { const n = tIn.value.length; tCount.textContent = `${n} / 100 caractères${n > 50 ? " · les 50 premiers comptent le plus" : ""}`; };
  tIn.addEventListener("input", countTitle); countTitle();
  let edited = false;
  desc.value = sellText(s, retired.checked);
  desc.addEventListener("input", () => { edited = true; });
  retired.addEventListener("change", () => { if (!edited) desc.value = sellText(s, retired.checked); });
  body.querySelectorAll("[data-copy]").forEach(b => b.addEventListener("click", () => copyText(document.getElementById(b.dataset.copy).value, b)));
  document.getElementById("dl-all").onclick = async e => {
    const b = e.currentTarget;
    b.disabled = true; b.lastChild.textContent = "Téléchargement...";
    try {
      for (const [i, [k]] of photos.entries()) if (s.photos[k]) { await downloadPhoto(s.photos[k], fileOf(k, i)); await new Promise(r => setTimeout(r, 350)); }
      b.classList.add("done"); b.lastChild.textContent = "Téléchargées";
    } catch (err) { b.lastChild.textContent = "Échec, réessaie"; }
    b.disabled = false;
  };
}
sheet.addEventListener("click", e => { if (e.target === sheet) closeSheet(); });
document.getElementById("sheet-x").onclick = closeSheet;
document.addEventListener("keydown", e => { if (e.key === "Escape" && sheet.classList.contains("open")) closeSheet(); });
grid.addEventListener("keydown", e => {
  const el = e.target.closest('[data-act="market"]');
  if (el && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); el.click(); }
});

// ---- LeBonCoin CAPTCHA, solved by the person from here ---------------------------------
const cBanner = document.getElementById("captcha-banner"), cSheet = document.getElementById("captcha-sheet");
const cImg = document.getElementById("captcha-img"), cState = document.getElementById("captcha-state");
document.getElementById("captcha-logo").src = LBC;
let cTimer = null, cEvents = [], cDown = false, cBusy = false;
function cRefresh() { if (!cBusy) cImg.src = `/api/captcha/screen?t=${Date.now()}`; }
function cOpen() {
  cSheet.classList.add("open"); cSheet.setAttribute("aria-hidden", "false"); cState.textContent = "";
  cRefresh(); clearInterval(cTimer); cTimer = setInterval(cRefresh, 2000);
}
function cClose() { cSheet.classList.remove("open"); cSheet.setAttribute("aria-hidden", "true"); clearInterval(cTimer); }
cBanner.onclick = cOpen;
document.getElementById("captcha-x").onclick = cClose;
cSheet.addEventListener("click", e => { if (e.target === cSheet) cClose(); });
document.addEventListener("keydown", e => { if (e.key === "Escape" && cSheet.classList.contains("open")) cClose(); });
function cPoint(e, type) {
  const r = cImg.getBoundingClientRect();
  return { type, t: Math.round(performance.now()),
    x: Math.round((e.clientX - r.left) * cImg.naturalWidth / r.width),
    y: Math.round((e.clientY - r.top) * cImg.naturalHeight / r.height) };
}
cImg.addEventListener("pointerdown", e => {
  if (cBusy) return;
  e.preventDefault(); cImg.setPointerCapture(e.pointerId);
  cDown = true; cEvents = [cPoint(e, "down")]; clearInterval(cTimer);
});
cImg.addEventListener("pointermove", e => { if (cDown) cEvents.push(cPoint(e, "move")); });
cImg.addEventListener("pointerup", async e => {
  if (!cDown) return;
  cDown = false; cEvents.push(cPoint(e, "up"));
  cBusy = true; cState.textContent = "Envoi au navigateur...";
  try {
    const r = await fetch("/api/captcha/input", { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: JSON.stringify({ events: cEvents }) });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || r.status);
    cState.textContent = data.pending ? "Pas encore passé, regarde l'image" : "Réussi, LeBonCoin reprend";
    if (!data.pending) { cBanner.hidden = true; setTimeout(cClose, 1500); }
  } catch (err) { cState.textContent = "Erreur : " + (err.message || err); }
  cBusy = false; cRefresh(); clearInterval(cTimer); cTimer = setInterval(cRefresh, 2000);
});
async function pollCaptcha() {
  try {
    const c = await (await fetch("/api/captcha", { cache: "no-store" })).json();
    cBanner.hidden = !c.pending;
  } catch (e) {}
}
pollCaptcha();
setInterval(pollCaptcha, 15000);

grid.addEventListener("auxclick", e => {  // middle click on "Annonce" also counts as seen
  const el = e.target.closest('[data-act="seen"]');
  const d = el && state.deals.find(x => x.id === Number(el.closest(".card").dataset.id));
  if (d && e.button === 1 && !d.seen) { d.seen = true; render(); send(d.id, "seen"); }
});

function beep() {
  try {
    const ctx = new AudioContext(), o = ctx.createOscillator(), g = ctx.createGain();
    o.type = "triangle"; o.frequency.setValueAtTime(660, ctx.currentTime); o.frequency.setValueAtTime(990, ctx.currentTime + .09);
    g.gain.setValueAtTime(.12, ctx.currentTime); g.gain.exponentialRampToValueAtTime(.001, ctx.currentTime + .3);
    o.connect(g).connect(ctx.destination); o.start(); o.stop(ctx.currentTime + .3);
  } catch (e) {}
}

function chip(html, pressed, onclick, label) {
  const b = document.createElement("button");
  b.type = "button"; b.className = "chip"; b.innerHTML = html; b.setAttribute("aria-pressed", pressed); b.onclick = onclick;
  if (label) b.setAttribute("aria-label", label);
  return b;
}

// ---- Filters --------------------------------------------------------------------------------
const SORTS = [["new", "Plus récentes"], ["profit", "Meilleur bénéfice"], ["discount", "Plus grosse remise"], ["price-asc", "Prix croissant"], ["price-desc", "Prix décroissant"]];
const fwrap = document.createElement("div");
fwrap.className = "fwrap";
fwrap.innerHTML = `
  <button type="button" class="chip" id="fbtn" aria-expanded="false" aria-controls="panel"></button>
  <div class="panel" id="panel" hidden role="dialog" aria-label="Filtres">
    <h3>Filtrer et trier</h3>
    <div class="f"><label for="f-q">Recherche</label><input id="f-q" type="search" placeholder="Titre, numéro de set ou note" autocomplete="off"></div>
    <div class="f"><label for="f-theme">Série</label><select id="f-theme">
      <option value="all">Toutes les séries</option><option>Star Wars</option><option>Harry Potter</option>
      <option>Icons</option><option>Ideas</option><option>Botanicals</option><option>Ninjago</option><option>Technic</option></select></div>
    <div class="f"><label for="f-sort">Trier par</label><select id="f-sort">${SORTS.map(([k, l]) => `<option value="${k}">${l}</option>`).join("")}</select></div>
    <div class="f"><span class="lbl">Prix de l'annonce</span><div class="two">
      <input id="f-priceMin" type="number" inputmode="decimal" min="0" placeholder="Min €" aria-label="Prix minimum">
      <input id="f-priceMax" type="number" inputmode="decimal" min="0" placeholder="Max €" aria-label="Prix maximum"></div></div>
    <div class="two">
      <div class="f"><label for="f-profitMin">Bénéfice min</label><input id="f-profitMin" type="number" inputmode="decimal" placeholder="€"></div>
      <div class="f"><label for="f-discountMin">Remise min</label><input id="f-discountMin" type="number" inputmode="decimal" placeholder="%"></div>
    </div>
    <div class="f"><span class="lbl">Site</span><div class="seg" data-key="platform">
      <button type="button" data-v="all">Tous</button><button type="button" data-v="vinted">Vinted</button><button type="button" data-v="leboncoin">LeBonCoin</button></div></div>
    <div class="f"><span class="lbl">Annonces</span><div class="seg" data-key="seen">
      <button type="button" data-v="all">Toutes</button><button type="button" data-v="unseen">Pas vues</button><button type="button" data-v="seen">Déjà vues</button></div></div>
    <div class="panel-foot"><button type="button" class="link" id="f-reset">Effacer les filtres</button><button type="button" class="go" id="f-close">Voir <span id="f-count">0</span> affaires</button></div>
  </div>`;
const panel = fwrap.querySelector("#panel"), fbtn = fwrap.querySelector("#fbtn");

function syncPanel() {
  for (const k of ["q", "theme", "priceMin", "priceMax", "profitMin", "discountMin", "sort"]) {
    const el = panel.querySelector(`#f-${k}`);
    if (document.activeElement !== el) el.value = state.f[k];
  }
  panel.querySelectorAll(".seg").forEach(seg => seg.querySelectorAll("button").forEach(b =>
    b.setAttribute("aria-pressed", state.f[seg.dataset.key] === b.dataset.v)));
  panel.querySelector("#f-count").textContent = visible().length;
}
function setFilter(k, v) { state.f[k] = v; localStorage.setItem("filters", JSON.stringify(state.f)); render(); }
function clearFilters() { state.f = { ...DEFAULT_FILTERS }; localStorage.setItem("filters", JSON.stringify(state.f)); render(); }
function openPanel(open) {
  state.panelOpen = open; panel.hidden = !open; fbtn.setAttribute("aria-expanded", open);
  if (open) { syncPanel(); setTimeout(() => panel.querySelector("#f-q").focus(), 50); }
}
panel.addEventListener("input", e => { const k = e.target.id?.slice(2); if (k in DEFAULT_FILTERS) setFilter(k, e.target.value); });
panel.addEventListener("click", e => { const b = e.target.closest(".seg button"); if (b) setFilter(b.closest(".seg").dataset.key, b.dataset.v); });
panel.querySelector("#f-reset").onclick = clearFilters;
panel.querySelector("#f-close").onclick = () => openPanel(false);
fbtn.onclick = () => openPanel(!state.panelOpen);
document.addEventListener("keydown", e => { if (e.key === "Escape" && state.panelOpen) { openPanel(false); fbtn.focus(); } });
document.addEventListener("pointerdown", e => { if (state.panelOpen && !fwrap.contains(e.target)) openPanel(false); });

function renderTools() {
  const n = activeFilters();
  fbtn.innerHTML = `${ic("sliders")}Filtres${n ? ` <span class="badge">${n}</span>` : ""}`;
  fbtn.setAttribute("aria-pressed", n > 0);
  if (state.panelOpen) syncPanel();
  const tools = document.getElementById("tools");
  if (!tools.contains(fwrap)) tools.prepend(fwrap);
  tools.querySelectorAll(":scope > .chip").forEach(c => c.remove());
  tools.append(
    chip(`${ic("star")}Favoris <span class="n">${state.deals.filter(d => d.fav).length}</span>`, state.showFav, () => { state.showFav = !state.showFav; state.showHidden = false; render({ stagger: true }); }),
    chip(`${ic("eye-off")}Masquées <span class="n">${state.deals.filter(d => d.hidden).length}</span>`, state.showHidden, () => { state.showHidden = !state.showHidden; state.showFav = false; render({ stagger: true }); }),
    chip(state.sound ? ic("bell") : ic("bell-off"), state.sound, () => {
      state.sound = !state.sound; localStorage.setItem("sound", state.sound ? "1" : "0");
      if (state.sound) beep(); renderTools(); }, state.sound ? "Couper le son des nouvelles affaires" : "Jouer un son à chaque nouvelle affaire"),
  );
}

async function poll() {
  try {
    const r = await fetch("/api/deals?limit=500", { cache: "no-store" });
    if (!r.ok) throw new Error(r.status);
    const data = await r.json();
    const firstLoad = state.lastId === 0 && !nodes.size;
    const fresh = firstLoad ? [] : data.deals.filter(d => d.id > state.lastId);
    // Keep local seen/hidden choices that the server has not confirmed yet.
    const local = new Map(state.deals.map(d => [d.id, d]));
    state.deals = data.deals.map(d => ({ ...d, seen: d.seen || !!local.get(d.id)?.seen,
      fav: pendingFav.has(d.id) ? local.get(d.id)?.fav : d.fav,
      note: pendingNote.has(d.id) ? pendingNote.get(d.id) : d.note }));
    state.lastId = Math.max(state.lastId, ...data.deals.map(d => d.id), 0);
    if (fresh.length) {
      if (state.sound) beep();
      if (document.hidden) state.unseenTab += fresh.length;
    }
    render({ stagger: firstLoad, fresh: new Set(fresh.map(d => d.id)) });
    document.getElementById("s-deals").textContent = data.last_24h.deals;
    document.getElementById("s-analyzed").textContent = data.last_24h.analyzed.toLocaleString("fr-FR");
    document.title = (state.unseenTab ? `(${state.unseenTab}) ` : "") + "Lego Scraper";
    setLive(true);
  } catch (e) { setLive(false); }
}

function setLive(ok) { window.botOk = ok; window.paintBot?.(); }

document.addEventListener("visibilitychange", () => {
  if (!document.hidden) { state.unseenTab = 0; document.title = "Lego Scraper"; poll(); }
});
poll();
setInterval(poll, 15000);
</script>
</body>
</html>
"""


SETTINGS_PAGE = _HEAD + r"""<title>Réglages · Lego Scraper</title>
<style>
main { display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: 28px; align-items: start; max-width: 1040px; }
.toc { position: sticky; top: 84px; display: flex; flex-direction: column; gap: 4px; }
.tab { --c: var(--ink); display: flex; align-items: center; gap: 10px; width: 100%; border: 1px solid transparent; background: transparent; cursor: pointer;
  color: var(--muted); font: 600 14px/1.2 var(--body); text-align: left; padding: 8px 10px; border-radius: 12px; position: relative;
  transition: background-color 180ms ease, color 180ms ease, border-color 180ms ease, transform 160ms var(--ease-out); }
.tab:hover { background: var(--chip); color: var(--ink); }
.tab:active { transform: scale(.98); }
.tab .ico { width: 30px; height: 30px; border-radius: 9px; display: grid; place-items: center; flex: none; color: var(--c);
  background: color-mix(in srgb, var(--c) 14%, transparent); transition: background-color 180ms ease, color 180ms ease; }
.tab .ico svg.i { width: 17px; height: 17px; }
.tab .ico img { width: 30px; height: 30px; border-radius: 9px; }
.tab[aria-selected="true"] { background: var(--card); color: var(--ink); border-color: var(--line); box-shadow: var(--shadow-1); }
.tab[aria-selected="true"] .ico { background: var(--c); color: #fff; }
.tab .pip { margin-left: auto; width: 8px; height: 8px; border-radius: 50%; background: var(--yellow); box-shadow: 0 0 0 2px var(--card);
  transform: scale(0); transition: transform 200ms var(--ease-out); }
.tab.dirty .pip { transform: scale(1); }
.panel-wrap { position: relative; }
.group { display: flex; flex-direction: column; gap: 4px; }
.group + .group { margin-top: 10px; }
.group-title { font: 700 11px/1 var(--body); text-transform: uppercase; letter-spacing: .08em; color: var(--faint); padding: 6px 10px 4px; }
.soon { margin: 10px 0 14px; padding: 14px 16px; border-radius: 12px; background: color-mix(in srgb, var(--c) 8%, var(--paper)); color: var(--muted); font-size: 14px; }
.soon b { display: block; color: var(--ink); margin-bottom: 4px; }
section[hidden] { display: none; }
.blocked { padding: 4px 0 10px; }
.brow { display: flex; align-items: center; gap: 10px; padding: 12px 0; border-top: 1px solid var(--line);
  transition: opacity 200ms ease, transform 200ms var(--ease-out); }
.brow.gone { opacity: 0; transform: translateX(12px); }
.brow .who { flex: 1; min-width: 0; }
.brow .who b { display: block; font-size: 16px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.brow .who small { color: var(--muted); font-size: 13px; }
.mini { border: 1px solid var(--line); background: var(--paper-2); color: var(--ink); border-radius: 999px; padding: 8px 14px;
  font: 600 14px/1 var(--body); cursor: pointer; text-decoration: none; transition: transform 160ms var(--ease-out), background-color 150ms ease; }
.mini:active { transform: scale(.96); }
.mini[data-unblock] { color: var(--red); }
.none-yet { color: var(--muted); padding: 12px 0; margin: 0; border-top: 1px solid var(--line); }
section.in { animation: panel-in 240ms var(--ease-out); }
@keyframes panel-in { from { opacity: 0; transform: translateY(8px); } }
@media (prefers-reduced-motion: reduce) { @keyframes panel-in { from { opacity: 0; } } }
.sec-head { display: flex; align-items: center; gap: 12px; margin-bottom: 6px; }
.sec-head .ico { width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center; background: var(--c); color: #fff; flex: none; }
.sec-head .ico svg.i { width: 21px; height: 21px; }
.sec-head .ico img { width: 40px; height: 40px; border-radius: 12px; }
h1 { font: 800 30px/1.1 var(--display); letter-spacing: -.03em; margin: 2px 0 6px; }
.lead { color: var(--muted); margin: 0 0 20px; max-width: 62ch; }
section { --c: var(--ink); background: var(--card); border: 1px solid var(--line); border-top: 4px solid var(--c); border-radius: 16px; padding: 16px 20px 6px; margin-bottom: 16px; box-shadow: var(--shadow-1); }
section h2 { font: 800 20px/1.2 var(--display); letter-spacing: -.01em; margin: 0; }
section .intro { color: var(--muted); font-size: 13px; margin: 2px 0 0; }
.row { position: relative; display: grid; grid-template-columns: minmax(0, 1fr) 260px; gap: 16px; align-items: center; padding: 12px 0; border-top: 1px solid var(--line); }
.sec-head + .row { border-top: 0; }
.row:has(.switch:checked) label { color: var(--ink); }
.row::before { content: ""; position: absolute; left: -20px; top: 10px; bottom: 10px; width: 3px; border-radius: 0 3px 3px 0; background: var(--yellow);
  transform: scaleY(0); transition: transform 200ms var(--ease-out); }
.row.dirty::before { transform: scaleY(1); }
.row.wide { grid-template-columns: 1fr; }
.row > label, .row > .label { font-weight: 600; }
.help { display: block; color: var(--muted); font-size: 13px; font-weight: 400; margin-top: 1px; }
input[type=text], input[type=number], input[type=search], select, textarea { width: 100%; font: 500 15px/1.3 var(--body); color: var(--ink);
  background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 9px 11px; transition: border-color 150ms ease, box-shadow 150ms ease; }
input:focus, select:focus, textarea:focus { outline: none; border-color: var(--ink); box-shadow: 0 0 0 3px color-mix(in srgb, var(--yellow) 60%, transparent); }
.unit { position: relative; }
.unit input { padding-right: 34px; }
.unit::after { content: attr(data-unit); position: absolute; right: 12px; top: 50%; transform: translateY(-50%); color: var(--faint); font-weight: 600; pointer-events: none; }
textarea { min-height: 70px; resize: vertical; }
.checks { display: flex; flex-wrap: wrap; gap: 6px; }
.check { position: relative; }
.check input { position: absolute; opacity: 0; inset: 0; cursor: pointer; }
.check span { display: inline-flex; align-items: center; height: 32px; padding: 0 12px; border-radius: 999px; background: var(--chip); font-weight: 600; font-size: 13px;
  transition: background-color 150ms ease, color 150ms ease; }
.check input:checked + span { background: var(--ink); color: var(--paper); }
.check input:focus-visible + span { outline: 3px solid var(--yellow); outline-offset: 2px; }
.switch { justify-self: end; width: 46px; height: 28px; margin: 0; appearance: none; -webkit-appearance: none; background: var(--chip); border: 1px solid var(--line);
  border-radius: 999px; position: relative; cursor: pointer; transition: background-color 200ms ease, border-color 200ms ease; }
.switch::after { content: ""; position: absolute; top: 3px; left: 3px; width: 20px; height: 20px; border-radius: 50%; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,.25);
  transition: transform 220ms var(--ease-out); }
.switch:checked { background: var(--green); border-color: var(--green); }
.switch:checked::after { transform: translateX(18px); }
.switch:active::after { width: 24px; }
.switch:checked:active::after { transform: translateX(14px); }
/* Built-in banned words: a cloud of chips, tap to switch one off. */
.words-tools { display: flex; gap: 10px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; }
.words-tools .search { position: relative; flex: 1; min-width: 200px; }
.words-tools .search svg { position: absolute; left: 11px; top: 50%; transform: translateY(-50%); color: var(--faint); }
.words-tools input { padding-left: 34px; }
.words-count { color: var(--muted); font-size: 13px; font-weight: 600; }
.words { display: flex; flex-wrap: wrap; gap: 6px; max-height: 260px; overflow: auto; padding: 2px; }
.word { font: 600 13px/1 var(--body); border: 1px solid var(--line); background: var(--paper); color: var(--ink); height: 30px; padding: 0 10px; border-radius: 8px;
  cursor: pointer; display: inline-flex; align-items: center; gap: 6px; transition: background-color 150ms ease, color 150ms ease, transform 160ms var(--ease-out), opacity 150ms ease; }
.word:active { transform: scale(.96); }
.word small { font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; color: var(--faint); }
.word[aria-pressed="false"] { opacity: .5; text-decoration: line-through; background: transparent; }
.word[hidden] { display: none; }
.savebar { position: fixed; left: 50%; bottom: 18px; z-index: 30; transform: translate(-50%, 0); display: flex; align-items: center; gap: 14px;
  background: var(--ink); color: var(--paper); padding: 8px 8px 8px 18px; border-radius: 14px; box-shadow: var(--shadow-2); min-width: 320px;
  transition: transform 260ms var(--ease-out), opacity 260ms var(--ease-out); }
.savebar.away { transform: translate(-50%, 160%); opacity: 0; pointer-events: none; transition-duration: 180ms; }
#msg { flex: 1; font-weight: 600; font-size: 14px; }
.savebar .ghost { font: 700 13px/1 var(--body); background: transparent; color: var(--paper); border: 0; cursor: pointer; padding: 10px; opacity: .75; }
#save { position: relative; font: 700 14px/1 var(--body); border: 0; border-radius: 10px; height: 40px; min-width: 140px; padding: 0 18px; cursor: pointer;
  background: var(--yellow); color: #1b1813; overflow: hidden; transition: transform 160ms var(--ease-out), background-color 200ms ease; }
#save:active { transform: scale(.97); }
#save:disabled { cursor: default; }
#save .st { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; gap: 7px;
  opacity: 0; filter: blur(3px); transform: translateY(8px); transition: opacity 200ms ease, filter 200ms ease, transform 220ms var(--ease-out); }
#save[data-state="idle"] .st-idle, #save[data-state="saving"] .st-saving, #save[data-state="done"] .st-done, #save[data-state="error"] .st-error { opacity: 1; filter: none; transform: none; }
#save[data-state="done"] { background: #5fd38a; }
#save[data-state="error"] { background: #ff8a8a; }
.spin { width: 16px; height: 16px; border-radius: 50%; border: 2px solid rgba(27,24,19,.25); border-top-color: #1b1813; animation: spin 600ms linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (max-width: 860px) {
  main { grid-template-columns: 1fr; }
  .toc { top: 64px; z-index: 10; flex-direction: row; overflow-x: auto; background: var(--paper); padding: 8px 0; margin: 0 -14px; padding-left: 14px; }
  .group { flex-direction: row; } .group + .group { margin: 0 0 0 10px; } .group-title { display: none; }
  .tab { width: auto; flex: none; padding: 6px 10px 6px 6px; }
  .tab .pip { margin-left: 4px; }
}
@media (max-width: 600px) {
  body { font-size: 16px; } main { padding: 14px 14px 120px; }
  .row { grid-template-columns: 1fr; gap: 8px; } .switch { justify-self: start; }
  .savebar { left: 12px; right: 12px; transform: none; min-width: 0; } .savebar.away { transform: translateY(160%); }
  input[type=text], input[type=number], select, textarea { font-size: 16px; }
}
</style>
</head>
<body>
""" + _header("settings") + _BOT_SCRIPT + r"""
<main>
  <nav class="toc" id="toc" aria-label="Sections"></nav>
  <div>
    <h1>Réglages du bot</h1>
    <p class="lead">Chaque changement est vérifié, enregistré dans config.yaml (l'ancienne version reste en config.yaml.bak), puis le bot redémarre tout seul.</p>
    <form id="form" novalidate></form>
  </div>
</main>
<div class="savebar away" id="savebar" role="region" aria-label="Enregistrement">
  <span id="msg">Modifications non enregistrées</span>
  <button class="ghost" id="reset" type="button">Annuler</button>
  <button id="save" type="button" data-state="idle">
    <span class="st st-idle">Enregistrer</span>
    <span class="st st-saving"><span class="spin"></span><span id="saving-text">Enregistrement</span></span>
    <span class="st st-done">""" + _icon("check") + r"""Enregistré</span>
    <span class="st st-error">Réessayer</span>
  </button>
</div>
<script>
""" + _ICONS_JS + r"""
const VINTED = """ + '"' + VINTED_LOGO + '"' + r""";
const LBC = """ + '"' + LEBONCOIN_LOGO + '"' + r""", EBAY = """ + '"' + EBAY_LOGO + '"' + r""", FB = """ + '"' + FACEBOOK_LOGO + '"' + r""";
const CONDITIONS = [["new_with_tags", "Neuf avec étiquette"], ["new_without_tags", "Neuf sans étiquette"], ["new", "Neuf"],
  ["very_good", "Très bon état"], ["good", "Bon état"], ["satisfactory", "Satisfaisant"]];
// [id, title, intro, fields]; field = [path in config.yaml, label, type, help, options or unit]
const SECTIONS = [
  ["affaires", "Affaires", "", [
    ["filters.free_listings", "Garder les annonces gratuites et les dons", "bool", "Toujours affichées, même si elles cassent les règles de prix. Il faut quand même le bon set, neuf, sans mot interdit."],
    ["filters.free_max_price", "Prix considéré comme gratuit", "money", "Jusqu'à ce prix (1 € = le minimum Vinted). Un titre « don », « gratuit » ou « à donner » compte jusqu'à 5 €."],
    ["filters.min_price", "Prix minimum de l'annonce", "optmoney", "Les annonces moins chères sont rejetées, sauf les gratuites. Vide = aucun minimum."],
    ["filters.max_price", "Prix maximum de l'annonce", "optmoney", "Les annonces plus chères sont rejetées. Vide = aucun maximum."],
    ["filters.max_age_days", "Ancienneté maximum des annonces", "int", "En jours. Au-delà, l'annonce est ignorée, aussi dans le calcul du prix du marché. 365 = un an."],
    ["deal.min_profit", "Bénéfice minimum", "optmoney", "Après négo. Vide = aucun minimum."],
    ["deal.live_market", "Chercher le prix de revente sur Vinted", "bool", "Pour chaque affaire, le bot cherche ce set en neuf sur Vinted et prend la médiane des autres annonces (sans celle trouvée)."],
    ["filters.discount.min", "Remise minimum", "pct", "En dessous, ce n'est pas une affaire."],
    ["filters.discount.max", "Remise maximum", "pct", "Au-dessus, c'est sûrement une arnaque."],
    ["filters.discount.basis", "Prix de référence", "select", "", [["retail", "Prix neuf"], ["market", "Médiane du marché"], ["best", "Le plus favorable"]]],
    ["filters.discount.include_fees", "Compter les frais acheteur", "bool", "Compare le prix que tu paies vraiment."],
    ["filters.discount.enabled", "Filtrer par remise", "bool"],
    ["filters.price_drop_min_pct", "Réafficher si le prix baisse de", "pct", "Une annonce déjà affichée revient en haut si son prix baisse d'au moins ce pourcentage."],
  ]],
  ["mots", "Mots interdits", "Une annonce qui contient un de ces mots est rejetée. Touche un mot pour le désactiver.", [
    ["filters.banned_words", "Rejeter les annonces douteuses", "bool", "Incomplet, boîte vide, custom, lot, figurine seule..."],
    ["filters.ignored_banned_words", "Mots de base", "words"],
    ["filters.extra_banned_words", "Tes mots en plus", "lines", "Un mot ou une expression par ligne."],
  ]],
  ["nego", "Négociation et revente", "", [
    ["deal.base_negotiation_pct.vinted", "Négo de base sur Vinted", "pct"],
    ["deal.base_negotiation_pct.leboncoin", "Négo de base sur LeBonCoin", "pct"],
    ["deal.max_negotiation_pct", "Négo maximum", "pct"],
    ["deal.shipping_cost", "Livraison à l'achat", "money"],
    ["deal.leboncoin_buyer_fee", "Frais acheteur LeBonCoin", "money", "Les frais Vinted sont calculés exactement."],
    ["deal.resale_undercut_pct", "Revendre sous la médiane", "pct", "0 = au prix médian. Mets par exemple 5 pour vendre plus vite."],
    ["deal.retail_resale_pct", "Revente sans données", "pct", "En % du prix neuf."],
    ["deal.resale_fee_pct", "Frais vendeur à la revente", "pct"],
    ["deal.resale_shipping_cost", "Livraison payée à la revente", "money"],
  ]],
  ["vendeur", "Vendeur et marché", "", [
    ["filters.seller.enabled", "Vérifier le vendeur", "bool"],
    ["filters.seller.min_rating", "Note minimum", "num", "Sur 5."],
    ["filters.seller.min_reviews", "Avis minimum", "int"],
    ["filters.seller.allow_pro", "Accepter les vendeurs pros", "bool"],
    ["filters.multiple_sets", "Annonce avec 3 sets ou plus", "select", "", [["reject", "Rejeter (lot)"], ["best", "Garder le meilleur set"]]],
    ["filters.market.window_days", "Médiane du marché sur", "int", "En jours."],
    ["filters.market.min_samples", "Annonces minimum pour une médiane", "int"],
  ]],
  ["bloques", "Vendeurs bloqués", "Fais un clic droit sur le bouton Vendeur d'une annonce pour bloquer quelqu'un. Ses annonces ne s'affichent plus.", []],
  ["vinted", "Vinted", "", [
    ["platforms.vinted.enabled", "Activé", "bool"],
    ["platforms.vinted.searches", "Recherches", "lines", "Une recherche par ligne. Une par série suivie : star wars, harry potter, icons, ideas, botanical, ninjago, technic."],
    ["platforms.vinted.allowed_conditions", "États acceptés", "conditions"],
    ["platforms.vinted.domain", "Site", "text"],
  ]],
  ["leboncoin", "LeBonCoin", "Demande un navigateur sur le serveur, et parfois un CAPTCHA à faire toi-même.", [
    ["platforms.leboncoin.enabled", "Activé", "bool"],
    ["platforms.leboncoin.searches", "Recherches", "lines", "Une recherche par ligne."],
    ["platforms.leboncoin.allowed_conditions", "États acceptés", "conditions"],
    ["platforms.leboncoin.shippable_only", "Seulement les annonces livrables", "bool"],
    ["platforms.leboncoin.captcha_timeout_seconds", "Attente du CAPTCHA", "sec"],
  ]],
  ["ebay", "eBay", "Pas encore branché. eBay a une API officielle et gratuite (clé développeur eBay) : c'est la bonne façon de le brancher, sans contourner quoi que ce soit.", []],
  ["facebook", "Facebook Marketplace", "Pas encore branché. Marketplace n'a pas d'API publique et demande un compte connecté : le scanner voudrait dire passer ses protections, donc ce n'est pas prévu.", []],
  ["scan", "Scan", "", [
    ["scan.interval_seconds", "Pause entre deux scans", "sec", "20 s minimum."],
    ["scan.jitter_seconds", "Délai aléatoire en plus", "sec"],
    ["scan.max_enrich_per_cycle", "Fiches annonce ouvertes par scan", "int", "Pour lire la description et le vendeur."],
    ["scan.deep_scan_every", "Pages en plus tous les N scans", "int"],
    ["scan.deep_pages", "Pages en plus", "ints", "Ex : 2, 3"],
    ["scan.backoff_start", "Pause après une erreur", "sec"],
    ["scan.backoff_max", "Pause maximum après erreurs", "sec"],
  ]],
];
const FIELDS = SECTIONS.flatMap(([, , , f]) => f);
const SECTION_LOOK = {
  affaires: ["tag", "#13893f"], mots: ["shield", "#c8102e"], nego: ["coins", "#b7791f"],
  vendeur: ["user", "#2f6fdb"], bloques: ["ban", "#c8102e"], vinted: ["vinted", "#0b7d81"], leboncoin: ["lbc", "#ec5a13"],
  ebay: ["ebay", "#0064d2"], facebook: ["fb", "#0866ff"], scan: ["refresh", "#6b5bd6"],
};
const GROUPS = [["Achat", ["affaires", "nego"]], ["Filtres", ["mots", "vendeur", "bloques"]],
  ["Plateformes", ["vinted", "leboncoin", "ebay", "facebook"]], ["Système", ["scan"]]];
const LOGOS = { vinted: () => VINTED, lbc: () => LBC, ebay: () => EBAY, fb: () => FB };
const look = id => SECTION_LOOK[id] || ["tag", "#1b1813"];
const icoHtml = name => LOGOS[name] ? `<img src="${LOGOS[name]()}" alt="">` : ic(name);
let current = localStorage.getItem("settings-tab") || "affaires";
const UNITS = { pct: "%", money: "€", optmoney: "€", sec: "s" };

let config = null, builtin = { anywhere: [], title: [] };
const form = document.getElementById("form"), msg = document.getElementById("msg"), save = document.getElementById("save"), bar = document.getElementById("savebar");
const fid = path => "f-" + path.replaceAll(".", "-");
const get = (o, path) => path.split(".").reduce((x, k) => x?.[k], o);
const put = (o, path, v) => { const ks = path.split("."), last = ks.pop(); ks.reduce((x, k) => (x[k] ??= {}), o)[last] = v; };
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const strip = s => s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();

function input(path, type, value, extra) {
  const id = fid(path);
  const num = (step, v) => `<div class="unit" data-unit="${UNITS[type] || ""}"><input type="number" inputmode="decimal" id="${id}" step="${step}" value="${v == null ? "" : esc(v)}" ${type.startsWith("opt") ? 'placeholder="aucun"' : ""}></div>`;
  switch (type) {
    case "bool": return `<input class="switch" type="checkbox" role="switch" id="${id}" ${value ? "checked" : ""}>`;
    case "int": case "sec": return num(1, value);
    case "pct": case "money": case "num": case "optmoney": return num("any", value);
    case "select": return `<select id="${id}">${extra.map(([k, l]) => `<option value="${k}" ${k === value ? "selected" : ""}>${l}</option>`).join("")}</select>`;
    case "lines": return `<textarea id="${id}" rows="3">${esc((value || []).join("\n"))}</textarea>`;
    case "ints": return `<input type="text" id="${id}" value="${esc((value || []).join(", "))}">`;
    case "conditions": return `<div class="checks" id="${id}" role="group">${CONDITIONS.map(([k, l]) =>
      `<label class="check"><input type="checkbox" value="${k}" ${(value || []).includes(k) ? "checked" : ""}><span>${l}</span></label>`).join("")}</div>`;
    case "words": {
      const off = new Set((value || []).map(strip));
      const all = [...builtin.anywhere.map(w => [w, ""]), ...builtin.title.map(w => [w, "titre"])];
      return `<div id="${id}"><div class="words-tools"><div class="search">${ic("search")}<input type="search" placeholder="Chercher un mot" aria-label="Chercher un mot interdit"></div><span class="words-count"></span></div>
        <div class="words">${all.map(([w, where]) => `<button type="button" class="word" data-word="${esc(w)}" aria-pressed="${!off.has(strip(w))}">${esc(w)}${where ? `<small>${where}</small>` : ""}</button>`).join("")}</div></div>`;
    }
    default: return `<input type="text" id="${id}" value="${value == null ? "" : esc(value)}">`;
  }
}

function read(path, type) {
  const el = document.getElementById(fid(path));
  const raw = el.matches("input, select, textarea") ? el.value : (el.querySelector("input:not([type=search])")?.value ?? "");
  const v = String(raw).trim().replace(",", ".");
  switch (type) {
    case "bool": return el.checked;
    case "int": case "sec": return v === "" ? NaN : Number.parseInt(v, 10);
    case "pct": case "money": case "num": return v === "" ? NaN : Number(v);
    case "optmoney": return v === "" ? null : Number(v);
    case "lines": return el.value.split("\n").map(s => s.trim()).filter(Boolean);
    case "ints": return el.value.split(/[,;\s]+/).filter(Boolean).map(Number);
    case "conditions": return [...el.querySelectorAll("input:checked")].map(i => i.value);
    case "words": return [...el.querySelectorAll('.word[aria-pressed="false"]')].map(b => b.dataset.word);
    case "opttext": return v === "" ? null : String(raw).trim();
    default: return String(raw).trim();
  }
}

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

function refreshDirty() {
  let n = 0;
  for (const [path, , type] of FIELDS) {
    const row = document.getElementById(fid(path))?.closest(".row");
    const v = read(path, type), dirty = !(Number.isNaN(v) ? false : same(v, get(config, path) ?? (type === "lines" || type === "words" ? [] : null)));
    row?.classList.toggle("dirty", dirty || Number.isNaN(v));
    n += dirty || Number.isNaN(v) ? 1 : 0;
  }
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("dirty",
    !!document.querySelector(`#s-${t.dataset.tab} .row.dirty`)));
  if (save.dataset.state === "saving") return;
  bar.classList.toggle("away", n === 0 && save.dataset.state !== "done" && save.dataset.state !== "error");
  if (n) { setState("idle"); msg.textContent = n === 1 ? "1 modification" : `${n} modifications`; }
}

function wordsCount(root) {
  const words = root.querySelectorAll(".word");
  const on = root.querySelectorAll('.word[aria-pressed="true"]').length;
  root.querySelector(".words-count").textContent = `${on} actifs sur ${words.length}`;
}

function build() {
  if (!SECTIONS.some(([id]) => id === current)) current = SECTIONS[0][0];
  const title = Object.fromEntries(SECTIONS.map(([id, t]) => [id, t]));
  document.getElementById("toc").innerHTML = GROUPS.map(([group, ids]) => `<div class="group"><div class="group-title">${group}</div>${ids.filter(id => title[id]).map(id =>
    `<button type="button" class="tab" role="tab" data-tab="${id}" style="--c:${look(id)[1]}" aria-selected="${id === current}"><span class="ico">${icoHtml(look(id)[0])}</span><span>${title[id]}</span><span class="pip" aria-hidden="true"></span></button>`).join("")}</div>`).join("");
  form.innerHTML = SECTIONS.map(([id, title, intro, fields]) => `<section id="s-${id}" role="tabpanel" style="--c:${look(id)[1]}" ${id === current ? "" : "hidden"}><div class="sec-head"><span class="ico">${icoHtml(look(id)[0])}</span><div><h2>${title}</h2>${intro && (fields.length || id === "bloques") ? `<p class="intro">${intro}</p>` : ""}</div></div>${id === "bloques" ? `<div id="blocked" class="blocked"></div>` : fields.length ? "" : `<div class="soon"><b>Pas encore disponible</b>${intro}</div>`}${fields.map(([path, label, type, help, extra]) =>
    type === "words"
      ? `<div class="row wide"><div class="label">${label}</div>${input(path, type, get(config, path), extra)}</div>`
      : `<div class="row"><label for="${fid(path)}">${label}${help ? `<span class="help">${help}</span>` : ""}</label>${input(path, type, get(config, path), extra)}</div>`).join("")}</section>`).join("");
  loadBlocked();
  const words = document.getElementById(fid("filters.ignored_banned_words"));
  wordsCount(words);
  words.addEventListener("click", e => {
    const b = e.target.closest(".word"); if (!b) return;
    b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true");
    wordsCount(words); refreshDirty();
  });
  words.querySelector("input[type=search]").addEventListener("input", e => {
    const q = strip(e.target.value.trim());
    words.querySelectorAll(".word").forEach(b => { b.hidden = q && !strip(b.dataset.word).includes(q); });
  });
}

const PLATFORM_NAMES = { vinted: "Vinted", leboncoin: "LeBonCoin" };
async function loadBlocked() {
  const box = document.getElementById("blocked");
  if (!box) return;
  let list = [];
  try { list = (await (await fetch("/api/sellers/blocked", { cache: "no-store" })).json()).sellers; }
  catch (e) { box.innerHTML = `<p class="none-yet">Impossible de charger la liste.</p>`; return; }
  const pip = document.querySelector('.tab[data-tab="bloques"] .count');
  box.innerHTML = list.length ? list.map(b => `<div class="brow" data-url="${esc(b.url)}">
      <span class="who"><b>${esc(b.name || "Vendeur sans nom")}</b><small>${esc(PLATFORM_NAMES[b.platform] || b.platform || "")}${b.platform ? " · " : ""}bloqué le ${new Date(b.ts * 1000).toLocaleDateString("fr-FR", { day: "numeric", month: "short" })}</small></span>
      <a class="mini" href="${esc(b.url)}" target="_blank" rel="noopener noreferrer">Profil</a>
      <button type="button" class="mini" data-unblock>Débloquer</button></div>`).join("")
    : `<p class="none-yet">Aucun vendeur bloqué pour l'instant.</p>`;
}
form.addEventListener("click", async e => {
  const b = e.target.closest("[data-unblock]"); if (!b) return;
  const row = b.closest(".brow");
  b.disabled = true;
  try {
    const r = await fetch("/api/sellers/unblock", { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: JSON.stringify({ url: row.dataset.url }) });
    if (!r.ok) throw new Error(r.status);
    row.classList.add("gone");
    setTimeout(loadBlocked, 220);
  } catch (err) { b.disabled = false; setLive(false); }
});

function showTab(id) {
  if (id === current) return;
  current = id; localStorage.setItem("settings-tab", id);
  document.querySelectorAll(".tab").forEach(t => t.setAttribute("aria-selected", t.dataset.tab === id));
  document.querySelectorAll("#form section").forEach(sec => {
    const on = sec.id === "s-" + id;
    sec.hidden = !on;
    if (on) { sec.classList.remove("in"); void sec.offsetWidth; sec.classList.add("in"); }
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
}
document.getElementById("toc").addEventListener("click", e => {
  const t = e.target.closest(".tab"); if (t) showTab(t.dataset.tab);
});
form.addEventListener("input", e => { if (e.target.type !== "search") refreshDirty(); });
form.addEventListener("change", refreshDirty);

function setLive(ok) { window.botOk = ok; window.paintBot?.(); }
function setState(s) { save.dataset.state = s; save.disabled = s === "saving"; }

let canRestart = true;
async function load() {
  const data = await (await fetch("/api/config", { cache: "no-store" })).json();
  config = data.config; builtin = data.builtin_banned || builtin; canRestart = data.can_restart;
  build(); setLive(true);
}

async function started() {
  try { return (await (await fetch("/health", { cache: "no-store" })).json()).started; } catch (e) { return null; }
}

document.getElementById("reset").onclick = () => { build(); bar.classList.add("away"); };

save.onclick = async () => {
  const next = structuredClone(config);
  for (const [path, label, type] of FIELDS) {
    const v = read(path, type);
    if (Number.isNaN(v) || (Array.isArray(v) && v.some(x => typeof x === "number" && Number.isNaN(x)))) {
      setState("error"); msg.textContent = `« ${label} » : nombre vide ou invalide.`;
      document.getElementById(fid(path)).querySelector?.("input")?.focus?.() || document.getElementById(fid(path)).focus();
      return;
    }
    put(next, path, v);
  }
  setState("saving"); document.getElementById("saving-text").textContent = "Enregistrement"; msg.textContent = "Vérification des réglages...";
  const before = await started();
  try {
    const r = await fetch("/api/config", { method: "POST", headers: { "X-Lego": "1", "Content-Type": "application/json" }, body: JSON.stringify({ config: next }) });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || r.status);
    config = next;
    if (data.restarting) {
      document.getElementById("saving-text").textContent = "Redémarrage";
      msg.textContent = "Le bot finit son scan puis redémarre...";
      let back = false;
      for (let i = 0; i < 120 && !back; i++) {
        await new Promise(res => setTimeout(res, 2000));
        const now = await started(); setLive(!!now);
        back = !!now && now !== before;
      }
      if (!back) throw new Error("Le bot n'est pas revenu après 4 minutes : regarde bot.log sur le serveur.");
      await load();
    }
    setState("done");
    msg.textContent = data.restarting ? "Le bot tourne avec les nouveaux réglages." : "Enregistré. Relance le bot pour appliquer.";
    setTimeout(() => { if (save.dataset.state === "done") { bar.classList.add("away"); setTimeout(() => setState("idle"), 300); } }, 2600);
  } catch (err) {
    setState("error"); msg.textContent = String(err.message || err);
  }
};

load().catch(() => { msg.textContent = "Impossible de charger les réglages."; bar.classList.remove("away"); setState("error"); setLive(false); });
</script>
</body>
</html>
"""
