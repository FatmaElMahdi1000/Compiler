// Semantic Analysis Domain Types
// Handles semantic errors and symbol table management

import type { token, SymbolInfo } from "@/src/modules/lexer/domain/lexer.ts";

// Semantic error types
export enum SemanticErrorCategory {
    UNDECLARED_VARIABLE = "undeclared_variable",
    DUPLICATE_DECLARATION = "duplicate_declaration",
    TYPE_INCOMPATIBILITY = "type_incompatibility",
    INVALID_OPERAND = "invalid_operand",
    INVALID_OPERATOR = "invalid_operator",
    INVALID_CONDITION = "invalid_condition",
    UNDECLARED_FUNCTION = "undeclared_function",
    SCOPE_ERROR = "scope_error",
}

// Semantic error interface
export interface SemanticError {
    category: SemanticErrorCategory;
    message: string;
    identifier?: string;
    expression?: string;
    line: number;
    column?: number;
    hint?: string;
}

// Symbol table entry
export interface SymbolTableEntry {
    name: string;
    type: string; // "integer", "boolean", "real", etc.
    line: number;
    column: number;
    scope: string; // "global", "local", "procedure"
    isConstant: boolean;
    value?: any;
}

// Semantic analysis result
export interface SemanticAnalysisResult {
    valid: boolean;
    errors: SemanticError[];
    symbolTable: SymbolTableEntry[];
}

// Semantic rules configuration
export interface SemanticRules {
    requireTypeChecking: boolean;
    enableScope: boolean;
    supportedTypes: string[];
    errorLevel: "warn" | "error";
}

// Default semantic rules
export const DEFAULT_SEMANTIC_RULES: SemanticRules = {
    requireTypeChecking: true,
    enableScope: true,
    supportedTypes: ["integer", "boolean", "real"],
    errorLevel: "error",
};