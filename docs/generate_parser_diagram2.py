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
    if text: ax.text((a[0]+b[0])/2+0.12, (a[1]+b[1])/2, text, fontsize=9, color="#374151")

fig, ax = plt.subplots(figsize=(14, 8))
ax.set_xlim(0, 14); ax.set_ylim(0, 8); ax.axis("off")
ax.set_title("Simplified Recursive Descent Parser (parseTokens) - One Function per Grammar Rule", fontsize=15, fontweight="bold")

box(ax, (0.3, 6.6), 4.3, 0.9, "Lexer Tokens\n[int][x][;][x][=][5][;][if][(]...[$end]", fc="#FEF3C7", ec="#D97706")
box(ax, (5.2, 6.6), 3.8, 0.9, "Parser state\npos (index)  +  current() = tokens[pos]", fc="#F3F4F6", ec="#6B7280")
box(ax, (9.6, 6.6), 4.1, 0.9, "Helpers:\nexpectLexeme()  expectCategory()  record()  fail()", fc="#F3F4F6", ec="#6B7280", fs=10)
arr(ax, (4.6, 7.05), (5.2, 7.05)); arr(ax, (9.0, 7.05), (9.6, 7.05))

box(ax, (5.2, 5.35), 3.8, 0.85, "parseProgram()\nProgram -> StmtList", fc="#DBEAFE")
box(ax, (5.2, 4.1), 3.8, 0.85, "parseStmtList()\nrepeat until $end or }", fc="#DBEAFE")
arr(ax, (7.1, 6.6), (7.1, 6.2)); arr(ax, (7.1, 5.35), (7.1, 4.95))

box(ax, (0.3, 2.7), 3.1, 0.95, "parseStmt dispatches:\nTYPE_KEYWORDS -> parseDecl\nIDENTIFIER -> parseAssign", fc="#ECFDF5", ec="#059669", fs=9)
box(ax, (3.7, 2.7), 3.1, 0.95, "if -> parseIf\nwhile -> parseWhile\nfor -> parseFor", fc="#FEF3C7", ec="#D97706", fs=9)
box(ax, (7.1, 2.7), 3.1, 0.95, "parseFor = parseForInit\n+ Cond + parseForUpdate\n+ body statement", fc="#FCE7F3", ec="#DB2777", fs=9)
box(ax, (10.5, 2.7), 3.2, 0.95, "{ -> parseBlock (recursive)\nparseStmtList again", fc="#FCE7F3", ec="#DB2777", fs=9)
arr(ax, (6.2, 4.1), (1.8, 3.65)); arr(ax, (6.8, 4.1), (5.2, 3.65)); arr(ax, (7.6, 4.1), (8.6, 3.65)); arr(ax, (8.2, 4.1), (12.0, 3.65))

box(ax, (1.8, 0.9), 4.6, 1.1, "parseCond: Expr REL_OPS Expr\nREL_OPS = == != < > <= >=")
box(ax, (7.8, 0.9), 4.6, 1.1, "parseExpr (+ -) -> parseTerm (* / %)\n-> parseFactor (id | num | ( Expr ))", fc="#ECFDF5", ec="#059669", fs=10)
arr(ax, (5.2, 2.7), (4.1, 2.0)); arr(ax, (8.2, 2.7), (10.1, 2.0))
ax.text(0.3, 0.3, "record() writes each Derivation step   |   fail() writes line/col error   |   pos only moves forward   |   $end stops parsing", fontsize=10, style="italic")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "diagram_parser_simplified_english.png"), dpi=180, bbox_inches="tight")
print("saved")
