"""Generate the GitHub profile Case file 06 banner (plate-06-compiler.svg).

Mirrors the exact aesthetic of plate-01..05 in FatmaElMahdi1000's profile README:
1200x200 dark plate, gold accents, big case number, monospace stack line,
a subtle raster on the right half, and a thin gold inner border.
"""

import base64
import io
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

PROFILE = r"C:\Users\USER\AppData\Local\Temp\opencode\gh-profile"
ASSETS = os.path.join(PROFILE, "assets")
OUT = os.path.join(ASSETS, "plate-06-compiler.svg")

GOLD = "#C8A45C"
CREAM = "#ECE3D6"
MUTED = "#9A9384"
BG = "#08080C"


def font(size, bold=False):
    name = "consolab.ttf" if bold else "consola.ttf"
    path = os.path.join(r"C:\Windows\Fonts", name)
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_right_image() -> str:
    """Dark code/token-flow visual for the right half (600x200)."""
    w, h = 600, 200
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)

    # subtle grid + vignette
    for x in range(0, w, 24):
        d.line((x, 0, x, h), fill=(24, 23, 30), width=1)
    for y in range(0, h, 24):
        d.line((0, y, w, y), fill=(24, 23, 30), width=1)

    mono = font(15)
    small = font(11)
    # syntax-coloured snippet
    lines = [
        [("int", GOLD), (" x", CREAM), (";", MUTED)],
        [("x", CREAM), (" = ", MUTED), ("5", "#8FBC8F"), (";", MUTED)],
        [("if", GOLD), (" (", MUTED), ("x", CREAM), (" > ", MUTED), ("0", "#8FBC8F"), (") {", MUTED)],
        [("  x", CREAM), (" = ", MUTED), ("x", CREAM), (" + ", MUTED), ("1", "#8FBC8F"), (";", MUTED)],
        [("}", MUTED)],
    ]
    y = 24
    for parts in lines:
        x = 26
        for text, color in parts:
            d.text((x, y), text, font=mono, fill=color)
            x += d.textlength(text, font=mono)
        y += 23

    # phase pipeline footer
    d.line((26, 154, 574, 154), fill=(60, 52, 38), width=1)
    stages = ["SOURCE", "TOKENS", "DERIVATION", "MEANING"]
    sx = 26
    for i, stage in enumerate(stages):
        d.text((sx, 168), stage, font=small, fill=GOLD if i in (1, 2, 3) else MUTED)
        sx += d.textlength(stage, font=small) + 18
        if i < len(stages) - 1:
            d.text((sx, 168), "->", font=small, fill=(90, 84, 72))
            sx += d.textlength("->", font=small) + 18

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=82)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_svg() -> str:
    b64 = make_right_image()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 200" width="1200" height="200" role="img" aria-label="Mini Compiler (CS621 Coursework)">
  <defs>
    <linearGradient id="gradeplate06compilersvg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0A0A12" stop-opacity="0.55"/>
      <stop offset="55%" stop-color="#08080C" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#C8A45C" stop-opacity="0.30"/>
    </linearGradient>
    <linearGradient id="pplate06compilersvgScrim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#08080C" stop-opacity="0.97"/>
      <stop offset="52%" stop-color="#08080C" stop-opacity="0.88"/>
      <stop offset="72%" stop-color="#08080C" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#08080C" stop-opacity="0.12"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="200" fill="#08080C"/>
    <g>
      <clipPath id="clipplate06compilersvg"><rect x="600" y="0" width="600" height="200"/></clipPath>
      <g clip-path="url(#clipplate06compilersvg)">
        <image x="600" y="0" width="600" height="200" preserveAspectRatio="xMidYMid slice"
               href="data:image/jpeg;base64,{b64}"/>
        <rect x="600" y="0" width="600" height="200" fill="#241C31" opacity="0.10"/>
        <rect x="600" y="0" width="600" height="200" fill="#08080C" opacity="0.58"/>
        <rect x="600" y="0" width="600" height="200" fill="url(#gradeplate06compilersvg)"/>
      </g>
    </g>
  <rect x="0" y="0" width="1200" height="200" fill="url(#pplate06compilersvgScrim)"/>
  <g font-family="Georgia, 'Times New Roman', serif">
    <text x="54" y="72" font-size="40" fill="#C8A45C" fill-opacity="0.55">06</text>
  </g>
  <g font-family="Verdana, Geneva, sans-serif">
    <text x="112" y="52" font-size="11" letter-spacing="3.6" fill="#C8A45C">CASE FILE  ·  COMPILER</text>
  </g>
  <g font-family="Georgia, 'Times New Roman', serif" font-size="27" fill="#ECE3D6">
    <text x="112" y="92">Mini Compiler (CS621 Coursework)</text>
  </g>
  <line x1="112" y1="116" x2="196" y2="116" stroke="#C8A45C" stroke-width="1.1" stroke-opacity="0.75"/>
  <g font-family="'Cascadia Code', Consolas, monospace" font-size="13.5" fill="#9A9384">
    <text x="112" y="150">Full-stack TypeScript  ·  Next.js API  ·  PostgreSQL  ·  Drizzle ORM  ·  Recursive descent  ·  LMD derivation</text>
  </g>
  <g fill="none" stroke="#C8A45C" stroke-opacity="0.35" stroke-width="1">
    <rect x="10" y="10" width="1180" height="180"/>
  </g>
</svg>
'''


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(build_svg())
    print(textwrap.dedent(f"written: {OUT} ({os.path.getsize(OUT)} bytes)"))
