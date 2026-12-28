# Email-Specht

Version 1.0.1 · created by page437 with assistance from Claude

Du tippst einen Wunschnamen ein, zum Beispiel `baum`. Der Email-Specht klopft bei 39 Adressen von Gratis-Anbietern an und zeigt, wo der Name noch frei ist. Dazu stehen der kostenlose Speicherplatz, ob das Postfach in Thunderbird und anderen Mailprogrammen läuft (IMAP und SMTP) und ob bei der Anmeldung eine Telefonnummer nötig ist.

![Ergebnisliste für den Namen baum](bild.png)

| Farbe | Bedeutung |
|---|---|
| Grün: frei | Dieses Postfach gibt es dort nicht. |
| Gelb: unklar | Der Anbieter gibt keine brauchbare Antwort. Ein Klick auf die Adresse führt zu ihm. |
| Rot: besetzt | Das Postfach gibt es schon, oder der Name ist dort nicht erlaubt (zum Beispiel zu kurz für Gmail). |

## Nur Freemail-Anbieter

Die Liste enthält ausschließlich Anbieter mit kostenlosem Postfach. Reine Bezahldienste wie Posteo, mailbox.org oder Runbox sind nicht dabei. Die GB-Angabe ist immer der **kostenlose** Speicher. `?` heißt: keine verlässliche Angabe gefunden. Bei Gmail und iCloud teilen sich mehrere Dienste diesen Speicher. Stand: Dezember 2026.

## Alle Anbieter

| Adressen | Gratis-GB | IMAP + SMTP | Telefonnummer nötig | Hinweis |
|---|---|---|---|---|
| `vivaldi.net` | 5 | ja | nein | Postfach wird erst nach einiger Aktivität im Konto freigeschaltet |
| `eclipso.de` | 4 | ja | nein |  |
| `murena.io` | 1 | ja | nein |  |
| `gmail.com` | 15 | ja | eventuell |  |
| `outlook.com`, `hotmail.com` | 15 | ja | eventuell |  |
| `freenet.de` | 1 | vermutlich | eventuell |  |
| `seznam.cz`, `email.cz`, `post.cz`, `spoluzaci.cz` | ? | vermutlich | eventuell |  |
| `freemail.hu` | ? | vermutlich | eventuell |  |
| `rambler.ru`, `ro.ru`, `myrambler.ru`, `autorambler.ru` | ? | vermutlich | eventuell | russischer Anbieter |
| `libero.it` | 1,2 | vermutlich | ? |  |
| `mail.de` | 1 | ja | ? |  |
| `mailo.com` | 1 | ja | ? | Gratis-Konto nicht zum Anmelden bei anderen Diensten erlaubt |
| `mail.fr` | 1 | ja | ? |  |
| `ok.de` | ? | vermutlich | ? |  |
| `virgilio.it` | ? | vermutlich | ? |  |
| `wp.pl` | ? | vermutlich | ? |  |
| `interia.pl` | ? | vermutlich | ? |  |
| `ik.me`, `etik.com`, `ikmail.com` | 20 | ja | ja |  |
| `yahoo.com` | 20 | ja | ja |  |
| `icloud.com` | 5 | ja | ja | nur mit Apple-Gerät |
| `gmx.de` | 1 | ja | ja |  |
| `web.de` | 1 | ja | ja |  |
| `t-online.de` | 1 | ja | ja |  |
| `aol.com` | ? | ja | ja |  |
| `naver.com` | ? | vermutlich | ja | koreanischer Anbieter |
| `qq.com`, `foxmail.com` | ? | vermutlich | ja | chinesischer Anbieter, meist Handynummer aus China nötig |
| `163.com`, `126.com`, `yeah.net` | ? | vermutlich | ja | chinesischer Anbieter, meist Handynummer aus China nötig |

- **IMAP + SMTP:** „ja“ heißt, der Anbieter selbst oder Mozilla beschreibt den Zugang. „vermutlich“ heißt, die Server antworten und fremde Anleitungen nennen keine Bezahlpflicht. Bei manchen muss der Zugang erst in den Einstellungen eingeschaltet oder ein eigenes App-Passwort angelegt werden.
- **Telefonnummer:** „nein“ heißt, das Anmeldeformular fragt nicht danach. Anbieter können das jederzeit ändern oder bei Verdacht doch eine Nummer verlangen. In der Oberfläche blendet „nur ohne Telefonnummer“ alle anderen aus.

### Bewusst nicht dabei

- **IMAP und SMTP nur gegen Bezahlung:** Proton, Zoho, Mailfence, directbox, Onet, Yandex, Mail.ru
- **Kein IMAP:** Tuta, i.ua
- **IMAP und SMTP nicht nachweisbar:** Azet, Aliyun, meta.ua, online.ua, dir.bg
- **Zurzeit keine freie Anmeldung:** Disroot (geschlossen), dismail.de (nur mit Einladung), mail.com und gmx.com (nicht aus Deutschland)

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
- **Registrierungsseite:** Bei Outlook und Hotmail wird die Namensprüfung der Anmeldeseite benutzt.

## Grenzen

- **Grün ist keine Garantie.** Manche Anbieter sperren Namen oder geben gelöschte Adressen nicht wieder frei. Sicher ist es erst nach der Registrierung.
- **Einige bleiben gelb.** GMX, web.de, T-Online, Yahoo, AOL und iCloud lehnen Abfragen von privaten Internetanschlüssen meist ab. Das Programm umgeht solche Sperren und Captchas nicht.
- **Nicht zu oft hintereinander prüfen.** Libero, Interia und andere bremsen dann für eine Weile und werden gelb.
- **Port 25 muss offen sein.** Manche Internetanbieter und Firmennetze sperren ihn. Dann bleibt fast alles gelb.
- Der Wunschname und deine IP-Adresse gehen bei der Prüfung an die Anbieter.

## Rechtliches

Das Programm ist dafür gedacht, einen freien Namen für sich selbst zu finden. Es prüft immer nur einen Namen auf einmal, verschickt nichts, knackt nichts und umgeht keine Sperren. Trotzdem können Nutzungsbedingungen einzelner Anbieter automatische Abfragen untersagen. Bitte nicht zum Sammeln oder Überprüfen fremder Adressen verwenden. Jeder nutzt es auf eigene Verantwortung. Dies ist keine Rechtsberatung.

Das Projekt steht in keiner Verbindung zu den genannten Anbietern.

## Anbieter ergänzen

Neue Einträge kommen in `anbieter.py`. Tests ohne Netz: `python3 -m unittest`

Lizenz: siehe [LICENSE](LICENSE)
