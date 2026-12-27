#!/usr/bin/env python3
"""Fail if an old reading-room route resurfaces in the deployable site."""
import argparse
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import yaml

ROOT = Path(__file__).resolve().parents[1]
REMOVED = ('/czytelnia', '/archiwum', '/feed.xml')

def validate(site):
    errors = []
    baseurl = yaml.safe_load((ROOT / '_config.yml').read_text())['baseurl'].rstrip('/')
    for name, count in (('ksiazki', 41), ('broszury', 39), ('spiewnik/piesni', 449)):
        actual = len(list((site / name).glob('*/index.html')))
        if actual != count:
            errors.append(f'{name}: expected {count} detail pages, got {actual}')
    for route in ('index.html', 'ksiazki/index.html', 'broszury/index.html', 'spiewnik/index.html',
                  'spiewnik/Spiewnik-Torun.epub', 'przeklad-torunski/index.html',
                  'assets/legacy/swch/tnp/tnp.pdf', 'fundacja/index.html', 'sitemap.xml'):
        if not (site / route).is_file():
            errors.append(f'Missing: {route}')
    def removed(url):
        path = urlsplit(url).path
        if baseurl and path.startswith(baseurl + '/'):
            path = path[len(baseurl):]
        return any(path == route or path.startswith(route + '/') for route in REMOVED)
    for route in REMOVED:
        if (site / route.lstrip('/')).exists():
            errors.append(f'Removed route emitted: {route}')
    for page in site.rglob('*.html'):
        soup = BeautifulSoup(page.read_text(encoding='utf-8'), 'html.parser')
        for link in soup.find_all(href=True):
            if removed(link['href']):
                errors.append(f'{page.relative_to(site)}: link to removed route {link["href"]}')
    sitemap = site / 'sitemap.xml'
    if sitemap.is_file():
        for loc in ElementTree.parse(sitemap).getroot().findall('.//{*}loc'):
            if removed(loc.text or ''):
                errors.append(f'Removed route in sitemap: {loc.text}')
    if errors:
        raise SystemExit('\n'.join(errors[:100]))
    print('OK: 41 books, 39 brochures, 449 songs, EPUB and TNP PDF; no removed routes or links.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--site', type=Path, default=Path('_site'))
    validate(parser.parse_args().site)
