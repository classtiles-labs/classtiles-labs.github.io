"""Tests für handbuch-web.py gegen ein Mini-Handbuch (1 Bild, 2 Kapitel)."""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "tools")
FIXTURE = os.path.join(TOOLS, "tests", "fixtures", "mini-handbuch")
sys.path.insert(0, TOOLS)

spec = importlib.util.spec_from_file_location("handbuch_web",
                                              os.path.join(TOOLS, "handbuch-web.py"))
handbuch_web = importlib.util.module_from_spec(spec)
spec.loader.exec_module(handbuch_web)


class TestParse(unittest.TestCase):
    def setUp(self):
        self.meta = handbuch_web.parse(FIXTURE)

    def test_title_and_claim_come_from_the_cover(self):
        # Der Deckblatt-Titel steht im Druck mit weichem Trennstrich und Zeilenumbruch:
        # "Pro&shy;be<br>&amp; Muster". Erwartet wird der Klartext — genau daran ist der
        # echte Titel "Gruppen &amp;<br>Sitzordnung" einmal zerbrochen und als
        # "Gruppen &amp;amp; Sitzordnung" auf der Seite gelandet.
        self.assertEqual(self.meta["titel"], "Probe & Muster")
        self.assertEqual(self.meta["claim"], "Nur zum Testen")

    def test_title_survives_line_break_and_entity_without_double_escaping(self):
        titel = self.meta["titel"]
        self.assertNotIn("&amp;", titel)
        self.assertNotIn("<br", titel)
        self.assertNotIn("\xad", titel)
        self.assertEqual(self.meta["modul"], 2)

    def test_colophon_is_read(self):
        self.assertEqual(self.meta["app"], "1.0.6 (157)")
        self.assertEqual(self.meta["stand"], "9. August 2026")
        self.assertEqual(self.meta["beispielklasse"], "8a · Deutsch · 2 Schüler:innen")
        self.assertEqual(self.meta["beispielklasse_titel"], "Beispielklasse")

    def test_colophon_accepts_several_example_classes(self):
        # Kalender (Modul 2) nennt drei Klassen in der Zeile „Beispielklassen“; die Seite übernimmt die Mehrzahl.
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        ziel = os.path.join(tmp, "mini")
        shutil.copytree(FIXTURE, ziel)
        pfad = os.path.join(ziel, "handbuch.html")
        with open(pfad, encoding="utf-8") as f:
            text = f.read()
        text = re.sub(r'<span class="k">Beispielklasse</span><span class="v">.*?</span>',
                      '<span class="k">Beispielklassen</span><span class="v">8a · 7b · 10c</span>', text)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(text)
        meta = handbuch_web.parse(ziel)
        self.assertEqual(meta["beispielklasse_titel"], "Beispielklassen")
        self.assertEqual(meta["beispielklasse"], "8a · 7b · 10c")

    def test_colophon_accepts_example_boards(self):
        # Klassengeschäfte (Modul 6) kennt keine Klassen; das Deckblatt nennt „Beispiel-Boards“, die Seite übernimmt es.
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        ziel = os.path.join(tmp, "mini")
        shutil.copytree(FIXTURE, ziel)
        pfad = os.path.join(ziel, "handbuch.html")
        with open(pfad, encoding="utf-8") as f:
            text = f.read()
        text = re.sub(r'<span class="k">Beispielklasse</span><span class="v">.*?</span>',
                      '<span class="k">Beispiel-Boards</span><span class="v">Wandertag 7b · Projektwoche</span>', text)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(text)
        meta = handbuch_web.parse(ziel)
        self.assertEqual(meta["beispielklasse_titel"], "Beispiel-Boards")
        self.assertEqual(meta["beispielklasse"], "Wandertag 7b · Projektwoche")

    def test_chapters_are_collected_in_order(self):
        self.assertEqual(self.meta["kapitel"], [(1, "Erstes Kapitel"), (2, "Zweites Kapitel")])

    def test_figures_are_counted(self):
        self.assertEqual(self.meta["abbildungen"], 1)

    def test_cover_and_toc_are_dropped(self):
        self.assertNotIn('class="cover"', self.meta["body"])
        self.assertNotIn('class="toc"', self.meta["body"])
        self.assertNotIn("<svg", self.meta["body"])

    def test_chapter_headings_get_stable_anchors(self):
        self.assertIn('id="kapitel-1"', self.meta["body"])
        self.assertIn('id="kapitel-2"', self.meta["body"])

    def test_content_markup_survives_unchanged(self):
        for needle in ('class="figtitle"', 'class="sehen"', 'class="tun"', 'class="box warn"',
                       'class="ui"', "<table>"):
            self.assertIn(needle, self.meta["body"], needle)


class TestBuild(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hbtest-")
        os.makedirs(os.path.join(self.tmp, "assets"))
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "handbuch-web.py"), FIXTURE,
                            "--slug", "probe", "--modul", "2", "--root", self.tmp],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.out = r.stdout
        with open(os.path.join(self.tmp, "handbuch-probe.html"), encoding="utf-8") as f:
            self.page = f.read()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_webp_is_written_and_referenced(self):
        self.assertTrue(os.path.exists(
            os.path.join(self.tmp, "assets", "handbuch", "probe", "01-probe.webp")))
        self.assertIn('src="assets/handbuch/probe/01-probe.webp"', self.page)
        self.assertNotIn("screenshots/", self.page)

    def test_images_carry_dimensions_and_lazy_loading(self):
        img = re.search(r'<img[^>]*01-probe\.webp[^>]*>', self.page).group(0)
        self.assertIn('width="240"', img)
        self.assertIn('height="160"', img)
        self.assertIn('loading="lazy"', img)

    def test_page_carries_the_site_shell(self):
        self.assertIn('<div class="bar" id="bar">', self.page)
        self.assertIn("<footer>", self.page)
        self.assertIn("cloudflareinsights.com/beacon.min.js", self.page)

    def test_title_is_escaped_exactly_once_on_the_page(self):
        self.assertIn("Probe &amp; Muster", self.page)
        self.assertNotIn("&amp;amp;", self.page)

    def test_chapter_navigation_links_every_chapter(self):
        self.assertIn('href="#kapitel-1"', self.page)
        self.assertIn('href="#kapitel-2"', self.page)

    def test_handbook_css_is_scoped_to_avoid_collisions(self):
        """.lead, .box und .t heißen auf der Website schon etwas anderes — deshalb `.hb`."""
        self.assertIn('<article class="hb"', self.page)
        css = self.page.split("<style>", 1)[1].split("</style>", 1)[0]
        self.assertIn(".hb .box{", css)
        for regel in (".hb .lead{", ".hb .ui{", ".hb figcaption{"):
            self.assertIn(regel, css, regel)

    def test_warn_and_tip_boxes_use_design_tokens_not_raw_hex(self):
        """Farben nur über Tokens, sonst bricht der Dunkelmodus für diese eine Kante."""
        css = self.page.split("<style>", 1)[1].split("</style>", 1)[0]
        self.assertIn(".hb .box.warn{border-left-color:var(--hb-warn)}", css)
        self.assertIn(".hb .box.tip{border-left-color:var(--hb-tip)}", css)
        self.assertNotIn(".hb .box.warn{border-left-color:#", css)
        self.assertNotIn(".hb .box.tip{border-left-color:#", css)

    def test_summary_line_is_printed(self):
        self.assertIn("2 Kapitel", self.out)
        self.assertIn("1 Abbildungen", self.out)

    def test_rerun_produces_identical_output(self):
        first = self.page
        subprocess.run([sys.executable, os.path.join(TOOLS, "handbuch-web.py"), FIXTURE,
                        "--slug", "probe", "--modul", "2", "--root", self.tmp],
                       capture_output=True, text=True, check=True)
        with open(os.path.join(self.tmp, "handbuch-probe.html"), encoding="utf-8") as f:
            second = f.read()
        self.assertEqual(first, second)


FUNKTION = os.path.join(TOOLS, "tests", "fixtures", "mini-funktion")


def baue(quelle, root, *args):
    return subprocess.run([sys.executable, os.path.join(TOOLS, "handbuch-web.py"), quelle,
                           "--root", root, *args], capture_output=True, text=True)


class TestFunktionParse(unittest.TestCase):
    """Handbücher zu Funktionen wie der Strichliste haben keine Modulnummer auf dem Deckblatt."""

    def setUp(self):
        self.meta = handbuch_web.parse(FUNKTION)

    def test_cover_without_module_number_is_read(self):
        self.assertIsNone(self.meta["modul"])
        self.assertEqual(self.meta["titel"], "Strichliste")

    def test_where_to_find_it_is_read_from_the_colophon_as_plain_text(self):
        self.assertEqual(self.meta["ort"], "Notenverwaltung & Sitzplan")

    def test_module_handbook_has_no_where_to_find_it(self):
        self.assertEqual(handbuch_web.parse(FIXTURE)["ort"], "")


class TestFunktionBuild(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hbtest-")
        os.makedirs(os.path.join(self.tmp, "assets"))
        r = baue(FUNKTION, self.tmp, "--slug", "strichprobe", "--funktion", "strichliste")
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(self.tmp, "handbuch-strichprobe.html"), encoding="utf-8") as f:
            self.page = f.read()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_eyebrow_names_a_function_not_a_module(self):
        self.assertIn('<div class="eyebrow">Benutzerhandbuch · Funktion</div>', self.page)
        self.assertNotIn("Benutzerhandbuch · Modul", self.page)

    def test_own_colour_and_glyph(self):
        self.assertIn('<div class="hbhead" style="--c:var(--f1)">', self.page)
        self.assertIn('<div class="hblayout" style="--c:var(--f1)">', self.page)
        self.assertIn(handbuch_web.shell.GLYPHS["tally"], self.page)

    def test_where_to_find_it_heads_the_facts_and_is_escaped_once(self):
        fakten = re.search(r'<div class="hbmeta">(.*?)</div>', self.page).group(1)
        self.assertTrue(fakten.startswith(
            "<span><b>Zu finden in</b> Notenverwaltung &amp; Sitzplan</span>"), fakten)
        self.assertNotIn("&amp;amp;", self.page)

    def test_closing_link_points_to_the_section_on_the_start_page(self):
        fuss = re.search(r'<div class="hbfoot">(.*?)</div>', self.page, re.S).group(1)
        self.assertIn('<a href="index.html#strichliste">Strichliste auf der Startseite →</a>', fuss)
        self.assertNotIn("modul-", fuss)

    def test_description_calls_it_a_function(self):
        self.assertIn("Benutzerhandbuch zur ClassTiles-Funktion Strichliste:", self.page)

    def test_pdf_is_copied(self):
        self.assertTrue(os.path.exists(os.path.join(
            self.tmp, "assets", "handbuch", "ClassTiles-Handbuch-Strichliste.pdf")))
        self.assertIn('href="assets/handbuch/ClassTiles-Handbuch-Strichliste.pdf" download',
                      self.page)


class TestAufrufPruefung(unittest.TestCase):
    """Falscher Weg für das Handbuch: abbrechen, statt eine schiefe Seite zu schreiben."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hbtest-")
        os.makedirs(os.path.join(self.tmp, "assets"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def assertAbbruch(self, r, text):
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(text, r.stderr)
        self.assertEqual([n for n in os.listdir(self.tmp) if n.endswith(".html")], [])

    def test_function_route_refuses_a_module_handbook(self):
        r = baue(FIXTURE, self.tmp, "--slug", "x", "--funktion", "strichliste")
        self.assertAbbruch(r, "Modul 2")

    def test_module_route_refuses_a_function_handbook(self):
        r = baue(FUNKTION, self.tmp, "--slug", "x", "--modul", "1")
        self.assertAbbruch(r, "keine Modulnummer")

    def test_function_must_match_the_title_on_the_cover(self):
        r = baue(FUNKTION, self.tmp, "--slug", "x", "--funktion", "vorhaben")
        self.assertAbbruch(r, "Strichliste")

    def test_module_and_function_together_are_refused(self):
        r = baue(FIXTURE, self.tmp, "--slug", "x", "--modul", "2", "--funktion", "strichliste")
        self.assertAbbruch(r, "not allowed with")

    def test_one_of_them_is_required(self):
        r = baue(FIXTURE, self.tmp, "--slug", "x")
        self.assertAbbruch(r, "required")

    def ohne_zeile(self, schluessel):
        """Kopie des Funktions-Handbuchs, deren Kolophon die Zeile `schluessel` nicht hat."""
        quelle = os.path.join(self.tmp, "quelle")
        shutil.copytree(FUNKTION, quelle)
        pfad = os.path.join(quelle, "handbuch.html")
        with open(pfad, encoding="utf-8") as f:
            text = f.read()
        zeile = re.compile(r'\s*<div><span class="k">' + re.escape(schluessel) + r'</span>.*?</div>')
        text, n = zeile.subn("", text, count=1)
        self.assertEqual(n, 1, schluessel)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(text)
        return quelle

    def test_function_without_where_to_find_it_is_refused(self):
        r = baue(self.ohne_zeile("Zu finden in"), self.tmp, "--slug", "x", "--funktion", "strichliste")
        self.assertAbbruch(r, "Zu finden in")

    def test_missing_colophon_entry_is_refused(self):
        for schluessel in ("Stand", "App-Version", "Abbildungen", "Beispielklasse"):
            with self.subTest(schluessel=schluessel):
                quelle = self.ohne_zeile(schluessel)
                r = baue(quelle, self.tmp, "--slug", "x", "--funktion", "strichliste")
                self.assertAbbruch(r, f"Im Kolophon fehlt: {schluessel}")
                shutil.rmtree(quelle)


class TestModulWegUnveraendert(unittest.TestCase):
    def test_module_page_keeps_its_eyebrow_and_closing_link(self):
        tmp = tempfile.mkdtemp(prefix="hbtest-")
        try:
            os.makedirs(os.path.join(tmp, "assets"))
            r = baue(FIXTURE, tmp, "--slug", "probe", "--modul", "2")
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(os.path.join(tmp, "handbuch-probe.html"), encoding="utf-8") as f:
                page = f.read()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertIn('<div class="eyebrow">Benutzerhandbuch · Modul 2 von 6</div>', page)
        self.assertIn('<a href="modul-kalender.html">Kalender im Überblick →</a>', page)
        self.assertIn('<div class="hbhead" style="--c:var(--m2)">', page)
        self.assertNotIn("Zu finden in", page)


class TestFunktionsFarben(unittest.TestCase):
    def test_every_function_colour_exists_in_light_and_dark_mode(self):
        with open(os.path.join(TOOLS, "shell", "site.css"), encoding="utf-8") as f:
            css = f.read()
        hell = re.search(r":root\{(.*?)\}", css, re.S).group(1)
        dunkel = re.search(r"@media \(prefers-color-scheme: dark\)\{\s*:root\{(.*?)\}", css,
                           re.S).group(1)
        for farbe, *_ in handbuch_web.FUNKTION_META.values():
            with self.subTest(farbe=farbe):
                self.assertRegex(hell, rf"--{farbe}:#[0-9a-f]{{6}};")
                self.assertRegex(dunkel, rf"--{farbe}:#[0-9a-f]{{6}};")

    def test_every_function_has_colour_glyph_and_anchor(self):
        for name, (farbe, ikone, ziel, titel) in handbuch_web.FUNKTION_META.items():
            self.assertIn(ikone, handbuch_web.shell.GLYPHS, name)
            self.assertRegex(farbe, r"^f\d$")
            self.assertTrue(ziel.startswith("index.html#"), ziel)


if __name__ == "__main__":
    unittest.main()
