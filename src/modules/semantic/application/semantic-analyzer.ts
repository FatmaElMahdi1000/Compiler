// Semantic Analyzer Implementation
// Analyzes syntactically valid programs for semantic errors

import { SemanticError, SemanticErrorCategory, SemanticAnalysisResult, SymbolTableEntry, SemanticRules, DEFAULT_SEMANTIC_RULES } from "@/src/modules/semantic/domain/semantic-types.ts";
import { token } from "@/src/modules/lexer/domain/lexer.ts";
import { LexicalCategory } from "@/src/modules/lexicaldefinitions/infrastructure/schema.ts";

// Semantic analyzer class
export class SemanticAnalyzer {
    private rules: SemanticRules;
    private symbolTable: SymbolTableEntry[] = [];
    private errors: SemanticError[] = [];
    private currentScope: string = "global";
    private declaredIdentifiers: Map<string, SymbolTableEntry> = new Map();

    constructor(rules: SemanticRules = DEFAULT_SEMANTIC_RULES) {
        this.rules = rules;
    }

    // Main analysis entry point
    analyze(tokens: token[]): SemanticAnalysisResult {
        this.errors = [];
        this.symbolTable = [];
        this.declaredIdentifiers.clear();
        this.currentScope = "global";

        // Phase 1: Build symbol table from declarations
        this.buildSymbolTable(tokens);

        // Phase 2: Check for semantic errors
        this.checkSemantics(tokens);

        return {
            valid: this.errors.length === 0,
            errors: this.errors,
            symbolTable: this.symbolTable,
        };
    }

    // Build the symbol table from declaration tokens
    private buildSymbolTable(tokens: token[]): void {
        for (let i = 0; i < tokens.length; i++) {
            const t = tokens[i];

            // Look for variable declarations (VAR keyword followed by identifiers)
            if (t.category === "KEYWORD" && t.lexeme.toLowerCase() === "var") {
                // Next tokens should be identifiers
                i++;
                while (i < tokens.length && tokens[i].category === "IDENTIFIER") {
                    const idToken = tokens[i];
                    this.addSymbol({
                        name: idToken.lexeme,
                        type: "integer", // default type for var declarations
                        line: idToken.line,
                        column: idToken.column,
                        scope: this.currentScope,
                        isConstant: false,
                    });
                    i++;
                }
                i--; // Adjust index
            }

            // Look for procedure/function declarations
            if (t.category === "KEYWORD" && t.lexeme.toLowerCase() === "procedure") {
                i++;
                if (i < tokens.length && tokens[i].category === "IDENTIFIER") {
                    this.addSymbol({
                        name: tokens[i].lexeme,
                        type: "procedure",
                        line: tokens[i].line,
                        column: tokens[i].column,
                        scope: this.currentScope,
                        isConstant: false,
                    });
                }
            }
        }
    }

    // Check for semantic errors in the token stream
    private checkSemantics(tokens: token[]): void {
        for (let i = 0; i < tokens.length; i++) {
            const t = tokens[i];

            // Check for undeclared variables (identifiers used without declaration)
            if (t.category === "IDENTIFIER") {
                if (!this.declaredIdentifiers.has(t.lexeme)) {
                    // Check if it's not in any scope
                    const isDeclared = this.symbolTable.some(
                        (s) => s.name === t.lexeme && s.scope === this.currentScope
                    );
                    
                    if (!isDeclared) {
                        this.errors.push({
                            category: SemanticErrorCategory.UNDECLARED_VARIABLE,
                            message: `Undeclared variable: ${t.lexeme}`,
                            identifier: t.lexeme,
                            line: t.line,
                            column: t.column,
                            hint: "Declare the variable or check the spelling",
                        });
                    }
                }
            }

            // Check for type incompatibility in assignments
            // Assignment: ident := expression
            // We look for ":=" assignment operator followed by type mismatches
            if (t.category === "ASSIGNMENT_OPERATOR" && t.lexeme === ":=") {
                // Look ahead for the assignment target and value
                this.checkTypeCompatibility(tokens, i);
            }

            // Check for invalid operands/operators
            if (t.category === "ARITHMETIC_OPERATOR") {
                this.checkArithmeticOperands(tokens, i);
            }

            // Check for invalid loop/condition expressions
            if (t.lexeme === "while" || t.lexeme === "if") {
                this.checkLoopCondition(tokens, i + 1); // Check next token(s)
            }
        }
    }

    // Check type compatibility in assignments
    private checkTypeCompatibility(tokens: token[], startIdx: number): void {
        // Look for the pattern: ident := expression
        // Find the identifier before the :=
        let idIndex = -1;
        for (let i = startIdx - 1; i >= 0; i--) {
            if (tokens[i].category === "IDENTIFIER") {
                idIndex = i;
                break;
            }
        }

        if (idIndex === -1) return;

        const idToken = tokens[idIndex];
        const idName = idToken.lexeme;

        // Find the expression after :=
        let exprStart = startIdx + 1;
        let exprEnd = tokens.length;
        
        // Look for the end of expression (next statement or semicolon)
        for (let i = exprStart; i < tokens.length; i++) {
            if (tokens[i].lexeme === ";" || tokens[i].category === "KEYWORD") {
                exprEnd = i;
                break;
            }
        }

        // Get the expression tokens
        const exprTokens = tokens.slice(exprStart, exprEnd);

        // Check if the expression contains types that might be incompatible
        // For simplicity: check if we have arithmetic on boolean types
        const hasBoolean = exprTokens.some(t => 
            t.category === "KEYWORD" && (t.lexeme === "true" || t.lexeme === "false")
        );

        // Check if the identifier has a declared type
        const symEntry = this.declaredIdentifiers.get(idName);
        if (!symEntry) {
            // Variable might be used before declaration - already handled above
            return;
        }

        // If we have boolean literals and the variable is integer, that's a type issue
        // in some contexts (but not all - e.g., boolean conditions are fine)
        if (this.rules.requireTypeChecking && hasBoolean && symEntry.type === "integer") {
            this.errors.push({
                category: SemanticErrorCategory.TYPE_INCOMPATIBILITY,
                message: `Type mismatch: integer variable "${idName}" used with boolean expression`,
                identifier: idName,
                line: idToken.line,
                column: idToken.column,
                hint: "Use boolean expressions in logical contexts, or convert types",
            });
        }
    }

    // Check loop/condition expressions for validity
    private checkLoopCondition(tokens: token[], startIdx: number): void {
        // Look for a boolean condition after while/if
        // The condition should be a comparison or boolean expression
        
        // Look for comparison operators (> >= < <= == !=)
        let foundComparison = false;
        for (let i = startIdx; i < tokens.length; i++) {
            const t = tokens[i];
            if (t.lexeme === ">" || t.lexeme === ">=" || t.lexeme === "<" || 
                t.lexeme === "<=" || t.lexeme === "==" || t.lexeme === "!=") {
                foundComparison = true;
                break;
            }
            // If we hit a keyword that's not part of a condition, stop
            if (t.category === "KEYWORD" && t.lexeme !== "and" && t.lexeme !== "or") {
                break;
            }
        }

        if (!foundComparison) {
            // Check if we have identifier comparisons
            for (let i = startIdx; i < tokens.length; i++) {
                const t = tokens[i];
                if (t.category === "IDENTIFIER" || t.category === "INTEGER_LITERAL") {
                    // Could be part of a comparison
                    // Look ahead for a relational operator
                    for (let j = i + 1; j < Math.min(i + 5, tokens.length); j++) {
                        if (tokens[j].lexeme === ">" || tokens[j].lexeme === "<" || 
                            tokens[j].lexeme === "==" || tokens[j].lexeme === "!=") {
                            foundComparison = true;
                            break;
                        }
                    }
                    if (foundComparison) break;
                }
            }
        }

        if (!foundComparison) {
            this.errors.push({
                category: SemanticErrorCategory.INVALID_CONDITION,
                message: "Invalid loop/control-statement expression: expected boolean condition",
                line: startIdx > 0 ? tokens[startIdx - 1]?.line : 0,
                column: startIdx > 0 ? tokens[startIdx - 1]?.column : 0,
                hint: "Use a comparison expression (e.g., x > 0, x == y) as the loop condition",
            });
        }
    }

    // Check arithmetic operands for type validity
    private checkArithmeticOperands(tokens: token[], startIdx: number): void {
        // Look at the tokens around the arithmetic operator
        // leftOperand operator rightOperand
        
        // Find left operand (go left from operator)
        let leftIdx = startIdx - 1;
        let rightIdx = startIdx + 1;
        
        // Collect left operand tokens
        const leftOperands: token[] = [];
        while (leftIdx >= 0 && leftOperands.length < 3) {
            leftOperands.unshift(tokens[leftIdx]);
            leftIdx--;
        }
        
        // Collect right operand tokens
        const rightOperands: token[] = [];
        while (rightIdx < tokens.length && rightOperands.length < 3) {
            rightOperands.push(tokens[rightIdx]);
            rightIdx++;
        }
        
        // Check if either side is a boolean being used arithmetically
        const leftIsBoolean = leftOperands.some(t => 
            t.category === "KEYWORD" && (t.lexeme === "true" || t.lexeme === "false")
        );
        const rightIsBoolean = rightOperands.some(t => 
            t.category === "KEYWORD" && (t.lexeme === "true" || t.lexeme === "false")
        );
        
        if (this.rules.requireTypeChecking && (leftIsBoolean || rightIsBoolean)) {
            // Find the operator
            const opToken = tokens[startIdx];
            this.errors.push({
                category: SemanticErrorCategory.INVALID_OPERAND,
                message: `Invalid use of ${leftIsBoolean ? "boolean" : "integer"} operand with ${opToken.lexeme} operator`,
                line: opToken.line,
                column: opToken.column,
                hint: "Use arithmetic operators with integer/real operands, boolean operators with boolean values",
            });
        }
    }

    // Add a symbol to the symbol table and declared identifiers map
    private addSymbol(entry: SymbolTableEntry): void {
        this.symbolTable.push(entry);
        this.declaredIdentifiers.set(entry.name, entry);
    }

    // Get the current symbol table
    getSymbolTable(): SymbolTableEntry[] {
        return this.symbolTable;
    }

    // Get the errors found
    getErrors(): SemanticError[] {
        return this.errors;
    }
}

// Export the analyzer
export default SemanticAnalyzer;