"""Banner of the profile README, light and dark.

Run from the repository root:  python3 tools/make_banner.py [output directory]
    output directory   default: assets  (files banner_light.svg and banner_dark.svg)

Below the name, three small pictures stand for the three kinds of data worked on, in one visual language
(filled = measured, outlined = inferred):
    time-lapse microscopy   three embryos filmed frame by frame; the wedge is developmental time, and the rows
                            advance at different tempos
    single-cell screens     a response matrix (rows: perturbed genes, columns: read-out genes; blue down, red up);
                            the outlined row is a perturbation that was not measured
    spatial transcriptomics three sections of a tissue as spots coloured by domain; the outlined one lies between
                            two measured sections
"""
import math
import random
import sys

THEMES = {"light": dict(bg="#f6f8fa", line="#d0d7de", ink="#1f2328", ink2="#59636e", accent="#0969da",
                        down="#0969da", up="#cf222e", empty="#e1e6eb", spot="#b4bec9"),
          "dark": dict(bg="#0d1117", line="#30363d", ink="#f0f6fc", ink2="#9198a1", accent="#4493f8",
                       down="#4493f8", up="#f85149", empty="#1b222b", spot="#3d4651")}
FONT = 'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"'
ALT = "Lijiayu Deng: machine learning for biology"
W, X0, X1 = 1200, 62, 1138            # canvas width; left and right edge of the content
SLOT, TOP, PANEL_H = 332, 198, 106    # width of one picture, top of the pictures, their height


def timelapse(t, x0):
    """3 embryos x 9 frames; the wedge grows with developmental time, each row at its own tempo."""
    b, cols, s, g, r = [], 9, 31, 6, 9.5
    x0 += (SLOT - (cols * (s + g) - g)) / 2
    y0 = TOP + (PANEL_H - (3 * (s + g) - g)) / 2
    for row, tempo in enumerate((1.0, 0.8, 0.6)):
        for c in range(cols):
            x, y = x0 + c * (s + g), y0 + row * (s + g)
            cx, cy = x + s / 2, y + s / 2
            p = min(1.0, tempo * (c + 1) / cols)
            b.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="7" fill="{t["empty"]}"/>')
            if p > 0.999:
                b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{t["down"]}"/>')
                continue
            b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{t["down"]}" opacity="0.22"/>')
            a = 2 * math.pi * p
            b.append(f'<path d="M{cx:.1f} {cy:.1f} L{cx:.1f} {cy - r:.1f} A{r} {r} 0 {int(p > 0.5)} 1 '
                     f'{cx + r * math.sin(a):.1f} {cy - r * math.cos(a):.1f} Z" fill="{t["down"]}"/>')
    return b


def screen(t, x0, rnd):
    """Response matrix: 4 measured perturbations and, outlined, one that was not measured."""
    b, cols, s, g, gap = [], 15, 17, 4, 5
    x0 += (SLOT - (cols * (s + g) - g)) / 2
    base = [rnd.choice((-1, 1)) * rnd.uniform(0.45, 1.0) if rnd.random() < 0.5 else rnd.uniform(-0.1, 0.1)
            for _ in range(cols)]
    rows = [[max(-1.0, min(1.0, v * k + rnd.gauss(0, 0.10))) for v in base]
            for k in (rnd.uniform(0.8, 1.1) for _ in range(4))]
    rows.append([sum(r[c] for r in rows) / 4 * 0.9 for c in range(cols)])
    y = TOP
    for i, row in enumerate(rows):
        outlined = i == 4
        y += gap if outlined else 0
        for c, v in enumerate(row):
            x = x0 + c * (s + g)
            col, op = (t["empty"], 1.0) if abs(v) < 0.16 else (t["down"] if v < 0 else t["up"], 0.30 + 0.70 * abs(v))
            if outlined:
                b.append(f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{s - 2}" height="{s - 2}" rx="4" fill="none" '
                         f'stroke="{col}" stroke-width="2" opacity="{op:.2f}"/>')
            else:
                b.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="5" fill="{col}" opacity="{op:.2f}"/>')
        y += s + g
    return b


def sections(t, x0):
    """Three sections of one tissue as spots coloured by domain; the middle one is outlined (between two measured)."""
    b, n, pitch, r = [], 9, 12.6, 4.4
    size = (n - 1) * pitch
    gap = (SLOT - 3 * size - 2 * r) / 2
    for k in range(3):
        ox, oy = x0 + r + k * (size + gap), TOP + (PANEL_H - size) / 2
        outlined = k == 1
        for i in range(n):
            for j in range(n):
                u, v = (i - (n - 1) / 2) / (n / 2), (j - (n - 1) / 2) / (n / 2)       # about -0.9 .. 0.9
                ang = math.atan2(v, u)
                if u * u + v * v > (0.84 + 0.10 * math.sin(3 * ang + 0.5 + 0.35 * k)) ** 2:
                    continue                                                      # outside the tissue
                d = math.hypot(u - 0.16 + 0.05 * k, v + 0.10 - 0.04 * k)          # layers around an off-centre core
                col = t["up"] if d < 0.33 else t["down"] if d < 0.66 else t["spot"]
                x, y = ox + i * pitch, oy + j * pitch
                if outlined:
                    b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 1.0:.1f}" fill="none" stroke="{col}" stroke-width="2"/>')
                else:
                    b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>')
    return b


def banner(t):
    rnd = random.Random(5)
    gap = (X1 - X0 - 3 * SLOT) / 2
    xs = [X0 + k * (SLOT + gap) for k in range(3)]
    H = TOP + PANEL_H + 74
    b = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="{ALT}">',
         f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>',
         f'<text x="{X0 - 2}" y="92" {FONT} font-size="56" font-weight="700" fill="{t["ink"]}" letter-spacing="-0.6">Lijiayu Deng</text>',
         f'<text x="{X0}" y="134" {FONT} font-size="23" font-weight="500" fill="{t["accent"]}">Machine learning for biology</text>',
         f'<text x="{X0}" y="166" {FONT} font-size="17" fill="{t["ink2"]}">The Wen Group · John Curtin School of Medical Research · The Australian National University</text>']
    b += timelapse(t, xs[0]) + screen(t, xs[1], rnd) + sections(t, xs[2])
    for x, label in zip(xs, ("time-lapse microscopy", "single-cell screens", "spatial transcriptomics")):
        b.append(f'<text x="{x + SLOT / 2:.0f}" y="{TOP + PANEL_H + 34}" {FONT} font-size="16" fill="{t["ink2"]}" '
                 f'text-anchor="middle">{label}</text>')
    b.append('</svg>')
    return "\n".join(b)


outdir = sys.argv[1] if len(sys.argv) > 1 else "assets"
for k, t in THEMES.items():
    open(f"{outdir}/banner_{k}.svg", "w").write(banner(t) + "\n")
