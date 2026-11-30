"""Check internal page, asset and fragment links in a built Ocelot website."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

CANONICAL_URL = "https://www.ocelot-collab.com/"
SITE_HOSTS = {"ocelot-collab.com", "www.ocelot-collab.com"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = set()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.targets.add(attrs["id"])
        if tag == "a" and attrs.get("name"):
            self.targets.add(attrs["name"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.add(attrs[key])


def check_links(build):
    pages = {}
    for source in sorted(build.rglob("*.html")):
        route = "/" + source.relative_to(build).as_posix()
        if source.name == "index.html":
            route = route.removesuffix("index.html")
        page = Page()
        page.feed(source.read_text(encoding="utf-8"))
        pages[route] = page

    if "/" not in pages:
        raise SystemExit(f"Missing {build / 'index.html'}. Run npm run build first.")

    errors = set()
    for route, page in pages.items():
        base = urljoin(CANONICAL_URL, route)
        for link in page.links:
            url = urlsplit(urljoin(base, link))
            if url.scheme not in {"https", "http"} or url.hostname not in SITE_HOSTS:
                continue
            path = unquote(url.path)
            destination = pages.get(path) or pages.get(path.rstrip("/") + "/")
            if destination is None:
                if not (build / path.lstrip("/")).is_file():
                    errors.add((route, link))
            elif url.fragment and unquote(url.fragment) not in destination.targets:
                errors.add((route, link))

    for route, link in sorted(errors):
        print(f"{route} -> {link}")
    print(f"Checked {len(pages)} HTML files. Missing internal targets: {len(errors)}")
    return bool(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="Docusaurus output directory")
    raise SystemExit(check_links(parser.parse_args().build))
