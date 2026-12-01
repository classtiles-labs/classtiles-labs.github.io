"""Tests für die Abschnitte „Laufende Vorhaben“ und „Strichliste“ auf der Startseite, deutsch und englisch.

Aufruf aus dem Repo-Wurzelverzeichnis:  python3 -m unittest discover -s tools/tests -v

Auf die Anker #vorhaben und #strichliste zeigen Reels und später die Handbücher. Fällt einer beim
Überarbeiten der Texte weg, merkt das niemand auf der Seite selbst. Die Bilder stammen vom echten iPad:
Eine zu schwere Datei bremst die Startseite am Telefon, ein Bild ohne Durchsichtigkeit zeigt im dunklen
Modus eine helle Fläche um Fenster und Schatten.
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Seite → Präfix der Bildpfade
SEITEN = {"index.html": "", "en/index.html": "../"}
# Anker → Bild im Abschnitt
BILDER = {"vorhaben": "assets/vorhaben-demnaechst.webp", "strichliste": "assets/strichliste-kontrolle.webp"}
BILD_MASSE = (1800, 1280)
BILD_HOECHSTENS = 200 * 1024
# Flagge „Alpha“ im VP8X-Kopf: Byte 20, Bit 4
VP8X_ALPHA = 0x10

SECTION_TAG = re.compile(r'<(/?)section\b[^>]*>')
FIGUR = re.compile(r'<figure\b[^>]*\bclass="shot"[^>]*>.*?</figure>', re.S)
IMG = re.compile(r'<img\b[^>]*>', re.S)
FIGCAPTION = re.compile(r'<figcaption\b[^>]*>(.*?)</figcaption>', re.S)
EYEBROW = re.compile(r'<div class="eyebrow">(.*?)</div>', re.S)
H2 = re.compile(r'<h2\b[^>]*>(.*?)</h2>', re.S)
ASSET = re.compile(r'assets/([\w-]+\.webp)')


def read(name):
    with open(os.path.join(REPO, name), encoding="utf-8") as f:
        return f.read()


def abschnitte(text):
    """Die Abschnitte der Seite der Reihe nach, je als Text von <section …> bis </section>.

    Verschachtelte Abschnitte hat die Startseite nicht. Taucht einer auf, schlägt das fehl, statt die
    Reihenfolge still falsch zu lesen.
    """
    bloecke, tiefe, start = [], 0, 0
    for m in SECTION_TAG.finditer(text):
        if m.group(1):
            tiefe -= 1
            if tiefe < 0:
                raise AssertionError("</section> ohne <section>")
            bloecke.append(text[start:m.end()])
        else:
            if tiefe:
                raise AssertionError(f"verschachtelter <section> bei Zeichen {m.start()}")
            tiefe, start = 1, m.start()
    if tiefe:
        raise AssertionError("<section> ohne </section>")
    return bloecke


def schluessel(block):
    """Kennung eines Abschnitts: seine id, sonst das erste Bild aus assets/, sonst None."""
    m = re.search(r'\bid="([^"]+)"', block.split(">", 1)[0])
    if m:
        return m.group(1)
    m = ASSET.search(block)
    return m.group(1) if m else None


def attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % re.escape(name), tag)
    return m.group(1) if m else None


def webp_kopf(pfad):
    """Breite, Höhe (je 24 Bit, gespeichert als Wert minus 1) und Alpha-Flagge aus dem VP8X-Kopf."""
    with open(pfad, "rb") as f:
        kopf = f.read(30)
    if kopf[0:4] != b"RIFF" or kopf[8:12] != b"WEBP" or kopf[12:16] != b"VP8X":
        raise AssertionError(f"{pfad}: kein WebP mit VP8X-Kopf")
    breite = int.from_bytes(kopf[24:27], "little") + 1
    hoehe = int.from_bytes(kopf[27:30], "little") + 1
    return breite, hoehe, bool(kopf[20] & VP8X_ALPHA)


class StartseiteNeuheiten(unittest.TestCase):

    def test_abschnitte_haben_anker_und_bild(self):
        for seite, praefix in SEITEN.items():
            text = read(seite)
            bloecke = abschnitte(text)
            for anker, bild in BILDER.items():
                with self.subTest(seite=seite, anker=anker):
                    self.assertEqual(text.count(f'id="{anker}"'), 1, f'{seite}: id="{anker}" nicht genau einmal')
                    treffer = [b for b in bloecke if schluessel(b) == anker]
                    self.assertEqual(len(treffer), 1, f'{seite}: kein eigener Abschnitt id="{anker}"')
                    block = treffer[0]
                    self.assertIn('class="rev"', block.split(">", 1)[0])
                    # Ohne class="shot" fehlt die Regel, die das Bild auf die Spaltenbreite bringt.
                    figuren = FIGUR.findall(block)
                    self.assertEqual(len(figuren), 1, f'{seite}: <figure class="shot"> nicht genau einmal')
                    bilder = [t for t in IMG.findall(figuren[0]) if attr(t, "src") == praefix + bild]
                    self.assertEqual(len(bilder), 1, f"{seite}: {praefix}{bild} nicht genau einmal in der Figur")
                    tag = bilder[0]
                    self.assertTrue((attr(tag, "alt") or "").strip(), f"{seite}: alt fehlt")
                    self.assertEqual(attr(tag, "loading"), "lazy")
                    unterschriften = [u.strip() for u in FIGCAPTION.findall(figuren[0])]
                    self.assertTrue(unterschriften and all(unterschriften), f"{seite}: figcaption fehlt oder leer")

    def test_reihenfolge(self):
        """#vorhaben direkt nach den Modulen, vor dem Notenbaum; #strichliste direkt nach dem Sitzplan, vor dem
        Förderprofil. Gezählt wird in ganzen Abschnitten: Ein Verweis auf dasselbe Bild im Kopf der Seite oder
        ein Abschnitt, der in einen anderen gerutscht ist, darf die Prüfung nicht täuschen."""
        for seite in SEITEN:
            with self.subTest(seite=seite):
                folge = [schluessel(b) for b in abschnitte(read(seite))]
                for k in ("module", "vorhaben", "notentabelle.webp", "sitzplan.webp", "strichliste",
                          "foerderprofil-radar.webp"):
                    self.assertEqual(folge.count(k), 1, f"{seite}: Abschnitt {k} nicht genau einmal")
                i = folge.index
                self.assertEqual(i("vorhaben"), i("module") + 1)
                self.assertEqual(i("notentabelle.webp"), i("vorhaben") + 1)
                self.assertEqual(i("strichliste"), i("sitzplan.webp") + 1)
                self.assertEqual(i("foerderprofil-radar.webp"), i("strichliste") + 1)

    def test_vorhaben_nicht_als_neu(self):
        """Laufende Vorhaben gibt es seit ClassTiles 1.1.9; „Neu in ClassTiles 1.2“ ist nur die Strichliste."""
        for seite in SEITEN:
            with self.subTest(seite=seite):
                block = [b for b in abschnitte(read(seite)) if schluessel(b) == "vorhaben"][0]
                kopf = " ".join(EYEBROW.findall(block) + H2.findall(block))
                self.assertIsNone(re.search(r"\b(Neu|neu|New|new)\b", kopf), f"{seite}: {kopf}")
                self.assertIsNone(re.search(r"\b1\.2\b", block), f"{seite}: Vorhaben mit „1.2“")

    def test_bilder_masse_gewicht_und_durchsichtigkeit(self):
        for bild in BILDER.values():
            pfad = os.path.join(REPO, bild)
            with self.subTest(bild=bild):
                self.assertTrue(os.path.isfile(pfad), f"{bild} fehlt")
                breite, hoehe, alpha = webp_kopf(pfad)
                self.assertEqual((breite, hoehe), BILD_MASSE)
                self.assertTrue(alpha, f"{bild}: ohne Durchsichtigkeit")
                self.assertLessEqual(os.path.getsize(pfad), BILD_HOECHSTENS)


if __name__ == "__main__":
    unittest.main()
