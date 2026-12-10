/* ============================================================
   Catalog page — load, filter and render lexical definitions.
   ============================================================ */
(function () {
  "use strict";

  var L = window.Lexicon;
  var state = { all: [], category: "ALL", query: "" };

  var ORDER = [
    "KEYWORD", "IDENTIFIER", "INTEGER_LITERAL", "FLOAT_LITERAL", "STRING_LITERAL",
    "ARITHMETIC_OPERATOR", "RELATIONAL_OPERATOR", "LOGICAL_OPERATOR",
    "ASSIGNMENT_OPERATOR", "SEPARATOR", "DELIMITER", "COMMENT",
  ];

  var el = {
    tbody: document.getElementById("tbody"),
    q: document.getElementById("q"),
    filters: document.getElementById("filters"),
    total: document.getElementById("stat-total"),
    showing: document.getElementById("stat-showing"),
    showingFoot: document.getElementById("stat-showing-foot"),
    cats: document.getElementById("stat-cats"),
    panelTag: document.getElementById("panel-tag"),
    tableFoot: document.getElementById("table-foot"),
    refresh: document.getElementById("btn-refresh"),
  };

  function rank(category) {
    var i = ORDER.indexOf(category);
    return i === -1 ? ORDER.length : i;
  }

  function categoriesPresent() {
    var seen = {};
    state.all.forEach(function (d) {
      if (d && d.category && !seen[d.category]) seen[d.category] = true;
    });
    return Object.keys(seen).sort(function (a, b) {
      var diff = rank(a) - rank(b);
      return diff !== 0 ? diff : a.localeCompare(b);
    });
  }

  function filteredRows() {
    var q = state.query.trim().toLowerCase();
    return state.all
      .filter(function (d) {
        if (!d) return false;
        if (state.category !== "ALL" && d.category !== state.category) return false;
        if (!q) return true;
        var hay = [d.lexeme, d.category, L.categoryMeta(d.category).label, d.example]
          .filter(Boolean).join(" ").toLowerCase();
        return hay.indexOf(q) !== -1;
      })
      .sort(function (a, b) {
        var diff = rank(a.category) - rank(b.category);
        if (diff !== 0) return diff;
        return String(a.lexeme).localeCompare(String(b.lexeme), undefined, { numeric: true });
      });
  }

  function pillMarkup(category, label, count, active) {
    var meta = category === "ALL"
      ? { dot: "linear-gradient(135deg,#c47a5a,#5f7a5e)" }
      : L.categoryMeta(category);
    var dotStyle = category === "ALL"
      ? "background:linear-gradient(135deg,#c47a5a,#5f7a5e)"
      : "background:" + meta.dot;
    return '<button type="button" class="filter-pill' + (active ? " is-active" : "") +
      '" data-cat="' + L.escapeHtml(category) + '">' +
      '<span class="pill-dot" style="' + dotStyle + '"></span>' +
      '<span>' + L.escapeHtml(label) + '</span>' +
      '<span class="pill-count">' + count + '</span>' +
      "</button>";
  }

  function buildFilters() {
    var cats = categoriesPresent();
    var counts = {};
    state.all.forEach(function (d) {
      if (d && d.category) counts[d.category] = (counts[d.category] || 0) + 1;
    });
    if (cats.indexOf(state.category) === -1) state.category = "ALL";

    var html = pillMarkup("ALL", "All", state.all.length, state.category === "ALL");
    html += cats.map(function (c) {
      return pillMarkup(c, L.categoryMeta(c).label, counts[c] || 0, state.category === c);
    }).join("");
    el.filters.innerHTML = html;
  }

  function badge(category) {
    var m = L.categoryMeta(category);
    return '<span class="cat-badge" style="--badge-fg:' + m.fg + ";--badge-bg:" + m.bg +
      ";--badge-line:" + m.line + ";--badge-dot:" + m.dot + '">' +
      '<span class="pill-dot"></span>' + L.escapeHtml(m.label) + "</span>";
  }

  function render() {
    var rows = filteredRows();
    var cats = categoriesPresent();

    el.total.textContent = String(state.all.length);
    el.total.setAttribute("data-state", "ready");
    el.showing.textContent = String(rows.length);
    el.showing.setAttribute("data-state", "ready");
    el.cats.textContent = String(cats.length);
    el.cats.setAttribute("data-state", "ready");
    el.panelTag.textContent = cats.length + (cats.length === 1 ? " category" : " categories");

    if (rows.length === 0) {
      if (state.all.length === 0) {
        el.tbody.innerHTML =
          '<tr class="empty-row"><td colspan="3"><div class="empty-state">' +
          '<div><span class="empty-title">No definitions yet</span>' +
          '<span class="empty-hint">Add the first lexeme to start the catalog.</span></div>' +
          "</div></td></tr>";
        el.tableFoot.textContent = "";
      } else {
        el.tbody.innerHTML =
          '<tr class="empty-row"><td colspan="3"><div class="empty-state">' +
          '<div><span class="empty-title">No matches</span>' +
          '<span class="empty-hint">Try a different search term or category.</span></div>' +
          "</div></td></tr>";
        el.tableFoot.textContent = "0 of " + state.all.length + " definitions";
      }
      return;
    }

    el.tbody.innerHTML = rows.map(function (d) {
      var example = d.example
        ? "<code>" + L.escapeHtml(d.example) + "</code>"
        : '<span class="muted">&mdash;</span>';
      return "<tr>" +
        '<td><span class="lexeme">' + L.escapeHtml(d.lexeme) + "</span></td>" +
        "<td>" + badge(d.category) + "</td>" +
        '<td class="example">' + example + "</td>" +
        "</tr>";
    }).join("");

    var scope = state.category === "ALL"
      ? "all categories"
      : L.categoryMeta(state.category).label.toLowerCase();
    el.tableFoot.textContent = "Showing " + rows.length + " of " + state.all.length +
      " definitions \u00b7 " + scope;
    el.showingFoot.textContent = state.category === "ALL" && !state.query.trim()
      ? "after filters"
      : "matching filters";
  }

  function errorState(err) {
    el.tbody.innerHTML =
      '<tr class="empty-row"><td colspan="3"><div class="empty-state is-error">' +
      "<div><span class=\"empty-title\">Could not load definitions</span>" +
      '<span class="empty-hint">' + L.escapeHtml(err.message || "Check the server and database.") + "</span></div>" +
      "</div></td></tr>";
    el.total.textContent = "\u2014";
    el.showing.textContent = "\u2014";
    el.cats.textContent = "\u2014";
    el.panelTag.textContent = "offline";
    el.tableFoot.textContent = "Make sure the Next dev server is running and the database is up.";
  }

  async function load() {
    el.tbody.innerHTML =
      '<tr class="empty-row"><td colspan="3"><div class="empty-state">' +
      '<span class="spinner" aria-hidden="true"></span>Loading definitions\u2026</div></td></tr>';
    el.tableFoot.textContent = "";
    try {
      var list = await L.fetchDefinitions();
      state.all = list;
      L.setStatus(true, "Connected \u00b7 " + list.length + " definitions");
      buildFilters();
      render();
    } catch (err) {
      state.all = [];
      L.setStatus(false, "API: not connected");
      el.filters.innerHTML = '<span class="filter-placeholder">Filters unavailable</span>';
      errorState(err);
      if (window.console && console.error) console.error(err);
    }
  }

  /* ---------- events ---------- */
  el.q.addEventListener("input", function (e) {
    state.query = e.target.value;
    render();
  });

  el.filters.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-cat]");
    if (!btn) return;
    state.category = btn.getAttribute("data-cat") || "ALL";
    buildFilters();
    render();
  });

  el.refresh.addEventListener("click", load);

  load();
})();
