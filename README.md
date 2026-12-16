# Mini Compiler — Front-End Compiler Simulator

A multi-phase compiler simulator for a defined subset of **C**, implemented in
TypeScript with Next.js. Source code flows through three phases as a pipeline:

```
Source Code ──► Phase 1: Lexical Analysis (Scanner)
            ──► Phase 2: Syntax Analysis (Parser — consumes scanner tokens)
            ──► Phase 3: Semantic Analysis (consumes scanner tokens)
```

The simple web frontend (`public/index.html`) runs all three phases in that order
and displays each phase's output separately: tokens + symbol table + lexical errors,
derivation steps + syntax errors, and semantic errors + semantic symbol table.

---

## Phases

### Phase 1: Lexical Analysis (Lexer / Scanner)

- **Entry point:** `POST /api/v1/lexer` → `LexerService.scan()` → `lexerImpl.scan()`
  (`src/modules/lexer/infrastructure/lexer-drizzle-Repo.ts`).
- Regex-based tokenization producing `{ tokens, errors, symbols }`, where each token
  carries `{ lexeme, category, line, column }` and errors carry
  `{ message, lexeme, line, column }` (e.g. unterminated comment/string,
  invalid numeric literal, `Unrecognized lexeme: @`).
- Categories come first from the **DB lexical definitions**
  (`lexical_definitions` table, loaded by the route via
  `createDefinitionService().getDefinitions()`), with built-in fallback rules for
  common C keywords/operators/delimiters when a lexeme is not in the DB
  (or the DB is unavailable — the route falls back to an empty definitions list).
- Results are cached in the `"Scanner_Result"` table: `scan()` first checks for a
  cached result (best-effort; DB errors are swallowed and scanning continues), and
  `LexerService.scan()` then calls the implemented `lexerImpl.saveScan()` in the
  Drizzle repo to persist new results. See [LEXER_ANALYSIS.md](LEXER_ANALYSIS.md)
  for the full lexer design, including known quirks in the current code.

### Phase 2: Syntax Analysis (Parser)

- **Entry point:** `POST /api/v1/parser`. The request **must** pass the
  **scanner token stream** (`{ tokens }`) produced by the lexer; the parser
  consumes it via `ParserService.parseTokens()` →
  `parserDrizzleRepo.parseTokens()` (`src/modules/parser/infrastructure/parser-Drizzle-Repo.ts`).
  The parser contains **no tokenizer of its own** — sending only
  `{ sourceCode }` returns `400` ("tokens array is required").
- Recursive-descent (LL-style) parser implementing the documented CFG; it emits
  left-most-derivation-style steps (`derivation[]`) and syntax errors with
  line/column and the unexpected token. Response: `{ valid, errors, derivation }`.
  **No parse tree is produced.**
- Supported statements: declarations (`int`/`float`/`double`/`char`, optional
  initializer), assignments, arithmetic expressions with precedence
  (`* / %` above `+ -`) and parentheses, `if`/`else`, `while`, `for`
  (declaration or assignment init, condition, update), and `{ … }` blocks.

### Phase 3: Semantic Analysis

- **Entry point:** `POST /api/v1/semantic` with `{ tokens }` (scanner tokens) →
  `SemanticService.analyze()` (`src/modules/semantic/application/semantic-service.ts`).
  Response: `{ valid, errors, symbolTable }`.
- Builds a symbol table from declarations (`var`/`int`/`float`/`double`/`char`;
  `var` defaults to type `integer`). **Scope is always `global`** — there is no
  nested-block scoping in the current code.
- Error categories actually emitted by the service:

  | Category | Rule |
  |----------|------|
  | `undeclared_variable` | Identifier used without a prior declaration |
  | `duplicate_declaration` | Same identifier declared twice |
  | `type_incompatibility` | Boolean literal (`true`/`false`) used as an operand of `+ - * /` |
  | `invalid_condition` | `if`/`while` condition without a relational operator; for `for`, the middle condition part is checked (an empty condition is allowed) |

  Each error includes `message`, `line`, optionally `identifier` and `hint`.

### Lexical Definitions (supporting module)

- CRUD over the `lexical_definitions` table via `src/modules/lexicaldefinitions/`
  (used by the lexer route and the add-definition page).
- Valid categories are the `categories` Zod enum: `KEYWORD`, `IDENTIFIER`,
  `INTEGER_LITERAL`, `FLOAT_LITERAL`, `STRING_LITERAL`, `ARITHMETIC_OPERATOR`,
  `RELATIONAL_OPERATOR`, `LOGICAL_OPERATOR`, `ASSIGNMENT_OPERATOR`, `SEPARATOR`,
  `DELIMITER`, `COMMENT`. The number of rows depends on the DB seed/migrations —
  it is not hard-coded in the scanner (fallback rules cover common C tokens).

---

## Supported C Subset

Types `int`, `float`, `double`, `char`; declarations with optional initialization;
identifiers; integer/float constants; arithmetic `+ - * / %`; assignment `=`;
relational `== != < > <= >=`; parentheses; `if`/`else`; `while`; `for`;
`{ }` blocks; `;` terminators; `//` and `/* */` comments; string literals
(lexed, not interpreted). Function definitions/calls and `return` statements are
**not** parsed as statements by the current parser.

---

## API Endpoints

| Endpoint | Method | Request | Response |
|----------|--------|---------|----------|
| `/api/v1/lexer` | POST | `{ "sourceCode": string }` | `{ success, result: { tokens, errors, symbols } }` (400 if `sourceCode` missing) |
| `/api/v1/parser` | POST | `{ "tokens": [...] }` (scanner tokens, required) | `{ success, result: { valid, errors, derivation } }` (400 if `tokens` is not an array) |
| `/api/v1/semantic` | POST | `{ "tokens": [...] }` | `{ success, result: { valid, errors, symbolTable } }` (400 if `tokens` is not an array) |
| `/api/v1/definition/all-definitions` | GET | — | `{ allDefinitions }` from the DB |
| `/api/v1/definition/add` | POST | `{ lexeme, category, example? }` (Zod-validated) | `{ message }` (400 on invalid body) |
| `/api/v1/definition/remove?id=<id>` | DELETE | query param `id` | `{ message }` (404 if not found) |

Example (parser consuming scanner tokens — the pipeline path used by the frontend):

```bash
# 1) Lex
curl -X POST http://localhost:3002/api/v1/lexer \
  -H "Content-Type: application/json" \
  -d '{"sourceCode":"int x;\nx = 5;\nif (x > 0) { x = x + 1; }"}'

# 2) Parse the tokens returned above
curl -X POST http://localhost:3002/api/v1/parser \
  -H "Content-Type: application/json" \
  -d '{"tokens":[ {"lexeme":"int","category":"KEYWORD","line":1,"column":1}, ... ]}'

# 3) Check semantics on the same tokens
curl -X POST http://localhost:3002/api/v1/semantic \
  -H "Content-Type: application/json" \
  -d '{"tokens":[ ... ]}'
```

A ready-made collection is included: `Mini_Compiler.postman_collection.json`.

---

## Running the Project

Prerequisites: Node.js + npm. PostgreSQL is used for lexical definitions and
scan caching (`DATABASE_URL` in `.env`, see `src/shared/config/env.ts`); the
lexer/parser/semantic pipeline still works without the DB via fallback rules,
but the definition endpoints require it.

```bash
npm install

# Optional: start PostgreSQL via Docker (docker-compose.yml: db `compiler`,
# user/password `compiler`/`123`, host port 56112) and apply migrations
npm run db:up        # docker compose up -d db db-test
npm run db:migrate   # drizzle-kit migrate (uses DATABASE_URL from .env)

# Start the dev server (port 3002)
npm run dev
```

Then open:

- Frontend (all phases): http://localhost:3002/index.html — paste C code and
  click **Analyze (Run All Phases)**; each phase's results appear in its panel.
- Add-definition page: http://localhost:3002/add.html
- `/` redirects to the frontend.

**Port already in use?** If `npm run dev` fails with `EADDRINUSE ... :::3002`,
a server is already running on 3002 (just open the URL above), or stop the old
process first (PowerShell):

```powershell
netstat -ano | findstr :3002   # note the PID in the last column
taskkill /PID <PID> /F
npm run dev
```

### Scripts (`package.json`)

| Script | Command |
|--------|---------|
| `npm run dev` | `next dev -p 3002` |
| `npm run build` / `npm run start` | Production build / serve |
| `npm run typecheck` | `tsc --noEmit` (note: pre-existing type errors in some untouched modules — the dev server still runs) |
| `npm test` / `npm run test:watch` | Vitest |
| `npm run db:up` / `db:down` | Docker Compose up/down |
| `npm run db:generate` / `db:migrate` / `db:check` / `db:studio` | Drizzle Kit migration tools |

---

## Project Structure

```
src/
├── app/
│   ├── layout.tsx / page.tsx          # root layout; "/" redirects to /index.html
│   └── api/v1/                        # lexer / parser / semantic / definition (add, all-definitions, remove)
└── modules/
    ├── lexicaldefinitions/            # DB-backed lexeme definitions (service + Drizzle repo + handler)
    ├── lexer/                         # application (LexerRepo, LexerService), infrastructure (lexerImpl, schema), domain types
    ├── parser/                        # application (ParserService + recursive-descent Parser), infrastructure, domain
    └── semantic/                      # application (SemanticService), infrastructure, domain
public/
├── index.html                         # pipeline UI: lexer -> parser -> semantic panels
└── add.html                           # add lexical definition form
docs/                                  # workflow diagrams, test-demo videos, report generators
LEXER_ANALYSIS.md                      # detailed lexer design (verified against current code)
Mini_Compiler.postman_collection.json  # Postman collection for the APIs
```

Each compiler module follows the same layering: an interface in `application/`,
its Drizzle implementation in `infrastructure/…-Drizzle-Repo.ts`, a service in
`application/`, domain types in `domain/`, and a barrel `index.ts` exposing a
`create…Service()` factory used by the API routes.

---

## Example Inputs

Valid program (all phases pass):

```c
int x;
int y;
x = 5;
y = x + 2;
if (y > 5) {
  x = x + 1;
}
```

`for` loop (baseline construct):

```c
int i;
int sum;
sum = 0;
for (i = 0; i < 10; i = i + 1) {
  sum = sum + i;
}
```

Error cases (each shown in its own phase panel):

```c
/* Lexical: */      int x; x = @;                                  // Unrecognized lexeme: @
/* Syntax: */       int x; x = 5 if (x > 0 { x = x + 1; }         // missing ';' and ')'
/* Semantic: */     x = 5;                                         // undeclared variable x
/* Semantic: */     int x; int x;                                  // duplicate declaration
```

---

## Documentation & Artifacts

- [LEXER_ANALYSIS.md](LEXER_ANALYSIS.md) — lexer/scanner design and known quirks,
  verified against `lexer-drizzle-Repo.ts`.
- `docs/workflow-full.png`, `docs/workflow-lexer.png` — workflow diagrams
  (regenerate with `python docs/generate_report_assets.py`).
- `docs/compiler_screen_test.mp4` — screen-capture test video (tests run at
  `http://localhost:3002/index.html`: valid if/for, lexical, syntax, and two
  semantic errors); `docs/compiler_test_demo.mp4` is the earlier text-slide version.
- Project report: regenerate the Word document with
  `python docs/generate_report.py` (writes `Compiler_Project_Report.docx`).

## Limitations

- Supported language is the C subset above — not full C (no functions/`return` parsing, no arrays/pointers).
- Parser emits derivation steps only (no parse tree) and error recovery is basic.
- Semantic scope is global-only; type checking is limited to the rules listed above.
- Optional bonus phases (3AC generation / optimization) are **not** implemented.
- See [LEXER_ANALYSIS.md §7](LEXER_ANALYSIS.md#7-known-quirks-in-the-current-code-documented-as-is)
  for lexer-specific quirks (cache trim mismatch, tokenizer/classifier charset differences).
