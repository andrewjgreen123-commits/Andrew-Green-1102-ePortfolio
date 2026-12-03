# Andrew Green — ENC 1102 Portfolio

A static HTML/CSS portfolio designed for GitHub Pages. The pages preserve the existing navy/blue visual style and the content supplied from the Google Sites embeds.

## Files

- `index.html` — portfolio homepage
- `outcome-1.html` through `outcome-6.html` — the six learning outcome pages
- `style.css` — shared styling
- `bump.py` — cache-busting version bumper (see below)
- `assets/site.js` — shared script (navigation, back-to-top button)
- `assets/pdfs/` — artifact PDFs
- `assets/images/` — brochure panel images used on `outcome-6.html`

## PDFs and survey

PDFs live in `assets/pdfs/` and are embedded in the pages with an `<iframe>` plus "Open in new tab" and "Download" links.

The live Google Form is embedded on `outcome-1.html`. If it ever goes down, visitors can expand the backup copy (`google-survey.pdf`) to read or download the PDF version.

The ten secondary sources on `outcome-2.html` are written directly into the HTML and have no PDF.

## Cache busting with `bump.py`

Browsers and GitHub Pages cache CSS, scripts, images, and PDFs, so visitors can keep seeing old versions after you update a file. Every local asset link in the HTML carries a version query string (for example `style.css?v=202612031435`). Changing that string forces browsers to fetch the new file.

`bump.py` updates all of them at once. Put it in the repo root and run:

```
python bump.py
```

It does the following:

1. Finds every `?v=...` query string in `.html`, `.css`, and `.js` files. It only matches versions directly after a local asset extension (pdf, png, jpg, gif, webp, svg, css, js, ico), so external links such as `youtube.com/watch?v=ID` are never touched.
2. Replaces them all with one fresh timestamp version (`YYYYMMDDHHMM`), so every file uses the same version.
3. Adds `?v=...` to local asset links in `.html` files that don't have one yet. Any `#fragment`, such as `#view=FitH` on PDFs, is kept after the version.
4. Prints the previous version(s) it found, the new version, and which files changed. It warns if more than one version was in use.

Options:

- `--dry-run` — show what would change without writing anything
- `--version X` — use a specific version string instead of a timestamp (letters, numbers, `.`, `_`, `-` only)
- `--no-add` — only replace existing versions; don't add them to bare links

It skips `.git`, `node_modules`, `.github`, and `__pycache__`.

Run it whenever you change a PDF, image, stylesheet, or script, then commit and push:

```
python bump.py
git add -A
git commit -m "Bump asset version"
git push
```

## Publish with GitHub Pages

1. Create a GitHub repository (for example, `andrew-green-1102-eportfolio`).
2. Upload the contents of this folder to the repository root. `index.html` must be at the root.
3. In the repository, open **Settings → Pages**.
4. Under **Build and deployment**, choose **Deploy from a branch**.
5. Select the `main` branch and `/ (root)`, then save.
6. Wait for GitHub Pages to finish deploying. The public site URL will be shown in Settings → Pages.

This is a static site; no build command or framework is required.

## Before publishing

- Do not publish private or restricted class materials.
- Check that all external source links are correct before submitting the portfolio.
- Run `python bump.py` after any asset change so visitors don't see cached files.
