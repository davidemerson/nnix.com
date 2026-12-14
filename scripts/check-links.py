#!/usr/bin/env python3
"""Fail if any page in the built site links to a file on nnix.com that isn't there.

Usage: python3 scripts/check-links.py [public] [https://nnix.com]

Checks every href, src and srcset in public/**/*.html that points at the site
itself (absolute, root-relative or relative). A link resolves when the file
exists in the build; a path ending in / needs its index.html. A directory
linked without its trailing slash also fails, because the live site answers
it with a redirect. External links are not checked.
"""
import os
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

PUBLIC = sys.argv[1] if len(sys.argv) > 1 else "public"
BASE = (sys.argv[2] if len(sys.argv) > 2 else "https://nnix.com").rstrip("/")
HOST = urlsplit(BASE).netloc


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if not value:
                continue
            if name in ("href", "src"):
                self.urls.append(value)
            elif name == "srcset":
                self.urls += [c.strip().split()[0] for c in value.split(",") if c.strip()]


def page_url(path):
    rel = os.path.relpath(path, PUBLIC).replace(os.sep, "/")
    if rel == "index.html":
        return BASE + "/"
    if rel.endswith("/index.html"):
        return BASE + "/" + rel[: -len("index.html")]
    return BASE + "/" + rel


def target(url):
    """The file a site URL needs, or a reason it can't resolve."""
    parts = urlsplit(url)
    path = unquote(parts.path) or "/"
    local = os.path.join(PUBLIC, path.lstrip("/"))
    if path.endswith("/"):
        return None if os.path.isfile(os.path.join(local, "index.html")) else "missing"
    if os.path.isdir(local):
        return "directory without trailing slash"
    return None if os.path.isfile(local) else "missing"


def main():
    bad, checked = [], 0
    for root, _, files in os.walk(PUBLIC):
        for name in files:
            if not name.endswith(".html"):
                continue
            path = os.path.join(root, name)
            parser = Links()
            with open(path, encoding="utf-8") as f:
                parser.feed(f.read())
            here = page_url(path)
            for raw in parser.urls:
                if raw.startswith(("#", "mailto:", "tel:", "data:", "javascript:")):
                    continue
                url = urljoin(here, raw)
                if urlsplit(url).netloc != HOST:
                    continue
                checked += 1
                why = target(url)
                if why:
                    bad.append((here, raw, why))
    for here, raw, why in sorted(set(bad)):
        print(f"{here}: {raw} ({why})")
    print(f"check-links: {checked} links to {HOST} checked, {len(set(bad))} broken")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
