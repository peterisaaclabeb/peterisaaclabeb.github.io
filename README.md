# peterisaaclabeb.github.io

Personal portfolio of Peter Isaac, a software engineer offering freelance payments, backend, full-stack, and AI automation work.

Live at https://peterisaac.dev

Plain HTML, CSS, and JavaScript served by GitHub Pages, with no build step.

## Site-wide details

Your name, domain, public email, LinkedIn and GitHub links, and the GoatCounter code live in one
file, `site.json`. Change a value there and run `py scripts/build.py`: every page, the feed, sitemap,
robots.txt and CNAME pick it up. Share images read it too, but only change when they are redrawn
(`py scripts/og-image.py ...`).

The home page and blog list are generated as well, from `templates/home.html` and `templates/blog.html`;
the feed from `templates/feed.xml`. Edit the templates, not `index.html`, `blog/index.html` or `feed.xml`.

## Blog

Every post is one source file, `posts/<slug>.post`: a few `key: value` lines at the top (title,
description, date, draft, read time, closing line), then the post's own content (contents list and
article). Everything shared (head, header, draft banner, series box, AI note, author box, footer)
lives once in `templates/post.html`. `scripts/build.py` combines them into `blog/<slug>/index.html`,
and rebuilds the blog list, `feed.xml` and `sitemap.xml`. Don't edit the generated pages by hand.

Shared styles are in `blog.css`, copy buttons, email links and the contents sidebar in `blog.js`,
and the light/dark toggle in `theme.js`.

### Writing a new post

```powershell
py scripts/build.py new outbox-pattern "The outbox pattern, explained" "One sentence that sells the post."
```

This creates `posts/<slug>.post` (a draft) and a share image at `assets/og/<slug>.png`.
To remake the image after changing the title: `py scripts/og-image.py <slug> "<title>" "<subtitle>"`.
In a series post, put `<!-- series -->` where the series box should go; the series list is in `scripts/build.py`.

Build and preview:

```powershell
py scripts/build.py
py -m http.server 4173 --bind 127.0.0.1
```

Then open http://localhost:4173/blog/. Drafts are built too, but `blog/.gitignore` keeps their pages
out of git, so they never go live.

### Publishing a post

```powershell
py scripts/build.py publish <slug>
```

This marks the post as published today and rebuilds everything: the post loses its draft banner and
noindex, appears in the blog list, feed and sitemap, and links to it from other live posts turn on.
Commit, push to `master`, then request indexing for the URL in Google Search Console.
