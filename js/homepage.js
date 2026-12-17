/* Native homepage controls. No framework or external runtime is required. */
(() => {
  "use strict";

  const visitorMap = document.querySelector(".visitor-map[data-image-url]");
  if (visitorMap) {
    const imageUrl = new URL(visitorMap.dataset.imageUrl);
    // The counter caches its JPEG for a week. Reuse it for five minutes per browser.
    imageUrl.searchParams.set("v", Math.floor(Date.now() / 300_000));
    const dots = new Image(180, 90);
    dots.className = "visitor-map-dots";
    dots.alt = "";
    dots.referrerPolicy = "origin";
    dots.src = imageUrl.href;
    visitorMap.append(dots);
  }

  const themeSelect = document.getElementById("theme-select");
  const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
  const validTheme = value => ["0", "1", "2"].includes(value) ? value : "0";
  let themeMode = "0";
  try { themeMode = validTheme(localStorage.getItem("wcTheme")); } catch (_) {}
  const applyTheme = () => {
    const dark = themeMode === "1" || (themeMode === "2" && systemTheme.matches);
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    document.documentElement.style.colorScheme = dark ? "dark" : "light";
    if (themeSelect) themeSelect.value = themeMode;
  };
  applyTheme();
  if (themeSelect) {
    themeSelect.addEventListener("change", () => {
      themeMode = validTheme(themeSelect.value);
      try { localStorage.setItem("wcTheme", themeMode); } catch (_) {}
      applyTheme();
    });
  }
  systemTheme.addEventListener("change", () => {
    if (themeMode === "2") applyTheme();
  });
  window.addEventListener("storage", event => {
    if (event.key === "wcTheme") {
      themeMode = validTheme(event.newValue);
      applyTheme();
    }
  });

  const dialog = document.getElementById("citation-dialog");
  const title = document.getElementById("citation-title");
  const code = document.getElementById("citation-code");
  const copy = document.getElementById("copy-citation");
  const download = document.getElementById("download-citation");
  const status = document.getElementById("citation-status");
  if (!dialog || !title || !code || !copy || !download || !status) return;

  let revision = 0;
  let pending;
  let citation = "";
  const cancelRequest = () => {
    revision++;
    if (pending) pending.abort();
    pending = undefined;
  };
  const closeDialog = () => {
    cancelRequest();
    if (dialog.open) dialog.close();
  };

  document.querySelectorAll("button.js-cite-modal").forEach(button => {
    button.addEventListener("click", async () => {
      cancelRequest();
      const current = revision;
      const filename = button.dataset.filename;
      citation = "";
      title.textContent = button.dataset.title || "Cite this paper";
      code.textContent = "Loading citation…";
      status.textContent = "";
      copy.disabled = true;
      download.hidden = !filename;
      if (filename) download.href = filename;
      else download.removeAttribute("href");
      if (!dialog.open) dialog.showModal();
      if (!filename) {
        code.textContent = "Citation is unavailable for this paper.";
        return;
      }
      const controller = new AbortController();
      pending = controller;
      try {
        const response = await fetch(filename, {signal: controller.signal});
        if (!response.ok) throw new Error("Citation unavailable");
        const text = await response.text();
        if (current !== revision || !dialog.open) return;
        citation = text.trim();
        if (!citation) throw new Error("Empty citation");
        code.textContent = citation;
        copy.disabled = false;
      } catch (error) {
        if (current !== revision || !dialog.open || error.name === "AbortError") return;
        code.textContent = "The citation could not load. Please try again or download the BibTeX file.";
      } finally {
        if (pending === controller) pending = undefined;
      }
    });
  });

  copy.addEventListener("click", async () => {
    if (!citation || !dialog.open) return;
    const current = revision;
    const text = citation;
    status.textContent = "";
    try {
      await navigator.clipboard.writeText(text);
      if (current === revision && dialog.open) status.textContent = "BibTeX copied.";
    } catch (_) {
      if (current !== revision || !dialog.open) return;
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(code);
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = "BibTeX selected. Press Ctrl+C or Command+C to copy.";
    }
  });

  document.querySelectorAll("button[data-close-dialog='citation-dialog']").forEach(button => {
    button.addEventListener("click", closeDialog);
  });
  dialog.addEventListener("cancel", cancelRequest);
  dialog.addEventListener("close", () => {
    if (!dialog.open) cancelRequest();
  });
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) closeDialog();
  });
})();
