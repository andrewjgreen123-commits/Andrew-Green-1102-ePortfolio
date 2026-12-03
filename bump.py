#!/usr/bin/env python3
"""
bump.py - cache-busting version bumper for static sites (e.g. GitHub Pages).

Put this in the repo root and run:   python bump.py

What it does:
  1. Finds every ?v=... query string in .html/.css/.js files.
  2. Replaces them all with a fresh timestamp version.
  3. Adds ?v=... to local asset links (pdf, images, css, js, ico) in .html
     files that don't have one yet, so they get busted too.

Options:
  --dry-run     show what would change without writing anything
  --version X   use a specific version string instead of a timestamp
  --no-add      only replace existing versions; don't add to bare links
"""
import argparse
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCAN_EXT = {".html", ".css", ".js"}
SKIP_DIRS = {".git", "node_modules", ".github", "__pycache__"}

# Matches an existing ?v=value, but ONLY directly after a local asset extension,
# so external links like youtube.com/watch?v=ID are never touched.
EXTS = r"pdf|png|jpe?g|gif|webp|svg|css|js|ico"
VERSION_RE = re.compile(rf"(\.(?:{EXTS}))\?v=([0-9A-Za-z._-]+)", re.IGNORECASE)

# Local asset references with no query string yet, e.g. href="assets/pdfs/a.pdf"
# or src="assets/pdfs/a.pdf#view=FitH". Skips http(s), //, #anchors, mailto.
BARE_ASSET_RE = re.compile(
    r'(?P<attr>\b(?:href|src)=")'
    r'(?P<path>(?!https?:|//|#|mailto:|data:)[^"?#]+\.(?:pdf|png|jpe?g|gif|webp|svg|css|js|ico))'
    r'(?P<frag>#[^"]*)?"',
    re.IGNORECASE,
)


def find_files():
    for p in ROOT.rglob("*"):
        if p.is_file() and p.suffix.lower() in SCAN_EXT:
            if not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
                yield p


def main():
    ap = argparse.ArgumentParser(description="Bump ?v= cache-busting versions.")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--version", help="custom version string")
    ap.add_argument("--no-add", action="store_true")
    args = ap.parse_args()

    new = args.version or datetime.now().strftime("%Y%m%d%H%M")
    if not re.fullmatch(r"[0-9A-Za-z._-]+", new):
        sys.exit("Version may only contain letters, numbers, . _ -")

    old_versions = Counter()
    replaced = added = 0
    changed_files = []

    for path in find_files():
        text = path.read_text(encoding="utf-8")
        original = text

        for _, ver in VERSION_RE.findall(text):
            old_versions[ver] += 1
        text, n = VERSION_RE.subn(lambda m: f"{m.group(1)}?v={new}", text)
        replaced += n

        if not args.no_add and path.suffix.lower() == ".html":
            def add(m):
                return f'{m["attr"]}{m["path"]}?v={new}{m["frag"] or ""}"'
            text, n = BARE_ASSET_RE.subn(add, text)
            added += n

        if text != original:
            changed_files.append(path.relative_to(ROOT))
            if not args.dry_run:
                path.write_text(text, encoding="utf-8", newline="")

    print("Previous version(s) found:")
    if old_versions:
        for v, c in old_versions.most_common():
            print(f"  {v}  ({c} uses)")
    else:
        print("  none")
    if len(old_versions) > 1:
        print("  ! More than one version was in use (now unified).")

    verb = "Would update" if args.dry_run else "Updated"
    print(f"\nNew version: {new}")
    print(f"{verb} {replaced} existing and added {added} new ?v= tags "
          f"across {len(changed_files)} file(s):")
    for f in changed_files:
        print(f"  {f}")

    if not args.dry_run and changed_files:
        print("\nNext: git add -A && git commit -m \"Bump asset version\" && git push")


if __name__ == "__main__":
    main()
