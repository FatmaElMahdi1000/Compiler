import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = r"E:\00_AASTM_ Computer Science\03_TERM 3_Year2\System Programming\After Mid Term\Explanation"
os.makedirs(OUT, exist_ok=True)

def box(ax, xy, w, h, text, fc="#EFF6FF", ec="#2563EB", fs=10):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                linewidth=1.5, edgecolor=ec, facecolor=fc))
    ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=fs)

def arr(ax, a, b, text=""):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="->", mutation_scale=14, lw=1.6, color="#374151"))
    if text:
        ax.text((a[0]+b[0])/2+0.12, (a[1]+b[1])/2, text, fontsize=9, color="#374151")

def canvas(title, w=14, h=8):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.set_title(title, fontsize=16, fontweight="bold", pad=12)
    return fig, ax

# ---- Diagram 1: Recursive Descent ----
fig, ax = canvas("Recursive Descent Parser - How It Works (Top-Down, One Lookahead Token)")
box(ax, (0.3, 6.5), 4.2, 0.9, "Scanner Tokens\n[int][x][;][x][=][5][;][if][(]...[$end]", fc="#FEF3C7", ec="#D97706", fs=10)
box(ax, (5.1, 6.5), 3.4, 0.9, "Parser state:\nindex i  +  peek() = tokens[i]", fc="#F3F4F6", ec="#6B7280")
box(ax, (9.1, 6.5), 4.4, 0.9, "parseProgram()\nProgram -> StmtList", fc="#DBEAFE")
arr(ax, (4.5, 6.95), (5.1, 6.95)); arr(ax, (8.5, 6.95), (9.1, 6.95))

box(ax, (5.1, 5.2), 3.8, 0.9, "parseStmtList()\nloop until $end or }", fc="#DBEAFE")
arr(ax, (11.3, 6.5), (11.3, 6.1)); arr(ax, (11.3, 6.1), (8.9, 5.65))

# decision diamond-ish box
box(ax, (5.1, 3.7), 3.8, 0.95, "parseStmt(): dispatch\non lookahead lexeme/category", fc="#FCE7F3", ec="#DB2777")
arr(ax, (7.0, 5.2), (7.0, 4.65))

branches = [
    ("int/float/...  -> parseDecl()", "#EFF6FF"),
    ("IDENTIFIER     -> parseAssign()", "#ECFDF5"),
    ("if / while / for -> parseIf/While/For", "#FEF3C7"),
    ("{              -> parseBlock() (recursive)", "#FCE7F3"),
]
x = 0.3
for label, fc in branches:
    box(ax, (x, 2.35), 3.25, 0.85, label, fc=fc, fs=10)
    arr(ax, (6.2, 3.7), (x+1.6, 3.2))
    x += 3.45

box(ax, (2.3, 0.75), 4.4, 1.05, "Expressions:\nparseExpr (+ -) -> parseTerm (* / %) -> parseFactor (id/num/( ))")
box(ax, (7.3, 0.75), 4.4, 1.05, "matchLex / matchCat consume token (i++)\nlog() records Derivation   |   error() records line/col", fc="#F3F4F6", ec="#6B7280")
arr(ax, (5.0, 2.35), (4.5, 1.8)); arr(ax, (9.0, 2.35), (9.5, 1.8))
ax.text(0.3, 0.25, "Rule: i only moves forward  |  Recursion handles nesting (blocks, parentheses)  |  $end stops parsing", fontsize=10, style="italic")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "diagram_recursive_descent_english.png"), dpi=180, bbox_inches="tight"); plt.close(fig)

# ---- Diagram 2: Phases relationship ----
fig, ax = canvas("Relationship Between the Compiler Phases")
box(ax, (0.3, 5.9), 3.6, 1.0, "Source Code (C subset)\npublic/index.html", fc="#F3F4F6", ec="#6B7280")
box(ax, (0.3, 3.9), 3.6, 1.0, "lexical_definitions (DB)\nknown lexemes + categories", fc="#FEF3C7", ec="#D97706")
box(ax, (4.7, 4.9), 4.0, 1.3, "PHASE 1 - LEXER / SCANNER\nscan() -> tokens, errors, symbols\nsaveScan() -> Scanner_Result cache", fc="#ECFDF5", ec="#059669")
box(ax, (4.7, 2.6), 4.0, 1.0, "Scanner_Result (DB cache)\nsame sourceCode -> cached result", fc="#FEF3C7", ec="#D97706")
box(ax, (9.5, 5.4), 4.2, 1.05, "PHASE 2 - PARSER\nconsumes scanner tokens\nvalid + derivation + syntax errors", fc="#EFF6FF")
box(ax, (9.5, 3.7), 4.2, 1.05, "PHASE 3 - SEMANTIC ANALYZER\nconsumes scanner tokens\nvalid + errors + symbol table", fc="#FCE7F3", ec="#DB2777")
box(ax, (9.5, 1.7), 4.2, 1.05, "Frontend displays each phase\nin its own panel", fc="#F3F4F6", ec="#6B7280")
box(ax, (0.3, 1.7), 8.2, 0.95, "Optional fallback only: parser.route accepts {sourceCode} and re-tokenizes inside ParserService.\nNormal pipeline: parser and semantic NEVER re-read the raw source.", fc="#FFF7ED", ec="#EA580C", fs=9)

arr(ax, (3.9, 6.4), (4.7, 5.8), "sourceCode")
arr(ax, (3.9, 4.6), (4.7, 5.2), "definitions list")
arr(ax, (6.7, 4.9), (6.7, 3.6), "saveScan")
arr(ax, (6.7, 3.6), (6.7, 4.9), "cache hit")
arr(ax, (8.7, 5.9), (9.5, 5.9), "tokens[]")
arr(ax, (8.7, 5.3), (9.5, 4.4), "tokens[]")
arr(ax, (11.6, 5.4), (11.6, 4.75))
arr(ax, (11.6, 3.7), (11.6, 2.75))
ax.text(0.3, 0.55, "Key point: LexicalDefinitions module = data (dictionary)  |  Lexer = engine that uses it  |  Parser & Semantic consume its output.", fontsize=10, style="italic")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "diagram_phases_relationship_english.png"), dpi=180, bbox_inches="tight"); plt.close(fig)
print("saved")
