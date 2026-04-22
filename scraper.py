#!/usr/bin/env python3
"""Simple website information reader."""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen


class WebsiteInfoParser(HTMLParser):
    """Extracts basic webpage information from HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.meta_description = ""
        self.headings: list[str] = []
        self.links: list[str] = []
        self._in_title = False
        self._in_h1 = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)

        if tag == "title":
            self._in_title = True
        elif tag == "meta" and attr_map.get("name", "").lower() == "description":
            self.meta_description = (attr_map.get("content") or "").strip()
        elif tag == "h1":
            self._in_h1 = True
        elif tag == "a" and attr_map.get("href"):
            self.links.append(attr_map["href"])

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_h1 = False

    def handle_data(self, data: str) -> None:
        content = data.strip()
        if not content:
            return

        if self._in_title:
            self.title += content
        elif self._in_h1:
            self.headings.append(content)


def fetch_html(url: str, timeout: int) -> str:
    request = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; PythonWebsiteInfoReader/1.0)"
        },
    )

    with urlopen(request, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def normalize_links(base_url: str, links: list[str], max_items: int = 10) -> list[str]:
    normalized = [urljoin(base_url, link) for link in links]
    unique_links = list(dict.fromkeys(normalized))
    return unique_links[:max_items]


def analyze_website(url: str, timeout: int) -> dict[str, object]:
    html = fetch_html(url=url, timeout=timeout)
    parser = WebsiteInfoParser()
    parser.feed(html)

    return {
        "url": url,
        "title": parser.title or "(No title found)",
        "meta_description": parser.meta_description or "(No meta description found)",
        "h1_headings": parser.headings,
        "link_count": len(parser.links),
        "sample_links": normalize_links(base_url=url, links=parser.links),
    }


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read basic information from a website")
    parser.add_argument("url", help="Target website URL, e.g. https://example.com")
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="Request timeout in seconds (default: 10)",
    )
    return parser


def main() -> int:
    parser = build_argument_parser()
    args = parser.parse_args()

    try:
        info = analyze_website(url=args.url, timeout=args.timeout)
    except HTTPError as error:
        print(f"Request failed with HTTP status {error.code}: {error.reason}")
        return 1
    except URLError as error:
        print(f"Network error: {error.reason}")
        return 1

    print(f"URL: {info['url']}")
    print(f"Title: {info['title']}")
    print(f"Meta description: {info['meta_description']}")

    headings = info["h1_headings"]
    print(f"H1 headings ({len(headings)}):")
    if headings:
        for heading in headings:
            print(f"  - {heading}")
    else:
        print("  (No h1 headings found)")

    print(f"Total links: {info['link_count']}")
    print("Sample links:")
    for link in info["sample_links"]:
        print(f"  - {link}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
