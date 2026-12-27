#!/usr/bin/env python3
"""Verify the retained publisher catalog against the captured catalog data."""
import json
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]

def validate():
    errors = []
    reference = json.loads((ROOT / '_data/publisher_catalog_verified.json').read_text(encoding='utf-8'))
    for key, collection, expected_count in (
        ('books', '_ksiazki', 41), ('brochures', '_broszury', 39),
    ):
        files = sorted((ROOT / collection).glob('*.md'))
        if len(files) != expected_count:
            errors.append(f'{collection}: expected {expected_count}, got {len(files)}')
        originals = {row['number']: row for row in reference[key]}
        numbers = set()
        for path in files:
            try:
                _, frontmatter, body = path.read_text(encoding='utf-8').split('---', 2)
                data = yaml.safe_load(frontmatter)
                number = data['catalog_number']
                if number in numbers:
                    errors.append(f'{path}: duplicate catalog number')
                numbers.add(number)
                original = originals[number]
                for field, source_field in (
                    ('title', 'title'), ('author', 'author'), ('catalog_status', 'status'),
                    ('historical_price', 'price'), ('edition_note', 'edition'),
                ):
                    if data.get(field, '') != original.get(source_field, ''):
                        errors.append(f'{path}: {field} differs from captured catalog')
                if body.strip():
                    errors.append(f'{path}: unverified body text')
                if data.get('description') and not (data.get('bibliographic_source') or data.get('description_source') == 'catalogue-title'):
                    errors.append(f'{path}: unverified description')
                if data.get('source_provenance') not in ('original-downloaded-html', 'web-catalog-snapshot-2026-11-17'):
                    errors.append(f'{path}: unclear source provenance')
            except Exception as exc:
                errors.append(f'{path}: {exc}')
        if numbers != set(range(1, expected_count + 1)):
            errors.append(f'{collection}: catalog numbers incomplete')
    print(json.dumps({'pass': not errors, 'errors': errors}, ensure_ascii=False, indent=2))
    return not errors

if __name__ == '__main__':
    sys.exit(0 if validate() else 1)
