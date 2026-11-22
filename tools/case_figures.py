#!/usr/bin/env python3
"""
Case-study figures. Inline SVG, styled by the .fg-* classes in css/style.css,
so they use the site's colours and fonts and need no image files.

    python3 tools/case_figures.py      # inserts / refreshes figures in _pages/work-*.html
    python3 build.py

Each figure is wrapped in <!-- fig:NAME --> ... <!-- /fig:NAME --> markers, so
re-running replaces it in place instead of adding a second copy.

Numbers used here are the same ones stated in the page text. Charts marked
"illustration" show the shape of the method, not real data.
"""
import os, re

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

W, H = 640, 260
AX = 220  # x-axis baseline


def svg(title, body, h=H):
    return (f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>')


def fig(name, title, body, caption, h=H):
    return (f'<!-- fig:{name} -->\n        <figure class="case-fig">'
            f'{svg(title, body, h)}<figcaption>{caption}</figcaption></figure>\n'
            f'        <!-- /fig:{name} -->')


ARROW = ('<defs><marker id="fg-ah" markerWidth="8" markerHeight="8" refX="7" refY="4" '
         'orient="auto"><path d="M0,0 L8,4 L0,8 Z" class="fg-ahead"/></marker></defs>')


def t(x, y, s, cls="fg-t", anchor="start"):
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>'


# ---------------------------------------------------------------- P1 POML ---
def p1():
    b = f'<line class="fg-ax" x1="40" y1="{AX}" x2="620" y2="{AX}"/>'
    b += '<rect class="fg-base" x="70" y="40" width="130" height="180"/>'
    b += '<rect class="fg-soft" x="255" y="40" width="130" height="110"/>'
    b += '<rect class="fg-main" x="440" y="150" width="130" height="70"/>'
    b += '<line class="fg-mark" x1="200" y1="40" x2="255" y2="40"/>'
    b += '<line class="fg-mark" x1="385" y1="150" x2="440" y2="150"/>'
    b += t(135, 240, "Conversion of", anchor="middle") + t(135, 256, "targeted buyers", anchor="middle")
    b += t(320, 240, "Would have", anchor="middle") + t(320, 256, "converted anyway", anchor="middle")
    b += t(505, 240, "Caused by", anchor="middle") + t(505, 256, "the engine", anchor="middle")
    b += t(505, 140, "the real effect", "fg-tb", "middle")
    return fig("poml", "Reported conversion minus conversion that would have happened anyway equals the engine's real effect", b,
               "How the engine&rsquo;s real effect was separated from its reported conversion. Illustration of the method, not actual figures.", 262)


# --------------------------------------------------------- P2 free shipping ---
def p2():
    xs = list(range(40, 611, 30))
    twin = [175 - 0.13 * (x - 40) for x in xs]
    wig = [3, -2, 4, -3, 2, -4, 3, -1, 2, -3, 4, -2, 3, -1, 2, -3, 1, -2, 3, -1]
    city = [y + wig[i % len(wig)] - (4 if x > 330 else 0) for i, (x, y) in enumerate(zip(xs, twin))]
    pt = lambda ys: " ".join(f"{x},{y:.1f}" for x, y in zip(xs, ys))
    b = f'<line class="fg-ax" x1="40" y1="{AX}" x2="620" y2="{AX}"/>'
    b += '<line class="fg-mark" x1="330" y1="40" x2="330" y2="220"/>' + t(338, 52, "Program launch")
    b += f'<polyline class="fg-basel" points="{pt(twin)}"/>'
    b += f'<polyline class="fg-mainl" points="{pt(city)}"/>'
    b += '<line class="fg-mainl" x1="48" y1="24" x2="78" y2="24"/>' + t(86, 28, "City (actual)")
    b += '<line class="fg-basel" x1="200" y1="24" x2="230" y2="24"/>' + t(238, 28, "Synthetic twin (no program)")
    b += t(610, 162, "small gap = little extra volume", "fg-tb", "end")
    return fig("shipping", "The city tracks its synthetic twin closely before and after launch", b,
               "Each city against a weighted blend of cities that never had the program. Illustration of the method, not actual figures.")


# ------------------------------------------------------- P3 Sunday discount ---
def p3a():
    x0, w = 110, 500
    b = ""
    for y, label, share, other in [(50, "Users", 4, 96), (140, "Subsidy", 58, 42)]:
        b += t(x0 - 14, y + 27, label, "fg-tb", "end")
        b += f'<rect class="fg-main" x="{x0}" y="{y}" width="{w*share/100:.1f}" height="40"/>'
        b += f'<rect class="fg-base" x="{x0 + w*share/100:.1f}" y="{y}" width="{w*other/100:.1f}" height="40"/>'
    b += t(x0 + 20 + 8, 76, "4%", "fg-tb")
    b += t(x0 + 290 / 2, 166, "58%", "fg-tb fg-tw", "middle")
    b += t(x0 + 290 + 210 / 2, 166, "42%", "fg-tb", "middle")
    b += t(x0 + 20 + 240, 76, "96%", "fg-tb", "middle")
    b += f'<rect class="fg-main" x="{x0}" y="212" width="14" height="14"/>' + t(x0 + 20, 224, "Heaviest users")
    b += f'<rect class="fg-base" x="{x0 + 140}" y="212" width="14" height="14"/>' + t(x0 + 160, 224, "Everyone else")
    return fig("sunday-share", "4 percent of users received 58 percent of the subsidy", b,
               "Share of users and share of Sunday subsidy, December 2024 &ndash; January 2025.", 240)


def p3c():
    boxes = [("Retail partner", "", False), ("Salesperson", "pays with own Allo account", False),
             ("Reseller", "buys for resale", True), ("Shopper", "pays near-market price", False)]
    b = ARROW
    for i, (name, sub, hi) in enumerate(boxes):
        x = 30 + i * 152
        b += f'<rect class="{"fg-boxa" if hi else "fg-box"}" x="{x}" y="90" width="122" height="54" rx="6"/>'
        b += t(x + 61, 122, name, "fg-tb", "middle") + t(x + 61, 166, sub, anchor="middle")
        if i < 3:
            b += f'<line class="fg-arrow" x1="{x+124}" y1="117" x2="{x+150}" y2="117" marker-end="url(#fg-ah)"/>'
    b += '<path class="fg-plan" d="M91 88 C 200 20, 440 20, 549 88" marker-end="url(#fg-ah)"/>'
    b += t(320, 40, "planned: partner &rarr; shopper", anchor="middle")
    b += '<rect class="fg-box" x="30" y="196" width="122" height="44" rx="6"/>' + t(91, 223, "Allo Bank", "fg-tb", "middle")
    b += '<line class="fg-arrow" x1="91" y1="194" x2="91" y2="148" marker-end="url(#fg-ah)"/>'
    b += t(164, 223, "pays part of every discount")
    b += t(610, 223, "Everyone earns except the bank.", "fg-tb", "end")
    return fig("sunday-flow", "Where the Sunday discount money actually went", b,
               "The planned path and the real one. The extra links in the chain are where the subsidy leaked.", 250)


# --------------------------------------------------------- P4 loyalty points ---
def p4a():
    # Jan 2024 .. Sep 2026 = 32 months over x 60..600
    mx = lambda m: 60 + m * 540 / 32
    steps = [(0, 50), (7.7, 95), (9.9, 135), (13, 160), (18, 205), (32.8, 216)]
    d = f"M{mx(0):.0f} 50"
    for (m, y), (m2, y2) in zip(steps, steps[1:]):
        d += f" H{mx(m2):.0f} V{y2}"
    d += " H610"
    b = f'<line class="fg-ax" x1="60" y1="{AX}" x2="620" y2="{AX}"/>'
    b += f'<path class="fg-mainl" d="{d}"/>'
    for m, lab in [(0, "Jan 2024"), (12, "Jan 2025"), (24, "Jan 2026"), (32, "Sep 2026")]:
        b += t(mx(m), 242, lab, anchor="middle")
    b += t(68, 40, "about Rp4 billion a month", "fg-tb")
    for n, (m, y) in enumerate(steps[1:5], 1):
        b += f'<circle class="fg-dot" cx="{mx(m):.0f}" cy="{y}" r="9"/>' + t(mx(m), y + 4, str(n), "fg-tb fg-tw", "middle")
    b += t(mx(18) + 16, 194, "about Rp36 million a month", "fg-tb")
    b += f'<line class="fg-mark" x1="600" y1="150" x2="600" y2="212"/>' + t(600, 142, "stopped for new users", anchor="end")
    for k, line in enumerate(["1 points only after a first transaction", "2 points spendable in store only (QR)",
                              "3 PayLater point reward removed", "4 stricter qualifying transaction"]):
        b += t(610, 40 + k * 18, line, anchor="end")
    return fig("points-cost", "Monthly loyalty point cost stepping down from about 4 billion rupiah to about 36 million", b,
               "Monthly point cost at each rule change. Start and end values are actual; the steps in between are drawn to scale only roughly.", 250)


def p4c():
    y = lambda pct: AX - pct * 180 / 70
    b = f'<line class="fg-ax" x1="90" y1="{AX}" x2="580" y2="{AX}"/>'
    for g in (0, 20, 40, 60):
        b += f'<line class="fg-grid" x1="90" y1="{y(g):.0f}" x2="580" y2="{y(g):.0f}"/>' + t(80, y(g) + 4, f"{g}%", anchor="end")
    b += f'<rect class="fg-base" x="170" y="{y(21):.0f}" width="110" height="{y(6)-y(21):.0f}" rx="3"/>'
    b += f'<rect class="fg-main" x="390" y="{y(61):.0f}" width="110" height="{y(41)-y(61):.0f}" rx="3"/>'
    b += t(225, y(21) - 10, "6&ndash;21%", "fg-tb", "middle") + t(445, y(61) - 10, "41&ndash;61%", "fg-tb", "middle")
    b += t(225, 242, "Points for every new user (2024)", anchor="middle")
    b += t(445, 242, "After the cuts (2025&ndash;26)", anchor="middle")
    return fig("points-return", "Share of new users who come back the next month rose from 6 to 21 percent to 41 to 61 percent", b,
               "Range of monthly next-month return rates for new users. KYC and PayLater rules also changed in this period, so this is a strong signal, not a clean test.", 250)


# ------------------------------------------------------------------ P5 QRICH ---
def p5():
    base = lambda x: 165 - 0.09 * (x - 40)
    xs = list(range(40, 611, 30))
    pre = [(x, base(x) + (3 if i % 2 else -2)) for i, x in enumerate(xs) if x <= 310]
    act = [(x, base(x) - (x - 310) * 0.095 + (2 if i % 2 else -2)) for i, x in enumerate(xs) if x >= 310]
    pts = lambda p: " ".join(f"{x},{y:.1f}" for x, y in p)
    b = f'<line class="fg-ax" x1="40" y1="{AX}" x2="620" y2="{AX}"/>'
    b += '<line class="fg-mark" x1="310" y1="30" x2="310" y2="220"/>' + t(318, 44, "QRICH launch")
    b += f'<polyline class="fg-basel" points="40,{base(40):.0f} 610,{base(610):.1f}"/>'
    b += f'<polyline class="fg-dotl" points="310,{base(310):.1f} 610,{base(610)-(610-310)*0.17:.1f}"/>'
    b += f'<polyline class="fg-mainl" points="{pts(pre + act)}"/>'
    b += t(612, base(610) + 26, "trend without QRICH", anchor="end")
    b += t(612, base(610) - (610 - 310) * 0.17 - 8, "+20% target", anchor="end")
    ya, yb = base(610) - (610 - 310) * 0.095, base(610)
    b += f'<line class="fg-brace" x1="618" y1="{ya:.0f}" x2="618" y2="{yb:.0f}"/>'
    b += t(560, ya - 14, "+11%", "fg-tb", "end")
    return fig("qrich", "Daily QRIS transactions running 11 percent above the pre-launch trend", b,
               "Daily transactions against the pre-launch trendline extended forward. The +11% uplift is the measured result; the line shapes are schematic and no volumes are shown.")


# ---------------------------------------------------------------- P6 lending ---
def p6a():
    parts = [("Revenue", 0, 190, "fg-base"), ("Acquisition", 190, 172, "fg-soft"), ("Customer data", 172, 164, "fg-soft"),
             ("Cost of fund", 164, 158, "fg-soft"), ("Collection", 158, 152, "fg-soft"), ("Credit loss", 152, 70, "fg-dark"),
             ("Profit before tax", 70, 0, "fg-main")]
    sc = lambda v: AX - v
    b = f'<line class="fg-ax" x1="30" y1="{AX}" x2="620" y2="{AX}"/>'
    for i, (lab, a, z, cls) in enumerate(parts):
        x = 40 + i * 82
        top, bot = sc(max(a, z)), sc(min(a, z))
        b += f'<rect class="{cls}" x="{x}" y="{top:.0f}" width="62" height="{bot-top:.0f}"/>'
        b += t(x + 31, 238, lab.split(" ")[0], anchor="middle")
        if " " in lab: b += t(x + 31, 252, " ".join(lab.split(" ")[1:]), anchor="middle")
        if i < len(parts) - 1:
            b += f'<line class="fg-mark" x1="{x+62}" y1="{sc(z):.0f}" x2="{x+82}" y2="{sc(z):.0f}"/>'
    b += t(40 + 5 * 82 + 31, sc(152) - 10, "the biggest cost", "fg-tb", "middle")
    return fig("lending-eq", "Revenue minus acquisition, data, cost of fund, collection and credit loss equals profit before tax", b,
               "The profit equation used for every channel and cohort. Illustrative proportions; credit loss is the largest cost by a wide margin.", 262)


def p6c():
    b = '<line class="fg-zero" x1="40" y1="120" x2="620" y2="120"/>' + t(44, 112, "break-even")
    b += '<path class="fg-mainl" d="M40 120 C 110 120, 140 205, 200 200 S 300 120, 360 96 S 520 50, 610 38"/>'
    for x, lab in [(40, "Activation"), (200, "Year 1"), (360, "Year 2"), (520, "Year 3")]:
        b += f'<line class="fg-grid" x1="{x}" y1="30" x2="{x}" y2="212"/>' + t(x + 4, 250, lab)
    b += t(200, 230, "loss: acquisition paid upfront", "fg-tb", "middle")
    b += t(440, 34, "earned back from year two", "fg-tb", "middle")
    return fig("lending-cohort", "A cohort's cumulative profit dips in its first year and turns positive from year two", b,
               "Cumulative profit of a typical cohort. Shape only, no values: judge a cohort over its life, not its first year.", 258)


# ------------------------------------------------------------------- P7 TD ---
def p7a():
    y = lambda pct: AX - pct * 15
    b = f'<line class="fg-ax" x1="120" y1="{AX}" x2="540" y2="{AX}"/>'
    b += f'<rect class="fg-soft2" x="180" y="{y(5.8):.0f}" width="110" height="{AX-y(5.8):.0f}"/>'
    b += f'<rect class="fg-main" x="370" y="{y(10.7):.0f}" width="110" height="{AX-y(10.7):.0f}"/>'
    b += t(235, y(5.8) - 10, "+5.8%", "fg-tb", "middle") + t(425, y(10.7) - 10, "+10.7%", "fg-tb", "middle")
    b += t(235, 242, "Same month", anchor="middle") + t(425, 242, "Long run", anchor="middle")
    b += t(330, 30, "New time-deposit placements after a +25 bp rate rise", "fg-tb", "middle")
    return fig("td-response", "A 25 basis point rise raises new placements by 5.8 percent in the same month and 10.7 percent in the long run", b,
               "Estimated response of new placements to a 25 basis point rise in the bank&rsquo;s rate index.", 250)


def p7c():
    b = '<rect class="fg-panel" x="10" y="10" width="620" height="270" rx="8"/>'
    b += t(30, 38, "What if we change the TD rate?", "fg-tb")
    for i, ten in enumerate(["1M", "3M", "6M", "12M", "24M"]):
        yy = 66 + i * 34
        b += t(30, yy + 5, ten, "fg-tb")
        b += f'<rect class="fg-track" x="72" y="{yy-3}" width="200" height="6" rx="3"/>'
        b += f'<circle class="fg-dot" cx="{110 + (i*37)%150}" cy="{yy}" r="8"/>'
    for i, lab in enumerate(["Net TD money, 8 weeks", "Interest cost a year", "Cost of fund"]):
        x = 300 + i * 108
        b += f'<rect class="fg-card" x="{x}" y="50" width="100" height="70" rx="6"/>'
        b += t(x + 8, 70, lab.split(",")[0].replace(" a year", ""))
        b += f'<rect class="fg-blur" x="{x+8}" y="86" width="70" height="16" rx="3"/>'
    b += t(300, 148, "Where new money goes (tenor mix)")
    b += '<rect class="fg-main" x="300" y="158" width="90" height="26"/><rect class="fg-soft2" x="390" y="158" width="120" height="26"/><rect class="fg-base" x="510" y="158" width="100" height="26"/>'
    b += t(300, 210, "Who takes money out on a cut")
    b += '<rect class="fg-main" x="300" y="220" width="300" height="14" rx="2"/><rect class="fg-base" x="600" y="220" width="10" height="14" rx="2"/>'
    b += t(300, 258, "&ge; Rp100 mn balances")
    return fig("td-sim", "The time-deposit pricing simulator interface", b,
               "The simulator&rsquo;s interface: a rate per tenor in, funding, cost and tenor mix out. Figures removed.", 290)


# -------------------------------------------------------------- placement ---
# (page, field label to insert into, figures). Figures go at the top of the field.
PLAN = [
    ("work-poml.html", "Method", [p1]),
    ("work-free-shipping.html", "Evidence", [p2]),
    ("work-loyalty.html", "What we found", [p3a, p3c]),
    ("work-loyalty-point.html", "What we found", [p4a]),
    ("work-loyalty-point.html", "Decision &amp; outcome", [p4c]),
    ("work-qrich.html", "What we found", [p5]),
    ("work-lending.html", "Method", [p6a]),
    ("work-lending.html", "What we found", [p6c]),
    ("work-td-pricing.html", "What we found", [p7a]),
    ("work-td-pricing.html", "What I built", [p7c]),
]

if __name__ == "__main__":
    for page, label, fns in PLAN:
        p = "_pages/" + page
        s = open(p, encoding="utf-8").read()
        for fn in fns:
            block = fn()
            name = re.search(r"<!-- fig:([\w-]+) -->", block).group(1)
            s = re.sub(rf"\n?\s*<!-- fig:{name} -->.*?<!-- /fig:{name} -->", "", s, flags=re.S)
        anchor = f'<div class="field-label">{label}</div>'
        assert anchor in s, f"{page}: no field '{label}'"
        blocks = "\n        ".join(fn() for fn in fns)
        # insert at the end of the field, so the text introduces the chart
        i = s.index(anchor)
        cut = s.index("\n      </div>", i)
        s = s[:cut] + "\n        " + blocks + s[cut:]
        open(p, "w", encoding="utf-8").write(s)
        print(f"  {page:26} {label:24} +{len(fns)} figure(s)")
