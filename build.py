"""Build the site.
Run: python3 build.py

Every page is a body fragment in src/ wrapped by shell.page() (one header,
footer and <head> for the whole site):
- index.html from src/home.html (inlines the Open paths artwork into the hero
  and adds the first essays to the Writing section)
- about/, partners/, privacy.html, terms.html, 404.html from src/
- writing/ from content/youthful-futures-series.md (see build_writing.py)
- sitemap.xml with <lastmod> for every page
Edit src/ and content/, never the generated HTML.
"""
import re
from pathlib import Path

import build_writing
import shell as S

root = Path(__file__).parent


def src(name):
    return (root / "src" / name).read_text()


def write(path, text):
    out = root / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)


svg = (root / "assets/img/open-paths-colour.svg").read_text()
svg = re.sub(r"<title>.*?</title>", "", svg)
svg = re.sub(r'\s(width|height|role)="[^"]*"', "", svg, count=3)
svg = svg.replace("<svg ", '<svg focusable="false" preserveAspectRatio="xMidYMin slice" ', 1)

series = build_writing.build()
cards = "\n        ".join(build_writing.card(e) for e in series["essays"][:3])

home = src("home.html").replace("{{ART}}", svg).replace("{{ESSAYS}}", cards)
write("index.html", S.page(
    "Youthful Futures | Youth Learning, Agency & Livelihoods",
    "Youthful Futures is a global initiative helping underserved young people build independent "
    "learning, agency and resilient livelihoods in a changing world.",
    "/", home, scripts=True,
    schema=S.jsonld(S.organization(), S.website())))

write("about/index.html", S.page(
    "About Youthful Futures | Mission, Vision and Founder",
    "Youthful Futures is a global initiative for underserved young people. Our purpose, mission, "
    "vision, how we work, and founder Prasanth Nori.",
    "/about/", src("about.html"),
    schema=S.jsonld(
        {"@type": "AboutPage", "@id": f"{S.SITE}/about/#page", "url": f"{S.SITE}/about/",
         "name": "About Youthful Futures", "about": S.org_ref(), "mainEntity": S.org_ref()},
        S.founder_person(), S.breadcrumbs(("About", "/about/")))))

write("partners/index.html", S.page(
    "Partner with Youthful Futures | Funders, CSR and Educators",
    "Help create the conditions for young people to learn independently, make useful work and act "
    "on opportunity. Partnership and funding conversations welcome.",
    "/partners/", src("partners.html"),
    schema=S.jsonld(
        {"@type": "WebPage", "@id": f"{S.SITE}/partners/#page", "url": f"{S.SITE}/partners/",
         "name": "Partner with Youthful Futures", "about": S.org_ref()},
        {"@type": "Organization", "name": "Tvarita Arts Collective",
         "description": "Arts partner of Youthful Futures"},
        S.breadcrumbs(("Partners", "/partners/")))))

write("privacy.html", S.page(
    "Privacy notice | Youthful Futures",
    "How Youthful Futures handles personal data on this website and when you write to us.",
    "/privacy.html", src("privacy.html")))

write("terms.html", S.page(
    "Terms of use | Youthful Futures",
    "Terms for using the Youthful Futures website.",
    "/terms.html", src("terms.html")))

write("404.html", S.page(
    "Page not found | Youthful Futures",
    "This page doesn’t exist or has moved.",
    "/404.html", src("404.html"), noindex=True, canonical=False))

urls = (["/", "/about/", "/partners/", "/writing/"]
        + [f"/writing/{e['slug']}/" for e in series["essays"]]
        + ["/privacy.html", "/terms.html"])
write("sitemap.xml",
      '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"  <url><loc>{S.SITE}{u}</loc><lastmod>{S.REVISED.get(u.strip('/').split('/')[-1], S.UPDATED)}</lastmod></url>\n" for u in urls)
      + "</urlset>\n")
print(f"built: home, about, partners, legal, 404, sitemap ({len(urls)} URLs)")
