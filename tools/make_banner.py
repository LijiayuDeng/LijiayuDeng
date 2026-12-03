"""Banner of the profile README.

Run from the repository root:  python3 tools/make_banner.py [output directory]
    writes banner_light.svg and banner_dark.svg (default directory: assets); the two differ only in the border.
    FRAME=<seconds> in the environment freezes the animation at that time (for checking a still).

Drawing: eight bursts with 0, 1, 2, 3, 5, 8, 13 and 21 dots around a ring. Short pulses run along the spokes from the
dots to the ring, and the lit part of the ring is LIT_MAX * n / (n + HALF) of a full turn for n dots, so it grows with
n, levels off and never closes; a ring with no dots stays dark and turns slowly.
"""
import math
import os
import random
import sys

W, H = 1200, 320
LIT_MAX, HALF = 0.62, 2.2
HUB = 12.5
FONT = 'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"'
ALT = "Lijiayu Deng: machine learning for biology. The Australian National University."
BURSTS = [(0, 536, 258), (1, 588, 92), (2, 656, 218), (3, 730, 88), (5, 814, 228), (8, 906, 94), (13, 992, 224),
          (21, 1094, 106)]                                   # (dots, centre x, centre y)
CYAN, VIOLET, PINK, ROSE = "#7dd3fc", "#818cf8", "#f472b6", "#fbcfe8"
FRAME = float(os.environ["FRAME"]) if "FRAME" in os.environ else None


def delay(d):
    """Inline animation delay; with FRAME set, the delay that shows the still at that time."""
    return f'animation-delay:{d - FRAME if FRAME is not None else d:.2f}s'


def reach(n):
    return 30 + 7.6 * math.sqrt(n)


def burst(k, n, cx, cy, rnd):
    defs, spokes, pulses, links, dots, glows = [], [], [], [], [], []
    R = reach(n)
    a0 = rnd.uniform(0, 2 * math.pi)
    pts = []
    for i in range(n):
        jit = 0.20 if 3 < n < 13 else 0.10            # few or many dots: keep them evenly spread
        a = a0 + 2 * math.pi * (i + rnd.uniform(-jit, jit)) / n
        if n >= 13:                                  # two tiers, so that many dots do not crowd one circle
            r = R * (rnd.uniform(0.98, 1.08) if i % 2 == 0 else rnd.uniform(0.70, 0.80))
        else:
            r = R * (rnd.uniform(0.90, 1.06) if n <= 3 else rnd.uniform(0.78, 1.06))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if n:
        defs.append(f'<radialGradient id="g{k}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{R * 1.08:.0f}">'
                    f'<stop offset="0.15" stop-color="{PINK}"/><stop offset="0.55" stop-color="{VIOLET}"/>'
                    f'<stop offset="1" stop-color="{CYAN}"/></radialGradient>')
    for i, (x, y) in enumerate(pts):
        d = math.hypot(x - cx, y - cy)
        ex, ey = cx + (x - cx) * (HUB + 3) / d, cy + (y - cy) * (HUB + 3) / d          # stop short of the ring
        spokes.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="url(#g{k})" stroke-width="1.2" opacity="0.58"/>')
        dl = delay(-rnd.uniform(0, 3.4))
        pulses.append(f'<line class="p t" x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" style="{dl}"/>')
        pulses.append(f'<line class="p" x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" style="{dl}"/>')
        if n >= 3:                                   # neighbouring dots of a burst are linked
            x2, y2 = pts[(i + 1) % n]
            links.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{VIOLET}" stroke-width="0.9" opacity="0.26"/>')
        rr = rnd.uniform(3.4, 4.4)
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="{CYAN}"/>')
        glows.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr + 2.5:.1f}" fill="{CYAN}" opacity="0.55"/>')
    s = LIT_MAX * n / (n + HALF)                      # lit share of the ring
    circ = 2 * math.pi * HUB
    if n == 0:                                       # no dots: a dark, slowly turning dashed ring
        dots.append(f'<circle class="q" cx="{cx}" cy="{cy}" r="{HUB}" fill="none" stroke="{PINK}" stroke-width="1.6" '
                    f'stroke-dasharray="{circ / 12:.2f} {circ / 12:.2f}" opacity="0.6" style="{delay(0)}"/>')
        return defs, spokes, pulses, links, dots, glows
    a = 2 * math.pi * s
    arc = (f'M{cx} {cy - HUB} A{HUB} {HUB} 0 {int(s > 0.5)} 1 {cx + HUB * math.sin(a):.2f} {cy - HUB * math.cos(a):.2f}')
    dots.append(f'<circle cx="{cx}" cy="{cy}" r="{HUB}" fill="#0f1535" stroke="{PINK}" stroke-width="1.5" stroke-opacity="0.34"/>')
    glows.append(f'<path d="{arc}" fill="none" stroke="{PINK}" stroke-width="7" stroke-linecap="round" opacity="0.95"/>')
    dots.append(f'<path class="a" d="{arc}" fill="none" stroke="{ROSE}" stroke-width="3.4" stroke-linecap="round" '
                f'stroke-dasharray="{circ * s:.2f} 200" style="--l:{circ * s:.2f};{delay(0.25 + 0.16 * k)}"/>')
    dots.append(f'<circle class="c" cx="{cx}" cy="{cy}" r="3.2" fill="{PINK}" opacity="{0.55 + 0.75 * s:.2f}" style="{delay(-rnd.uniform(0, 4))}"/>')
    return defs, spokes, pulses, links, dots, glows


def text():
    """Three lines set to one width (textLength), so the block keeps its shape whatever font the viewer has."""
    return [f'<text x="59" y="142" {FONT} font-size="66" font-weight="700" fill="#f8fafc" textLength="388" lengthAdjust="spacing">Lijiayu Deng</text>',
            f'<text x="61" y="192" {FONT} font-size="29.5" font-weight="500" fill="url(#tag)" textLength="385" lengthAdjust="spacing">Machine learning for biology</text>',
            f'<text x="62" y="229" {FONT} font-size="14" font-weight="600" fill="#93a1b8" textLength="384" lengthAdjust="spacing">THE AUSTRALIAN NATIONAL UNIVERSITY</text>']


def banner(border):
    rnd = random.Random(21)
    parts = [burst(k, n, cx, cy, rnd) for k, (n, cx, cy) in enumerate(BURSTS)]
    defs, spokes, pulses, links, dots, glows = (sum((p[i] for p in parts), []) for i in range(6))
    threads = []                                      # faint threads between neighbouring bursts
    for (_, x1, y1), (_, x2, y2) in zip(BURSTS, BURSTS[1:]):
        mx, my = (x1 + x2) / 2 + rnd.uniform(-8, 8), (y1 + y2) / 2 + rnd.uniform(-14, 14)
        threads.append(f'<path d="M{x1} {y1} Q{mx:.0f} {my:.0f} {x2} {y2}" fill="none" stroke="{VIOLET}" stroke-width="0.9" stroke-dasharray="1.5 6" stroke-linecap="round" opacity="0.42"/>')
    specks = [f'<circle cx="{rnd.uniform(470, W - 16):.0f}" cy="{rnd.uniform(12, H - 12):.0f}" r="{rnd.uniform(0.6, 1.3):.1f}" fill="#c7d2fe" opacity="{rnd.uniform(0.10, 0.32):.2f}"/>'
              for _ in range(80)]
    paused = '*{animation-play-state:paused!important}' if FRAME is not None else ''
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{ALT}">',
        '<style>',
        '.p{stroke:#f0f9ff;stroke-width:2;stroke-linecap:round;stroke-dasharray:0 9 4 67;animation:flow 3.4s linear infinite}',
        '.t{stroke:#bae6fd;stroke-width:1.6;stroke-dasharray:11 69;opacity:.45}',
        '.a{animation:fill 1.8s cubic-bezier(.2,.7,.2,1) both}',
        '.c{transform-box:fill-box;transform-origin:center;animation:breathe 4s ease-in-out infinite}',
        '.q{animation:turn 16s linear infinite}',
        '@keyframes flow{from{stroke-dashoffset:80}to{stroke-dashoffset:0}}',
        '@keyframes fill{from{stroke-dashoffset:var(--l)}to{stroke-dashoffset:0}}',
        '@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.35)}}',
        f'@keyframes turn{{to{{stroke-dashoffset:-{2 * math.pi * HUB:.2f}}}}}',
        '@media (prefers-reduced-motion:reduce){.p{animation:none;opacity:0}.a,.c,.q{animation:none}}',
        paused,
        '</style>',
        '<defs>',
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="0.55" stop-color="#111a3d"/><stop offset="1" stop-color="#0a2a3d"/></linearGradient>',
        f'<radialGradient id="lift" gradientUnits="userSpaceOnUse" cx="{W - 200}" cy="40" r="560"><stop offset="0" stop-color="#3b4fd8" stop-opacity="0.30"/><stop offset="1" stop-color="#3b4fd8" stop-opacity="0"/></radialGradient>',
        '<linearGradient id="tag" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>',
        '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4"/></filter>',
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
        *defs, '</defs>',
        '<g clip-path="url(#card)">',
        f'<rect width="{W}" height="{H}" fill="url(#bg)"/>', f'<rect width="{W}" height="{H}" fill="url(#lift)"/>',
        *specks, *threads, *links, *spokes,
        '<g filter="url(#glow)">', *glows, '</g>',
        *pulses, *dots, *text(),
        '</g>',
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{border}"/>',
        '</svg>']) + "\n"


outdir = sys.argv[1] if len(sys.argv) > 1 else "assets"
open(f"{outdir}/banner_light.svg", "w").write(banner("#0b1020"))
open(f"{outdir}/banner_dark.svg", "w").write(banner("#30363d"))
