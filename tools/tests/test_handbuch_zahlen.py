"""Die Zahlen zu den Handbüchern stehen von Hand an mehreren Stellen; diese Tests halten sie zusammen.

Quelle der Wahrheit ist die erzeugte Handbuchseite (handbuch-*.html, von tools/handbuch-web.py aus dem
Handbuch selbst gelesen). Gegen sie geprüft werden die Übersicht (HANDBUECHER und WEITERE in
tools/pages/handbuecher.py) und die englische Seite en/manuals.html (en_manuals() in
tools/pages/angebot.py).
"""
import importlib.util
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "tools")
sys.path.insert(0, TOOLS)


def lade(name, pfad):
    spec = importlib.util.spec_from_file_location(name, pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


handbuecher = lade("handbuecher", os.path.join(TOOLS, "pages", "handbuecher.py"))
handbuch_web = lade("handbuch_web", os.path.join(TOOLS, "handbuch-web.py"))

FERTIG = [h for h in handbuecher.HANDBUECHER + handbuecher.WEITERE if h["claim"]]


def lies(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return f.read()


def angaben(seite):
    """Kapitel, Abbildungen, Stand und App-Version, wie sie auf der Handbuchseite stehen."""
    text = lies(seite)
    kapitel = re.search(r"<summary>Inhalt · (\d+) Kapitel</summary>", text)
    bilder = re.search(r'<meta name="description" content="[^"]*?\d+ Kapitel mit (\d+) Abbildungen',
                       text)
    stand = re.search(r"<b>Stand</b> ([^<]+)</span>", text)
    app = re.search(r"<b>App-Version</b> ([^<]+)</span>", text)
    for name, m in (("Kapitel", kapitel), ("Abbildungen", bilder), ("Stand", stand),
                    ("App-Version", app)):
        if not m:
            raise AssertionError(f"{seite}: {name} nicht gefunden")
    return int(kapitel.group(1)), int(bilder.group(1)), stand.group(1), app.group(1)


class TestUebersichtPasstZuDenHandbuchseiten(unittest.TestCase):
    def test_es_gibt_fertige_handbuecher(self):
        self.assertGreaterEqual(len(FERTIG), 4)

    def test_kapitel_abbildungen_stand_und_app_stimmen(self):
        for h in FERTIG:
            with self.subTest(handbuch=h["titel"]):
                kapitel, bilder, stand, app = angaben(h["seite"])
                self.assertEqual(h["kapitel"], kapitel)
                self.assertEqual(h["abbildungen"], bilder)
                self.assertEqual(h["stand"], stand)
                # Die Übersicht nennt die Version ohne Build, die Handbuchseite mit: „1.2.0 (218)“.
                self.assertEqual(h["app"], app.split(" ")[0])

    def test_pdf_liegt_dort_wo_die_kachel_hinzeigt(self):
        for h in FERTIG:
            with self.subTest(handbuch=h["titel"]):
                self.assertTrue(os.path.isfile(os.path.join(REPO, h["pdf"])), h["pdf"])
                self.assertIn(f'href="{h["pdf"]}" download', lies(h["seite"]))


class TestEnglischeSeitePasstZuDenHandbuchseiten(unittest.TestCase):
    def setUp(self):
        self.seite = lies("en/manuals.html")

    def test_jedes_fertige_handbuch_steht_mit_seinen_zahlen_dort(self):
        for h in FERTIG:
            with self.subTest(handbuch=h["titel"]):
                kapitel, bilder, _, _ = angaben(h["seite"])
                eintrag = re.search(r'<li><a href="\.\./' + re.escape(h["seite"]) +
                                    r'">.*?(\d+) chapters,\s+(\d+) figures.*?href="\.\./' +
                                    re.escape(h["pdf"]) + r'">PDF</a></li>', self.seite, re.S)
                self.assertIsNotNone(eintrag, h["seite"])
                self.assertEqual((kapitel, bilder),
                                 (int(eintrag.group(1)), int(eintrag.group(2))))


class TestWeitereHandbuecherPassenZuFunktionMeta(unittest.TestCase):
    """Kachel auf der Übersicht und Kopf der Handbuchseite zeigen dieselbe Farbe und dasselbe Zeichen."""

    def test_jede_kachel_hat_einen_eintrag_mit_gleicher_farbe_zeichen_und_titel(self):
        meta = {titel: (farbe, ikone) for farbe, ikone, _, titel in
                handbuch_web.FUNKTION_META.values()}
        for h in handbuecher.WEITERE:
            with self.subTest(handbuch=h["titel"]):
                self.assertIn(h["titel"], meta)
                self.assertEqual((h["farbe"], h["ikone"]), meta[h["titel"]])

    def test_jede_funktion_hat_eine_kachel(self):
        titel = {h["titel"] for h in handbuecher.WEITERE}
        for _, _, _, name in handbuch_web.FUNKTION_META.values():
            self.assertIn(name, titel)


if __name__ == "__main__":
    unittest.main()
