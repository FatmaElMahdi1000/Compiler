"""Build MP4 from real full-page screenshots captured at http://localhost:3002/index.html"""
import os, shutil
from PIL import Image, ImageDraw, ImageFont
import imageio.v2 as imageio

SHOTS = [
 ("Test 1 - VALID if program", r"C:\Users\USER\AppData\Local\Temp\opencode-browser-fQWSMr\0\screenshot.png"),
 ("Test 2 - VALID for-loop", r"C:\Users\USER\AppData\Local\Temp\opencode-browser-XgsGxu\0\screenshot.png"),
 ("Test 3 - LEXICAL error (@)", r"C:\Users\USER\AppData\Local\Temp\opencode-browser-hPCx7c\0\screenshot.png"),
 ("Test 4 - SYNTAX errors (missing ; and ))", r"C:\Users\USER\AppData\Local\Temp\opencode-browser-H6MKAO\0\screenshot.png"),
 ("Test 5 - SEMANTIC undeclared variable", r"C:\Users\USER\AppData\Local\Temp\opencode-browser-HtLvcX\0\screenshot.png"),
 ("Test 6 - SEMANTIC duplicate declaration", r"C:\Users\USER\AppData\Local\Temp\opencode-browser-v9cYXg\0\screenshot.png"),
]
OUTDIR="docs/test_screenshots"; os.makedirs(OUTDIR, exist_ok=True)
W,H=1280,720
def font(sz,bold=False):
    try: return ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf", sz)
    except Exception: return ImageFont.load_default()

def label_frame(img, text):
    if img.size!=(W,H): img=img.resize((W,H))
    d=ImageDraw.Draw(img)
    d.rectangle([0,H-44,W,H], fill=(17,24,39))
    d.text((16,H-34), text, font=font(20,True), fill="white")
    return img

def title_slide(title, lines):
    img=Image.new("RGB",(W,H),(248,250,252)); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,110], fill=(30,64,175)); d.text((32,28), title, font=font(32,True), fill="white")
    y=170
    for ln in lines:
        d.text((40,y), ln, font=font(22), fill=(31,41,55)); y+=44
    return img

writer=imageio.get_writer("docs/compiler_screen_test.mp4", fps=2, codec="libx264", quality=7)
def hold(frame, n=5):
    import numpy as np
    a=np.asarray(frame.convert("RGB"))
    for _ in range(n): writer.append_data(a)

hold(title_slide("Mini Compiler - Live Test Demonstration",
    ["Tests run at: http://localhost:3002/index.html",
     "Phase 1 Lexical -> Phase 2 Syntax (Parser) -> Phase 3 Semantic",
     "Each test: full page captured after clicking Analyze (Run All Phases)."]), 6)

for i,(name,path) in enumerate(SHOTS,1):
    dst=os.path.join(OUTDIR,f"test{i}.png"); shutil.copy(path,dst)
    img=Image.open(path).convert("RGB")
    if img.width!=W: img=img.resize((W,int(img.height*W/img.width)))
    h=img.height
    positions=[0,(h-H)//2,h-H] if h>H else [0]
    # title card for this test
    hold(label_frame(title_slide(name, ["Source run in browser at localhost:3002/index.html", "Scrolling: Phase 1 -> Phase 2 -> Phase 3"]), f"Test {i}/6"), 4)
    for j,pos in enumerate(positions):
        crop=img.crop((0,pos,W,pos+H))
        hold(label_frame(crop.copy(), f"Test {i}/6 - {name}  ({j+1}/{len(positions)})"), 5)

hold(title_slide("Coverage Summary",
    ["Lexical: tokens + symbol table + lexical error (@) - PASS",
     "Parser: consumes scanner tokens, LMD derivation, syntax errors - PASS",
     "Semantic: undeclared + duplicate declaration - PASS",
     "Valid if + valid for-loop - PASS",
     "Report: Compiler_Project_Report.docx"]), 6)
writer.close()
print("docs/compiler_screen_test.mp4", os.path.getsize("docs/compiler_screen_test.mp4"))
