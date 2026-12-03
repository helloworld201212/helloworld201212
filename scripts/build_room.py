"""Builds pixel-room.svg: an animated 2D pixel room (Japanese style) for a GitHub
profile README.

A round window shows the moon and a sakura branch, petals drift through the
room, the paper lantern sways, the maneki-neko waves, the tea steams, and a
pixel programmer in a hachimaki walks across the tatami. The laptop on the low
table scrolls your latest repositories.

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
    "portfolio_system",
    "Mojado_Flutter_FinalProject",
    "Mojado_KitchenUtensils_Classification_ProjectFinal",
    "Mojado_KitchenUtensils_FirebaseSetup",
    "Flutter_Widget_UIComponents",
    "Mojado_IT120_Act1",
]

# One book per language on the tansu (colour, height).
BOOKS = [
    ("#777bb4", 30), ("#f7df1e", 24), ("#0175c2", 34), ("#3776ab", 28),
    ("#e34f26", 22), ("#1572b6", 30), ("#ffca28", 20),
]

WOOD = "#5a3a28"
WOOD_LIGHT = "#7a5536"
SAKURA = "#f5a3c7"
SAKURA_LIGHT = "#ffd1e3"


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


# --- the programmer with a hachimaki (12 x 20 pixels, facing right) ---------
TOP = [
    "....hhhh....",
    "...hhhhhh...",
    "..wwwwwrww..",
    "..hhssssss..",
    "..hsggsggs..",
    "..hsssssss..",
    "...ssssss...",
    "....ssss....",
    "...pppppp...",
    "..ppllpppp..",
    "..pppllppp..",
    "..ppppllpp..",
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
PERSON = {"h": "#2b1d14", "s": "#f1c27d", "g": "#1b1b1b", "p": "#2f4b8f",
          "l": "#f5f1e6", "d": "#2d2a3a", "k": "#111111", "w": "#f5f5f5",
          "r": "#c0392b"}

# --- maneki-neko (lucky cat) ------------------------------------------------
NEKO = [
    ".w......w.",
    ".ww....ww.",
    ".wwwwwwww.",
    ".wbwwwwbw.",
    ".wwwppwww.",
    ".wwwwwwww.",
    "..rrrrrr..",
    "..wwyyww..",
    ".wwwwwwww.",
    ".wwowwoww.",
    ".wwwwwwww.",
    "..wwwwww..",
]
NEKO_PAL = {"w": "#f7f3ea", "b": "#1b1b1b", "p": "#e88aa8", "r": "#c0392b",
            "y": "#e2b33c", "o": "#f0a35e"}


def petals():
    out = []
    spots = [(120, 0, 11), (260, 3, 13), (420, 6, 12), (560, 1.5, 14), (700, 4.5, 12),
             (820, 8, 13), (340, 9.5, 11), (640, 7, 15), (200, 11, 12), (760, 2.5, 14)]
    for i, (x, delay, dur) in enumerate(spots):
        colour = SAKURA if i % 2 else SAKURA_LIGHT
        out.append(
            f'<g transform="translate({x},0)">'
            f'<rect class="pt" width="6" height="4" fill="{colour}" '
            f'style="animation-delay:-{delay}s;animation-duration:{dur}s"/></g>'
        )
    return "".join(out)


def build(repos):
    lines = ["$ ls ~/repos"] + [f"> {n if len(n) <= 22 else n[:21] + '…'}" for n in repos] + ["$ git push", ""]
    line_h = 13
    block = len(lines) * line_h
    text = "".join(
        f'<text x="0" y="{i * line_h}">{escape(t)}</text>' for i, t in enumerate(lines)
    )

    stars = "".join(
        px(x, y, 3, 3, "#e6edf3", f' class="tw" style="animation-delay:{d}s"')
        for x, y, d in [(110, 130, 0), (150, 112, .8), (205, 210, 1.5), (120, 200, .4),
                        (230, 120, 1.9), (176, 228, 1.1)]
    )

    books = []
    bx = 668
    for colour, h in BOOKS:
        books.append(px(bx, 250 - h, 12, h, colour))
        bx += 14

    name_w = max(260, len(NAME) * 15 + 40)
    nx = 450 - name_w // 2
    panel_w = (name_w - 6) // 3
    noren = "".join(
        f'<g class="nr" style="animation-delay:{-i * .7}s">'
        f'{px(nx + i * (panel_w + 3), 58, panel_w, 64, "#22345e")}'
        f'{px(nx + i * (panel_w + 3), 114, panel_w, 8, "#1a2848")}</g>'
        for i in range(3)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="440" viewBox="0 0 880 440" role="img" aria-label="{escape(NAME)} Japanese pixel room">
<style>
  text {{ font-family: "Courier New", Consolas, monospace; }}
  .jp {{ font-family: "Yu Gothic", "Hiragino Sans", "Noto Sans JP", "MS Gothic", sans-serif; font-weight: 700; }}
  .scr text {{ font-size: 10px; fill: #ffc4dd; font-weight: 700; }}
  .scroll {{ animation: scroll {len(lines) * 1.6}s linear infinite; }}
  @keyframes scroll {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-{block}px); }} }}
  .tw {{ animation: tw 2.6s steps(2) infinite; }}
  @keyframes tw {{ 50% {{ opacity: .15; }} }}
  .glow {{ animation: glow 3.2s ease-in-out infinite; }}
  @keyframes glow {{ 50% {{ opacity: .05; }} }}
  .lan {{ transform-origin: 300px 46px; animation: sway 4s ease-in-out infinite; }}
  @keyframes sway {{ 0%, 100% {{ transform: rotate(-3deg); }} 50% {{ transform: rotate(3deg); }} }}
  .nr {{ transform-box: fill-box; transform-origin: top; animation: nr 5s ease-in-out infinite; }}
  @keyframes nr {{ 0%, 100% {{ transform: skewX(0deg); }} 50% {{ transform: skewX(-3deg); }} }}
  .pt {{ transform-box: fill-box; transform-origin: center; animation: fall 12s linear infinite; }}
  @keyframes fall {{
    0%   {{ transform: translate(0, -20px) rotate(0deg); opacity: 0; }}
    8%   {{ opacity: 1; }}
    90%  {{ opacity: 1; }}
    100% {{ transform: translate(-150px, 450px) rotate(540deg); opacity: 0; }}
  }}
  .paw {{ transform-origin: 783px 236px; animation: paw 1.2s ease-in-out infinite; }}
  @keyframes paw {{ 50% {{ transform: rotate(-35deg); }} }}
  .steam {{ animation: steam 2.4s ease-out infinite; opacity: 0; }}
  @keyframes steam {{ 0% {{ opacity: 0; transform: translateY(0); }} 30% {{ opacity: .8; }} 100% {{ opacity: 0; transform: translateY(-22px); }} }}
  .walk {{ animation: walk 18s linear infinite; }}
  @keyframes walk {{
    0%   {{ transform: translate(170px, 330px); }}
    45%  {{ transform: translate(600px, 330px); }}
    50%  {{ transform: translate(600px, 330px); }}
    95%  {{ transform: translate(170px, 330px); }}
    100% {{ transform: translate(170px, 330px); }}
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
</style>
<defs>
  <clipPath id="card"><rect x="14" y="14" width="852" height="412" rx="12"/></clipPath>
  <clipPath id="moonwin"><circle cx="160" cy="170" r="72"/></clipPath>
  <clipPath id="screen"><rect x="392" y="176" width="154" height="96"/></clipPath>
  <radialGradient id="lglow"><stop offset="0" stop-color="#ffb347" stop-opacity=".35"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
</defs>

<rect width="880" height="440" rx="18" fill="#120e12"/>
<g clip-path="url(#card)">
<!-- wall + beams -->
<rect x="14" y="14" width="852" height="330" fill="#2a1f26"/>
{px(14, 36, 852, 10, WOOD)}{px(30, 14, 14, 320, WOOD)}{px(836, 14, 14, 320, WOOD)}
{px(14, 322, 852, 8, WOOD)}

<!-- tatami floor -->
<rect x="14" y="330" width="852" height="96" fill="#c2b27a"/>
{"".join(px(14, y, 852, 1, "#b3a36c") for y in range(338, 426, 7))}
{px(14, 330, 852, 4, "#3e4f2e")}{px(14, 376, 852, 4, "#3e4f2e")}
{px(230, 334, 4, 42, "#3e4f2e")}{px(470, 334, 4, 42, "#3e4f2e")}{px(700, 334, 4, 42, "#3e4f2e")}
{px(120, 380, 4, 46, "#3e4f2e")}{px(360, 380, 4, 46, "#3e4f2e")}{px(600, 380, 4, 46, "#3e4f2e")}

<!-- round window: moon + sakura -->
<circle cx="160" cy="170" r="80" fill="{WOOD}"/>
<g clip-path="url(#moonwin)">
  <rect x="80" y="90" width="160" height="160" fill="#0f1a3d"/>
  {stars}
  <circle cx="190" cy="140" r="22" fill="#f6eed6"/>
  <circle cx="183" cy="134" r="4" fill="#e6dcc0"/><circle cx="198" cy="150" r="3" fill="#e6dcc0"/>
  {px(80, 196, 60, 6, "#3b2418")}{px(136, 188, 40, 6, "#3b2418")}{px(172, 182, 30, 5, "#3b2418")}{px(120, 202, 6, 22, "#3b2418")}
  {px(96, 186, 14, 10, SAKURA)}{px(126, 178, 12, 10, SAKURA_LIGHT)}{px(150, 176, 14, 10, SAKURA)}{px(180, 172, 12, 10, SAKURA_LIGHT)}
  {px(198, 178, 12, 8, SAKURA)}{px(108, 204, 12, 8, SAKURA_LIGHT)}{px(140, 196, 10, 8, SAKURA)}{px(84, 206, 10, 8, SAKURA)}
  {px(160, 160, 3, 140, "#4a3020")}{px(80, 168, 160, 3, "#4a3020")}
</g>
<circle cx="160" cy="170" r="72" fill="none" stroke="#3b2418" stroke-width="4"/>

<!-- noren with the name -->
{px(nx - 12, 52, name_w + 24, 6, WOOD)}
{noren}
<text x="450" y="96" text-anchor="middle" font-size="20" font-weight="700" letter-spacing="3" fill="#f5f1e6">{escape(NAME)}</text>

<!-- paper lantern -->
<circle class="glow" cx="300" cy="112" r="90" fill="url(#lglow)"/>
<g class="lan">
  {px(299, 46, 2, 32, "#1b1b1b")}{px(286, 78, 28, 6, "#1b1b1b")}
  {px(280, 84, 40, 8, "#c0392b")}{px(274, 92, 52, 40, "#c0392b")}{px(280, 132, 40, 8, "#c0392b")}
  {px(274, 100, 52, 2, "#8e1b1b")}{px(274, 112, 52, 2, "#8e1b1b")}{px(274, 124, 52, 2, "#8e1b1b")}
  {px(286, 140, 28, 6, "#1b1b1b")}{px(298, 146, 4, 10, "#e2b33c")}
  <text class="jp" x="300" y="120" text-anchor="middle" font-size="18" fill="#fff3d6">夢</text>
</g>

<!-- hanging scroll -->
{px(704, 56, 76, 6, WOOD)}
{px(712, 62, 60, 176, "#6b8f71")}
{px(718, 68, 48, 162, "#efe6cf")}
<text class="jp" x="742" y="104" text-anchor="middle" font-size="24" fill="#1b1b1b">コ</text>
<text class="jp" x="742" y="136" text-anchor="middle" font-size="24" fill="#1b1b1b">ー</text>
<text class="jp" x="742" y="168" text-anchor="middle" font-size="24" fill="#1b1b1b">ド</text>
{px(748, 200, 12, 12, "#c0392b")}
{px(706, 238, 72, 6, WOOD)}

<!-- tansu chest + books + maneki-neko -->
{"".join(books)}
{px(660, 250, 172, 80, "#6b4a2f")}
{px(668, 260, 156, 28, WOOD_LIGHT)}{px(668, 294, 156, 28, WOOD_LIGHT)}
{px(740, 272, 12, 4, "#c9a227")}{px(740, 306, 12, 4, "#c9a227")}
<g transform="translate(788,202)">{sprite(NEKO, NEKO_PAL)}</g>
<g class="paw">{px(779, 212, 8, 24, "#f7f3ea")}{px(779, 212, 8, 4, "#e88aa8")}</g>

<!-- bonsai -->
{px(104, 274, 8, 34, WOOD)}{px(92, 282, 16, 6, WOOD)}{px(110, 266, 18, 6, WOOD)}
{px(72, 262, 40, 16, "#3f7d3a")}{px(104, 250, 44, 18, "#4f9a48")}{px(84, 276, 22, 10, "#4f9a48")}
{px(70, 306, 80, 6, "#2f2e3a")}{px(76, 312, 68, 18, "#41404f")}

<!-- low table, laptop, tea -->
{px(330, 300, 260, 12, "#7a4a2a")}{px(330, 312, 260, 4, "#5a3420")}
{px(350, 316, 12, 18, "#5a3420")}{px(558, 316, 12, 18, "#5a3420")}
{px(384, 168, 170, 112, "#2b2f3a")}
{px(392, 176, 154, 96, "#0b0f14")}
<g clip-path="url(#screen)" class="scr">
  <g class="scroll"><g transform="translate(400,192)">{text}</g><g transform="translate(400,{192 + block})">{text}</g></g>
</g>
{px(372, 280, 194, 8, "#3a3f4b")}{px(372, 288, 194, 12, "#2b2f3a")}
{px(342, 284, 18, 16, "#e8e2d0")}{px(344, 284, 14, 3, "#7da453")}
<g class="steam">{px(348, 272, 3, 6, "#d9d4c7")}{px(353, 266, 3, 6, "#d9d4c7")}</g>
<g class="steam" style="animation-delay:1.2s">{px(346, 270, 3, 6, "#d9d4c7")}</g>
{px(568, 282, 20, 18, "#3b5a4a")}{px(586, 286, 6, 4, "#3b5a4a")}{px(572, 278, 12, 4, "#2d473a")}

<!-- zabuton cushion -->
{px(410, 344, 100, 12, "#a33a3a")}{px(410, 356, 100, 4, "#7f2c2c")}

<!-- programmer -->
<g class="walk"><g class="face"><g class="bob">
  {sprite(TOP, PERSON)}
  <g transform="translate(0,60)"><g class="la">{sprite(LEGS_A, PERSON)}</g><g class="lb">{sprite(LEGS_B, PERSON)}</g></g>
</g></g></g>

<!-- falling sakura petals -->
{petals()}
</g>
</svg>
'''


if __name__ == "__main__":
    svg = build(fetch_repos())
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {OUT}")
