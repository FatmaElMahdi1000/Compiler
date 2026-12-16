// Parser repository implementation following lexicalDefinitions pattern.
// NOTE: This repo receives TOKENS produced by the Lexer/Scanner.
// It must NOT tokenize source code itself - that is the Lexer's job only.
import {parserRepo} from '@/src/modules/parser/application/parser-repo.ts';
import {ParserOutput, ParserToken} from '@/src/modules/parser/domain/parser-domain.ts';

// Grammar implemented by the Parser class below (one method per non-terminal):
//   Program    -> StmtList  (Entire program consists of list of statment )
//   StmtList   -> Stmt StmtList | epsilon
//   Stmt       -> DeclStmt | AssignStmt | IfStmt | WhileStmt | ForStmt | Block | ";"
//   DeclStmt   -> Type IdList ";"
//   AssignStmt -> id "=" Expr ";"
//   IfStmt     -> "if" "(" Cond ")" Stmt ("else" Stmt)?
//   WhileStmt  -> "while" "(" Cond ")" Stmt
//   ForStmt    -> "for" "(" ForInit ";" CondOpt ";" ForUpdate ")" Stmt
//   Cond       -> Expr RelOp Expr
//   Expr       -> Term (("+"|"-") Term)*        (handled by ExprTail loop)
//   Term       -> Factor (("*"|"/"|"%") Factor)* (handled by TermTail loop)
//   Factor     -> id | num | "(" Expr ")"
//   Block      -> "{" StmtList "}"
const TYPE_KEYWORDS = new Set(['int', 'float', 'double', 'char']);
const REL_OPS = new Set(['==', '!=', '<', '>', '<=', '>=']);

// Interface implementation - recursive-descent parser over scanner tokens
export class parserDrizzleRepo implements parserRepo
{
    constructor() {}

    async parseTokens(tokens: ParserToken[]): Promise<ParserOutput> {
        return new Parser(tokens).parseProgram();
    }
}

class Parser {
    private pos = 0;
    private tokens: ParserToken[];
    private derivation: string[] = [];
    private errors: string[] = [];
    private step = 1;

    constructor(tokens: ParserToken[]) {
        // keep only meaningful tokens
        this.tokens = tokens.filter(t => t && t.lexeme !== undefined);
        if (this.tokens.length === 0 || this.tokens[this.tokens.length - 1].lexeme !== '$end') {
            const last = this.tokens[this.tokens.length - 1];
            this.tokens.push({ lexeme: '$end', category: 'EOF', line: last?.line ?? 1, column: (last?.column ?? 0) + 1 });
        }
    }

    private current(): ParserToken { return this.tokens[this.pos]; }
    private expectLexeme(lex: string): ParserToken | null {
        if (this.current()?.lexeme === lex) return this.tokens[this.pos++];
        this.fail(`Expected '${lex}'`, this.current());
        return null;
    }
    private expectCategory(cat: string): ParserToken | null {
        if (this.current()?.category === cat) return this.tokens[this.pos++];
        this.fail(`Expected ${cat}`, this.current());
        return null;
    }
    private fail(msg: string, t?: ParserToken) {
        const loc = t ? ` at line ${t.line}, col ${t.column} (found '${t.lexeme}')` : '';
        this.errors.push(msg + loc);
    }
    private record(s: string) { this.derivation.push(`${this.step++}. ${s}`); }

    parseProgram(): ParserOutput {
        this.record('Program -> StmtList');
        this.parseStmtList();
        if (this.current().lexeme !== '$end') {
            this.fail("Unexpected token after program end", this.current());
            // consume rest to avoid infinite loop
            while (this.current().lexeme !== '$end') this.pos++;
        }
        return { valid: this.errors.length === 0, errors: this.errors, derivation: this.derivation };
    }

    private parseStmtList() {
        // StmtList -> Stmt StmtList | ε
        while (this.current().lexeme !== '$end' && this.current().lexeme !== '}') {
            const before = this.pos;
            this.parseStmt();
            if (this.pos === before) { // safety
                this.fail('Unrecognized statement', this.current());
                this.pos++;
            }
        }
        this.record('StmtList -> ε');
    }

    private parseStmt() {
        const t = this.current();
        if (TYPE_KEYWORDS.has(t.lexeme)) {
            this.record('Stmt -> DeclStmt');
            this.parseDecl();
        } else if (t.lexeme === 'if') {
            this.record('Stmt -> IfStmt');
            this.parseIf();
        } else if (t.lexeme === 'while') {
            this.record('Stmt -> WhileStmt');
            this.parseWhile();
        } else if (t.lexeme === 'for') {
            this.record('Stmt -> ForStmt');
            this.parseFor();
        } else if (t.lexeme === '{') {
            this.record('Stmt -> Block');
            this.parseBlock();
        } else if (t.lexeme === ';') {
            this.record('Stmt -> ; (empty statement)');
            this.pos++;
        } else if (t.category === 'IDENTIFIER') {
            this.record('Stmt -> AssignStmt');
            this.parseAssign();
        } else {
            this.fail('Unexpected token', t);
            this.pos++;
        }
    }

    private parseDecl() {
        this.record('DeclStmt -> Type IdList ;');
        const typeTok = this.current();
        this.pos++; // type
        this.record(`Type -> ${typeTok.lexeme}`);
        this.parseIdList(true);
        this.expectLexeme(';');
    }

    private parseIdList(allowInit: boolean) {
        // id ( = Expr )? (, id ( = Expr )?)*
        if (this.current().category !== 'IDENTIFIER') {
            this.fail('Expected identifier in declaration', this.current());
            return;
        }
        this.record(`IdList -> id IdTail`);
        this.consumeIdentMaybeInit(allowInit);
        while (this.current().lexeme === ',') {
            this.pos++;
            this.consumeIdentMaybeInit(allowInit);
        }
    }

    private consumeIdentMaybeInit(allowInit: boolean) {
        const id = this.current();
        if (id.category !== 'IDENTIFIER') { this.fail('Expected identifier', id); return; }
        this.pos++;
        if (allowInit && this.current().lexeme === '=') {
            this.record(`IdTail -> ${id.lexeme} = Expr`);
            this.pos++;
            this.parseExpr();
        } else {
            this.record(`IdTail -> ${id.lexeme}`);
        }
    }

    private parseAssign() {
        this.record('AssignStmt -> id = Expr ;');
        const id = this.current();
        this.expectCategory('IDENTIFIER');
        if (this.current().lexeme === '=') {
            this.pos++;
        } else {
            this.fail("Expected '=' in assignment", this.current());
        }
        this.parseExpr();
        this.expectLexeme(';');
        if (id) this.record(`(assignment to ${id.lexeme})`);
    }

    private parseIf() {
        this.record("IfStmt -> if ( Cond ) Stmt ElsePart");
        this.expectLexeme('if');
        this.expectLexeme('(');
        this.parseCond();
        this.expectLexeme(')');
        this.parseStmt();
        if (this.current().lexeme === 'else') {
            this.record('ElsePart -> else Stmt');
            this.pos++;
            this.parseStmt();
        } else {
            this.record('ElsePart -> ε');
        }
    }

    private parseWhile() {
        this.record('WhileStmt -> while ( Cond ) Stmt');
        this.expectLexeme('while');
        this.expectLexeme('(');
        this.parseCond();
        this.expectLexeme(')');
        this.parseStmt();
    }

    private parseFor() {
        this.record('ForStmt -> for ( ForInit ; CondOpt ; ForUpdate ) Stmt');
        this.expectLexeme('for');
        this.expectLexeme('(');
        this.parseForInit();
        this.expectLexeme(';');
        if (this.current().lexeme !== ';') {
            this.record('CondOpt -> Cond');
            this.parseCond();
        } else {
            this.record('CondOpt -> ε');
        }
        this.expectLexeme(';');
        this.parseForUpdate();
        this.expectLexeme(')');
        this.parseStmt();
    }

    // ForInit -> Type id ("=" Expr)? | id "=" Expr | ε
    private parseForInit() {
        if (TYPE_KEYWORDS.has(this.current().lexeme)) {
            this.record('ForInit -> Decl');
            const typeTok = this.current(); this.pos++;
            this.record(`Type -> ${typeTok.lexeme}`);
            if (this.current().category === 'IDENTIFIER') {
                const id = this.current(); this.pos++;
                if (this.current().lexeme === '=') { this.pos++; this.record(`ForInit -> ${typeTok.lexeme} ${id.lexeme} = Expr`); this.parseExpr(); }
                else { this.record(`ForInit -> ${typeTok.lexeme} ${id.lexeme}`); }
            }
        } else if (this.current().category === 'IDENTIFIER') {
            const id = this.current(); this.pos++;
            if (this.current().lexeme === '=') { this.pos++; this.record(`ForInit -> ${id.lexeme} = Expr`); this.parseExpr(); }
            else { this.fail("Expected '=' in for-init", this.current()); }
        } else {
            this.record('ForInit -> ε');
        }
    }

    // ForUpdate -> id "=" Expr | id "++" | id "--" | Expr | ε
    private parseForUpdate() {
        if (this.current().lexeme === ')') {
            this.record('ForUpdate -> ε');
            return;
        }
        this.record('ForUpdate -> id = Expr');
        if (this.current().category === 'IDENTIFIER') {
            this.pos++;
            if (this.current().lexeme === '=') { this.pos++; this.parseExpr(); }
            else if (this.current().lexeme === '++' || this.current().lexeme === '--') { this.pos++; }
            else { this.parseExpr(); }
        } else {
            this.parseExpr();
        }
    }
    private parseBlock() {
        this.record('Block -> { StmtList }');
        this.expectLexeme('{');
        this.parseStmtList();
        this.expectLexeme('}');
    }

    private parseCond() {
        this.record('Cond -> Expr RelOp Expr');
        this.parseExpr();
        const t = this.current();
        if (REL_OPS.has(t.lexeme)) {
            this.record(`RelOp -> ${t.lexeme}`);
            this.pos++;
            this.parseExpr();
        } else {
            this.fail("Expected relational operator in condition", t);
        }
    }

    private parseExpr() {
        this.record('Expr -> Term ExprTail');
        this.parseTerm();
        while (this.current().lexeme === '+' || this.current().lexeme === '-') {
            const op = this.current().lexeme; this.pos++;
            this.record(`ExprTail -> '${op}' Term ExprTail`);
            this.parseTerm();
        }
        this.record('ExprTail -> ε');
    }

    private parseTerm() {
        this.record('Term -> Factor TermTail');
        this.parseFactor();
        while (this.current().lexeme === '*' || this.current().lexeme === '/' || this.current().lexeme === '%') {
            const op = this.current().lexeme; this.pos++;
            this.record(`TermTail -> '${op}' Factor TermTail`);
            this.parseFactor();
        }
        this.record('TermTail -> ε');
    }

    private parseFactor() {
        const t = this.current();
        if (t.category === 'IDENTIFIER') {
            this.record(`Factor -> id (${t.lexeme})`);
            this.pos++;
        } else if (t.category === 'INTEGER_LITERAL' || t.category === 'FLOAT_LITERAL' || t.category === 'NUMBER') {
            this.record(`Factor -> num (${t.lexeme})`);
            this.pos++;
        } else if (t.lexeme === '(') {
            this.record('Factor -> ( Expr )');
            this.pos++;
            this.parseExpr();
            this.expectLexeme(')');
        } else {
            this.fail('Expected identifier, number, or (expr)', t);
            this.pos++;
        }
    }
}
