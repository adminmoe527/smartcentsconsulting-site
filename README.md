# smartcentsconsulting.com

Static site for Smart Cents Consulting LLC dba Smart Cents Solutions.
No build step, no framework, no third-party requests. Fonts are self-hosted.

## Layout

| Path | Purpose |
| --- | --- |
| `index.html` | The whole site, English |
| `es/index.html` | The whole site, Spanish (generated) |
| `tools/build_es.py` | Builds the Spanish page and holds the translations |
| `assets/css/site.css` | Styles. Palette and type tokens are at the top of the file |
| `assets/js/site.js` | Mobile menu and the MK Files feed renderer |
| `assets/fonts/` | Cormorant Garamond and Inter (SIL Open Font License) |
| `data/mk-files.json` | MK Files feed and social channel links |
| `404.html` | Sends old or mistyped addresses to the home page |
| `sitemap.xml`, `robots.txt` | Tell search engines which pages exist (update `lastmod` in the sitemap after content changes) |
| `CNAME` | Custom domain for GitHub Pages |
| `.github/workflows/pages.yml` | Deploys to GitHub Pages on every push to `main` |

## Languages

English is `index.html`. Spanish is `es/index.html`, served at `/es/`.

The Spanish page is generated, not hand-edited. After any change to `index.html`:

```
python3 tools/build_es.py
```

The translations live in `tools/build_es.py`. The script stops with a list of
problems if English text was changed or added without a matching translation,
so the two pages cannot drift apart unnoticed. To add another language, copy
the script, change the output folder and the translations, and add a link in
the header and a `hreflang` line in the head.

## The MK Files feed

The MK Files section reads `data/mk-files.json`. To publish a post on the site,
add an entry to `files` and push. Newest entries show first; `show` caps the count.

```json
{
  "number": "012",
  "date": "2026-12-05",
  "title": "Plain-language headline of the post",
  "summary": "One short line. Optional.",
  "url": "https://www.linkedin.com/posts/..."
}
```

- `title` is required. `number`, `summary`, and `url` are optional.
- `url` must start with `https://` or the entry renders without a link.
- A channel with `"url": null` is hidden. Fill in the URL to show it.

The posting agent can treat this file as a sixth destination: append the entry,
commit, push. The site updates on the next deploy with no other change.

## Deploy

GitHub Pages, from the workflow in `.github/workflows/pages.yml`.

1. Repo Settings, Pages, Source: **GitHub Actions**.
2. Repo Settings, Pages, Custom domain: `www.smartcentsconsulting.com`.
3. At the DNS host (GoDaddy): `www` CNAME to `<account>.github.io`, and the
   apex `A` records to GitHub Pages (185.199.108.153, 185.199.109.153,
   185.199.110.153, 185.199.111.153).
4. After the certificate issues, turn on **Enforce HTTPS**.

Mail (MX, SPF, DKIM, autodiscover) records are not touched by any of this.
Change only the `www` and apex web records.

## Local preview

```
python3 -m http.server 8080
```

Open http://localhost:8080. The feed needs a server; opening `index.html`
from disk shows the default MK Files row instead.
