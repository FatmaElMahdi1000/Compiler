import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

OUT = r"E:\00_AASTM_ Computer Science\03_TERM 3_Year2\System Programming\After Mid Term\Explanation"
os.makedirs(OUT, exist_ok=True)
W, H = 16, 9.5

fig, ax = plt.subplots(figsize=(W, H))
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
fig.patch.set_facecolor("#F8FAFC"); ax.set_facecolor("#F8FAFC")

def box(xy, w, h, text, fc="#EFF6FF", ec="#2563EB", fs=11, bold=False):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                linewidth=1.6, edgecolor=ec, facecolor=fc))
    ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color="#1F2937")

def arr(a, b, text="", rad=0.0, color="#374151"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="->", mutation_scale=16, lw=1.7,
                                 color=color, connectionstyle=f"arc3,rad={rad}"))
    if text: ax.text((a[0]+b[0])/2, (a[1]+b[1])/2+0.16, text, fontsize=9.5, ha="center", color=color, style="italic")

def diamond(cx, cy, w, h, text):
    pts = [(cx, cy+h/2), (cx+w/2, cy), (cx, cy-h/2), (cx-w/2, cy)]
    ax.add_patch(Polygon(pts, closed=True, linewidth=1.6, edgecolor="#DB2777", facecolor="#FCE7F3"))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=11, fontweight="bold", color="#1F2937")

# Title
ax.text(W/2, 9.08, "Parser Flow - Recursive Descent (One Function per Grammar Rule)", ha="center", fontsize=19, fontweight="bold", color="#1E3A8A")
ax.text(W/2, 8.72, "Input: tokens from the Lexer   |   Lookahead: current()   |   pos only moves forward", ha="center", fontsize=11.5, color="#475569", style="italic")

# Input token chips
tokens = ["int", "x", ";", "x", "=", "5", ";", "if", "(", "x", ">", "0", ")", "{", "x", "=", "x", "+", "1", ";", "}", "$end"]
ax.text(0.35, 8.32, "INPUT TOKENS", fontsize=11, fontweight="bold", color="#92400E")
x = 2.15; cw = 0.52
for t in tokens:
    fc = "#FEF3C7" if t not in ("if",) else "#FCE7F3"
    big = t in ("if", "$end")
    box((x, 7.95), cw, 0.42, t, fc=fc, ec="#D97706" if not big else "#DB2777", fs=10)
    x += cw + 0.09
ax.text(0.35, 7.62, f"{len(tokens)} tokens (from Scanner)", fontsize=9.5, color="#6B7280")

# Main chain (center column)
cx = 5.4
box((cx-1.9, 6.55), 3.8, 0.78, "parseProgram()\nProgram -> StmtList", fc="#DBEAFE", bold=True)
box((cx-1.9, 5.5), 3.8, 0.78, "parseStmtList()\nrepeat until $end or }", fc="#DBEAFE")
arr((cx, 7.95), (cx, 7.33))
arr((cx, 6.55), (cx, 6.28))
# loop-back arrow on the left of stmtlist
arr((cx-1.9, 5.9), (cx-2.45, 5.9)); arr((cx-2.45, 5.9), (cx-2.45, 6.1)); arr((cx-2.45, 6.1), (cx-1.9, 6.1))

diamond(cx, 4.35, 4.3, 1.25, "parseStmt()\nDispatch on current()")
arr((cx, 5.5), (cx, 4.98))

# Branches
branches = [
    (0.35, "TYPE_KEYWORDS\nint / float / ...", "parseDecl()"),
    (2.85, "IDENTIFIER", "parseAssign()"),
    (5.35, "if / while / for", "parseIf / While / For"),
    (7.85, "{", "parseBlock()\n(recursive)"),
]
for bx, cond, fn in branches:
    box((bx, 2.95), 2.3, 0.95, f"{cond}\n{fn}", fc="#ECFDF5", ec="#059669", fs=10.5)
arr((cx-1.2, 3.85), (1.5, 3.9)); arr((cx-0.3, 3.75), (4.0, 3.9)); arr((cx+0.5, 3.75), (6.5, 3.9)); arr((cx+1.3, 3.85), (9.0, 3.9))
ax.text(cx, 4.02, "lookahead decides the branch", fontsize=9.5, ha="center", style="italic", color="#9D174D")
# recursion note arrow block->stmtlist
arr((9.0, 3.9), (10.6, 3.9), rad=0.25, color="#DB2777"); arr((10.6, 3.9), (10.6, 5.1), color="#DB2777")
ax.text(10.85, 4.7, "nested block:\nsame functions\nagain", fontsize=9.5, color="#9D174D")

# Expression chain + helpers (bottom center)
box((0.35, 1.45), 4.9, 0.95, "parseCond:  Expr  REL_OPS  Expr\nparseIf / While / For use it for ( condition )", fc="#FFF7ED", ec="#EA580C", fs=10.5)
box((5.55, 1.45), 4.9, 0.95, "parseExpr (+ -) -> parseTerm (* / %)\n-> parseFactor (id | num | ( Expr ))", fc="#ECFDF5", ec="#059669", fs=10.5)
arr((6.5, 2.95), (3.2, 2.4)); arr((8.0, 2.95), (8.3, 2.4))
box((0.35, 0.55), 10.1, 0.62, "Helpers:  current() lookahead    |    expectLexeme / expectCategory consume (pos++)    |    record() logs Derivation    |    fail() logs line/col error", fc="#F3F4F6", ec="#6B7280", fs=10)

# Output panel (right)
box((11.05, 3.1), 4.55, 4.45, "", fc="#111827", ec="#111827")
ax.text(11.35, 7.15, "OUTPUT", fontsize=12, fontweight="bold", color="#93C5FD")
ax.text(11.35, 6.72, "1. Program -> StmtList\n2. Stmt -> DeclStmt\n3. DeclStmt -> Type IdList ;\n4. Type -> int\n5. IdList -> id IdTail\n...\n15. Stmt -> IfStmt\n16. IfStmt -> if ( Cond ) Stmt\n...\nRelOp -> >\nBlock -> { StmtList }\n...\nResult: valid = true, errors = []", fontsize=11, color="#E5E7EB", va="top", family="monospace")
arr((10.45, 5.6), (11.05, 5.6), text=""); arr((10.45, 1.9), (12.2, 3.1), rad=-0.15)
ax.text(11.05, 2.7, "On error: fail() shows\nExpected ';' / ')'\nwith line + column", fontsize=10, color="#FCA5A5")

ax.text(W/2, 0.18, "One lookahead token  -  no backtracking  -  recursion handles nesting", ha="center", fontsize=11.5, style="italic", color="#334155")

fig.savefig(os.path.join(OUT, "parser_flow.png"), dpi=200, bbox_inches="tight", facecolor="#F8FAFC")
print("saved parser_flow.png")
