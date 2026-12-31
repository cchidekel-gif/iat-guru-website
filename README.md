# Integration & Test Guru website

The public site for integrationandtest.guru, served by GitHub Pages.

## How it's built
- Edit pages in `src/pages`, blog posts in `src/blog`, and the web versions of the articles in `src/articles`.
- Run `python3 tools/build.py` from this folder. It writes the finished pages (`index.html`, `about.html`, `blog/`, `articles/` and so on) that GitHub Pages serves.
- Never edit the generated pages directly: the next build overwrites them.
- `css/site.css` styles every page. Article pages also load `articles/article-components.css`.

## Rules
- This repo never holds book text. Only the web versions of published articles live here; the full masters are in the private masters repo.
- Every web article names the master revision it came from (added in Phase 4 of the plan).
- Links to other sites open in a new tab. The build adds `target="_blank" rel="noopener noreferrer"` to every link whose address is not integrationandtest.guru (or the preview address), so write links normally and don't add it by hand.
- The site icon (favicon.ico, favicon.svg, apple-touch-icon.png, icon-192.png, icon-512.png) sits at the site root, and the build adds its links to every page. Logo files are in `images/logo/`.
