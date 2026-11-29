#!/usr/bin/env python3
"""Check the real public Pages response, not only the build artifact."""
import argparse
from io import BytesIO
from pathlib import Path
from time import sleep
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from PIL import Image

AGENTS = ("WhatsApp/2.26.1", "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)")
ROUTES = ("", "ksiazki/37-dlaczego-przebudzenie-sie-opoznia/", "spiewnik/piesni/001/")
FIELDS = ("og:title", "og:description", "og:url", "og:image")


def get(url, agent):
    with urlopen(Request(url, headers={"User-Agent": agent, "Accept-Encoding": "identity", "Cache-Control": "no-cache"}), timeout=20) as response:
        return response.read(), response.headers.get_content_type()


def tags(raw):
    soup = BeautifulSoup(raw[:300000], "html.parser")
    if not soup.head:
        raise ValueError("Missing HTML head")
    result = {}
    for field in FIELDS:
        matches = soup.head.find_all("meta", property=field)
        if len(matches) != 1 or not matches[0].get("content"):
            raise ValueError(f"Missing, empty or duplicate {field}")
        result[field] = matches[0]["content"]
    return result


def verify(site, base):
    base = base.rstrip("/") + "/"
    for route in ROUTES:
        expected = tags((site / route / "index.html").read_bytes())
        url = urljoin(base, route)
        if expected["og:url"] != url:
            raise ValueError(f"Wrong canonical preview URL: {expected['og:url']} != {url}")
        for agent in AGENTS:
            raw, mime = get(url, agent)
            if mime != "text/html":
                raise ValueError(f"{url}: unexpected MIME {mime}")
            actual = tags(raw)
            if actual != expected:
                raise ValueError(f"{url}: live tags {actual!r} != build tags {expected!r}")
            image_url = actual["og:image"]
            if urlsplit(image_url).netloc != urlsplit(base).netloc:
                raise ValueError(f"Unexpected preview image host: {image_url}")
            image, mime = get(image_url, agent)
            if mime != "image/jpeg" or len(image) >= 300000:
                raise ValueError(f"{image_url}: MIME {mime}, {len(image)} bytes")
            with Image.open(BytesIO(image)) as pic:
                pic.verify()
            print(f"OK {agent.split()[0]} {url}: {actual['og:title']} | {image_url} ({len(image)} bytes)", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, default=Path("_site"))
    parser.add_argument("--url", required=True)
    args = parser.parse_args()
    for attempt in range(5):
        try:
            verify(args.site, args.url)
            break
        except Exception as exc:
            print(f"Attempt {attempt+1}: {exc}", flush=True)
            if attempt == 4:
                raise
            sleep(15)
