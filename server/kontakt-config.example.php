<?php
// Vorlage. Kopieren nach kontakt-config.php und Werte eintragen.
// kontakt-config.php enthält das SMTP-Passwort: NIE ins Git-Repo einchecken.
return [
    // Empfänger pro Thema (Schlüssel = value im Formular).
    // Weiterleitungsadressen @juniorensegelnzh.ch; wer dahinter steht, wird beim Mail-Hosting (SCE/Green) gepflegt.
    'empfaenger' => [
        'optimist'  => ['mail' => 'optimist@juniorensegelnzh.ch', 'label' => 'Optimist'],
        'ilca'      => ['mail' => 'ilca@juniorensegelnzh.ch', 'label' => 'ILCA'],
        '29er'      => ['mail' => '29er@juniorensegelnzh.ch', 'label' => '29er'],
        'yacht'     => ['mail' => 'yacht@juniorensegelnzh.ch', 'label' => 'Yacht'],
        'j70'       => ['mail' => 'j70@juniorensegelnzh.ch', 'label' => 'J/70'],
        'sce'       => ['mail' => 'sce@juniorensegelnzh.ch', 'label' => 'Segel-Club Enge'],
        'zsc'       => ['mail' => 'zsc@juniorensegelnzh.ch', 'label' => 'Zürcher Segel Club'],
        'zyc'       => ['mail' => 'zyc@juniorensegelnzh.ch', 'label' => 'Zürcher Yacht Club'],
        'allgemein' => ['mail' => 'segeln@juniorensegelnzh.ch', 'label' => 'Allgemeine Frage'],
    ],

    // Absender (muss ein Postfach bei Green sein, z. B. noreply@juniorensegelnzh.ch)
    'absender_mail' => 'no-reply@juniorensegelnzh.ch',
    'absender_name' => 'Junioren Segeln Zürich',

    // SMTP bei Green (Werte aus dem Green-Kundencenter übernehmen)
    'smtp' => [
        'host'       => 'mail.example.ch',   // PLATZHALTER: SMTP-Server aus den Green-Verbindungsdaten
        'port'       => 465,                 // 465 = SSL, 587 = STARTTLS
        'encryption' => 'ssl',               // 'ssl' | 'tls' | 'none' (nur zum lokalen Testen)
        'user'       => 'no-reply@juniorensegelnzh.ch',
        'pass'       => 'PLATZHALTER',
    ],

    // Wohin nach dem Absenden zurückgeleitet wird (nur diese URLs, kein offener Redirect)
    'danke_url'  => 'https://www.juniorensegelnzh.ch/danke.html',
    'fehler_url' => 'https://www.juniorensegelnzh.ch/contact.html#fehler',

    // Erlaubte Herkunft der Formular-Seite (Origin-Header)
    'erlaubte_origins' => [
        'https://www.juniorensegelnzh.ch',
        'https://juniorensegelnzh.ch',
    ],

    // Spam-Schutz
    'max_pro_stunde' => 5,                      // pro IP-Adresse
    'min_sekunden'   => 3,                      // Mindestzeit zwischen Laden und Absenden
    'daten_ordner'   => __DIR__ . '/kontakt-daten', // für die Zähler (gehashte IP), muss beschreibbar sein
];
