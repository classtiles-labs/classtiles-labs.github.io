#!/usr/bin/env python3
"""Erzeugt digitalisierung-ki.html sowie die beiden englischen Hinweisseiten.

    python3 tools/pages/angebot.py

Die Seite war zuerst nur der Hinweis auf kommende Fortbildungen. Seit es Handbücher und
Material gibt, ist sie der Einstieg in den KI-Bereich — das Angebot ist ein Abschnitt darauf
geblieben. Dass die Datei ihren Namen behält, ist Absicht: Navigationspunkt, englischer
Zwilling und alle bestehenden Links bleiben damit gültig.

Die Türen stehen nach Zeitbedarf, nicht nach Themenlogik. Wer aus einem Reel kommt, hat keine
Frage nach Themen, sondern nach Minuten.

Bewusst ohne Datum und ohne Formular: „In Vorbereitung" verspricht nichts, was reißen kann, und
ein mailto: braucht weder Server noch Auftragsverarbeiter — die Datenschutzerklärung bleibt so,
wie sie ist.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import shell  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

MAILTO = "mailto:classtiles@icloud.com?subject=Interesse%3A%20Digitalisierung%20%26%20KI"

THEMEN = [
    ("m2", "Unterricht mit KI vorbereiten",
     "Material und Aufgaben erstellen, differenzieren, Rückmeldungen formulieren. Konkret an "
     "eigenen Beispielen, und ebenso ehrlich dort, wo KI mehr Arbeit macht als sie spart."),
    ("m4", "KI, Datenschutz und Recht",
     "Was an der Schule geht und was nicht: DSGVO, EU AI Act, Schülerdaten in KI-Diensten, "
     "Einwilligungen. Sachlich und verständlich erklärt."),
    ("m1", "Digitaler Lehreralltag",
     "iPad-Workflows, die den Papierstapel wirklich ersetzen: Noten, Planung und Dokumentation "
     "an einer Stelle, unter anderem mit ClassTiles."),
]

FORMATE = [
    ("Fortbildungen und Workshops",
     "Für Kollegien, Fachschaften oder pädagogische Tage, vor Ort oder online. Praxisnah, mit "
     "Zeit zum Ausprobieren am eigenen Gerät statt Folien zum Zusehen."),
    ("Material und Handreichungen",
     "Leitfäden, Vorlagen und erprobte Beispiele zum Mitnehmen. So bleibt nach der Fortbildung "
     "etwas, mit dem du am Montag arbeiten kannst."),
]


# Die vier Türen des Bereichs, sortiert nach Gewicht: Wer hier ankommt, kam wegen eines Themas,
# und die Handbücher sind die Antwort darauf — sie gehören nicht ans Ende.
#
# Auf den Kacheln stand eine Zeitangabe („2 Minuten"), die den Zeitbedarf des Bereichs meinte.
# Sie ist wieder weg: Neben einem Kacheltext liest sie sich als Lesezeit dieser Kachel, und die
# Türen zu Handbüchern und Glossar führen ohnehin auf Seiten, deren Umfang dort selbst steht.
#
# `ziel=None` heißt: die Seite gibt es noch nicht. Die Kachel steht dann sichtbar als
# „In Vorbereitung" da und verlinkt nichts — ein Link auf eine fehlende Seite wäre kein
# Schönheitsfehler, sondern ein Fehler, den tools/check-links.py meldet.
TUEREN = [
    ("ki-kurs.html", "KI-Kurs für Lehrkräfte",
     "Drei Linien von den Grundlagen bis zum eigenen Werkzeug, mit kurzen Stationen zum "
     "Ausprobieren, jede mit einem Prompt zum Mitnehmen. Drei Fragen zeigen dir, wo du "
     "einsteigst."),
    ("ki-handbuecher.html", "Die Handbücher",
     "Sechs Titel über verlässliche KI-Abläufe: von den sechs Grundbegriffen über das "
     "Unterrichtsmaterial bis zur Übungsseite, die im Browser läuft. Zu fünf davon gibt es eine "
     "Kurzfassung."),
    ("ki-material.html", "Material für die Klasse",
     "KI-Ampel, Handreichung und Protokoll: drei fertige A4-Blätter, mit denen die KI-Nutzung "
     "deiner Lerngruppe geregelt ist."),
    ("ki-werkstatt.html", "KI-Werkstatt",
     "Reels zum Nachbauen: Staffel 1 baut in fünf Folgen einen Erwartungshorizont mit Claude "
     "Cowork, mit den Fehlern der KI und den Entscheidungen der Lehrkraft. Dazu alle Vorlagen "
     "zum Kopieren."),
    ("ki-skills.html", "Skills für Claude",
     "Fertige Regeln, die du einmal in Claude hochlädst: ein Wort im Chat, und Claude prüft dein "
     "Arbeitsblatt oder fragt deinen Schüler zurück, statt vorzurechnen. Zwei Skills zum Laden, "
     "mit dem Text zum Anpassen."),
    ("ki-lernspiel.html", "Lernspiel selbst bauen",
     "Zwei Schüler, ein iPad, ein Korb pro richtige Antwort: der Prompt, aus dem dieses "
     "Übungsspiel als einzelne HTML-Datei entsteht. Zum Kopieren, mit Beispielen für "
     "Mathematik, Französisch und Biologie."),
    ("lumara.html", "Lumara: Lernspiel für jedes Fach",
     "Ein Lernspiel im Pixel-Stil: Die Kinder vertreiben den Nebel über einer Insel mit Wissen. "
     "Die Fragen kommen aus deinem Unterricht, als Lernpaket von der KI. Kostenlos, fürs iPad."),
    ("ki-simulation.html", "Simulation statt Schaubild",
     "Aus dem Schaubild im Buch wird eine Simulation mit Reglern: ein Bild, ein Prompt, eine "
     "HTML-Datei. Mit dem Prompt zum Kopieren und der fertigen Simulation zu Angebot und "
     "Nachfrage zum Mitnehmen."),
    ("ki-merkblatt.html", "Tafelbild abfotografiert, Merkblatt fertig",
     "Aus dem Foto des Tafelbilds wird mit einem Prompt ein Merkblatt für deine Klasse als PDF: eine Seite mit "
     "Merksatz, Begriffen, Skizze und drei Kontrollfragen. Mit Prompt zum Kopieren und einem "
     "Beispiel aus Biologie."),
    ("ki-link.html", "HTML-Datei per Link an die Klasse",
     "Deine Simulation oder dein Lernspiel als Link und QR-Code: mit Netlify Drop kostenlos ins "
     "Netz, ohne Download und ohne App für die Klasse. Mit allen Schritten und Stolperfallen."),
    ("ki-teaching-assistant.html", "Teaching Assistant",
     "Ein Beamer-Dashboard für die ganze Stunde, mit KI gebaut: Timer, Lautstärke-Ampel mit "
     "Sternen, Zufallsauswahl, Karten und Vokabeln in einer HTML-Datei. Kostenlos zum Laden."),
    ("ki-serienbrief.html", "Serienbrief mit GiroCode",
     "Ein Elternbrief pro Kind, mit dem Namen im Brief und im GiroCode. Die KI baut das Werkzeug, "
     "die Klassenliste bleibt auf deinem Rechner. Kostenlos zum Laden, mit Prompt."),
    ("ki-referat-feedback.html", "Referat-Feedback mit Stoppuhr",
     "Während des Vortrags tippst du je Kriterium an, nach „Stopp“ steht das Feedback mit "
     "Redezeit und Punkten da. Kostenlos zum Laden, mit Prompt für deinen eigenen Bogen."),
    ("ki-glossar.html", "Glossar",
     "Prompt, Kontext, Halluzination, Agent: die Wörter, die überall vorausgesetzt werden. "
     "Jedes ist erklärt, mit einem Link zu der Stelle im Handbuch, die es ausführlich "
     "behandelt."),
    ("ki-neues.html", "Neu diese Woche",
     "Was sich getan hat, und kleine Handgriffe für den Unterricht, kurz genug für die "
     "Freistunde."),
]


def tuer(ziel, titel, text):
    if not ziel:
        return (f'<div class="mod soon-tile" style="--c:var(--navy-soft)"><b>{titel}</b>'
                f'<span>{text}</span><em>In Vorbereitung</em></div>')
    return (f'<div class="mod" style="--c:var(--navy-soft)"><b>{titel}</b>'
            f'<span>{text}</span>'
            f'<div class="hblinks"><a class="btn b-solid" href="{ziel}">Ansehen</a></div></div>')


def de():
    tueren = "".join(tuer(*t) for t in TUEREN)
    themen = "".join(
        f'<div class="mod" style="--c:var(--{f})"><b>{t}</b><span>{x}</span>'
        f'<em>In Vorbereitung</em></div>' for f, t, x in THEMEN)
    formate = "".join(f'<div class="panel"><h3>{t}</h3><p>{x}</p></div>' for t, x in FORMATE)
    body = f'''    <div class="pagetitle" style="max-width:none">
      <div class="eyebrow">Digitalisierung &amp; KI</div>
      <h1>KI im Unterricht, ohne die Kontrolle abzugeben</h1>
      <p class="mlead">Hier findest du Handbücher, Material für die Klasse und kurze Notizen
      für Lehrkräfte, die mit digitalen Werkzeugen und KI spürbar Zeit sparen und trotzdem
      verstehen wollen, was dabei passiert.</p>
    </div>

    <section style="padding:34px 0 0">
      <div class="two">{tueren}</div>
    </section>

    <section class="rev">
      <div class="box">
        <h2>Woher das kommt</h2>
        <p>ClassTiles ist im eigenen Unterricht entstanden, weil vorhandene Werkzeuge nicht
        gepasst haben. Die Fortbildungen, die gerade entstehen, haben denselben Ursprung: Sie
        sollen zeigen, was sich im Schulalltag bewährt hat. KI ist dabei ein Werkzeug und kein
        Selbstzweck. Sie soll dir Zeit für den Unterricht zurückgeben. Der Datenschutz gehört von Anfang an dazu:
        Schülerdaten sollen nicht versehentlich in einem Chatbot landen.</p>
      </div>
    </section>

    <section class="rev">
      <div class="head">
        <h2>Fortbildungen fürs Kollegium</h2>
        <p>Was hier zum Lesen liegt, soll es auch als Fortbildung geben, zunächst zu drei
        Themen.</p>
      </div>
      <div class="grid">{themen}</div>
      <div class="two" style="margin-top:26px">{formate}</div>
      <p class="note"><b>Noch gibt es nichts zu buchen.</b> Wenn eines der Themen für dich oder
      dein Kollegium interessant ist, schreib uns. So erfahren wir, welche Themen gefragt sind,
      und melden uns, sobald es losgeht.</p>
      <div class="cta">
        <a class="btn b-solid" href="{MAILTO}">Interesse anmelden</a>
        <a class="btn b-line" href="ki-handbuecher.html">Zu den KI-Handbüchern</a>
      </div>
    </section>
'''
    desc = ("KI im Unterricht: Handbücher über verlässliche KI-Abläufe, Material für die Klasse "
            "und ein KI-Kurs für Lehrkräfte. Von der Lehrkraft hinter ClassTiles.")
    return shell.page("digitalisierung-ki.html", "Digitalisierung & KI — ClassTiles", desc, body)


def en_manuals():
    body = '''    <div class="pagetitle"><h1>Manuals</h1>
      <p>Step-by-step guides to ClassTiles</p></div>
    <main class="prose">
      <p>Each ClassTiles module has its own manual, and so do features that are not part of a
      single module, such as the Tally. Every screen is explained with a screenshot: what you see
      and what you can do there. All eight manuals are finished.</p>
      <p><strong>The manuals are currently available in German only.</strong> They are not
      translated yet, and this page will be updated when that changes.</p>
      <ul>
        <li><a href="../handbuch-notenverwaltung.html">Notenverwaltung</a> (Grades) — 14 chapters,
        65 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Notenverwaltung.pdf">PDF</a></li>
        <li><a href="../handbuch-kalender.html">Kalender</a> (Calendar) — 10 chapters, 36 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Kalender.pdf">PDF</a></li>
        <li><a href="../handbuch-planung.html">Planung</a> (Planning) — 11 chapters, 37 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Planung.pdf">PDF</a></li>
        <li><a href="../handbuch-gruppen-sitzordnung.html">Gruppen &amp; Sitzordnung</a>
        (Groups &amp; seating) — 12 chapters, 35 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Gruppen-Sitzordnung.pdf">PDF</a></li>
        <li><a href="../handbuch-dokumentation.html">Dokumentation</a> (Documentation) — 11 chapters,
        38 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Dokumentation.pdf">PDF</a></li>
        <li><a href="../handbuch-klassengeschaefte.html">Klassengeschäfte</a> (Class Tasks) — 11 chapters,
        13 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Klassengeschaefte.pdf">PDF</a></li>
        <li><a href="../handbuch-strichliste.html">Strichliste</a> (Tally) — 12 chapters,
        25 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Strichliste.pdf">PDF</a></li>
        <li><a href="../handbuch-laufende-vorhaben.html">Laufende Vorhaben</a>
        (Ongoing Plans) — 8 chapters, 22 figures ·
        <a href="../assets/handbuch/ClassTiles-Handbuch-Laufende-Vorhaben.pdf">PDF</a></li>
      </ul>
      <p>In the meantime, the <a href="index.html#module">home page</a> describes every module
      in English, along with the <a href="index.html#strichliste">Tally</a> and
      <a href="index.html#vorhaben">Ongoing Plans</a>, and the
      <a href="support.html">support pages</a> answer the most common questions.</p>
    </main>
'''
    desc = ("User manuals for the ClassTiles teacher app — currently available in German only, "
            "readable online and as PDF.")
    return shell.page("en/manuals.html", "Manuals — ClassTiles", desc, body)


def en_ai():
    body = f'''    <div class="pagetitle"><h1>Digitalisation &amp; AI</h1>
      <p>Handbooks and classroom material — German only</p></div>
    <main class="prose">
      <p>Alongside the app there is a growing set of material for teachers who want to use
      digital tools and AI to genuinely lighten their workload — without giving up on
      understanding what these tools actually do.</p>
      <p><strong>All of it is written in German</strong>, because it is built around German
      school practice: the data-protection rules it works from, the way lessons are planned,
      and the wording of the classroom handouts. A translation would need rewriting rather
      than translating, and that is not planned.</p>
      <ul>
        <li><a href="../ki-handbuecher.html">AI handbooks</a> — six titles on building
        reliable, repeatable AI workflows for lesson preparation and teaching material.</li>
        <li><a href="../ki-material.html">Material for the classroom</a> — three ready-made
        A4 sheets that set out what pupils may use AI for, and how they document it.</li>
      </ul>
      <p>Training sessions for schools are in preparation; the
      <a href="../digitalisierung-ki.html">German page</a> carries the details. There is
      nothing to book yet.</p>
      <p><a href="{MAILTO}">Register your interest by email</a></p>
    </main>
'''
    desc = ("AI handbooks and classroom material for teachers, written in German — plus "
            "training sessions in preparation for German-speaking schools.")
    return shell.page("en/digitalisation-ai.html", "Digitalisation & AI — ClassTiles", desc, body)


def main():
    for name, text in (("digitalisierung-ki.html", de()),
                       ("en/manuals.html", en_manuals()),
                       ("en/digitalisation-ai.html", en_ai())):
        with open(os.path.join(REPO, name), "w", encoding="utf-8") as f:
            f.write(text)
        print("  " + name)


if __name__ == "__main__":
    main()
