// Semantic service following lexicalDefinitions pattern
import {semanticRepo} from '@/src/modules/semantic/application/semantic-repo.ts';
import {SemanticOutput} from '@/src/modules/semantic/domain/semantic-domain.ts';

export class SemanticService
{
    constructor(readonly repo: semanticRepo) {}

    async analyze(tokens: any[]): Promise<SemanticOutput>
    {
        const errors: any[] = [];
        const symbolTable: any[] = [];
        const declared = new Set<string>();
        
        // Phase 1: Build symbol table from declarations
        for (let i = 0; i < tokens.length; i++)
        {
            const t = tokens[i];
            const lex = (t.lexeme || '').toLowerCase();
            const isTypeDecl = t.category === 'KEYWORD' && (lex === 'var' || lex === 'int' || lex === 'float' || lex === 'double' || lex === 'char');
            if (isTypeDecl)
            {
                const declType = lex === 'var' ? 'integer' : lex;
                i++;
                while (i < tokens.length && tokens[i].category === 'IDENTIFIER')
                {
                    const id = tokens[i].lexeme;
                    if (declared.has(id))
                    {
                        errors.push({ category: 'duplicate_declaration', message: `Duplicate declaration: ${id}`, identifier: id, line: tokens[i].line, hint: 'Variable already declared' });
                    }
                    else
                    {
                        declared.add(id);
                        symbolTable.push({ name: id, type: declType, line: tokens[i].line, column: tokens[i].column, scope: 'global' });
                    }
                    i++;
                    // skip initializer / comma-separated declarators
                    if (tokens[i] && tokens[i].lexeme === '=') {
                        i++;
                        while (i < tokens.length && tokens[i].lexeme !== ',' && tokens[i].lexeme !== ';' && tokens[i].lexeme !== ')') i++;
                    }
                    if (tokens[i] && tokens[i].lexeme === ',') { i++; continue; }
                    break;
                }
                i--;
            }
        }
        
        // Phase 2: Check semantic errors
        for (let i = 0; i < tokens.length; i++)
        {
            const t = tokens[i];
            
            // Undeclared variables
            if (t.category === 'IDENTIFIER')
            {
                if (!declared.has(t.lexeme))
                {
                    errors.push({ category: 'undeclared_variable', message: `Undeclared variable: ${t.lexeme}`, identifier: t.lexeme, line: t.line, hint: 'Declare the variable' });
                }
            }
            
            // Type incompatibility: boolean with arithmetic
            if (t.lexeme === '+' || t.lexeme === '-' || t.lexeme === '*' || t.lexeme === '/')
            {
                const left = tokens[i-1];
                const right = tokens[i+1];
                const leftBool = left && left.category === 'KEYWORD' && (left.lexeme === 'true' || left.lexeme === 'false');
                const rightBool = right && right.category === 'KEYWORD' && (right.lexeme === 'true' || right.lexeme === 'false');
                if (leftBool || rightBool)
                {
                    errors.push({ category: 'type_incompatibility', message: 'Type mismatch: boolean with arithmetic operator', line: t.line, hint: 'Use arithmetic operators with integer operands' });
                }
            }
            
            // Invalid condition: while/if/for without comparison
            if (t.lexeme === 'while' || t.lexeme === 'if' || t.lexeme === 'for')
            {
                let foundComparison = false;
                let start = i + 1;
                let end = Math.min(i + 12, tokens.length);
                if (t.lexeme === 'for') {
                    // check the condition part (between first and second ';')
                    let j = i + 1;
                    while (j < tokens.length && tokens[j].lexeme !== ';') j++;
                    start = j + 1;
                    end = tokens.length;
                    for (let k = start; k < tokens.length && tokens[k].lexeme !== ';'; k++) end = k + 1;
                }
                for (let j = start; j < end; j++)
                {
                    const lx = tokens[j].lexeme;
                    if (lx === '>' || lx === '<' || lx === '==' || lx === '!=' || lx === '>=' || lx === '<=') {
                        foundComparison = true;
                        break;
                    }
                }
                // if for has empty condition, don't flag
                if (t.lexeme === 'for') {
                    const condTokens = tokens.slice(start, end).filter((x:any) => x.lexeme !== ';' && x.lexeme !== ')');
                    if (condTokens.length === 0) foundComparison = true;
                }
                if (!foundComparison)
                {
                    errors.push({ category: 'invalid_condition', message: `Invalid condition: expected boolean condition in ${t.lexeme} statement`, line: t.line, hint: 'Use a comparison expression (e.g., x > 0)' });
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