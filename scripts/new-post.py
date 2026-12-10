"""Start a new draft blog post from templates/post.html.

Usage (from the repo root):
    py scripts/new-post.py <slug> "<title>" "<one-sentence description>"

Creates blog/<slug>/index.html (a noindex draft) and assets/og/<slug>.png,
then prints the remaining steps. The post is not listed anywhere until you
add it to blog/index.html, feed.xml and sitemap.xml when publishing.
"""
import datetime
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    slug, title, description = sys.argv[1:]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        sys.exit("slug must be lowercase words joined by hyphens, e.g. outbox-pattern")

    out_dir = os.path.join(ROOT, "blog", slug)
    out = os.path.join(out_dir, "index.html")
    if os.path.exists(out):
        sys.exit(out + " already exists")

    today = datetime.date.today()
    values = {
        "{{SLUG}}": slug,
        "{{TITLE}}": html.escape(title, quote=True),
        "{{TITLE_PLAIN}}": html.escape(title.replace('"', ""), quote=True),
        "{{TITLE_JSON}}": json.dumps(title)[1:-1],
        "{{DESCRIPTION}}": html.escape(description, quote=True),
        "{{DESCRIPTION_JSON}}": json.dumps(description)[1:-1],
        "{{DATE_ISO}}": today.isoformat(),
        "{{DATE_HUMAN}}": today.strftime("%b %d, %Y").replace(" 0", " "),
    }
    with open(os.path.join(ROOT, "templates", "post.html"), encoding="utf-8") as f:
        page = f.read()
    page = page.replace("  <!-- Blog post template. Don't edit posts here: run `py scripts/new-post.py <slug> \"<title>\" \"<description>\"`. -->\n", "")
    for k, v in values.items():
        page = page.replace(k, v)

    os.makedirs(out_dir)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print("created", os.path.relpath(out, ROOT))

    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "og-image.py"), slug, title, description], check=True)

    print("""
Next:
  1. Write the post in blog/{0}/index.html (update the contents list and read time).
  2. Preview: py -m http.server 4173  ->  http://localhost:4173/blog/{0}/
  3. To publish, follow "Publishing a post" in README.md.""".format(slug))


if __name__ == "__main__":
    main()
