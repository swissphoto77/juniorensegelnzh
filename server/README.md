# Kontaktformular: Server-Teil (kontakt.php)

> **⚠ Voraussetzung (Website-Owner, Netlify-DNS):** A-Record `kontakt.juniorensegelnzh.ch` → `194.191.24.22`
> (Webhosting H142311 des Segel-Club Enge bei Green). Ohne diesen Eintrag ist das Skript nicht erreichbar;
> das Formular bleibt dann beim Fallback über das E-Mail-Programm.

Die Website selbst läuft statisch auf Netlify. Das Kontaktformular auf `contact.html`
schickt seine Daten an `kontakt.php`. Dieses Skript läuft auf dem **Webhosting des
Segel-Club Enge bei Green.ch** (dort liegen auch die Postfächer von @juniorensegelnzh.ch)
und verschickt die Nachricht per SMTP an die passende Weiterleitungsadresse.

Beteiligte:
- **Website-Owner (Netlify, dieses Repo):** Schritte 4–6
- **Hosting-Verantwortliche SCE (Green):** Schritte 1–3

Solange Schritt 4 nicht gemacht ist, funktioniert das Formular als Fallback über das
E-Mail-Programm der Besucher (mailto). Es geht also nichts kaputt, wenn das Deployment
der Website vor dem Server-Teil erfolgt.

## 1. Postfach für den Versand (Green)
Absender-Postfach `no-reply@juniorensegelnzh.ch` (existiert bereits).
Bei Green die Subdomain `kontakt.juniorensegelnzh.ch` mit eigenem Ordner und SSL-Zertifikat (Let's Encrypt) einrichten.
SMTP-Server, Port und Passwort aus dem Green-Kundencenter notieren.

Weiterleitungsadressen (Stand 9.12.2026, bei Green vorhanden):
Optimist → `optimist@`, ILCA → `ilca@`, 29er → `29er@`, J/70 → `j70@`, Yacht → `yacht@`,
Clubs → `sce@`, `zsc@`, `zyc@`, Allgemein → `segeln@` (jeweils @juniorensegelnzh.ch).

## 2. Dateien hochladen (Green)
In den Ordner der Subdomain `kontakt.juniorensegelnzh.ch`:
- `kontakt.php`
- `kontakt-config.php` = Kopie von `kontakt-config.example.php` mit echten Werten
  (SMTP-Host, Port, Verschlüsselung, Benutzer, Passwort)

`kontakt-config.php` enthält das Passwort: **nie ins Git-Repo** (ist in `.gitignore`).
Der Ordner muss für PHP beschreibbar sein (für `kontakt-daten/`, Zähler gegen Spam).
Voraussetzung: PHP 8.1 oder neuer.

## 3. Test auf dem Server
`https://kontakt.juniorensegelnzh.ch/kontakt.php` im Browser aufrufen: Antwort **405** ist korrekt
(nur POST erlaubt).

## 4. Formular auf die Server-URL zeigen lassen (dieses Repo)
In `contact.html` beim `<form id="kontaktformular" …>` setzen:
```html
data-endpoint="https://kontakt.juniorensegelnzh.ch/kontakt.php"
```

## 5. Content-Security-Policy (dieses Repo)
`_headers` erlaubt bereits `form-action https://kontakt.juniorensegelnzh.ch`. Nur anpassen, falls ein anderer Host gewählt wird.

## 6. Deploy und Abschlusstest
Nach dem Netlify-Deploy auf `contact.html` eine Testnachricht pro Thema schicken
(mindestens eine Bootsklasse, einen Club, «Allgemein»). Nach dem Senden erscheint
`danke.html`; bei Fehlern `contact.html#fehler` mit Hinweis.

## Schutzmassnahmen im Skript
- Empfänger werden nur serverseitig aus der Konfiguration gewählt (keine Adresse aus dem Formular)
- nur POST, Origin-Prüfung, Weiterleitung nur auf die konfigurierten Danke-/Fehler-URLs
- Honeypot-Feld und Mindestzeit gegen Bots
- max. 5 Nachrichten pro Stunde und IP (IP nur gehasht, Einträge verfallen nach 1 h)
- Schutz vor Header-Injection (Reply-To wird geprüft, Betreff kommt aus der Konfiguration)
- Nachrichten werden nicht gespeichert
