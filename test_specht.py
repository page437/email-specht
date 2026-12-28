"""Tests ohne Netz: python3 -m unittest"""
import unittest
from unittest import mock

import email_specht
import pruefer as p
from anbieter import ANBIETER


def server(namen, unbekannt=(550, "5.1.1 User unknown")):
    return lambda domain, name: namen.get(name, unbekannt)


class Deutung(unittest.TestCase):
    def lauf(self, antworten):
        p._proben.clear()
        with mock.patch.object(p, "frage", antworten), mock.patch.object(p, "mx_server", lambda d: [d]), \
                mock.patch.object(p.time, "sleep"):
            return p.smtp("beispiel.de", "baum")[0]

    def test_frei(self):
        self.assertEqual(self.lauf(server({})), p.FREI)

    def test_belegt(self):
        self.assertEqual(self.lauf(server({"baum": (250, "ok")})), p.BELEGT)

    def test_server_nimmt_alles(self):
        self.assertEqual(self.lauf(server({}, (250, "ok"))), p.UNKLAR)

    def test_anschluss_gesperrt(self):
        self.assertEqual(self.lauf(server({}, (554, "5.7.1 blocked using Spamhaus"))), p.UNKLAR)

    def test_indirekt_belegt(self):
        self.assertEqual(self.lauf(server({"baum": (554, "5.7.1 blocked using Abusix")})), p.BELEGT)

    def test_deaktiviert(self):
        self.assertEqual(self.lauf(server({"baum": (550, "Mailbox is frozen")})), p.BELEGT)

    def test_bremse(self):
        self.assertEqual(self.lauf(server({}, (550, "Recipient address rejected: Too many requests"))), p.UNKLAR)

    def test_unverstaendlich(self):
        self.assertEqual(self.lauf(server({"baum": (550, "ACL.7 rejected")})), p.UNKLAR)

    def test_keine_antwort(self):
        self.assertEqual(self.lauf(server({}, (0, "keine Antwort"))), p.UNKLAR)


class Eingabe(unittest.TestCase):
    def test_saeubern(self):
        self.assertEqual(email_specht.saeubern(" Jörg Groß@gmx.de "), "joerg.gross")
        for schlecht in ("", "a..b", ".a", "a\r\nDATA", "x" * 31, "a>b"):
            with self.assertRaises(ValueError):
                email_specht.saeubern(schlecht)

    def test_liste(self):
        self.assertEqual(len({a["domain"] for a in ANBIETER}), len(ANBIETER))
        self.assertTrue(all(a["weg"] in p.WEGE and a["link"].startswith("https://") for a in ANBIETER))

    def test_angaben(self):
        for a in ANBIETER:
            self.assertIn(a["imap"], ("ja", "vermutlich"))
            self.assertIn(a["telefon"], email_specht.TELEFON)

    def test_sortierung(self):
        e = [{"status": s, "gb": g, "domain": "d"} for s, g in (("belegt", 20), ("frei", None), ("unklar", 9), ("frei", 5))]
        self.assertEqual([(x["status"], x["gb"]) for x in email_specht.sortiert(e)],
                         [("frei", 5), ("frei", None), ("unklar", 9), ("belegt", 20)])


if __name__ == "__main__":
    unittest.main()
