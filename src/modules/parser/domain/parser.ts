// Parser Domain Types
// Define the CFG structures and parsing result types

// Token from lexer
export interface token {
    lexeme: string;
    category: string; // KEYWORD, IDENTIFIER, INTEGER_LITERAL, etc.
    line: number;
    column: number;
}

// Parsing result
export interface parseResult {
    valid: boolean;
    errors: parseError[];
    derivation: derivationStep[];
    parseTree?: parseTreeNode[];
}

// Parse error
export interface parseError {
    message: string;
    token: token;
    line: number;
    column: number;
}

// Derivation step
export interface derivationStep {
    production: string; // e.g., "Statement -> AssignmentStatement"
    inputBefore: string;
    inputAfter: string;
    line: number;
    column: number;
}

// Parse tree node
export interface parseTreeNode {
    type: string;
    value?: string;
    children?: parseTreeNode[];
    line?: number;
    column?: number;
}

// CFG Production rule
export interface cfgProduction {
    left: string; // Non-terminal
    right: string[]; // Terminals and non-terminals
    description?: string;
}

// Supported lexical categories (matching the lexer)
export enum LexicalCategory {
    KEYWORD = "KEYWORD",
    IDENTIFIER = "IDENTIFIER",
    INTEGER_LITERAL = "INTEGER_LITERAL",
    FLOAT_LITERAL = "FLOAT_LITERAL",
    STRING_LITERAL = "STRING_LITERAL",
    ARITHMETIC_OPERATOR = "ARITHMETIC_OPERATOR",
    RELATIONAL_OPERATOR = "RELATIONAL_OPERATOR",
    ASSIGNMENT_OPERATOR = "ASSIGNMENT_OPERATOR",
    SEPARATOR = "SEPARATOR",
    DELIMITER = "DELIMITER",
    BOOLEAN_LITERAL = "BOOLEAN_LITERAL", // true, false
}

// Control flow construct supported
export enum SupportedConstruct {
    IF_STATEMENT = "if_statement",
    IF_ELSE_STATEMENT = "if_else_statement",
    WHILE_LOOP = "while_loop",
    DO_WHILE_LOOP = "do_while_loop",
    FOR_LOOP = "for_loop",
}

// Test case result
export interface testCase {
    name: string;
    sourceCode: string;
    expectedValid: boolean;
    description: string;
}