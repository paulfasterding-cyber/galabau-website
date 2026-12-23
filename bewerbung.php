<?php
/**
 * Nimmt Bewerbungen von /vertriebler.html entgegen und schickt sie per E-Mail.
 * Aufgebaut wie kontakt.php, aber ohne Sicherungsdatei: Bewerberdaten liegen nur im Postfach.
 */

declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

const EMPFAENGER  = 'paul.web@outlook.de';
const ABSENDER    = 'website@neukundenallianz.de';   // muss zur Domain gehoeren
const MINDESTZEIT = 3000;                            // Millisekunden, schneller ist nur ein Bot

function raus(bool $ok, string $meldung = '', int $code = 200): void {
    http_response_code($code);
    echo json_encode(['ok' => $ok, 'meldung' => $meldung], JSON_UNESCAPED_UNICODE);
    exit;
}

function feld(string $name, int $max): string {
    $wert = $_POST[$name] ?? '';
    return is_string($wert) ? mb_substr(trim($wert), 0, $max) : '';
}

function zeile(string $name, int $max): string {
    return trim((string) preg_replace('/[\x00-\x1F\x7F]+/', ' ', feld($name, $max)));   // Header-Injection verhindern
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    raus(false, 'Nur POST.', 405);
}

// Unsichtbares Feld ausgefuellt: Bot. Freundlich antworten, nichts schicken.
if (feld('website', 200) !== '') {
    raus(true);
}
// Die Dauer misst der Browser selbst, eine falsch gehende Uhr stoert also nicht.
$dauer = feld('dauer', 20);
if ($dauer !== '' && (int) $dauer < MINDESTZEIT) {
    raus(true);
}

$name      = zeile('name', 120);
$telefon   = zeile('telefon', 60);
$email     = zeile('email', 180);
$erfahrung = zeile('erfahrung', 60) ?: 'keine Angabe';
$staerke   = zeile('staerke', 60) ?: 'keine Angabe';
$text      = str_replace(["\r\n", "\r"], "\n", feld('text', 3000));

if ($name === '' || $telefon === '' || $text === '') {
    raus(false, 'Name, Nummer und Text fehlen.', 422);
}
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    raus(false, 'Die E-Mail-Adresse sieht nicht gültig aus.', 422);
}

$zeit = (new DateTimeImmutable('now', new DateTimeZone('Europe/Berlin')))->format('d.m.Y, H:i');
$mail = $email !== '' ? $email : 'keine Angabe';

$inhalt = <<<TEXT
Neue Bewerbung als Vertriebler

Name:       {$name}
Nummer:     {$telefon}
E-Mail:     {$mail}
Erfahrung:  {$erfahrung}
Liegt mehr: {$staerke}

Wann zuletzt jemanden überzeugt:
{$text}

Eingegangen: {$zeit} Uhr
Bei Absage spätestens nach sechs Monaten löschen.
TEXT;

$kopf = [
    'From: Website <' . ABSENDER . '>',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
];
if ($email !== '') {
    $kopf[] = 'Reply-To: ' . $email;
}

$betreff = mb_encode_mimeheader('Neue Bewerbung Vertrieb: ' . $name, 'UTF-8', 'B', "\r\n");

if (!@mail(EMPFAENGER, $betreff, $inhalt, implode("\r\n", $kopf), '-f' . ABSENDER)) {
    raus(false, 'Der Mailversand hat nicht geklappt.', 500);
}
raus(true);
