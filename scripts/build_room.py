"""Builds pixel-room.svg: an animated 2D pixel room for a GitHub profile README.

The monitor scrolls your latest repositories. A pixel programmer walks across
the room, the cat sleeps, the stars twinkle and the clock ticks.

Usage:  python scripts/build_room.py
Env:    GITHUB_USER   (default: helloworld201212)
        DISPLAY_NAME  (default: RICA GIN MOJADO)
        GITHUB_TOKEN  (optional, avoids API rate limits in Actions)
"""
import json
import os
import urllib.request
from html import escape

USER = os.environ.get("GITHUB_USER", "helloworld201212")
NAME = os.environ.get("DISPLAY_NAME", "RICA GIN MOJADO").upper()
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("OUT_FILE", "pixel-room.svg")

FALLBACK_REPOS = [
    "Mojado_Flutter_FinalProject",
    "Mojado_KitchenUtensils_Classification_ProjectFinal",
    "Mojado_KitchenUtensils_FirebaseSetup",
    "Flutter_Widget_UIComponents",
    "Mojado_IT120_Act1",
]

# One book per language on the shelf (colour, height).
BOOKS = [
    ("#777bb4", 46), ("#f7df1e", 38), ("#0175c2", 50), ("#3776ab", 42),
    ("#e34f26", 36), ("#1572b6", 44), ("#ffca28", 34), ("#ff6f00", 40),
]


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=12"
    req = urllib.request.Request(url, headers={"User-Agent": "pixel-room-builder"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.load(r)
        names = [d["name"] for d in data if not d.get("fork") and d["name"] != USER]
        return names[:8] or FALLBACK_REPOS
    except Exception:
        return FALLBACK_REPOS


def px(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def sprite(grid, palette, size=4):
    """Turn rows of characters into pixel rects. '.' is transparent."""
    out = []
    for r, row in enumerate(grid):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch == ".":
                c += 1
                continue
            start = c
            while c < len(row) and row[c] == ch:
                c += 1
            out.append(px(start * size, r * size, (c - start) * size, size, palette[ch]))
    return "".join(out)


# --- the programmer (12 x 20 pixels, facing right) -------------------------
TOP = [
    "....hhhh....",
    "...hhhhhh...",
    "..hhhhhhhh..",
    "..hhssssss..",
    "..hsggsggs..",
    "..hsssssss..",
    "...ssssss...",
    "....ssss....",
    "...pppppp...",
    "..pppppppp..",
    "..pppppppp..",
    "..pplppppp..",
    "..pppppppp..",
    "..ss.pp.ss..",
    "...dddddd...",
]
LEGS_A = [
    "...dd..dd...",
    "..dd....dd..",
    "..dd....dd..",
    ".kk......kk.",
    ".kkk....kkk.",
]
LEGS_B = [
    "....dddd....",
    "....dddd....",
    "....dddd....",
    "....kkkk....",
    "...kkkkkk...",
]
PERSON = {"h": "#2b1d14", "s": "#f1c27d", "g": "#1b1b1b", "p": "#8b5cf6",
          "l": "#c4b5fd", "d": "#2d3748", "k": "#111111"}

# --- the cat (sleeping) ---------------------------------------------------
CAT = [
    "..........o..o",
    "..........oooo",
    "..oooooooooeoo",
    ".oooooooooooooo",
    ".ooOoooOoooooo.",
    "..oo...oo.....",
]
CAT_PAL = {"o": "#f0a35e", "O": "#d9843f", "e": "#3b2a1a"}


def build(repos):
    lines = ["$ ls ~/repos"] + [f"> {n if len(n) <= 30 else n[:29] + '…'}" for n in repos] + ["$ git push origin main", ""]
    line_h = 14
    block = len(lines) * line_h
    text = "".join(
        f'<text x="0" y="{i * line_h}">{escape(t)}</text>' for i, t in enumerate(lines)
    )

    stars = "".join(
        px(x, y, 4, 4, "#e6edf3", f' class="tw" style="animation-delay:{d}s"')
        for x, y, d in [(80, 92, 0), (130, 150, .7), (180, 110, 1.4), (230, 190, .3),
                        (100, 200, 1.1), (210, 160, 1.8), (150, 88, 2.2)]
    )
    books = []
    bx = 672
    for colour, h in BOOKS:
        books.append(px(bx, 190 - h, 18, h, colour))
        books.append(px(bx + 3, 190 - h + 6, 12, 3, "#00000033"))
        bx += 20

    name_w = max(300, len(NAME) * 20 + 40)
    name_x = 450 - name_w // 2

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="440" viewBox="0 0 880 440" role="img" aria-label="{escape(NAME)} pixel room">
<style>
  text {{ font-family: "Courier New", Consolas, monospace; }}
  .scr text {{ font-size: 10.5px; fill: #7ee787; font-weight: 700; }}
  .scroll {{ animation: scroll {len(lines) * 1.6}s linear infinite; }}
  @keyframes scroll {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-{block}px); }} }}
  .tw {{ animation: tw 2.6s steps(2) infinite; }}
  @keyframes tw {{ 50% {{ opacity: .15; }} }}
  .glow {{ animation: glow 3s ease-in-out infinite; }}
  @keyframes glow {{ 50% {{ opacity: .55; }} }}
  .min {{ transform-origin: 780px 92px; animation: spin 8s steps(60) infinite; }}
  .hr  {{ transform-origin: 780px 92px; animation: spin 96s steps(12) infinite; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  .walk {{ animation: walk 18s linear infinite; }}
  @keyframes walk {{
    0%   {{ transform: translate(150px, 330px); }}
    45%  {{ transform: translate(600px, 330px); }}
    50%  {{ transform: translate(600px, 330px); }}
    95%  {{ transform: translate(150px, 330px); }}
    100% {{ transform: translate(150px, 330px); }}
  }}
  .face {{ transform-box: fill-box; transform-origin: center; animation: face 18s infinite; }}
  @keyframes face {{
    0%, 47.4%   {{ transform: scaleX(1); }}
    47.5%, 97.4% {{ transform: scaleX(-1); }}
    97.5%, 100% {{ transform: scaleX(1); }}
  }}
  .bob {{ animation: bob .5s steps(2) infinite; }}
  @keyframes bob {{ 50% {{ transform: translateY(-4px); }} }}
  .la {{ animation: la .5s steps(1) infinite; }}
  .lb {{ animation: lb .5s steps(1) infinite; }}
  @keyframes la {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
  @keyframes lb {{ 0% {{ opacity: 0; }} 50% {{ opacity: 1; }} }}
  .z {{ animation: z 3s linear infinite; opacity: 0; }}
  @keyframes z {{ 0% {{ opacity: 0; transform: translate(0,0); }} 20% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translate(12px,-28px); }} }}
  .tail {{ transform-origin: 668px 382px; animation: tail 1.6s ease-in-out infinite; }}
  @keyframes tail {{ 50% {{ transform: rotate(-18deg); }} }}
</style>
<defs><clipPath id="screen"><rect x="368" y="146" width="204" height="98"/></clipPath></defs>

<rect width="880" height="440" rx="18" fill="#161b26"/>
<rect x="14" y="14" width="852" height="412" rx="12" fill="#1c2130"/>

<!-- floor -->
<rect x="14" y="340" width="852" height="86" fill="#5a3d2b"/>
{px(14, 340, 852, 6, "#6e4b34")}
{px(14, 368, 852, 3, "#4a3122")}{px(14, 396, 852, 3, "#4a3122")}
{px(160, 346, 3, 22, "#4a3122")}{px(420, 371, 3, 25, "#4a3122")}{px(700, 346, 3, 22, "#4a3122")}{px(280, 399, 3, 27, "#4a3122")}{px(600, 399, 3, 27, "#4a3122")}

<!-- window -->
{px(56, 72, 208, 160, "#2b3140")}
{px(64, 80, 192, 144, "#0d1a3a")}
{stars}
{px(196, 94, 20, 20, "#f4ecd8")}{px(204, 90, 16, 4, "#f4ecd8")}{px(206, 98, 14, 12, "#0d1a3a")}
{px(156, 80, 8, 144, "#2b3140")}{px(64, 148, 192, 8, "#2b3140")}
{px(46, 232, 228, 10, "#7a5232")}

<!-- name banner -->
{px(name_x - 4, 54, name_w + 8, 56, "#0b0d12")}
{px(name_x, 58, name_w, 48, "#f4ecd8")}
<text x="450" y="92" text-anchor="middle" font-size="26" font-weight="700" letter-spacing="4" fill="#111">{escape(NAME)}</text>

<!-- clock -->
<circle cx="780" cy="92" r="30" fill="#f4ecd8" stroke="#0b0d12" stroke-width="5"/>
{px(778, 66, 4, 6, "#0b0d12")}{px(778, 112, 4, 6, "#0b0d12")}{px(754, 90, 6, 4, "#0b0d12")}{px(800, 90, 6, 4, "#0b0d12")}
<g class="hr">{px(778, 76, 4, 16, "#0b0d12")}</g>
<g class="min">{px(779, 70, 3, 22, "#6e40c9")}</g>

<!-- shelves + books -->
{"".join(books)}
{px(662, 190, 184, 8, "#7a5232")}
{px(662, 270, 184, 8, "#7a5232")}
{px(690, 246, 30, 24, "#b85c38")}{px(696, 232, 4, 14, "#3fa34d")}{px(704, 226, 4, 20, "#3fa34d")}{px(712, 234, 4, 12, "#3fa34d")}
{px(760, 250, 40, 20, "#30363d")}{px(766, 254, 28, 3, "#8b949e")}{px(766, 260, 20, 3, "#8b949e")}

<!-- lamp -->
<polygon class="glow" points="300,150 334,150 380,262 254,262" fill="#f2c94c" opacity=".18"/>
{px(312, 158, 6, 104, "#3a3f4b")}{px(298, 140, 36, 18, "#f2c94c")}{px(302, 256, 26, 6, "#3a3f4b")}

<!-- desk -->
{px(290, 262, 340, 14, "#7a5232")}{px(290, 276, 340, 4, "#5c3c25")}
{px(306, 280, 14, 62, "#5c3c25")}{px(600, 280, 14, 62, "#5c3c25")}

<!-- monitor -->
{px(356, 134, 228, 122, "#3a3f4b")}
{px(364, 142, 212, 106, "#0b0f14")}
<g clip-path="url(#screen)" class="scr">
  <g class="scroll"><g transform="translate(374,160)">{text}</g><g transform="translate(374,{160 + block})">{text}</g></g>
</g>
{px(462, 256, 16, 6, "#3a3f4b")}{px(444, 258, 52, 4, "#2b3140")}
<!-- keyboard + mug -->
{px(420, 254, 70, 6, "#2b3140")}
{px(540, 240, 20, 22, "#e6e1d3")}{px(560, 246, 6, 10, "#e6e1d3")}

<!-- plant -->
{px(96, 300, 44, 40, "#a0522d")}{px(92, 296, 52, 8, "#8b4513")}
{px(116, 236, 6, 60, "#3fa34d")}{px(90, 254, 26, 8, "#3fa34d")}{px(122, 244, 28, 8, "#3fa34d")}{px(96, 272, 20, 8, "#3fa34d")}{px(122, 266, 22, 8, "#3fa34d")}

<!-- cat -->
<g class="tail">{px(636, 380, 32, 8, "#f0a35e")}</g>
<g transform="translate(662,358)">{sprite(CAT, CAT_PAL, 6)}</g>
<text class="z" x="730" y="340" font-size="18" font-weight="700" fill="#8b949e">z</text>
<text class="z" x="740" y="330" font-size="14" font-weight="700" fill="#8b949e" style="animation-delay:1.5s">z</text>

<!-- programmer -->
<g class="walk"><g class="face"><g class="bob">
  {sprite(TOP, PERSON)}
  <g transform="translate(0,60)"><g class="la">{sprite(LEGS_A, PERSON)}</g><g class="lb">{sprite(LEGS_B, PERSON)}</g></g>
</g></g></g>
</svg>
'''


if __name__ == "__main__":
    svg = build(fetch_repos())
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {OUT}")
