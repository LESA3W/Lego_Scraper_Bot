// Shows how many listings are hidden and lets the user clear the list (two clicks).
const count = document.getElementById("count");
const reset = document.getElementById("reset");

function paint(hidden) {
  const n = Object.keys(hidden || {}).length;
  count.textContent = n;
  reset.disabled = n === 0;
}

chrome.storage.local.get({ hidden: {} }, (d) => paint(d.hidden));

reset.addEventListener("click", () => {
  if (!reset.classList.contains("confirm")) {
    reset.classList.add("confirm");
    reset.textContent = "Sûr ? Clique encore";
    return;
  }
  chrome.storage.local.set({ hidden: {} }, () => {
    paint({});
    reset.classList.remove("confirm");
    reset.textContent = "Tout démasquer";
  });
});
