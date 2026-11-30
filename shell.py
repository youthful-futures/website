"""Shared page shell for every page on youthfulfutures.org.

One header, footer, <head> and set of site facts, so new pages and menu changes
stay consistent. All asset paths are absolute (the 404 page is served from any
path). Structured data uses only verified facts: no legal status, address or
founding year until those are confirmed.
"""
import html
import json

SITE = "https://youthfulfutures.org"
NAME = "Youthful Futures"
EMAIL = "contact@youthfulfutures.org"
TAGLINE = "Many futures. Every young person."
DESCRIPTION = ("Youthful Futures is a global initiative for underserved young people, "
               "centred on independent learning, agency and resilient livelihoods.")

FOUNDER = {
    "name": "Prasanth Nori",
    "role": "Founder",
    "photo": "/assets/img/people/prasanth-nori.jpg",
    "url": "/about/#prasanth-nori",
}

SOCIAL = [
    ("Instagram", "https://www.instagram.com/youthfulfutures/"),
    ("LinkedIn", "https://www.linkedin.com/company/youthful-futures/"),
]

PUBLISHED = "2026-10-24"   # the site and essay series went live
REVISED = dict.fromkeys((  # essays rewritten after publication
    "13-to-30-is-not-a-generation",
    "adult-information-child-power",
    "when-did-childhood-become-a-resume",
    "personalised-everywhere-standardised-at-school",
    "ai-arrived-before-apprenticeship",
    "the-broken-handoff",
    "more-educated-less-certain",
    "same-age-different-amounts-of-freedom",
    "boys-and-girls-growing-up-in-different-worlds",
    "where-do-young-people-go-to-belong",
    "adulthood-has-lost-its-timetable",
    "adulthood-changed",
), "2026-11-30")
UPDATED = "2026-11-29"     # last substantive content change (bylines, About, Partners, founder bio)

NAV = [("About", "/about/"), ("Partners", "/partners/"), ("Writing", "/writing/"), ("Contact", "/#connect")]

CSP_NO_JS = ("default-src 'none'; script-src 'none'; style-src 'self'; img-src 'self'; "
             "font-src 'self'; base-uri 'none'; form-action 'none'; upgrade-insecure-requests")
CSP_JS = CSP_NO_JS.replace("script-src 'none'", "script-src 'self'")


def esc(s):
    return html.escape(s, quote=True)


def human_date(iso):
    y, m, d = iso.split("-")
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    return f"{int(d)} {months[int(m) - 1]} {y}"


# ---------- Structured data ----------

def org_ref():
    return {"@id": f"{SITE}/#organization"}


def organization():
    return {
        "@type": "Organization",
        "@id": f"{SITE}/#organization",
        "name": NAME,
        "url": f"{SITE}/",
        "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/img/apple-touch-icon.png"},
        "description": DESCRIPTION,
        "email": EMAIL,
        "slogan": TAGLINE,
        "founder": founder_person(),
        "sameAs": [u for _, u in SOCIAL],
        "knowsAbout": ["Independent learning", "Youth agency", "Resilient livelihoods",
                       "Education-to-work transition", "AI and early careers"],
    }


def founder_person():
    return {
        "@type": "Person",
        "@id": f"{SITE}/about/#prasanth-nori",
        "name": FOUNDER["name"],
        "jobTitle": f"{FOUNDER['role']}, {NAME}",
        "image": f"{SITE}{FOUNDER['photo']}",
        "url": f"{SITE}{FOUNDER['url']}",
        "worksFor": org_ref(),
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Harvard Graduate School of Education"},
        "description": ("Founder of Youthful Futures and Head of Field Projects at Anandi School. Formerly "
                        "Head of Research at Wayground and Outreach and Engagement Manager at the Scratch "
                        "Foundation; co-founder of Upepo; Teach For India Fellow; Harvard Graduate School of "
                        "Education Ed.M. (2019)."),
        "sameAs": ["https://prasanthnori.com/"],
    }


def website():
    return {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/",
            "name": NAME, "inLanguage": "en-GB", "publisher": org_ref()}


def breadcrumbs(*trail):
    """trail: (name, path) pairs after Home."""
    items = [("Home", "/")] + list(trail)
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}{p}"}
        for i, (n, p) in enumerate(items)]}


def jsonld(*nodes):
    data = json.dumps({"@context": "https://schema.org", "@graph": list(nodes)},
                      ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{data}\n</script>'


# ---------- Shell ----------

def header():
    links = "\n".join(f'        <li><a href="{p}">{n}</a></li>' for n, p in NAV)
    return f"""<header class="nav" id="top">
  <div class="wrap nav__inner">
    <a href="/" class="nav__logo" aria-label="{NAME} home">
      <img src="/assets/img/wordmark-horizontal-indigo.svg" alt="{NAME}" width="216" height="32">
    </a>
    <nav aria-label="Primary">
      <ul class="nav__links">
{links}
      </ul>
    </nav>
  </div>
</header>"""


def footer():
    social = "\n".join(f'      <a href="{u}" rel="noopener noreferrer">{n}</a>' for n, u in SOCIAL)
    return f"""<footer class="footer">
  <div class="wrap footer__grid">
    <img src="/assets/img/wordmark-stacked-reverse.svg" alt="{NAME}" width="150" height="69" loading="lazy">
    <p class="footer__tag">{TAGLINE}</p>
    <nav class="footer__links" aria-label="Social">
{social}
    </nav>
    <nav class="footer__links" aria-label="Site">
      <a href="/about/">About</a>
      <a href="/partners/">Partners</a>
      <a href="/privacy.html">Privacy</a>
      <a href="/terms.html">Terms</a>
      <a href="mailto:{EMAIL}">Contact</a>
    </nav>
    <p class="footer__small">© 2026 {NAME}</p>
  </div>
</footer>"""


def page(title, description, path, body, *, og_type="website", schema=None,
         scripts=False, noindex=False, canonical=True):
    """Wrap a <main> body in the full document."""
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    canon = f'<link rel="canonical" href="{SITE}{path}">\n' if canonical else ""
    og_url = f'<meta property="og:url" content="{SITE}{path}">\n' if canonical else ""
    ld = (schema + "\n") if schema else ""
    js = '\n<script src="/assets/main.js" defer></script>' if scripts else ""
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP_JS if scripts else CSP_NO_JS}">
<meta name="referrer" content="no-referrer">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}<meta name="theme-color" content="#29245C">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{og_type}">
{og_url}<meta property="og:image" content="{SITE}/assets/img/04-First-post-1200x627.png">
<meta name="twitter:card" content="summary_large_image">
{canon}<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/Manrope-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/Manrope-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
{ld}</head>
<body>

<a class="skip" href="#main">Skip to content</a>

{header()}

<main id="main">
{body}
</main>

{footer()}{js}
</body>
</html>
"""
