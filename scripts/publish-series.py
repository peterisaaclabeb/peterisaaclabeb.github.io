"""Publish parts of the programming-languages series and keep the links between parts right.

Usage (from the repo root, on master):
    py scripts/publish-series.py <slug> [<slug> ...]
    py scripts/publish-series.py            (no slugs: just refresh links in the live parts)

For every part that is live after this run (already in sitemap.xml, plus the slugs given),
the page is rebuilt from its draft branch (post-<slug>), which keeps the full links:
  - draft banner, badge and noindex are removed;
  - the date is kept for parts already live, and set to today for new ones;
  - links to parts that are not live yet become plain text ("coming soon" in the series box).
New parts are also added to blog/index.html, feed.xml and sitemap.xml.
Commit and push yourself afterwards.
"""
import datetime as dt
import html
import os
import re
import subprocess
import sys

SERIES = [
    "languages-are-answers", "language-concepts", "syntax-vs-semantics", "type-systems",
    "how-code-runs", "memory-management", "garbage-collection", "concurrency-models", "error-handling",
    "choosing-a-language",
]
SITE = "https://peterisaaclabeb.github.io"


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


def draft_source(slug):
    return subprocess.run(["git", "show", f"post-{slug}:blog/{slug}/index.html"],
                          capture_output=True, check=True).stdout.decode("utf-8")


def live_date(slug):
    try:
        s = read(f"blog/{slug}/index.html")
    except FileNotFoundError:
        return None
    if 'content="noindex' in s:
        return None
    m = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})"', s)
    return m.group(1) if m else None


def soon(text):
    """Plain text for a link to a part that isn't live; part references get "(coming soon)"."""
    if not re.search(r"part \d", text, re.I):
        return text
    end = "." if text.endswith(".") else ""
    return text[:len(text) - len(end)] + " (coming soon)" + end


def publish_html(s, date, live):
    s = re.sub(r"  <!-- DRAFT:.*?-->\n", "", s)
    s = s.replace('<meta name="robots" content="noindex, nofollow">',
                  '<meta name="robots" content="index, follow, max-image-preview:large">')
    s = re.sub(r'      <p class="draft-banner".*?</p>\n', "", s)
    s = s.replace('          <span class="badge draft">draft</span>\n', "")
    old = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})"', s).group(1)
    d = dt.date.fromisoformat(date)
    s = s.replace(old, date).replace(dt.date.fromisoformat(old).strftime("%b %d, %Y").replace(" 0", " "),
                                     d.strftime("%b %d, %Y").replace(" 0", " "))

    def box(m):
        return re.sub(r'<li><a href="\.\./([a-z0-9-]+)/">([^<]*)</a></li>',
                      lambda x: x.group(0) if x.group(1) in live
                      else f'<li>{x.group(2)} <span class="soon">(coming soon)</span></li>', m.group(0))
    s = re.sub(r'<aside class="callout series".*?</aside>', box, s, flags=re.S)
    s = re.sub(r'<a href="\.\./([a-z0-9-]+)/[^"]*">(.*?)</a>',
               lambda x: x.group(0) if x.group(1) in live or x.group(1) not in SERIES
               else soon(x.group(2)), s)
    for marker in ("draft-banner", "badge draft", "noindex"):
        assert marker not in s, f"draft marker left: {marker}"
    return s


def meta(s):
    title = html.unescape(re.search(r"<title>(.*?) \| ", s).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
    mins = re.search(r"(\d+) min read", s).group(1)
    return title, desc, mins


def add_listing(slug, s, date, part):
    title, desc, mins = meta(s)
    d = dt.date.fromisoformat(date)
    human = d.strftime("%b %d, %Y").replace(" 0", " ")
    e = lambda t: html.escape(t, quote=False).replace("“", "&ldquo;").replace("”", "&rdquo;")
    idx = read("blog/index.html")
    if f'href="{slug}/"' not in idx:
        card = f"""        <li>
          <a class="post-card" href="{slug}/">
            <p class="post-meta">
              <time datetime="{date}">{human}</time>
              <span>{mins} min read</span>
            </p>
            <h2>{e(title)}</h2>
            <p>{e(desc)}</p>
            <span class="more" aria-hidden="true">read <span class="arrow">&rarr;</span></span>
          </a>
        </li>
"""
        idx = idx.replace('      <ul class="post-list">\n', '      <ul class="post-list">\n' + card, 1)
        write("blog/index.html", idx)
    feed = read("feed.xml")
    url = f"{SITE}/blog/{slug}/"
    pub = dt.datetime.now().astimezone().strftime("%a, %d %b %Y %H:%M:%S %z")
    if url not in feed:
        item = f"""    <item>
      <title>{html.escape(title, quote=False)}</title>
      <link>{url}</link>
      <guid isPermaLink="true">{url}</guid>
      <pubDate>{pub}</pubDate>
      <description>{html.escape(desc, quote=False)} Part {part} of a series on programming languages.</description>
    </item>
"""
        feed = feed.replace("    <!-- Newest first. Add an <item> for each new post. -->\n",
                            "    <!-- Newest first. Add an <item> for each new post. -->\n" + item, 1)
        feed = re.sub(r"<lastBuildDate>.*?</lastBuildDate>", f"<lastBuildDate>{pub}</lastBuildDate>", feed)
        write("feed.xml", feed)
    sm = read("sitemap.xml")
    if url not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{date}</lastmod>\n  </url>\n</urlset>")
    sm = re.sub(r"(<loc>%s/blog/</loc>\s*<lastmod>)[^<]*" % re.escape(SITE), r"\g<1>" + date, sm)
    write("sitemap.xml", sm)


def main(new):
    for n in new:
        assert n in SERIES, f"unknown slug {n}"
    today = dt.date.today().isoformat()
    sitemap = read("sitemap.xml")
    live = {s for s in SERIES if f"/blog/{s}/" in sitemap} | set(new)
    for slug in SERIES:
        if slug not in live:
            continue
        date = live_date(slug) or today
        s = publish_html(draft_source(slug), date, live)
        write(f"blog/{slug}/index.html", s)
        if slug in new:
            subprocess.run(["git", "checkout", f"post-{slug}", "--", f"assets/og/{slug}.png"], check=True)
            add_listing(slug, s, date, SERIES.index(slug) + 1)
        print(f"{'published' if slug in new else 'relinked '} {slug} ({date})")


if __name__ == "__main__":
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        sys.exit(__doc__)
    main(sys.argv[1:])
