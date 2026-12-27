"""My last few months, seen from a corner. One block for each day, and the orange ones are my longest streak.

    python3 tools/year.py

A GitHub Action runs this every night, see .github/workflows/tonight.yml.
"""
import math
from datetime import date, timedelta
from pathlib import Path
from count import board, YEAR, all_days, read
from kit import BODY, BOLD, CX, HEAD, MONO, MOODS, L, P, block, iso, poly, quad
from stage import Stage, n

ROOT = Path(__file__).parents[1]
LOOP = 12.0
short = lambda d: f"{date.fromisoformat(d):%b} {date.fromisoformat(d).day}"


def draw(data, b, C, phone):
    count, c, tall = (28, 12.6, 62) if phone else (31, 25, 128)
    W = 400 if phone else 1000
    until, days = date.fromisoformat(data["until"]), all_days(data)
    monday = until - timedelta(days=until.weekday() + 7 * (count - 1))
    # weeks run down to the right, days down to the left
    ox = 7 * c * CX + (W - (count + 7) * c * CX) / 2
    oy = (134 if phone else 150)
    H = oy + (count + 7) * c * .5 + (100 if phone else 16)
    S = Stage(W, H, LOOP, 7.4)
    top = max(days.values(), default=1)
    lo, hi = date.fromisoformat(b["longest"]["from"]), date.fromisoformat(b["longest"]["to"])
    shades = [C["top"], C["right"], C["line"], C["soft"]] if C["name"] == "light" else ["#262c34", C["line"], "#7d8590", C["soft"]]
    mix = lambda a, z, f: "#" + "".join(f"{round(int(a[i:i+2],16)*(1-f)+int(z[i:i+2],16)*f):02x}" for i in (1, 3, 5))
    g, w = c * .1, c * .8
    streak = []
    for i in range(count):
        flat, solid = "", ""
        for j in range(7):
            d = monday + timedelta(days=7 * i + j)
            if d > until:
                continue
            v = days.get(d.isoformat(), 0)
            x, y = i * c + g, j * c + g
            if not v:
                flat += quad(x, y, w, w)
                continue
            f = math.sqrt(v / top)
            h = 3 + (tall - 3) * f
            if lo <= d <= hi:
                solid += block(x, y, w, w, 0, h, C, top="#ff7d4d", left=C["hot"], right=C["hot2"], stroke=C["hot3"], sw=.5)
                streak.append((d, x + w / 2, y + w / 2, h))
            else:
                t = mix(shades[0], shades[2], f)
                solid += block(x, y, w, w, 0, h, C, top=t, left=mix(t, C["ink"] if C["name"] == "light" else C["bg"], .16 if C["name"] == "light" else .3), right=mix(t, C["ink"] if C["name"] == "light" else C["bg"], .32 if C["name"] == "light" else .55), stroke=mix(t, C["ink"] if C["name"] == "light" else C["soft"], .38), sw=.6)
        t0 = .3 + 1.9 * i / count
        S.add(f'<g transform="translate({n(ox)} {n(oy)})">')
        if flat:
            S.add(P(flat, C["faint"] if C["name"] == "dark" else "#eff2f5"))
        if solid:
            S.add(S.move(solid, [(0, 0, 0, 0, 1, 1), (t0, 0, 0, 0, 1, 1, "ease-in-out"), (t0 + .22, 0, -c * .75, 0, 1, 1, "ease-in-out"), (t0 + .5, 0, 0, 0, 1, 1)]))
        S.add("</g>")

    # the dot walks over the streak, one day at a time
    if streak:
        r = c * .42
        t, pts = 3.0, []
        px = [(ox + iso(x, y, h)[0], oy + iso(x, y, h)[1] - r * .9) for _, x, y, h in streak]
        pace = min(.2, 4.2 / len(px))
        X, Y = px[0]
        pts += [(0, X, Y - 60), (t - .35, X, Y - 60), (t, X, Y)]
        for (ax, ay), (bx, by) in zip(px, px[1:]):
            peak = min(ay, by) - c * .8
            pts += [(t + pace * .5, (ax + bx) / 2, peak), (t + pace, bx, by)]
            t += pace
        pts += [(LOOP - .8, *px[-1]), (LOOP, *px[-1])]
        ball = f'<circle r="{n(r)}" fill="{C["ink"]}" stroke="{C["bg"]}" stroke-width="1.5"/>'
        S.add(S.fade(S.travel(ball, pts), [(0, 0), (2.6, 0), (2.8, 1), (LOOP - 1, 1), (LOOP - .8, 0)]))

    big, bs, ms = (46, 16, 12.5) if phone else (78, 20, 16)
    total = f"{b['contributions']:,}"
    head = f"{b['longest']['days']} days"
    span = f"{short(b['longest']['from'])} to {short(b['longest']['to'])}"
    now = "and still going" if b["still_going"] else f"now on day {b['current']}" if b["current"] else ""
    if phone:
        S.add(S.text(HEAD, total, 0, 42, big, C["ink"]), S.text(BODY, "contributions in the last year", 1, 65, bs, C["soft"]))
        S.add(S.text(HEAD, head, 0, H - 44, big, C["hot"]), S.text(BODY, "in a row, my longest", 1, H - 21, bs, C["soft"]), S.text(MONO, span + (", " + now if now else ""), 1, H - 3, ms * .95, C["soft"]))
    else:
        S.add(S.text(HEAD, total, W, 66, big, C["ink"], "end"), S.text(BODY, "contributions in the last year", W, 97, bs, C["soft"], "end"))
        S.add(S.text(HEAD, head, 0, H - 78, big, C["hot"]), S.text(BODY, "in a row, my longest", 3, H - 48, bs, C["soft"]), S.text(MONO, span + (", " + now if now else ""), 3, H - 20, ms, C["soft"]))
    return S.svg(f"{total} contributions in the last year. {head} in a row, my longest, {span}. {now}", "A field of blocks, one for each day, taller when I did more. An orange run of them is my longest streak.")


def main():
    data, b = read(YEAR), board()
    for shape in ("", "-phone"):
        for C in MOODS:
            svg = draw(data, b, C, bool(shape))
            (ROOT / f"assets/year-{C['name']}{shape}.svg").write_text(svg)
            print(f"year-{C['name']}{shape}.svg", len(svg) // 1024, "KB")


if __name__ == "__main__":
    main()
