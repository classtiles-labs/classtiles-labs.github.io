#!/usr/bin/env python3
"""Erzeugt handbuecher.html — die Übersicht über die Handbücher.

    python3 tools/pages/handbuecher.py

Oben die sechs Modulhandbücher (HANDBUECHER), darunter die Handbücher zu Funktionen, die zu
keinem einzelnen Modul gehören (WEITERE, etwa die Strichliste). Die Umfangszahlen werden beim
Erzeugen eines Handbuchs von tools/handbuch-web.py ausgegeben. Kommt ein Handbuch dazu, hier den
Eintrag ergänzen.

Die Seite wird erzeugt und nicht von Hand gepflegt: sehr ähnliche Kacheln, von denen die
angekündigten nach und nach durch fertige ersetzt werden. Die Zahlen hier hält
tools/tests/test_handbuch_zahlen.py mit den erzeugten Handbuchseiten und en/manuals.html zusammen.
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import shell  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Reihenfolge und Farben folgen den Modulkacheln der Startseite — Handbuch und Modulseite
# sollen sichtbar zusammengehören. Ein Eintrag ohne `claim` gilt als noch nicht geschrieben.
HANDBUECHER = [
    dict(modul=1, farbe="m1", ikone="grades", titel="Notenverwaltung",
         claim="Noten erfassen und auswerten",
         seite="handbuch-notenverwaltung.html",
         pdf="assets/handbuch/ClassTiles-Handbuch-Notenverwaltung.pdf",
         kapitel=12, abbildungen=48, stand="7. August 2026", app="1.0.6"),
    dict(modul=2, farbe="m2", ikone="calendar", titel="Kalender", claim=None),
    dict(modul=3, farbe="m3", ikone="planning", titel="Planung", claim=None),
    dict(modul=4, farbe="m4", ikone="groups", titel="Gruppen & Sitzordnung",
         claim="Gruppen bilden und Plätze zuweisen",
         seite="handbuch-gruppen-sitzordnung.html",
         pdf="assets/handbuch/ClassTiles-Handbuch-Gruppen-Sitzordnung.pdf",
         kapitel=10, abbildungen=28, stand="8. August 2026", app="1.0.6"),
    dict(modul=5, farbe="m5", ikone="documentation", titel="Dokumentation", claim=None),
    dict(modul=6, farbe="m6", ikone="tasks", titel="Klassengeschäfte", claim=None),
]

# Funktionen, die über die Module hinweg reichen. Farbe und Zeichen wie im Kopf der Handbuchseite
# (handbuch-web.py, FUNKTION_META); `ort` sagt, wo man die Funktion in der App findet.
WEITERE = [
    dict(farbe="f1", ikone="tally", titel="Strichliste",
         claim="Festhalten, wer Hausaufgabe oder Material vergessen hat",
         ort="Zu finden in der Notenverwaltung, im Sitzplan und auf dem Dashboard",
         seite="handbuch-strichliste.html",
         pdf="assets/handbuch/ClassTiles-Handbuch-Strichliste.pdf",
         kapitel=12, abbildungen=25, stand="2. Dezember 2026", app="1.2.0"),
    dict(farbe="f2", ikone="routines", titel="Laufende Vorhaben",
         claim="Wiederkehrende Aufgaben im Blick, Etappe für Etappe",
         ort="Zu finden auf dem Dashboard, unter „Demnächst“",
         seite="handbuch-laufende-vorhaben.html",
         pdf="assets/handbuch/ClassTiles-Handbuch-Laufende-Vorhaben.pdf",
         kapitel=8, abbildungen=22, stand="2. Dezember 2026", app="1.2.0"),
]


def mb(rel):
    return os.path.getsize(os.path.join(REPO, rel)) / 1048576


def kachel(h):
    kopf = (f'<span class="glyph">{shell.GLYPHS[h["ikone"]]}</span>'
            f'<b>{html.escape(h["titel"])}</b>')
    if not h["claim"]:
        art = f'Modul {h["modul"]} von 6' if h.get("modul") else "Funktion"
        return (f'<div class="mod soon-tile" style="--c:var(--{h["farbe"]})">{kopf}'
                f'<span>{art}</span>'
                f'<em>In Vorbereitung</em></div>')
    ort = f'<span class="hbort">{html.escape(h["ort"])}</span>' if h.get("ort") else ""
    return (f'<div class="mod" style="--c:var(--{h["farbe"]})">{kopf}'
            f'<span>{html.escape(h["claim"])}</span>{ort}'
            f'<span class="hbfacts">{h["kapitel"]} Kapitel · {h["abbildungen"]} Abbildungen · '
            f'Stand {html.escape(h["stand"])} · App {h["app"]}</span>'
            f'<div class="hblinks"><a class="btn b-solid" href="{h["seite"]}">Online lesen</a>'
            f'<a class="btn b-line" href="{h["pdf"]}" download>PDF · {mb(h["pdf"]):.0f} MB</a></div>'
            f'</div>')


BODY = '''    <div class="pagetitle" style="max-width:none">
      <div class="eyebrow">Handbücher</div>
      <h1>Schritt für Schritt durch ClassTiles</h1>
      <p class="mlead">Zu jedem Modul entsteht ein eigenes Handbuch, dazu kommen Handbücher zu
      Funktionen wie der Strichliste. Alle zeigen Bilder aus der echten App mit erfundenen
      Beispielklassen, und zu jeder Abbildung stehen zwei Sätze: was Sie sehen und was Sie hier
      tun können. Online lesen oder als PDF mitnehmen.</p>
    </div>

    <section style="padding:34px 0 0">
      <div class="head"><h2>Module</h2><p>Ein Handbuch je Modul, in der Reihenfolge der
      App.</p></div>
      <div class="grid">{kacheln}</div>
      <p class="note">Die Handbücher zu Kalender, Planung, Dokumentation und Klassengeschäften
      entstehen nacheinander. Wer wissen will, wann, findet die Ankündigungen
      <a href="https://www.instagram.com/classtiles/" target="_blank" rel="noopener noreferrer">auf
      Instagram</a>.</p>
    </section>

    <section style="padding:56px 0 0">
      <div class="head"><h2>Weitere Handbücher</h2><p>Für Funktionen, die zu keinem einzelnen
      Modul gehören.</p></div>
      <div class="grid">{weitere}</div>
    </section>
'''


def main():
    body = (BODY.replace("{kacheln}", "".join(kachel(h) for h in HANDBUECHER))
            .replace("{weitere}", "".join(kachel(h) for h in WEITERE)))
    fertig = [h for h in HANDBUECHER + WEITERE if h["claim"]]
    desc = (f"Benutzerhandbücher zur Lehrer-App ClassTiles: "
            f"{', '.join(h['titel'] for h in fertig)}. "
            f"Online lesbar und als PDF, weitere in Vorbereitung.")
    page = shell.page("handbuecher.html", "Handbücher — ClassTiles", desc, body)
    with open(os.path.join(REPO, "handbuecher.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print(f"handbuecher.html — {len(fertig)} von {len(HANDBUECHER) + len(WEITERE)} "
          f"Handbüchern verfügbar")


if __name__ == "__main__":
    main()
