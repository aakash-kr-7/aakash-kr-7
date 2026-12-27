"""V getting picked up and thrown around, drawn with nothing but on and off squares.

    python3 tools/dither.py
"""
import math
from pathlib import Path
from kit import MOODS
from stage import Stage, n
from v3d import PARTS, ears

ROOT = Path(__file__).parents[1]
BAYER = [[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
         [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]
BOX, K, MID = 72, .54, 27  # the box V is drawn in, how big V is, and how high V's middle is above the floor
FPS = 14
HAND = ["1", "11", "121", "1221", "12221", "122221", "1222221", "12222221", "122222221", "12222211111", "1221221", "121.1221", "11..1221", "1....1221", ".....1221", "......11"]


def triangles():
    out = []
    for kind, p, z0, z1 in PARTS:
        q, cut = ears(p)
        for a, b, c in cut:
            out += [(kind, (*q[a], z1), (*q[b], z1), (*q[c], z1)), (kind, (*q[c], z0), (*q[b], z0), (*q[a], z0))]
        for a, b in zip(q, q[1:] + q[:1]):
            out += [(kind, (*a, z0), (*b, z0), (*b, z1)), (kind, (*a, z0), (*b, z1), (*a, z1))]
    return out


TRI = triangles()


def shot(yaw, roll, tilt=.2):
    """V turned by yaw and roll around its middle: which square shows what, and how much light is on it."""
    cy_, sy_, cr, sr, ct, st = math.cos(yaw), math.sin(yaw), math.cos(roll), math.sin(roll), math.cos(tilt), math.sin(tilt)
    deep, seen, half = {}, {}, BOX / 2
    for kind, *pts in TRI:
        v = []
        for x, y, z in pts:
            y -= 50
            x, z = x * cy_ + z * sy_, -x * sy_ + z * cy_
            x, y = x * cr + y * sr, -x * sr + y * cr
            v.append((half + x * K, half - (y * ct - z * st) * K, z * ct + y * st))
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = v
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if area >= -1e-6:
            continue
        ux, uy, uz, wx, wy, wz = bx - ax, ay - by, bz - az, cx - ax, ay - cy, cz - az
        nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
        l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
        light = max(0, (nx * -.42 + ny * .62 + nz * .66) / l)
        for j in range(max(0, int(min(ay, by, cy))), min(BOX, int(max(ay, by, cy)) + 1)):
            for i in range(max(0, int(min(ax, bx, cx))), min(BOX, int(max(ax, bx, cx)) + 1)):
                px, py = i + .5, j + .5
                w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) / area
                w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) / area
                w2 = 1 - w0 - w1
                if min(w0, w1, w2) < -1e-6:
                    continue
                z = w0 * az + w1 * bz + w2 * cz
                if z > deep.get((i, j), -1e9):
                    deep[i, j], seen[i, j] = z, (kind, light)
    return seen


def rows(cells):
    """Squares next to each other become one line."""
    out = []
    for i, j in sorted(cells, key=lambda c: (c[1], c[0])):
        if out and out[-1][1] == j and out[-1][0] + out[-1][2] == i:
            out[-1][2] += 1
        else:
            out.append([i, j, 1])
    return "".join(f"M{i} {j}.5h{w}" for i, j, w in out)


def pixels(yaw, roll, dark):
    seen, ink, hot = shot(yaw, roll), set(), set()
    for (i, j), (kind, light) in seen.items():
        t = (BAYER[j % 8][i % 8] + .5) / 64
        if kind == "fold":
            if .55 + .6 * light > t:
                hot.add((i, j))
        elif kind == "eye":
            if dark:
                ink.add((i, j))
        elif (.04 + .62 * light if dark else 1.04 - .62 * light) > t:
            ink.add((i, j))
        if kind == "body" and any((i + a, j + b) not in seen for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            ink.add((i, j))
    return rows(ink), rows(hot)


def film(gw, gh):
    """[(x, height, yaw, roll, hand)] twelve times a second: picked up, thrown right, picked up again, thrown back."""
    floor, wall, out = MID, 27, []
    left, right = gw * (.2 if gw > 150 else .33), gw * (.72 if gw > 150 else .67)
    ease = lambda f: f * f * (3 - 2 * f)

    def go(x0, x1, way):
        for i in range(8):  # standing there, and the hand comes over
            f = ease(min(1, i / 6))
            out.append((x0, floor, -.35 * way, 0, (x0 + way * (34 - 22 * f), floor + 30 - 24 * f, False)))
        lift, pull = gh * .2, 17
        for i in range(1, 11):  # up and back
            f = ease(i / 10)
            x, y = x0 - way * pull * f, floor + lift * f
            out.append((x, y, -.35 * way, -way * .5 * math.sin(f * 2.4), (x + way * 12, y + 6, True)))
        x, y, vx, vy = x0 - way * pull, floor + lift, way * gw * 1.7, gh * 1.0
        r0, path, rest = out[-1][3], [], 0
        dt = 1 / FPS / 8
        for k in range(8 * 60):  # let go
            vy -= gh * 3.4 * dt
            x += vx * dt
            y += vy * dt
            if x > gw - wall or x < wall:
                x, vx = min(max(x, wall), gw - wall), -vx * .62
            if y < floor and vy < 0:
                y, vy, vx = floor, -vy * .66, vx * .74
                if vy < gh * .16:
                    vy = 0
            if y <= floor and vy == 0:
                y, vx = floor, vx * .985
            if k % 8 == 7:
                path.append((x, y))
            if y == floor and vy == 0 and abs(vx) < 3:
                break
        end = path[-1][0]
        m = len(path)
        for i, (x, y) in enumerate(path):
            f = (i + 1) / m
            e = 1 - (1 - f) ** 1.9
            x += (x1 - end) * ease(max(0, (f - .15) / .85))  # it always stops in the same place
            roll = r0 + (way * 4 * math.pi - r0) * min(1, e * 1.04)
            yaw = -.35 * way + (2 * math.pi + .7 * way) * e
            out.append((x, y, yaw, roll, (x0 + way * 12, floor + lift + 6 + i * 9, False) if i < 6 else None))
        for i in range(9):
            out.append((x1, floor, .35 * way, .09 * way * math.exp(-i * .45) * math.sin(i * 1.7), None))
        out.extend([(x1, floor, .35 * way, 0, None)] * 2)

    go(left, right, 1)
    go(right, left, -1)
    return out


def draw(C, phone):
    W, H = (400, 350) if phone else (1000, 420)
    k = 4 if phone else 4.5
    gw, gh = W / k, H / k - 7
    moves = film(gw, gh)
    dark = C["name"] == "dark"
    S = Stage(W, H, len(moves) / FPS, 2.0 / FPS)
    names, base = {}, gh + 1
    S.add(f'<g transform="scale({k})">')
    for i, (x, y, yaw, roll, hand) in enumerate(moves):
        pose = (round(yaw % (2 * math.pi), 2), round(roll % (2 * math.pi), 2))
        if pose not in names:
            ink, hot = pixels(yaw, roll, dark)
            names[pose] = f"p{len(names)}"
            S.defs.append(f'<g id="{names[pose]}"><path d="{ink}" stroke="{C["ink"]}"/>' + (f'<path d="{hot}" stroke="{C["hot"]}"/>' if hot else "") + "</g>")
        px, py = round(x - BOX / 2), round(base - y - BOX / 2)
        up = max(0, y - MID) / gh
        shade = set()
        for a in range(-40, 41):
            for b in range(-4, 6):
                d = (a / (33 - 14 * up)) ** 2 + (b / 5) ** 2
                if d < 1 and (.5 - .36 * up) * (1 - d) + .04 > (BAYER[(b + 8) % 8][(a + round(x)) % 8] + .5) / 64:
                    shade.add((a, b))
        g = f'<path transform="translate({round(x)} {round(base)})" d="{rows(shade)}" stroke="{C["ink"]}" opacity=".8"/><use href="#{names[pose]}" x="{px}" y="{py}"/>'
        if hand:
            hx, hy, grab = hand
            pick = lambda v: rows({(a, b) for b, r in enumerate(HAND) for a, q in enumerate(r) if q == v})
            g += f'<g transform="translate({round(hx)} {round(base - hy)})"><path d="{pick("2")}" stroke="{C["hot"] if grab else C["bg"]}"/><path d="{pick("1")}" stroke="{C["ink"]}"/></g>'
        S.add(S.show(g, [(i / FPS, (i + 1) / FPS)]))
    S.add("</g>")
    return S.svg("V, the little planner from my app, being picked up and thrown around.", "Click it, and GitHub opens the 3D model, which you can spin yourself.")


def main():
    for C in MOODS:
        for shape in ("", "-phone"):
            svg = draw(C, bool(shape))
            (ROOT / f"assets/v-{C['name']}{shape}.svg").write_text(svg)
            print(f"v-{C['name']}{shape}.svg", len(svg) // 1024, "KB")


if __name__ == "__main__":
    main()
