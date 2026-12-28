"""Liste der Gratis-Anbieter. Reine Bezahldienste gehören hier nicht hinein.

gb      kostenloser E-Mail-Speicher in GB, None = keine verlässliche Angabe gefunden
weg     Abfrageart aus pruefer.WEGE
gruppe  Domains mit gemeinsamem Server, sie werden nacheinander geprüft
"""


def _a(domains, gb, link, weg="smtp", hinweis="", regel=None):
    domains = domains.split()
    return [{"domain": d, "gb": gb, "link": link, "weg": weg, "gruppe": domains[0],
             "hinweis": hinweis, "regel": regel} for d in domains]


GMAIL = (r"(?=.{6,30}$)[a-z0-9]+(\.[a-z0-9]+)*", "6 bis 30 Zeichen, nur Buchstaben, Ziffern und Punkte")
LIBERO = (r".{6,20}", "6 bis 20 Zeichen")
NETEASE = (r"[a-z][a-z0-9_]{5,17}", "6 bis 18 Zeichen, beginnt mit einem Buchstaben")
RU = "russischer Anbieter, oft Handynummer nötig"
UA = "ukrainischer Anbieter"
CN = "chinesischer Anbieter, meist Handynummer aus China nötig"

ANBIETER = [
    # Deutschland
    *_a("gmx.de", 1, "https://register.gmx.net/"),
    *_a("web.de", 1, "https://register.web.de/"),
    *_a("freenet.de", 1, "https://email.freenet.de/tarife"),
    *_a("t-online.de", 1, "https://www.t-online.de/"),
    *_a("mail.de", 1, "https://mail.de/"),
    *_a("directbox.com", 1.5, "https://www.directbox.com/"),
    *_a("eclipso.de", 4, "https://www.eclipso.de/"),
    *_a("ok.de", None, "https://www.ok.de/"),
    *_a("dismail.de", 2, "https://dismail.de/"),
    *_a("tutamail.com tutanota.com tutanota.de tuta.io keemail.me", 1, "https://app.tuta.com/signup"),
    # International
    *_a("gmail.com", 15, "https://accounts.google.com/signup", regel=GMAIL),
    *_a("outlook.com hotmail.com", 15, "https://signup.live.com/", "microsoft"),
    *_a("yahoo.com", 20, "https://login.yahoo.com/account/create"),
    *_a("aol.com", None, "https://login.aol.com/account/create"),
    *_a("icloud.com", 5, "https://www.icloud.com/mail", hinweis="nur mit Apple-Gerät"),
    *_a("proton.me", 1, "https://account.proton.me/mail/signup"),
    *_a("ik.me etik.com ikmail.com", 20, "https://www.infomaniak.com/de/gratis-email"),
    *_a("zohomail.com zohomail.eu", 5, "https://www.zoho.com/mail/"),
    *_a("vivaldi.net", 5, "https://login.vivaldi.net/profile/id/signup"),
    *_a("murena.io", 1, "https://murena.com/workspace/"),
    *_a("disroot.org", 1, "https://disroot.org/en/services/email", hinweis="Anmeldung wird von Hand freigegeben"),
    *_a("mailfence.com", 0.5, "https://mailfence.com/"),
    *_a("mailo.com", None, "https://www.mailo.com/"),
    *_a("mail.fr", 1, "https://www.mail.fr/"),
    # Italien, Polen, Tschechien, Slowakei, Ungarn, Bulgarien
    *_a("libero.it", 1.2, "https://registrazione.libero.it/", regel=LIBERO),
    *_a("virgilio.it", None, "https://registrazione.virgilio.it/", regel=LIBERO),
    *_a("op.pl onet.pl vp.pl onet.eu", None, "https://poczta.onet.pl/"),
    *_a("wp.pl", None, "https://poczta.wp.pl/", "hand"),
    *_a("interia.pl", None, "https://konto-pocztowe.interia.pl/"),
    *_a("seznam.cz email.cz post.cz spoluzaci.cz", None, "https://registrace.seznam.cz/"),
    *_a("azet.sk", None, "https://registracia.azet.sk/", "azet"),
    *_a("freemail.hu", None, "https://freemail.hu/"),
    *_a("dir.bg", None, "https://mail.dir.bg/"),
    # Osteuropa
    *_a("yandex.com", None, "https://passport.yandex.com/registration", hinweis=RU),
    *_a("mail.ru inbox.ru list.ru bk.ru internet.ru", None, "https://account.mail.ru/signup", "mailru", RU),
    *_a("rambler.ru ro.ru myrambler.ru autorambler.ru", None, "https://id.rambler.ru/", hinweis=RU),
    *_a("i.ua ua.fm email.ua", None, "https://www.i.ua/", hinweis=UA),
    *_a("meta.ua", None, "https://meta.ua/", hinweis=UA),
    *_a("online.ua", None, "https://online.ua/", hinweis=UA),
    # Asien
    *_a("naver.com", None, "https://nid.naver.com/user2/join/agree", hinweis="koreanischer Anbieter, Handynummer nötig"),
    *_a("qq.com foxmail.com", None, "https://mail.qq.com/", hinweis=CN),
    *_a("163.com 126.com yeah.net", None, "https://mail.163.com/", hinweis=CN, regel=NETEASE),
    *_a("aliyun.com", None, "https://mail.aliyun.com/", hinweis=CN),
]
