"""Draws moving pictures GitHub can show: plain SVG, CSS keyframes inside, every word as outlines."""
import json, math, re
from pathlib import Path

LETTERS = json.loads((Path(__file__).parent / "letters.json").read_text())


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Face:
    """One font at one weight. The outlines are in letters.json, so this needs nothing installed."""

    def __init__(self, key):
        self.key, self.em, self.g = key, LETTERS[key]["em"], LETTERS[key]["glyphs"]

    def width(self, s, size, track=0):
        return sum(self.g[c][0] for c in s) * size / self.em + track * size * len(s)

    def wrap(self, s, size, room):
        out = [""]
        for w in s.split(" "):
            t = f"{out[-1]} {w}".strip()
            if self.width(t, size) > room and out[-1]:
                out.append(w)
            else:
                out[-1] = t
        return out


class Stage:
    def __init__(self, w, h, loop, still):
        self.w, self.h, self.loop, self.still = w, h, loop, still
        self.defs, self.body, self.css, self.glyphs, self.k = [], [], [], {}, 0

    def add(self, *s):
        self.body.extend(s)

    # words -------------------------------------------------------------
    def text(self, face, s, x, y, size, fill, anchor="start", track=0):
        w = face.width(s, size, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k, at, out = size / face.em, 0, []
        for c in s:
            wide, d = face.g[c]
            ident = f"{face.key}{ord(c):x}"
            self.glyphs[ident] = d
            if d:
                out.append(f'<use href="#{ident}" x="{at:.0f}"/>')
            at += wide + track * face.em
        return f'<g fill="{fill}" transform="translate({n(x)} {n(y)}) scale({k:.5f})">{"".join(out)}</g>'

    def para(self, face, s, x, y, size, fill, room, lead=1.08, anchor="start", track=0):
        lines = s if isinstance(s, list) else face.wrap(s, size, room)
        while not isinstance(s, list) and len(lines) > 1:  # even lines, no word left alone
            tighter = face.wrap(s, size, room := room - 4)
            if len(tighter) > len(lines):
                break
            lines = tighter
        return "".join(self.text(face, l, x, y + i * size * lead, size, fill, anchor, track) for i, l in enumerate(lines)), y + len(lines) * size * lead

    # motion ------------------------------------------------------------
    def _frames(self, prop, keys, delay=0, ease="linear"):
        """keys: [(t, value, ease-to-next?)] in seconds inside one loop."""
        self.k += 1
        i = self.k
        keys = sorted(keys, key=lambda k: k[0])
        if keys[0][0] > 0:
            keys = [(0, *keys[0][1:])] + keys
        if keys[-1][0] < self.loop:
            keys = keys + [(self.loop, keys[-1][1])]
        rows, last = [], None
        for k in keys:
            pc = f"{max(0, min(100, k[0] / self.loop * 100)):.3f}".rstrip("0").rstrip(".")
            e = f";animation-timing-function:{k[2]}" if len(k) > 2 and k[2] else ""
            row = f"{pc}%{{{prop}:{k[1]}{e}}}"
            if last and last[0] == pc:
                rows[-1] = row
            else:
                rows.append(row)
            last = (pc,)
        d = f" {n(delay)}s" if delay else ""
        self.css.append(f"@keyframes k{i}{{{''.join(rows)}}}#a{i}{{animation:k{i} {n(self.loop)}s {ease}{d} infinite}}")
        rest = self._at(keys, self.still)
        return i, rest

    @staticmethod
    def _at(keys, t):
        v = keys[0][1]
        for k in keys:
            if k[0] <= t:
                v = k[1]
        return v

    def move(self, body, keys, at=(0, 0), delay=0):
        """keys: [(t, dx, dy, deg, sx, sy, ease?)]; turns and scales happen around `at`."""
        rows = []
        for k in keys:
            t, dx, dy, r, sx, sy = k[:6]
            rows.append((t, f"translate({n(dx)}px,{n(dy)}px) rotate({n(r)}deg) scale({sx:.3g},{sy:.3g})", k[6] if len(k) > 6 else None))
        i, rest = self._frames("transform", rows, delay)
        rest = re.sub(r"px|deg", "", rest).replace(",", " ")
        ox, oy = at
        inner = f'<g transform="translate({n(-ox)} {n(-oy)})">{body}</g>' if ox or oy else body
        g = f'<g id="a{i}" transform="{rest}">{inner}</g>'
        return f'<g transform="translate({n(ox)} {n(oy)})">{g}</g>' if ox or oy else g

    def fade(self, body, keys):
        i, rest = self._frames("opacity", [(k[0], n(k[1]), k[2] if len(k) > 2 else None) for k in keys])
        return f'<g id="a{i}" opacity="{rest}">{body}</g>'

    def show(self, body, spans):
        """On only inside [(from, to)], with hard cuts."""
        keys = [(0, 1 if any(a <= 0 < b for a, b in spans) else 0, "step-end")]
        for a, b in spans:
            if a > 0:
                keys.append((a, 1, "step-end"))
            if b < self.loop:
                keys.append((b, 0, "step-end"))
        return self.fade(body, keys)

    def travel(self, body, pts, delay=0):
        """Follow [(t, x, y)] exactly."""
        i, rest = self._frames("transform", [(t, f"translate({n(x)}px,{n(y)}px)") for t, x, y in pts], delay)
        rest = rest.replace("px", "").replace(",", " ")
        return f'<g id="a{i}" transform="{rest}">{body}</g>'

    def loopy(self, body, secs, a, b, at=(0, 0), delay=0):
        """A small idle movement of its own, there and back."""
        self.k += 1
        i = self.k
        f = lambda v: f"translate({n(v[0])}px,{n(v[1])}px) rotate({n(v[2])}deg) scale({v[3]:.3g},{v[4]:.3g})"
        d = f" -{n(delay)}s" if delay else ""
        self.css.append(f"@keyframes k{i}{{0%{{transform:{f(a)}}}50%{{transform:{f(b)}}}100%{{transform:{f(a)}}}}}#a{i}{{animation:k{i} {n(secs)}s ease-in-out{d} infinite}}")
        rest = re.sub(r"px|deg", "", f(a)).replace(",", " ")
        ox, oy = at
        return f'<g transform="translate({n(ox)} {n(oy)})"><g id="a{i}" transform="{rest}"><g transform="translate({n(-ox)} {n(-oy)})">{body}</g></g></g>'

    def spin(self, body, at, turns, phase=0):
        i, _ = self._frames("transform", [(0, f"rotate({n(phase)}deg)"), (self.loop, f"rotate({n(phase + 360 * turns)}deg)")])
        return f'<g transform="translate({n(at[0])} {n(at[1])})"><g id="a{i}" transform="rotate({n(phase)})"><g transform="translate({n(-at[0])} {n(-at[1])})">{body}</g></g></g>'

    def svg(self, title, desc, sized=False):
        g = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.glyphs.items() if d)
        css = "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        size = f' width="{n(self.w)}" height="{n(self.h)}"' if sized else ""
        esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(self.w)} {n(self.h)}"{size} role="img" aria-labelledby="t d">'
                f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc><style>{css}</style><defs>{g}{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')


class Marble:
    """Works out where the ball is, with real falls and real rolls, and writes down when it hit things."""

    def __init__(self, x, y, r, g=1500):
        self.t, self.x, self.y, self.r, self.g, self.v = 0.0, x, y, r, g, 0.0
        self.pts, self.hits = [(0.0, x, y)], []

    def _go(self, t, x, y):
        self.t, self.x, self.y = t, x, y
        self.pts.append((t, x, y))

    def wait(self, d):
        self._go(self.t + d, self.x, self.y)
        return self.t

    def fall(self, x1, y1, up=0, hit=1.0):
        """Up by `up`, then down to (x1, y1)."""
        x0, y0, t0, g = self.x, self.y, self.t, self.g
        vy = -math.sqrt(2 * g * up)
        T = (-vy + math.sqrt(vy * vy + 2 * g * (y1 - y0))) / g
        k = max(3, int(T * 40))
        for i in range(1, k + 1):
            s = T * i / k
            self._go(t0 + s, x0 + (x1 - x0) * s / T, y0 + vy * s + g * s * s / 2)
        self.v = abs(x1 - x0) / T
        if hit:
            self.hits.append((self.t, hit))
        return self.t

    def roll(self, x1, ramp, v0=None, pull=1.0, stop=False):
        """Along a ramp ((xa, ya), (xb, yb)) to x1. The ball sits on top of it."""
        (xa, ya), (xb, yb) = ramp
        m = (yb - ya) / (xb - xa)
        ang = math.atan(abs(m))
        on = lambda x: ya + m * (x - xa) - self.r / math.cos(ang)
        d, sgn = abs(x1 - self.x) / math.cos(ang), 1 if x1 > self.x else -1
        v = max(v0 if v0 is not None else self.v, 60)
        a = self.g * math.sin(ang) * 0.9 * pull
        if stop:
            a = -v * v / (2 * d)
            T = 2 * d / v
        else:
            T = (-v + math.sqrt(v * v + 2 * a * d)) / a if a > 1e-6 else d / v
        t0, x0, k = self.t, self.x, max(3, int(T * 12))
        for i in range(1, k + 1):
            s = T * i / k
            x = x0 + sgn * (v * s + a * s * s / 2) * math.cos(ang)
            self._go(t0 + s, x, on(x))
        self.v = 0 if stop else v + a * T
        return self.t

    def turn(self, cx, cy, R, a0, a1, speed):
        t0, T = self.t, abs(a1 - a0) / speed
        k = max(6, int(T * 14))
        for i in range(1, k + 1):
            a = math.radians(a0 + (a1 - a0) * i / k)
            self._go(t0 + T * i / k, cx + R * math.cos(a), cy + R * math.sin(a))
        self.v = 60
        return self.t

    def line(self, pts, T, power=1.0):
        """Along straight bits in T seconds."""
        full = [(self.x, self.y)] + pts
        L = [math.dist(a, b) for a, b in zip(full, full[1:])]
        total, t0 = sum(L), self.t
        k = max(4, int(T * 20))
        for i in range(1, k + 1):
            d = total * (i / k) ** power
            j = 0
            while j < len(L) - 1 and d > L[j]:
                d -= L[j]
                j += 1
            (ax, ay), (bx, by) = full[j], full[j + 1]
            f = min(1, d / L[j]) if L[j] else 1
            self._go(t0 + T * i / k, ax + (bx - ax) * f, ay + (by - ay) * f)
        return self.t

    def thin(self, tol=0.4):
        """Drop every point a straight line already explains."""
        p, keep = self.pts, {0, len(self.pts) - 1}
        todo = [(0, len(p) - 1)]
        while todo:
            a, b = todo.pop()
            (ta, xa, ya), (tb, xb, yb) = p[a], p[b]
            worst, at = 0, None
            for i in range(a + 1, b):
                f = (p[i][0] - ta) / (tb - ta) if tb > ta else 0
                e = math.hypot(p[i][1] - xa - (xb - xa) * f, p[i][2] - ya - (yb - ya) * f)
                if e > worst:
                    worst, at = e, i
            if worst > tol:
                keep.add(at)
                todo += [(a, at), (at, b)]
        return [p[i] for i in sorted(keep)]

    def squash(self):
        out = [(0, 0, 0, 0, 1, 1)]
        for t, f in self.hits:
            out += [(t - .02, 0, 0, 0, 1, 1), (t + .02, 0, 0, 0, 1 + .28 * f, 1 - .28 * f), (t + .11, 0, 0, 0, 1 - .1 * f, 1 + .1 * f), (t + .2, 0, 0, 0, 1, 1)]
        return out
