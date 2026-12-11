<?php
/**
 * Kontaktformular juniorensegelnzh.ch
 *
 * Nimmt das Formular von contact.html entgegen, wählt die Empfängeradresse
 * serverseitig nach Thema und verschickt die Nachricht per SMTP (Green-Hosting
 * des Segel-Club Enge). Es werden keine Nachrichten gespeichert.
 *
 * Konfiguration: kontakt-config.php (siehe kontakt-config.example.php).
 */
declare(strict_types=1);

$cfg = require __DIR__ . '/kontakt-config.php';

function weiter(string $url): never
{
    // Englisches Formular (en/contact.html) sendet lang=en -> Danke-/Fehlerseite unter /en/
    if (($_POST['lang'] ?? '') === 'en') {
        $url = preg_replace('~^(https?://[^/]+/)(?!en/)~', '$1en/', $url, 1);
    }
    header('Location: ' . $url, true, 303);
    exit;
}

function fehler(array $cfg, string $grund): never
{
    error_log('kontakt.php: ' . $grund);
    weiter($cfg['fehler_url']);
}

// Nur POST
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    http_response_code(405);
    header('Allow: POST');
    exit;
}

// Herkunft prüfen (Browser senden Origin bei POST)
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && !in_array($origin, $cfg['erlaubte_origins'], true)) {
    fehler($cfg, 'fremde Herkunft');
}

// Honeypot: Bots füllen das versteckte Feld aus -> still "Danke" zeigen
if (trim((string)($_POST['website'] ?? '')) !== '') {
    weiter($cfg['danke_url']);
}

// Zeitprüfung: zu schnell abgeschickt = Bot
$ts = (int)($_POST['ts'] ?? 0);
$jetzt = time();
if ($ts <= 0 || $jetzt - $ts < $cfg['min_sekunden'] || $jetzt - $ts > 6 * 3600) {
    weiter($cfg['danke_url']);
}

// Eingaben
$thema     = (string)($_POST['thema'] ?? '');
$name      = trim((string)($_POST['name'] ?? ''));
$email     = trim((string)($_POST['email'] ?? ''));
$alter     = trim((string)($_POST['alter'] ?? ''));
$nachricht = trim((string)($_POST['nachricht'] ?? ''));

if (!isset($cfg['empfaenger'][$thema])) {
    fehler($cfg, 'unbekanntes Thema');
}
if ($name === '' || mb_strlen($name) > 100 || preg_match('/[\r\n]/', $name)) {
    fehler($cfg, 'Name ungültig');
}
if (mb_strlen($email) > 200 || preg_match('/[\r\n]/', $email) || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    fehler($cfg, 'E-Mail ungültig');
}
if ($alter !== '' && !preg_match('/^\d{1,2}$/', $alter)) {
    fehler($cfg, 'Alter ungültig');
}
if ($nachricht === '' || mb_strlen($nachricht) > 5000) {
    fehler($cfg, 'Nachricht ungültig');
}

// Rate-Limit pro IP (nur gehasht gespeichert, Einträge älter als 1 h verfallen)
if (!rate_limit_ok($cfg)) {
    fehler($cfg, 'Rate-Limit');
}

$ziel = $cfg['empfaenger'][$thema];
$betreff = 'Anfrage ' . $ziel['label'] . ' – juniorensegelnzh.ch';
$text = "Neue Anfrage über das Kontaktformular auf juniorensegelnzh.ch\n\n"
      . "Thema: {$ziel['label']}\n"
      . "Name: {$name}\n"
      . "E-Mail: {$email}\n"
      . ($alter !== '' ? "Alter des Kindes: {$alter}\n" : '')
      . "\n" . $nachricht . "\n\n"
      . "--\nAntworten geht direkt an {$email}.\n";

try {
    smtp_senden($cfg, $ziel['mail'], $email, $betreff, $text);
} catch (Throwable $e) {
    fehler($cfg, 'Versand fehlgeschlagen: ' . $e->getMessage());
}

weiter($cfg['danke_url']);

// ---------------------------------------------------------------------------

function rate_limit_ok(array $cfg): bool
{
    $ordner = $cfg['daten_ordner'];
    if (!is_dir($ordner) && !@mkdir($ordner, 0700, true)) {
        return true; // ohne Ordner kein Limit, aber Versand nicht blockieren
    }
    $datei = $ordner . '/zaehler.json';
    $fh = fopen($datei, 'c+');
    if ($fh === false) {
        return true;
    }
    flock($fh, LOCK_EX);
    $daten = json_decode((string)stream_get_contents($fh), true) ?: [];
    $jetzt = time();
    $schluessel = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . date('Y-m-d') . '|' . __FILE__);
    foreach ($daten as $k => $zeiten) {
        $daten[$k] = array_values(array_filter($zeiten, fn($t) => $jetzt - $t < 3600));
        if ($daten[$k] === []) {
            unset($daten[$k]);
        }
    }
    $ok = count($daten[$schluessel] ?? []) < $cfg['max_pro_stunde'];
    if ($ok) {
        $daten[$schluessel][] = $jetzt;
    }
    ftruncate($fh, 0);
    rewind($fh);
    fwrite($fh, json_encode($daten));
    flock($fh, LOCK_UN);
    fclose($fh);
    return $ok;
}

function smtp_senden(array $cfg, string $an, string $antwortAn, string $betreff, string $text): void
{
    $s = $cfg['smtp'];
    $kontext = stream_context_create(['ssl' => ['verify_peer' => true, 'verify_peer_name' => true]]);
    $adresse = ($s['encryption'] === 'ssl' ? 'ssl://' : 'tcp://') . $s['host'] . ':' . $s['port'];
    $sock = @stream_socket_client($adresse, $errno, $errstr, 15, STREAM_CLIENT_CONNECT, $kontext);
    if ($sock === false) {
        throw new RuntimeException("Verbindung fehlgeschlagen: $errstr");
    }
    stream_set_timeout($sock, 15);

    $lesen = function (array $erwartet) use ($sock): string {
        $antwort = '';
        while (($zeile = fgets($sock, 515)) !== false) {
            $antwort .= $zeile;
            if (strlen($zeile) < 4 || $zeile[3] === ' ') {
                break;
            }
        }
        $code = (int)substr($antwort, 0, 3);
        if (!in_array($code, $erwartet, true)) {
            throw new RuntimeException('SMTP: ' . trim($antwort));
        }
        return $antwort;
    };
    $senden = function (string $befehl, array $erwartet) use ($sock, $lesen): string {
        fwrite($sock, $befehl . "\r\n");
        return $lesen($erwartet);
    };

    $hostname = 'juniorensegelnzh.ch';
    $lesen([220]);
    $senden("EHLO $hostname", [250]);
    if ($s['encryption'] === 'tls') {
        $senden('STARTTLS', [220]);
        if (!stream_socket_enable_crypto($sock, true, STREAM_CRYPTO_METHOD_TLS_CLIENT)) {
            throw new RuntimeException('STARTTLS fehlgeschlagen');
        }
        $senden("EHLO $hostname", [250]);
    }
    if ($s['user'] !== '') {
        $senden('AUTH LOGIN', [334]);
        $senden(base64_encode($s['user']), [334]);
        $senden(base64_encode($s['pass']), [235]);
    }
    $senden('MAIL FROM:<' . $cfg['absender_mail'] . '>', [250]);
    $senden('RCPT TO:<' . $an . '>', [250, 251]);
    $senden('DATA', [354]);

    $kopf = [
        'Date: ' . date('r'),
        'From: ' . mb_encode_mimeheader($cfg['absender_name'], 'UTF-8') . ' <' . $cfg['absender_mail'] . '>',
        'To: <' . $an . '>',
        'Reply-To: <' . $antwortAn . '>',
        'Subject: ' . mb_encode_mimeheader($betreff, 'UTF-8'),
        'Message-ID: <' . bin2hex(random_bytes(16)) . '@juniorensegelnzh.ch>',
        'MIME-Version: 1.0',
        'Content-Type: text/plain; charset=UTF-8',
        'Content-Transfer-Encoding: base64',
    ];
    $daten = implode("\r\n", $kopf) . "\r\n\r\n" . chunk_split(base64_encode($text), 76, "\r\n");
    fwrite($sock, $daten . ".\r\n");
    $lesen([250]);
    $senden('QUIT', [221]);
    fclose($sock);
}
