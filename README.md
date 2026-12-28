# Email-Specht

Version 1.0.0 · created by page437 with assistance from Claude

Du tippst einen Wunschnamen ein, zum Beispiel `baum`. Der Email-Specht klopft bei 69 Adressen von Gratis-Anbietern an und zeigt, wo der Name noch frei ist, samt kostenlosem Speicherplatz.

![Ergebnisliste für den Namen baum](bild.png)

| Farbe | Bedeutung |
|---|---|
| Grün: frei | Dieses Postfach gibt es dort nicht. |
| Gelb: unklar | Der Anbieter gibt keine brauchbare Antwort. Ein Klick auf die Adresse führt zu ihm. |
| Rot: besetzt | Das Postfach gibt es schon, oder der Name ist dort nicht erlaubt (zum Beispiel zu kurz für Gmail). |

## Nur Freemail-Anbieter

Die Liste enthält ausschließlich Anbieter mit kostenlosem Postfach. Reine Bezahldienste wie Posteo, mailbox.org oder Runbox sind nicht dabei. Die GB-Angabe ist immer der **kostenlose** Speicher. `?` heißt: keine verlässliche Angabe gefunden. Bei Gmail und iCloud teilen sich mehrere Dienste diesen Speicher. Stand: Dezember 2026.

mail.com und gmx.com fehlen, weil sie Anmeldungen aus Deutschland ablehnen.

## Starten

Gebraucht werden Python 3.10 oder neuer und das Programm `dig` (Debian/Ubuntu: `sudo apt install bind9-dnsutils`). Getestet unter Debian 13.

```sh
git clone https://github.com/page437/email-specht.git
cd email-specht
python3 email_specht.py          # öffnet die Oberfläche im Browser
python3 email_specht.py baum     # oder direkt im Terminal
```

Die Oberfläche ist nur auf dem eigenen Rechner erreichbar. Gespeichert wird nichts.

## So funktioniert es

- **Mailserver fragen:** Das Programm beginnt eine Zustellung und fragt, ob es den Empfänger gibt. Dann bricht es ab. Es wird nie eine Mail verschickt.
- **Gegenprobe:** Zusätzlich wird ein Zufallsname abgefragt. Nur wenn der Server diesen als unbekannt meldet, zählt seine Antwort. Server, die einfach alles annehmen, werden so nicht fälschlich rot.
- **Registrierungsseite:** Bei Outlook, Hotmail, Mail.ru und Azet wird die Namensprüfung der Anmeldeseite benutzt.

## Grenzen

- **Grün ist keine Garantie.** Manche Anbieter sperren Namen oder geben gelöschte Adressen nicht wieder frei. Sicher ist es erst nach der Registrierung.
- **Einige bleiben gelb.** GMX, web.de, T-Online, Yahoo, AOL und iCloud lehnen Abfragen von privaten Internetanschlüssen meist ab. Das Programm umgeht solche Sperren und Captchas nicht.
- **Nicht zu oft hintereinander prüfen.** Tuta, Libero und andere bremsen dann für eine Weile und werden gelb.
- **Port 25 muss offen sein.** Manche Internetanbieter und Firmennetze sperren ihn. Dann bleibt fast alles gelb.
- Der Wunschname und deine IP-Adresse gehen bei der Prüfung an die Anbieter.

## Rechtliches

Das Programm ist dafür gedacht, einen freien Namen für sich selbst zu finden. Es prüft immer nur einen Namen auf einmal, verschickt nichts, knackt nichts und umgeht keine Sperren. Trotzdem können Nutzungsbedingungen einzelner Anbieter automatische Abfragen untersagen. Bitte nicht zum Sammeln oder Überprüfen fremder Adressen verwenden. Jeder nutzt es auf eigene Verantwortung. Dies ist keine Rechtsberatung.

Das Projekt steht in keiner Verbindung zu den genannten Anbietern.

## Anbieter ergänzen

Neue Einträge kommen in `anbieter.py`. Tests ohne Netz: `python3 -m unittest`

Lizenz: siehe [LICENSE](LICENSE)
