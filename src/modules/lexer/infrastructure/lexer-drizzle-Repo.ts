import {LexicalOutputSchema} from "@/src/modules/lexicaldefinitions/domain/lexicalDefinition.ts";
import {scannerResult} from "@/src/modules/lexer/domain/lexer.ts";
import {LexerRepo} from "@/src/modules/lexer/application/lexer-Repo.ts";
import {db } from 'src/db/client.ts'
import {eq} from 'drizzle-orm';
import {lexerResult} from "@/src/modules/lexer/infrastructure/schema.ts";

export type dbase = typeof db;

export class lexerImpl implements LexerRepo
{
    constructor( readonly Db :dbase)
    {
    }


    //NOTE: We pass DefinitionsOutputSchema[], not the actual Drizzle table and not LexicalDefinition[].
    //NOTE: we'll execute :  the scanning algorithm
    async scan(sourceCode: string, definitions: LexicalOutputSchema[]): Promise<scannerResult>
    {
        //check if the exact same code already in the db: unlikely but, try
        try {
            const [existingScan] =
                await this.Db.select().from(lexerResult)
                    .where(eq(lexerResult.sourceCode,sourceCode.trim())).limit(1);

            //code exists; return the result directly
            if(existingScan)
            {
                return existingScan.result as scannerResult; //tokens,errors,symbols
            }
        } catch
        {
            // DB unavailable, continue with in-memory scan
        }
        //does not exist: we'll scan the new code then add it to the scanResult table:
        const tokens: scannerResult['tokens'] = []; //array of type: scannerResult['tokens']
        const errors: scannerResult['errors'] = []
        const symbols: scannerResult['symbols'] = []

        //away of searching: converting the predefined definitions into
        // a Map once, before scanning. Then you can search by lexeme using .get()
        // instead of repeatedly searching the database or looping through the array.
        const predefinedDefMap =
                   //definitions is a list, definition object from the list
            // Key = lexeme, Value = complete definition object.
            new Map(definitions.map((definition) => [definition.lexeme, definition]))


        //split the source code into smaller pieces
        // (lexemes) including some characters
        const regex =
            /\/\/[^\n]*|\/\*[\s\S]*?(?:\*\/|$)|\"(?:\\\\.|[^\"\\\\])*\"?|\'(?:\\\\.|[^'\\\\])*\'?|\d+(?:\.\d+)?|[A-Za-z_][A-Za-z0-9_]*|==|!=|<=|>=|\+\+|--|&&|\|\||[^\s]/g;

        const lexemes = [...sourceCode.matchAll(regex)];

        // Loop through the source code. /till now no verification if this is C code
        for (const match of lexemes) {

            // Get the actual matched text.
            const lexeme = match[0];

            // Calculate line and column.
            const index = match.index;
            const before = sourceCode.slice(0, index);

            const line = before.split("\n").length;
            const column = index - before.lastIndexOf("\n");

            const definition = predefinedDefMap.get(lexeme);

            // Ignore single-line comments.
            if (lexeme.startsWith("//")) {
                continue;
            }

            // Ignore multi-line comments.
            if (lexeme.startsWith("/*")) {

                if (!lexeme.endsWith("*/")) {
                    errors.push({
                        message: "Unterminated comment",
                        lexeme,
                        line,
                        column
                    });
                }

                continue;
            }

            // Predefined definitions (keywords and operators).
            if (definition) {

                tokens.push({
                    lexeme,
                    category: definition.category,
                    line,
                    column
                });
            }

            // Fallback: common C keywords
            else if (/^(int|float|double|char|void|if|else|for|while|do|switch|case|break|continue|return)$/.test(lexeme)) {
                tokens.push({
                    lexeme,
                    category: "KEYWORD",
                    line,
                    column
                });
            }

            // String literals.
            else if (
                (lexeme.startsWith('"') && lexeme.endsWith('"')) ||
                (lexeme.startsWith("'") && lexeme.endsWith("'"))
            ) {

                tokens.push({
                    lexeme,
                    category: "STRING_LITERAL",
                    line,
                    column
                });
            }

            // Unterminated strings.
            else if (
                lexeme.startsWith('"') ||
                lexeme.startsWith("'")
            ) {

                errors.push({
                    message: "Unterminated string literal",
                    lexeme,
                    line,
                    column
                });
            }

            // Float literals.
            else if (/^\d+\.\d+$/.test(lexeme)) {

                tokens.push({
                    lexeme,
                    category: "FLOAT_LITERAL",
                    line,
                    column
                });
            }

            // Integer literals.
            else if (/^\d+$/.test(lexeme)) {

                tokens.push({
                    lexeme,
                    category: "INTEGER_LITERAL",
                    line,
                    column
                });
            }

            // Malformed numbers.
            else if (/^\d/.test(lexeme)) {

                errors.push({
                    message: "Invalid numeric literal",
                    lexeme,
                    line,
                    column
                });
            }

            // Identifiers.
            else if (/^[a-zA-Z_$][a-zA-Z0-9_$]*$/.test(lexeme)) {

                tokens.push({
                    lexeme,
                    category: "IDENTIFIER",
                    line,
                    column
                });

                // Add the identifier to the symbol table if it doesn't exist.
                if (!symbols.some((symbol) => symbol.name === lexeme)) {

                    symbols.push({
                        name: lexeme,
                        line,
                        column
                    });
                }
            }

            // Fallback: operators / delimiters (common C subset)
            else if (/^(==|!=|<=|>=|\+\+|--|[+\-*/%<>=!]=?|&&|\|\||[(){}\[\];,])$/.test(lexeme)) {
                const category = /^(==|!=|<=|>=|<|>)$/.test(lexeme) ? "RELATIONAL_OPERATOR"
                    : lexeme === "=" ? "ASSIGNMENT_OPERATOR"
                    : /^[+\-*/%]$/.test(lexeme) ? "ARITHMETIC_OPERATOR"
                    : /^(==|!=|<=|>=)$/.test(lexeme) ? "RELATIONAL_OPERATOR"
                    : /^(\+\+|--)$/.test(lexeme) ? "ARITHMETIC_OPERATOR"
                    : /^(=|\+=|-=|\*=|\/=|%=)$/.test(lexeme) ? "ASSIGNMENT_OPERATOR"
                    : "SEPARATOR";
                tokens.push({
                    lexeme,
                    category,
                    line,
                    column
                });
            }

            // Unknown characters.
            else {

                errors.push({
                    message: `Unrecognized lexeme: ${lexeme}`,
                    lexeme,
                    line,
                    column
                });
            }
        }

        return { tokens, errors, symbols };
    }

    //save scan in the scanResult table created by Drizzle:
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

}