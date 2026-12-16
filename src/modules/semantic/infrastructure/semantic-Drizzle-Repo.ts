// Semantic Drizzle repository implementation following lexicalDefinitions pattern
import {db} from 'src/db/client.ts';
import {semanticRepo} from '@/src/modules/semantic/application/semantic-repo.ts';
import {SemanticOutput} from '@/src/modules/semantic/domain/semantic-domain.ts';

// Interface implementation - fully executed functions
export class semanticDrizzleRepo implements semanticRepo
{
    async analyze(tokens: any[]): Promise<SemanticOutput> {
        const errors: any[] = [];
        const symbolTable: any[] = [];
        const declared = new Set<string>();
        
        // Phase 1: Build symbol table from declarations
        for (let i = 0; i < tokens.length; i++) {
            const t = tokens[i];
            if (t.category === 'KEYWORD' && t.lexeme.toLowerCase() === 'var') {
                i++;
                while (i < tokens.length && tokens[i].category === 'IDENTIFIER') {
                    const id = tokens[i].lexeme;
                    if (declared.has(id)) {
                        errors.push({ category: 'duplicate_declaration', message: `Duplicate declaration: ${id}`, identifier: id, line: tokens[i].line, hint: 'Variable already declared' });
                    } else {
                        declared.add(id);
                        symbolTable.push({ name: id, type: 'integer', line: tokens[i].line, column: tokens[i].column, scope: 'global' });
                    }
                    i++;
                }
                i--;
            }
        }
        
        // Phase 2: Check semantic errors
        for (let i = 0; i < tokens.length; i++) {
            const t = tokens[i];
            
            // Undeclared variables
            if (t.category === 'IDENTIFIER') {
                if (!declared.has(t.lexeme)) {
                    errors.push({ category: 'undeclared_variable', message: `Undeclared variable: ${t.lexeme}`, identifier: t.lexeme, line: t.line, hint: 'Declare the variable' });
                }
            }
            
            // Type incompatibility: boolean with arithmetic
            if (t.lexeme === '+' || t.lexeme === '-' || t.lexeme === '*' || t.lexeme === '/') {
                const left = tokens[i-1];
                const right = tokens[i+1];
                const leftBool = left && left.category === 'KEYWORD' && (left.lexeme === 'true' || left.lexeme === 'false');
                const rightBool = right && right.category === 'KEYWORD' && (right.lexeme === 'true' || right.lexeme === 'false');
                if (leftBool || rightBool) {
                    errors.push({ category: 'type_incompatibility', message: 'Type mismatch: boolean with arithmetic operator', line: t.line, hint: 'Use arithmetic operators with integer operands' });
                }
            }
            
            // Invalid condition: while/if without comparison
            if (t.lexeme === 'while' || t.lexeme === 'if') {
                let foundComparison = false;
                for (let j = i + 1; j < Math.min(i + 5, tokens.length); j++) {
                    if (tokens[j].lexeme === '>' || tokens[j].lexeme === '<' || tokens[j].lexeme === '==' || tokens[j].lexeme === '!=') {
                        foundComparison = true;
                        break;
                    }
                }
                if (!foundComparison) {
                    errors.push({ category: 'invalid_condition', message: `Invalid condition: expected boolean condition after ${t.lexeme}`, line: t.line, hint: 'Use a comparison expression (e.g., x > 0)' });
                }
            }
        }
        
        return {
            valid: errors.length === 0,
            errors,
            symbolTable,
        };
    }
}