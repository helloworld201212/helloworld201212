"""Builds stats.svg and top-langs.svg for the profile README from the GitHub API,
so the cards never depend on a third-party stats service being up.

Usage:  python scripts/build_stats.py
Env:    GITHUB_USER   (default: helloworld201212)
        GITHUB_TOKEN  (optional, avoids API rate limits in Actions)
"""
import json
import os
import urllib.parse
import urllib.request
from html import escape

USER = os.environ.get("GITHUB_USER", "helloworld201212")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

BG, TITLE, TEXT, ACCENT, MUTED = "#1c2130", "#ffffff", "#c9d1d9", "#ffc4dd", "#8b949e"
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', sans-serif"

LANG_COLOURS = {
    "PHP": "#777bb4", "JavaScript": "#f1e05a", "Dart": "#00b4ab", "Python": "#3572a5",
    "HTML": "#e34c26", "CSS": "#663399", "C++": "#f34b7d", "CMake": "#da3434",
    "Swift": "#f05138", "Kotlin": "#a97bff", "TypeScript": "#3178c6", "Java": "#b07219",
    "C": "#555555", "Shell": "#89e051", "Dockerfile": "#384d54", "Hack": "#878787",
}


# Languages that come from generated Flutter platform folders (windows/, linux/,
# ios/, macos/, android/), not from code written by hand.
IGNORED_LANGS = {"CMake", "C++", "C", "Swift", "Objective-C", "Kotlin", "Java", "Ruby"}


def api(path):
    req = urllib.request.Request("https://api.github.com" + path,
                                 headers={"User-Agent": "profile-stats-builder",
                                          "Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def search_count(kind, query):
    q = urllib.parse.quote(query)
    try:
        return api(f"/search/{kind}?q={q}&per_page=1")["total_count"]
    except Exception:
        return 0


def collect():
    user = api(f"/users/{USER}")
    repos = api(f"/users/{USER}/repos?per_page=100&type=owner")
    own = [r for r in repos if not r.get("fork")]
    langs = {}
    for r in own:
        try:
            for name, size in api(f"/repos/{USER}/{r['name']}/languages").items():
                if name in IGNORED_LANGS:
                    continue
                langs[name] = langs.get(name, 0) + size
        except Exception:
            pass
    return {
        "name": user.get("name") or USER,
        "stars": sum(r.get("stargazers_count", 0) for r in own),
        "repos": len(own),
        "followers": user.get("followers", 0),
        "commits": search_count("commits", f"author:{USER}"),
        "prs": search_count("issues", f"type:pr author:{USER}"),
        "merged": search_count("issues", f"type:pr author:{USER} is:merged"),
        "langs": sorted(langs.items(), key=lambda kv: kv[1], reverse=True),
    }


# simple pixel-style icons (8x8 grids drawn with 2px squares)
ICONS = {
    "star":   ["...#....", "...#....", "..###...", "#######.", ".#####..", "..###...", ".##.##..", "##...##."],
    "commit": ["........", "...##...", "..####..", "########", "########", "..####..", "...##...", "........"],
    "pr":     [".##..##.", ".##..##.", "..#..#..", "..#..#..", "..#.##..", "..#.#...", ".##.....", ".##....."],
    "merge":  [".##.....", ".##.....", "..#.....", "..##....", "..#.#...", "..#..##.", ".##..##.", ".##....."],
    "repo":   ["######..", "#....#..", "#.##.#..", "#....#..", "#.##.#..", "#....#..", "######..", ".#..#..."],
    "people": [".##..##.", ".##..##.", "........", "###.###.", "###.###.", "###.###.", "........", "........"],
}


def icon(name, x, y):
    out = []
    for r, row in enumerate(ICONS[name]):
        for c, ch in enumerate(row):
            if ch == "#":
                out.append(f'<rect x="{x + c * 2}" y="{y + r * 2}" width="2" height="2" fill="{ACCENT}"/>')
    return "".join(out)


def stats_svg(d):
    rows = [
        ("star", "Total stars", d["stars"]),
        ("commit", "Commits (public)", d["commits"]),
        ("pr", "Pull requests", d["prs"]),
        ("merge", "Merged PRs", d["merged"]),
        ("repo", "Public repos", d["repos"]),
        ("people", "Followers", d["followers"]),
    ]
    body = []
    for i, (ic, label, value) in enumerate(rows):
        col, row = i % 2, i // 2
        x, y = 24 + col * 200, 66 + row * 32
        body.append(icon(ic, x, y - 13))
        body.append(f'<text x="{x + 26}" y="{y}" class="l">{label}</text>')
        body.append(f'<text x="{x + 176}" y="{y}" class="v" text-anchor="end">{value}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="165" viewBox="0 0 420 165" role="img" aria-label="GitHub stats for {escape(d["name"])}">
<style>
  .t {{ font: 600 17px {FONT}; fill: {TITLE}; }}
  .l {{ font: 400 13px {FONT}; fill: {TEXT}; }}
  .v {{ font: 700 14px {FONT}; fill: {TITLE}; }}
</style>
<rect width="420" height="165" rx="10" fill="{BG}"/>
<text x="24" y="34" class="t">{escape(d["name"])}'s GitHub Stats</text>
<rect x="24" y="44" width="372" height="1" fill="#30363d"/>
{"".join(body)}
</svg>
'''


def langs_svg(d):
    top = d["langs"][:6]
    total = sum(v for _, v in top) or 1
    bar, x = [], 24
    for name, size in top:
        w = max(2, round(372 * size / total))
        bar.append(f'<rect x="{x}" y="50" width="{w}" height="8" fill="{LANG_COLOURS.get(name, MUTED)}"/>')
        x += w
    items = []
    for i, (name, size) in enumerate(top):
        col, row = i % 2, i // 2
        ix, iy = 24 + col * 190, 86 + row * 24
        items.append(f'<circle cx="{ix + 5}" cy="{iy - 4}" r="5" fill="{LANG_COLOURS.get(name, MUTED)}"/>')
        items.append(f'<text x="{ix + 16}" y="{iy}" class="l">{escape(name)} <tspan class="p">{size / total * 100:.1f}%</tspan></text>')
    if not top:
        items.append(f'<text x="24" y="90" class="l">No public code yet</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="165" viewBox="0 0 420 165" role="img" aria-label="Most used languages">
<style>
  .t {{ font: 600 17px {FONT}; fill: {TITLE}; }}
  .l {{ font: 400 13px {FONT}; fill: {TEXT}; }}
  .p {{ fill: {MUTED}; }}
</style>
<rect width="420" height="165" rx="10" fill="{BG}"/>
<text x="24" y="34" class="t">Most Used Languages</text>
<clipPath id="bar"><rect x="24" y="50" width="372" height="8" rx="4"/></clipPath>
<g clip-path="url(#bar)">{"".join(bar)}</g>
{"".join(items)}
</svg>
'''


if __name__ == "__main__":
    data = collect()
    with open("stats.svg", "w", encoding="utf-8") as f:
        f.write(stats_svg(data))
    with open("top-langs.svg", "w", encoding="utf-8") as f:
        f.write(langs_svg(data))
    print("wrote stats.svg and top-langs.svg:", {k: v for k, v in data.items() if k != "langs"}, data["langs"][:6])
