#!/usr/bin/env python3
"""Link check for the E2M Lab site.

Run from anywhere:  python tools/check_links.py

Checks, in every *.html at the folder root and in css/style.css:
  - every relative href / src / poster / data-full / srcset / og:image
    points to a file that exists, with the exact letter case (GitHub Pages
    is case-sensitive, Windows is not);
  - every #anchor matches an id in the target page;
  - every url() in the CSS resolves.
The two PDFs listed in KNOWN_MISSING are reported as warnings, not errors.

Exit status: 0 clean (warnings allowed), 1 broken links found.
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWN_MISSING = {
    "papers/2022-physical-review-applied-flows-in-straws.pdf",
    "papers/2026-ichthyology-herpetology-fin-rays.pdf",
}
URL_ATTRS = ("href", "src", "poster", "data-full")
SKIP_SCHEMES = ("http:", "https:", "mailto:", "tel:", "javascript:", "data:", "//")


def exact_paths():
    """Set of every file path under ROOT (posix, relative) with real case."""
    out = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git",)]
        for f in filenames:
            rel = os.path.relpath(os.path.join(dirpath, f), ROOT)
            out.add(rel.replace(os.sep, "/"))
    return out


class Collector(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.refs = []   # (line, attr, value)
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if a.get("id"):
            self.ids.add(a["id"])
        for attr in URL_ATTRS:
            if a.get(attr):
                self.refs.append((line, attr, a[attr]))
        if a.get("srcset"):
            for cand in a["srcset"].split(","):
                url = cand.strip().split()[0]
                self.refs.append((line, "srcset", url))
        if tag == "meta" and a.get("content"):
            key = (a.get("property") or a.get("name") or "").lower()
            if key.endswith(":image") or key.endswith("image:src"):
                self.refs.append((line, "content", a["content"]))
        if a.get("style") and "url(" in a["style"]:
            for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", a["style"]):
                self.refs.append((line, "style", m.group(1)))

    handle_startendtag = handle_starttag


def is_external(value):
    v = value.strip().lower()
    return v.startswith(SKIP_SCHEMES) or v == ""


def resolve(base_dir, value):
    """Return (rel_path or None, fragment) for a relative reference."""
    parts = urlsplit(value.strip())
    path = unquote(parts.path)
    if path == "":
        return None, parts.fragment
    rel = os.path.normpath(os.path.join(base_dir, path)).replace(os.sep, "/")
    if rel.startswith("./"):
        rel = rel[2:]
    return rel, parts.fragment


def main():
    files = exact_paths()
    pages = sorted(f for f in os.listdir(ROOT) if f.endswith(".html"))
    collectors = {}
    for page in pages:
        with open(os.path.join(ROOT, page), encoding="utf-8") as fh:
            c = Collector(page)
            c.feed(fh.read())
            collectors[page] = c

    errors, warnings, external = [], [], 0
    checked = 0

    def check(where, value, base_dir, same_page_ids):
        nonlocal external, checked
        if is_external(value):
            external += 1
            return
        checked += 1
        rel, frag = resolve(base_dir, value)
        target_ids = same_page_ids
        if rel is not None:
            if rel not in files:
                if rel in KNOWN_MISSING:
                    warnings.append(f"{where}: known missing file {rel}")
                elif rel.lower() in {f.lower() for f in files}:
                    errors.append(f"{where}: case mismatch for {rel}")
                else:
                    errors.append(f"{where}: missing file {rel}")
                return
            if rel in collectors:
                target_ids = collectors[rel].ids
            elif frag:
                errors.append(f"{where}: anchor #{frag} on non-HTML target {rel}")
                return
        if frag and frag not in target_ids:
            errors.append(f"{where}: no id '{frag}' in {rel or 'this page'}")

    for page, c in collectors.items():
        for line, attr, value in c.refs:
            check(f"{page}:{line} {attr}", value, "", c.ids)

    css_rel = "css/style.css"
    css_path = os.path.join(ROOT, css_rel)
    if os.path.exists(css_path):
        with open(css_path, encoding="utf-8") as fh:
            for n, text in enumerate(fh, 1):
                for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", text):
                    check(f"{css_rel}:{n} url()", m.group(1), "css", set())

    # duplicate ids inside a page
    for page in pages:
        with open(os.path.join(ROOT, page), encoding="utf-8") as fh:
            ids = re.findall(r'\sid="([^"]+)"', fh.read())
        for dup in sorted({i for i in ids if ids.count(i) > 1}):
            errors.append(f"{page}: duplicate id '{dup}'")

    print(f"{len(pages)} pages, {checked} relative references checked, "
          f"{external} external links skipped")
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        print(f"\n{len(errors)} broken link(s)")
        return 1
    print("\nlink check clean" + (f" ({len(warnings)} known-missing warning(s))" if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
