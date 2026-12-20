// Adds a hide button to every Vinted listing card and greys out hidden ones.
// Hidden item ids live in chrome.storage.local under "hidden" as {id: timestamp}.
(() => {
  const CARD = '[data-testid^="product-item-id-"]';
  const ID_RE = /^product-item-id-(\d+)$/;
  let hidden = {};

  const eyeOff =
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"' +
    ' stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20' +
    'c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5' +
    ' 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><path d="M1 1l22 22"/></svg>';
  const eye =
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"' +
    ' stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8' +
    '-11-8z"/><circle cx="12" cy="12" r="3"/></svg>';

  function save() {
    chrome.storage.local.set({ hidden });
  }

  function setHidden(id, on) {
    if (on) hidden[id] = Date.now();
    else delete hidden[id];
    save();
    paintAll();
  }

  function decorate(card) {
    const m = ID_RE.exec(card.dataset.testid || "");
    if (!m) return;
    const id = m[1];
    card.classList.add("vh-card");

    let btn = card.querySelector(":scope > .vh-hide");
    if (!btn) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.className = "vh-hide";
      btn.title = "Masquer cette annonce";
      btn.innerHTML = eyeOff + "<span>Masquer</span>";
      btn.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        setHidden(id, true);
      });
      card.appendChild(btn);
    }

    let veil = card.querySelector(":scope > .vh-veil");
    if (!veil) {
      veil = document.createElement("div");
      veil.className = "vh-veil";
      veil.innerHTML =
        '<span class="vh-label">Annonce masquée</span>' +
        '<button type="button" class="vh-show">' + eye + "<span>Démasquer</span></button>";
      veil.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.target.closest(".vh-show")) setHidden(id, false);
      });
      card.appendChild(veil);
    }

    card.classList.toggle("vh-hidden", Boolean(hidden[id]));
  }

  function paintAll() {
    document.querySelectorAll(CARD).forEach(decorate);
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

  chrome.storage.local.get({ hidden: {} }, (data) => {
    hidden = data.hidden || {};
    paintAll();
    new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
  });

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && changes.hidden) {
      hidden = changes.hidden.newValue || {};
      paintAll();
    }
  });
})();
