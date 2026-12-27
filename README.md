# Świadome Chrześcijaństwo — katalog wydawniczy i śpiewnik

Serwis Jekyll zawiera 41 kart książek, 39 kart broszur oraz 449 pieśni.
Czytelnia Chrześcijanina i dawne kopie artykułów zostały usunięte z bieżącej wersji strony oraz źródeł. Dawny importer i workflow odzyskiwania treści zostały wycofane; historyczne wersje są dostępne w historii Git.

- Katalog: `_ksiazki/`, `_broszury/`; zachowujemy źródłowe dane wydawcy (`_data/publisher_catalog_verified.json`) i weryfikujemy tytuły, autorów, ceny oraz informacje o wydaniach.
- Śpiewnik: `_piesni/`, 449 plików Markdown. EPUB jest generowany z tej samej treści po kompilacji Jekylla (zobacz SPIEWNIK_README.md).
- Zachowujemy strony informacyjne wydawnictwa, kontakt, dokumenty fundacji oraz pliki Toruńskiego Przekładu Nowego Przymierza.
- `_source_archive/wswch/` jest wyłączonym z publikacji źródłowym katalogiem wydawcy; nie publikujemy kopii starych witryn.

## Uruchomienie lokalne

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-import.txt pytest
.venv/bin/python -m pytest -q tests/
node --test tests/test_catalog_browser.cjs
.venv/bin/python scripts/strict_audit.py
.venv/bin/python scripts/validate_site.py
bundle install && bundle exec jekyll build
.venv/bin/python scripts/build_hymnal_epub.py --site _site
.venv/bin/python scripts/rebuild_large_assets.py --output _site
.venv/bin/python scripts/build_social_previews.py --site _site
.venv/bin/python scripts/validate_build.py --site _site
```

GitHub Pages: https://tometchy.github.io/SwiadomeChrzescijanstwo/ (szczegóły w DEPLOY_GITHUB_PAGES.md).

### Obrazy książek, galeria i favicon

- Oryginalne zdjęcia są niezmienione w `assets/img/books/*.webp`. `scripts/generate_book_fronts.py` zapisuje przycięte do frontów pliki w `assets/img/books/fronts/` (bez sztucznego tworzenia okładek).
- Katalog i strona główna wyświetlają front. Szczegóły książki pokazują galerię: front, niezmienioną fotografię źródłową i wszystkie opcjonalne dodatkowe `gallery_images` z front matter. Strzałki, miniatury i klawisze pozwalają przełączać fotografie.
- Własne następne zdjęcia można dodać do `gallery_images` w `_ksiazki/*.md`. Każdy wskazany plik powinien rzeczywiście istnieć, najlepiej lokalnie w repozytorium. Nie należy zastępować realnych fotografii grafikami generowanymi.
- Generator działa podczas CI i publikacji Pages. `.github/workflows/generate-book-fronts.yml` może dodatkowo zapisać utworzone pliki na gałęzi. Dla zdjęć rozłożonych można zmienić współrzędne w `FRONT_CROPS`.
- Przywrócono oryginalną faviconę z `assets/legacy/swch/favicon.ico`. Linki do pobierania Przekładu Toruńskiego uwzględniają `baseurl` GitHub Pages.

### Tytuły, galeria, okładki i dane wydań

- Nie zmieniamy historycznych `title` w `_ksiazki/*.md`. `_includes/book_title.html` usuwa tylko otaczające cudzysłowy przy renderowaniu. Dodatkowe pola `display_title`, `subtitle`, `card_subtitle` pozwalają oddzielić tytuł główny od wariantu wydania.
- Zidentyfikowane wydania mają potwierdzone dane `isbn`, `publication_year`, `pages`, `binding`, `format`, `publisher` i krótkie opisy. `bibliographic_source` wskazuje źródło metadanych. Niepotwierdzone wartości nie są dopisywane.
- Oryginalne zdjęcia pozostają bez zmian. Generator przycina fronty i usuwa cienkie, jednolite pasy skanu; szablony pokazują fronty przy ich naturalnych proporcjach.
- Kliknięcie zdjęcia otwiera powiększenie. Miniatury i strzałki przełączają zdjęcia; Escape zamyka okno, strzałki na klawiaturze zmieniają zdjęcie.
- `scripts/make_favicon.py` przekształca **oryginalny** `assets/legacy/swch/favicon.ico` w szarą przezroczystą PNG (`assets/img/favicon-gray-transparent.png`), a nie pobiera białego tła z wswch.pl.

### Wyszukiwanie i metadane publikacji

- Każda z 41 książek ma co najmniej dwa tematyczne `tags` i właściwą kategorię. Przekłady Biblii mają aliasy: *Biblia*, *Pismo Święte*, *TNP*, *Przekład Toruński*, *Nowy Testament* itd.
- Katalog przeszukuje tytuł, podtytuł, opis, autora i warianty nazwiska, słowa kluczowe, tagi, ISBN, kategorię, rok, wydawcę, oprawę, format, wydanie i tekst książki. Kolejność wyrazów i polskie znaki nie wpływają na wynik.
- Tagi na karcie szczegółów prowadzą do `/ksiazki/?q=tag`. Nie ma potrzeby dublowania tytułów ani zmieniania historycznych danych archiwalnych.
- Rzeczywiste okładki bezpiecznie odnawiane są z listy konkretnych, zweryfikowanych stron produktów (`scripts/verified_cover_sources.yml`). `scripts/fetch_verified_cover_photos.py` sprawdza tytuł i wydawcę strony, pobiera wyłącznie jej zdjęcia produktu, zapisuje lokalne WebP i uzupełnia metadane tylko po udanym pobraniu. Niepowodzenie nie powoduje użycia zdjęcia nieodpowiedniego wydania. Nie rusza istniejących zdjęć.
- Obsługa wielu zdjęć jest w `gallery_images`; generator frontów działa następnie na nowych, pobranych plikach.

### Stan zdjęć katalogu po uzupełnieniu (2026-11-19)

- **35 z 41** kart książek ma lokalną okładkę właściwego wydania, w tym 19 fotografii pozyskanych w ramach tej aktualizacji.
- Ponadto **13 dodatkowych rzeczywistych fotografii** jest dostępnych w galeriach wybranych tytułów. Ich kopie przygotowane przez generator frontów nie są liczone podwójnie.
- Przy sześciu pozostałych książkach generator zachowuje czytelną typograficzną okładkę zamiast podstawiać niezweryfikowane zdjęcie innego wydania. Metadane źródłowe i stare tytuły pozostają nietknięte.
- Testy katalogu sprawdzają zgodność wszystkich lokalnych ścieżek do głównego zdjęcia oraz zdjęć dodatkowych. Nowe zdjęcia pobierane są tylko z potwierdzonych produktów właściwego wydawnictwa.


### Podglądy udostępnianych linków (Open Graph / X)

- Wspólny layout przekazuje metadane Jekylla do `scripts/build_social_previews.py`. Publikacja Pages automatycznie generuje podglądy statyczne w nagłówku HTML, bez JavaScriptu. Istniejące znaczniki SEO, poza zastępowanymi znacznikami Open Graph i Twitter, oraz treść stron zostają zachowane.
- Książki i broszury używają frontów autentycznych okładek (lub logo, gdy brak okładki). Autor, podtytuł i istniejący opis trafiają do opisu podglądu.
- Pieśni mają numer, tytuł, fragment tekstu i logo; strona śpiewnika korzysta z istniejącej okładki EPUB. Strona główna i katalogi mają własne tytuły/opisy i logo wydawnictwa.
- Opcjonalne pole front matter `social_image` wskazuje lokalną grafikę danej podstrony; obsługiwane są też `image` (ścieżka lub obiekt z `path`) i `image_url`. Dla książek pierwszeństwo ma rzeczywista okładka. Nie pobieramy obrazów z obcych serwerów podczas budowania.
- Obrazy podglądów to osobne kwadratowe JPEG 800 × 800 px, z zachowanymi proporcjami, bez kadrowania i bez modyfikacji źródeł. Nazwy zależą od zawartości grafiki, aby zmiana obrazka miała nowy URL. Adresy są wyliczane z `url` i `baseurl` Jekylla; przy przeprowadzce na docelową domenę nie wymagają zmian w generatorze.
- Lokalnie po zbudowaniu Jekylla i odtworzeniu zasobów: `python3 tests/test_social_previews.py && python3 scripts/build_social_previews.py --site _site` (Pillow i BeautifulSoup4). Generator uruchamia się na świeżym buildzie, nie na już przetworzonym katalogu `_site`.
