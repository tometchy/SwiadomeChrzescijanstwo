#!/usr/bin/env python3
"""Build static Open Graph and X previews from the actual Jekyll output.

Only pages rendered by the shared layout are touched. Original archives,
page bodies, original pictures and EPUB content are not rewritten.
"""
from __future__ import annotations

import argparse
import hashlib
from html import escape
import re
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup
from PIL import Image, ImageOps

BRAND = "Świadome Chrześcijaństwo"
SUBTITLE = "Literatura i Klasyka Chrześcijańska"
LOGO = "assets/img/legacy-logo.jpg"
HYMNAL = "assets/img/spiewnik/okladka.jpg"
HEAD = re.compile(r"<head\b[^>]*>.*?</head\s*>", re.I | re.S)
SECTION = {
    "/ksiazki/": ("Wszystkie książki", "Katalog wydawniczy — książki i Biblie, autorzy, opisy i informacje o wydaniach."),
    "/czytelnia/": ("Czytelnia Chrześcijanina", "Artykuły, traktaty, biografie, teologia i historia Kościoła."),
    "/broszury/": ("Broszury", "Katalog broszur wydawnictwa Świadome Chrześcijaństwo."),
    "/spiewnik/": ("Śpiewnik zborowy — Toruń", "Czytaj pieśni online, wyszukuj według numeru, tytułu lub tekstu i pobierz śpiewnik EPUB."),
    "/przeklad-torunski/": ("Toruński Przekład Nowego Przymierza", "Przekład dosłowny oparty na Textus Receptus. Informacje i pliki do pobrania."),
    "/archiwum/": ("Archiwum stron", "Archiwalne publikacje i materiały Świadomego Chrześcijaństwa."),
}


def clean(text):
    return " ".join(str(text or "").split())


def shorten(text, limit=200):
    text = clean(text)
    if len(text) <= limit:
        return text
    return text[:limit-1].rsplit(" ", 1)[0].rstrip(" ,;:–-") + "…"


def text_of(node):
    return clean(node.get_text(" ", strip=True)) if node else ""


def excerpt(node):
    if not node:
        return ""
    paragraphs = [text_of(p) for p in node.select("p")]
    return next((p for p in paragraphs if len(p) >= 45), next((p for p in paragraphs if p), text_of(node)))


def local_image(site, root_url, canonical, src):
    """Resolve only real local assets; never fetch remote URLs during builds."""
    src = clean(src)
    if not src or src.startswith(("data:", "#", "//")):
        return None
    root = urlsplit(root_url)
    if src.startswith("/") and not src.startswith(root.path):
        full = urljoin(root_url, src.lstrip("/"))
    else:
        full = urljoin(canonical, src)
    parsed = urlsplit(full)
    if (parsed.scheme, parsed.netloc) != (root.scheme, root.netloc):
        return None
    if not parsed.path.startswith(root.path):
        return None
    path = (site / unquote(parsed.path[len(root.path):])).resolve()
    if not path.is_relative_to(site.resolve()) or not path.is_file():
        return None
    return path


def make_image(site, source, *, logo=False):
    """Square JPEG keeps the whole cover/wordmark visible in chat thumbnails."""
    rel = source.relative_to(site.resolve()).as_posix()
    key = hashlib.sha256(b"social-v2:" + source.read_bytes()).hexdigest()[:16]
    name = ("logo-" if logo else "image-") + key + ".jpg"
    output = site / "assets/img/social" / name
    if not output.exists():
        with Image.open(source) as original:
            picture = ImageOps.exif_transpose(original).convert("RGBA")
            # Never crop, stretch or modify the source. White is the logo's original background.
            size = (720, 720) if logo else (760, 760)
            picture.thumbnail(size, Image.Resampling.LANCZOS)
            # Small wordmarks still need to be legible on the generated card.
            if logo and picture.width < 680:
                picture = ImageOps.contain(picture, size, Image.Resampling.LANCZOS)
            canvas = Image.new("RGB", (800, 800), "white")
            canvas.paste(picture, ((800-picture.width)//2, (800-picture.height)//2), picture)
            output.parent.mkdir(parents=True, exist_ok=True)
            for quality in (88, 78, 65, 50):
                canvas.save(output, "JPEG", quality=quality, optimize=True)
                if output.stat().st_size < 300_000:
                    break
            if output.stat().st_size >= 300_000:
                raise ValueError(f"Social image too large: {output}")
    return output.relative_to(site).as_posix()


def choose_image(site, root_url, canonical, hint, soup, route, kind):
    candidates = []
    cover = hint.get("data-cover", "")
    if cover:
        if "/assets/img/books/" in cover and cover.endswith(".webp"):
            candidates.append(cover.replace("/assets/img/books/", "/assets/img/books/fronts/"))
        candidates.append(cover)
    candidates.append(hint.get("data-image", ""))
    if route == "/spiewnik/":
        candidates.append("/" + HYMNAL)
    if kind == "artykuly":
        for img in soup.select(".article-section article img"):
            src = img.get("src", "")
            if not re.search(r"logo|favicon|icon|spacer|button|banner|pixel", src, re.I):
                candidates.append(src)
    for src in candidates:
        path = local_image(site, root_url, canonical, src)
        if path:
            try:
                with Image.open(path) as im:
                    if min(im.size) < 150:
                        continue
                return make_image(site, path), False
            except (OSError, ValueError):
                continue
    return make_image(site, (site / LOGO).resolve(), logo=True), True


def metadata(site, path, soup, hint):
    root_url = hint["data-root"].rstrip("/") + "/"
    route = hint.get("data-route", "/")
    canonical = urljoin(root_url, route.lstrip("/"))
    if not canonical.startswith(("https://", "http://")):
        raise ValueError(f"Missing absolute site URL: {path}")
    kind = hint.get("data-kind", "")
    if not kind:
        # Collection paths also identify documents if Liquid omits collection metadata.
        for prefix, collection in (("/spiewnik/piesni/", "piesni"), ("/ksiazki/", "ksiazki"), ("/broszury/", "broszury"), ("/czytelnia/", "artykuly")):
            if route.startswith(prefix) and route != prefix:
                kind = collection
                break
    title = clean(hint.get("data-title")) or text_of(soup.select_one("main h1")) or BRAND
    title = re.sub(r"\s*[—–|]\s*" + BRAND + r"$", "", title).strip() or BRAND
    author = clean(hint.get("data-author"))
    if author in ("-", "—"):
        author = ""
    desc = clean(hint.get("data-description"))
    prefix = ""
    if route in ("/", "/index.html"):
        title, desc = BRAND, SUBTITLE + ". " + clean(hint.get("data-site-description"))
    elif route in SECTION:
        title, default_desc = SECTION[route]
        desc = desc or default_desc
    elif kind == "piesni":
        number = clean(hint.get("data-number"))
        title = f"Pieśń nr {number} — {title}"
        prefix = "Śpiewnik zborowy — Toruń."
        desc = desc or excerpt(soup.select_one("[data-epub-lyrics]"))
    elif kind in ("ksiazki", "broszury"):
        title = text_of(soup.select_one(".detail-copy h1")) or title
        subtitle = clean(hint.get("data-subtitle"))
        prefix = ". ".join(x for x in (author, subtitle) if x)
        desc = desc or excerpt(soup.select_one(".book-additional-copy"))
        if not desc:
            desc = "Informacje o wydaniu i katalogu wydawnictwa." if kind == "ksiazki" else "Broszura w katalogu wydawnictwa."
    elif kind == "artykuly":
        prefix = author
        desc = desc or excerpt(soup.select_one(".article-section article"))
        desc = desc or "Artykuł z Czytelni Chrześcijanina."
    else:
        desc = desc or excerpt(soup.select_one("main .prose")) or excerpt(soup.select_one("main"))
    desc = shorten(" ".join(x for x in (prefix.rstrip(".") + "." if prefix else "", desc or SUBTITLE) if x))
    image_path, is_logo = choose_image(site, root_url, canonical, hint, soup, route, kind)
    alt = BRAND + " — " + SUBTITLE if is_logo else ("Okładka: " + title if kind in ("ksiazki", "broszury") else title)
    return {
        "og:title": title, "og:description": desc, "og:type": "article" if kind == "artykuly" else "website",
        "og:url": canonical, "og:site_name": BRAND, "og:locale": "pl_PL",
        "og:image": urljoin(root_url, image_path), "og:image:secure_url": urljoin(root_url, image_path),
        "og:image:type": "image/jpeg", "og:image:width": "800", "og:image:height": "800", "og:image:alt": alt,
        "twitter:card": "summary", "twitter:title": title, "twitter:description": desc,
        "twitter:image": urljoin(root_url, image_path), "twitter:image:alt": alt,
    }


def build(site):
    site = site.resolve()
    total = 0
    for path in sorted(site.rglob("*.html")):
        relative = path.relative_to(site)
        if relative.parts[:2] in (("archiwum", "swch"), ("archiwum", "wswch")):
            continue
        html = path.read_text(encoding="utf-8", errors="replace")
        if 'name="social-preview-source"' not in html:
            continue
        soup = BeautifulSoup(html, "html.parser")
        hint = soup.select_one('head meta[name="social-preview-source"]')
        if not hint or not soup.head or not HEAD.search(html):
            raise ValueError(f"Invalid preview marker: {path}")
        tags = metadata(site, path, soup, hint)
        hint.decompose()
        for tag in soup.head.find_all("meta"):
            if any(str(tag.get(attr, "")).lower().startswith(("og:", "twitter:")) for attr in ("name", "property")):
                tag.decompose()
        # Keep the tags first (after charset), in the conventional attribute order.
        # Some link scrapers are much less permissive than HTML parsers.
        for name, value in (("title", tags["og:title"]), ("description", tags["og:description"])):
            if name == "title":
                if soup.head.title:
                    soup.head.title.string = value
                else:
                    soup.head.append(soup.new_tag("title"))
                    soup.head.title.string = value
            else:
                description = soup.head.find("meta", attrs={"name": "description"})
                if description:
                    description["content"] = value
                else:
                    soup.head.append(soup.new_tag("meta", attrs={"name": "description", "content": value}))
        block = '\n'.join(
            f'<meta {"property" if key.startswith("og:") else "name"}="{key}" content="{escape(value, quote=True)}">'
            for key, value in tags.items()
        )
        head = str(soup.head)
        charset = re.search(r'<meta\\s+charset=[^>]+>', head, flags=re.I)
        pos = charset.end() if charset else head.index(">") + 1
        head = head[:pos] + '\n' + block + '\n' + head[pos:]
        # Rewrite the head only; the original rendered body stays byte-for-byte intact.
        path.write_text(HEAD.sub(lambda _: head, html, count=1), encoding="utf-8")
        total += 1
    if not total:
        raise ValueError("No Jekyll social preview markers found")
    print(f"Social previews: {total} pages, {len(list((site / 'assets/img/social').glob('*.jpg')))} JPEG images")
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, default=Path("_site"))
    build(parser.parse_args().site)
