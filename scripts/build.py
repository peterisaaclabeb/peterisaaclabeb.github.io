"""Build the blog from posts/*.post and templates/post.html.

Usage (from the repo root):
    py scripts/build.py                                  build every page, the blog list, feed.xml and sitemap.xml
    py scripts/build.py new <slug> "<title>" "<description>"   start a new draft (and its share image)
    py scripts/build.py publish <slug>                   mark a draft as published today, then build

Each post is one file, posts/<slug>.post: a few "key: value" lines between "---" lines, then the
post's own content (contents list + article). Everything shared (head, header, draft banner,
series box, AI note, author box, footer) lives in templates/post.html, so a change there
reaches every post on the next build.

Fields: title (HTML), description, date (YYYY-MM-DD), draft (true/false), read (minutes),
cta (HTML). Optional: lede (HTML), og_description, card, subject, image_alt, updated,
feed_date, feed_description.

Drafts are built too, for local preview, but blog/.gitignore keeps their pages out of git,
so they never go live. In a published post, links to drafts become plain text
("coming soon" when the text names a part of the series).
"""
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
from email.utils import format_datetime, parsedate_to_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://peterisaaclabeb.github.io"
POSTS = os.path.join(ROOT, "posts")

SERIES_NAME = "programming languages"
SERIES = [  # slug, label in the series box
    ("languages-are-answers", "Every language is an answer to a complaint"),
    ("language-concepts", "The ideas that shape every language"),
    ("syntax-vs-semantics", "Syntax is the easy part"),
    ("type-systems", "Type systems"),
    ("how-code-runs", "How your code actually runs"),
    ("memory-management", "Memory management"),
    ("garbage-collection", "Garbage collection, up close"),
    ("concurrency-models", "Concurrency models"),
    ("error-handling", "Error handling"),
    ("choosing-a-language", "How to choose a language"),
]
SERIES_SLUGS = [s for s, _ in SERIES]
FIELD_ORDER = ["title", "description", "date", "draft", "read", "lede", "og_description", "card",
               "cta", "subject", "image_alt", "updated", "feed_date", "feed_description"]
DEFAULT_CTA = "Working on something like this? I help teams design and review backend and payment systems."


# ---------- reading and writing ----------

def path(*p):
    return os.path.join(ROOT, *p)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def load_post(slug):
    src = read(os.path.join(POSTS, slug + ".post"))
    m = re.match(r"---\n(.*?)\n---\n", src, re.S)
    if not m:
        sys.exit(f"posts/{slug}.post: missing the --- header")
    meta = {}
    for line in m.group(1).splitlines():
        if line.strip():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    meta["slug"] = slug
    meta["draft"] = meta.get("draft", "true").lower() == "true"
    meta["body"] = src[m.end():]
    for k in ("title", "description", "date"):
        if not meta.get(k):
            sys.exit(f"posts/{slug}.post: '{k}' is required")
    return meta


def save_post(p):
    lines = ["---"]
    for k in FIELD_ORDER:
        if k in p and p[k] not in (None, ""):
            v = p[k]
            lines.append(f"{k}: {str(v).lower() if isinstance(v, bool) else v}")
    lines.append("---")
    write(os.path.join(POSTS, p["slug"] + ".post"), "\n".join(lines) + "\n" + p["body"])


def all_posts():
    return [load_post(f[:-5]) for f in sorted(os.listdir(POSTS)) if f.endswith(".post")]


# ---------- helpers ----------

def plain(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h))


def attr(text):
    return html.escape(text, quote=True)


def human(date):
    d = dt.date.fromisoformat(date)
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def read_minutes(p):
    if p.get("read"):
        return p["read"]
    text = plain(re.sub(r"<svg.*?</svg>", "", p["body"], flags=re.S))
    return str(max(1, round(len(text.split()) / 220)))


def feed_date(p):
    if p.get("feed_date"):
        return p["feed_date"]
    d = dt.date.fromisoformat(p["date"])
    return format_datetime(dt.datetime(d.year, d.month, d.day, 12, tzinfo=dt.timezone(dt.timedelta(hours=2))))


def soon(text):
    if not re.search(r"\bpart \d", text, re.I):
        return text
    end = "." if text.endswith(".") else ""
    return text[:len(text) - len(end)] + " (coming soon)" + end


def series_box(slug, live, is_draft):
    items = []
    for s, label in SERIES:
        if s == slug:
            items.append(f"            <li><strong>{label}</strong> (you are here)</li>")
        elif s in live or is_draft:
            items.append(f'            <li><a href="../{s}/">{label}</a></li>')
        else:
            items.append(f'            <li>{label} <span class="soon">(coming soon)</span></li>')
    return (f'        <aside class="callout series" aria-label="Series: {SERIES_NAME}">\n'
            f"          <p><strong>Series: {SERIES_NAME}</strong></p>\n"
            "          <ol>\n" + "\n".join(items) + "\n          </ol>\n        </aside>\n")


# ---------- rendering ----------

def render_post(p, layout, live, drafts):
    slug, draft = p["slug"], p["draft"]
    body = p["body"]
    if "<!-- series -->" in body:
        body = re.sub(r"[ \t]*<!-- series -->\n?", lambda m: series_box(slug, live, draft), body, count=1)
    if not draft:  # links to unpublished posts become plain text
        body = re.sub(r'<a href="\.\./([a-z0-9-]+)/[^"]*">(.*?)</a>',
                      lambda m: soon(m.group(2)) if m.group(1) in drafts else m.group(0), body)
    title_plain = plain(p["title"])
    og_desc = p.get("og_description") or p["description"]
    values = {
        "SLUG": slug,
        "TITLE_HTML": p["title"],
        "TITLE_ATTR": attr(title_plain),
        "TITLE_JSON": json.dumps(title_plain, ensure_ascii=False)[1:-1],
        "DESCRIPTION_ATTR": attr(p["description"]),
        "OG_DESCRIPTION_ATTR": attr(og_desc),
        "OG_DESCRIPTION_JSON": json.dumps(og_desc, ensure_ascii=False)[1:-1],
        "IMAGE_ALT_ATTR": attr(p.get("image_alt") or f"{title_plain}, by Peter Isaac"),
        "LEDE": p.get("lede") or html.escape(p["description"], quote=True),
        "DATE_ISO": p["date"],
        "DATE_HUMAN": human(p["date"]),
        "READ": read_minutes(p),
        "ROBOTS": "noindex, nofollow" if draft else "index, follow, max-image-preview:large",
        "DRAFT_BANNER": ('      <p class="draft-banner" role="note"><strong>Draft.</strong> Not published yet: '
                         "hidden from search engines and not linked from the live site.</p>\n" if draft else ""),
        "BADGE": '          <span class="badge draft">draft</span>\n' if draft else "",
        "SUBJECT_ATTR": attr(p.get("subject") or title_plain.replace('"', "")),
        "CTA": p.get("cta") or DEFAULT_CTA,
        "BODY": body,
    }
    out = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values[m.group(1)], layout)
    left = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if left:
        sys.exit(f"{slug}: unfilled placeholders {left}")
    return out


def post_card(p):
    return f"""        <li>
          <a class="post-card" href="{p['slug']}/">
            <p class="post-meta">
              <time datetime="{p['date']}">{human(p['date'])}</time>
              <span>{read_minutes(p)} min read</span>
            </p>
            <h2>{p['title']}</h2>
            <p>{html.escape(p.get('card') or p['description'], quote=False)}</p>
            <span class="more" aria-hidden="true">read <span class="arrow">&rarr;</span></span>
          </a>
        </li>
"""


def feed_item(p):
    url = f"{SITE}/blog/{p['slug']}/"
    desc = p.get("feed_description") or p["description"]
    if not p.get("feed_description") and p["slug"] in SERIES_SLUGS:
        desc += f" Part {SERIES_SLUGS.index(p['slug']) + 1} of a series on {SERIES_NAME}."
    return f"""    <item>
      <title>{html.escape(plain(p['title']), quote=False)}</title>
      <link>{url}</link>
      <guid isPermaLink="true">{url}</guid>
      <pubDate>{feed_date(p)}</pubDate>
      <description>{html.escape(desc, quote=False)}</description>
    </item>
"""


def build():
    layout = read(path("templates", "post.html"))
    posts = all_posts()
    live = {p["slug"] for p in posts if not p["draft"]}
    drafts = {p["slug"] for p in posts if p["draft"]}
    for p in posts:
        write(path("blog", p["slug"], "index.html"), render_post(p, layout, live, drafts))
        print(("draft     " if p["draft"] else "published ") + p["slug"])

    published = sorted((p for p in posts if not p["draft"]),
                       key=lambda p: (p["date"], parsedate_to_datetime(feed_date(p))), reverse=True)

    # blog list
    idx = read(path("blog", "index.html"))
    idx = re.sub(r'(      <ul class="post-list">\n).*?(      </ul>)',
                 lambda m: m.group(1) + "".join(post_card(p) for p in published) + m.group(2), idx, count=1, flags=re.S)
    write(path("blog", "index.html"), idx)

    # feed
    feed = read(path("feed.xml"))
    feed = re.sub(r"(    <!-- Newest first\. .*?-->\n).*?(  </channel>)",
                  lambda m: m.group(1) + "".join(feed_item(p) for p in published) + m.group(2), feed, count=1, flags=re.S)
    if published:
        newest = max(published, key=lambda p: parsedate_to_datetime(feed_date(p)))
        feed = re.sub(r"<lastBuildDate>.*?</lastBuildDate>", f"<lastBuildDate>{feed_date(newest)}</lastBuildDate>", feed)
    write(path("feed.xml"), feed)

    # sitemap: keep the home page entry, rebuild the blog entries
    sm = read(path("sitemap.xml"))
    home = re.search(r"  <url>\n    <loc>%s/</loc>.*?</url>\n" % re.escape(SITE), sm, re.S).group(0)
    blog_mod = max([p.get("updated") or p["date"] for p in published] or [dt.date.today().isoformat()])
    urls = [home, f"  <url>\n    <loc>{SITE}/blog/</loc>\n    <lastmod>{blog_mod}</lastmod>\n  </url>\n"]
    for p in sorted(published, key=lambda p: (p["date"], parsedate_to_datetime(feed_date(p)))):
        urls.append(f"  <url>\n    <loc>{SITE}/blog/{p['slug']}/</loc>\n    <lastmod>{p.get('updated') or p['date']}</lastmod>\n  </url>\n")
    write(path("sitemap.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(urls) + "</urlset>\n")

    # draft pages are for local preview only
    write(path("blog", ".gitignore"), "# Generated by scripts/build.py: draft pages are built for local preview only.\n"
          + "".join(f"/{s}/\n" for s in sorted(drafts)))
    print(f"{len(live)} published, {len(drafts)} drafts")


# ---------- commands ----------

def new(slug, title, description):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        sys.exit("slug must be lowercase words joined by hyphens, e.g. outbox-pattern")
    if os.path.exists(os.path.join(POSTS, slug + ".post")):
        sys.exit(f"posts/{slug}.post already exists")
    body = """      <nav class="toc" aria-labelledby="toc-title">
        <h2 id="toc-title"><span class="ps" aria-hidden="true">$</span>contents</h2>
        <ol>
          <li><a href="#section-one">First section</a></li>
          <li><a href="#closing">Last thought</a></li>
        </ol>
      </nav>

      <div class="article">
        <p>Opening paragraph: the hook.</p>

        <h2 id="section-one">First section</h2>
        <p>Write here.</p>

        <h2 id="closing">Last thought</h2>
        <p>Wrap up.</p>
      </div>

"""
    save_post({"slug": slug, "title": html.escape(title, quote=False), "description": description,
               "date": dt.date.today().isoformat(), "draft": True, "cta": DEFAULT_CTA, "body": body})
    subprocess.run([sys.executable, path("scripts", "og-image.py"), slug, title, description], check=True)
    print(f"Created posts/{slug}.post and assets/og/{slug}.png. Write the post, then: py scripts/build.py")


def publish(slug):
    p = load_post(slug)
    if not p["draft"]:
        sys.exit(f"{slug} is already published")
    now = dt.datetime.now().astimezone().replace(microsecond=0)
    p.update(draft=False, date=now.date().isoformat(), feed_date=format_datetime(now))
    save_post(p)
    print(f"Published {slug} ({p['date']}).")
    build()


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        build()
    elif a[0] == "new" and len(a) == 4:
        new(*a[1:])
    elif a[0] == "publish" and len(a) == 2:
        publish(a[1])
    else:
        sys.exit(__doc__)
