"""Build the Writing section from content/youthful-futures-series.md.

Writes writing/index.html (series page) and writing/<slug>/index.html for each
essay, and returns the essay list so build.py can add cards to the home page.
No dependencies: the series uses a small, predictable subset of Markdown.
"""
import html
import re
from pathlib import Path

import shell as S
from shell import page

ROOT = Path(__file__).parent
SOURCE = ROOT / "content/youthful-futures-series.md"
SITE = S.SITE
SERIES = "Youthful Futures"
OLD_PREFIX = "/youthful-futures/"   # slugs in the hand-off
NEW_PREFIX = "/writing/"            # where they live on this site

# ---------- Markdown subset ----------

def inline(text, notes=None):
    """Escape, then apply links, footnote refs, bold, italic and bare URLs."""
    s = html.escape(text, quote=False)
    s = s.replace("`", "")

    def link(m):
        label, url = m.group(1), m.group(2).replace(OLD_PREFIX, NEW_PREFIX)
        ext = url.startswith("http")
        attrs = ' rel="noopener noreferrer"' if ext else ""
        return f'<a href="{html.escape(url)}"{attrs}>{label}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)

    if notes is not None:
        def ref(m):
            n = notes[m.group(1)]
            return f'<sup class="fn"><a href="#note-{n}" id="ref-{n}-{m.start()}" aria-label="Source {n}">{n}</a></sup>'
        s = re.sub(r"\[\^([\w-]+)\]", ref, s)

    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", s)
    s = re.sub(r'(?<!["=>])(https?://[^\s<;]+)',
               lambda m: f'<a href="{m.group(1)}" rel="noopener noreferrer">{m.group(1)}</a>', s)
    return s


def paragraphs(lines):
    out, buf = [], []
    for line in lines + [""]:
        if line.strip():
            buf.append(line.strip())
        elif buf:
            out.append(" ".join(buf))
            buf = []
    return out


# ---------- Parse the series ----------

def parse():
    text = SOURCE.read_text()
    text = text.split("\n---\n", 1)[1] if text.startswith("---") else text  # drop front matter
    head, *chunks = re.split(r"^# (?=\d+\. )", text, flags=re.M)

    standfirst = re.search(r"### Series standfirst\s+\*\*(.+?)\*\*", head, re.S).group(1)
    intro_block = head.split("### Series introduction", 1)[1].split("### Series SEO", 1)[0]
    intro = paragraphs(intro_block.strip().splitlines())
    seo_title = re.search(r"\*\*SEO title:\*\* (.+)", head).group(1).strip()
    seo_desc = re.search(r"\*\*Meta description:\*\* (.+)", head).group(1).strip()

    essays = []
    for chunk in chunks:
        chunk = chunk.split("\n# Handoff notes", 1)[0].rstrip().rstrip("-").rstrip()
        title_line, rest = chunk.split("\n", 1)
        num, title = re.match(r"(\d+)\. (.+)", title_line).groups()
        meta = dict(re.findall(r"^\*\*([\w ]+):\*\* (.+)$", rest, flags=re.M))
        slug = meta["Slug"].strip("` ").replace(OLD_PREFIX, "").strip("/")
        body_part, _, notes_part = rest.partition("### Sources and notes")
        body_lines = [l for l in body_part.splitlines() if not re.match(r"^\*\*[\w ]+:\*\* ", l)]
        defs = re.findall(r"^\[\^([\w-]+)\]: (.+)$", notes_part, flags=re.M)
        related = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", meta.get("Suggested related articles", ""))
        essays.append({
            "num": int(num), "title": title.strip(), "slug": slug,
            "dek": meta["Dek"].strip(), "seo_title": meta["SEO title"].strip(),
            "description": meta["Meta description"].strip(),
            "tags": [t.strip() for t in meta.get("Tags", "").split(",") if t.strip()],
            "body": paragraphs(body_lines), "defs": defs,
            "related": [(t, u.replace(OLD_PREFIX, NEW_PREFIX)) for t, u in related],
        })
    return {"standfirst": standfirst, "intro": intro, "seo_title": seo_title,
            "seo_desc": seo_desc, "essays": essays}


# ---------- Page shell: see site.py ----------


def minutes(essay):
    words = sum(len(p.split()) for p in essay["body"])
    return max(1, round(words / 230))


def card(e, heading="h3"):
    return f"""<li class="essay">
          <span class="essay__num">{e['num']:02d}</span>
          <{heading} class="essay__title"><a href="/writing/{e['slug']}/">{inline(e['title'])}</a></{heading}>
          <p class="essay__dek">{inline(e['dek'])}</p>
          <span class="essay__meta">{minutes(e)} min read</span>
        </li>"""


def node(e):
    """One essay on the series timeline."""
    return f"""<li class="node">
          <span class="node__num">{e['num']:02d}</span>
          <div class="node__text">
            <h2 class="node__title"><a href="/writing/{e['slug']}/">{inline(e['title'])}</a></h2>
            <p class="node__dek">{inline(e['dek'])}</p>
          </div>
          <span class="node__meta">{minutes(e)} min</span>
        </li>"""


# ---------- Pages ----------

def series_page(data):
    intro = "\n".join(f"        <p>{inline(p)}</p>" for p in data["intro"])
    nodes = "\n        ".join(node(e) for e in data["essays"])
    body = f"""  <div class="rail">
  <section class="block series-top" aria-labelledby="series-title">
    <div class="wrap">
      <p class="label">Writing · A 12-part series</p>
      <h1 id="series-title" class="lead">{SERIES}: growing up in a changing world.</h1>
      <p class="prose writing__intro">{inline(data['seo_desc'])}</p>
      <ol class="timeline">
        {nodes}
      </ol>
    </div>
  </section>
  </div>

  <section class="series-about" aria-labelledby="about-series">
    <div class="wrap">
      <h2 class="label label--celadon" id="about-series">About the series</h2>
      <p class="series-about__standfirst">{inline(data['standfirst'])}</p>
      <div class="prose prose--article">
{intro}
      </div>
    </div>
  </section>"""
    schema = S.jsonld(
        {"@type": "CollectionPage", "@id": f"{SITE}/writing/#collection", "url": f"{SITE}/writing/",
         "name": "Growing Up in a Changing World", "description": data["seo_desc"], "inLanguage": "en-GB",
         "isPartOf": {"@id": f"{SITE}/#website"}, "publisher": S.org_ref(), "author": S.founder_person(),
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(data["essays"]), "itemListElement": [
             {"@type": "ListItem", "position": e["num"], "url": f"{SITE}/writing/{e['slug']}/", "name": e["title"]}
             for e in data["essays"]]}},
        S.breadcrumbs(("Writing", "/writing/")))
    return page(data["seo_title"], data["seo_desc"], "/writing/", body, schema=schema)


def essay_page(e, prev, nxt):
    rev = S.REVISED.get(e["slug"])
    updated = f' · Updated <time datetime="{rev}">{S.human_date(rev)}</time>' if rev else ""
    notes = {nid: i + 1 for i, (nid, _) in enumerate(e["defs"])}
    paras = "\n".join(f"        <p>{inline(p, notes)}</p>" for p in e["body"])
    sources = "\n".join(
        f'          <li id="note-{i + 1}">{inline(text)}</li>' for i, (_, text) in enumerate(e["defs"]))
    related = "\n".join(
        f'          <li><a href="{u}">{inline(t)}</a></li>' for t, u in e["related"])
    prev_link = (f'<a class="pager__link" href="/writing/{prev["slug"]}/"><span>← Previous</span>{inline(prev["title"])}</a>'
                 if prev else "<span></span>")
    next_link = (f'<a class="pager__link pager__link--next" href="/writing/{nxt["slug"]}/"><span>Next →</span>{inline(nxt["title"])}</a>'
                 if nxt else "<span></span>")
    body = f"""  <article class="essay-page">
    <header class="essay-head">
      <div class="wrap">
        <p class="label label--celadon"><a href="/writing/">{SERIES}</a> · Essay {e['num']} of 12</p>
        <h1>{inline(e['title'])}</h1>
        <p class="essay-head__dek">{inline(e['dek'])}</p>
        <p class="essay-head__meta">By <a href="/about/#prasanth-nori">{S.FOUNDER['name']}</a> · <time datetime="{S.PUBLISHED}">{S.human_date(S.PUBLISHED)}</time>{updated} · {minutes(e)} min read</p>
      </div>
    </header>

    <div class="wrap">
      <div class="prose prose--article">
{paras}
      </div>

      <aside class="essay-foot">
        <div class="author-card">
          <img src="{S.FOUNDER['photo']}" alt="{S.FOUNDER['name']}" width="800" height="1000" loading="lazy">
          <div>
            <p class="author-card__name"><a href="/about/#prasanth-nori">{S.FOUNDER['name']}</a></p>
            <p class="author-card__bio">Founder of Youthful Futures and author of <a href="/writing/">Growing Up in a Changing World</a>. Head of Field Projects at Anandi School; formerly Head of Research at Wayground and Outreach and Engagement Manager at the Scratch Foundation. Harvard Graduate School of Education (Ed.M.).</p>
          </div>
        </div>

        <details class="sources" open>
          <summary>Sources and notes</summary>
          <ol>
{sources}
          </ol>
        </details>

        <div class="related">
          <h2>Related reading</h2>
          <ul>
{related}
          </ul>
        </div>

        <nav class="pager" aria-label="Series">
          {prev_link}
          {next_link}
        </nav>
        <p class="essay-foot__all"><a href="/writing/">All 12 essays in the series</a></p>
      </aside>
    </div>
  </article>"""
    url = f"{SITE}/writing/{e['slug']}/"
    schema = S.jsonld(
        {"@type": "Article", "@id": f"{url}#article", "mainEntityOfPage": url,
         "headline": e["title"], "description": e["description"], "inLanguage": "en-GB",
         "image": f"{SITE}/assets/img/04-First-post-1200x627.png",
         "wordCount": sum(len(p.split()) for p in e["body"]), "keywords": ", ".join(e["tags"]),
         "datePublished": S.PUBLISHED, "dateModified": S.REVISED.get(e["slug"], S.UPDATED),
         "author": S.founder_person(), "publisher": S.org_ref(),
         "isPartOf": {"@id": f"{SITE}/writing/#collection"}, "position": e["num"]},
        S.breadcrumbs(("Writing", "/writing/"), (e["title"], f"/writing/{e['slug']}/")))
    return page(e["seo_title"], e["description"], f"/writing/{e['slug']}/", body, og_type="article", schema=schema)


def build():
    data = parse()
    out = ROOT / "writing"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(series_page(data))
    es = data["essays"]
    for i, e in enumerate(es):
        d = out / e["slug"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(essay_page(e, es[i - 1] if i else None, es[i + 1] if i + 1 < len(es) else None))

    print(f"writing/ built: series page + {len(es)} essays")
    return data


if __name__ == "__main__":
    build()
