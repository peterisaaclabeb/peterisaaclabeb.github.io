# peterisaaclabeb.github.io

Personal portfolio of Peter Isaac, a software engineer offering freelance payments, backend, full-stack, and AI automation work.

Live at https://peterisaaclabeb.github.io

Plain HTML, CSS, and JavaScript served by GitHub Pages, with no build step.

## Blog

Posts live in `blog/<slug>/index.html` and are listed in `blog/index.html`. Shared post styles are in `blog.css`.

A draft post has a `noindex, nofollow` robots tag, a draft banner, and a `draft` badge, and it isn't in `sitemap.xml`.
Drafts stay on a branch until they're reviewed. To publish one:

1. Remove the draft banner and both `draft` badges (post page and blog index).
2. Change the robots meta to `index, follow` and set the publish date.
3. Add the post URL (and `/blog/` if it's the first post) to `sitemap.xml`.
4. Merge to `master`.

Preview locally with `py -m http.server 4173`, then open http://localhost:4173.
