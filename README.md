# Portfolio site

Static HTML, CSS and vanilla JavaScript. No build step, no dependencies, no trackers.
Fonts (Inter, JetBrains Mono; SIL Open Font License) are self-hosted in `assets/fonts/`.

## Preview locally

```bash
cd portfolio-site
python -m http.server 8000      # or: uv run python -m http.server 8000
# open http://127.0.0.1:8000
```

Add `?autorun` to the home URL to start the hero demo automatically (used for screenshots).

## Deploy to GitHub Pages

1. Create a repo named `captof-omuamua.github.io` (user site) or any repo (project site).
2. Put the contents of this folder at the repo root. Leave out `_shots/` and `_tools/` (they are
   QA output and a helper script; the `.gitignore` already excludes `_shots/`).
3. Settings, Pages, Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. All paths are relative, so it also works under a project-site sub-path.

## Where to edit

| What | Where |
|---|---|
| Profile links (Upwork, Freelancer, GitHub, Fiverr) | `LINKS` constant at the top of `assets/js/site.js`. Fiverr is marked `// verify URL`. The hrefs in the HTML are fallbacks for no-JS. |
| Home page copy, services, process, about | `index.html` |
| Case-study pages | `_tools/build_cases.py` (content in the `CASES` list), then `python _tools/build_cases.py` rewrites `case/*.html` |
| Colours, type, spacing | CSS variables at the top of `assets/css/site.css` |
| Hero demo rows and rules | `RAW` array and `plan()` in `assets/js/site.js` |
| Images | `assets/img/*.webp` (converted from the project screenshots, max 1600 px wide) |

## Content rules

Every number comes from the matching project README. No email or phone number is published.
Turnaround times in the services section are my own estimates, not README figures.
