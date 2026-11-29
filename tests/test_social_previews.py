"""Regression tests for the final static HTML and share images."""
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_social_previews import build

ROOT = "https://tometchy.github.io/SwiadomeChrzescijanstwo/"


class PreviewTests(unittest.TestCase):
    def test_all_page_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            def img(name, size, color):
                path = site / name
                path.parent.mkdir(parents=True, exist_ok=True)
                Image.new("RGB", size, color).save(path)
            img("assets/img/legacy-logo.jpg", (270, 77), "white")
            img("assets/img/books/fronts/book.webp", (400, 600), "red")
            img("assets/img/spiewnik/okladka.jpg", (400, 600), "green")
            img("assets/article.jpg", (600, 450), "blue")
            body = '<body><main><p>Tekst oryginalny &amp; niezmieniony.</p></main></body>'
            def page(route, title, kind="", extra="", html_body=body):
                path = site / route.strip("/") / "index.html"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    f'<!DOCTYPE html><html><head><title>SEO</title><link rel="canonical" href="{ROOT}">'
                    '<meta property="og:title" content="old"><meta name="twitter:card" content="old">'
                    '<script type="application/ld+json">{"name":"SEO"}</script>'
                    f'<meta name="social-preview-source" data-root="{ROOT}" data-route="{route}" '
                    f'data-title="{title}" data-kind="{kind}" {extra}></head>{html_body}</html>', encoding="utf-8")
                return path
            home = page("/", "Wydawnictwo")
            catalog = page("/ksiazki/", "Katalog")
            book = page("/ksiazki/book/", "Książka", "ksiazki",
                        'data-author="A. W. Tozer" data-description="Opis książki." data-cover="/assets/img/books/book.webp"')
            hymn = page("/spiewnik/piesni/001/", "Pieśń &amp; pokój", "piesni", 'data-number="1"',
                        '<body><main><div data-epub-lyrics><p>Pierwsze słowa pieśni.</p></div></main></body>')
            hymnal = page("/spiewnik/", "Śpiewnik")
            article = page("/czytelnia/art/", "Artykuł", "artykuly", 'data-author="Autor"',
                           '<body><main><div class="article-section"><article><p>Oryginalny fragment tekstu artykułu do podglądu.</p>'
                           '<img src="/SwiadomeChrzescijanstwo/assets/article.jpg"></article></div></main></body>')
            no_cover = page("/broszury/bez/", "Broszura", "broszury")
            archived = page("/archiwum/swch/a/", "Archiwalna")
            original_archive = archived.read_bytes()
            self.assertEqual(build(site), 7)
            self.assertEqual(archived.read_bytes(), original_archive)
            def tags(path):
                raw = path.read_text(encoding="utf-8")
                self.assertIn('<meta property="og:title" content="', raw[:3000])
                self.assertIn('<meta property="og:image" content="', raw[:3000])
                soup = BeautifulSoup(raw, "html.parser")
                self.assertIsNone(soup.select_one('[name="social-preview-source"]'))
                self.assertIsNotNone(soup.select_one('[type="application/ld+json"]'))
                self.assertEqual(len(soup.select('[property="og:title"]')), 1)
                self.assertEqual(len(soup.select('[name="twitter:card"]')), 1)
                result = {tag.get("property") or tag.get("name"): tag.get("content")
                          for tag in soup.head.find_all("meta")}
                self.assertEqual(result["og:image"], result["twitter:image"])
                self.assertTrue(result["og:url"].startswith(ROOT))
                image_path = site / urlsplit(result["og:image"]).path.removeprefix(urlsplit(ROOT).path)
                self.assertLess(image_path.stat().st_size, 300000)
                self.assertEqual(soup.title.get_text(), result["og:title"])
                with Image.open(image_path) as image:
                    self.assertEqual(image.size, (800, 800))
                    self.assertEqual(image.format, "JPEG")
                return result
            h, c, b, s, hs, a, n = map(tags, (home, catalog, book, hymn, hymnal, article, no_cover))
            self.assertEqual(h["og:title"], "Świadome Chrześcijaństwo")
            self.assertIn("Literatura i Klasyka", h["og:description"])
            self.assertEqual(c["og:title"], "Wszystkie książki")
            self.assertEqual(c["og:image"], h["og:image"])
            self.assertIn("A. W. Tozer", b["og:description"])
            self.assertNotEqual(b["og:image"], h["og:image"])
            self.assertEqual(s["og:title"], "Pieśń nr 1 — Pieśń & pokój")
            self.assertIn("Pierwsze słowa", s["og:description"])
            self.assertEqual(s["og:image"], h["og:image"])
            self.assertNotEqual(hs["og:image"], h["og:image"])
            self.assertEqual(a["og:type"], "article")
            self.assertIn("Oryginalny fragment", a["og:description"])
            self.assertNotEqual(a["og:image"], h["og:image"])
            self.assertEqual(n["og:image"], h["og:image"])
            self.assertIn(body, home.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
