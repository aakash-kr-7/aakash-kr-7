"""How I got here: one picture for each project, so each one can be its own link. MENO and Asweare are the big ones.

    python3 tools/road.py
"""
from pathlib import Path
from kit import BODY, BOLD, HEAD, L, MONO, MOODS, P, block, iso, poly, quad
from stage import Stage, n

ROOT = Path(__file__).parents[1]
LOOP = 9.0
ROAD = [
    ("aether", "Aether", "Mar 2025", "A wellness app two of us made in second year. It's where I learned the basics of Flutter and Firebase.", "Flutter · Firebase", 0),
    ("sol", "Sol", "May 2026", "AI companions that remember you. I tried to simulate real human behavior, and it was fun. It taught me SQLite, agent memory and memory management.", "FastAPI · SQLite · ChromaDB", 1),
    ("meno", "MENO", "Jun 2026", "Memory for coding agents. I started it to play around with MCP and memory graphs, and then I actually needed it. It checks every note against the code before an agent trusts it.", "Python · MCP · open source", 2),
    ("shouldbuild", "ShouldBuild", "Jul 2026", "Tells you if your startup idea is worth building. It taught me PostgreSQL, AI pipelines and endpoints. The AI does the research, and my code does the scoring.", "Next.js · Supabase · Gemini", 1),
    ("asweare", "Asweare", "Oct 2026", "A new way to do social media, and everything went into it: Flutter from Aether, PostgreSQL from ShouldBuild, and MENO so my agents remember what we decided. It's live, and people use it every day.", "Flutter · TypeScript · PostgreSQL · AWS", 2),
]


def flat(x, y, z, s):
    """Lay words down on a floor."""
    a, b = iso(x, y, z)
    return f'<g transform="translate({n(a)} {n(b)}) matrix(.866 .5 -.866 .5 0 0)">{s}</g>'


def bars(rows, w=2.2, col=None):
    return "".join(poly([iso(a, y, z), iso(b, y, z)], False) for a, b, y, z in rows)


def aether(S, A, C):
    x, y, w, d = A * .28, A * .1, A * .44, A * .8
    out = block(x, y, w, d, 0, 5, C, top="#fff" if C["name"] == "light" else C["faint"], stroke=C["soft"])
    out += P(quad(x + w * .14, y + d * .12, w * .72, d * .3, 5), C["line"])
    return out + L(bars([(x + w * .14, x + w * f, y + d * g, 5) for f, g in ((.86, .54), (.6, .66), (.75, .78))]), C["soft"], 1.8)


def sol(S, A, C):
    top = "#fff" if C["name"] == "light" else C["faint"]
    a = block(A * .08, A * .16, A * .5, A * .26, 0, 5, C, top=top, stroke=C["soft"]) + L(bars([(A * .15, A * .5, A * .25, 5), (A * .15, A * .4, A * .33, 5)]), C["soft"], 1.8)
    b = block(A * .42, A * .56, A * .5, A * .26, 0, 5, C, top=C["hot"], left=C["hot2"], right=C["hot3"], stroke="none") + L(bars([(A * .49, A * .84, A * .65, 5), (A * .49, A * .7, A * .73, 5)]), "#fff", 1.8)
    hop = lambda g, t: S.move(g, [(0, 0, 0, 0, 1, 1), (t, 0, 0, 0, 1, 1, "ease-out"), (t + .25, 0, -7, 0, 1, 1, "ease-in"), (t + .5, 0, 0, 0, 1, 1)])
    return hop(a, 1.6) + hop(b, 2.4)


def shouldbuild(S, A, C):
    out, hs = "", [.5, .8, .35, .62, .95, .45, .7, .3, .88, .55, .74, 1]  # twelve, like the twelve things it scores
    for i, h in enumerate(hs):
        c, r = i % 4, i // 4
        w = A * .15
        x, y, h = A * .1 + c * A * .22, A * .14 + r * A * .28, h * A * .42
        last = i == 11
        g = block(x, y, w, w, 0, h, C, top="#ff7d4d" if last else None, left=C["hot"] if last else None, right=C["hot2"] if last else None, stroke=C["hot3"] if last else C["soft"], sw=.8)
        bx, by = iso(x + w / 2, y + w / 2)
        t = 1.2 + i * .12
        out += S.move(g, [(0, 0, 0, 0, 1, 1), (t, 0, 0, 0, 1, 1, "ease-in"), (t + .18, 0, 0, 0, 1, .35, "ease-out"), (t + .5, 0, 0, 0, 1, 1.12), (t + .66, 0, 0, 0, 1, 1)], at=(bx, by))
    return out


def meno(S, A, C):
    light = C["name"] == "light"
    top, m = "#fff" if light else C["faint"], A * .07
    rows = [(.0, .42), (.08, .7), (.08, .56), (.16, .82), (.16, .48), (.16, .66), (.08, .3), (.0, .52), (.08, .76), (.08, .4), (.0, .2)]
    step = A * .86 / (len(rows) - 1)
    line = lambda i, z=0: (m + rows[i][0] * A, m + rows[i][1] * A, m + i * step, z)
    sw = A * .022
    changed, fixed = 2.6, 6.2
    out = L(bars([line(i) for i in range(len(rows)) if i != 5]), C["soft"], sw, ' stroke-linecap="round" opacity=".7"')
    x0, x1, y, _ = line(5)
    out += S.show(L(bars([(x0, x1, y, 0)]), C["soft"], sw, ' stroke-linecap="round" opacity=".7"'), [(0, changed)])
    out += S.show(L(bars([(x0, x0 + A * .24, y, 0), (x0 + A * .3, x0 + A * .68, y, 0)]), C["hot"], sw, ' stroke-linecap="round"'), [(changed, LOOP - .3)])
    out += S.show(L(bars([(x0, x1, y, 0)]), C["soft"], sw, ' stroke-linecap="round" opacity=".7"'), [(LOOP - .3, LOOP)])

    def note(i, x, t, words, hot=False):
        w, d, z = A * .36, A * .24, A * .2
        yy = m + i * step - d / 2
        a, b = iso(x + w / 2, yy + d / 2), iso(x + w / 2, yy + d / 2, z)
        tie = L(f"M{n(a[0])} {n(a[1])}V{n(b[1])}", C["hot"] if hot else C["soft"], 1.4, ' stroke-dasharray="2 4"')
        sh = P(quad(x, yy, w, d), "#000", f' opacity="{.07 if light else .3}"')
        body = block(x, yy, w, d, z, 4, C, top=C["hot"] if hot else top, left=C["hot2"] if hot else C["left"], right=C["hot3"] if hot else C["right"], stroke="none" if hot else C["soft"], sw=1.2)
        fs = A * .05
        if words:
            s = "".join(S.text(MONO, q, 0, j * fs * 1.35, fs, "#fff" if hot else C["ink"]) for j, q in enumerate(words))
            body += flat(x + w * .1, yy + d * .42, z + 4, s)
        else:
            body += L(bars([(x + w * .14, x + w * f, yy + d * g, z + 4) for f, g in ((.8, .34), (.6, .62))]), C["soft"], sw * .8, ' stroke-linecap="round"')
        return sh, tie, body

    for i, x, words in ((1, A * .56, None), (9, A * .18, None)):
        sh, tie, body = note(i, x, 0, words)
        out += sh + tie + S.loopy(body, 4.6 + i * .3, (0, 0, 0, 1, 1), (0, -4, 0, 1, 1))
    sh, tie, a = note(5, A * .5, 0, ["use", "SQLite"])
    _, tie2, b = note(5, A * .5, 0, ["CHECK", "FIRST"], True)
    _, _, c = note(5, A * .5, 0, ["use", "Postgres"])
    shake = [(0, 0, 0, 0, 1, 1), (changed + .1, 0, 0, 0, 1, 1, "ease-out"), (changed + .3, 0, -A * .07, 0, 1, 1), (changed + .42, -4, -A * .07, 0, 1, 1), (changed + .54, 4, -A * .07, 0, 1, 1), (changed + .66, 0, -A * .07, 0, 1, 1), (fixed, 0, -A * .07, 0, 1, 1, "ease-in"), (fixed + .25, 0, 0, 0, 1, 1)]
    out += sh + S.show(tie, [(0, changed + .1), (fixed, LOOP)]) + S.show(tie2, [(changed + .1, fixed)])
    return out + S.move(S.show(a, [(0, changed + .1), (LOOP - .3, LOOP)]) + S.show(b, [(changed + .1, fixed)]) + S.show(c, [(fixed, LOOP - .3)]), shake)


def asweare(S, A, C):
    light = C["name"] == "light"
    top = "#fff" if light else "#262c34"
    x, y, w, d = A * .22, A * .06, A * .52, A * .88
    phone = block(x, y, w, d, 0, 9, C, top="#1c1f24" if light else "#0b0e13", left="#2c3138" if light else "#1b2129", right="#111317" if light else "#0b0e13", stroke="#1c1f24" if light else C["soft"], sw=1.2)
    phone += P(quad(x + w * .05, y + d * .03, w * .9, d * .94, 9), C["top"] if light else "#161b22")
    sw = A * .016
    open_, shut = 1.0, LOOP - 1.1

    def sheet(z, x, y, w, d, art, hot=False, i=0):
        sh = P(quad(x, y, w, d, 9), "#000", f' opacity="{.08 if light else .3}"')
        g = block(x, y, w, d, 9, 4, C, top=C["hot"] if hot else top, left=C["hot2"] if hot else C["left"], right=C["hot3"] if hot else C["right"], stroke="none" if hot else C["soft"], sw=1.1) + art
        t = open_ + i * .14
        return sh + S.move(g, [(0, 0, 0, 0, 1, 1), (t, 0, 0, 0, 1, 1, "cubic-bezier(.4,0,.15,1)"), (t + .8, 0, -z * 1.06, 0, 1, 1, "ease-in-out"), (t + 1.1, 0, -z, 0, 1, 1, "ease-in-out"), (t + 3.2, 0, -z - 4, 0, 1, 1, "ease-in-out"), (shut, 0, -z, 0, 1, 1, "cubic-bezier(.6,0,.3,1)"), (shut + .8, 0, 0, 0, 1, 1)])

    ln = lambda rows, c=None: L(bars([(a, b, e, 13) for a, b, e in rows]), c or C["soft"], sw, ' stroke-linecap="round"')
    # the plan, a post, a message and the island, each on its own layer
    px, pw = x + w * .1, w * .8
    ticks = "".join(quad(px + pw * .08, y + d * (.735 + .075 * j), pw * .07, pw * .07, 13) for j in range(3))
    plan = sheet(A * .13, px, y + d * .69, pw, d * .26, P(ticks, C["hot"]) + ln([(px + pw * .24, px + pw * f, y + d * (.755 + .075 * j)) for j, f in enumerate((.85, .7, .8))]), i=0)
    head = P(quad(px + pw * .07, y + d * .2, pw * .11, pw * .11, 13), C["soft"]) + ln([(px + pw * .26, px + pw * .62, y + d * .225)])
    photo = P(quad(px + pw * .07, y + d * .29, pw * .86, d * .23, 13), C["line"]) + P(poly([iso(px + pw * .07, y + d * .52, 13), iso(px + pw * .36, y + d * .37, 13), iso(px + pw * .58, y + d * .52, 13)]) + poly([iso(px + pw * .46, y + d * .52, 13), iso(px + pw * .68, y + d * .42, 13), iso(px + pw * .93, y + d * .52, 13)]), C["soft"]) + f'<ellipse cx="{n(iso(px+pw*.76, y+d*.36, 13)[0])}" cy="{n(iso(px+pw*.76, y+d*.36, 13)[1])}" rx="{n(A*.03)}" ry="{n(A*.0175)}" fill="{C["hot"]}"/>'
    post = sheet(A * .27, px, y + d * .16, pw, d * .47, head + photo + ln([(px + pw * .07, px + pw * .66, y + d * .575)]), i=1)
    msg = sheet(A * .4, x + w * .55, y + d * .56, w * .72, d * .13, ln([(x + w * .63, x + w * 1.13, y + d * .605), (x + w * .63, x + w * .95, y + d * .65)], "#fff"), True, i=2)
    isl = sheet(A * .27, x + w * .28, y + d * .05, w * .44, d * .06, "", i=3)
    return phone + plan + post + isl + msg


ART = dict(aether=aether, sol=sol, meno=meno, shouldbuild=shouldbuild, asweare=asweare)


def draw(i, C, phone):
    key, name, when, what, tech, big = ROAD[i]
    hero = big == 2
    first, last = i == 0, i == len(ROAD) - 1
    W = 400 if phone else 1000
    lx = 58 if phone else 214  # the line everything hangs on
    if phone:
        A, th = (172, 9) if hero else (54, 5)
        cx = 152 if hero else lx
        fs, bs, ms = (46, 17, 12.5) if hero else ((24, 15.5, 11.5) if big else (22, 15, 11.5))
        tx, room = (1, 392) if hero else (128, 268)
    else:
        A, th = (238, 13) if hero else ((92, 7) if big else (80, 6))
        cx = lx
        fs, bs, ms = (76, 22.5, 16) if hero else ((36, 18.5, 14.5) if big else (30, 17.5, 14.5))
        tx, room = 462, 520
    S = Stage(W, 100, LOOP, 4.2)
    over = {"asweare": .2, "meno": .02}.get(key, 0) * A  # how much sticks out above the plate
    top = (22 if first else 34 if phone else 40) + over
    # words
    tall = A + th
    if hero and phone:
        ty = top + tall + 58
    else:
        ty = (top + fs * .74) if not hero else top - over + 70
    out, y = S.para(BODY, what, tx + 1, ty + (bs * 1.75 if not hero else bs * 1.95), bs, C["soft"], room, 1.4)
    y += ms * .5
    out += S.text(MONO, tech, tx + 1, y, ms, C["ink"])
    y += ms * 1.9
    out += S.text(MONO, when, tx + 1, y, ms, C["soft"]) if phone or hero else ""
    if not (phone or hero):
        out += S.text(MONO, when, W, ty - 2, ms, C["soft"], "end")
        y -= ms * 1.9
    S.add(out, S.text(HEAD, name, tx - fs * .02, ty, fs, C["ink"]))
    ax, r = tx + HEAD.width(name, fs) + fs * .34, fs * .2
    arrow = L(f"M{n(ax)} {n(ty-fs*.1)}l{n(r*1.9)} {n(-r*1.9)}M{n(ax+r*.35)} {n(ty-fs*.1-r*1.9)}h{n(r*1.55)}v{n(r*1.55)}", C["hot"], max(2, fs * .065), ' stroke-linecap="round" stroke-linejoin="round"')
    S.add(S.move(arrow, [(0, 0, 0, 0, 1, 1), (1, 0, 0, 0, 1, 1, "ease-out"), (1.18, r * .5, -r * .5, 0, 1, 1, "ease-in-out"), (1.45, 0, 0, 0, 1, 1)]))
    H = max(y + (34 if hero else 14), top + tall + (0 if last else 16))
    if last:
        H = max(y + 4, top + tall + 4)
    S.h = H = round(H)

    # the road, in from the last project and out to the next one
    dash = f' stroke-dasharray="2 6"'
    edge_top = top + abs(lx - cx) * .577 if phone and hero else top
    edge_bot = top + A - abs(lx - cx) * .577 + th
    if not last:
        S.add(L(f"M{lx} {n(y + 12 if phone and hero else edge_bot)}V{H}", C["hot"], 2, dash))
        if not (phone and hero):
            S.add(S.travel(f'<circle r="{4 if phone else 5}" fill="{C["hot"]}"/>', [(0, lx, H + 12), (4.4, lx, H + 12), (4.5, lx, edge_bot - 8), (5.3, lx, H + 12), (LOOP, lx, H + 12)]))
    plate = block(0, 0, A, A, -th, th, C)
    S.add(f'<g transform="translate({n(cx)} {n(top)})">', plate)
    S.add(ART[key](S, A, C), "</g>")
    if not first:
        S.body.insert(0, L(f"M{lx} 0V{n(edge_top + 2)}", C["hot"], 2, dash))
    return S.svg(f"{name}, {when}. {what}", f"{name}, made with {tech.replace(' · ', ', ')}.")


def main():
    for i, row in enumerate(ROAD):
        for shape in ("", "-phone"):
            for C in MOODS:
                svg = draw(i, C, bool(shape))
                (ROOT / f"assets/road-{row[0]}-{C['name']}{shape}.svg").write_text(svg)
    print("road done")


if __name__ == "__main__":
    main()
