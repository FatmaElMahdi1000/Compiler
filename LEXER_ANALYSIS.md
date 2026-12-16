# Lexer Implementation Analysis & Design

> **Verified against the current code** (`src/modules/lexer/infrastructure/lexer-drizzle-Repo.ts`,
> `src/modules/lexer/application/lexer-service.ts`, `src/modules/lexer/domain/lexer.ts`,
> `src/modules/lexer/infrastructure/schema.ts`, `src/app/api/v1/lexer/route.ts`).
> Statements below describe the code as it is now — including its current quirks (see §7).

## Overview

This document explains the `lexerImpl` class in
`src/modules/lexer/infrastructure/lexer-drizzle-Repo.ts`, which **implements** (not extends)
the `LexerRepo` interface from `src/modules/lexer/application/lexer-Repo.ts`.
Its purpose is **lexical analysis**: converting source code into a stream of tokens
with categories and positions, while tracking identifiers (symbols) and lexical errors.

---

## 1. Class Structure & Responsibilities

```typescript
export class lexerImpl implements LexerRepo
{
    constructor(readonly Db: dbase) { }

    async scan(sourceCode: string, definitions: LexicalOutputSchema[]): Promise<scannerResult>
    async saveScan(sourceCode: string, result: scannerResult): Promise<void>
}
```

| Method | Purpose |
|--------|---------|
| `scan()` | Cache check (best-effort), then regex-based scanning; returns the scan result. It does **not** write to the DB itself. |
| `saveScan()` | Persists a scan result to `Scanner_Result` if the same (trimmed) source code is not already stored. Called by `LexerService`, not by `scan()` directly. |

`LexerService` (`src/modules/lexer/application/lexer-service.ts`) wraps the repo:

```typescript
async scan(sourceCode: string, definitions: any[]): Promise<scannerResult>
{
    const result = await this.repo.scan(sourceCode, definitions);
    // execute save in drizzle repo (called from service)
    try { await this.repo.saveScan(sourceCode, result); } catch { /* ignore persistence errors */ }
    return result;
}
async saveScan(sourceCode, result) { return this.repo.saveScan(sourceCode, result); }
```

The API route (`src/app/api/v1/lexer/route.ts`) loads definitions via
`createDefinitionService().getDefinitions()` (falling back to `[]` on DB error), then calls
`createLexerService().scan(sourceCode, definitions)`.

---

## 2. The `scan()` Method — Step by Step

### 2.1 Cache check (best-effort)

```typescript
try {
    const [existingScan] = await this.Db.select().from(lexerResult)
        .where(eq(lexerResult.sourceCode, sourceCode.trim())).limit(1);
    if (existingScan) {
        return existingScan.result as scannerResult; // tokens, errors, symbols
    }
} catch {
    // DB unavailable - continue with in-memory scan
}
```

- If the same trimmed source code was scanned before, the stored `scannerResult` is returned directly.
- If the DB is unavailable, scanning continues in memory (the error is swallowed).

### 2.2 Building the predefined-definition map

```typescript
const predefinedDefMap = new Map(
    definitions.map((definition) => [definition.lexeme, definition])
);
```

- **Why a Map?** O(1) lookup by lexeme instead of repeatedly searching the array/DB.
- **Source:** `definitions` is `LexicalOutputSchema[]` (from the `lexical_definitions` DB table via the route).
- **Key:** lexeme text (e.g. `"int"`, `"+"`, `"if"`). **Value:** the full definition object.

### 2.3 Regex-based tokenization

```typescript
const regex =
    /\/\/[^\n]*|\/\*[\s\S]*?(?:\*\/|$)|\"(?:\\.|[^\"\\])*\"?|\'(?:\\.|[^\'\\])*\'?|\d+(?:\.\d+)?|[A-Za-z_][A-Za-z0-9_]*|==|!=|<=|>=|\+\+|--|&&|\|\||[^\s]/g;

const lexemes = [...sourceCode.matchAll(regex)];
```

**Regex breakdown (ordered alternation):**

| Pattern | Matches |
|---------|---------|
| `//[^\n]*` | Single-line comments |
| `/\*[\s\S]*?(?:\*\/|$)` | Multi-line comments (lazy; `$` also matches unterminated blocks) |
| `"(?:\\.|[^"\\])*"?` | Double-quoted strings (escape-aware; trailing `"` optional so unterminated strings still match) |
| `'(?:\\.|[^'\\])*'?` | Single-quoted strings/chars |
| `\d+(?:\.\d+)?` | Integer or simple float literal |
| `[A-Za-z_][A-Za-z0-9_]*` | Identifiers/keywords |
| `==\|!=\|<=|>=|\+\+\|--|&&\|\|\|` | Two-character operators |
| `[^\s]` | Any other single non-whitespace character (operators/delimiters/unknown chars) |

Line/column per lexeme:

```typescript
const index = match.index;
const before = sourceCode.slice(0, index);
const line = before.split("\n").length;
const column = index - before.lastIndexOf("\n");
```

### 2.4 Classification loop (in order)

For each lexeme, the **first** matching branch wins (`definition` is looked up before the loop body):

1. `//…` — skipped (single-line comment).
2. `/*…` — skipped; if it does not end with `*/`, an **"Unterminated comment"** error is pushed.
3. **Predefined definition** (`predefinedDefMap.get(lexeme)`) — token with `definition.category`.
4. **Fallback C keywords** — `^(int|float|double|char|void|if|else|for|while|do|switch|case|break|continue|return)$` → `KEYWORD`.
5. **String literals** — starts+ends with `"` or `'` → `STRING_LITERAL`.
6. **Unterminated strings** — starts with `"` or `'` but not closed → **"Unterminated string literal"** error.
7. **Float literals** — `/^\d+\.\d+$/` → `FLOAT_LITERAL` *(checked before integers)*.
8. **Integer literals** — `/^\d+$/` → `INTEGER_LITERAL`.
9. **Malformed numbers** — starts with a digit but matches neither → **"Invalid numeric literal"** error.
10. **Identifiers** — `/^[a-zA-Z_$][a-zA-Z0-9_$]*$/` → `IDENTIFIER`, and added to `symbols` if not already present.
11. **Fallback operators/delimiters** — `/^(==|!=|<=|>=|\+\+|--|[+\-*/%<>=!]=?|&&|\|\||[(){}\[\];,])$/`, categorized as:
    `RELATIONAL_OPERATOR` (`== != <= >= < >`), `ASSIGNMENT_OPERATOR` (`=`, `+=`, `-=`, `*=`, `/=`, `%=`),
    `ARITHMETIC_OPERATOR` (`+ - * / %`, `++`, `--`), otherwise `SEPARATOR`.
12. **Unknown characters** — anything else → **``Unrecognized lexeme: ${lexeme}``** error (e.g. `@`).

### 2.5 Identifier / symbol handling

```typescript
if (!symbols.some((symbol) => symbol.name === lexeme)) {
    symbols.push({ name: lexeme, line, column });
}
```

- Symbols are deduplicated by name (first occurrence wins, with its line/column).
- These become the scanner symbol table consumed/displayed by the frontend and later phases.

### 2.6 Error categories

| Error type | Message | Trigger |
|------------|---------|---------|
| Unterminated comment | `"Unterminated comment"` | `/*` without closing `*/` |
| Unterminated string | `"Unterminated string literal"` | Starts with `"`/`'` but not closed |
| Invalid numeric literal | `"Invalid numeric literal"` | Starts with digit, not a valid int/float token |
| Unrecognized lexeme | `` `Unrecognized lexeme: ${lexeme}` `` | Matches no known pattern (e.g. `@`) |

Every error carries `{ message, lexeme, line, column }`.

---

## 3. The `saveScan()` Method — Implemented (Drizzle Repo)

```typescript
async saveScan(sourceCode: string, result: scannerResult): Promise<void>
{
    // Check if the exact same code already exists in the DB
    const [existingScan] = await this.Db.select().from(lexerResult)
        .where(eq(lexerResult.sourceCode, sourceCode.trim())).limit(1);

    if (existingScan) {
        // Already saved; do not insert duplicate
        return;
    }

    // Insert the new scan result
    await this.Db.insert(lexerResult).values({
        sourceCode,
        result: result
    });
}
```

- Execution lives in the **Drizzle repo** (`lexerImpl.saveScan`); the service layer calls it:
  `LexerService.scan()` calls `repo.saveScan(sourceCode, result)` after scanning
  (inside a try/catch that ignores persistence failures), and `LexerService.saveScan()` delegates directly.
- Duplicate guard: an existing row with the same **trimmed** source code short-circuits the insert.
- It relies on the DB defaults for `id` (random UUID) and `created_At` (`defaultNow()`), so no `createdAt` value is passed.

---

## 4. Diagram: Scanning Workflow

```
POST /api/v1/lexer  { sourceCode }
        │
        ▼
route.ts ──► createDefinitionService().getDefinitions()   (fallback: [] on DB error)
        │
        ▼
LexerService.scan(sourceCode, definitions)
        │
        ├──► lexerImpl.scan()
        │      1. try: SELECT ... FROM "Scanner_Result" WHERE sourceCode = trimmed
        │      └─ found ──► return cached scannerResult
        │      (DB error ──► continue in-memory)
        │      2. Build predefinedDefMap (lexeme -> definition)
        │      3. Regex-tokenize sourceCode -> lexemes (with line/column)
        │      4. Classify each lexeme (see §2.4): tokens[], errors[], symbols[]
        │      5. return { tokens, errors, symbols }
        │
        └──► lexerImpl.saveScan(sourceCode, result)   (best-effort, service try/catch)
               └─► INSERT INTO "Scanner_Result" (sourceCode, result) if not already present

Response: { success: true, result: { tokens, errors, symbols } }
```

---

## 5. Key Types Used

### `LexicalOutputSchema` — `src/modules/lexicaldefinitions/domain/lexicalDefinition.ts`

```typescript
export interface LexicalOutputSchema
{
    id: string;
    lexeme: string;
    category: LexicalCategory; // z.infer of the `categories` enum
    example?: string | null | undefined;
}
```

`LexicalCategory` values (from `categories` in
`src/modules/lexicaldefinitions/infrastructure/schema.ts`):
`KEYWORD`, `IDENTIFIER`, `INTEGER_LITERAL`, `FLOAT_LITERAL`, `STRING_LITERAL`,
`ARITHMETIC_OPERATOR`, `RELATIONAL_OPERATOR`, `LOGICAL_OPERATOR`,
`ASSIGNMENT_OPERATOR`, `SEPARATOR`, `DELIMITER`, `COMMENT`.

### `scannerResult` — `src/modules/lexer/domain/lexer.ts`

```typescript
export interface token            { lexeme: string; category: LexicalCategory; line: number; column: number }
export interface error            { message: string; lexeme: string; line: number; column: number } // note: not used by scannerResult
export interface SymbolInfo       { name: string; line: number; column: number }
export interface LexerError       { message: string; lexeme: string; line: number; column: number }
export interface scannerResult    { tokens: token[]; errors: LexerError[]; symbols: SymbolInfo[] }
```

Used as the return type of `scan()`, the argument of `saveScan()`, and the JSON type of the DB column below.

### `lexerResult` — `src/modules/lexer/infrastructure/schema.ts`

```typescript
export const lexerResult = pgTable("Scanner_Result", {
    id: uuid('id').primaryKey().defaultRandom(),
    sourceCode: text('sourceCode').notNull(),
    result: jsonb('result').$type<scannerResult>().notNull(),
    created_At: timestamp('created_At').defaultNow().notNull()
});
```

Stored: `sourceCode` + `result` (JSON `scannerResult`, **not** a stringified text column) + generated `id`/`created_At`.

---

## 6. How This Fits the Compiler Pipeline

```
Source Code ──► POST /api/v1/lexer ──► LexerService.scan()
                                          │  definitions (DB lexical_definitions, or [] fallback)
                                          ▼
                                     lexerImpl.scan() ──► { tokens, errors, symbols }
                                          │                    │
                                          │                    ├─► Parser: consumes tokens (POST /api/v1/parser)
                                          │                    └─► Semantic: consumes tokens (POST /api/v1/semantic)
                                          ▼
                                     lexerImpl.saveScan() ──► "Scanner_Result" (cache for trimmed sourceCode)
```

The lexer is the pipeline entry point: it tokenizes the source using DB predefined lexemes
(with built-in C fallbacks), reports lexical errors with positions, tracks identifiers,
and caches results so repeated submissions of the same code return instantly.

---

## 7. Known Quirks in the Current Code (documented as-is)

| Quirk | Detail |
|-------|--------|
| `scan()` does not save | Persistence happens in `LexerService.scan()` via `repo.saveScan()` (best-effort). Calling `lexerImpl.scan()` directly does not cache. |
| Trim mismatch on insert | Cache lookups compare against `sourceCode.trim()`, but `saveScan()` inserts the **untrimmed** `sourceCode`. Leading/trailing whitespace can therefore miss the cache. |
| Identifier charset mismatch | The tokenizer regex uses `[A-Za-z_][A-Za-z0-9_]*` (no `$`), while the identifier classifier allows `$`. A `$` in an identifier is split into its own lexeme. |
| Multi-char operators vs tokenizer | The classifier knows `+=`, `-=`, `*=`, `/=`, `%=`, but the tokenizer regex only emits `== != <= >= ++ -- && \|\|` as single lexemes; `+=` arrives as separate `+` and `=` tokens. |
| Number tokenization | `\d+(?:\.\d+)?` accepts one decimal point; e.g. `1.2.3` lexes as `1.2`, `.`, `3` rather than one malformed-number error (the malformed branch only fires for digit-led lexemes that fail both literal patterns). |
| Duplicate error shapes | `lexer.ts` defines both `error` and `LexerError` with identical fields; `scannerResult.errors` uses `LexerError`. |
| Category typing | `token.category` is typed `LexicalCategory`; fallback branches push string categories that must be members of that enum. |

---

## 8. Files Involved

| File | Role |
|------|------|
| `src/modules/lexer/infrastructure/lexer-drizzle-Repo.ts` | `lexerImpl` — `scan()` + `saveScan()` implementation (Drizzle) |
| `src/modules/lexer/application/lexer-service.ts` | `LexerService` — calls `repo.scan()`, then executes `repo.saveScan()` |
| `src/modules/lexer/application/lexer-Repo.ts` | `LexerRepo` interface (`scan`, `saveScan`) |
| `src/modules/lexer/domain/lexer.ts` | `token`, `error`, `SymbolInfo`, `LexerError`, `scannerResult` types |
| `src/modules/lexer/infrastructure/schema.ts` | `lexerResult` / `"Scanner_Result"` Drizzle schema |
| `src/modules/lexer/index.ts` | Barrel: `createLexerService()` (injects `new lexerImpl(db)`) |
| `src/app/api/v1/lexer/route.ts` | `POST /api/v1/lexer` — loads definitions, calls the lexer service |
| `src/modules/lexicaldefinitions/domain/lexicalDefinition.ts` | `LexicalOutputSchema`, `LexicalDefinition`, categories |
| `src/modules/lexicaldefinitions/infrastructure/schema.ts` | `lexical_definitions` table + `categories`/`LexicalCategory` |
| `src/db/client.ts` | Drizzle `db` instance passed to `lexerImpl` |

---

**Summary:** `lexerImpl` performs lexical analysis: it takes source code plus predefined lexeme
definitions, checks the `Scanner_Result` cache (best-effort), tokenizes with a regex, classifies
lexemes (DB definitions first, then built-in C fallbacks), collects tokens/errors/symbols with
line/column positions, and — via `LexerService` calling the implemented `saveScan()` in the
Drizzle repo — persists new results so identical code is served from cache next time.
