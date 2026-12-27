"""What every picture here shares: the colours, the faces, and how to draw something seen from a corner."""
import math
from stage import Face, n

BIG, HEAD, BODY, BOLD, MONO = (Face(k) for k in "bhpqm")
LIGHT = dict(name="light", bg="#ffffff", ink="#1f2328", soft="#59636e", line="#c4ccd6", faint="#e4e8ee", top="#f6f8fa", left="#e6eaef", right="#d3d9e0", hot="#ff5416", hot2="#c93d0a", hot3="#a63208", v="#17191d", v2="#4b525c", eye="#ffffff", edge="none")
DARK = dict(name="dark", bg="#0d1117", ink="#f0f6fc", soft="#9198a1", line="#3d444d", faint="#21262d", top="#1b2129", left="#13181f", right="#0f1319", hot="#ff5416", hot2="#c93d0a", hot3="#8f2d09", v="#0b0e13", v2="#39424d", eye="#ffffff", edge="#aeb8c4")
MOODS = (LIGHT, DARK)
CX, SY = math.cos(math.radians(30)), .5


def P(d, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def L(d, stroke, w=1, extra=""):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{n(w)}"{extra}/>'


def iso(x, y, z=0):
    """Right is +x, towards you on the left is +y, up is +z."""
    return (x - y) * CX, (x + y) * SY - z


def poly(pts, close=True):
    return "M" + "L".join(f"{n(a)} {n(b)}" for a, b in pts) + ("z" if close else "")


def quad(x, y, w, d, z=0):
    return poly([iso(x, y, z), iso(x + w, y, z), iso(x + w, y + d, z), iso(x, y + d, z)])


def block(x, y, w, d, z, h, C, top=None, left=None, right=None, stroke=None, sw=1):
    """A box standing on z, h tall."""
    s = f' stroke="{stroke or C["line"]}" stroke-width="{n(sw)}" stroke-linejoin="round"'
    t = z + h
    a = P(poly([iso(x, y + d, t), iso(x + w, y + d, t), iso(x + w, y + d, z), iso(x, y + d, z)]), left or C["left"], s)
    b = P(poly([iso(x + w, y, t), iso(x + w, y + d, t), iso(x + w, y + d, z), iso(x + w, y, z)]), right or C["right"], s)
    return a + b + P(quad(x, y, w, d, t), top or C["top"], s)
