"""Tests für die Seiten der App ClassTiles Multitool: Datenschutzerklärung, Verweise darauf,
Support-Abschnitt und Vorstellungsseite mit Reiter und Hinweis auf der Startseite.

Aufruf aus dem Repo-Wurzelverzeichnis:  python3 -m unittest discover -s tools/tests -v

Die Adressen dieser Seiten stehen in der App und in App Store Connect. Apple öffnet sie bei der
Prüfung; eine Seite, die fehlt oder deren Sprachumschalter ins Leere führt, fällt erst dort auf.
"""
import datetime
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "tools"))

import shell  # noqa: E402

FOOTER = re.compile(r'<footer>.*?</footer>', re.S)
H2 = re.compile(r'<h2>(\d+)\. ')

PRIVACY = {"de": "datenschutz-multitool.html", "en": "en/privacy-multitool.html"}

# Absturzberichte über Apple (Abnahme 29.11.2026): Wortlaut je Sprache und die Erklärungen,
# die den Unterabschnitt tragen: beide Apps, denn Apple stellt die Berichte für beide bereit.
CRASH = {
    "de": {"titel": "Absturzberichte über Apple (nur wenn du sie mit Entwicklern teilst)",
           "lit_f": "Art. 6 Abs. 1 lit. f DSGVO", "verweis": "Abschnitt",
           "rechte": "(Support-Korrespondenz, Website-Logs, Absturzberichte)"},
    "en": {"titel": "Crash reports via Apple (only if you share them with developers)",
           "lit_f": "Art. 6(1)(f) GDPR", "verweis": "section",
           "rechte": "(support correspondence, page logs, crash reports)"},
}
CRASH_POLICIES = {"de": [PRIVACY["de"], "datenschutz.html"], "en": [PRIVACY["en"], "en/privacy.html"]}
H3 = re.compile(r'<h3>2\.(\d+) (.*?)</h3>')
PARAGRAPH = re.compile(r'<p>.*?</p>', re.S)


def read(name):
    with open(os.path.join(REPO, name), encoding="utf-8") as f:
        return f.read()


def section(text, heading):
    """Der Abschnitt ab `<h2>{heading}</h2>` bis zur nächsten Überschrift zweiter Ordnung."""
    start = text.index(f"<h2>{heading}</h2>")
    ende = text.find("<h2>", start + 1)
    return text[start:ende if ende != -1 else len(text)]


def tracked_html():
    """Alle versionierten HTML-Dateien, auch Fragmente und Beispieldateien unter `inhalt/` und
    `assets/`, nicht nur die Seiten der Shell. Ohne git: alle HTML-Dateien außerhalb von .git."""
    r = subprocess.run(["git", "-C", REPO, "ls-files", "-z", "*.html"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout:
        namen = [n for n in r.stdout.split("\0") if n]
    else:
        namen = []
        for ordner, unter, dateien in os.walk(REPO):
            unter[:] = [u for u in unter if u != ".git"]
            namen += [os.path.relpath(os.path.join(ordner, d), REPO) for d in dateien if d.endswith(".html")]
    return sorted(n for n in namen if os.path.exists(os.path.join(REPO, n)))


MONATE = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def as_date(text):
    """„29.11.2026“ oder „29 November 2026“ als Datum."""
    m = re.fullmatch(r'(\d\d)\.(\d\d)\.(\d{4})', text)
    if m:
        return datetime.date(int(m[3]), int(m[2]), int(m[1]))
    tag, monat, jahr = text.split()
    return datetime.date(int(jahr), MONATE.index(monat) + 1, int(tag))


def numbered_section(text, nummer):
    """Der Abschnitt ab `<h2>{nummer}. …` bis zur nächsten Überschrift zweiter Ordnung."""
    start = text.index(f"<h2>{nummer}. ")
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

    def test_no_page_carries_a_date_placeholder(self):
        """„Stand TT.MM.JJJJ“ stand bis zur Freigabe in der Multitool-Erklärung. Auf keiner Seite
        darf ein solcher Platzhalter live gehen."""
        namen = tracked_html()
        self.assertGreater(len(namen), len(shell.pages(REPO)), "nicht mehr als die Shell-Seiten")
        for name in namen:
            text = read(name)
            for platzhalter in ("TT.MM.JJJJ", "DD Month YYYY"):
                self.assertFalse(platzhalter in text, f"{name}: Platzhalter „{platzhalter}“")

    def test_privacy_pages_carry_one_date_in_title_and_header(self):
        """Das Datum unter der Überschrift und in der Kopfzeile ist dasselbe, in allen vier
        Erklärungen (DE im Format 29.11.2026, EN im Format 29 November 2026), und jede deutsche
        Erklärung trägt dasselbe Datum wie ihre englische Fassung."""
        de, en = r'\d\d\.\d\d\.\d{4}', r'\d{1,2} [A-Z][a-z]+ \d{4}'
        daten = {}
        for name, titel, kopf, form in (
                (PRIVACY["de"], r'ClassTiles Multitool · Stand ([^<]+)</p>',
                 r'<strong>Stand:</strong> ([^·]+) ·', de),
                ("datenschutz.html", r'ClassTiles · Stand ([^<]+)</p>',
                 r'<strong>Stand:</strong> ([^·]+) ·', de),
                (PRIVACY["en"], r'ClassTiles Multitool · ([^<]+)</p>',
                 r'<strong>Last updated:</strong> ([^·]+) ·', en),
                ("en/privacy.html", r'ClassTiles · ([^<]+)</p>',
                 r'<strong>Last updated:</strong> ([^·]+) ·', en)):
            text = read(name)
            datum = re.search(titel, text).group(1).strip()
            self.assertRegex(datum, f"^{form}$", name)
            self.assertEqual(re.search(kopf, text).group(1).strip(), datum, name)
            daten[name] = as_date(datum)
        for deutsch, englisch in ((PRIVACY["de"], PRIVACY["en"]), ("datenschutz.html", "en/privacy.html")):
            self.assertEqual(daten[deutsch], daten[englisch], f"{deutsch} und {englisch}: anderes Datum")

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

    def test_policies_describe_crash_reports_with_the_objection(self):
        """Teilen Nutzer Analysedaten mit Entwicklern, stellt Apple dem Anbieter Absturzberichte
        bereit. Jede Erklärung, die das beschreibt, tut es in einem eigenen Unterabschnitt von
        Abschnitt 2 (danach folgen nur noch Teile der Website) mit lit. f als Rechtsgrundlage, nennt diese in Abschnitt 5 und den
        Widerspruch (Art. 21) in Abschnitt 10; die Klammer der Rechte nennt die Berichte mit."""
        for lang, namen in CRASH_POLICIES.items():
            w = CRASH[lang]
            for name in namen:
                text = read(name)
                abschnitt2 = numbered_section(text, 2)
                einleitung = PARAGRAPH.search(abschnitt2).group(0)
                for wort in (("in drei eng umgrenzten Kontexten", "Absturzberichte") if lang == "de"
                             else ("in three narrowly defined contexts", "crash reports")):
                    self.assertTrue(wort in einleitung, f"{name}: „{wort}“ fehlt in der Einleitung von 2")
                ueberschrift = abschnitt2[:abschnitt2.index("</h2>")]
                wort = "Absturzberichte)" if lang == "de" else "crash reports)"
                self.assertTrue(wort in ueberschrift, f"{name}: Überschrift von 2 ohne „{wort}“")
                unter = H3.findall(abschnitt2)
                treffer = [int(n) for n, titel in unter if titel == w["titel"]]
                self.assertEqual(len(treffer), 1, f"{name}: Unterabschnitt „{w['titel']}“ fehlt")
                nr = treffer[0]
                self.assertEqual([int(n) for n, _ in unter], list(range(1, len(unter) + 1)),
                                 f"{name}: Unterabschnitte von 2 sind nicht lückenlos nummeriert")
                start = abschnitt2.index(f"<h3>2.{nr} ")
                ende = abschnitt2.find("<h3>", start + 1)
                teil = abschnitt2[start:ende if ende != -1 else len(abschnitt2)]
                self.assertIn(w["lit_f"], teil, name)
                self.assertIn("Art. 21", teil, name)
                self.assertIn(f"{w['lit_f']} (siehe Abschnitt 2.{nr})" if lang == "de"
                              else f"{w['lit_f']} (see section 2.{nr})",
                              numbered_section(text, 5), f"{name}: Zeile in Abschnitt 5 fehlt")
                rechte = numbered_section(text, 10)
                self.assertIn(w["rechte"], rechte, f"{name}: Klammer in Abschnitt 10")
                widerspruch = [p for p in PARAGRAPH.findall(rechte)
                               if f"({w['verweis']} 2.{nr})" in p]
                self.assertEqual(len(widerspruch), 1, f"{name}: Widerspruch in Abschnitt 10 fehlt")
                self.assertIn("Art. 21", widerspruch[0], name)

    def test_multitool_policy_refers_to_the_website_sections_of_datenschutz(self):
        """Abschnitt 2.2 der Multitool-Erklärung verweist für die Website auf die Abschnitte 2.2
        bis 2.5 von datenschutz.html. Neue Unterabschnitte dort kommen dahinter."""
        for name, ziel, verweis in ((PRIVACY["de"], "datenschutz.html", "Abschnitte 2.2 bis 2.5"),
                                    (PRIVACY["en"], "en/privacy.html", "sections 2.2 to 2.5")):
            self.assertIn(verweis, numbered_section(read(name), 2), name)
            titel = dict(H3.findall(numbered_section(read(ziel), 2)))
            for nr, wort in (("2", "GitHub Pages"), ("3", "Cloudflare"), ("4", "Instagram"),
                             ("5", "KI-Kurs" if ziel == "datenschutz.html" else "AI course")):
                self.assertIn(wort, titel.get(nr, ""), f"{ziel}: 2.{nr} ist nicht {wort}")

    def test_multitool_policy_uses_one_term_for_the_icloud_account(self):
        """Wie datenschutz.html: „iCloud-Konto“ / „iCloud account“, nicht daneben „Apple-Account“."""
        for name, wort, fremd in ((PRIVACY["de"], "iCloud-Konto", "Apple-Account"),
                                  (PRIVACY["en"], "iCloud account", "Apple Account")):
            text = read(name)
            self.assertTrue(wort in text, f"{name}: „{wort}“ fehlt")
            self.assertFalse(fremd in text, f"{name}: „{fremd}“ statt „{wort}“")

    def test_multitool_policy_description_names_what_goes_to_icloud(self):
        """Teamnamen und Würfeltexte zählen zu den Einstellungen, die über iCloud gehen; die
        Seitenbeschreibung sagt das, in höchstens 160 Zeichen."""
        for name, wort in ((PRIVACY["de"], "Teamnamen und Würfeltext"),
                           (PRIVACY["en"], "team names and dice texts")):
            desc = re.search(r'<meta name="description" content="([^"]*)">', read(name)).group(1)
            self.assertLessEqual(len(html.unescape(desc)), 160, name)
            self.assertIn(wort, desc, name)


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

    def test_support_anchor_clears_the_sticky_bar(self):
        """support.html#multitool ist die Support-Adresse in App Store Connect. Ab 921 px klebt
        die Leiste (68 px) oben; ohne Abstand landete die Überschrift nach dem Sprung unter ihr.
        Derselbe Abstand wie bei den Werkzeugabschnitten der Multitool-Seite."""
        mt, _ = multitool_css()
        self.assertEqual(rule(mt, "#multitool").get("scroll-margin-top"),
                         rule(mt, ".mt-tool").get("scroll-margin-top"))

    def test_multitool_support_never_claims_no_network(self):
        for name, _ in SUPPORT.values():
            teil = support_slice(name).lower()
            for falsch in ("kein netzwerk", "keine netzwerk", "no network"):
                self.assertNotIn(falsch, teil, name)


# ---------- Die Vorstellungsseite ----------

MULTITOOL = {"de": "multitool.html", "en": "en/multitool.html"}
START = {"de": "index.html", "en": "en/index.html"}

# Abschnitte in der Reihenfolge der App: sechs Werkzeuge „Im Unterricht", dann Elternbriefe
# („Organisation"), danach Beamer, Datenschutz und die ClassTiles-Familie.
SECTION_IDS = ["noise-light", "noise-game", "dice", "class-points", "countdown",
               "student-picker", "parent-letters", "beamer", "privacy", "family"]
TOOL_IDS = SECTION_IDS[:7]

# Genau wie im String-Katalog der App (`dashboard.tile.*`).
TOOL_NAMES = {
    "de": ["Lärm-Ampel", "Lärm-Spiel", "Würfel", "Klassenpunkte", "Countdown",
           "Zufalls-Schüler", "Elternbriefe"],
    "en": ["Noise Traffic Light", "Noise Game", "Dice", "Class Points", "Countdown",
           "Random Student", "Parent Letters"],
}
SOON = {"de": "Bald im App Store", "en": "Coming soon to the App Store"}

BAR = re.compile(r'<div class="bar" id="bar">.*?\n  </div>', re.S)
SECTION_ID = re.compile(r'<section[^>]*\bid="([^"]+)"')
PICTURE = re.compile(r'<picture>.*?</picture>', re.S)
IMG = re.compile(r'<img\b[^>]*>')
SOURCE = re.compile(r'<source\b[^>]*>')
ASSET_REF = re.compile(r'(?:src|srcset)="([^"]*assets/multitool/[^"]+)"')
ASSETS = os.path.join(REPO, "assets", "multitool")
MAX_BYTES = 150_000

CSS = os.path.join(REPO, "tools", "shell", "site.css")
MT_MARK = "/* Multitool-Seite */"
DARK = "@media (prefers-color-scheme: dark){"
NARROW = "@media (max-width:920px){"
VAR = re.compile(r'(--[\w-]+)\s*:\s*([^;}]+)')


def content(text):
    """Der Seiteninhalt zwischen Kopfleiste und Fußzeile, ohne die Shell (deren Bilder —
    Symbol, Instagram — haben mit Absicht einen leeren Alt-Text)."""
    return text[BAR.search(text).end():FOOTER.search(text).start()]


def multitool_pictures(fragment):
    """Die <picture>-Elemente mit Bildern der App, in Seitenreihenfolge."""
    return [p for p in PICTURE.findall(fragment) if "assets/multitool/" in p]


def attr(tag, name):
    m = re.search(rf'\b{name}="([^"]*)"', tag)
    return m.group(1) if m else None


def on_disk(page, ref):
    return os.path.normpath(os.path.join(REPO, os.path.dirname(page), ref))


def shots_on_disk():
    """Die Aufnahmen in assets/multitool/ — `noise-light-de-dark.webp` → `noise-light`."""
    return {re.sub(r'-(?:de|en)-(?:light|dark)\.webp$', '', n)
            for n in os.listdir(ASSETS) if n.endswith(".webp")}


def luminance(farbe):
    """Relative Leuchtdichte nach WCAG 2.x."""
    h = farbe.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    kanaele = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in kanaele]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hell, dunkel = sorted((luminance(a), luminance(b)), reverse=True)
    return (hell + 0.05) / (dunkel + 0.05)


def block_after(css, opener):
    """Der Inhalt des Blocks, der mit `opener` (endet auf „{") beginnt."""
    start = css.index(opener) + len(opener)
    tiefe = 1
    for i in range(start, len(css)):
        tiefe += {"{": 1, "}": -1}.get(css[i], 0)
        if tiefe == 0:
            return css[start:i]
    raise AssertionError(f"{opener} wird nicht geschlossen")


def root_vars(css):
    return {k: v.strip() for k, v in VAR.findall(block_after(css, ":root{"))}


def rule(css, selector):
    """Die Deklarationen der ersten Regel mit genau diesem Selektor."""
    m = re.search(r'(?:^|[}\s])' + re.escape(selector) + r'\{([^}]*)\}', css)
    if not m:
        raise AssertionError(f"Regel {selector} fehlt")
    return {k.strip(): v.strip() for k, v in
            (d.split(":", 1) for d in m.group(1).split(";") if ":" in d)}


def resolve(werte, ausdruck):
    """Löst var(--x) und var(--x, ersatz) auf, bis eine Farbe dasteht."""
    for _ in range(10):
        m = re.fullmatch(r'var\((--[\w-]+)(?:\s*,\s*(.+))?\)', ausdruck.strip())
        if not m:
            return ausdruck.strip()
        name, ersatz = m.groups()
        ausdruck = werte[name] if name in werte else ersatz
        if ausdruck is None:
            raise AssertionError(f"{name} ist nicht gesetzt")
    raise AssertionError(f"{ausdruck}: zu tief verschachtelt")


def multitool_css():
    """Der Block der Multitool-Seite (am Ende von site.css) und die Farben je Modus."""
    with open(CSS, encoding="utf-8") as f:
        css = f.read()
    teil = css.index(MT_MARK)
    shell_css, mt = css[:teil], css[teil:]
    hell = {**root_vars(shell_css), **root_vars(mt)}
    dunkel = {**hell, **root_vars(block_after(shell_css, DARK)),
              **root_vars(block_after(mt, DARK))}
    return mt, {"hell": hell, "dunkel": dunkel}


class TestMultitoolSeite(unittest.TestCase):
    def test_new_pages_are_pairs(self):
        for name in MULTITOOL.values():
            self.assertTrue(os.path.exists(os.path.join(REPO, name)), f"{name} fehlt")
            self.assertTrue(shell.is_paired(name), f"{name} sollte ein Sprachpaar sein")

    def test_multitool_tab(self):
        """Reiter direkt hinter „Module"; auf der Multitool-Seite hervorgehoben; nach
        apply-shell.py in der Kopfleiste jeder Seite."""
        for lang in ("de", "en"):
            self.assertEqual(shell.NAV[lang][1], ("multitool.html", "Multitool"), lang)
        self.assertEqual(shell.ACTIVE["multitool.html"], "multitool.html")
        self.assertEqual(shell.ACTIVE["en/multitool.html"], "multitool.html")
        self.assertEqual(shell.TWIN["multitool.html"], "multitool.html")

        tmp = tempfile.mkdtemp(prefix="multitooltest-")
        try:
            for name in shell.pages(REPO):
                ziel = os.path.join(tmp, name)
                os.makedirs(os.path.dirname(ziel), exist_ok=True)
                shutil.copyfile(os.path.join(REPO, name), ziel)
            r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "apply-shell.py"),
                                "--root", tmp], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for name in shell.pages(tmp):
                with open(os.path.join(tmp, name), encoding="utf-8") as f:
                    bar = BAR.search(f.read()).group(0)
                self.assertIn('href="multitool.html"', bar, f"{name}: Reiter fehlt")
            for name in MULTITOOL.values():
                with open(os.path.join(tmp, name), encoding="utf-8") as f:
                    bar = BAR.search(f.read()).group(0)
                self.assertIn('<a href="multitool.html" class="active">Multitool</a>', bar, name)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_sections_match_in_both_languages(self):
        for name in MULTITOOL.values():
            self.assertEqual(SECTION_ID.findall(read(name)), SECTION_IDS, name)

    def test_chips_name_the_seven_tools_in_the_page_language(self):
        """Sprungmarken in App-Reihenfolge, mit den Namen aus dem String-Katalog — und keine
        Werkzeugnamen der anderen Sprache im Seiteninhalt."""
        for lang, name in MULTITOOL.items():
            inhalt = content(read(name))
            nav = re.search(r'<nav class="mt-chips"[^>]*>(.*?)</nav>', inhalt, re.S)
            self.assertIsNotNone(nav, f"{name}: Chip-Zeile fehlt")
            chips = re.findall(r'<a [^>]*href="#([^"]+)"[^>]*>([^<]+)</a>', nav.group(1))
            self.assertEqual(chips, list(zip(TOOL_IDS, TOOL_NAMES[lang])), name)
            andere = "en" if lang == "de" else "de"
            for fremd in TOOL_NAMES[andere]:
                if fremd not in TOOL_NAMES[lang]:
                    self.assertNotIn(fremd, inhalt, f"{name}: fremder Werkzeugname {fremd}")

    def test_privacy_and_family_sections_link_their_pages(self):
        for name, privacy in ((MULTITOOL["de"], "datenschutz-multitool.html"),
                              (MULTITOOL["en"], "privacy-multitool.html")):
            text = read(name)
            for sid, href in (("privacy", privacy), ("family", "index.html")):
                start = text.index(f'id="{sid}"')
                teil = text[start:text.index("</section>", start)]
                self.assertIn(f'href="{href}"', teil, f"{name}#{sid}")

    def test_privacy_section_says_no_analytics_in_the_app(self):
        """„Keine Analyse“ gilt für die App selbst; Apple stellt bei geteilten Analysedaten
        Absturzberichte und Nutzungsstatistiken bereit (Datenschutz Multitool, Abschnitt 2.3)."""
        for name, richtig, zu_knapp in ((MULTITOOL["de"], "keine Analyse in der App", "keine Analyse:"),
                                        (MULTITOOL["en"], "no analytics in the app", "no analytics:")):
            text = read(name)
            start = text.index('id="privacy"')
            teil = text[start:text.index("</section>", start)]
            self.assertIn(richtig, teil, name)
            self.assertFalse(zu_knapp in content(text), f"{name}: „{zu_knapp}“ ohne „in der App“")

    def test_multitool_pages_never_claim_no_network(self):
        for name in MULTITOOL.values():
            text = content(read(name)).lower()
            for falsch in ("kein netzwerk", "keine netzwerk", "no network"):
                self.assertNotIn(falsch, text, name)

    def test_app_store_placeholder_once(self):
        """Der spätere Badge ersetzt genau ein markiertes Element je Sprache. Bis dahin
        verlinkt keine der beiden Seiten in den App Store."""
        for lang, name in MULTITOOL.items():
            text = read(name)
            self.assertEqual(text.count("<!-- APP-STORE-LINK -->"), 1, name)
            self.assertRegex(text, r'<!-- APP-STORE-LINK -->\s*<span class="soon">'
                             + re.escape(SOON[lang]) + r'</span>', name)
            self.assertNotIn('href="https://apps.apple.com', text, name)

    def test_pictures_carry_the_page_language(self):
        for paar in (MULTITOOL, START):
            namen = {}
            for lang, name in paar.items():
                andere = "en" if lang == "de" else "de"
                verweise = ASSET_REF.findall(content(read(name)))
                self.assertTrue(verweise, f"{name}: keine Bilder der App")
                for v in verweise:
                    self.assertIn(f"-{lang}-", v, f"{name}: {v}")
                    self.assertNotIn(f"-{andere}-", v, f"{name}: {v}")
                namen[lang] = {os.path.basename(v) for v in verweise}
            self.assertEqual({n.replace("-de-", "-en-") for n in namen["de"]}, namen["en"],
                             f"{paar['de']} und {paar['en']} zeigen verschiedene Bilder")

    def test_every_shot_is_on_the_page(self):
        for lang, name in MULTITOOL.items():
            verweise = ASSET_REF.findall(content(read(name)))
            gezeigt = {re.sub(r'-(?:de|en)-(?:light|dark)\.webp$', '', os.path.basename(v))
                       for v in verweise}
            self.assertEqual(gezeigt, shots_on_disk(), name)

    def test_every_picture_has_an_existing_dark_source(self):
        for name in list(MULTITOOL.values()) + list(START.values()):
            inhalt = content(read(name))
            bilder = multitool_pictures(inhalt)
            self.assertTrue(bilder, f"{name}: keine Bilder der App")
            # Ein nacktes <img> außerhalb von <picture> hätte keine dunkle Fassung.
            alle = [i for i in IMG.findall(inhalt) if "assets/multitool/" in i]
            self.assertEqual(len(alle), len(bilder), f"{name}: <img> ohne <picture>")
            for bild in bilder:
                quellen, imgs = SOURCE.findall(bild), IMG.findall(bild)
                self.assertEqual((len(quellen), len(imgs)), (1, 1), f"{name}: {bild}")
                dunkel, hell = attr(quellen[0], "srcset"), attr(imgs[0], "src")
                self.assertEqual(attr(quellen[0], "media"), "(prefers-color-scheme: dark)", bild)
                self.assertTrue(dunkel.endswith("-dark.webp"), f"{name}: {dunkel}")
                self.assertTrue(hell.endswith("-light.webp"), f"{name}: {hell}")
                self.assertEqual(dunkel, hell.replace("-light.webp", "-dark.webp"), name)
                for v in (dunkel, hell):
                    self.assertTrue(os.path.exists(on_disk(name, v)), f"{name}: {v} fehlt")
                self.assertTrue((attr(imgs[0], "alt") or "").strip(), f"{name}: {hell} ohne alt")

    def test_pictures_are_small_and_declare_their_size(self):
        from PIL import Image
        for name in list(MULTITOOL.values()) + list(START.values()):
            imgs = [IMG.search(b).group(0) for b in multitool_pictures(content(read(name)))]
            for v in ASSET_REF.findall(content(read(name))):
                self.assertLessEqual(os.path.getsize(on_disk(name, v)), MAX_BYTES, v)
            for img in imgs:
                hell = attr(img, "src")
                with Image.open(on_disk(name, hell)) as b:
                    groesse = b.size
                with Image.open(on_disk(name, hell.replace("-light.", "-dark."))) as b:
                    self.assertEqual(b.size, groesse, f"{hell}: dunkle Fassung anders groß")
                self.assertEqual((attr(img, "width"), attr(img, "height")),
                                 (str(groesse[0]), str(groesse[1])), f"{name}: {hell}")
        for name in MULTITOOL.values():
            imgs = [IMG.search(b).group(0) for b in multitool_pictures(content(read(name)))]
            self.assertIsNone(attr(imgs[0], "loading"), f"{name}: erstes Bild lädt verzögert")
            for img in imgs[1:]:
                self.assertEqual(attr(img, "loading"), "lazy", f"{name}: {img}")

    def test_tool_colours_meet_aa(self):
        """WCAG AA (4,5 : 1) für jede Schrift auf einer Werkzeugfarbe, hell und dunkel: Chip-Text
        auf dem Feld, Fließtext und Abschnittsname auf der Tönung des Abschnitts.

        Was worauf steht, liest der Test aus den Regeln selbst (`.t-<werkzeug>` setzt --c, --t
        und --on; `.mt-chips a` und `.mt-label` nehmen sie) — ein Test mit eigener Paarliste
        könnte grün sein, während die Seite etwas anderes malt."""
        mt, farben = multitool_css()
        hell_teil = mt.replace(block_after(mt, DARK), "").replace(block_after(mt, NARROW), "")
        chip = rule(hell_teil, ".mt-chips a")
        self.assertEqual((chip.get("background"), chip.get("color")), ("var(--c)", "var(--on)"))
        label = {"hell": rule(hell_teil, ".mt-label")["color"],
                 "dunkel": rule(block_after(mt, DARK), ".mt-label")["color"]}
        # Gleiche Spezifität: Die Regel für den dunklen Modus gewinnt nur, wenn sie in der Datei
        # hinter der hellen steht.
        dunkel_von = mt.index(DARK)
        dunkel_bis = dunkel_von + len(DARK) + len(block_after(mt, DARK))
        hell_an = next(m.start() for m in re.finditer(r'[}\s]\.mt-label\{', mt)
                       if not dunkel_von <= m.start() < dunkel_bis)
        self.assertGreater(dunkel_von, hell_an,
                           "Der dunkle Block steht vor .mt-label und wird von ihr überschrieben")
        for modus, werte in farben.items():
            for name in TOOL_IDS + ["navy"]:
                lokal = {**werte, **rule(hell_teil, f".t-{name}")}
                tint = resolve(lokal, "var(--t)")
                paare = [("--ink auf der Tönung", resolve(lokal, "var(--ink)"), tint),
                         ("--ink-2 auf der Tönung", resolve(lokal, "var(--ink-2)"), tint),
                         ("Abschnittsname auf der Tönung", resolve(lokal, label[modus]), tint)]
                if name in TOOL_IDS:
                    paare.append(("Chip-Text auf dem Feld", resolve(lokal, "var(--on)"),
                                  resolve(lokal, "var(--c)")))
                for was, vorne, hinten in paare:
                    self.assertGreaterEqual(contrast(vorne, hinten), 4.5,
                                            f"{name}, {modus}: {was} ({vorne} auf {hinten})")

    def test_tool_rows_stack_on_narrow_screens(self):
        """Ab der Breite, an der die Shell umbricht, steht alles untereinander; die Chips
        brechen um. Sonst scrollt die Seite auf dem Handy seitwärts."""
        mt, _ = multitool_css()
        schmal = block_after(mt, NARROW)
        self.assertEqual(rule(schmal, ".mt-tool").get("grid-template-columns"), "1fr")
        self.assertEqual(rule(mt, ".mt-chips").get("flex-wrap"), "wrap")

    def test_bar_is_not_sticky_on_narrow_screens(self):
        """Unter 920 px bricht die Leiste in mehrere Zeilen um (auf dem Handy über 200 px hoch).
        Bliebe sie dort am oberen Rand kleben, verdeckte sie nach einem Sprung über die Chips
        Abschnittsnamen und Überschrift. Auf breiten Bildschirmen bleibt sie fest."""
        with open(CSS, encoding="utf-8") as f:
            css = f.read()
        shell_css = css[:css.index(MT_MARK)]
        self.assertEqual(rule(shell_css, ".bar").get("position"), "sticky")
        self.assertEqual(rule(block_after(shell_css, NARROW), ".bar").get("position"), "static")

    def test_start_pages_point_to_the_multitool(self):
        """Ein Abschnitt direkt vor „Smarter digital unterrichten" (bzw. dessen Zwilling):
        Augenbraue, Bild des Startbildschirms (verzögert geladen), Link auf die Seite."""
        for lang, name, augenbraue, link, danach in (
                ("de", START["de"], "Neu aus der ClassTiles-Familie", "Multitool ansehen →",
                 "<h2>Smarter digital unterrichten</h2>"),
                ("en", START["en"], "New from the ClassTiles family", "See the Multitool →",
                 "<h2>Teaching smarter, not just digitally</h2>")):
            inhalt = content(read(name))
            self.assertEqual(inhalt.count(augenbraue), 1, name)
            pos = inhalt.index(augenbraue)
            start, ende = inhalt.rindex("<section", 0, pos), inhalt.index("</section>", pos)
            naechste = inhalt.index("<section", ende)
            self.assertLess(naechste, inhalt.index(danach), f"{name}: Hinweis steht nicht davor")
            self.assertNotIn("<section", inhalt[ende:naechste].replace("</section>", ""), name)
            self.assertIn(danach, inhalt[naechste:inhalt.index("</section>", naechste)], name)
            teil = inhalt[start:ende]
            self.assertIn(f'<a class="btn b-line" href="multitool.html">{link}</a>', teil, name)
            bilder = multitool_pictures(teil)
            self.assertEqual(len(bilder), 1, name)
            self.assertEqual(attr(IMG.search(bilder[0]).group(0), "loading"), "lazy", name)
            for v in ASSET_REF.findall(bilder[0]):
                self.assertIn(f"/dashboard-{lang}-", v, name)


class TestMultitoolVorschaubild(unittest.TestCase):
    def test_multitool_pages_share_their_own_preview(self):
        og = lambda t, prop: re.search(rf'<meta property="{prop}" content="([^"]*)"', t).group(1)
        for name, bild in shell.OG_BILD_SEITE.items():
            t = read(name)
            self.assertTrue(og(t, "og:image").endswith("/" + bild), name)
            self.assertIn("multitool", bild)
            self.assertEqual(re.search(r'<meta name="twitter:image" content="([^"]*)"', t).group(1),
                             og(t, "og:image"), name)
            self.assertEqual(og(t, "og:image:alt"), shell.OG_ALT_SEITE[name], name)
        self.assertEqual(shell.OG_ALT_SEITE["multitool.html"],
                         "ClassTiles Multitool — sieben Werkzeuge für den Unterricht, für iPad und iPhone")
        self.assertEqual(shell.OG_ALT_SEITE["en/multitool.html"],
                         "ClassTiles Multitool — seven classroom tools for iPad and iPhone")
        index = read("index.html")
        self.assertTrue(og(index, "og:image").endswith("/" + shell.OG_BILD["de"]))
        self.assertEqual(og(index, "og:image:alt"), shell.OG_ALT["de"])


if __name__ == "__main__":
    unittest.main()
