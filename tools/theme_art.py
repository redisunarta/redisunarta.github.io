#!/usr/bin/env python3
"""
Timur-theme artwork for the Work and About pages, written straight into _pages/.

    python3 tools/theme_art.py && python3 build.py

- Work:  the horizon timeline (projects 2021-2026, sun rising at the right)
- About: (not used now: the About page shows the portrait photo instead of a ring)

Edit PROJECTS below when a project is added; dots link to the case pages.
"""
import math, os, re

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOP = -math.pi / 2


def ray(cx, cy, a, r0, r1, h0, h1, cls):
    pts = [(r0, a - h0), (r1, a - h1), (r1, a + h1), (r0, a + h0)]
    return '<polygon class="%s" points="%s"/>' % (
        cls, " ".join(f"{cx + r*math.cos(t):.1f},{cy + r*math.sin(t):.1f}" for r, t in pts))


# ------------------------------------------------------------------ Work ---
# (year position, page, number, name, label height: 0 low, 1 mid, 2 high)
PROJECTS = [
    (2022.0, "work-poml.html",          "01", "ML coupon engine",      0),
    (2022.7, "work-free-shipping.html", "02", "Free-shipping subsidy", 0),
    (2024.6, "work-loyalty-point.html", "04", "Loyalty points",        0),
    (2025.0, "work-lending.html",       "06", "Lending profitability", 1),
    (2025.3, "work-loyalty.html",       "03", "Sunday discount",       2),
    (2026.1, "work-qrich.html",         "05", "QRICH cashback",        0),
    (2026.8, "work-td-pricing.html",    "07", "Deposit pricing",       1),
]
W, HY, SX = 720, 122, 622            # width, horizon y, sun centre x
X = lambda y: 18 + (y - 2021) * 78


def horizon():
    sun = "".join(ray(SX, HY, TOP + math.pi * (i/32 - .5), 18, 98 if i % 2 == 0 else 80,
                      .014, .042, "hz-ray-g" if i == 16 else "hz-ray") for i in range(2, 31))
    sun += "".join(ray(SX, HY, TOP + math.pi * (i/64 - .5), 12, 52, .006, .022, "hz-ray hz-ray--in")
                   for i in range(4, 61) if i != 32)
    out = [f'<svg class="horizon" viewBox="0 0 {W} 172" role="img" '
           f'aria-label="Seven projects on a timeline from 2021 to 2026, with the sun rising after the latest">'
           f'<title>Projects, 2021 to 2026</title><g>{sun}</g>',
           f'<rect class="hz-ground" x="0" y="{HY}" width="{W}" height="50"/>',
           f'<line class="hz-line" x1="0" y1="{HY}" x2="{W}" y2="{HY}"/>']
    for y in range(2021, 2027):
        out.append(f'<line class="hz-tick" x1="{X(y):.0f}" y1="{HY}" x2="{X(y):.0f}" y2="{HY+6}"/>'
                   f'<text class="hz-year" x="{X(y):.0f}" y="{HY+22}" text-anchor="middle">{y}</text>')
    for a, b, name in [(2021.4, 2023.9, "Tokopedia"), (2023.95, 2026.95, "Allo Bank")]:
        out.append(f'<line class="hz-span" x1="{X(a):.0f}" y1="{HY+32}" x2="{X(b):.0f}" y2="{HY+32}"/>'
                   f'<text class="hz-org" x="{(X(a)+X(b))/2:.0f}" y="{HY+47}" text-anchor="middle">{name}</text>')
    for y, href, n, name, lvl in PROJECTS:
        x, ly = X(y), HY - 20 - lvl * 22
        out.append(f'<a href="{href}" class="hz-pt"><title>{n} · {name}</title>'
                   f'<line class="hz-stem" x1="{x:.0f}" y1="{HY-7}" x2="{x:.0f}" y2="{ly+5}"/>'
                   f'<circle class="hz-dot" cx="{x:.0f}" cy="{HY}" r="6.5"/>'
                   f'<text class="hz-num" x="{x:.0f}" y="{ly}" text-anchor="middle">{n}</text></a>')
    out.append('</svg>')
    return "".join(out)


# ----------------------------------------------------------------- About ---
def ring():
    """Ray ring for the About side column (no photo)."""
    c = 120
    rays = "".join(ray(c, c, TOP + 2*math.pi*i/48, 34, 116 if i % 2 == 0 else 98, .02, .05,
                       "ab-ray-g" if i == 0 else "ab-ray") for i in range(48))
    rays += "".join(ray(c, c, TOP + 2*math.pi*(i + .5)/48, 20, 60, .01, .03, "ab-ray ab-ray--in")
                    for i in range(48))
    return (f'<svg class="ab-ring" viewBox="0 0 240 240" aria-hidden="true">{rays}</svg>')


if __name__ == "__main__":
    p = "_pages/work.html"
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<svg class="horizon".*?</svg>', lambda m: horizon(), s, count=1, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)

    p = "_pages/about.html"
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<svg class="ab-ring".*?</svg>', lambda m: ring(), s, count=1, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)
    print("theme art written")
