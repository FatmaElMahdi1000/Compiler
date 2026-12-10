/* ============================================================
   Mini Compiler — Lexical Studio
   Shared API helpers. Standalone; only talks to the HTTP API.
   ============================================================ */
(function () {
  "use strict";

  var API_BASE =
    window.location.protocol === "file:" ? "http://localhost:3002" : "";

  var ENDPOINTS = {
    list: "/api/v1/definition/all-definitions",
    add: "/api/v1/definition/add",
  };

  /* Presentation metadata for every category in the domain enum. */
  var CATEGORY_META = {
    KEYWORD:             { label: "Keyword",    fg: "#4f714c", bg: "#eef4ed", line: "#d8e6d6", dot: "#7a9a76" },
    IDENTIFIER:          { label: "Identifier", fg: "#4e6a86", bg: "#eff4f8", line: "#dce6ef", dot: "#7fa0bf" },
    INTEGER_LITERAL:     { label: "Integer",    fg: "#8a6532", bg: "#fbf5ea", line: "#f0e4c8", dot: "#d2a76a" },
    FLOAT_LITERAL:       { label: "Float",      fg: "#8a6532", bg: "#fbf5ea", line: "#f0e4c8", dot: "#d2a76a" },
    STRING_LITERAL:      { label: "String",     fg: "#9a5f4a", bg: "#fbf1ed", line: "#f2e0d8", dot: "#cb907a" },
    ARITHMETIC_OPERATOR: { label: "Arithmetic", fg: "#8a6532", bg: "#fbf5ea", line: "#f0e4c8", dot: "#d2a76a" },
    RELATIONAL_OPERATOR: { label: "Relational", fg: "#5a7590", bg: "#f0f5f9", line: "#dee8f0", dot: "#7fa0bf" },
    LOGICAL_OPERATOR:    { label: "Logical",    fg: "#6a5f8f", bg: "#f3f1fa", line: "#e4e0f2", dot: "#948ac4" },
    ASSIGNMENT_OPERATOR: { label: "Assignment", fg: "#9a5f4a", bg: "#fbf1ed", line: "#f2e0d8", dot: "#cb907a" },
    SEPARATOR:           { label: "Separator",  fg: "#6a6862", bg: "#f5f4f1", line: "#e6e4df", dot: "#a7a39b" },
    DELIMITER:           { label: "Delimiter",  fg: "#6a6862", bg: "#f5f4f1", line: "#e6e4df", dot: "#a7a39b" },
    COMMENT:             { label: "Comment",    fg: "#5f7a5e", bg: "#eef4ed", line: "#d8e6d6", dot: "#8fae8b" },
  };

  var FALLBACK = { label: "Other", fg: "#6a6862", bg: "#f5f4f1", line: "#e6e4df", dot: "#a7a39b" };

  function categoryMeta(category) {
    return CATEGORY_META[category] || {
      label: prettyCategory(category),
      fg: FALLBACK.fg, bg: FALLBACK.bg, line: FALLBACK.line, dot: FALLBACK.dot,
    };
  }

  function prettyCategory(category) {
    if (!category) return FALLBACK.label;
    return String(category)
      .toLowerCase()
      .split("_")
      .map(function (w) { return w.charAt(0).toUpperCase() + w.slice(1); })
      .join(" ");
  }

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function setStatus(ok, text) {
    document.querySelectorAll("#live-dot, #footer-dot").forEach(function (dot) {
      dot.classList.toggle("is-ok", ok === true);
      dot.classList.toggle("is-err", ok === false);
    });
    var live = document.getElementById("live-text");
    if (live) live.textContent = text;
    var footer = document.getElementById("footer-text");
    if (footer) footer.textContent = text;
  }

  function messageFrom(data, status) {
    if (data && typeof data === "object") {
      if (typeof data.message === "string" && data.message) return data.message;
      if (typeof data.error === "string" && data.error) {
        var issues = Array.isArray(data.details)
          ? data.details.map(function (i) { return i && i.message ? i.message : ""; }).filter(Boolean).join("; ")
          : "";
        return issues ? data.error + " — " + issues : data.error;
      }
    }
    return "Request failed (" + status + ")";
  }

  async function fetchDefinitions() {
    var res = await fetch(API_BASE + ENDPOINTS.list, {
      headers: { Accept: "application/json" },
      cache: "no-store",
    });
    var data = await res.json().catch(function () { return null; });
    if (!res.ok) throw new Error(messageFrom(data, res.status));

    var list = data && (data.allDefinitions || data.definitions || null);
    if (!Array.isArray(list)) {
      if (Array.isArray(data)) list = data;
      else throw new Error("The server returned an unexpected response shape.");
    }
    return list;
  }

  async function addDefinition(payload) {
    var res = await fetch(API_BASE + ENDPOINTS.add, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
    });
    var data = await res.json().catch(function () { return null; });
    if (!res.ok) throw new Error(messageFrom(data, res.status));
    return data || {};
  }

  window.Lexicon = {
    API_BASE: API_BASE,
    ENDPOINTS: ENDPOINTS,
    CATEGORY_META: CATEGORY_META,
    categoryMeta: categoryMeta,
    prettyCategory: prettyCategory,
    escapeHtml: escapeHtml,
    setStatus: setStatus,
    fetchDefinitions: fetchDefinitions,
    addDefinition: addDefinition,
  };
})();
