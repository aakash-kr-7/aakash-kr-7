"""The picture at the top: my app taken apart, with one request going all the way down and back.

    python3 tools/stack.py

The counts are real. There are 40 screens, 312 pins and 823 squares in there, one for each.
"""
import math
from pathlib import Path
from kit import BIG, BODY, BOLD, HEAD, L, MONO, MOODS, P, block, iso, poly, quad
from stage import Stage, n
from v3d import turned

ROOT = Path(__file__).parents[1]
LOOP = 13.0
END = LOOP - 1.0
WIDE = dict(w=1000, h=1004, a=270, ox=716, oy=226, gap=122, name=[("AAKASH KUMAR", 126)], fit=1000,
            intro=(3, 194, 31, 400), sub=(4, 19, 400), label=(2, 34, 15.5, "side"), req=(16.5, 26))
PHONE = dict(w=400, h=1074, a=182, ox=241, oy=374, gap=126, name=[("AAKASH", 112), ("KUMAR", 238)], fit=400,
             intro=(1, 280, 23, 380), sub=(1, 16.5, 380), label=(0, 21.5, 11.5, "corner"), req=(12.5, 18))
FLOORS = [("V, the AI planner", ["Gemini", "tool calling"]), ("~40 screens", ["Flutter", "Dart", "Kotlin"]), ("312 endpoints", ["TypeScript", "Fastify"]),
          ("823 access rules", ["PostgreSQL", "RLS"]), ("~$40 a month", ["AWS CDK", "was $158"])]


def draw(C, G, phone):
    W, H, A, ox, oy, gap = (G[k] for k in ("w", "h", "a", "ox", "oy", "gap"))
    S = Stage(W, H, LOOP, 5.2)
    u, th = A / 270, 14 * A / 270
    ink, soft, line, hot = C["ink"], C["soft"], C["line"], C["hot"]

    size = min(G["fit"] / BIG.width(t, 1) for t, _ in G["name"])
    for t, y in G["name"]:
        S.add(S.text(BIG, t, -size * .02, y, size, ink))
    x, y, fs, room = G["intro"]
    a, y = S.para(HEAD, "I built Asweare, a new way to do social media, from scratch.", x, y, fs, ink, room, 1.12)
    S.add(a)
    x, fs, room = G["sub"]
    S.add(S.para(BODY, "Full-stack engineer, open to tech jobs.", x, y + fs * .15, fs, soft, room, 1.35)[0])

    # ---- the five floors, drawn once around their own top corner --------------------------------------------------
    s1 = f' stroke="{line}" stroke-width="{n(1)}" stroke-linejoin="round"'
    plate = lambda: block(0, 0, A, A, -th, th, C)
    px, py = A * .80, A * .20  # where the request goes through

    def screens():
        out, lines, on = "", "", ""
        cw, ch = A / 8.6, A / 5.35
        for r in range(5):
            for c in range(8):
                x, y = A * .035 + c * cw, A * .035 + r * ch
                w, h = cw * .72, ch * .8
                out += quad(x, y, w, h)
                k = (r * 8 + c) * 7 % 5
                bars = [(.16, .1, .5), (.16, .24, .68), (.16, .24 + .14 * (1 + k % 3), .68), (.16, .8, .3 + .1 * k)]
                for bx, by, bw in bars:
                    lines += poly([iso(x + w * bx, y + h * by), iso(x + w * (bx + bw), y + h * by)], False)
                if k in (1, 4):
                    on += quad(x + w * .16, y + h * .36, w * .68, h * .3)
        return P(out, C["faint"] if C["name"] == "dark" else "#fff", s1) + P(on, line) + L(lines, soft, 1.1 * u, ' opacity=".75"')

    def planner():
        g, f = "", ""
        m, c = A * .06, (A * .88) / 7
        for i in range(8):
            g += poly([iso(m + i * c, m), iso(m + i * c, A - m)], False) + poly([iso(m, m + i * c), iso(A - m, m + i * c)], False)
        for i in (3, 5, 9, 12, 15, 20, 22, 26, 31, 36, 40, 43, 47):
            f += quad(m + i % 7 * c + 3 * u, m + i // 7 * c + 3 * u, c - 6 * u, c * .32)
        return L(g, line, 1) + P(f, line)

    def pins():
        d = ""
        for r in range(13):
            for c in range(24):
                x, y = A * .05 + c * A * .9 / 23.4, A * .05 + r * A * .9 / 12.7
                d += quad(x, y, A * .017, A * .044)
        return P(d, soft)

    def rules():
        d, c = "", A * .92 / 29
        for i in range(823):
            d += quad(A * .04 + i % 29 * c + c * .2, A * .04 + i // 29 * c + c * .2, c * .52, c * .52)
        return P(d, soft, ' opacity=".85"')

    def servers():
        dash = f' stroke-dasharray="{n(4*u)} {n(4*u)}"'
        out = ""
        for x, y, w, d, h in ((.10, .12, .30, .26, 46), (.10, .52, .30, .34, 60), (.56, .56, .32, .30, 40)):
            x, y, w, d, h = x * A, y * A, w * A, d * A, h * u
            out += L(quad(x, y, w, d, h) + quad(x, y, w, d) + "".join(poly([iso(a, b), iso(a, b, h)], False) for a, b in ((x, y + d), (x + w, y + d), (x + w, y))), line, 1.2, dash)
        x, y, w, h = px - A * .14, py - A * .12, A * .28, 58 * u
        out += block(x, y, w, w * .9, 0, h, C, top=C["faint"], stroke=soft, sw=1.3)
        rack = "".join(poly([iso(x + w * .1, y + w * .9, h * f), iso(x + w * .62, y + w * .9, h * f)], False) for f in (.25, .5, .75))
        led = "".join(quad3(x + w * .78, y + w * .9, h * f, 3.4 * u) for f in (.25, .5, .75))
        return out + L(rack, soft, 1.6 * u) + S.loopy(P(led, hot), 1.2, (0, 0, 0, 1, 1), (0, 0, 0, 1, 1))

    def quad3(x, y, z, r):  # a small light on the side facing left
        return poly([iso(x - r, y, z + r), iso(x + r, y, z + r), iso(x + r, y, z - r), iso(x - r, y, z - r)])

    art = [planner, screens, pins, rules, servers]
    open_, there = 1.6, [3.3, 4.1, 4.9, 5.7, 6.5]
    back = 7.3
    Y = [oy + i * gap for i in range(5)]
    qx, qy = iso(px, py)
    squeeze = gap - th * 1.35

    def fly(i):  # apart at the start, together at the end
        d = (2 - i) * squeeze
        return [(0, 0, d, 0, 1, 1), (.55, 0, d, 0, 1, 1, "cubic-bezier(.5,0,.15,1)"), (open_, 0, -d * .035, 0, 1, 1, "ease-in-out"), (open_ + .35, 0, 0, 0, 1, 1), (END, 0, 0, 0, 1, 1, "cubic-bezier(.6,0,.3,1)"), (LOOP - .15, 0, d, 0, 1, 1)]

    # the request: down one floor at a time, then straight back up
    start = Y[0] + qy - 92 * u
    path = [(0, start), (there[0] - .42, start)]
    for i, t in enumerate(there):
        rest = Y[i] + qy - (58 * u + 6 * u if i == 4 else 6 * u)
        path += [(t, rest), (t + .38, rest)]
    up = path[-1][1]
    path += [(back, up), (back + .9, start), (LOOP, start)]
    r = 8.5 * u
    cube = block(-r, -r, 2 * r, 2 * r, -r, 2 * r, C, top="#ff8a5c", left=hot, right=C["hot2"], stroke="none")
    glow = f'<ellipse rx="{n(34*u)}" ry="{n(20*u)}" fill="{hot}" opacity=".16"/>'

    alive = [(there[0] - .75, back + 1.0)]
    for i in reversed(range(5)):
        yb = Y[i]
        # what you can see of the request below the floor above this one
        inner = plate() + art[i]()
        hit = there[i]
        if i < 4:
            S.defs.append(f'<clipPath id="f{i}"><path d="{quad(0, 0, A, A)}"/></clipPath>')
            ring = f'<ellipse rx="{n(A*.62)}" ry="{n(A*.62*.577)}" fill="none" stroke="{hot}" stroke-width="{n(5*u)}"/>'
            for t in (hit, back + .9 * (4 - i) / 4):
                w = S.move(ring, [(0, 0, 0, 0, 0, 0), (t - .02, 0, 0, 0, 0, 0), (t, 0, 0, 0, .04, .04, "ease-out"), (t + 1.0, 0, 0, 0, 1.75, 1.75), (t + 1.02, 0, 0, 0, 0, 0)])
                inner += f'<g clip-path="url(#f{i})"><g transform="translate({n(qx)} {n(qy)})">{S.fade(w, [(0, 0), (t - .01, 0), (t, .9, "ease-in"), (t + 1.0, 0)])}</g></g>'
            hole = f'<ellipse cx="{n(qx)}" cy="{n(qy)}" rx="{n(15*u)}" ry="{n(8.7*u)}" fill="{C["right"]}" stroke="{hot}" stroke-width="{n(1.6*u)}"/>'
            inner += hole
        if i == 0:
            vx, vy = iso(A * .40, A * .56)
            pop = [(0, 0, 0, 0, 0, 0), (open_ - .1, 0, 0, 0, 0, 0, "ease-out"), (open_ + .2, 0, 0, 0, .92, 1.12), (open_ + .34, 0, 0, 0, 1.04, .95), (open_ + .46, 0, 0, 0, 1, 1), (hit - .02, 0, 0, 0, 1, 1, "ease-out"), (hit + .16, 0, -16 * u, 0, .96, 1.06, "ease-in"), (hit + .32, 0, 0, 0, 1.06, .93), (hit + .44, 0, 0, 0, 1, 1), (END - .1, 0, 0, 0, 1, 1, "ease-in"), (END + .12, 0, 0, 0, 0, 0)]
            inner += f'<g transform="translate({n(vx)} {n(vy)})">' + S.move(f'<ellipse rx="{n(66*u)}" ry="{n(34*u)}" fill="#000" opacity=".16"/>' + turned(C, -math.pi / 4 + .12, 1.32 * u, .6155), pop) + "</g>"
        S.add(f'<g transform="translate({ox} {n(yb)})">' + S.move(inner, fly(i)) + "</g>")
        # the line it travels on, from this floor up to the one above
        top = yb + qy - (58 * u if i == 4 else 0)
        above = Y[i - 1] + qy + th if i else start - 14 * u
        wire = L(f"M{n(ox+qx)} {n(top)}V{n(above)}", hot, 1.6 * u, f' stroke-dasharray="{n(2*u)} {n(5*u)}"')
        S.add(S.fade(wire, [(0, 0), (open_, 0), (open_ + .3, 1), (END - .2, 1), (END, 0)]))
        lo, hi = (Y[i - 1] + qy if i else -1e9), yb + qy
        S.add(S.show(S.travel(f'<g transform="translate({n(ox+qx)} 0)">{glow}{cube}</g>', [(t, 0, v) for t, v in path]), spans(path, lo, hi, alive[0])))

    # ---- labels ------------------------------------------------------------------------------------------------
    lx, big, small, how = G["label"]
    for i, (what, tech) in enumerate(FLOORS):
        cy = Y[i] + A / 2 + th * .4
        t = there[i]
        if how == "side":
            base = cy - 6
            txt = lambda col: S.text(HEAD, what, lx, base, big, col)
            S.add(S.text(MONO, " · ".join(tech), lx + 1, base + 26, small, soft))
            edge = lx + HEAD.width(what, big) + 16
            lead = L(f"M{n(edge)} {n(base-11)}H{n(ox-A*.866-22)}L{n(ox-A*.866-6)} {n(cy)}", line, 1.2)
            S.add(S.fade(lead, [(0, 0), (open_, 0), (open_ + .3, 1), (END - .1, 1), (END + .1, 0)]))
        else:
            base = cy - 40
            txt = lambda col: S.text(HEAD, what, lx, base, big, col)
            for j, w in enumerate(tech[:2]):
                S.add(S.text(MONO, w, lx + .5, base + 17 + j * 14, small, soft))
        S.add(txt(ink), S.show(txt(hot), [(t - .05, t + .75)]))

    # ---- what the request says -----------------------------------------------------------------------------------
    ms, dy = G["req"]
    say, rx, ry = "GET /aakash", W - 1, start - 24 * u
    for k in range(1, len(say) + 1):
        t0 = open_ + .35 + k * .055
        t1 = open_ + .35 + (k + 1) * .055 if k < len(say) else back + .95
        S.add(S.show(S.text(MONO, say[:k], rx, ry, ms, ink, "end"), [(t0, t1)]))
    S.add(S.show(S.text(MONO, "200 OK", rx, ry, ms, hot, "end"), [(back + .95, END + .3)]))
    return S.svg("Aakash Kumar. I built Asweare, a new way to do social media, from scratch. Full-stack engineer, open to tech jobs.",
                 "Asweare taken apart into five floors: V, the app, the API, the database and AWS. One request goes down through all of them and comes back with 200 OK.")


def spans(path, lo, hi, alive):
    """When the request is between two heights."""
    out, on, step = [], None, .02
    t = alive[0]
    while t <= alive[1]:
        for (ta, a), (tb, b) in zip(path, path[1:]):
            if ta <= t <= tb:
                y = a + (b - a) * ((t - ta) / (tb - ta) if tb > ta else 0)
                break
        inside = lo < y <= hi
        if inside and on is None:
            on = t
        if not inside and on is not None:
            out.append((on, t))
            on = None
        t += step
    return out + ([(on, alive[1])] if on is not None else [])


def main():
    for shape, G in (("", WIDE), ("-phone", PHONE)):
        for C in MOODS:
            svg = draw(C, G, bool(shape))
            (ROOT / f"assets/stack-{C['name']}{shape}.svg").write_text(svg)
            print(f"stack-{C['name']}{shape}.svg", len(svg) // 1024, "KB")


if __name__ == "__main__":
    main()
