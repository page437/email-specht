"""Liste der Gratis-Anbieter, deren kostenloses Postfach IMAP und SMTP erlaubt.

gb      kostenloser E-Mail-Speicher in GB, None = keine verlässliche Angabe gefunden
imap    "ja" = vom Anbieter selbst oder von Mozilla beschrieben,
        "vermutlich" = Server antwortet, fremde Anleitungen nennen keine Bezahlpflicht
telefon "nein" = Anmeldeformular fragt nicht danach, "ja" = wird verlangt,
        "evtl" = kann verlangt werden, None = nicht herausgefunden
weg     Abfrageart aus pruefer.WEGE
gruppe  Domains mit gemeinsamem Server, sie werden nacheinander geprüft
"""


def _a(domains, gb, imap, telefon, link, weg="smtp", hinweis="", regel=None):
    domains = domains.split()
    return [{"domain": d, "gb": gb, "imap": imap, "telefon": telefon, "link": link, "weg": weg,
             "gruppe": domains[0], "hinweis": hinweis, "regel": regel} for d in domains]


GMAIL = (r"(?=.{6,30}$)[a-z0-9]+(\.[a-z0-9]+)*", "6 bis 30 Zeichen, nur Buchstaben, Ziffern und Punkte")
LIBERO = (r".{6,20}", "6 bis 20 Zeichen")
NETEASE = (r"[a-z][a-z0-9_]{5,17}", "6 bis 18 Zeichen, beginnt mit einem Buchstaben")
CN = "chinesischer Anbieter, meist Handynummer aus China nötig"
JA, WOHL = "ja", "vermutlich"

ANBIETER = [
    # Deutschland
    *_a("eclipso.de", 4, JA, "nein", "https://www.eclipso.de/signup/tariff-5"),
    *_a("gmx.de", 1, JA, "ja", "https://register.gmx.net/"),
    *_a("web.de", 1, JA, "ja", "https://register.web.de/"),
    *_a("t-online.de", 1, JA, "ja", "https://www.telekom.de/e-mail"),
    *_a("mail.de", 1, JA, None, "https://signup.mail.de/de/"),
    *_a("freenet.de", 1, WOHL, "evtl", "https://email.freenet.de/tarife"),
    *_a("ok.de", None, WOHL, None, "https://www.ok.de/"),
    # International
    *_a("murena.io", 1, JA, "nein", "https://murena.io/signup"),
    *_a("vivaldi.net", 5, JA, "nein", "https://login.vivaldi.net/profile/id/signup",
        hinweis="Postfach wird erst nach einiger Aktivität im Konto freigeschaltet"),
    *_a("mailo.com", 1, JA, None, "https://www.mailo.com/mailo/auth/create.php",
        hinweis="Gratis-Konto nicht zum Anmelden bei anderen Diensten erlaubt"),
    *_a("mail.fr", 1, JA, None, "https://signup.mail.fr/fr/"),
    *_a("ik.me etik.com ikmail.com", 20, JA, "ja", "https://www.infomaniak.com/de/gratis-email"),
    *_a("gmail.com", 15, JA, "evtl", "https://accounts.google.com/signup", regel=GMAIL),
    *_a("outlook.com hotmail.com", 15, JA, "evtl", "https://signup.live.com/", "microsoft"),
    *_a("yahoo.com", 20, JA, "ja", "https://login.yahoo.com/account/create"),
    *_a("aol.com", None, JA, "ja", "https://login.aol.com/account/create"),
    *_a("icloud.com", 5, JA, "ja", "https://www.icloud.com/mail", hinweis="nur mit Apple-Gerät"),
    # Italien, Polen, Tschechien, Ungarn
    *_a("libero.it", 1.2, WOHL, None, "https://registrazione.libero.it/", regel=LIBERO),
    *_a("virgilio.it", None, WOHL, None, "https://registrazione.virgilio.it/", regel=LIBERO),
    *_a("wp.pl", None, WOHL, None, "https://poczta.wp.pl/", "hand"),
    *_a("interia.pl", None, WOHL, None, "https://konto-pocztowe.interia.pl/"),
    *_a("seznam.cz email.cz post.cz spoluzaci.cz", None, WOHL, "evtl", "https://registrace.seznam.cz/"),
    *_a("freemail.hu", None, WOHL, "evtl", "https://accounts.freemail.hu/a/register"),
    # Russland, Asien
    *_a("rambler.ru ro.ru myrambler.ru autorambler.ru", None, WOHL, "evtl", "https://id.rambler.ru/",
        hinweis="russischer Anbieter"),
    *_a("naver.com", None, WOHL, "ja", "https://nid.naver.com/user2/join/agree", hinweis="koreanischer Anbieter"),
    *_a("qq.com foxmail.com", None, WOHL, "ja", "https://mail.qq.com/", hinweis=CN),
    *_a("163.com 126.com yeah.net", None, WOHL, "ja", "https://mail.163.com/", hinweis=CN, regel=NETEASE),
]
