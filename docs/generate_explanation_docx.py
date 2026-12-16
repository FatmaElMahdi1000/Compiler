"""Generate Word doc from the Explanation markdown content (Arabic RTL) + diagram images."""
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

BASE = r"E:\00_AASTM_ Computer Science\03_TERM 3_Year2\System Programming\After Mid Term\Explanation"
IMGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "explanation_images")
os.makedirs(IMGDIR, exist_ok=True)
os.makedirs(BASE, exist_ok=True)

# ---------- diagrams ----------
def box(ax, xy, w, h, text, fc="#EEF2FF", ec="#3B82F6"):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                                linewidth=1.5, edgecolor=ec, facecolor=fc))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=10)

def arrow(ax, a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=1.6, color="#374151"))

def base_fig(title, w=13, h=6):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold")
    return fig, ax

# Diagram A: sequence (vertical)
fig, ax = base_fig("Sequence: Frontend -> Lexer Route -> LexicalDefinitions -> Lexer -> Parser/Semantic", h=7)
steps = [
    "Frontend: POST /api/v1/lexer { sourceCode }",
    "Lexer route: createDefinitionService().getDefinitions()",
    "definitionsRepoImpl: SELECT from lexical_definitions (DB)",
    "LexerService.scan(sourceCode, definitions)",
    "lexerImpl.scan: cache check -> Map -> regex -> classify",
    "LexerService calls lexerImpl.saveScan() -> INSERT Scanner_Result if new",
    "Return { tokens, errors, symbols }",
    "Frontend sends SAME tokens to Parser (parseTokens) and Semantic (analyze)",
]
y = 6.1
for s in steps:
    box(ax, (2.6, y), 7.8, 0.52, s, fc="#EFF6FF")
    if y > 0.9: arrow(ax, (6.5, y), (6.5, y - 0.18))
    y -= 0.72
fig.tight_layout(); fig.savefig(os.path.join(IMGDIR, "sequence.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

# Diagram B: layers / DI
fig, ax = base_fig("Module Layers (Dependency Injection)", h=6.2)
box(ax, (0.4, 4.6), 12.2, 0.9, "API Layer:  lexer route | parser route | semantic route | definition routes", fc="#F3F4F6", ec="#6B7280")
box(ax, (0.4, 3.1), 12.2, 1.1, "Application Layer:  LexerService | ParserService | SemanticService | LexicalDefinitionService\n        depends ONLY on repo interfaces (LexerRepo, parserRepo, semanticRepo, definitionsRepo)", fc="#DBEAFE")
box(ax, (0.4, 1.4), 12.2, 1.1, "Infrastructure Layer:  lexerImpl | parserDrizzleRepo | semanticDrizzleRepo | definitionsRepoImpl\n        Drizzle implementations of the interfaces above", fc="#DCFCE7", ec="#16A34A")
box(ax, (0.4, 0.2), 12.2, 0.8, "PostgreSQL:  lexical_definitions (definitions)   |   Scanner_Result (scan cache)", fc="#FEF3C7", ec="#D97706")
arrow(ax, (6.5, 4.6), (6.5, 4.2)); arrow(ax, (6.5, 3.1), (6.5, 2.5)); arrow(ax, (6.5, 1.4), (6.5, 1.0))
fig.tight_layout(); fig.savefig(os.path.join(IMGDIR, "layers.png"), dpi=170, bbox_inches="tight"); plt.close(fig)
print("diagrams ok")

# ---------- docx helpers ----------
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.2

def set_rtl(p, align="right"):
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement("w:bidi"); b.set(qn("w:val"), "1"); pPr.append(b)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if align == "right" else WD_ALIGN_PARAGRAPH.LEFT
    return p

def run_rtl(p, text, bold=False, italic=False, size=12, color=None, font=None):
    r = p.add_run(text)
    r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    if font: r.font.name = font
    if color: r.font.color.rgb = RGBColor(*color)
    rPr = r._r.get_or_add_rPr()
    rtl = OxmlElement("w:rtl"); rtl.set(qn("w:val"), "1"); rPr.append(rtl)
    return r

def heading(text, level=1):
    p = doc.add_paragraph(); set_rtl(p)
    r = run_rtl(p, text, bold=True, size={1:18,2:15,3:13}.get(level,12), color=(0x1F,0x4E,0x79))
    p.paragraph_format.space_before = Pt(14 if level==1 else 10)
    p.paragraph_format.space_after = Pt(6)
    return p

def para(text, quote=False, bold=False):
    p = doc.add_paragraph(); set_rtl(p)
    if quote:
        p.paragraph_format.right_indent = Cm(0.6)
        p.paragraph_format.left_indent = Cm(0.4)
        run_rtl(p, text, italic=True, size=12, color=(0x37,0x47,0x4F))
    else:
        run_rtl(p, text, bold=bold)
    return p

def bullet(text):
    p = doc.add_paragraph(style="List Bullet"); set_rtl(p); run_rtl(p, text); return p

def code(text):
    p = doc.add_paragraph(); set_rtl(p, "left")
    r = p.add_run(text); r.font.name = "Consolas"; r.font.size = Pt(10)
    p.paragraph_format.left_indent = Cm(0.5); p.paragraph_format.space_after = Pt(4)
    return p

def ref(text):
    p = doc.add_paragraph(); set_rtl(p, "left"); p.paragraph_format.left_indent = Cm(0.5)
    r = p.add_run(text); r.font.name = "Consolas"; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0x1D,0x4E,0xD8)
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
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_rtl(p, h, bold=True, size=11)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]; set_rtl(p)
            run_rtl(p, str(v), size=11)
    doc.add_paragraph("")

# ---------- title ----------
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run_rtl(p, "شرح مشروع Mini Compiler للدكتور", bold=True, size=24, color=(0x1F,0x4E,0x79))
p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
run_rtl(p2, "التركيز على Lexer و LexicalDefinitions — الوظائف والعلاقات والـ Workflow", bold=True, size=14)
para("هذا المستند سكريبت شرح جاهز للعرض على الدكتور، مربوط بأجزاء الكود الحالية في المشروع (أسماء الملفات وأرقام الأسطر)، مع مخططات Workflow مدمجة أثناء الكلام.", quote=False)
doc.add_page_break()

# 1
heading("1) الافتتاحية (30 ثانية) — تقول إيه؟")
para("«مشروعي Mini Compiler Simulator لجزء محدد من لغة C. الفكرة إن الكود المصدري بيعدي على 3 مراحل ورا بعض كـ Pipeline: أول حاجة الـ Lexer بيحوّل الكود لـ Tokens، بعدين الـ Parser بيستهلك الـ Tokens دي وبيتحقق من الـ Syntax وبيرجع Derivation Steps، وأخيرًا الـ Semantic Analyzer بيتحقق من المعنى زي الـ Variables المعرفة من عدمها. تركيزي النهاردة هيكون على الـ LexicalDefinitions module والـ Lexer module، وعلاقتهم ببعض وبباقي المشروع.»", quote=True)
ref("الكود: الـ Pipeline ظاهر في public/index.html الذي ينادي الـ APIs بالترتيب، وفي Parser route الذي يأخذ tokens (src/app/api/v1/parser/route.ts:14-17).")

# 2
heading("2) المعمارية العامة — الـ Modules وعلاقتهم ببعض")
table(["Module", "وظيفته باختصار"], [
    ["lexicaldefinitions", "«القاموس» — يخزن ويرجع تعريفات الـ Lexemes المعروفة (كلمات مفتاحية وعوامل) من الداتابيز"],
    ["lexer", "«المحرك» — يحوّل الـ Source Code إلى Tokens / Errors / Symbols"],
    ["parser", "يأخذ Tokens الـ Scanner ويتحقق من الـ Syntax + Derivation"],
    ["semantic", "يأخذ نفس الـ Tokens ويتحقق من المعنى (Undeclared, Duplicate, Conditions)"],
])
para("كل Module مبني بنفس النمط (Dependency Injection): الـ Service بيأخذ الـ Repo كـ Interface فقط، والتنفيذ الفعلي بالـ Drizzle في الـ Infrastructure. فالـ Service لا يعرف شيئًا عن الداتابيز، والـ Repo لا يعرف شيئًا عن الـ HTTP.", quote=True)
ref("الكود: createDefinitionService في src/modules/lexicaldefinitions/index.ts:11-17 | definitions-service.ts:14 | definistions-repo.ts:10-15 | LexicalDefinition-Drizzle-Repo.ts:18 و :60-64")
ref("Lexer: src/modules/lexer/index.ts:7-10 | Interface: src/modules/lexer/application/lexer-Repo.ts:5-13")
add_img("docs/workflow-full.png", "Workflow 1: المشروع الكامل (Source ← Lexer ← Parser/Semantic ← Frontend).")
para("النقاط اللي تقولها وانت مشاور على المخطط:", bold=True)
bullet("الـ Frontend يبعت الـ Source Code إلى POST /api/v1/lexer.")
bullet("الـ Route قبل الـ Scan يجمّع تعريفات الـ Lexemes من الـ LexicalDefinitions module (ولو الداتابيز وقعت يكمل بـ [] والـ Scanner عنده Fallback Rules) — src/app/api/v1/lexer/route.ts:15-25.")
bullet("بعد الـ Scan، الـ Parser والـ Semantic ياخدوا نفس الـ Tokens — مخرجات الـ Scanner هي مدخلاتهم (شرط الـ Assignment الأساسي).")

# 3
heading("3) الـ LexicalDefinitions Module — دوره بالتفصيل")
para("«الـ LexicalDefinitions module هو مصدر البيانات اللي الـ Lexer بيبني عليه قراراته. من غيره الـ Scanner مش هيعرف إن int كلمة مفتاحية ولا إن >= عامل علاقاتي. وهو مسؤول عن تعريف شكل البيانات وتخزينها واسترجاعها.»", quote=True)
heading("أ) شكل البيانات (Domain)", 2)
bullet("Zod Schema للتحقق: lexicalDefinitionSchema — src/modules/lexicaldefinitions/domain/lexicalDefinition.ts:7-15")
bullet("شكل الاسترجاع LexicalOutputSchema {id, lexeme, category, example?} — نفس الملف :20-26، وهو النوع اللي الـ Lexer بيستقبله.")
heading("ب) التصنيفات المسموحة", 2)
para("في infrastructure/schema.ts:8-21 — KEYWORD, IDENTIFIER, INTEGER_LITERAL, FLOAT_LITERAL, STRING_LITERAL, ARITHMETIC_OPERATOR, RELATIONAL_OPERATOR, LOGICAL_OPERATOR, ASSIGNMENT_OPERATOR, SEPARATOR, DELIMITER, COMMENT. هذا الـ Enum هو الـ Contract بين الداتابيز والـ Lexer والواجهة.")
heading("ج) التخزين (Drizzle Repo)", 2)
bullet("addLexicalDefinition (:27-56): يتحقق إن الـ Lexeme مش موجود (يرمي Duplication Error) ثم Insert.")
bullet("getLexicalDefinitions (:60-64): select لكل الصفوف.")
bullet("removeLexicalDefinition (:67-85): delete مع returning لمعرفة هل اتمسح شيء فعلًا.")
heading("د) الـ APIs", 2)
bullet("GET /api/v1/definition/all-definitions")
bullet("POST /api/v1/definition/add — يتحقق بالـ Zod قبل الإضافة (http/handler.ts:24-47)")
bullet("DELETE /api/v1/definition/remove?id=…")

# 4
heading("4) الـ Lexer Module — دوره وخطوات الـ Scan")
para("«الـ Lexer هو محرك الـ Lexical Analysis. بياخد حاجتين: الـ Source Code، وقائمة الـ Definitions، ويرجع 3 حاجات: Tokens و Errors و Symbols.»", quote=True)
heading("خطوة 1 — الـ Cache Check", 2)
ref("src/modules/lexer/infrastructure/lexer-drizzle-Repo.ts:21-34")
para("قبل الـ Scan يدور في جدول Scanner_Result على نفس الكود بعد trim. لو لقاه يرجع النتيجة المخزنة. لو الداتابيز مش شغالة يكمل في الميموري — الكاش Optimization مش شرط لعمل الـ Scan.")
heading("خطوة 2 — بناء الـ Map", 2)
code("const predefinedDefMap = new Map(definitions.map((d) => [d.lexeme, d]));  // :43-46")
para("تحويل التعريفات لـ Map مرة واحدة حتى يصبح كل بحث Lexeme في O(1).")
heading("خطوة 3 — التقطيع بالـ Regex", 2)
ref("src/modules/lexer/infrastructure/lexer-drizzle-Repo.ts:50-53 (والـ Line/Column في :65-66)")
para("الترتيب مهم: تعليقات، Strings، أرقام، Identifiers، عوامل ثنائية الحروف (>=, ++, &&)، ثم أي حرف آخر كـ Fallback.")
heading("خطوة 4 — التصنيف (أهم جزء)", 2)
bullet("التعليقات تتخطى، ولو الـ Block Comment مش مقفول يطلع خطأ (:71-88).")
bullet("لو الـ Lexeme في الـ Predefined Map يأخذ Category من الداتابيز (:91-99).")
bullet("Fallback: كلمات C الشهيرة KEYWORD (:101-109)، والعوامل/الفواصل حسب نوعها (:194-208).")
bullet("Float يُختبر قبل Integer (:140-159) حتى لا تُفسَّر 3.14 غلط؛ والرقم المشوّه Invalid Numeric Literal (:161-170).")
bullet("Identifiers تُسجل في الـ Symbol Table مرة واحدة (:173-191).")
bullet("أي شيء آخر مثل @ يصبح Unrecognized Lexeme Error (:210-219).")
para("«ترتيب الـ Branches مقصود: تعريفات الداتابيز لها الأولوية، والـ Fallback يضمن عمل الـ Scanner حتى لو القائمة ناقصة.»", quote=True)
heading("خطوة 5 — الحفظ (saveScan)", 2)
bullet("الـ scan() نفسه لا يكتب في الداتابيز؛ يرجع النتيجة فقط (:222).")
bullet("saveScan منفذ في الـ Drizzle Repo (:225-242): يمنع التكرار ثم Insert.")
bullet("الـ Service هو اللي يناديه بعد الـ Scan داخل try/catch — فصل المسؤوليات: التحليل شيء والتخزين شيء (lexer-service.ts:11-17).")
ref("شكل النتيجة: src/modules/lexer/domain/lexer.ts:45-50 | جدول Scanner_Result (jsonb scannerResult): src/modules/lexer/infrastructure/schema.ts:8-15")

# 5
heading("5) العلاقة بين LexicalDefinitions والـ Lexer — أهم شريحة")
add_img("docs/workflow-lexer.png", "Workflow 2: الـ Lexer وعلاقته بالـ LexicalDefinitions.")
para("«العلاقة علاقة بيانات بمحرك: الـ LexicalDefinitions هو القاموس (Data Source)، والـ Lexer هو محرك القرار (Decision Engine). الـ Route يطلب القاموس أولًا من الـ Service ويمرره للـ Lexer كـ Parameter — فالـ Lexer لا يذهب للداتابيز بنفسه لجلب التعريفات، وهذا يجعله سهل الاختبار وإعادة الاستخدام. وفي المقابل الـ Lexer لا يعدّل القاموس أبدًا؛ يقرأ منه فقط. والتعديل يتم عبر APIs الـ Add/Remove الخاصة بالـ LexicalDefinitions — فصل واضح بين القراءة والتعديل.»", quote=True)
ref("الكود: تمرير التعريفات src/app/api/v1/lexer/route.ts:15-25 | قراءة الـ Map فقط lexer-drizzle-Repo.ts:43-46 و :68")
add_img(os.path.join(IMGDIR, "sequence.png"), "Workflow 3: Sequence — مين ينادي مين بالترتيب.")
add_img(os.path.join(IMGDIR, "layers.png"), "Workflow 4: الطبقات (API ← Application ← Infrastructure ← PostgreSQL) ونمط الـ Dependency Injection.")

# 6
heading("6) الربط بباقي المشروع (Parser و Semantic)")
para("«بعد ما الـ Lexer يطلع الـ Tokens، الـ Frontend يبعت نفس الـ Tokens للـ Parser والـ Semantic — لا يبعت الـ Source الخام مرة أخرى. الـ Parser يستهلكها بـ parseTokens (شرط الـ Assignment الأساسي)، والـ Semantic يبني Symbol Table من الـ Declarations ليكشف الـ Undeclared والـ Duplicate.»", quote=True)
ref("Parser route: src/app/api/v1/parser/route.ts:14-17 | Semantic route: src/app/api/v1/semantic/route.ts:10-15 | ParserService.parseTokens: parser-service.ts:19-23")

# 7
heading("7) أسئلة الدكتور المتوقعة وإجاباتها")
qa = [
    ("س: ليه Map بدل البحث في الليستة؟", "عشان الـ Lookup يبقى O(1) لكل Lexeme، والبناء مرة واحدة قبل الـ Loop (lexer-drizzle-Repo.ts:43-46)."),
    ("س: إيه الفرق بين جدول التعريفات وجدول نتائج الـ Scan؟", "lexical_definitions هو القاموس الثابت، وScanner_Result كاش تلقائي لنتائج تحليل كود معين."),
    ("س: لو الداتابيز وقعت المشروع هيقع؟", "لا: الـ Route يقع في Fallback إلى []، والـ Cache Check بـ try/catch، وحفظ الـ Scan بـ Best-Effort — وقواعد الـ Fallback تغطي الحالات الشهيرة."),
    ("س: ليه saveScan في الـ Repo والـ Service يناديها مش الـ Scan نفسه؟", "فصل مسؤوليات: Scan للتحليل، SaveScan للتخزين، والـ Service هو الـ Orchestrator، فلو الحفظ فشل لا يبوّظ نتيجة التحليل (lexer-service.ts:11-17)."),
    ("س: ليه Float قبل Integer؟", "حتى لا تُفسَّر 3.14 كـ Integer خاطئ؛ يُختبر الأخص قبل الأعم (:140-159)."),
    ("س: جدول رموز الـ Scanner هو نفسه بتاع الـ Semantic؟", "لا: الـ Scanner يجمع الأسماء والمواقع، والـ Semantic يبني جدولًا أغنى (Type, Scope) من الـ Declarations."),
]
for q, a in qa:
    para(q, bold=True); para(a)

# 8
heading("8) الخاتمة (تقول إيه في الآخر؟)")
para("«في النهاية المشروع Pipeline كامل: الـ LexicalDefinitions يوفر القاموس، والـ Lexer يحوّل الكود إلى Tokens باستخدام القاموس مع Fallback Rules، والـ Parser يتحقق من الـ Syntax على نفس الـ Tokens ويرجع Derivation، والـ Semantic يكمل بالتحقق من المعنى. كل Module معزول بـ Interface واضح والتنفيذ بالـ Drizzle في الـ Infrastructure، فأي جزء يقدر يتغير أو يُختبر لوحده دون إفساد الباقي. شكرًا لحضرتك.»", quote=True)

# 9
heading("9) خريطة الملفات أثناء الشرح (بالترتيب)")
table(["#", "الملف", "هتشرح فيه إيه"], [
    ["1", "src/app/api/v1/lexer/route.ts:8-25", "نقطة الدخول: تحميل التعريفات ثم الـ Scan"],
    ["2", "src/modules/lexicaldefinitions/index.ts:11-17", "تركيب الـ Service بالـ DI"],
    ["3", "LexicalDefinition-Drizzle-Repo.ts:60-64", "جلب التعريفات من DB"],
    ["4", "src/modules/lexer/domain/lexer.ts:45-50", "شكل النتيجة scannerResult"],
    ["5", "lexer-drizzle-Repo.ts:21-53", "الكاش + الـ Map + الـ Regex"],
    ["6", "lexer-drizzle-Repo.ts:68-219", "التصنيف خطوة بخطوة"],
    ["7", "lexer-service.ts:9-19", "ليه الـ Scan ينادي SaveScan"],
    ["8", "lexer-drizzle-Repo.ts:225-242", "تنفيذ saveScan في الـ Drizzle Repo"],
    ["9", "src/app/api/v1/parser/route.ts:14-17", "الـ Parser يستهلك Scanner Tokens"],
    ["10", "public/index.html", "الواجهة تعرض نتائج المراحل الثلاث منفصلة"],
])

out = os.path.join(BASE, "Project_Explanation_Lexer_LexicalDefinitions.docx")
doc.save(out)
print("saved:", out, os.path.getsize(out))
