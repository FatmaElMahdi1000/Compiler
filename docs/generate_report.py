from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from datetime import date

doc = Document()

def set_normal():
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(11)
    pf = style.paragraph_format
    pf.space_after = Pt(6)
    pf.line_spacing = 1.15

set_normal()

def title_page():
    for _ in range(2):
        doc.add_paragraph('')
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Mini Compiler Project')
    run.bold = True
    run.font.size = Pt(26)
    run.font.color.rgb = RGBColor(0x1F,0x4E,0x79)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Front-End Compiler Simulator (Scanner, Parser, Semantic Analyzer)')
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x44,0x44,0x44)

    doc.add_paragraph('')
    info = [
        ('Course:', 'CS621 – Systems Programming'),
        ('Project Title:', 'Compiler Design and Implementation – Front-End Compiler Simulator with Optional Back-End Extensions'),
        ('Student Name(s):', '[Add Student Name(s)]'),
        ('Student ID(s):', '[Add Student ID(s)]'),
        ('Submission Date:', date.today().strftime('%B %d, %Y')),
    ]
    t = doc.add_table(rows=len(info), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i,(k,v) in enumerate(info):
        t.rows[i].cells[0].text = k
        t.rows[i].cells[1].text = v
        t.rows[i].cells[0].paragraphs[0].runs[0].bold = True
    doc.add_page_break()

def h1(text):
    p = doc.add_paragraph(text)
    p.style = 'Heading 1'
    return p

def h2(text):
    p = doc.add_paragraph(text)
    p.style = 'Heading 2'
    return p

def h3(text):
    p = doc.add_paragraph(text)
    p.style = 'Heading 3'
    return p

def para(text, bold=False, italic=False, size=11, space_before=0, space_after=6):
    p = doc.add_paragraph()
    if space_before:
        p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    return p

def bullet(text, level=0):
    p = doc.add_paragraph(text, style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.63 * (level+1))
    p.paragraph_format.space_after = Pt(2)
    return p

def nbullet(text, level=0):
    p = doc.add_paragraph(text, style='List Number')
    p.paragraph_format.left_indent = Cm(0.63 * (level+1))
    p.paragraph_format.space_after = Pt(2)
    return p

def codeblock(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    p.paragraph_format.left_indent = Cm(0.5)
    return p

def add_table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light List Accent 1'
    hdr = t.rows[0].cells
    for i,h in enumerate(headers):
        hdr[i].text = h
        hdr[i].paragraphs[0].runs[0].bold = True
    for row in rows:
        rc = t.add_row().cells
        for i,v in enumerate(row):
            rc[i].text = str(v)
    doc.add_paragraph('')
    return t

def add_image(path, caption, width=6.5):
    doc.add_picture(path, width=Inches(width))
    last = doc.paragraphs[-1]
    last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True
    p.runs[0].font.size = Pt(9)

title_page()

# 1 Cover page done
h1('1. Cover Page')
para('This report is submitted for the Mini Compiler / Front-End Compiler Simulator project (CS621 Systems Programming). The cover page includes the project title, course, student name(s), ID(s), and submission date.')

h1('2. Introduction and Project Objectives')
para('This project implements a front-end compiler simulator for a defined subset of the C programming language. The simulator demonstrates how source code is processed through the main compiler front-end phases: lexical analysis (scanning), syntax analysis (parsing), and semantic analysis. The implementation follows a modular pipeline where the output of one phase is used by the next phase.')
h2('Project Objectives')
bullet('Understand the roles of the lexical, syntax, and semantic analysis phases of a compiler.')
bullet('Design a Context-Free Grammar (CFG) for a defined subset of C.')
bullet('Implement a lexical analyzer that recognizes tokens and maintains a symbol table.')
bullet('Implement a parser that checks syntactic correctness and explains the derivation/parsing process.')
bullet('Implement semantic checks and report meaningful errors.')
bullet('Document the design, implementation, test cases, and results clearly.')
h2('Pipeline Requirement (Implemented)')
para('The system works as a pipeline: Source Code -> Scanner (tokens/errors/symbols) -> Parser (consumes scanner tokens, produces derivation/syntax errors) -> Semantic Analyzer (consumes tokens, produces semantic errors/symbol table). The parser consumes the token stream produced by the scanner and does not independently validate the raw source with unrelated hard-coded checks.')

h1('3. Supported C-Language Subset and Assumptions')
para('The simulator processes a clearly defined subset of C. The baseline required constructs are supported: variable declarations, arithmetic expressions, assignment statements, and a for loop. Additional control-flow constructs (if/else, while, blocks) are also supported.')
h2('Supported Constructs')
add_table(['Category','Supported Subset / Examples'], [
    ['Primitive data types','int, float, double, char (baseline: int and float)'],
    ['Variable declarations','int x;  float y, z;  int a = 5;'],
    ['Identifiers','C-style identifiers: letter/_ followed by letters/digits/_ (e.g., x, sum1, _count)'],
    ['Numeric constants','Integer and floating-point constants (e.g., 10, 3.14)'],
    ['Arithmetic operators','+  -  *  /  %'],
    ['Assignment','= (e.g., x = a + b;)'],
    ['Relational operators','==  !=  <  >  <=  >= (used in conditions)'],
    ['For loop','for (i = 0; i < 10; i = i + 1) { ... }  (also supports declaration init)'],
    ['If/else (extra)','if (x > 0) { ... } else { ... }'],
    ['While (extra)','while (x < 10) { ... }'],
    ['Blocks / delimiters','{ } ( ) ; ,'],
    ['Comments (lexical)','// line comment and /* block comment */'],
])
h2('Assumptions')
bullet('The input is a C-like source program in the supported subset (not full ANSI C).')
bullet('A statement terminator semicolon is required where specified by the grammar.')
bullet('Conditions in if/while/for are relational comparisons of expressions (e.g., x < 10).')
bullet('The scanner uses DB lexical definitions when available and has built-in fallback rules for common C tokens, so it remains usable even if DB is unavailable.')
bullet('Semantic type checking is basic (declared type tracking, undeclared/duplicate checks, simple compatibility/condition checks).')

h1('4. CFG and Explanation of Production Rules')
para('The following CFG defines the implemented subset. It covers declarations, arithmetic expressions (with precedence and parentheses), assignments, and control-flow statements (for/while/if/block). This grammar matches the parser implementation (recursive-descent / LL-style) that consumes scanner tokens and emits derivation steps.')
h2('CFG (Implemented)')
codeblock('Program      -> StmtList')
codeblock('StmtList     -> Stmt StmtList | ε')
codeblock('Stmt         -> DeclStmt | AssignStmt | IfStmt | WhileStmt | ForStmt | Block | ";"')
codeblock('DeclStmt     -> Type IdList ";"')
codeblock('Type         -> "int" | "float" | "double" | "char"')
codeblock('IdList       -> id IdTail')
codeblock('IdTail       -> "=" Expr ("," id ("=" Expr)?) * | ("," id ("=" Expr)?) * | ε')
codeblock('AssignStmt   -> id "=" Expr ";"')
codeblock('IfStmt       -> "if" "(" Cond ")" Stmt ElsePart')
codeblock('ElsePart     -> "else" Stmt | ε')
codeblock('WhileStmt    -> "while" "(" Cond ")" Stmt')
codeblock('ForStmt      -> "for" "(" ForInit ";" CondOpt ";" ForUpdate ")" Stmt')
codeblock('ForInit      -> Type id ("=" Expr)? | id "=" Expr | ε')
codeblock('CondOpt      -> Cond | ε')
codeblock('ForUpdate    -> id "=" Expr | id "++" | id "--" | Expr | ε')
codeblock('Cond         -> Expr RelOp Expr')
codeblock('RelOp        -> "==" | "!=" | "<" | ">" | "<=" | ">="')
codeblock('Expr         -> Term ExprTail')
codeblock('ExprTail     -> ("+" | "-") Term ExprTail | ε')
codeblock('Term         -> Factor TermTail')
codeblock('TermTail     -> ("*" | "/" | "%") Factor TermTail | ε')
codeblock('Factor       -> id | num | "(" Expr ")"')
codeblock('Block        -> "{" StmtList "}"')
h2('Explanation of Production Rules')
add_table(['Rule / Group','Explanation'], [
    ['Program / StmtList','A program is a sequence of statements. StmtList is recursive, allowing zero or more statements.'],
    ['DeclStmt / Type / IdList','Supports C-style declarations with a type followed by one or more identifiers, optional initialization, and a semicolon.'],
    ['AssignStmt','An identifier is assigned the value of an arithmetic expression: id = Expr ;'],
    ['Expr / Term / Factor','Implements arithmetic precedence: (*,/,% ) bind tighter than (+,-). Parentheses override precedence.'],
    ['Cond / RelOp','A condition compares two expressions using a relational operator (used by if/while/for).'],
    ['IfStmt / ElsePart','Supports if(condition) statement with optional else branch.'],
    ['WhileStmt','Supports while(condition) statement.'],
    ['ForStmt','Supports for(init; cond; update) statement including declaration/assignment init and update expression.'],
    ['Block','A block groups statements inside { } and contains a StmtList.'],
])

h1('5. System Architecture and Implementation Tools')
para('The project follows a modular architecture. Each compiler phase is implemented as a module with a consistent design (application service, domain types, infrastructure/drizzle repo, HTTP handler/route). The frontend calls Next.js API routes which invoke the phase services.')
h2('Implementation Tools')
add_table(['Tool / Technology','Use'], [
    ['TypeScript + Node.js','Main implementation language/runtime'],
    ['Next.js (App Router)','Web app framework, API routes, dev server'],
    ['PostgreSQL + Drizzle ORM','Lexical definitions storage and scan-result persistence'],
    ['Zod','Schema/validation utilities in domain/shared modules'],
    ['HTML/CSS/JavaScript','Simple frontend (public/index.html) showing all phases'],
    ['python-docx / matplotlib','Report and workflow diagram generation'],
])
h2('Architecture / Workflow Diagram')
add_image('docs/workflow-full.png', 'Figure 1: Full project workflow (Source -> Lexer -> Parser -> Semantic -> Frontend).', width=6.8)
h2('Program Quality and Demonstration (15%)')
para('This section clarifies how the project addresses the Program quality and demonstration (15%) assessment component (organization, usability, robustness, build/run instructions and demonstration).')
add_table(['Criterion','How it is addressed'], [
    ['Organization','Modular code structure per phase (lexer/parser/semantic/lexicaldefinitions) with application, infrastructure, domain and API layers; consistent naming and barrel exports.'],
    ['Usability','Simple web UI (public/index.html) that accepts C source code and shows Phase 1/2/3 outputs separately (tokens, symbol table, lexical errors, derivation, syntax/semantic errors).'],
    ['Robustness','Input validation in APIs; parser reports unexpected tokens with line/column; scanner has fallback token rules and DB access is best-effort so scanning works even if DB is unavailable.'],
    ['Build/run instructions','See Section 5.1 below (commands, URLs, and API endpoints).'],
    ['Demonstration','A test script/video can follow the UI steps: load sample -> run analysis -> show lexical/syntax/semantic outputs -> run invalid cases (see Section 9).'],
])
h2('5.1 Build / Run Instructions')
para('Prerequisites: Node.js and npm installed. (Optional) PostgreSQL if you want DB-backed lexical definitions and scan persistence; the scanner still works with fallback rules when DB is not available.')
codeblock('1) Install dependencies:  npm install')
codeblock('2) Start dev server:      npm run dev')
codeblock('3) Open frontend:         http://localhost:3002/  (redirects to /index.html)')
codeblock('4) Add definition page:   http://localhost:3002/add.html')
para('If port 3002 is already in use, stop the existing process first (Windows PowerShell):')
codeblock('netstat -ano | findstr :3002   -> note PID')
codeblock('taskkill /PID <PID> /F')
codeblock('npm run dev')
para('Main API endpoints (used by the frontend):')
add_table(['Endpoint','Method','Purpose'], [
    ['/api/v1/lexer','POST','Scan source code; returns tokens, lexical errors, symbol table'],
    ['/api/v1/parser','POST','Parse scanner tokens; returns syntax validity, derivation steps, syntax errors'],
    ['/api/v1/semantic','POST','Analyze scanner tokens; returns semantic errors and semantic symbol table'],
    ['/api/v1/definition/all-definitions','GET','List lexical definitions (DB)'],
    ['/api/v1/definition/add','POST','Add a lexical definition (DB)'],
])

h1('6. Lexical Analyzer Design, Token Definitions, and Symbol Table')
para('The lexical analyzer (scanner) reads the source code and converts it into a sequence of tokens. It also collects lexical errors and a symbol table of identifiers. The implementation is in the lexer module; the API route receives source code and returns the scan result.')
h2('Lexer Workflow Diagram')
add_image('docs/workflow-lexer.png', 'Figure 2: Lexer/Scanner module workflow and relation to lexical definitions.', width=6.8)
h2('Design')
bullet('Input: source code string.')
bullet('Preprocessing: fetch lexical definitions from DB (best-effort). Definitions map is used for known lexemes/categories.')
bullet('Tokenization: regex-based scanner extracts comments, strings, numbers, identifiers, operators, and delimiters; tracks line/column.')
bullet('Classification: DB definition category first; fallback rules for common C keywords/operators/delimiters/literals if not found.')
bullet('Errors: unterminated comment/string, invalid numeric literal, unrecognized character/lexeme reported with line/column.')
bullet('Persistence: scan result is saved through lexerImpl.saveScan() (Drizzle repo), called by LexerService.scan().')
h2('Token Definitions (Supported)')
add_table(['Token Category','Examples / Pattern'], [
    ['KEYWORD','int, float, double, char, void, if, else, for, while, do, return, break, continue (and DB-defined keywords)'],
    ['IDENTIFIER','[A-Za-z_][A-Za-z0-9_]* (e.g., x, sum1)'],
    ['INTEGER_LITERAL','[0-9]+ (e.g., 0, 10)'],
    ['FLOAT_LITERAL','[0-9]+.[0-9]+ (e.g., 3.14)'],
    ['STRING_LITERAL','"...", \'...\''],
    ['ASSIGNMENT_OPERATOR','='],
    ['ARITHMETIC_OPERATOR','+  -  *  /  %  ++  --'],
    ['RELATIONAL_OPERATOR','==  !=  <  >  <=  >='],
    ['SEPARATOR / DELIMITER','( ) { } [ ] ; ,'],
    ['UNKNOWN / LEXICAL ERROR','Any unrecognized symbol/invalid token'],
])
h2('Symbol Table (Scanner Output)')
para('The scanner symbol table stores identifiers found during scanning (name, line, column). The semantic phase builds a richer symbol table (name, type, scope, line, column) from declarations.')
add_table(['Field','Description'], [
    ['name','Identifier name'],
    ['line','Line number where identifier was found'],
    ['column','Column number where identifier was found'],
])

h1('7. Parser Design and Detailed Parsing Example')
para('The parser performs syntax analysis on the token stream produced by the scanner. It uses a recursive-descent LL-style implementation aligned with the documented CFG and produces left-most-derivation-style parsing steps (production applications) and syntax errors.')
h2('Design')
bullet('Input: token array from scanner (preferred). The /api/v1/parser route accepts tokens and passes them to ParserService.parseTokens().')
bullet('Method: recursive-descent (LL-style) with CFG productions for declarations, assignments, expressions, if/else, while, for, and blocks.')
bullet('Output: {valid, errors[], derivation[]}.')
bullet('Error handling: reports expected token / unexpected token with line and column; continues safely where possible.')
bullet('Pipeline compliance: parser consumes scanner tokens (no independent raw-source-only validation as the main path).')
h2('Detailed Parsing Example')
para('Input source code:')
codeblock('int x;\nx = 5;\nif (x > 0) {\n  x = x + 1;\n}')
para('Scanner (summary): produces tokens for int, x, ;, x, =, 5, ;, if, (, x, >, 0, ), {, x, =, x, +, 1, ;, }. Parser consumes these tokens.')
para('Parser derivation steps (actual style produced by the program):')
codeblock('1. Program -> StmtList')
codeblock('2. Stmt -> DeclStmt')
codeblock('3. DeclStmt -> Type IdList ;')
codeblock('4. Type -> int')
codeblock('5. IdList -> id IdTail')
codeblock('6. IdTail -> x')
codeblock('7. Stmt -> AssignStmt')
codeblock('8. AssignStmt -> id = Expr ;')
codeblock('9. Expr -> Term ExprTail')
codeblock('10. Term -> Factor TermTail')
codeblock('11. Factor -> num (5)')
codeblock('...')
codeblock('15. Stmt -> IfStmt')
codeblock('16. IfStmt -> if ( Cond ) Stmt ElsePart')
codeblock('17. Cond -> Expr RelOp Expr')
codeblock('... Factor -> id (x) ... RelOp -> > ... Factor -> num (0) ...')
codeblock('29. Stmt -> Block')
codeblock('30. Block -> { StmtList }')
codeblock('... assignment inside block ...')
codeblock('Result: VALID (no syntax errors)')
h2('Syntax Error Example')
para('Input with missing semicolon and missing parenthesis:')
codeblock('int x;\nx = 5\nif (x > 0 { x = x + 1; }')
para('Reported syntax errors (example):')
codeblock("Expected ';' at line 3, col 1 (found 'if')")
codeblock("Expected ')' at line 3, col 11 (found '{')")

h1('8. Semantic Rules and Error-Detection Approach')
para('The semantic analyzer consumes the scanner token stream and checks meaning-related rules that are not captured by syntax alone. It builds a semantic symbol table from declarations and reports semantic diagnostics.')
h2('Semantic Rules Implemented')
add_table(['Rule','Description / Example'], [
    ['Undeclared variable','Using an identifier that was not declared (e.g., x = 5; with no declaration).'],
    ['Duplicate declaration','Declaring the same identifier again in the same scope (e.g., int x; int x;).'],
    ['Type incompatibility (basic)','Invalid combination in expressions/assignments where detected (basic checks).'],
    ['Invalid operand/operator use','Invalid operand/operator combinations according to supported rules (basic checks).'],
    ['Invalid control condition','if/while/for condition must contain a relational comparison (e.g., x < 10). Empty for-condition is allowed.'],
    ['Symbol table construction','Collect declared identifiers with type/scope/position for later checks.'],
])
h2('Error Reporting Format')
para('For each semantic error, the analyzer reports: category, message, identifier (when applicable), line, and hint. The frontend displays these in the Semantic Analysis section.')
h2('Example Semantic Error')
codeblock('Input:  x = 5;')
codeblock("Output: [undeclared_variable] Undeclared variable: x (line 1) — Hint: Declare the variable")

h1('9. Testing Methodology, Test Inputs, Outputs, and Discussion')
para('Testing was performed through the web UI and by calling the APIs directly. The pipeline was tested end-to-end (scanner -> parser -> semantic). Both valid and invalid cases were used.')
h2('Testing Methodology')
bullet('Unit/manual API tests: POST /api/v1/lexer, POST /api/v1/parser (with tokens), POST /api/v1/semantic.')
bullet('UI integration tests: enter source code in index.html, run Analyze, verify all three phase panels.')
bullet('Negative tests: syntax errors and semantic errors to confirm diagnostics are reported clearly.')
h2('Test Cases and Results')
add_table(['Test ID','Input (summary)','Expected','Actual Result'], [
    ['T1 Valid','int x; x=5; if(x>0){x=x+1;}','Lex OK, Syntax VALID, Semantic VALID','PASS (tokens generated, derivation produced, no semantic errors)'],
    ['T2 Valid (for loop)','int i; int sum; sum=0; for(i=0;i<10;i=i+1){sum=sum+i;}','Valid syntax with for-loop','PASS (parser accepted for-loop; derivation includes ForStmt)'],
    ['T3 Syntax Error','x = 5 (missing ;) / if (x > 0 { ... }','Syntax errors with line/col','PASS (reported missing ";" and missing ")")'],
    ['T4 Syntax Error','int x y;','Syntax error','PASS (unexpected token / missing separator detected)'],
    ['T5 Semantic Error','x = 5; (undeclared)','Undeclared variable error','PASS (undeclared_variable reported for x)'],
    ['T6 Semantic Error','int x; int x;','Duplicate declaration','PASS (duplicate_declaration reported)'],
    ['T7 Lexical/Error token','int x; x = @;','Lexical error for invalid char/token','PASS (unrecognized lexeme reported by scanner)'],
])
h2('Discussion')
para('The simulator satisfies the core assignment pipeline and demonstrates all required front-end phases. The parser consumes scanner tokens and produces derivation steps, which makes the phase separation clear. The UI shows per-phase outputs for easy demonstration. Some semantic checks are basic by design; the project can be extended with stronger type inference and scope handling.')

h1('10. Bonus Phases (if implemented): 3AC Generation and Optimization')
para('Bonus phases were not implemented in this version.')
add_table(['Bonus Phase','Status','Notes'], [
    ['Phase 4: Intermediate Code Generation (3AC)','Not implemented','No 3AC generator added; future work.'],
    ['Phase 5: Intermediate-Code Optimization','Not implemented','No optimization passes added; future work.'],
])

h1('11. Conclusion, Limitations, and Possible Future Enhancements')
h2('Conclusion')
para('The project successfully implements a front-end compiler simulator for a C subset. It provides lexical analysis, syntax analysis, and semantic analysis connected as a pipeline. The frontend displays the outputs of each phase, and the parser produces derivation steps while consuming scanner tokens.')
h2('Limitations')
bullet('The supported language is a subset of C, not full C.')
bullet('Semantic analysis is basic (limited type system and scope model).')
bullet('Parser error recovery is simple (reports errors but may not recover optimally for all cases).')
bullet('No 3AC generation or optimization (bonus phases not implemented).')
h2('Possible Future Enhancements')
bullet('Implement full symbol-table scoping (nested blocks/functions).')
bullet('Add stronger type checking and conversions.')
bullet('Add LR/LL table artifacts or parse-tree visualization.')
bullet('Implement bonus 3AC generation and optimizations (constant folding, dead code elimination, etc.).')
bullet('Add automated test scripts and exportable test reports.')

doc.save('docs/Compiler_Project_Report.docx')
# also copy to root for convenience
doc.save('Compiler_Project_Report.docx')
print('report ok')
