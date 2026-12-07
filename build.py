#!/usr/bin/env python3
"""
Assemble the site from _partials/ + _pages/ into root-level HTML.

Single source of truth:
  _partials/head.html   <head>, site header, opening <main>
  _partials/foot.html   closing </main>, site footer, closing tags
  _partials/next.html   the "keep reading" block appended to each page
  _pages/*.html         the unique body of each page — nothing else

Run after editing anything. No dependencies.

    python3 build.py

Never edit the generated files at the root — they are overwritten.
"""

import datetime
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent
YEAR = datetime.date.today().year

# Change this one line if the domain ever moves. It feeds canonical URLs,
# Open Graph tags, the JSON-LD block, and the sitemap.
DOMAIN = "https://timurletter.com"

JSONLD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "Redi Sunarta",
  "url": "__DOMAIN__/",
  "image": "__DOMAIN__/assets/redi-440.jpg",
  "jobTitle": "Business Intelligence Analyst, Manager",
  "worksFor": { "@type": "Organization", "name": "Allo Bank" },
  "alumniOf": { "@type": "CollegeOrUniversity", "name": "Universitas Indonesia" },
  "address": { "@type": "PostalAddress", "addressLocality": "Jakarta", "addressCountry": "ID" },
  "email": "mailto:redi.sunarta@gmail.com",
  "knowsAbout": ["Promotional economics", "Incentive design", "Fraud detection",
                 "Causal inference", "Consumer tech", "Digital banking", "E-commerce"],
  "sameAs": [
    "https://www.linkedin.com/in/redisunarta",
    "https://x.com/redi_sunarta",
    "https://github.com/redisunarta",
    "https://public.tableau.com/app/profile/redi.sunarta"
  ]
}
</script>
"""

# slug -> page config. `next` chains the pages together so every page ends
# with somewhere to go; set to None to omit the block.
PAGES = {
    "index.html": dict(
        toc=False,
        footer=False,   # home page has no footer
        canonical="",
        nav=None,
        title="Redi Sunarta — Analytics for consumer tech companies",
        desc="I help consumer tech companies make promotional and incentive spend "
             "actually profitable. Business intelligence manager in Jakarta.",
        og_title="Redi Sunarta — Analytics for consumer tech companies",
        og_desc="I help consumer tech companies make promotional and incentive "
                "spend actually profitable.",
        og_type="website",
        extra_head=JSONLD,
        next=None,
    ),
    "work.html": dict(
        theme="timeline",   # dark header + one vertical timeline (style.css)
        toc=False,   # the timeline is the outline
        canonical="work.html",
        nav="work",
        title="Work — Redi Sunarta",
        desc="Notable projects in promotional and incentive economics, fraud "
             "detection, and causal inference at Allo Bank and Tokopedia.",
        og_title="Work — Redi Sunarta",
        og_desc="Notable projects in promotional economics, fraud detection, and "
                "causal inference.",
        og_type="website",
        next=None,   # top-level page: no 'Next' block
    ),
    # --- individual project pages -------------------------------------------
    # Each is a full case study. `nav="work"` keeps Work highlighted in the
    # header. The `next` chain walks a reader through all four in order and
    # then returns them to the index.
    "work-poml.html": dict(
        canonical="work-poml.html", nav="work",
        title="Measuring an ML coupon engine — Redi Sunarta",
        desc="Post-distribution measurement of Tokopedia's POML coupon-targeting "
             "engine: separating incremental conversion from conversion it would "
             "have got anyway.",
        og_title="Measured what an ML coupon engine actually saved",
        og_desc="A targeting engine reported the conversion of the buyers it "
                "targeted. That is not the same as what it caused.",
        og_type="article",
        next=("work-free-shipping.html", "Killed a free-shipping subsidy",
              "Synthetic control on a weight-based program in Surabaya and Makassar."),
    ),
    "work-free-shipping.html": dict(
        canonical="work-free-shipping.html", nav="work",
        title="Terminating a free-shipping subsidy — Redi Sunarta",
        desc="Synthetic control applied to a weight-based free-shipping program in "
             "Surabaya and Makassar, and the case for terminating it.",
        og_title="Killed a free-shipping subsidy in two cities",
        og_desc="Synthetic control built a counterfactual Surabaya and Makassar. The "
                "subsidy was not buying the volume it was credited with.",
        og_type="article",
        next=("work-loyalty.html", "Cut a retention program's cost",
              "Behavioural segmentation on a discount program leaking in two directions."),
    ),
    "work-loyalty.html": dict(
        canonical="work-loyalty.html", nav="work",
        title='Who a Sunday discount was really paying — Redi Sunarta',
        desc='A weekly retail discount meant for everyday shoppers mostly paid electronics resellers. Basket, concentration and network analysis, and the redesign.',
        og_title='Found out who a Sunday discount was really paying',
        og_desc='4% of users took 58% of the subsidy, mostly on electronics bought for resale.',
        og_type="article",
        next=('work-loyalty-point.html', 'Sunset a loyalty point program', 'Point spenders were 60% of new users but 4% of loan disbursement.'),
    ),
    "work-loyalty-point.html": dict(
        canonical="work-loyalty-point.html", nav="work",
        title='Sunsetting a loyalty point program — Redi Sunarta',
        desc='Five checks, including a controlled test, showed sign-up loyalty points did not create loyal users. Cut in steps, then stopped for new users.',
        og_title="Sunset a loyalty point program that wasn't creating loyalty",
        og_desc='Point spenders were 60% of new users but 4% of loan disbursement.',
        og_type="article",
        next=('work-qrich.html', 'Designed a random-cashback program', 'A 1% jackpot moved behaviour as much as a 10% one.'),
    ),
    "work-qrich.html": dict(
        canonical="work-qrich.html", nav="work",
        title='QRICH: a random-cashback program that pays for itself — Redi Sunarta',
        desc="Budget, reward tiers and impact measurement for QRICH, Allo Bank's random QRIS cashback: +11% daily transactions vs the pre-launch trend.",
        og_title='Designed a random-cashback program that pays for itself',
        og_desc='Budget as a capped share of the revenue it creates; a 1% jackpot moved behaviour as much as a 10% one.',
        og_type="article",
        next=('work-lending.html', 'Built the profit model for PayLater', 'One equation for every channel and cohort, from acquisition to credit loss.'),
    ),
    "work-lending.html": dict(
        canonical="work-lending.html", nav="work",
        title='PayLater profitability, from acquisition to credit loss — Redi Sunarta',
        desc='One profit model for every lending channel and cohort: credit loss is the biggest cost, cohorts lose money in year one, payback by channel.',
        og_title='Built the profit model for PayLater, from acquisition to credit loss',
        og_desc='Credit loss is the biggest cost, and every cohort loses money in its first year.',
        og_type="article",
        next=('work-td-pricing.html', 'Measured how depositors respond to rates', 'Working paper and pricing simulator for time deposits.'),
    ),
    "work-td-pricing.html": dict(
        canonical="work-td-pricing.html", nav="work",
        title='Time-deposit rate sensitivity and pricing simulator — Redi Sunarta',
        desc='How Indonesian digital-bank depositors respond to rates: +25 bp raises placements 10.7% long run; large balances drive 98% of outflow on a cut.',
        og_title='Measured how depositors respond to rates, and built a pricing simulator',
        og_desc='+25 bp raises new placements by 10.7% in the long run; large balances drive 98% of outflow on a cut.',
        og_type="article",
        next=('work.html', 'All projects', 'Back to the full list.'),
    ),
    "project-citayam.html": dict(
        canonical="project-citayam.html", nav="about",
        title="Citayam's financial inclusion — Redi Sunarta",
        desc="A field survey in Citayam: high financial inclusion on paper, limited "
             "benefit in practice, because accounts were driven by work requirements.",
        og_title="Citayam's financial inclusion",
        og_desc="High inclusion on paper, limited benefit in practice.",
        og_type="article",
        next=("project-feui-lecturer.html", "The busiest FEUI lecturer",
              "Turning class-cancellation tweets into a dataset."),
    ),
    "project-feui-lecturer.html": dict(
        canonical="project-feui-lecturer.html", nav="about",
        title="The busiest FEUI lecturer — Redi Sunarta",
        desc="Using FEB UI's class-cancellation tweets to find which lecturers "
             "cancelled most, and when. A data-wrangling project.",
        og_title="The busiest FEUI lecturer",
        og_desc="Class-cancellation tweets, read all at once.",
        og_type="article",
        next=("project-labor-market.html", "Does a degree still matter?",
              "Scraping job postings to see what Indonesian employers ask for."),
    ),
    "project-labor-market.html": dict(
        canonical="project-labor-market.html", nav="about",
        title="Indonesia's labor market: does a degree still matter? — Redi Sunarta",
        desc="Scraped Indeed and LinkedIn job postings to map the requirements, "
             "skills and wages Indonesian employers were asking for in 2020.",
        og_title="Indonesia's labor market: does a degree still matter?",
        og_desc="What employers actually asked for, from their own job postings.",
        og_type="article",
        next=("about.html", "About", "Back to experience and education."),
    ),
    "volunteering.html": dict(
        canonical="volunteering.html", nav="about",
        title="Volunteering — Redi Sunarta",
        desc="Community development with BEM UI and BEM FEB UI in Depok, and "
             "university-entrance outreach with Himakara UI, 2016-2018.",
        og_title="Volunteering with BEM UI and BEM FEB UI",
        og_desc="Tutoring, a children's library, and training for mothers and "
                "small businesses in Depok.",
        og_type="article",
        next=("about.html", "About", "Back to experience and education."),
    ),
    "viz.html": dict(
        canonical="viz.html",
        nav="work",   # Viz is reached from the Work page, so Work stays highlighted
        title="Data visualization — Redi Sunarta",
        desc="Sixteen public Tableau dashboards and three Datawrapper charts by Redi "
             "Sunarta — Indonesian poverty, income, labor, and markets.",
        og_title="Data visualization — Redi Sunarta",
        og_desc="Tableau dashboards and Datawrapper charts on Indonesian poverty, "
                "income, labor, and markets.",
        og_type="website",
        next=None,   # top-level page: no 'Next' block
    ),
    "writing.html": dict(
        toc=True,
        canonical="writing.html",
        nav="writing",
        title="Writing — Timur, by Redi Sunarta",
        desc="Timur — a newsletter on Indonesian and Southeast Asian fintech by Redi "
             "Sunarta. Series 1: SEA Subsidy Wars, 12 parts. Series 2: The Great "
             "Extraction.",
        og_title="Timur — Indonesian and SEA fintech, by Redi Sunarta",
        og_desc="Mechanism-led, counterfactual writing on Southeast Asian tech. What "
                "would have happened without the intervention?",
        og_type="website",
        next=None,   # top-level page: no 'Next' block
    ),
    "about.html": dict(
        theme="night",   # fully dark page with pinned side column
        toc=False,   # side column replaces the outline
        canonical="about.html",
        nav="about",
        title="About — Redi Sunarta",
        desc="Analyst in Jakarta. Five years across digital banking at Allo Bank and "
             "marketplace promotions at Tokopedia — incentive economics and causal "
             "inference.",
        og_title="About — Redi Sunarta",
        og_desc="Business intelligence analyst in Jakarta. Promotional economics, fraud "
                "detection, causal inference.",
        og_type="profile",
        next=None,   # top-level page: no 'Next' block
    ),
    "404.html": dict(
        canonical="404.html",
        nav=None,
        title="Not found — Redi Sunarta",
        desc="No page at this address.",
        og_title="Not found — Redi Sunarta",
        og_desc="No page at this address.",
        og_type="website",
        robots='<meta name="robots" content="noindex">',
        next=None,
    ),
}

CURRENT = ' aria-current="page"'


def slugify(text):
    """Heading text -> url-safe id."""
    t = re.sub(r"<[^>]+>", "", text)
    t = (t.replace("&middot;", " ").replace("&ndash;", "-").replace("&mdash;", "-")
           .replace("&rsquo;", "").replace("&amp;", "and").replace("&nbsp;", " "))
    t = re.sub(r"[^a-zA-Z0-9\s-]", "", t).strip().lower()
    return re.sub(r"[\s-]+", "-", t)[:60]


def build_toc(body):
    """Give every <h2> an id and return (body, toc_html).

    The outline is generated from the page's own headings, so it can never
    drift from the content. An h2 can carry data-toc="Short label" when its
    real heading is too long for a 180px sidebar.

    Returns ('', body) unchanged if the page has fewer than two headings —
    an outline listing one item is just clutter.
    """
    heads = list(re.finditer(r'<h2([^>]*)>(.*?)</h2>', body, re.S))
    if len(heads) < 2:
        return body, ""

    items, seen = [], set()
    for m in heads:
        attrs, text = m.group(1), m.group(2)
        label = re.search(r'data-toc="([^"]*)"', attrs)
        label = label.group(1) if label else re.sub(r"<[^>]+>", "", text).strip()

        existing = re.search(r'\bid="([^"]+)"', attrs)
        if existing:
            hid = existing.group(1)
        else:
            hid = slugify(text) or f"section-{len(items)+1}"
            n, base = 2, hid
            while hid in seen:
                hid, n = f"{base}-{n}", n + 1
            body = body.replace(m.group(0),
                                f'<h2 id="{hid}"{attrs}>{text}</h2>', 1)
        seen.add(hid)
        items.append(f'        <li><a href="#{hid}">{label}</a></li>')

    toc = ('    <nav class="toc" aria-label="On this page">\n'
           '      <p class="toc-h">On this page</p>\n'
           '      <ul>\n' + "\n".join(items) + '\n      </ul>\n'
           '    </nav>\n\n')
    return body, toc


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def build():
    head_t = read("_partials/head.html")
    foot_t = read("_partials/foot.html")
    next_t = read("_partials/next.html")

    # Cache-busting: the stylesheet URL changes whenever its content changes,
    # so browsers and Cloudflare can never pair new HTML with a stale style.css.
    import hashlib
    CSSVER = hashlib.md5((ROOT / "css" / "style.css").read_bytes()).hexdigest()[:8]

    built = []
    for slug, cfg in PAGES.items():
        body = read(f"_pages/{slug}").rstrip("\n")

        # Standalone page: _pages/ holds a complete HTML document with its own
        # design (currently the home page). Use it as-is; only swap its <title>
        # for the site's meta block (description, canonical, social card, icons,
        # analytics). No site stylesheet, header, footer or outline is added.
        if body.lstrip().lower().startswith("<!doctype"):
            meta = (read("_partials/meta.html")
                    .replace("{{DOMAIN}}", DOMAIN)
                    .replace("{{TITLE}}", cfg["title"])
                    .replace("{{DESC}}", cfg["desc"])
                    .replace("{{SLUG}}", cfg["canonical"])
                    .replace("{{OGTYPE}}", cfg["og_type"])
                    .replace("{{OGTITLE}}", cfg["og_title"])
                    .replace("{{OGDESC}}", cfg["og_desc"])
                    .replace("{{ROBOTS}}", cfg.get("robots", ""))
                    .replace("{{EXTRAHEAD}}", cfg.get("extra_head", "").replace("__DOMAIN__", DOMAIN)))
            out = re.sub(r"<title>.*?</title>", lambda m: meta.strip(), body, count=1, flags=re.S)
            (ROOT / slug).write_text(out + "\n", encoding="utf-8")
            built.append((slug, len(out)))
            continue

        if cfg.get("toc"):
            body, toc_html = build_toc(body)
            body = toc_html + body

        if cfg["next"]:
            nhref, nlabel, nblurb = cfg["next"]
            body += "\n" + (next_t
                            .replace("{{HREF}}", nhref)
                            .replace("{{LABEL}}", nlabel)
                            .replace("{{BLURB}}", nblurb)).rstrip("\n")

        head = (head_t
                .replace("{{CSSVER}}", CSSVER)
                .replace("{{DOMAIN}}", DOMAIN)
                .replace("{{TITLE}}", cfg["title"])
                .replace("{{DESC}}", cfg["desc"])
                .replace("{{SLUG}}", cfg["canonical"])
                .replace("{{OGTYPE}}", cfg["og_type"])
                .replace("{{OGTITLE}}", cfg["og_title"])
                .replace("{{OGDESC}}", cfg["og_desc"])
                .replace("{{ROBOTS}}", cfg.get("robots", ""))
                .replace("{{EXTRAHEAD}}", cfg.get("extra_head", "").replace("__DOMAIN__", DOMAIN))
                .replace("{{NAV_WORK}}", CURRENT if cfg["nav"] == "work" else "")
                .replace("{{NAV_VIZ}}", CURRENT if cfg["nav"] == "viz" else "")
                .replace("{{NAV_WRITING}}", CURRENT if cfg["nav"] == "writing" else "")
                .replace("{{NAV_ABOUT}}", CURRENT if cfg["nav"] == "about" else ""))

        # Simpler design: no divider lines, tighter spacing (see the
        # SIMPLER DESIGN block at the end of style.css). Detail pages keep lines.
        if "page-head--case" not in body:
            head = head.replace('<html lang="en">', '<html lang="en" class="simple">', 1)

        if cfg.get("theme"):
            head = head.replace('<html lang="en"', f'<html lang="en" data-theme="{cfg["theme"]}"', 1)

        foot = foot_t.replace("{{YEAR}}", str(YEAR))
        if cfg.get("footer") is False:
            # drop only the <footer> block; keep </main>, scripts, </body></html>
            foot = re.sub(r'<footer class="site-foot">.*?</footer>\n*', '',
                          foot, flags=re.S)

        out = head + body + "\n\n" + foot
        out = re.sub(r"\n{3,}", "\n\n", out)
        (ROOT / slug).write_text(out, encoding="utf-8")
        built.append((slug, len(out)))

    # sitemap follows PAGES so it can never drift out of sync
    today = datetime.date.today().isoformat()
    urls = []
    for slug, cfg in PAGES.items():
        if cfg.get("robots"):
            continue
        loc = DOMAIN + "/" + cfg["canonical"]
        pri = "1.0" if slug == "index.html" else "0.8"
        urls.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod>"
                    f"<priority>{pri}</priority></url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")

    for slug, n in built:
        print(f"  {slug:14} {n:6,} bytes")
    print(f"  sitemap.xml    {len(urls)} urls")
    print(f"\nBuilt {len(built)} pages.")


if __name__ == "__main__":
    try:
        build()
    except FileNotFoundError as e:
        sys.exit(f"missing file: {e.filename}")
