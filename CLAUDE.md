# juniorensegelnzh (Hinweise für Claude Code)

Website Juniorensegeln Zürich (www.juniorensegelnzh.ch) der Clubs SCE, ZSC und ZYC. Sprache: Deutsch (Schweiz, kein ß), kurz und direkt.

## Stack und Deploy
- Statisches HTML/CSS/JS, keine Build-Pipeline. Netlify veröffentlicht das Repo-Verzeichnis direkt; Header und CSP in `_headers`, Weiterleitungen und Sperren in `_redirects`.
- **Jede Datei im Repo ist öffentlich abrufbar**, ausser `_redirects` sperrt sie (404). Neue interne Dateien oder Ordner dort eintragen (wie `/server/*`, `/tools/*`, `/CLAUDE.md`).
- Repo ist öffentlich. Default-Branch `master`, Sammelbranch `design-update`. `master` geschützt (Ruleset «main-schutz»: nur per PR, kein Force-Push/Löschen, Admin darf umgehen).
- Kontaktformular: `server/kontakt.php` läuft auf dem SCE-Webhosting bei Green (`kontakt.juniorensegelnzh.ch`), nicht auf Netlify. Siehe `server/README.md`.

## Sprachen
- Deutsch ist die Quelle. Nach jeder Änderung an einer deutschen Seite `python3 tools/i18n/build_en.py`; `en/*.html` nie von Hand bearbeiten (Details im README).
- Pre-commit-Hook: `git config core.hooksPath .githooks` (einmal pro Klon).

## Regeln
- Keine Passwörter, Tokens oder SMTP-Zugangsdaten in Dateien, Commits oder Chat. `server/kontakt-config.php` nie committen (nur die Vorlage `.example.php`).
- CSP in `_headers` bei neuen externen Quellen (Skripte, Bilder, Formulare) gezielt erweitern, nie `'unsafe-inline'` für Skripte.
- Security: GitHub Secret Scanning und Push Protection sind an. Dependabot, gitleaks-Workflow und CI fehlen (Stand 2026-12-21).
