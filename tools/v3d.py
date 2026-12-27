"""V, the little planner from my app, as a real 3D shape: v.stl, and a way to draw it from any side."""
import math, re, struct
from pathlib import Path
from stage import n

ROOT = Path(__file__).parents[1]
V_BODY = "M-33-98 10-102 23-86 43-100 41-45 52-27 50-17 42-14 36-20 33-12 25-10 25 0 9 0 9-10-10-10-10 0-26 0-26-10-35-13-38-20-45-15-52-19-52-29-40-46Z"
V_FOLD = "M12-98.5 23-86.5 40.5-98 26-66Z"


def outline(d):
    x = y = 0
    out, cmd, nums = [], None, []
    for tok in re.findall(r"[MHVLZ]|-?\d+\.?\d*", d.replace(" ", ",")):
        if tok.isalpha():
            cmd, nums = tok, []
            continue
        nums.append(float(tok))
        if cmd in "ML" and len(nums) == 2:
            x, y = nums
        elif cmd == "H" or cmd == "V":
            x, y = (nums[0], y) if cmd == "H" else (x, nums[0])
        else:
            continue
        out.append((x, -y))
        nums = []
    return out


def pill(cx, cy, w, h, k=5):
    r = w / 2
    a = [(cx + r * math.cos(math.pi * i / k), cy + h / 2 - r + r * math.sin(math.pi * i / k)) for i in range(k + 1)]
    a += [(2 * cx - x, 2 * cy - y) for x, y in a]
    return [p for i, p in enumerate(a) if math.dist(p, a[i - 1]) > 1e-6]


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def ears(p):
    """Cut a flat shape into triangles."""
    p = p if area(p) > 0 else p[::-1]
    left, out = list(range(len(p))), []
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(left) > 3:
        for i in range(len(left)):
            a, b, c = left[i - 1], left[i], left[(i + 1) % len(left)]
            if side(p[a], p[b], p[c]) <= 1e-9:
                continue
            if any(side(p[a], p[b], p[q]) >= 0 and side(p[b], p[c], p[q]) >= 0 and side(p[c], p[a], p[q]) >= 0 for q in left if q not in (a, b, c)):
                continue
            out.append((a, b, c))
            left.pop(i)
            break
        else:
            raise ValueError("no ear left to cut")
    return p, out + [tuple(left)]


BODY_P, FOLD_P = outline(V_BODY), outline(V_FOLD)
DEEP = 19
PARTS = [("body", BODY_P, -DEEP, DEEP), ("fold", FOLD_P, DEEP, DEEP + 3), ("fold", FOLD_P, -DEEP - 3, -DEEP)]
PARTS += [("eye", pill(x, 56, 10, 24), DEEP, DEEP + 3) for x in (-13, 8)]
PARTS += [("fold", pill(x, 91, 4.6, 4.6), DEEP, DEEP + 2) for x in (-25, -18, -11)]
FEET = [("base", [(62 * math.cos(2 * math.pi * i / 48), 62 * math.sin(2 * math.pi * i / 48)) for i in range(48)], -9, 0)]


def model():
    tri = []
    for _, p, z0, z1 in PARTS:
        q, cut = ears(p)
        for a, b, c in cut:
            tri.append([(*q[a], z1), (*q[b], z1), (*q[c], z1)])
            tri.append([(*q[c], z0), (*q[b], z0), (*q[a], z0)])
        for a, b in zip(q, q[1:] + q[:1]):
            tri += [[(*a, z0), (*b, z0), (*b, z1)], [(*a, z0), (*b, z1), (*a, z1)]]
    tri = [[(x, -z, y) for x, y, z in t] for t in tri]  # stands up on the floor, looking at you
    for _, p, z0, z1 in FEET:
        for a, b in zip(p, p[1:] + p[:1]):
            tri += [[(*a, z0), (*b, z0), (*b, z1)], [(*a, z0), (*b, z1), (*a, z1)], [(0, 0, z1), (*a, z1), (*b, z1)], [(0, 0, z0), (*b, z0), (*a, z0)]]
    out = b"V, from Asweare".ljust(80, b" ") + struct.pack("<I", len(tri))
    for a, b, c in tri:
        u, w = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        m = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
        l = math.sqrt(sum(v * v for v in m)) or 1
        out += struct.pack("<12fH", *[v / l for v in m], *a, *b, *c, 0)
    return out


def turned(C, th, k, tilt):
    """V after turning by th, seen from tilt above."""
    co, si, ct, st = math.cos(th), math.sin(th), math.cos(tilt), math.sin(tilt)

    def see(x, y, z):
        X, Z = x * co + z * si, -x * si + z * co
        return X * k, -(y * ct - Z * st) * k, Z * ct + y * st
    path = lambda pts: "M" + "L".join(f"{n(a)} {n(b)}" for a, b in pts) + "z"
    front, dark = {"body": C["v"], "fold": C["hot"], "eye": C["eye"]}, {"body": C["v2"], "fold": C["hot2"], "eye": C["line"]}

    def part(kind, p, z0, z1):
        p = p if area(p) > 0 else p[::-1]
        walls = []
        for a, b in zip(p, p[1:] + p[:1]):
            nx, ny = b[1] - a[1], a[0] - b[0]
            if (-nx * si) * ct + ny * st > 0:
                q = [see(*a, z0), see(*b, z0), see(*b, z1), see(*a, z1)]
                walls.append((sum(v[2] for v in q), path([v[:2] for v in q])))
        near = z1 if co * ct > 0 else z0
        line = f' stroke="{C["edge"]}" stroke-width="{n(1.5)}" stroke-linejoin="round"' if kind == "body" and C["edge"] != "none" else ""
        side = "".join(d for _, d in sorted(walls))
        return (f'<path d="{side}" fill="{dark[kind]}"{line}/>' if side else "") + f'<path d="{path([see(*v, near)[:2] for v in p])}" fill="{front[kind]}"{line}/>'
    face = co > 0
    seen = [q for q in PARTS if q[0] != "body" and (q[2] > 0) == face]
    return part(*PARTS[0]) + ("".join(part(*q) for q in seen) if abs(co) > .06 else "")


if __name__ == "__main__":
    (ROOT / "v.stl").write_bytes(model())
    print("v.stl", (ROOT / "v.stl").stat().st_size // 1024, "KB")
