/* ============================================================
   Add page — create a new lexical definition via the API.
   ============================================================ */
(function () {
  "use strict";

  var L = window.Lexicon;
  var META = L.CATEGORY_META;

  var form = document.getElementById("add-form");
  var lexemeInput = document.getElementById("f-lexeme");
  var categorySelect = document.getElementById("f-cat");
  var exampleInput = document.getElementById("f-example");
  var note = document.getElementById("form-note");
  var btn = document.getElementById("btn-add");

  var previewLexeme = document.getElementById("preview-lexeme");
  var previewBadge = document.getElementById("preview-badge");
  var previewCat = document.getElementById("preview-cat");

  var ADD_ICON =
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>';

  /* ---------- populate category select ---------- */
  Object.keys(META).forEach(function (key) {
    var opt = document.createElement("option");
    opt.value = key;
    opt.textContent = META[key].label;
    categorySelect.appendChild(opt);
  });
  categorySelect.value = "KEYWORD";

  /* ---------- preview ---------- */
  function paintPreview() {
    var meta = L.categoryMeta(categorySelect.value);
    var value = lexemeInput.value.trim();
    previewLexeme.textContent = value || "lexeme";
    previewLexeme.style.opacity = value ? "1" : "0.55";
    previewCat.textContent = meta.label;
    previewBadge.style.setProperty("--badge-fg", meta.fg);
    previewBadge.style.setProperty("--badge-bg", meta.bg);
    previewBadge.style.setProperty("--badge-line", meta.line);
    previewBadge.style.setProperty("--badge-dot", meta.dot);
  }

  lexemeInput.addEventListener("input", paintPreview);
  categorySelect.addEventListener("change", paintPreview);
  paintPreview();

  /* ---------- note helpers ---------- */
  function setNote(message, kind) {
    note.className = "form-note" + (kind ? " is-" + kind : "");
    note.textContent = "";
    if (message) note.innerHTML = message;
  }

  function lock(locked) {
    btn.disabled = locked;
    btn.innerHTML = locked
      ? '<span class="spinner" aria-hidden="true"></span> Saving\u2026'
      : ADD_ICON + " Save definition";
  }

  /* ---------- connection check ---------- */
  L.fetchDefinitions()
    .then(function (list) {
      L.setStatus(true, "Connected \u00b7 " + list.length + " definitions");
    })
    .catch(function () {
      L.setStatus(false, "API: not connected");
    });

  /* ---------- submit ---------- */
  form.addEventListener("submit", async function (e) {
    e.preventDefault();

    var lexeme = lexemeInput.value.trim();
    var category = categorySelect.value;
    var exampleRaw = exampleInput.value.trim();

    if (!lexeme) {
      setNote("Please enter a lexeme.", "err");
      lexemeInput.focus();
      return;
    }
    if (!META[category]) {
      setNote("Please choose a category.", "err");
      categorySelect.focus();
      return;
    }

    lock(true);
    setNote("Saving definition\u2026", "");

    try {
      await L.addDefinition({
        lexeme: lexeme,
        category: category,
        example: exampleRaw ? exampleRaw : null,
      });

      L.setStatus(true, "Connected");
      setNote(
        'Saved <strong>' + L.escapeHtml(lexeme) + "</strong> as " +
        L.categoryMeta(category).label.toLowerCase() +
        '. <a href="index.html">View in catalog \u2192</a>',
        "ok"
      );

      form.reset();
      categorySelect.value = "KEYWORD";
      paintPreview();
      lexemeInput.focus();
    } catch (err) {
      setNote(L.escapeHtml(err.message || "Could not save the definition."), "err");
    } finally {
      lock(false);
    }
  });
})();
