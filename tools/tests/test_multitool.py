"""Tests für die Seiten der App ClassTiles Multitool: Datenschutzerklärung, Verweise darauf,
später Support-Abschnitt und Vorstellungsseite.

Aufruf aus dem Repo-Wurzelverzeichnis:  python3 -m unittest discover -s tools/tests -v

Die Adressen dieser Seiten stehen in der App und in App Store Connect. Apple öffnet sie bei der
Prüfung; eine Seite, die fehlt oder deren Sprachumschalter ins Leere führt, fällt erst dort auf.
"""
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "tools"))

import shell  # noqa: E402

FOOTER = re.compile(r'<footer>.*?</footer>', re.S)
H2 = re.compile(r'<h2>(\d+)\. ')

PRIVACY = {"de": "datenschutz-multitool.html", "en": "en/privacy-multitool.html"}


def read(name):
    with open(os.path.join(REPO, name), encoding="utf-8") as f:
        return f.read()


def section(text, heading):
    """Der Abschnitt ab `<h2>{heading}</h2>` bis zur nächsten Überschrift zweiter Ordnung."""
    start = text.index(f"<h2>{heading}</h2>")
    ende = text.find("<h2>", start + 1)
    return text[start:ende if ende != -1 else len(text)]


class TestDatenschutzMultitool(unittest.TestCase):
    def test_privacy_pages_are_pairs(self):
        for name in PRIVACY.values():
            self.assertTrue(os.path.exists(os.path.join(REPO, name)), f"{name} fehlt")
            self.assertTrue(shell.is_paired(name), f"{name} sollte ein Sprachpaar sein")

    def test_footer_links_the_multitool_privacy_policy(self):
        """Der Fußlink steht direkt hinter der bestehenden Datenschutzerklärung — und, weil
        apply-shell.py ihn in jede Seite schreibt, auf jeder Seite der Website."""
        for lang, eintrag, vorgaenger in (
                ("de", ("datenschutz-multitool.html", "Datenschutz Multitool"), "datenschutz.html"),
                ("en", ("privacy-multitool.html", "Privacy (Multitool)"), "privacy.html")):
            ziele = [h for h, _ in shell.LEGAL[lang]]
            self.assertIn(eintrag, shell.LEGAL[lang])
            self.assertEqual(ziele.index(eintrag[0]), ziele.index(vorgaenger) + 1,
                             f"{lang}: {eintrag[0]} steht nicht direkt hinter {vorgaenger}")
        for name in shell.pages(REPO):
            href = "privacy-multitool.html" if name.startswith("en/") else "datenschutz-multitool.html"
            fuss = FOOTER.search(read(name)).group(0)
            self.assertIn(f'href="{href}"', fuss, f"{name}: Fußlink auf {href} fehlt")

    def test_existing_privacy_policies_point_to_the_new_one(self):
        """Im Geltungsbereich, nicht nur im Fuß: Wer dort liest, für welche App die Erklärung
        gilt, soll erfahren, wo die andere steht."""
        for name, heading, href in (("datenschutz.html", "3. Geltungsbereich", "datenschutz-multitool.html"),
                                    ("en/privacy.html", "3. Scope", "privacy-multitool.html")):
            self.assertIn(f'href="{href}"', section(read(name), heading), name)

    def test_imprint_names_the_multitool(self):
        for name, label in (("impressum.html", "Geltungsbereich:"), ("en/imprint.html", "Scope:")):
            text = read(name)
            start = text.index(f"<strong>{label}</strong>")
            satz = text[start:text.index("</p>", start)]
            self.assertIn("ClassTiles Multitool</strong> (iOS, iPadOS)", satz, name)

    def test_privacy_pages_state_date_and_version(self):
        """Derselbe Kopf wie in datenschutz.html und en/privacy.html."""
        de, en = read(PRIVACY["de"]), read(PRIVACY["en"])
        self.assertIn("<strong>Stand:</strong>", de)
        self.assertIn("<strong>App-Version:</strong> ab v1.0", de)
        self.assertIn("<strong>Last updated:</strong>", en)
        self.assertIn("<strong>App version:</strong> v1.0 and later", en)

    def test_privacy_pages_have_the_same_twelve_sections(self):
        """Die Gliederung der bestehenden Erklärung (Abschnitte 1 bis 12), in beiden Sprachen."""
        for name in PRIVACY.values():
            self.assertEqual([int(n) for n in H2.findall(read(name))], list(range(1, 13)), name)

    def test_privacy_pages_offer_consent_withdrawal_only_for_consent_based_processing(self):
        """Ein Widerruf nach Art. 7 Abs. 3 setzt eine Verarbeitung auf Grundlage einer
        Einwilligung (Art. 6 Abs. 1 lit. a) voraus. Die Absturzberichte beruhen beim Anbieter auf
        lit. f; die Zustimmung in iOS gibt man Apple. Dagegen hilft der Widerspruch (Art. 21)."""
        for name, widerruf, einwilligung in ((PRIVACY["de"], "Art. 7 Abs. 3", "Art. 6 Abs. 1 lit. a"),
                                             (PRIVACY["en"], "Art. 7(3)", "Art. 6(1)(a)")):
            text = read(name)
            if widerruf in text:
                self.assertTrue(einwilligung in text,
                                f"{name}: nennt einen Widerruf ({widerruf}), aber keine "
                                f"Verarbeitung auf Grundlage einer Einwilligung ({einwilligung})")

    def test_privacy_pages_never_claim_no_network(self):
        """Die App öffnet Apples Store-Ansicht; „kein Netzwerk" wäre falsch. Richtig ist: Die App
        schickt dem Anbieter nichts."""
        for name in PRIVACY.values():
            text = read(name).lower()
            for falsch in ("kein netzwerk", "keine netzwerk", "no network"):
                self.assertNotIn(falsch, text, name)


SUPPORT = {"de": ("support.html", "datenschutz-multitool.html"),
           "en": ("en/support.html", "privacy-multitool.html")}


def support_slice(name):
    text = read(name)
    start = text.index('id="multitool"')
    return text[start:text.index("<h2", start)]


class TestSupportMultitool(unittest.TestCase):
    def test_support_has_the_multitool_anchor(self):
        """App Store Connect verweist auf support.html#multitool (und en/support.html#multitool)."""
        for name, _ in SUPPORT.values():
            self.assertEqual(read(name).count('id="multitool"'), 1, name)

    def test_multitool_support_section_is_complete(self):
        for name, privacy in SUPPORT.values():
            teil = support_slice(name)
            self.assertIn(teil.count("<details>"), (5, 6), name)
            self.assertIn(f'href="{privacy}"', teil, name)
            self.assertIn('href="mailto:classtiles@icloud.com"', teil, name)

    def test_multitool_support_never_claims_no_network(self):
        for name, _ in SUPPORT.values():
            teil = support_slice(name).lower()
            for falsch in ("kein netzwerk", "keine netzwerk", "no network"):
                self.assertNotIn(falsch, teil, name)


if __name__ == "__main__":
    unittest.main()
