"""Prüfkern: fragt Anbieter, ob eine Adresse vergeben ist. Es wird nie eine Mail verschickt."""
import json
import random
import re
import socket
import string
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar

FREI, BELEGT, UNKLAR = "frei", "belegt", "unklar"
AGENT = "Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0"

# Der Server lehnt den Anschluss ab, sagt also nichts über die Adresse.
GESPERRT = re.compile(
    r"block|black|spamhaus|abusix|dynamic|dialup|\bpbl\b|\brbl\b|\bdnsbl\b|reputation|policy|"
    r"(?<!relaying )denied|helo|greylist|\bsender\b|client host|your ip|too many|limit|refused|upgrading|"
    r"TSS09|not accept email|assistance", re.I)
KLAR_FREI = re.compile(r"no such (local )?(user|mailbox)|user unknown|no mailbox by that name|address does not exist", re.I)
BREMSE = re.compile(r"too many|limit|throttl|try (again )?later", re.I)
UNBEKANNT = re.compile(
    r"5\.1\.1|no such (local )?user|no such|unknown|not found|not exist|doesn?'?t exist|dosn't|invalid recipient|"
    r"unrouteable|does not match|no mailbox|user .*reject|mailbox unavailable|inactive|"
    r"recipient.*(reject|invalid)", re.I)


VERGEBEN = re.compile(r"disabled|suspend|frozen|banned|recipient not found|over ?quota|mailbox full", re.I)


def zufallsname():
    return "q" + "".join(random.choices(string.ascii_lowercase, k=8)) + "".join(random.choices(string.digits, k=3))


# ---------------------------------------------------------------- Mailserver
_mx, _helo, _sperre = {}, None, threading.Lock()


def mx_server(domain):
    if domain not in _mx:
        try:
            aus = subprocess.run(["dig", "+short", "+time=3", "+tries=2", "MX", domain],
                                 capture_output=True, text=True, timeout=10).stdout
        except (OSError, subprocess.TimeoutExpired):
            aus = ""
        paare = [z.split() for z in aus.splitlines() if re.match(r"\d+ \S+$", z)]
        server = [h.rstrip(".") for _, h in sorted(paare, key=lambda p: int(p[0]))]
        if not server:
            return []
        _mx[domain] = server
    return _mx[domain]


class Verbindung:
    def __init__(self, host, zeit=10):
        self.s = socket.create_connection((host, 25), min(zeit, 5))
        self.s.settimeout(zeit)
        self.f = self.s.makefile("rb")

    def lies(self):
        text = []
        while True:
            z = self.f.readline().decode("latin1").strip()
            if not z:
                return 0, "Verbindung getrennt"
            text.append(z[4:])
            if z[3:4] != "-":
                return (int(z[:3]) if z[:3].isdigit() else 0), " ".join(text)

    def sag(self, zeile):
        self.s.sendall((zeile + "\r\n").encode("ascii"))
        return self.lies()

    def zu(self):
        try:
            self.s.sendall(b"QUIT\r\n")
        except OSError:
            pass
        self.f.close()
        self.s.close()


def helo_name():
    """Der echte Rechnername des Anschlusses; viele Server verlangen einen, der existiert."""
    global _helo
    with _sperre:
        if _helo is None:
            _helo = "localhost.localdomain"
            try:
                # Nur IPv4: dafür hat praktisch jeder Anschluss einen Namen beim Provider.
                ziel = socket.getaddrinfo("gmail-smtp-in.l.google.com", 25, socket.AF_INET)[0][4][0]
                v = Verbindung(ziel, 6)
                v.lies()
                _, text = v.sag("EHLO localhost.localdomain")
                v.zu()
                ip = re.search(r"\[([0-9.]+)\]", text).group(1)
                name = subprocess.run(["dig", "+short", "+time=3", "-x", ip], capture_output=True,
                                      text=True, timeout=8).stdout.split()
                if name and "." in name[0].rstrip("."):
                    _helo = name[0].rstrip(".")
            except (OSError, AttributeError, subprocess.TimeoutExpired):
                pass
        return _helo


def frage(domain, name):
    """Ein RCPT TO in eigener Verbindung. Liefert (Code, Text)."""
    antwort = (0, "kein Mailserver")
    for host in mx_server(domain)[:2]:
        v = None
        try:
            v = Verbindung(host)
            antwort = v.lies()
            if antwort[0] != 220:
                continue
            v.sag("EHLO " + helo_name())
            antwort = v.sag("MAIL FROM:<>")
            if antwort[0] != 250:
                continue
            antwort = v.sag(f"RCPT TO:<{name}@{domain}>")
            if antwort[0] and not (antwort[0] >= 400 and GESPERRT.search(antwort[1])):
                return antwort
        except TimeoutError:
            antwort = (0, "keine Antwort")
        except OSError:
            antwort = (0, "keine Verbindung")
        finally:
            if v:
                v.zu()
    return antwort


def glatt(text, name, domain):
    """Entfernt alles, was sich von Anfrage zu Anfrage ändert."""
    text = re.sub(r"(?=\S*[a-z])(?=\S*[A-Z])(?=\S*\d)[^\s<>@]{10,}", " ", text)  # Vorgangsnummern
    text = text.lower().replace(name.lower(), "*").replace(domain, "")
    text = re.sub(r"https?://\S+|\[.*?\]|\s-\s.*", " ", text)
    return " ".join(w for w in re.sub(r"[^\w*.@:/ -]", " ", text).split()
                    if w == "*" or not (re.search(r"\d", w) and len(w) > 7) and not re.search(r"[\w-]{18,}", w))


def _stabil(domain, name):
    """Wie frage(), wiederholt aber einmal, wenn der Server nur vertröstet."""
    code, text = frage(domain, name)
    if text != "keine Antwort" and (code == 0 or 400 <= code < 500) and not BREMSE.search(text):
        time.sleep(7 if "unverified" in text else 1)
        code, text = frage(domain, name)
    return code, text


_proben = {}


def _probe(domain):
    """Antwort auf einen Zufallsnamen; Domains mit gleichem Mailserver teilen sie sich 5 Minuten."""
    schluessel = tuple(sorted(mx_server(domain))) or domain
    alt = _proben.get(schluessel)
    if alt and time.time() - alt[0] < 300:
        return alt[1:]
    name = zufallsname()
    code, text = _stabil(domain, name)
    ergebnis = (code, text, glatt(text, name, domain))
    if _gibt_es_nicht(code, text):
        _proben[schluessel] = (time.time(), *ergebnis)
    return ergebnis


def _gibt_es_nicht(code, text):
    return code >= 500 and not GESPERRT.search(text) and bool(UNBEKANNT.search(text))


def smtp(domain, name):
    code, text = _stabil(domain, name)
    if code == 0:
        return UNKLAR, text
    if 200 <= code < 300:
        # Gegenprobe immer auf derselben Domain: Nimmt der Server alles an, sagt das Ja nichts.
        if _gibt_es_nicht(*_stabil(domain, zufallsname())):
            return BELEGT, "Postfach existiert"
        return UNKLAR, "Server verrät nicht, welche Adressen es gibt"
    if code >= 400 and BREMSE.search(text):
        return UNKLAR, "Anbieter bremst gerade, später noch einmal versuchen"
    pcode, ptext, pglatt = _probe(domain)
    if not _gibt_es_nicht(pcode, ptext):
        if code >= 400 and GESPERRT.search(text):
            return UNKLAR, "Anbieter lehnt Abfragen von diesem Anschluss ab"
        return UNKLAR, "Server verrät nicht, welche Adressen es gibt"
    if VERGEBEN.search(text):
        return BELEGT, "vergeben, aber gesperrt oder deaktiviert"
    if _gibt_es_nicht(code, text) and KLAR_FREI.search(text) or \
            code == pcode and glatt(text, name, domain) == pglatt:
        return FREI, "Postfach existiert nicht"
    if code >= 500 and GESPERRT.search(text):
        # Manche Server prüfen erst die Adresse, dann den Absender: Der Zufallsname ist
        # "unbekannt", der Wunschname scheitert erst danach. Nur gültig, wenn es sich wiederholt.
        code, text = frage(domain, name)
        if code >= 500 and GESPERRT.search(text) and _gibt_es_nicht(*frage(domain, zufallsname())):
            return BELEGT, "Postfach existiert (indirekt erkannt)"
    return UNKLAR, text


# ---------------------------------------------------------------- Webabfragen
def oeffner():
    o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
    o.addheaders = [("User-Agent", AGENT)]
    return o


def hole(url, daten=None, kopf=None, o=None):
    r = urllib.request.Request(url, daten, kopf or {})
    with (o or oeffner()).open(r, timeout=12) as a:
        return a.read().decode("utf-8", "replace")


def mailru(domain, name):
    d = json.loads(hole("https://account.mail.ru/api/v1/user/exists?" +
                        urllib.parse.urlencode({"email": f"{name}@{domain}"})))
    da = d.get("body", {}).get("exists") if isinstance(d.get("body"), dict) else None
    return (BELEGT if da else FREI if da is False else UNKLAR), "Registrierungsseite"


def azet(domain, name):
    d = json.loads(hole("https://registracia.azet.sk/check-username?" + urllib.parse.urlencode({"nick": name})))
    if d.get("available") is True:
        return FREI, "Registrierungsseite"
    return (BELEGT if d.get("reason") == "taken" else UNKLAR), "Registrierungsseite"


def microsoft(domain, name):
    o = oeffner()
    seite = hole("https://signup.live.com/signup", o=o)
    kanari = json.loads('"' + re.search(r'"apiCanary":"(.*?)"', seite).group(1) + '"')
    d = json.loads(hole("https://signup.live.com/API/CheckAvailableSigninNames",
                        json.dumps({"signInName": f"{name}@{domain}", "includeSuggestions": False}).encode(),
                        {"canary": kanari, "Content-Type": "application/json"}, o))
    if d.get("isAvailable") is True:
        return FREI, "Registrierungsseite"
    code = str(d.get("error", {}).get("code"))
    if d.get("isAvailable") is False or code == "1058":
        return BELEGT, "Registrierungsseite"
    return UNKLAR, "Microsoft-Code " + code


def hand(domain, name):
    """Für Server, die jede Adresse annehmen: Nachfragen kostet nur Zeit."""
    return UNKLAR, "Server verrät nicht, welche Adressen es gibt"


WEGE = {"smtp": smtp, "hand": hand, "mailru": mailru, "azet": azet, "microsoft": microsoft}


def pruefe(domain, name, weg="smtp"):
    try:
        return WEGE[weg](domain, name)
    except (OSError, ValueError, AttributeError, KeyError) as e:
        return UNKLAR, f"Abfrage fehlgeschlagen ({type(e).__name__})"
