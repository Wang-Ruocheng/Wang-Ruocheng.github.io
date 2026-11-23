/* Search the current static index inside a native, keyboard-accessible dialog. */
(() => {
  "use strict";
  const dialog = document.getElementById("search-dialog");
  const input = document.getElementById("search-query");
  const results = document.getElementById("search-hits");
  if (!dialog || !input || !results) return;
  results.setAttribute("aria-live", "polite");

  let records;
  let timer;
  let revision = 0;
  const normalize = value => String(value || "").toLocaleLowerCase().trim();
  const index = () => records || (records = fetch("/index.json", {cache: "no-store"})
    .then(response => {
      if (!response.ok) throw new Error("Search unavailable");
      return response.json();
    }).catch(error => { records = undefined; throw error; }));
  const updateQuery = query => {
    const url = new URL(window.location.href);
    if (query) url.searchParams.set("q", query);
    else url.searchParams.delete("q");
    history.replaceState(null, "", url);
  };
  const clearPending = () => {
    clearTimeout(timer);
    revision++;
  };
  const closeDialog = () => {
    clearPending();
    updateQuery("");
    if (dialog.open) dialog.close();
  };

  const show = async () => {
    const current = ++revision;
    const query = input.value.trim();
    results.replaceChildren();
    updateQuery(query);
    if (!query || !dialog.open) return;
    results.textContent = "Searching…";
    const terms = normalize(query).split(/\s+/);
    try {
      const all = await index();
      if (current !== revision || !dialog.open || input.value.trim() !== query) return;
      const matches = all.map(record => {
        const title = normalize(record.title);
        const text = normalize([record.title, record.summary, record.content,
          ...(record.authors || []), ...(record.tags || [])].join(" "));
        return {record, match: terms.every(term => text.includes(term)),
          score: terms.reduce((score, term) => score + (title.includes(term) ? 1 : 0), 0)};
      }).filter(item => item.match).sort((a, b) => b.score - a.score);
      results.replaceChildren();
      const heading = document.createElement("h3");
      heading.textContent = matches.length ? `${matches.length} results found` : "No results found";
      results.append(heading);
      for (const {record} of matches) {
        const article = document.createElement("article");
        article.className = "search-hit";
        const title = document.createElement("div");
        title.className = "search-hit-name";
        const link = document.createElement("a");
        link.href = record.relpermalink;
        link.textContent = record.title;
        title.append(link);
        const summary = document.createElement("p");
        summary.className = "search-hit-description";
        summary.textContent = record.summary || "";
        article.append(title, summary);
        results.append(article);
      }
    } catch (_) {
      if (current === revision && dialog.open && input.value.trim() === query) {
        results.textContent = "Search could not load. Please try again.";
      }
    }
  };
  const openDialog = () => {
    if (!dialog.open) dialog.showModal();
    input.focus({preventScroll: true});
    if (input.value.trim()) show();
  };

  document.querySelectorAll("button[data-open-search]").forEach(button => {
    button.addEventListener("click", openDialog);
  });
  document.querySelectorAll("button[data-close-dialog='search-dialog']").forEach(button => {
    button.addEventListener("click", closeDialog);
  });
  dialog.addEventListener("cancel", () => {
    clearPending();
    updateQuery("");
  });
  dialog.addEventListener("close", () => {
    if (!dialog.open) {
      clearPending();
      updateQuery("");
    }
  });
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) closeDialog();
  });
  results.addEventListener("click", event => {
    const link = event.target?.closest?.("a");
    if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const target = new URL(link.href, window.location.href);
    if (target.origin === location.origin && target.pathname === location.pathname && target.hash) closeDialog();
  });
  input.addEventListener("input", () => {
    clearPending();
    timer = setTimeout(show, 120);
  });
  input.addEventListener("keydown", event => {
    if (event.key === "Enter") {
      event.preventDefault();
      clearTimeout(timer);
      show();
    }
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "/" || event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    const target = event.target;
    if (target?.isContentEditable || target?.closest?.("input, textarea, select, [contenteditable]")) return;
    if (document.querySelector("dialog[open]") && !dialog.open) return;
    event.preventDefault();
    openDialog();
  });
  const initial = new URL(window.location.href).searchParams.get("q");
  if (initial) {
    input.value = initial;
    openDialog();
  }
})();
