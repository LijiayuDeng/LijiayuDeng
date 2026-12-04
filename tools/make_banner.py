"""Banner of the profile README.

Run from the repository root:  python3 tools/make_banner.py [output directory]
    writes banner_light.svg and banner_dark.svg (default directory: assets); the two differ only in their colours.

Drawing: a letterhead in a serif face on a transparent ground (name, a rule, field, university) and, to its right, a
row of eight bursts with 0, 1, 2, 3, 5, 8, 13 and 21 dots around a ring. The marked part of the ring is
LIT_MAX * n / (n + HALF) of a full turn for n dots, so it grows with n, levels off and never closes; the ring with no
dots is dashed.
"""
import math
import sys

W, H = 1200, 226
LIT_MAX, HALF = 0.62, 2.2
HUB = 9.5
SERIF = "font-family=\"'Palatino Linotype',Palatino,'Book Antiqua',Georgia,'Times New Roman',serif\""
ALT = "Lijiayu Deng: machine learning for biology. The Australian National University."
COUNTS = [0, 1, 2, 3, 5, 8, 13, 21]
THEMES = {"light": dict(ink="#1f2328", soft="#59636e", accent="#9b2c2c"),      # ink and soft follow the page's text
          "dark": dict(ink="#f0f6fc", soft="#9198a1", accent="#e5a26a")}


def reach(n):
    return 20 + 7.2 * math.sqrt(n)


def burst(n, cx, cy, t):
    out, pts = [], []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        r = reach(n) * (1.0 if n < 13 or i % 2 == 0 else 0.72)      # two tiers, so that many dots do not crowd
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for x, y in pts:
        d = math.hypot(x - cx, y - cy)
        ex, ey = cx + (x - cx) * (HUB + 2.5) / d, cy + (y - cy) * (HUB + 2.5) / d      # stop short of the ring
        out.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{t["ink"]}" stroke-width="0.9" opacity="0.5"/>')
    for x, y in pts:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.1" fill="{t["ink"]}"/>')
    circ = 2 * math.pi * HUB
    if n == 0:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{HUB}" fill="none" stroke="{t["ink"]}" stroke-width="1.1" '
                   f'stroke-dasharray="{circ / 16:.2f} {circ / 16:.2f}" opacity="0.6"/>')
        return out
    s = LIT_MAX * n / (n + HALF)                      # marked share of the ring
    a = 2 * math.pi * s
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{HUB}" fill="none" stroke="{t["ink"]}" stroke-width="1" opacity="0.45"/>')
    out.append(f'<path d="M{cx} {cy - HUB} A{HUB} {HUB} 0 {int(s > 0.5)} 1 {cx + HUB * math.sin(a):.2f} {cy - HUB * math.cos(a):.2f}" '
               f'fill="none" stroke="{t["accent"]}" stroke-width="3.2"/>')
    return out


def row(x0, x1, cy, t):
    """The bursts side by side between x0 and x1, with equal gaps."""
    widths = [2 * reach(n) for n in COUNTS]
    gap = (x1 - x0 - sum(widths)) / (len(COUNTS) - 1)
    out, x = [], x0
    for n, w in zip(COUNTS, widths):
        out += burst(n, round(x + w / 2, 1), cy, t)
        x += w + gap
    return out


def letterhead(t, x=6, y=88):
    """The university line is set to the width of the rule (textLength), whatever serif the viewer has."""
    return [f'<text x="{x}" y="{y}" {SERIF} font-size="60" fill="{t["ink"]}">Lijiayu Deng</text>',
            f'<line x1="{x + 2}" y1="{y + 26}" x2="{x + 400}" y2="{y + 26}" stroke="{t["ink"]}" stroke-width="1" opacity="0.35"/>',
            f'<text x="{x + 2}" y="{y + 64}" {SERIF} font-size="27" font-style="italic" fill="{t["ink"]}">Machine learning for biology</text>',
            f'<text x="{x + 2}" y="{y + 100}" {SERIF} font-size="15" fill="{t["soft"]}" textLength="398" lengthAdjust="spacing">THE AUSTRALIAN NATIONAL UNIVERSITY</text>']


def banner(t):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{ALT}">',
                      *letterhead(t), *row(520, 1192, 118, t), '</svg>']) + "\n"


outdir = sys.argv[1] if len(sys.argv) > 1 else "assets"
for mode, theme in THEMES.items():
    open(f"{outdir}/banner_{mode}.svg", "w").write(banner(theme))
