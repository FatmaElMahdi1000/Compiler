// Parser domain types following lexicalDefinition pattern
import {z} from 'zod';

// CFG and parsing types
export const cfgProductions = z.object({
    left: z.string(),
    right: z.zod().array(z.string()),
    description: z.string().optional(),
});

export type CfgProduction = z.infer<typeof cfgProductions>;

// Parser input/output types
// Input is the token stream produced by the Lexer/Scanner (NOT raw source code).
export const parserTokenSchema = z.object({
    lexeme: z.string(),
    category: z.string(),
    line: z.number(),
    column: z.number(),
});

export type ParserToken = z.infer<typeof parserTokenSchema>;

export const parserInputSchema = z.object({
    tokens: z.array(parserTokenSchema),
});

export type ParserInput = z.infer<typeof parserInputSchema>;

export const parserOutputSchema = z.object({
    valid: z.boolean(),
    errors: z.array(z.string()),
    derivation: z.array(z.string()),
});

export type ParserOutput = z.infer<typeof parserOutputSchema>;

// Test case types
export const testCaseSchema = z.object({
    name: z.string(),
    sourceCode: z.string(),
    expectedValid: z.boolean(),
    description: z.string().optional(),
});

export type TestCase = z.infer<typeof testCaseSchema>;