// Vinted Masquer: hide button and grey veil on listing cards, a hide button on the
// item page, a photo carousel on cards and a full-size hover preview you can browse.
// Hidden item ids live in chrome.storage.local under "hidden" as {id: timestamp}.
(() => {
  const ID_RE = /^product-item-id-(\d+)$/;
  const ITEM_RE = /\/items\/(\d+)/;
  let hidden = {};

  const svg = (d, size) =>
    `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor"` +
    ` stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
  const eyeOff = svg(
    '<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94' +
      "M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07" +
      'a3 3 0 1 1-4.24-4.24"/><path d="M1 1l22 22"/>',
    16
  );
  const eye = svg('<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>', 18);
  const chevL = svg('<path d="M15 18l-6-6 6-6"/>', 20);
  const chevR = svg('<path d="M9 18l6-6-6-6"/>', 20);

  // ---------- storage ----------

  function setHidden(id, on) {
    if (on) hidden[id] = Date.now();
    else delete hidden[id];
    chrome.storage.local.set({ hidden });
    paintAll();
  }

  // ---------- photos (fetched from the item page, only on hover) ----------

  const photoCache = new Map();
  const queue = [];
  let running = 0;

  function photosFrom(html) {
    const key = '\\"photos\\":[';
    const i = html.indexOf(key);
    if (i < 0) return [];
    const s = html
      .slice(i + key.length - 1, i + 400000)
      .replace(/\\\\/g, "\u0001")
      .replace(/\\"/g, '"')
      .replace(/\u0001/g, "\\");
    let depth = 0;
    for (let j = 0; j < s.length; j++) {
      if (s[j] === "[") depth++;
      else if (s[j] === "]" && --depth === 0) {
        try {
          return JSON.parse(s.slice(0, j + 1)).map((p) => p.url).filter(Boolean);
        } catch {
          return [];
        }
      }
    }
    return [];
  }

  function pump() {
    while (running < 2 && queue.length) {
      const { id, resolve } = queue.shift();
      running++;
      fetch(`/items/${id}`, { credentials: "include" })
        .then((r) => (r.ok ? r.text() : ""))
        .then((html) => resolve(photosFrom(html)))
        .catch(() => resolve([]))
        .finally(() => {
          running--;
          pump();
        });
    }
  }

  function getPhotos(id) {
    if (!photoCache.has(id)) {
      photoCache.set(
        id,
        new Promise((resolve) => {
          queue.push({ id, resolve });
          pump();
        })
      );
    }
    return photoCache.get(id);
  }

  // ---------- full-size hover preview ----------

  const preview = document.createElement("div");
  preview.className = "vh-preview";
  preview.innerHTML =
    '<img alt=""><span class="vh-preview-count"></span>' +
    `<button type="button" class="vh-pnav prev" title="Photo précédente">${chevL}</button>` +
    `<button type="button" class="vh-pnav next" title="Photo suivante">${chevR}</button>`;
  const previewImg = preview.querySelector("img");
  const previewCount = preview.querySelector(".vh-preview-count");
  const previewPrev = preview.querySelector(".vh-pnav.prev");
  const previewNext = preview.querySelector(".vh-pnav.next");
  let previewCard = null;
  let previewTimer = 0;
  let leaveTimer = 0;

  // Leaving the card waits a moment so the mouse can travel into the preview.
  function softHide() {
    clearTimeout(previewTimer);
    clearTimeout(leaveTimer);
    leaveTimer = setTimeout(hidePreview, 350);
  }

  function keepPreview() {
    clearTimeout(leaveTimer);
  }

  preview.addEventListener("mouseenter", keepPreview);
  preview.addEventListener("mouseleave", softHide);
  for (const [b, dir] of [
    [previewPrev, -1],
    [previewNext, 1],
  ]) {
    b.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (previewCard) step(previewCard, dir);
    });
  }
  addEventListener("keydown", (e) => {
    if (!previewCard || (e.key !== "ArrowLeft" && e.key !== "ArrowRight")) return;
    e.preventDefault();
    step(previewCard, e.key === "ArrowLeft" ? -1 : 1);
  });

  function placePreview(card) {
    const r = card.getBoundingClientRect();
    const gap = 14;
    const room = Math.max(r.left, innerWidth - r.right) - gap * 2;
    if (room < 240) return hidePreview();
    preview.style.maxWidth = Math.min(800, room) + "px";
    const w = preview.offsetWidth;
    const h = preview.offsetHeight;
    const left = innerWidth - r.right >= r.left ? r.right + gap : r.left - gap - w;
    const top = Math.max(gap, Math.min(r.top, innerHeight - h - gap));
    preview.style.left = Math.max(gap, left) + "px";
    preview.style.top = top + "px";
  }

  function showPreview(card) {
    const st = card._vh;
    if (!st || hidden[st.id]) return;
    const src = st.photos ? st.photos[st.idx] : st.thumb;
    if (!src) return;
    previewCard = card;
    if (!preview.isConnected) document.body.appendChild(preview);
    if (previewImg.getAttribute("src") !== src) previewImg.src = src;
    const many = Boolean(st.photos && st.photos.length > 1);
    previewCount.textContent = many ? `${st.idx + 1} / ${st.photos.length}` : "";
    previewPrev.disabled = !many || st.idx === 0;
    previewNext.disabled = st.photos ? !many || st.idx === st.photos.length - 1 : false;
    preview.classList.add("on");
    placePreview(card);
    previewImg.onload = () => previewCard === card && placePreview(card);
  }

  function hidePreview() {
    clearTimeout(previewTimer);
    clearTimeout(leaveTimer);
    previewCard = null;
    preview.classList.remove("on");
  }

  addEventListener("scroll", () => preview.matches(":hover") || hidePreview(), { passive: true });

  // ---------- card carousel ----------

  function imageArea(card) {
    const img = card.querySelector("img");
    if (!img) return null;
    return img.closest('[class*="image-container"]') || img.parentElement;
  }

  function showSlide(card) {
    const st = card._vh;
    const area = st.area;
    let slide = area.querySelector(":scope > .vh-slide");
    if (!slide) {
      slide = document.createElement("img");
      slide.className = "vh-slide";
      slide.alt = "";
      area.appendChild(slide);
    }
    const many = Boolean(st.photos && st.photos.length > 1);
    if (many && st.idx > 0) {
      slide.src = st.photos[st.idx];
      slide.style.display = "block";
    } else {
      slide.style.display = "none";
    }
    const count = area.querySelector(":scope > .vh-count");
    count.textContent = many ? `${st.idx + 1} / ${st.photos.length}` : "";
    count.style.display = many ? "" : "none";
    area.querySelector(":scope > .vh-nav.prev").disabled = !many || st.idx === 0;
    area.querySelector(":scope > .vh-nav.next").disabled = !many || st.idx === st.photos.length - 1;
    if (previewCard === card) showPreview(card);
  }

  async function loadPhotos(card) {
    const st = card._vh;
    if (st.photos || st.loading) return st.loading;
    st.loading = getPhotos(st.id).then((photos) => {
      if (card._vh !== st) return;
      st.photos = photos.length ? photos : st.thumb ? [st.thumb] : [];
      showSlide(card);
    });
    return st.loading;
  }

  async function step(card, dir) {
    const st = card._vh;
    await loadPhotos(card);
    if (!st.photos || !st.photos.length) return;
    st.idx = Math.max(0, Math.min(st.photos.length - 1, st.idx + dir));
    showSlide(card);
  }

  function addCarousel(card, id) {
    const area = imageArea(card);
    if (!area) return;
    if (card._vh && card._vh.id === id && area.querySelector(":scope > .vh-nav")) return;
    const img = card.querySelector("img");
    card._vh = { id, idx: 0, photos: null, loading: null, area, thumb: img ? img.currentSrc || img.src : "" };
    area.querySelectorAll(":scope > .vh-nav, :scope > .vh-count, :scope > .vh-slide").forEach((e) => e.remove());
    area.classList.add("vh-area");
    for (const [cls, icon, dir] of [
      ["prev", chevL, -1],
      ["next", chevR, 1],
    ]) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = `vh-nav ${cls}`;
      b.innerHTML = icon;
      b.title = dir < 0 ? "Photo précédente" : "Photo suivante";
      if (dir < 0) b.disabled = true;
      b.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        step(card, dir);
      });
      area.appendChild(b);
    }
    const count = document.createElement("span");
    count.className = "vh-count";
    count.style.display = "none";
    area.appendChild(count);

    if (!area.dataset.vhHover) {
      area.dataset.vhHover = "1";
      area.addEventListener("mouseenter", () => {
        const c = area.closest(".vh-card");
        if (!c || !c._vh) return;
        keepPreview();
        loadPhotos(c);
        clearTimeout(previewTimer);
        previewTimer = setTimeout(() => showPreview(c), 250);
      });
      area.addEventListener("mouseleave", softHide);
    }
  }

  // ---------- cards ----------

  function cardOf(link) {
    for (let el = link.parentElement; el && el !== document.body; el = el.parentElement) {
      const t = (el.dataset && el.dataset.testid) || "";
      const cls = typeof el.className === "string" ? el.className : "";
      if (ID_RE.test(t) || /item-block$/.test(t) || cls.includes("new-item-box__container")) return el;
      if (t === "grid-item") return el;
    }
    return null;
  }

  function decorate(card, id) {
    card.classList.add("vh-card");
    card.dataset.vhId = id;

    if (!card.querySelector(":scope > .vh-hide")) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "vh-hide";
      btn.title = "Masquer cette annonce";
      btn.innerHTML = eyeOff + "<span>Masquer</span>";
      btn.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        hidePreview();
        setHidden(card.dataset.vhId, true);
      });
      card.appendChild(btn);
    }

    if (!card.querySelector(":scope > .vh-veil")) {
      const veil = document.createElement("div");
      veil.className = "vh-veil";
      veil.innerHTML =
        '<span class="vh-label">Annonce masquée</span>' +
        '<button type="button" class="vh-show">' + eye + "<span>Démasquer</span></button>";
      veil.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.target.closest(".vh-show")) setHidden(card.dataset.vhId, false);
      });
      card.appendChild(veil);
    }

    addCarousel(card, id);
    card.classList.toggle("vh-hidden", Boolean(hidden[id]));
  }

  // ---------- item page ----------

  function paintItemPage() {
    const m = /^\/items\/(\d+)/.exec(location.pathname);
    let bar = document.querySelector(".vh-itembar");
    if (!m) {
      if (bar) bar.remove();
      return;
    }
    const anchor = document.querySelector('[data-testid="item-sidebar-price-container"]');
    if (!anchor) return;
    const id = m[1];
    if (!bar || bar.dataset.id !== id || bar.previousElementSibling !== anchor) {
      if (bar) bar.remove();
      bar = document.createElement("div");
      bar.className = "vh-itembar";
      bar.dataset.id = id;
      bar.innerHTML = '<span class="vh-itembar-label">Tu as masqué cette annonce</span><button type="button"></button>';
      bar.querySelector("button").addEventListener("click", () => setHidden(id, !hidden[id]));
      anchor.after(bar);
    }
    const on = Boolean(hidden[id]);
    if (bar.classList.contains("on") !== on || !bar.querySelector("button").innerHTML) {
      bar.classList.toggle("on", on);
      bar.querySelector("button").innerHTML = on
        ? eye + "<span>Démasquer cette annonce</span>"
        : eyeOff + "<span>Masquer cette annonce</span>";
    }
  }

  // ---------- main loop ----------

  function paintAll() {
    const seen = new Set();
    document.querySelectorAll('[data-testid^="product-item-id-"]').forEach((card) => {
      const m = ID_RE.exec(card.dataset.testid || "");
      if (m) {
        seen.add(card);
        decorate(card, m[1]);
      }
    });
    document.querySelectorAll('a[href*="/items/"]').forEach((a) => {
      const m = ITEM_RE.exec(a.getAttribute("href") || "");
      const card = m && cardOf(a);
      if (card && !seen.has(card) && !card.parentElement.closest(".vh-card")) {
        seen.add(card);
        decorate(card, m[1]);
      }
    });
    paintItemPage();
  }

  let queued = false;
  function schedule() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      paintAll();
    });
  }

  // Start after React hydration: touching server-rendered nodes earlier makes
  // React throw a hydration mismatch (#418) and rebuild the page.
  function start() {
    setTimeout(() => {
      paintAll();
      new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
    }, 1000);
  }

  chrome.storage.local.get({ hidden: {} }, (data) => {
    hidden = data.hidden || {};
    if (document.readyState === "complete") start();
    else addEventListener("load", start, { once: true });
  });

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && changes.hidden) {
      hidden = changes.hidden.newValue || {};
      paintAll();
    }
  });
})();
