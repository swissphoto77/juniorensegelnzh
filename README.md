# juniorensegelnzh

Webseite Juniorensegeln Zürich

http://www.juniorensegelnzh.ch

## deployment

- static website
- select branch in netlify
- automatically deployed to https://jolly-fermat-7e95a4.netlify.app/

## Sprachen (DE/EN)

- Deutsch ist die Quelle, Englisch liegt unter `en/` und wird **immer** daraus erzeugt. DE und EN haben denselben Inhalt, die Sprache ist nur UI.
- Nach jeder Änderung an einer deutschen Seite: `python3 tools/i18n/build_en.py`. Bricht es mit «nicht gefunden» oder «Nicht übersetzt» ab, die Übersetzung in `tools/i18n/build_en.py` anpassen.
- `en/*.html` nie von Hand bearbeiten.
- JS-Texte (Bootsklassenfinder, Kontaktformular) sind in `js/bootsfinder.js` bzw. `js/kontakt.js` (Tabelle `TX`) übersetzt.
- Prüfung vor jedem Commit: `git config core.hooksPath .githooks` (einmalig pro Clone).
