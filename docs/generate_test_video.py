"""Assemble live-test results (captured in the open browser tab) into an MP4."""
from PIL import Image, ImageDraw, ImageFont
import textwrap, os

W,H = 1280,720
OUTDIR = "docs/video_frames"
os.makedirs(OUTDIR, exist_ok=True)

def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(rf"C:\Windows\Fonts\{name}", size)
    except Exception:
        return ImageFont.load_default()

SLIDES = [
    dict(title="Mini Compiler - Live Test Demonstration",
         lines=["Pipeline: Source -> Scanner -> Parser -> Semantic",
                "URL: http://localhost:3002/index.html",
                "All results below were captured live in the open browser tab."],
         kind="title"),
    dict(title="Test 1 - VALID program (if statement)",
         code="int x;\nint y;\nx = 5;\ny = x + 2;\nif (y > 5) {\n  x = x + 1;\n}",
         lines=["Phase 1 Lexical: 30 tokens | No lexical errors.",
                "Phase 2 Syntax: VALID | Derivation 1. Program -> StmtList ...",
                "Phase 3 Semantic: No semantic errors.",
                "Status: All phases completed successfully."]),
    dict(title="Test 2 - VALID for-loop (baseline construct)",
         code="int i;\nint sum;\nsum = 0;\nfor (i = 0; i < 10; i = i + 1) {\n  sum = sum + i;\n}",
         lines=["Phase 1 Lexical: 34 tokens | No lexical errors.",
                "Phase 2 Syntax: VALID | ForStmt -> for ( ForInit ; CondOpt ; ForUpdate ) Stmt",
                "Phase 3 Semantic: No semantic errors.",
                "Status: All phases completed successfully."]),
    dict(title="Test 3 - LEXICAL error (@)",
         code="int x;\n... (same valid program) ... }@",
         lines=["Phase 1 Lexical: 1 error(s)",
                "Lexical Errors: Line 7, Col 2: Unrecognized lexeme: @",
                "Status: Analysis completed with issues."]),
    dict(title="Test 4 - SYNTAX errors (missing ; and ))",
         code="int x;\nx = 5\nif (x > 0 { x = x + 1; }",
         lines=["Phase 2 Syntax Errors:",
                "Expected ';' at line 3, col 1 (found 'if')",
                "Expected ')' at line 3, col 11 (found '{')",
                "Status: Analysis completed with issues."]),
    dict(title="Test 5 - SEMANTIC error (undeclared variable)",
         code="x = 5;",
         lines=["Phase 3 Semantic Errors:",
                "[undeclared_variable] Undeclared variable: x (line 1)",
                "Hint: Declare the variable"]),
    dict(title="Test 6 - SEMANTIC error (duplicate declaration)",
         code="int x;\nint x;",
         lines=["Phase 3 Semantic Errors:",
                "[duplicate_declaration] Duplicate declaration: x (line 2)",
                "Hint: Variable already declared"]),
    dict(title="Coverage Summary",
         lines=["Lexical Analysis: tokens + symbol table + lexical errors  - PASS",
                "Syntax Analysis: parser consumes scanner tokens, LMD derivation - PASS",
                "Semantic Analysis: undeclared / duplicate detection - PASS",
                "Valid if + valid for-loop - PASS",
                "Report: Compiler_Project_Report.docx (11 sections + workflow diagrams)"]),
]

def wrap(draw, text, fnt, maxw):
    out=[]
    for para in text.split("\n"):
        words=para.split()
        line=""
        for w in words:
            t=(line+" "+w).strip()
            if draw.textlength(t, font=fnt)<=maxw: line=t
            else:
                if line: out.append(line)
                line=w
        if line: out.append(line)
    return out

def render(slide, idx):
    img=Image.new("RGB",(W,H),(248,250,252))
    d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,86], fill=(30,64,175))
    d.text((32,22), slide["title"], font=font(30,True), fill="white")
    y=120
    if slide.get("code"):
        d.rounded_rectangle([32,y,W-32,y+170], radius=10, fill=(17,24,39))
        cy=y+16
        for ln in slide["code"].split("\n"):
            d.text((52,cy), ln, font=font(19), fill=(209,250,229)); cy+=26
        y+=195
    f=font(20)
    for ln in slide["lines"]:
        bad = any(k in ln for k in ["error","Error","Expected","Unrecognized","Undeclared","Duplicate"])
        color=(185,28,28) if bad else (31,41,55)
        for wl in wrap(d, ln, f, W-80):
            d.text((40,y), wl, font=f, fill=color); y+=32
        y+=4
    d.text((32,H-42), f"Compiler Project - Testing Demonstration  |  slide {idx}/{len(SLIDES)}  |  CS621 Systems Programming", font=font(14), fill=(107,114,128))
    p=os.path.join(OUTDIR,f"slide_{idx:02d}.png"); img.save(p); return p

paths=[render(s,i+1) for i,s in enumerate(SLIDES)]

import imageio.v2 as imageio
out="docs/compiler_test_demo.mp4"
writer=imageio.get_writer(out, fps=1, codec="libx264", quality=7)
for p in paths:
    frame=imageio.imread(p)
    for _ in range(4):  # ~4 seconds per slide
        writer.append_data(frame)
writer.close()
print(out, os.path.getsize(out), "bytes,", len(paths), "slides")
