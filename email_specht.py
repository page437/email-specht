#!/usr/bin/env python3
"""Email-Specht: Wo ist mein Wunschname als kostenlose E-Mail-Adresse noch frei?

created by page437 with assistance from Claude
"""
import http.server
import json
import pathlib
import re
import sys
import threading
import urllib.parse
import webbrowser
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from anbieter import ANBIETER
from pruefer import BELEGT, FREI, UNKLAR, helo_name, pruefe

VERSION = "1.0.1"
ORDNER = pathlib.Path(__file__).resolve().parent
UMLAUTE = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", " ": "."})
TELEFON = {"nein": "nein", "evtl": "evtl.", "ja": "ja", None: "?"}
REIHE = {FREI: 0, UNKLAR: 1, BELEGT: 2}
_ein_lauf = threading.Lock()


def saeubern(roh):
    name = roh.strip().lower().split("@")[0].translate(UMLAUTE)
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9._-]{0,28}[a-z0-9])?", name) or ".." in name:
        raise ValueError("Bitte 1 bis 30 Zeichen: Buchstaben, Ziffern, Punkt, Minus oder Unterstrich.")
    return name


def _einer(a, name, schloss):
    basis = {k: a[k] for k in ("domain", "gb", "imap", "telefon", "link", "hinweis")}
    regel = a.get("regel")
    if regel and not re.fullmatch(regel[0], name):
        return {**basis, "status": BELEGT, "grund": "Name dort nicht erlaubt: " + regel[1]}
    with schloss:  # Domains desselben Anbieters nacheinander, sonst bremst er uns aus
        status, grund = pruefe(a["domain"], name, a["weg"])
    return {**basis, "status": status, "grund": grund}


def alle(name):
    """Liefert die Ergebnisse, sobald sie eintreffen."""
    helo_name()
    schloesser = defaultdict(threading.Lock)
    pool = ThreadPoolExecutor(32)
    try:
        for f in as_completed([pool.submit(_einer, a, name, schloesser[a["gruppe"]]) for a in ANBIETER]):
            yield f.result()
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def sortiert(liste):
    return sorted(liste, key=lambda e: (REIHE[e["status"]], -(e["gb"] or 0), e["domain"]))


class Seite(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _kopf(self, code, typ):
        self.send_response(code)
        self.send_header("Content-Type", typ + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def do_GET(self):
        # Nur direkte Aufrufe von diesem Rechner, nicht über fremde Webseiten.
        if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost") or \
                self.headers.get("Sec-Fetch-Site", "none") not in ("none", "same-origin"):
            return self._kopf(403, "text/plain")
        u = urllib.parse.urlsplit(self.path)
        if u.path == "/":
            self._kopf(200, "text/html")
            self.wfile.write((ORDNER / "seite.html").read_text("utf-8").replace("{{VERSION}}", VERSION).encode())
        elif u.path == "/pruefen":
            self._pruefen(urllib.parse.parse_qs(u.query).get("name", [""])[0])
        else:
            self._kopf(404, "text/plain")

    def _pruefen(self, roh):
        self._kopf(200, "application/x-ndjson")

        def sende(d):
            self.wfile.write((json.dumps(d, ensure_ascii=False) + "\n").encode())
            self.wfile.flush()
        try:
            try:
                name = saeubern(roh)
            except ValueError as e:
                return sende({"fehler": str(e)})
            if not _ein_lauf.acquire(timeout=5):
                return sende({"fehler": "Es läuft noch eine Prüfung. Bitte kurz warten."})
            try:
                sende({"name": name, "anzahl": len(ANBIETER)})
                for e in alle(name):
                    sende(e)
            finally:
                _ein_lauf.release()
        except (BrokenPipeError, ConnectionResetError):
            pass


def terminal(roh):
    name = saeubern(roh)
    farbe = {FREI: "\033[32m", UNKLAR: "\033[33m", BELEGT: "\033[31m"}
    bunt = sys.stdout.isatty()
    liste = []
    for e in alle(name):
        liste.append(e)
        print(f"\r{len(liste)} von {len(ANBIETER)} geprüft", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
    for e in sortiert(liste):
        gb = f"{e['gb']:g} GB" if e["gb"] else "? GB"
        marke = f"{e['status']:<7}"
        if bunt:
            marke = farbe[e["status"]] + marke + "\033[0m"
        print(f"{marke} {name + '@' + e['domain']:<42} {gb:>8}  "
              f"Telefon: {TELEFON[e['telefon']]:<7} IMAP/SMTP: {e['imap']:<11} {e['grund'][:60]}")
    print(", ".join(f"{sum(e['status'] == s for e in liste)} {s}" for s in (FREI, BELEGT, UNKLAR)))


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print("email_specht.py          öffnet die Oberfläche im Browser\n"
              "email_specht.py NAME     prüft NAME direkt im Terminal\n"
              "email_specht.py --version")
    elif args and args[0] == "--version":
        print(VERSION)
    elif args:
        try:
            terminal(args[0])
        except ValueError as e:
            sys.exit(str(e))
    else:
        server = None
        for port in (8437, 0):
            try:
                server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Seite)
                break
            except OSError:
                continue
        server.daemon_threads = True
        adresse = f"http://127.0.0.1:{server.server_port}/"
        print(f"Email-Specht {VERSION} läuft: {adresse}   (Beenden mit Strg+C)", flush=True)
        webbrowser.open(adresse)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print()


if __name__ == "__main__":
    main()
