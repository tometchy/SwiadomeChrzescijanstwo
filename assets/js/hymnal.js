(() => {
  "use strict";
  const input = document.getElementById("hymnal-search");
  const list = document.getElementById("hymnal-list");
  if (!input || !list) return;
  const count = document.getElementById("hymnal-count");
  const empty = document.getElementById("hymnal-empty");
  const quick = input.closest(".hymnal-quick-search");
  const normalize = s => String(s || "").toLocaleLowerCase("pl")
    .normalize("NFKD").replace(/\p{M}/gu, "").replace(/ł/g, "l")
    .replace(/[^\p{L}\p{N}]+/gu, " ").replace(/\s+/g, " ").trim();
  const readEntries = () => [...list.querySelectorAll("[data-hymnal-item]")]
    .map(element => ({ element, text: normalize(element.dataset.search), number: element.dataset.number }));
  let entries = readEntries();
  let pending;
  const filter = () => {
    const query = normalize(input.value);
    const terms = query.split(" ").filter(Boolean);
    if (quick && !terms.length) {
      list.hidden = true;
      if (count) count.textContent = "";
      if (empty) empty.hidden = true;
      return;
    }
    let visible = 0;
    entries.forEach(({element, text, number}) => {
      const match = /^\d+$/.test(query)
        ? Number(number) === Number(query)
        : terms.every(term => text.includes(term) || number === term);
      element.hidden = !match;
      if (match) visible++;
    });
    list.hidden = visible === 0;
    if (count) count.textContent = visible + " / " + entries.length + " pieśni";
    if (empty) empty.hidden = visible > 0;
  };
  const loadEntries = async () => {
    const url = new URL(quick.action);
    url.hash = "";
    const response = await fetch(url);
    if (!response.ok) throw new Error("Hymnal index unavailable");
    const doc = new DOMParser().parseFromString(await response.text(), "text/html");
    const source = doc.getElementById("hymnal-list");
    if (!source || !source.querySelector("[data-hymnal-item]")) throw new Error("Hymnal index empty");
    // Use the existing Jekyll-generated index, not a second copy of all lyrics on every song page.
    list.replaceChildren(...[...source.children].map(item => document.importNode(item, true)));
    entries = readEntries();
  };
  const search = async () => {
    if (!quick || entries.length || !normalize(input.value)) {
      filter();
      return;
    }
    if (count) count.textContent = "Wczytywanie pieśni…";
    try {
      if (!pending) pending = loadEntries();
      await pending;
      filter();
    } catch {
      pending = undefined;
      if (count && normalize(input.value)) count.textContent = "Nie udało się wczytać wyników. Użyj przycisku Szukaj, aby otworzyć pełną listę.";
    }
  };
  input.addEventListener("input", search);
  if (quick) {
    quick.addEventListener("submit", event => {
      if (!entries.length || !normalize(input.value)) return;
      event.preventDefault();
      filter();
      list.querySelector("li:not([hidden]) a")?.focus();
    });
  } else {
    const query = new URLSearchParams(location.search).get("q");
    if (query !== null) input.value = query;
  }
  search();
})();
