"""Three keycaps: LinkedIn, Gmail and my portfolio.

    python3 tools/keys.py
"""
from pathlib import Path
from kit import BODY, HEAD, L, MONO, MOODS, P, iso, poly, quad
from stage import Stage, n

ROOT = Path(__file__).parents[1]
LOOP = 6.0
KEYS = [("linkedin", "LinkedIn", "say hi", "hi"), ("gmail", "Gmail", "write to me", "@"), ("portfolio", "Portfolio", "walk around", "~/")]


def draw(C, name, line, cap, i, phone):
    W, H = (360, 96) if phone else (272, 104)
    S = Stage(W, H, LOOP, .2)
    t = .8 + i * .5
    a, b, h = 56, 42, 19  # the bottom, the top and the height of a key
    d = (a - b) / 2
    cx, cy = 56, 14 + h
    B = [iso(0, a), iso(a, a), iso(a, 0), iso(0, 0)]
    T = [iso(d, a - d, h), iso(a - d, a - d, h), iso(a - d, d, h), iso(d, d, h)]
    s = f' stroke="{C["soft"]}" stroke-width="1.5" stroke-linejoin="round"'
    dark = C["name"] == "dark"
    key = P(poly([T[0], T[1], B[1], B[0]]), C["left"] if not dark else "#21262d", s) + P(poly([T[1], T[2], B[2], B[1]]), C["right"] if not dark else "#161b22", s) + P(poly(T), "#ffffff" if not dark else "#30363d", s)
    fs = 17.5
    w = MONO.width(cap, fs)
    # the letters lie flat on top of the key
    mx, my = iso(a / 2, a / 2, h)
    flat = f'<g transform="translate({n(mx)} {n(my)}) matrix(.866 .5 -.866 .5 0 0)">{S.text(MONO, cap, 0, fs*.3, fs, C["ink"], "middle")}</g>'
    lit = f'<g transform="translate({n(mx)} {n(my)}) matrix(.866 .5 -.866 .5 0 0)">{S.text(MONO, cap, 0, fs*.3, fs, C["hot"], "middle")}</g>'
    down = [(0, 0, 0, 0, 1, 1), (t - .1, 0, 0, 0, 1, 1, "ease-in"), (t, 0, 9, 0, 1, 1), (t + .1, 0, 9, 0, 1, 1, "ease-out"), (t + .28, 0, 0, 0, 1, 1)]
    base = quad(-5, -5, a + 10, a + 10)
    S.add(f'<g transform="translate({cx} {cy})">', L(base, C["line"], 1.5), S.show(L(base, C["hot"], 2) + P(base, C["hot"], ' opacity=".18"'), [(t - .02, t + .5)]))
    S.defs.append(f'<clipPath id="k"><path d="M-80-80H80V0L0 {n(iso(a + 5, a + 5)[1])}-80 0z"/></clipPath>')
    S.add('<g clip-path="url(#k)">', S.move(key + flat + S.show(lit, [(t - .02, t + .5)]), down), "</g></g>")
    x = 128 if phone else 122
    S.add(S.text(HEAD, name, x, 53, 32 if phone else 30, C["ink"]), S.text(BODY, line, x + 1, 77, 18 if phone else 17, C["soft"]))
    if phone:
        S.add(L("M338 42l10 10-10 10", C["soft"], 2.5, ' stroke-linecap="round" stroke-linejoin="round"'))
    return S.svg(f"{name}, {line}", f"A key that opens {'my ' if name == 'Portfolio' else ''}{name}.", sized=True)


def main():
    for i, (file, name, line, cap) in enumerate(KEYS):
        for shape in ("", "-phone"):
            for C in MOODS:
                svg = draw(C, name, line, cap, i, bool(shape))
                (ROOT / f"assets/key-{file}-{C['name']}{shape}.svg").write_text(svg)
    print("keys done")


if __name__ == "__main__":
    main()
