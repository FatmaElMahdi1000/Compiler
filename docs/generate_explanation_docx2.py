"""Second Word doc: remaining phases (Parser + Semantic) with REAL code excerpts embedded."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = r"E:\00_AASTM_ Computer Science\03_TERM 3_Year2\System Programming\After Mid Term\Explanation"
IMGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "explanation2_images")
os.makedirs(IMGDIR, exist_ok=True); os.makedirs(BASE, exist_ok=True)

def src_lines(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read().splitlines()

def excerpt(rel, a, b):  # 1-based inclusive
    ls = src_lines(rel)
    return "\n".join(ls[a-1:b])

# ---------- diagrams ----------
def box(ax, xy, w, h, text, fc="#EFF6FF", ec="#2563EB"):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                                linewidth=1.5, edgecolor=ec, facecolor=fc))
    ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=11)

def arrow(ax, a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=1.6, color="#374151"))

def vflow(fname, title, steps, colors=None):
    h = max(4.5, 0.95*len(steps)+1.2)
    fig, ax = plt.subplots(figsize=(12, h))
    ax.set_xlim(0, 12); ax.set_ylim(0, h); ax.axis("off"); ax.set_title(title, fontsize=15, fontweight="bold")
    y = h - 1.5
    for i, s in enumerate(steps):
        fc, ec = (colors[i % len(colors)] if colors else ("#EFF6FF", "#2563EB"))
        box(ax, (1.6, y), 8.8, 0.62, s, fc=fc, ec=ec)
        if i < len(steps)-1: arrow(ax, (6, y), (6, y-0.28))
        y -= 0.95
    fig.tight_layout(); fig.savefig(os.path.join(IMGDIR, fname), dpi=170, bbox_inches="tight"); plt.close(fig)

vflow("parser_workflow.png", "Parser Workflow (Recursive Descent on Scanner Tokens)", [
    "POST /api/v1/parser { tokens }  (preferred)  OR  { sourceCode } fallback tokenize",
    "ParserService.parseTokens(tokens) -> new Parser(tokens)",
    "Constructor appends $end EOF marker",
    "parseProgram -> parseStmtList -> parseStmt (dispatch by lookahead)",
    "parseDecl / parseAssign / parseIf / parseWhile / parseFor / parseBlock",
    "parseCond -> parseExpr -> parseTerm -> parseFactor (precedence)",
    "log() records LMD derivation steps; error() records line/col errors",
    "Return { valid, errors, derivation }",
], colors=[("#EFF6FF","#2563EB"),("#ECFDF5","#059669")])

vflow("semantic_workflow.png", "Semantic Workflow (Two Passes over Scanner Tokens)", [
    "POST /api/v1/semantic { tokens }",
    "Pass 1: build symbol table from type declarations (int/float/double/char/var)",
    "Pass 1 also reports duplicate_declaration",
    "Pass 2: undeclared_variable check for every IDENTIFIER token",
    "Pass 2: type_incompatibility (boolean literal with + - * /)",
    "Pass 2: invalid_condition for if / while / for without comparison",
    "Return { valid, errors, symbolTable } (scope always global)",
], colors=[("#EFF6FF","#2563EB"),("#FEF3C7","#D97706"),("#FEE2E2","#DC2626")])

vflow("remaining_pipeline.png", "Remaining Phases Pipeline (Lexer output is the input)", [
    "Scanner output: tokens[] {lexeme, category, line, column}",
    "Parser: POST /api/v1/parser { tokens } -> parseTokens() -> derivation",
    "Semantic: POST /api/v1/semantic { tokens } -> analyze() -> errors + symbolTable",
    "Frontend (index.html): run lexer, then parser(tokens), then semantic(tokens)",
    "Each phase shown in its own panel (tokens / derivation / semantic errors)",
], colors=[("#EFF6FF","#2563EB"),("#ECFDF5","#059669"),("#FEF3C7","#D97706")])
print("diagrams ok")

# ---------- docx helpers (same RTL approach as doc 1) ----------
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.2

def set_rtl(p, align="right"):
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement("w:bidi"); b.set(qn("w:val"), "1"); pPr.append(b)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if align == "right" else WD_ALIGN_PARAGRAPH.LEFT
    return p

def run_rtl(p, text, bold=False, italic=False, size=12, color=None):
    r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor(*color)
    rPr = r._r.get_or_add_rPr(); rtl = OxmlElement("w:rtl"); rtl.set(qn("w:val"), "1"); rPr.append(rtl)
    return r

def heading(text, level=1):
    p = doc.add_paragraph(); set_rtl(p)
    run_rtl(p, text, bold=True, size={1:18,2:15,3:13}.get(level,12), color=(0x1F,0x4E,0x79))
    p.paragraph_format.space_before = Pt(14 if level==1 else 10); p.paragraph_format.space_after = Pt(6)
    return p

def para(text, quote=False, bold=False):
    p = doc.add_paragraph(); set_rtl(p)
    if quote:
        p.paragraph_format.right_indent = Cm(0.6); p.paragraph_format.left_indent = Cm(0.4)
        run_rtl(p, text, italic=True, color=(0x37,0x47,0x4F))
    else:
        run_rtl(p, text, bold=bold)
    return p

def bullet(text):
    p = doc.add_paragraph(style="List Bullet"); set_rtl(p); run_rtl(p, text); return p

def code_title(text):
    p = doc.add_paragraph(); set_rtl(p, "left")
    r = p.add_run(text); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x1D,0x4E,0xD8)
    return p

def code_block(rel, a, b):
    code_title(f"{rel}  (lines {a}-{b})")
    p = doc.add_paragraph(); set_rtl(p, "left")
    r = p.add_run(excerpt(rel, a, b)); r.font.name = "Consolas"; r.font.size = Pt(8.5)
    p.paragraph_format.left_indent = Cm(0.4); p.paragraph_format.space_after = Pt(8)
    return p

def code(text):
    p = doc.add_paragraph(); set_rtl(p, "left")
    r = p.add_run(text); r.font.name = "Consolas"; r.font.size = Pt(9)
    p.paragraph_format.left_indent = Cm(0.4); p.paragraph_format.space_after = Pt(8)
    return p

def add_img(path, caption):
    doc.add_picture(path, width=Inches(6.3))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(); set_rtl(p); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_rtl(p, caption, italic=True, size=10, color=(0x6B,0x72,0x80))

def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Light List Accent 1"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; run_rtl(p, h, bold=True, size=11)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; p = cells[i].paragraphs[0]; set_rtl(p); run_rtl(p, str(v), size=11)
    doc.add_paragraph("")

P = "src/modules/parser/application/parser-service.ts"
S = "src/modules/semantic/application/semantic-service.ts"

# ---------- title ----------
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run_rtl(p, "شرح باقي المراحل: Parser و Semantic Analysis", bold=True, size=23, color=(0x1F,0x4E,0x79))
p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
run_rtl(p2, "المرحلة الثانية والثالثة — مع الكود الحقيقي من المشروع داخل الملف", bold=True, size=14)
para("هذا الملف الثاني من شرح المشروع للدكتور. الملف الأول يغطي Lexer و LexicalDefinitions؛ أما هذا الملف فيغطي بقية المراحل (Parser ثم Semantic) وعلاقتهما بالـ Scanner، وكل كتلة كود مدمجة هنا مأخوذة حرفيًا من ملفات المشروع الحالية مع رقم السطر.")
add_img(os.path.join(IMGDIR, "remaining_pipeline.png"), "Workflow: مخرجات الـ Scanner (tokens) هي مدخلات الـ Parser والـ Semantic.")
doc.add_page_break()

# ================= PARSER =================
heading("1) مرحلة الـ Parser (Syntax Analysis) — تقول إيه؟")
para("«الـ Parser هو المرحلة الثانية. بياخد الـ Tokens اللي طلعها الـ Scanner — مش الـ Source Code الخام — وبيتحقق إنها ماشية على الـ Grammar بتاع اللغة. الشغل بالـ Recursive Descent: دالة لكل قاعدة في الـ Grammar، وكل دالة بتسجل الخطوة في الـ Derivation Log، فبيطلع عندنا LMD Derivation واضح وأي خطأ بيجي معاه الـ Token المتوقع والـ Line والـ Column.»", quote=True)

heading("2) نقطة الدخول — الـ Route والـ Service", 1)
para("الـ Route يفضّل مسار الـ Tokens (شرط الـ Assignment)، ولا يقبل الـ Source Code إلا كـ Fallback:")
code_block("src/app/api/v1/parser/route.ts", 1, 32)
para("والـ Service فيه مسارين واضحين: `parseTokens` هو المسار الأساسي، و`parse` + `tokenizeFallback` مجرد احتياطي لو اتنده بـ Source Code فقط:")
code_block(P, 7, 23)

heading("3) قلب الـ Parser — الـ Constructor والمساعدات", 1)
para("أهم 3 أفكار هنا: (1) إضافة علامة نهاية `$end` حتى يتوقف التحليل بأمان، (2) `peek` للنظر في الـ Lookahead دون استهلاكه، (3) `log` و`error` هما اللي بيبنوا الـ Derivation والأخطاء:")
code_block(P, 43, 80)
para("«لاحظوا إن مفيش Arrays سحرية ولا Tables معقدة — الـ Parser شغال بـ Index واحد `i` بيتقدم على الـ Token Stream، وكل قرار بيتبني على الـ Lookahead الحالي بس. وده جوهر الـ Recursive Descent.»", quote=True)

heading("4) الـ Program والـ Dispatch على الـ Statement", 1)
code_block(P, 82, 104)
code_block(P, 106, 133)
para("«الدالة `parseStmt` هي الـ Dispatcher: بتشوف أول Token، فلو `int/float/...` تروح لـ Declaration، ولو `if` تروح لـ IfStmt، ولو Identifier تروح لـ Assignment. يعني كل Statement تبدأ بـ Token مميز — وده اللي بيخلي الـ Grammar من نوع LL.»", quote=True)

heading("5) الـ Declarations والـ Assignments", 1)
code_block(P, 135, 169)
code_block(P, 171, 183)
para("ملحوظة للدكتور: الـ Declaration تقبل Initializer (`int x = 5;`) وفواصل بين المعرفات (`int a, b;`) لأن `parseIdList` بتلف على الفواصل وتنادي `consumeIdentMaybeInit` لكل واحد.")

heading("6) جمل التحكم: If و While و For", 1)
code_block(P, 185, 208)
para("الـ `If` اختياري الـ Else Part، و`While` نفس الفكرة بدون Else:")
code_block(P, 210, 256)
para("«الـ For هو الـ Baseline المطلوب في الـ Assignment: `ForInit` قد يكون Declaration أو Assignment أو فارغًا، ثم الـ Condition، ثم الـ Update الذي يقبل `i = Expr` أو `i++`/`i--`. كل جزء له Log خاص به في الـ Derivation حتى يراه الدكتور في المخرجات.»", quote=True)
code_block(P, 258, 276)

heading("7) التعبيرات والأولوية (Precedence)", 1)
para("الـ Grammar مقسّم لثلاث طبقات حتى تتحقق الأولوية بدون جدول أولويات: Expr تجمع `+ -`، وداخلها Term تجمع `* / %`، وداخلها Factor للأرقام والمعرفات والأقواس:")
code_block(P, 278, 317)
add_img(os.path.join(IMGDIR, "parser_workflow.png"), "Workflow الـ Parser من الـ Tokens حتى الـ Derivation.")
table(["الدالة", "القاعدة", "دورها"], [
    ["parseProgram", "Program -> StmtList", "نقطة البداية، ويتحقق أن الباقي $end فقط"],
    ["parseStmt / parseStmtList", "StmtList -> Stmt StmtList | ε", "توزيع الجمل + تكرارها"],
    ["parseDecl / parseIdList", "DeclStmt -> Type IdList ;", "تعريفات بأنواع int/float/double/char"],
    ["parseAssign", "AssignStmt -> id = Expr ;", "إسناد"],
    ["parseIf / parseWhile / parseFor", "شرط + جملة/بلوك", "جمل التحكم (الـ For هي الأساس المطلوب)"],
    ["parseCond", "Cond -> Expr RelOp Expr", "مقارنات == != < > <= >="],
    ["parseExpr / parseTerm / parseFactor", "أولوية * / % فوق + -", "تعبيرات حسابية وأقواس"],
])
para("مثال Derivation حقيقي (من تشغيل فعلي):", bold=True)
code("1. Program -> StmtList\n2. Stmt -> DeclStmt\n3. DeclStmt -> Type IdList ;\n4. Type -> int\n...\n15. Stmt -> IfStmt\n16. IfStmt -> if ( Cond ) Stmt ElsePart\n17. Cond -> Expr RelOp Expr\n... RelOp -> > ...\nنتيجة: valid = true, errors = []")

# ================= SEMANTIC =================
heading("8) مرحلة الـ Semantic Analysis — تقول إيه؟")
para("«الـ Semantic هي المرحلة الثالثة. الـ Syntax بيقول إن الكود «مكتوب صح»، لكن الـ Semantic بيقول هل هو «له معنى»؟ بياخد نفس الـ Tokens بتاعة الـ Scanner وبيشتغل في تمريرتين: الأولى تبني جدول الرموز من الـ Declarations، والتانية تلف على كل Token وتتحقق من القواعد.»", quote=True)
code_block("src/app/api/v1/semantic/route.ts", 1, 23)
add_img(os.path.join(IMGDIR, "semantic_workflow.png"), "Workflow الـ Semantic: تمريرتان (بناء الجدول، ثم فحص القواعد).")

heading("9) التمريرة الأولى — بناء الـ Symbol Table", 1)
code_block(S, 9, 48)
para("النقاط للدكتور: (1) الـ Types المعترف بها `int/float/double/char` إضافة إلى `var` التي تأخذ النوع الافتراضي `integer`، (2) الـ Scope دائمًا `global` في النسخة الحالية (لا يوجد Nested Scope)، (3) الـ Initializer يُتخطى حتى لا تُحسب قيمته كتعريف جديد، (4) التكرار يُكتشف فورًا عبر `Set` الـ Declared.")
heading("10) التمريرة الثانية — فحص القواعد (الكود كاملًا)", 1)
code_block(S, 50, 75)
code_block(S, 77, 117)
table(["Category", "القاعدة", "مثال"], [
    ["undeclared_variable", "Identifier مستخدم دون تعريف سابق", "x = 5; بدون int x;"],
    ["duplicate_declaration", "نفس الاسم يُعرَّف مرتين", "int x; int x;"],
    ["type_incompatibility", "Boolean Literal مع عامل حسابي + - * /", "x = true + 1;"],
    ["invalid_condition", "شرط if/while/for بدون عامل مقارن", "if (x) { ... }"],
])
para("كل خطأ يحمل: category، message، identifier (إن وُجد)، line، وhint إرشادي. والنتيجة: { valid: errors.length === 0, errors, symbolTable }.")

# ================= FRONTEND / PIPELINE =================
heading("11) ربط المراحل في الـ Frontend (الـ Pipeline العملي)", 1)
para("الواجهة تنفذ المراحل بالترتيب صراحة: أولًا الـ Lexer، ثم ترسل Tokens الناتجة إلى الـ Parser، ثم إلى الـ Semantic — وهذا الكود هو الدليل العملي على الـ Pipeline:")
code_block("public/index.html", 162, 195)
para("«لاحظوا السطر الأساسي: `const parse = await postJson('/api/v1/parser', { tokens, sourceCode });` — الـ Parser يستلم الـ Tokens من الـ Scanner مباشرة. ثم الـ Semantic بنفس الطريقة. كل مرحلة لها لوحة عرض مستقلة حتى يميز المستخدم أخطاء المعجم عن أخطاء النحو عن أخطاء الدلالة.»", quote=True)

heading("12) أمثلة اختبار جاهزة للعرض على الدكتور", 1)
table(["الحالة", "الكود", "النتيجة المتوقعة"], [
    ["Valid (if)", "int x; int y; x = 5; y = x + 2; if (y > 5) { x = x + 1; }", "كل المراحل ناجحة + Derivation"],
    ["Valid (for)", "int i; int sum; sum = 0; for (i = 0; i < 10; i = i + 1) { sum = sum + i; }", "ForStmt في الـ Derivation، بلا أخطاء"],
    ["Syntax Error", "int x; x = 5  if (x > 0 { x = x + 1; }", "Expected ';' ثم Expected ')' مع line/col"],
    ["Semantic Error", "x = 5;", "undeclared_variable: x"],
    ["Semantic Error", "int x; int x;", "duplicate_declaration: x"],
])
para("الخاتمة الجاهزة: «باختصار، الـ Scanner يحوّل النص إلى Tokens، والـ Parser يتحقق من شكليتها على الـ Grammar مع Derivation، والـ Semantic يتحقق من معناها عبر جدول الرموز — وكل مرحلة تستهلك مخرجات اللي قبلها حرفيًا كما هو موضح في الكود المدمج أعلاه.»", quote=True)

out = os.path.join(BASE, "Project_Explanation_Parser_Semantic_With_Code.docx")
doc.save(out)
print("saved:", out, os.path.getsize(out))
