"""Draws the pink stats cards in images/ from live GitHub data. Standard library only.

Run:  GITHUB_TOKEN=$(gh auth token) python3 scripts/cards.py
"""
import json, os, urllib.request
from datetime import date
from pathlib import Path

USER = "Pavnee02"
OUT = Path(__file__).resolve().parent.parent / "images"
PINKS = ["#F58FAE", "#FFD3DE", "#D9668A", "#FFE3B8", "#C99AD6", "#A8566F"]

# Pixel font, 7 rows per letter (p, g, q, y hang two rows lower).
GLYPHS = {
    "a": "....|....|.##.|...#|.###|#..#|.###", "b": "#...|#...|###.|#..#|#..#|#..#|###.",
    "c": "...|...|.##|#..|#..|#..|.##", "d": "...#|...#|.###|#..#|#..#|#..#|.###",
    "e": "....|....|.##.|#..#|####|#...|.###", "f": ".##|#..|###|#..|#..|#..|#..",
    "g": "....|....|.###|#..#|#..#|#..#|.###|...#|.##.", "h": "#...|#...|###.|#..#|#..#|#..#|#..#",
    "i": "#|.|#|#|#|#|#", "k": "#...|#...|#..#|#.#.|##..|#.#.|#..#", "l": "#|#|#|#|#|#|#",
    "m": ".....|.....|##.#.|#.#.#|#.#.#|#.#.#|#.#.#", "n": "....|....|###.|#..#|#..#|#..#|#..#",
    "o": "....|....|.##.|#..#|#..#|#..#|.##.", "p": "....|....|###.|#..#|#..#|#..#|###.|#...|#...",
    "r": "...|...|#.#|##.|#..|#..|#..", "s": "....|....|.###|#...|.##.|...#|###.",
    "t": ".#.|.#.|###|.#.|.#.|.#.|..#", "u": "....|....|#..#|#..#|#..#|#..#|.###",
    "v": ".....|.....|#...#|#...#|#...#|.#.#.|..#..", "w": ".....|.....|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "y": "....|....|#..#|#..#|#..#|#..#|.###|...#|.##.",
    "0": ".##.|#..#|#..#|#..#|#..#|#..#|.##.", "1": ".#.|##.|.#.|.#.|.#.|.#.|###",
    "2": ".##.|#..#|...#|..#.|.#..|#...|####", "3": "###.|...#|...#|.##.|...#|...#|###.",
    "4": "#..#|#..#|#..#|####|...#|...#|...#", "5": "####|#...|###.|...#|...#|#..#|.##.",
    "6": ".##.|#...|###.|#..#|#..#|#..#|.##.", "7": "####|...#|...#|..#.|..#.|.#..|.#..",
    "8": ".##.|#..#|#..#|.##.|#..#|#..#|.##.", "9": ".##.|#..#|#..#|.###|...#|...#|.##.",
    " ": "..|..|..|..|..|..|..",
}


def pixel(text, x, y, size, fill, anchor="start"):
    width = (sum(len(GLYPHS[c].split("|")[0]) + 1 for c in text) - 1) * size
    x -= {"start": 0, "middle": width / 2}[anchor]
    d = ""
    for c in text:
        rows = GLYPHS[c].split("|")
        for r, row in enumerate(rows):
            for k, bit in enumerate(row):
                if bit == "#":
                    d += f"M{x + k * size:.1f} {y + r * size:.1f}h{size}v{size}h-{size}z"
        x += (len(rows[0]) + 1) * size
    return f'<path fill="{fill}" d="{d}"/>'


def label(text, x, y, size=14, fill="#F3C3D0", anchor="middle", weight=500):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{text}</text>')


def card(name, w, h, title, desc, body, style=""):
    """Dark plum glass panel with pink glows, like the monitor in the banner."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{desc}" font-family="'Segoe UI',-apple-system,Helvetica,Arial,sans-serif">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#55304A"/><stop offset="1" stop-color="#2D1824"/></linearGradient>
<radialGradient id="a"><stop stop-color="#FF7FA8" stop-opacity=".6"/><stop offset="1" stop-color="#FF7FA8" stop-opacity="0"/></radialGradient>
<radialGradient id="b"><stop stop-color="#D98BE0" stop-opacity=".34"/><stop offset="1" stop-color="#D98BE0" stop-opacity="0"/></radialGradient>
<clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>
<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#bg)"/><ellipse cx="{w * .88:.0f}" cy="0" rx="{w * .34:.0f}" ry="{h * .95:.0f}" fill="url(#a)"/><ellipse cx="{w * .14:.0f}" cy="{h}" rx="{w * .32:.0f}" ry="{h * .8:.0f}" fill="url(#b)"/></g>
<rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="12" fill="#fff" fill-opacity=".07" stroke="#FFD3DE" stroke-opacity=".38"/>
{pixel(title, 30, 30, 2.6, "#FFE9EE")}
{body}</svg>'''
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")


def streaks(counts):
    """(current, longest) run of active days. Today may still be empty, so it cannot end a streak."""
    longest = run = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for n in reversed(counts[:-1] if counts and not counts[-1] else counts):
        if not n:
            break
        current += 1
    return current, longest


def fetch():
    query = """query($u:String!){user(login:$u){createdAt followers{totalCount}
      contributionsCollection{totalCommitContributions contributionCalendar{totalContributions
        weeks{contributionDays{date contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){nodes{
        name stargazerCount homepageUrl languages(first:10){edges{size node{name}}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as res:
        reply = json.load(res)
    if reply.get("errors"):
        raise SystemExit(f"GitHub said no: {reply['errors']}")
    return reply["data"]["user"]


def main():
    u = fetch()
    repos = u["repositories"]["nodes"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = [w["contributionDays"] for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    counts = [d["contributionCount"] for d in days]
    current, longest = streaks(counts)
    today = date.today()

    # Stats: skip anything still at zero, so the card never shows an empty score.
    stats = [(cal["totalContributions"], "contributions"),
             (u["contributionsCollection"]["totalCommitContributions"], "commits"),
             (len(repos), "public repos"), (sum(r["stargazerCount"] for r in repos), "stars"),
             (u["followers"]["totalCount"], "followers")]
    stats = [s for s in stats if s[0]][:4]
    step = 435 / max(len(stats), 1)
    card("stats", 495, 195, "github stats", "GitHub stats: " + ", ".join(f"{n} {t}" for n, t in stats),
         "".join(pixel(str(n), 30 + step * (i + .5), 82, 6, "#fff", "middle") + label(t, 30 + step * (i + .5), 150)
                 for i, (n, t) in enumerate(stats))
         + label("past year", 465, 45, 11.5, "#E3A9BA", "end"))

    # Streak: a heart that beats around the current streak, or the best one between streaks.
    busiest = max(sum(d["contributionCount"] for d in w) for w in weeks)
    centre = (current, "current streak") if current else (longest, "longest streak")
    right = (longest, "longest streak") if current else (busiest, "busiest week")
    heart = "M0 12C-5-8-36-7-34 18-32 36-12 45 0 58 12 45 32 36 34 18 36-7 5-8 0 12Z"
    card("streak", 495, 195, "streak", f"Streak in days: {current} current, {longest} longest",
         pixel(str(sum(1 for c in counts if c)), 105, 82, 6, "#fff", "middle") + label("active days", 105, 150)
         + f'<g transform="translate(247.500 60) scale(1.25)"><path class="h" d="{heart}" fill="#F58FAE" stroke="#FFD3DE" stroke-width="2"/></g>'
         + pixel(str(centre[0]), 247.5, 79, 5, "#5A2740", "middle") + label(centre[1], 247.5, 155, 14, "#FFE9EE", weight=700)
         + pixel(str(right[0]), 390, 82, 6, "#fff", "middle") + label(right[1], 390, 150),
         ".h{transform-box:fill-box;transform-origin:center;animation:h 1.8s ease-in-out infinite}@keyframes h{0%,40%,100%{transform:scale(1)}15%{transform:scale(1.07)}28%{transform:scale(.98)}}")

    # Languages, by bytes of code across public repos, minus this one (it only holds this script).
    size = {}
    for r in (r for r in repos if r["name"] != USER):
        for e in r["languages"]["edges"]:
            size[e["node"]["name"]] = size.get(e["node"]["name"], 0) + e["size"]
    total = sum(size.values()) or 1
    top = sorted(size.items(), key=lambda kv: -kv[1])[:6]
    body, x = '<clipPath id="bar"><rect x="30" y="78" width="800" height="22" rx="11"/></clipPath><g clip-path="url(#bar)">', 30
    for i, (_, n) in enumerate(top):
        w = 800 * n / total
        body += f'<rect x="{x:.1f}" y="78" width="{w + .5:.1f}" height="22" fill="{PINKS[i]}"/>'
        x += w
    body += "</g>"
    for i, (lang, n) in enumerate(top):
        cx = 30 + i * 800 / len(top)
        body += (f'<circle cx="{cx + 7:.1f}" cy="134" r="7" fill="{PINKS[i]}"/>' + label(lang, cx + 24, 139, 16, "#FFE9EE", "start", 600)
                 + label(f"{100 * n / total:.0f}%", cx + 24, 160, 14, anchor="start"))
    card("languages", 860, 190, "top languages",
         "Top languages: " + ", ".join(f"{k} {100 * n / total:.0f}%" for k, n in top), body)

    # Trophies: each one is a real number from the account.
    years = (today - date.fromisoformat(u["createdAt"][:10])).days // 365
    wins = [(sum(1 for r in repos if r["homepageUrl"]), "live sites"), (len(size), "languages"),
            (longest, "day streak"), (max(counts), "best day"), (years, "years here")]
    wins = [t for t in wins if t[0]]
    body = ""
    for i, (n, t) in enumerate(wins):
        cx = 30 + 800 * (i + .5) / len(wins)
        body += (f'<g transform="translate({cx:.1f} 104)" stroke="#5A2740" stroke-width="3" stroke-linejoin="round">'
                 '<path d="M-31 8C-52 4-50 38-24 40M31 8C52 4 50 38 24 40" fill="none" stroke="#FFD3DE" stroke-width="6"/>'
                 '<path d="M-16 1C-24-20-20-34-13-34-5-34-5-16-6 1zM16 1C24-20 20-34 13-34 5-34 5-16 6 1z" fill="#FFD3DE"/>'
                 '<path d="M-33 0h66c0 36-10 56-33 60-23-4-33-24-33-60z" fill="#F58FAE"/><path d="M-7 60h14v12H-7z" fill="#D9668A"/>'
                 '<rect x="-24" y="71" width="48" height="12" rx="5" fill="#FFE3B8"/></g>'
                 + pixel(str(n), cx, 116, 4.4, "#5A2740", "middle") + label(t, cx, 214, 15, "#FFE9EE", weight=600))
    card("trophies", 860, 243, "trophies", "Trophies: " + ", ".join(f"{n} {t}" for n, t in wins), body)

    # Activity: contributions per week.
    per_week = [sum(d["contributionCount"] for d in w) for w in weeks]
    peak = max(busiest, 1)
    px = lambda i: 40 + i * 780 / (len(per_week) - 1)
    py = lambda n: 178 - 96 * n / peak
    line = f"M{px(0):.1f} {py(per_week[0]):.1f}"
    for i in range(1, len(per_week)):
        mid = (px(i - 1) + px(i)) / 2
        line += f"C{mid:.1f} {py(per_week[i - 1]):.1f} {mid:.1f} {py(per_week[i]):.1f} {px(i):.1f} {py(per_week[i]):.1f}"
    months = "".join(label(f"{date.fromisoformat(w[0]['date']):%b}", px(i), 204, 12) for i, w in enumerate(weeks)
                     if i and w[0]["date"][:7] != weeks[i - 1][0]["date"][:7] and i < len(weeks) - 1)
    card("activity", 860, 230, "activity", f"{cal['totalContributions']} contributions in the past year, by week",
         f'<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#FF8FB1" stop-opacity=".75"/><stop offset="1" stop-color="#FF8FB1" stop-opacity=".05"/></linearGradient></defs>'
         f'<path d="{line}V178H40z" fill="url(#f)"/><path d="{line}" fill="none" stroke="#FFC2D3" stroke-width="3" stroke-linecap="round"/>' + months
         + "".join(f'<circle cx="{px(i):.1f}" cy="{py(n):.1f}" r="5" fill="#fff" stroke="#F58FAE" stroke-width="3"/>' for i, n in enumerate(per_week) if n)
         + label(f"busiest week: {peak}", 830, 45, 12, "#E3A9BA", "end"))

    # The rabbit hops along the year and lands on every active week.
    cell = lambda c, r: (59 + c * 14, 74 + r * 14)
    body, best = "", max(max(counts), 1)
    # Every week gets all 7 squares, so the picture (and the repo) only changes when the data does.
    for c, w in enumerate(weeks):
        on = {(date.fromisoformat(d["date"]).weekday() + 1) % 7: d["contributionCount"] for d in w}
        for r in range(7):
            n, (cx, cy) = on.get(r, 0), cell(c, r)
            body += (f'<rect x="{cx}" y="{cy}" width="11" height="11" rx="3" '
                     + (f'fill="{["#D9668A", "#F58FAE", "#FFC2D3"][min(2, 3 * n // (best + 1))]}" class="on"/>' if n else 'fill="#fff" fill-opacity=".1"/>'))
    stops = []
    for c, w in enumerate(weeks):
        busy = [d for d in w if d["contributionCount"]]
        if busy:
            stops.append(cell(c, (date.fromisoformat(busy[-1]["date"]).weekday() + 1) % 7))
        elif c % 5 == 0:
            stops.append(cell(c, 6))
    path = f"M{stops[0][0]} {stops[0][1]}"
    for (x0, y0), (x1, y1) in zip(stops, stops[1:]):
        path += f"Q{(x0 + x1) / 2:.0f} {min(y0, y1) - 34} {x1} {y1}"
    bunny = ('<g class="hop"><g transform="translate(-14 -36) scale(1.45)" stroke="#5A2740" stroke-width="2" stroke-linejoin="round">'
             '<path d="M19 9C10-8 13-17 18-16 24-14 25-2 25 8zM26 8C24-8 29-17 33-14 37-11 32 0 30 9z" fill="#FFC2D3"/>'
             '<circle cx="1" cy="24" r="5" fill="#fff"/><ellipse cx="13" cy="24" rx="13" ry="10" fill="#FF9DB9"/><circle cx="26" cy="15" r="10" fill="#FF9DB9"/>'
             '<ellipse cx="9" cy="33" rx="7" ry="3.500" fill="#FFC2D3"/><ellipse cx="22" cy="33" rx="4.500" ry="3" fill="#FFC2D3"/></g>'
             '<g transform="translate(-14 -36) scale(1.45)"><circle cx="29" cy="13" r="1.900" fill="#5A2740"/><circle cx="25" cy="18" r="2.300" fill="#F2668C"/></g></g>')
    card("bunny-graph", 860, 205, "rabbit on the run", f"A pink rabbit hopping along {cal['totalContributions']} contributions from the past year",
         body + bunny + label(f"{cal['totalContributions']} contributions in the past year", 830, 45, 12, "#E3A9BA", "end"),
         f".hop{{offset-path:path('{path}');offset-rotate:0deg;offset-distance:100%;animation:hop {len(stops) * .75:.1f}s linear infinite}}"
         "@keyframes hop{0%{offset-distance:0%}92%,100%{offset-distance:100%}}.on{animation:on 2.4s ease-in-out infinite}@keyframes on{50%{fill-opacity:.55}}")


assert streaks([1, 1, 0, 1, 1, 1, 0]) == (3, 3) and streaks([1, 0, 0]) == (0, 1) and streaks([]) == (0, 0)

if __name__ == "__main__":
    main()
