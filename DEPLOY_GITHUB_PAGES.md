# Wdrożenie — GitHub Pages (bez własnej domeny)

Repozytorium: https://github.com/tometchy/SwiadomeChrzescijanstwo
Adres: https://tometchy.github.io/SwiadomeChrzescijanstwo/

W Settings → Pages → Build and deployment wybierz GitHub Actions. Pole Custom domain pozostaw puste. Nie ma potrzeby ponawiania migracji starej strony.

- CI sprawdza katalog, śpiewnik, zdjęcia, kompilację Jekylla, EPUB, duże pliki do pobrania i podglądy społecznościowe.
- Workflow pages.yml publikuje po pushu do mastera lub ręcznym uruchomieniu, odtwarzając PDF TNP z zachowanych fragmentów i sprawdzając, czy czytelnia oraz stare archiwum nie znalazły się w artefakcie.
- Po wdrożeniu crawler sprawdza publiczne podglądy linków. CI udostępnia osobny artefakt jekyll-preview.

Zmiana domeny wymaga aktualizacji url oraz baseurl w _config.yml, konfiguracji Pages i DNS. Dawny import całej witryny nie jest już warunkiem publikacji.
