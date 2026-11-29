"""Draws the pixel-city (Matrix palette) art for the profile README, from live GitHub data.

Run:  python scripts/pixel_city.py      (writes assets/pixel-city/*.svg)
Needs a token: GITHUB_TOKEN in the environment (the daily workflow sets it),
or a logged-in `gh` CLI locally. Stdlib only; letters come from the 5x7 font in GLYPHS.
"""
import datetime
import html
import json
import math
import os
import random
import subprocess
import urllib.request
import xml.dom.minidom

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "pixel-city")
USER = os.environ.get("GITHUB_USER", "HUMBLEF0OL")

# ---------------------------------------------------------------- content
NAME = "AMIT RANA"
TAGLINES = ["SENIOR FULL-STACK ENGINEER", "AGENTIC DEVELOPMENT & MCP"]
# (repo, sign lines). Building height follows the repo's live star count.
PROJECTS = [("grabbit", ["GRABBIT"]), ("mcp-sentry", ["MCP", "SENTRY"]), ("agent-eval-harness", ["AGENT", "EVAL"]),
            ("coherence", ["COHERENCE"]), ("runout", ["RUNOUT"]), ("glassbox", ["GLASSBOX"]),
            ("ghostframes", ["GHOST", "FRAMES"])]
HEADERS = {
    "profile": "> CITY PROFILE",
    "records": "> CITY RECORDS",
    "landmarks": "> LANDMARKS",
    "zoning": "> ZONING LAWS",
    "depot": "> SUPPLY DEPOT",
    "growth": "> CITY GROWTH",
}
FOOTER = ("THE LIGHTS ARE ON", "LET'S BUILD THE NEXT ONE")

# ---------------------------------------------------------------- palette (Matrix)
SKY = ["#000000", "#010401", "#020803", "#030D05", "#041207", "#051709"]
G1, G2, G3, G4 = "#00FF41", "#00C832", "#008F11", "#005A0B"
PALE = "#B8FFC8"
BODIES = ["#06240C", "#082C10", "#051E0A", "#0A3314", "#072810"]
LIT = [G1, G1, G2, PALE, G3]
DARK_WIN = "#031407"
EDGE = "#0E4A1A"
STEEL = "#0F3D18"
BG = "#010701"
ROAD = "#020B04"

# ---------------------------------------------------------------- 5x7 font
GLYPHS = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#", "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.", "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####", "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####", "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": "#####|..#..|..#..|..#..|..#..|..#..|#####", "J": "..###|...#.|...#.|...#.|#..#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#", "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.", "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#", "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.", "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.", "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.", "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####", "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.", "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.", "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    " ": ".....|.....|.....|.....|.....|.....|.....", "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "-": ".....|.....|.....|.###.|.....|.....|.....", ".": ".....|.....|.....|.....|.....|.....|..#..",
    ",": ".....|.....|.....|.....|.....|..#..|.#...", ":": ".....|..#..|.....|.....|.....|..#..|.....",
    "'": "..#..|..#..|.....|.....|.....|.....|.....", "/": "....#|...#.|...#.|..#..|.#...|.#...|#....",
    ">": ".#...|..#..|...#.|....#|...#.|..#..|.#...", "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "&": ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#", "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "*": ".....|#.#.#|.###.|#####|.###.|#.#.#|.....",
}
RAIN = "0123456789ABCDEFXZ+*:"


# ---------------------------------------------------------------- live data
def token():
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        return tok
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


# Landmark repos are looked up one by one: some (grabbit) are forks, which the owned-repo list skips.
QUERY = """query($login:String!){user(login:$login){
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){nodes{name stargazerCount}}
  contributionsCollection{totalPullRequestContributions
    contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}
""" + "".join(f'p{i}:repository(owner:$login,name:"{repo}"){{stargazerCount}}\n' for i, (repo, _) in enumerate(PROJECTS)) + "}"


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token()}", "User-Agent": "pixel-city-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.load(resp)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def streak(days):
    """Current run of days with contributions. Today counts only once it has one."""
    counts = [d["contributionCount"] for d in sorted(days, key=lambda d: d["date"])]
    if counts and counts[-1] == 0:
        counts.pop()
    n = 0
    for c in reversed(counts):
        if c == 0:
            break
        n += 1
    return n


def stats_from(data):
    user = data["user"]
    cc = user["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    stars = {r["name"].lower(): r["stargazerCount"] for r in user["repositories"]["nodes"]}
    return {
        "records": [
            (fmt(cc["contributionCalendar"]["totalContributions"]), "CONTRIBUTIONS"),
            (fmt(streak(days)), "DAY STREAK"),
            (fmt(cc["totalPullRequestContributions"]), "PULL REQUESTS"),
            (fmt(sum(stars.values())), "STARS EARNED"),
        ],
        "project_stars": [(data[f"p{i}"] or {}).get("stargazerCount", 0) for i in range(len(PROJECTS))],
    }


def fmt(n):
    if n < 1000:
        return str(n)
    if n < 10000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "K"
    return f"{n // 1000}K"


# ---------------------------------------------------------------- drawing helpers
def text_width(s, sc):
    return len(s) * 6 * sc - sc


def glyph_rects(ch, x, y, sc):
    out = []
    for ry, row in enumerate(GLYPHS[ch].split("|")):
        cx = 0
        while cx < 5:
            if row[cx] == "#":
                start = cx
                while cx < 5 and row[cx] == "#":
                    cx += 1
                out.append(f'<rect x="{x + start * sc}" y="{y + ry * sc}" width="{(cx - start) * sc}" height="{sc}"/>')
            else:
                cx += 1
    return "".join(out)


def text(s, x, y, sc, color, cls=""):
    rects = "".join(glyph_rects(ch, x + i * 6 * sc, y, sc) for i, ch in enumerate(s.upper()))
    c = f' class="{cls}"' if cls else ""
    return f'<g fill="{color}"{c}>{rects}</g>'


def ctext(s, cx, y, sc, color, cls=""):
    return text(s, cx - text_width(s, sc) // 2, y, sc, color, cls)


def r(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


STYLE = """<style>
.tw1{animation:tw 3.2s steps(1) infinite}.tw2{animation:tw 4.6s steps(1) infinite 1.1s}
.tw3{animation:tw 2.4s steps(1) infinite .6s}.blink{animation:tw 1.6s steps(1) infinite}
.neon{animation:neon 5s steps(1) infinite}.bulbA{animation:tw 1s steps(1) infinite}
.bulbB{animation:tw 1s steps(1) infinite .5s}.rain{animation:fall linear infinite}
.east{animation:east 9s linear infinite}.west{animation:west 13s linear infinite}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.15}}
@keyframes neon{0%,100%{opacity:1}91%{opacity:1}92%{opacity:.3}93%{opacity:1}95%{opacity:.4}96%{opacity:1}}
@keyframes fall{from{transform:translateY(0)}to{transform:translateY(560px)}}
@keyframes east{from{transform:translateX(-80px)}to{transform:translateX(960px)}}
@keyframes west{from{transform:translateX(960px)}to{transform:translateX(-80px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def svg(w, h, label, body, defs=""):
    label = html.escape(label)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}" shape-rendering="crispEdges">'
            f'<title>{label}</title>{STYLE}{defs}{body}</svg>')


# ---------------------------------------------------------------- scenery
def sky(w, h):
    band = -(-h // len(SKY))
    return "".join(r(0, i * band, w, band, c) for i, c in enumerate(SKY))


def rain(rng, w, h, cols):
    """Falling code columns. Glyphs live once in <defs>, columns reuse them."""
    defs = "<defs>" + "".join(f'<g id="c{i}">{glyph_rects(ch, 0, 0, 2)}</g>' for i, ch in enumerate(RAIN)) + "</defs>"
    out = ['<g opacity=".5">']
    for x in rng.sample(range(4, w - 10, 22), cols):
        n = rng.randint(7, 15)
        dur, delay = rng.uniform(5, 12), rng.uniform(0, 12)
        uses = []
        for k in range(n):  # k=0 is the head, at y=0; the tail trails upward
            color, op = (PALE, 1) if k == 0 else (G1 if k < 4 else G3, round(1 - k / (n + 1), 2))
            uses.append(f'<use xlink:href="#c{rng.randrange(len(RAIN))}" href="#c{rng.randrange(len(RAIN))}" '
                        f'y="{-k * 16}" fill="{color}" opacity="{op}"/>')
        out.append(f'<g transform="translate({x} -20)"><g class="rain" style="animation-duration:{dur:.1f}s;'
                   f'animation-delay:-{delay:.1f}s">{"".join(uses)}</g></g>')
    out.append("</g>")
    return defs, "".join(out)


def building(rng, x, top, w, bottom, body, lit=0.45, win=(4, 6), gap=(10, 12), twinkle=0.08, start=10, lit_colors=LIT):
    out = [r(x, top, w, bottom - top, body), r(x, top, w, 3, EDGE)]
    ww, wh = win
    cols = max(1, (w - 8) // gap[0])
    margin = (w - (cols - 1) * gap[0] - ww) // 2
    y = top + start
    while y + wh < bottom - 8:
        for c in range(cols):
            wx = x + margin + c * gap[0]
            if rng.random() < lit:
                cls = rng.choice(["tw1", "tw2", "tw3"]) if rng.random() < twinkle else ""
                extra = f' class="{cls}"' if cls else ""
                out.append(r(wx, y, ww, wh, rng.choice(lit_colors), extra))
            else:
                out.append(r(wx, y, ww, wh, DARK_WIN))
        y += gap[1]
    return "".join(out)


def antenna(x, top):
    return r(x, top - 22, 2, 22, EDGE) + r(x - 2, top - 26, 6, 4, G1, ' class="blink"')


def lamp(x, ground):
    return (f'<polygon points="{x - 4},{ground - 36} {x + 16},{ground - 36} {x + 30},{ground} {x - 18},{ground}" fill="{G1}" opacity=".07"/>'
            + r(x, ground - 40, 3, 40, STEEL) + r(x, ground - 40, 14, 3, STEEL) + r(x + 10, ground - 37, 6, 3, G1))


def car(body, y, cls, flip=False):
    parts = (r(0, 8, 44, 8, body) + r(8, 2, 24, 7, body) + r(11, 4, 8, 4, PALE) + r(21, 4, 8, 4, PALE)
             + r(5, 14, 7, 6, "#000000") + r(31, 14, 7, 6, "#000000") + r(41, 10, 3, 3, PALE) + r(0, 10, 2, 3, G1))
    inner = f'<g transform="translate(44 0) scale(-1 1)">{parts}</g>' if flip else parts
    return f'<g transform="translate(0 {y})"><g class="{cls}">{inner}</g></g>'


def street(w, top, h):
    out = [r(0, top, w, 8, "#06200C"), r(0, top + 8, w, 2, STEEL), r(0, top + 10, w, h - 10, ROAD)]
    mid = top + 10 + (h - 10) // 2
    out += [r(x, mid - 1, 20, 3, G3) for x in range(10, w, 40)]
    return "".join(out)


# ---------------------------------------------------------------- pieces
def hero():
    rng = random.Random(7)
    W, H, GROUND = 880, 360, 290
    defs, rain_layer = rain(rng, W, GROUND, 26)
    b = [sky(W, GROUND), rain_layer]
    x = 0
    while x < W:  # far skyline
        w = rng.randrange(30, 70, 2)
        b.append(building(rng, x, rng.randrange(110, 200, 2), w, GROUND, "#03140A", lit=0.18, win=(2, 3), gap=(7, 9),
                          twinkle=0, lit_colors=[G4, G3]))
        x += w
    bill_l, bill_r = 226, 654
    tallest = None
    for side in ((0, 300), (580, W)):  # near skyline, kept below the billboard
        x = side[0]
        while x < side[1]:
            w = min(rng.randrange(44, 84, 2), side[1] - x)
            top = rng.randrange(130, 236, 2)
            if x < bill_r and x + w > bill_l:
                top = max(top, 168)
            b.append(building(rng, x, top, w, GROUND, rng.choice(BODIES)))
            if tallest is None or top < tallest[1]:
                tallest = (x + w // 2, top)
            x += w
    b.append(antenna(*tallest))
    b.append(building(rng, 300, 190, 280, GROUND, "#0A3314"))
    b += [r(330, 150, 6, 40, STEEL), r(544, 150, 6, 40, STEEL)]
    b.append(f'<g class="neon">{r(bill_l, 26, bill_r - bill_l, 124, G1)}</g>')
    b.append(r(bill_l + 4, 30, bill_r - bill_l - 8, 116, "#010A03"))
    for i, bx in enumerate(range(bill_l + 10, bill_r - 6, 16)):
        b.append(r(bx, 32, 4, 4, PALE, f' class="{"bulbA" if i % 2 else "bulbB"}"'))
    cx = (bill_l + bill_r) // 2
    b.append(ctext(NAME, cx, 44, 6, G1))
    b.append(ctext(TAGLINES[0], cx, 102, 2, PALE))
    b.append(ctext(TAGLINES[1], cx, 124, 2, G2))
    b += [lamp(120, GROUND), lamp(740, GROUND), street(W, GROUND, H - GROUND)]
    b += [car(G3, 304, "east"), car(G2, 334, "west", flip=True)]
    return svg(W, H, f"{NAME}: {', '.join(TAGLINES)}. A pixel city at night under falling green code.", "".join(b), defs)


def hud(records):
    W, H = 880, 120
    accents = [G1, PALE, G2, G1]
    b = [r(0, 0, W, H, BG)]
    for i, ((num, label), acc) in enumerate(zip(records, accents)):
        x, w = 8 + i * 218, 210
        b.append(r(x, 10, w, 100, acc))
        b.append(r(x + 2, 24, w - 4, 84, "#031A08"))
        b += [r(sx, 10, 14, 14, "#06280E") for sx in range(x + 14, x + w, 28)]
        b.append(ctext(num, x + w // 2, 38, 4, acc))
        b.append(ctext(label, x + w // 2, 80, 2, G2))
    return svg(W, H, "City records, live from GitHub: " + ", ".join(f"{n} {l.lower()}" for n, l in records), "".join(b))


def header(title):
    W, H = 880, 52
    b = [r(0, 0, W, H, BG), r(8, 12, 20, 32, "#0A3314"), r(8, 12, 20, 3, EDGE)]
    b += [r(12 + c * 8, 18 + rr * 8, 4, 5, G1 if (c + rr) % 2 else DARK_WIN) for c in range(2) for rr in range(3)]
    b.append(text(title, 40, 16, 3, G1))
    end = 40 + text_width(title, 3) + 16
    b += [r(x, 26, 6, 2, G4) for x in range(end, W - 24, 12)]
    b.append(r(W - 16, 23, 8, 8, PALE, ' class="blink"'))
    return svg(W, H, title.lstrip("> ").title(), "".join(b))


def landmarks(project_stars):
    rng = random.Random(11)
    W, H, GROUND = 880, 300, 268
    top_stars = max(max(project_stars), 1)
    accents = [G1, PALE, G2, G1, PALE, G2, G1]
    b = [sky(W, GROUND)]
    for i, ((repo, lines), stars, acc) in enumerate(zip(PROJECTS, project_stars, accents)):
        x, w = 12 + i * 124, 112
        height = 100 + round(84 * math.log1p(stars) / math.log1p(top_stars))  # ponytail: log scale so one big repo doesn't flatten the rest
        top = GROUND - height
        body = BODIES[i % len(BODIES)]
        b.append(building(rng, x, top, w, GROUND - 24, body, lit=0.5, start=26))
        b.append(r(x, GROUND - 26, w, 26, body))
        b.append(r(x + w // 2 - 9, GROUND - 22, 18, 22, "#000000") + r(x + w // 2 - 9, GROUND - 22, 18, 3, acc))
        b.append(ctext(f"* {fmt(stars)}", x + w // 2, top + 8, 2, PALE))
        sign_h = 12 + 18 * len(lines) - 4
        sy = top - sign_h - 6
        b.append(r(x + w // 2 - 2, sy + sign_h, 4, 6, STEEL))
        b.append(r(x - 4, sy, w + 8, sign_h, acc) + r(x - 2, sy + 2, w + 4, sign_h - 4, "#010A03"))
        for li, line in enumerate(lines):
            b.append(ctext(line, x + w // 2, sy + 6 + li * 18, 2, acc))
        if stars == top_stars:
            b.append(antenna(x + 14, sy))
    b.append(r(0, GROUND, W, H - GROUND, "#06200C") + r(0, GROUND, W, 2, STEEL))
    names = ", ".join(f"{repo} ({s} stars)" for (repo, _), s in zip(PROJECTS, project_stars))
    return svg(W, H, f"Landmarks, one building per project, height follows live stars: {names}", "".join(b))


def footer():
    rng = random.Random(3)
    W, H, GROUND = 880, 160, 106
    b = [sky(W, GROUND)]
    x = 0
    while x < W:
        w = rng.randrange(30, 60, 2)
        b.append(building(rng, x, rng.randrange(80, 98, 2), w, GROUND, "#03140A", lit=0.15, win=(2, 3), gap=(7, 6),
                          twinkle=0, start=4, lit_colors=[G4, G3]))
        x += w
    b.append(ctext(FOOTER[0], W // 2, 18, 3, G1, "neon"))
    b.append(ctext(FOOTER[1], W // 2, 54, 2, PALE))
    b += [lamp(80, GROUND), lamp(780, GROUND), street(W, GROUND, H - GROUND), car(G2, 122, "east")]
    return svg(W, H, f"{FOOTER[0].capitalize()}. {FOOTER[1].capitalize()}.", "".join(b))


def main():
    data = stats_from(fetch(USER))
    os.makedirs(OUT, exist_ok=True)
    files = {"hero.svg": hero(), "records.svg": hud(data["records"]),
             "landmarks.svg": landmarks(data["project_stars"]), "footer.svg": footer()}
    files.update({f"h-{k}.svg": header(v) for k, v in HEADERS.items()})
    for name, content in files.items():
        xml.dom.minidom.parseString(content)  # fails loudly on invalid XML (GitHub would show a broken image)
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
    print(f"{datetime.date.today()}: wrote {len(files)} files to {os.path.normpath(OUT)}")
    print("records:", data["records"], "stars:", dict(zip((p for p, _ in PROJECTS), data["project_stars"])))


def selfcheck():
    assert fmt(999) == "999" and fmt(1000) == "1K" and fmt(2908) == "2.9K" and fmt(12345) == "12K"
    day = lambda d, c: {"date": f"2026-11-{d:02d}", "contributionCount": c}
    assert streak([day(1, 0), day(2, 3), day(3, 1), day(4, 0)]) == 2  # today empty: still counts yesterday's run
    assert streak([day(1, 1), day(2, 0), day(3, 5)]) == 1
    used = NAME + "".join(TAGLINES) + "".join(HEADERS.values()) + "".join(FOOTER) + RAIN + "* K0123456789"
    used += "CONTRIBUTIONSDAY STREAKPULL REQUESTSSTARS EARNED" + "".join("".join(l) for _, l in PROJECTS)
    assert set(used.upper()) <= set(GLYPHS), set(used.upper()) - set(GLYPHS)


if __name__ == "__main__":
    selfcheck()
    main()
