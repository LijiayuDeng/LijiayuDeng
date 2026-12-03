"""Banner of the profile README, light and dark: name, one line on the work, affiliation, and a quiet dot texture.

Run from the repository root:  python3 tools/make_banner.py [variant] [output directory]
    variant            "dots" (default: dot texture fading in from the right) or "ribbon" (two rows of red and blue cells)
    output directory   default: assets  (files banner_light.svg and banner_dark.svg)
"""
import random
import sys

THEMES = {"light": dict(bg="#f6f8fa", line="#d0d7de", ink="#1f2328", ink2="#59636e", accent="#0969da",
                        down="#0969da", up="#cf222e", empty="#e1e6eb", dot="#8c959f"),
          "dark": dict(bg="#0d1117", line="#30363d", ink="#f0f6fc", ink2="#9198a1", accent="#4493f8",
                       down="#4493f8", up="#f85149", empty="#1b222b", dot="#6e7681")}
FONT = 'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"'
ALT = "Lijiayu Deng: machine learning for biology. The Australian National University."
W = 1200


def text(t, y):
    return [f'<text x="60" y="{y}" {FONT} font-size="56" font-weight="700" fill="{t["ink"]}" letter-spacing="-0.6">Lijiayu Deng</text>',
            f'<text x="62" y="{y + 42}" {FONT} font-size="23" font-weight="500" fill="{t["accent"]}">Machine learning for biology</text>',
            f'<text x="62" y="{y + 76}" {FONT} font-size="17" fill="{t["ink2"]}">The Australian National University · Canberra</text>']


def frame(t, H, body):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{ALT}">',
                      f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>']
                     + body + ['</svg>'])


def dots(t):
    H, pitch, r, b = 210, 22, 2.6, []
    cols, rows = 26, 7
    x1, y0 = W - 60, (H - (rows - 1) * pitch) / 2
    for c in range(cols):
        fade = (c / (cols - 1)) ** 1.6                      # 0 at the left end of the texture, 1 at the right edge
        for r_ in range(rows):
            b.append(f'<circle cx="{x1 - (cols - 1 - c) * pitch:.0f}" cy="{y0 + r_ * pitch:.0f}" r="{r}" fill="{t["dot"]}" opacity="{0.75 * fade:.2f}"/>')
    return frame(t, H, b + text(t, 98))


def ribbon(t):
    H, s, g, b = 236, 14, 4, []
    rnd = random.Random(5)
    cols = (W - 120 + g) // (s + g)
    x0 = (W - (cols * (s + g) - g)) / 2
    base = [rnd.choice((-1, 1)) * rnd.uniform(0.45, 1.0) if rnd.random() < 0.5 else 0.0 for _ in range(cols)]
    for row in range(2):
        for c, v in enumerate(base):
            v = max(-1.0, min(1.0, v * rnd.uniform(0.8, 1.1)))
            col, op = (t["empty"], 1.0) if abs(v) < 0.16 else (t["down"] if v < 0 else t["up"], 0.30 + 0.70 * abs(v))
            b.append(f'<rect x="{x0 + c * (s + g):.0f}" y="{176 + row * (s + g)}" width="{s}" height="{s}" rx="4" fill="{col}" opacity="{op:.2f}"/>')
    return frame(t, H, b + text(t, 86))


VARIANTS = {"dots": dots, "ribbon": ribbon}
variant = sys.argv[1] if len(sys.argv) > 1 else "dots"
outdir = sys.argv[2] if len(sys.argv) > 2 else "assets"
for k, t in THEMES.items():
    open(f"{outdir}/banner_{k}.svg", "w").write(VARIANTS[variant](t) + "\n")
