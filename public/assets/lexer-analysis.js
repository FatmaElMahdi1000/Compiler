/* ============================================================
   Mini Compiler — Lexer Analysis
   Handles communication with /api/v1/lexer POST endpoint
   ============================================================ */
(function () {
  "use strict";

  var API_BASE =
    window.location.protocol === "file:" ? "http://localhost:3002" : "";

  var el = {
    code: document.getElementById("lexer-code"),
    submit: document.getElementById("lexer-submit"),
    q: document.getElementById("lexer-q"),
    status: document.getElementById("lexer-status-text"),
    empty: document.getElementById("lexer-empty"),
    table: document.getElementById("lexer-table"),
    tokenBody: document.getElementById("lexer-token-body"),
    errorBody: document.getElementById("lexer-error-body"),
    symbolsBody: document.getElementById("lexer-symbol-body"),
  };

  var CATEGORY_NAMES = {
    KEYWORD: "Keyword",
    IDENTIFIER: "Identifier",
    INTEGER_LITERAL: "Integer literal",
    FLOAT_LITERAL: "Float literal",
    STRING_LITERAL: "String literal",
    ARITHMETIC_OPERATOR: "Arithmetic operator",
    RELATIONAL_OPERATOR: "Relational operator",
    ASSIGNMENT_OPERATOR: "Assignment operator",
    SEPARATOR: "Separator",
    DELIMITER: "Delimiter",
    STRING_LITERAL: "String literal",
    UNRECOGNIZED: "Unrecognized lexeme",
  };

  function formatCategory(category) {
    return CATEGORY_NAMES[category] || category;
  }

  function escapeHtml(text) {
    return String(text == null ? "" : text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showEmpty() {
    el.empty.style.display = "block";
    el.table.style.display = "none";
  }

  function showResults() {
    el.empty.style.display = "none";
    el.table.style.display = "block";
  }

  function setStatus(msg, isError) {
    var statusEl = el.status;
    statusEl.textContent = msg;
    statusEl.style.color = isError ? "#c47a6a" : "#5f7a5e";
  }

  function renderTokens(tokens) {
    if (!tokens || tokens.length === 0) {
      el.tokenBody.innerHTML = "<tr><td colspan='3' style='text-align: center; padding: 20px; color: var(--ink-muted);'>No tokens found</td></tr>";
      return;
    }

    el.tokenBody.innerHTML = tokens.map(function (t) {
      var cat = formatCategory(t.category);
      return "<tr>" +
        '<td><span class="lexeme">' + escapeHtml(t.lexeme) + "</span></td>" +
        '<td><span class="cat-badge" style="--badge-fg:#6a6862;--badge-bg:#f5f4f1;--badge-line:#e6e4df;--badge-dot:#a7a39b"><span class="pill-dot"></span>' + escapeHtml(cat) + "</span></td>" +
        '<td><code>' + escapeHtml(t.lexeme) + "</code></td>" +
        "</tr>";
    }).join("");
  }

  function renderErrors(errors) {
    if (!errors || errors.length === 0) {
      el.errorBody.innerHTML = "<tr><td colspan='3' style='text-align: center; padding: 20px; color: var(--ink-muted);'>No errors</td></tr>";
      return;
    }

    el.errorBody.innerHTML = errors.map(function (e) {
      return "<tr>" +
        '<td><span class="lexeme" style="color:#c47a6a;">' + escapeHtml(e.lexeme || "") + "</span></td>" +
        '<td colspan="2"><strong>' + escapeHtml(e.message) + "</strong></td>" +
        "</tr>";
    }).join("");
  }

  function renderSymbols(symbols) {
    if (!symbols || symbols.length === 0) {
      el.symbolsBody.innerHTML = "<p style='margin: 0; color: var(--ink-muted);'>No identifiers found</p>";
      return;
    }

    el.symbolsBody.innerHTML = symbols.map(function (s) {
      return '<span class="lexeme" style="background:#f0efe9; margin: 2px; padding: 2px 6px; border-radius: 4; font-family: monospace;">' + escapeHtml(s.name) + "</span>";
    }).join(" ");
  }

  function analyzeCode() {
    var code = el.code.value.trim();
    if (!code) {
      setStatus("Please enter source code first", false);
      showEmpty();
      return;
    }

    setStatus("Analyzing...", false);
    showResults();

    fetch(API_BASE + "/api/v1/lexer", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ sourceCode: code }),
    })
      .then(function (response) {
        return response.json();
      })
      .then(function (data) {
        if (data.error) {
          setStatus(data.error.message || "Analysis failed", true);
          showEmpty();
          return;
        }

        setStatus("Analysis complete · " + data.result.tokens.length + " tokens, " + data.result.errors.length + " errors", false);
        renderTokens(data.result.tokens);
        renderErrors(data.result.errors);
        renderSymbols(data.result.symbols);
      })
      .catch(function (err) {
        setStatus("Error connecting to API", true);
        showEmpty();
        console.error(err);
      });
  }

  // Events
  el.submit.addEventListener("click", analyzeCode);

  el.code.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      analyzeCode();
    }
  });

  // Initial state
  showEmpty();
})();
