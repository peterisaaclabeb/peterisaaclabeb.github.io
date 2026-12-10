# peterisaaclabeb.github.io

Personal portfolio of Peter Isaac, a software engineer offering freelance payments, backend, full-stack, and AI automation work.

Live at https://peterisaaclabeb.github.io

Plain HTML, CSS, and JavaScript served by GitHub Pages, with no build step.

## Blog

Posts live in `blog/<slug>/index.html` and are listed in `blog/index.html`. Shared styles are in `blog.css`,
copy buttons and email links in `blog.js`, and the light/dark toggle in `theme.js` (used by every page).

### Writing a new post

```powershell
py scripts/new-post.py outbox-pattern "The outbox pattern, explained" "One sentence that sells the post."
```

This creates a draft at `blog/<slug>/index.html` from `templates/post.html` (noindex, draft banner and badge)
and a share image at `assets/og/<slug>.png`. To remake the image after changing the title:
`py scripts/og-image.py <slug> "<title>" "<subtitle>"`.

Preview with `py -m http.server 4173`, then open http://localhost:4173.

### Publishing a post

1. Remove the draft banner and `draft` badge, and change the robots meta to `index, follow, max-image-preview:large`.
2. Set the date and read time, and make sure the contents list matches the `<h2>` ids.
3. Add the post to the top of the list in `blog/index.html`.
4. Add an `<item>` to `feed.xml` and update its `lastBuildDate`.
5. Add the post URL to `sitemap.xml`.
6. Merge to `master`, then request indexing for the URL in Google Search Console.
