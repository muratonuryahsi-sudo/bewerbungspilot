#!/usr/bin/env python3
"""Erzeugt die README-Grafiken (SVG) in docs/bilder/. Aufruf: python3 docs/bilder/erzeugen.py
Alle Zahlen in den Grafiken sind Beispiele oder Regeln aus den Werkzeugen, keine persönlichen Daten.
"""
import pathlib
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
INK, MUTED, LINE = "#111827", "#6b7280", "#e5e7eb"
C = {  # Farbe, Hintergrund
    "blau": ("#2563eb", "#eaf1ff"), "orange": ("#d97706", "#fff4e0"), "gruen": ("#15803d", "#e7f6ec"),
    "rot": ("#dc2626", "#fdecec"), "grau": ("#6b7280", "#f3f4f6"), "lila": ("#7c3aed", "#f1ebff"),
}


class Svg:
    def __init__(self, w, h, titel=None, unter=None):
        self.w, self.h, self.t = w, h, []
        self.t.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="20" fill="#ffffff" stroke="{LINE}"/>')
        if titel:
            self.text(32, 46, titel, 20, 700)
        if unter:
            self.text(32, 70, unter, 13, 400, MUTED)

    def add(self, s):
        self.t.append(s)

    def text(self, x, y, s, size=13, weight=400, fill=INK, anchor="start"):
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                 f'text-anchor="{anchor}">{escape(s)}</text>')

    def lines(self, x, y, zeilen, size=13, weight=400, fill=INK, anchor="start", abstand=None):
        abstand = abstand or round(size * 1.35)
        for i, z in enumerate(zeilen):
            self.text(x, y + i * abstand, z, size, weight, fill, anchor)

    def box(self, x, y, w, h, farbe="blau", r=14, schatten=True, voll=False, rand=True):
        f, bg = C[farbe]
        sh = ' filter="url(#s)"' if schatten else ""
        st = f' stroke="{f}" stroke-width="1.5"' if rand else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f if voll else bg}"{st}{sh}/>')

    def pfeil(self, x1, y1, x2, y2, farbe=MUTED, gestrichelt=False):
        d = ' stroke-dasharray="5 5"' if gestrichelt else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{farbe}" stroke-width="2"{d} '
                 f'marker-end="url(#p)"/>')

    def pfad(self, d, farbe=MUTED, gestrichelt=False, pfeil=True):
        g = ' stroke-dasharray="6 6"' if gestrichelt else ""
        m = ' marker-end="url(#p)"' if pfeil else ""
        self.add(f'<path d="{d}" fill="none" stroke="{farbe}" stroke-width="2"{g}{m}/>')

    def speichern(self, name):
        defs = ('<defs><filter id="s" x="-10%" y="-10%" width="120%" height="140%">'
                '<feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity=".08"/></filter>'
                '<marker id="p" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">{defs}' + "".join(self.t) + "</svg>\n")
        (OUT / name).write_text(svg, encoding="utf-8")


def kreislauf():
    s = Svg(900, 300, "Der Kreislauf einer Bewerbung")
    phasen = [("🔎", "Finden", "suchen · punkten", "blau"), ("🛡️", "Prüfen", "Anzeige sicher?", "blau"),
              ("✍️", "Unterlagen", "Anschreiben · CV", "blau"), ("📤", "Absenden", "du sagst „senden“", "orange"),
              ("⏳", "Warten", "Mails · Nachfassen", "blau"), ("🎤", "Gespräch", "Paket · Probe", "blau"),
              ("📈", "Lernen", "Zahlen · Lücken", "gruen")]
    y = 160
    s.pfad("M 806 124 C 760 66, 140 66, 94 124", C["gruen"][0], gestrichelt=True)
    s.add(f'<rect x="330" y="68" width="240" height="24" rx="12" fill="{C["gruen"][1]}"/>')
    s.text(450, 85, "macht die nächste Bewerbung besser", 12, 600, C["gruen"][0], "middle")
    for i, (ic, name, sub, f) in enumerate(phasen):
        x = 90 + i * 120
        if i:
            s.pfeil(x - 120 + 38, y, x - 40, y, "#9ca3af")
        fa, bg = C[f]
        s.add(f'<circle cx="{x}" cy="{y}" r="34" fill="{bg}" stroke="{fa}" stroke-width="2" filter="url(#s)"/>')
        s.text(x, y + 9, ic, 26, 400, INK, "middle")
        s.add(f'<circle cx="{x+25}" cy="{y-25}" r="11" fill="{fa}"/>')
        s.text(x + 25, y - 21, str(i + 1), 12, 700, "#fff", "middle")
        s.text(x, y + 62, name, 14, 700, INK, "middle")
        s.text(x, y + 81, sub, 12, 400, MUTED, "middle")
    for i, (lbl, f) in enumerate((("Agent", "blau"), ("du", "orange"), ("Lernen", "gruen"))):
        x = 640 + i * 80
        s.add(f'<circle cx="{x}" cy="274" r="6" fill="{C[f][0]}"/>')
        s.text(x + 12, 278, lbl, 12, 400, MUTED)
    s.speichern("kreislauf.svg")


def bewerbung():
    s = Svg(980, 340, "Eine Bewerbung, Schritt für Schritt", "Du schickst einen Link, alles bis kurz vor dem Absenden macht der Agent.")
    lanes = (("Du", "orange", 92, 80), ("Agent", "blau", 182, 140))
    for name, f, y, h in lanes:
        s.add(f'<rect x="20" y="{y}" width="940" height="{h}" rx="14" fill="{C[f][1]}" opacity=".55"/>')
        s.text(40, y + h / 2 + 5, name, 14, 700, C[f][0])
    schritte = [("Du", ["🔗 Link", "schicken"]), ("Agent", ["Eckdaten +", "Anzeige-Check"]),
                ("Agent", ["Anschreiben", "+ CV, geprüft"]), ("Agent", ["Formular", "ausfüllen"]),
                ("Du", ["Login +", "Einwilligung"]), ("Agent", ["Übersicht", "zum Prüfen"]),
                ("Du", ["„senden“", ""]), ("Agent", ["Tracker", "aktualisiert"])]
    w, h = 96, 54
    pos = []
    for i, (wer, zeilen) in enumerate(schritte):
        x = 110 + i * 106
        y = 105 if wer == "Du" else 196
        pos.append((x, y))
        f = "orange" if wer == "Du" else "blau"
        s.box(x, y, w, h, f, r=12)
        z = [t for t in zeilen if t]
        s.lines(x + w / 2, y + (31 if len(z) == 1 else 23), z, 12, 600, INK, "middle", 16)
    for (x1, y1), (x2, y2) in zip(pos, pos[1:]):
        if y1 == y2:
            s.pfeil(x1 + w, y1 + h / 2, x2 - 3, y2 + h / 2)
        elif y1 < y2:
            s.pfad(f"M {x1+w} {y1+h/2} C {x1+w+12} {y1+h/2}, {x2+w/2} {y1+h/2}, {x2+w/2} {y2-3}")
        else:
            s.pfad(f"M {x1+w} {y1+h/2} C {x1+w+12} {y1+h/2}, {x2+w/2} {y1+h/2}, {x2+w/2} {y2+h+3}")
    x, _ = pos[1]
    s.pfeil(x + w / 2, 250, x + w / 2, 266, C["rot"][0])
    s.box(x - 40, 268, w + 80, 34, "rot", r=10, schatten=False)
    s.text(x + w / 2, 290, "passt nicht → Grund, fertig", 11, 600, C["rot"][0], "middle")
    s.text(950, 326, "Ohne dein „senden“ geht nichts raus.", 12, 400, MUTED, "end")
    s.speichern("bewerbung.svg")


def finden():
    s = Svg(900, 370, "Finden und bewerten", "Bewertet wird nur nach gelesener Anzeige, nie nach dem Titel.")
    rows = [("40 gefunden", 360, "#93b4f5"), ("28 neu, Rest schon bekannt", 310, "#6a97f0"),
            ("19 ohne K.-o.", 240, "#3f78e8"), ("Top 5 für dich", 170, C["blau"][0])]
    for i, (t, w, f) in enumerate(rows):
        x, y = 220 - w / 2, 104 + i * 54
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="42" rx="21" fill="{f}" filter="url(#s)"/>')
        s.text(220, y + 26, t, 13, 700, "#fff", "middle")
    s.text(220, 340, "Beispielzahlen einer Suche", 12, 400, MUTED, "middle")
    s.text(470, 118, "K.-o. zuerst", 14, 700)
    s.lines(470, 140, ["Studiengang · Ort · Umfang · Abschluss · Sprache.",
                       "Unklar heißt ⚠, nicht raus."], 12, 400, MUTED)
    s.text(470, 196, "Dann Punkte von 0 bis 100", 14, 700)
    seg = [("35", "Fach", "#2563eb"), ("30", "Richtung", "#7c3aed"), ("20", "Erfahrung", "#0891b2"),
           ("15", "Chance", "#d97706")]
    x, W = 470, 398
    for p, n, f in seg:
        w = W * int(p) / 100
        s.add(f'<rect x="{x}" y="210" width="{w-3}" height="30" rx="8" fill="{f}"/>')
        s.text(x + (w - 3) / 2, 230, f"{p} %", 12, 700, "#fff", "middle")
        s.text(x + (w - 3) / 2, 258, n, 12, 600, INK, "middle")
        x += w
    bands = [(0, 45, "eher nicht", "#e5e7eb", MUTED), (45, 60, "prüfen", "#fcd34d", INK),
             (60, 75, "gut", "#86efac", INK), (75, 100, "sehr gut", "#16a34a", "#fff")]
    for a, b, n, f, tf in bands:
        x, w = 470 + W * a / 100, W * (b - a) / 100
        s.add(f'<rect x="{x}" y="284" width="{w-3}" height="28" rx="8" fill="{f}"/>')
        s.text(x + (w - 3) / 2, 303, n, 12, 700, tf, "middle")
        if a:
            s.text(x - 1, 328, str(a), 11, 400, MUTED, "middle")
    s.text(470, 352, "🔥 Frist in 7 Tagen oder weniger · Referral hebt die Chance auf 100", 12, 400, MUTED)
    s.speichern("finden.svg")


def schutz():
    s = Svg(900, 300, "Jede Anzeige wird geprüft, bevor ein Modell sie liest")
    s.box(32, 96, 210, 170, "grau", r=14)
    s.text(52, 124, "📄 stellenanzeige.md", 13, 700)
    for i, w in enumerate((160, 130, 150)):
        s.add(f'<rect x="52" y="{142+i*20}" width="{w}" height="8" rx="4" fill="#d1d5db"/>')
    s.add(f'<rect x="46" y="200" width="182" height="22" rx="6" fill="{C["rot"][1]}" stroke="{C["rot"][0]}" stroke-dasharray="4 3"/>')
    s.text(137, 215, "versteckter Text?", 11, 600, C["rot"][0], "middle")
    s.add(f'<rect x="52" y="234" width="120" height="8" rx="4" fill="#d1d5db"/>')
    s.pfeil(246, 181, 300, 181)
    s.add(f'<circle cx="370" cy="181" r="62" fill="{C["blau"][1]}" stroke="{C["blau"][0]}" stroke-width="2" filter="url(#s)"/>')
    s.text(370, 176, "🛡️", 34, 400, INK, "middle")
    s.text(370, 204, "anzeige_check", 12, 700, C["blau"][0], "middle")
    s.text(370, 268, "räumt unsichtbare Zeichen auf", 12, 400, MUTED, "middle")
    karten = [("rot", "⛔ Anweisung an KI", "Stopp, du entscheidest", 92),
              ("orange", "⚠️ Betrugsmerkmal", "Warnung vor allem anderen", 158),
              ("gruen", "✅ sauber", "weiter zu Anschreiben und CV", 224)]
    for f, t, u, y in karten:
        s.pfad(f"M 434 181 C 480 181, 480 {y+26}, 524 {y+26}", C[f][0])
        s.box(528, y, 340, 52, f, r=12)
        s.text(546, y + 22, t, 13, 700, C[f][0])
        s.text(546, y + 40, u, 12, 400, INK)
    s.speichern("schutz.svg")


def unterlagen():
    s = Svg(900, 330, "Unterlagen mit eingebauten Prüfungen", "Jede Stufe kann stoppen. Erst wenn alles passt, entsteht ein PDF.")
    reihen = [("✍️", "Anschreiben", 104, [("Lint", "Floskeln, Doppelpunkt,", "Platzhalter"),
                                          ("Zweiter Leser", "übernimmt nur", "Belegtes"),
                                          ("PDF", "1 Seite, schwarz-weiß,", "ohne Links")]),
              ("📄", "Lebenslauf", 214, [("Auswahl", "Fakten passend", "zur Anzeige"),
                                        ("Schutz", "keine neuen Zahlen", "oder Tools"),
                                        ("PDF", "1 Seite,", "Deutsch oder Englisch")])]
    for ic, name, y, gates in reihen:
        s.box(32, y, 130, 76, "grau", r=14)
        s.text(97, y + 34, ic, 22, 400, INK, "middle")
        s.text(97, y + 60, name, 13, 700, INK, "middle")
        for i, (t, a, b) in enumerate(gates):
            x = 196 + i * 172
            s.pfeil(x - 30 if i == 0 else x - 20, y + 38, x - 4, y + 38)
            s.box(x, y, 152, 76, "blau", r=14)
            s.text(x + 14, y + 26, t, 13, 700, C["blau"][0])
            s.lines(x + 14, y + 46, [a, b], 11, 400, INK, abstand=15)
            s.add(f'<circle cx="{x+136}" cy="{y+18}" r="9" fill="{C["gruen"][0]}"/>')
            s.text(x + 136, y + 22, "✓", 11, 700, "#fff", "middle")
        s.pfad(f"M 692 {y+38} C 716 {y+38}, 716 190, 736 190", MUTED)
    s.box(740, 120, 128, 140, "lila", r=16)
    s.text(804, 168, "🤖", 30, 400, INK, "middle")
    s.text(804, 198, "ATS-Check", 13, 700, C["lila"][0], "middle")
    s.lines(804, 218, ["liest das PDF", "wie ein Portal"], 11, 400, INK, "middle", 15)
    s.text(868, 312, "→ fertiges PDF im Bewerbungsordner und in deinen Unterlagen", 12, 400, MUTED, "end")
    s.speichern("unterlagen.svg")


def nachfassen():
    s = Svg(900, 400, "Wann nachfragen, wann abhaken", "Konzerne antworten in DACH deutlich langsamer, darum hängt alles an der Firmengröße.")
    x0, px = 210, 11
    for t in range(0, 57, 7):
        x = x0 + t * px
        s.add(f'<line x1="{x}" y1="96" x2="{x}" y2="292" stroke="{LINE}"/>')
        s.text(x, 310, str(t), 11, 400, MUTED, "middle")
    s.text(36, 310, "Tage ohne Nachricht", 11, 600, MUTED)
    reihen = [("🚀 Startup", 14, 21), ("🏢 KMU", 21, 42), ("🏛️ Konzern", 28, 56), ("🎤 nach Gespräch", 10, 28)]
    for i, (n, nf, ab) in enumerate(reihen):
        y = 112 + i * 46
        s.text(36, y + 5, n, 13, 600)
        s.add(f'<rect x="{x0}" y="{y-7}" width="{ab*px}" height="14" rx="7" fill="{C["grau"][1]}"/>')
        s.add(f'<rect x="{x0}" y="{y-7}" width="{nf*px}" height="14" rx="7" fill="{C["blau"][1]}"/>')
        s.add(f'<circle cx="{x0+nf*px}" cy="{y}" r="9" fill="{C["orange"][0]}" stroke="#fff" stroke-width="2"/>')
        s.text(x0 + nf * px, y - 14, f"{nf}", 11, 700, C["orange"][0], "middle")
        s.add(f'<circle cx="{x0+ab*px}" cy="{y}" r="9" fill="{C["grau"][0]}" stroke="#fff" stroke-width="2"/>')
        s.text(x0 + ab * px, y - 14, f"{ab}", 11, 700, MUTED, "middle")
    s.add(f'<circle cx="214" cy="336" r="7" fill="{C["orange"][0]}"/>')
    s.text(228, 340, "kurz nachfragen", 12, 400, INK)
    s.add(f'<circle cx="364" cy="336" r="7" fill="{C["grau"][0]}"/>')
    s.text(378, 340, "als „keine Antwort“ abhaken", 12, 400, INK)
    s.text(36, 376, "Nach einer Nachfrage wartet das Werkzeug weitere 14 Tage. Es schlägt nur vor, du entscheidest.",
           12, 400, MUTED)
    s.speichern("nachfassen.svg")


def status():
    s = Svg(900, 250, "Die Zustände im Tracker")
    def chip(x, y, t, f, w=150):
        s.box(x, y, w, 38, f, r=19, schatten=False)
        s.text(x + w / 2, y + 24, t, 13, 700, C[f][0], "middle")
    chip(50, 130, "in Prüfung", "blau")
    chip(340, 80, "Gespräch", "lila")
    chip(660, 70, "Zusage", "gruen")
    chip(660, 125, "Absage", "rot")
    chip(660, 180, "keine Antwort", "grau")
    s.pfad("M 200 149 C 270 149, 280 99, 336 99")
    s.pfad("M 490 99 C 580 99, 590 89, 656 89")
    s.pfad("M 490 104 C 580 104, 590 144, 656 144")
    s.pfad("M 200 152 C 400 180, 560 144, 656 144")
    s.pfad("M 200 158 C 380 215, 560 199, 656 199", "#9ca3af", gestrichelt=True)
    s.text(32, 232, "📬 Der Mail-Abgleich setzt die Zustände, auf Wunsch jeden Montag automatisch.", 12, 400, MUTED)
    s.speichern("status.svg")


def gespraech():
    s = Svg(900, 300, "Gespräch vorbereiten", "Grundlage ist genau das, was die Firma von dir gelesen hat.")
    ein = ["📄 Anzeige", "✍️ Anschreiben", "🧾 Lebenslauf", "👤 Profil", "⭐ STAR-Beispiele"]
    for i, t in enumerate(ein):
        y = 96 + i * 38
        s.box(32, y, 170, 30, "grau", r=15, schatten=False)
        s.text(48, y + 20, t, 12, 600)
        s.pfad(f"M 202 {y+15} C 250 {y+15}, 250 185, 290 185")
    s.box(294, 130, 190, 110, "blau", r=16)
    s.text(389, 172, "🎯", 26, 400, INK, "middle")
    s.text(389, 200, "Vorbereitungspaket", 13, 700, C["blau"][0], "middle")
    s.text(389, 220, "je Gesprächsrunde", 11, 400, MUTED, "middle")
    aus = [("Selbstpräsentation", "2 Minuten, frei sprechen"), ("Wahrscheinliche Fragen", "mit ehrlichen Brücken für Lücken"),
           ("Gehalt und Gegenfragen", "Anker aus aktuellen Zahlen"), ("Dankesmail", "Entwurf, du sendest selbst")]
    for i, (t, u) in enumerate(aus):
        y = 92 + i * 46
        s.pfad(f"M 484 185 C 520 185, 520 {y+19}, 548 {y+19}")
        s.box(552, y, 316, 40, "gruen", r=12, schatten=False)
        s.text(568, y + 17, t, 12, 700, C["gruen"][0])
        s.text(568, y + 32, u, 11, 400, INK)
    s.box(294, 258, 190, 30, "orange", r=15, schatten=False)
    s.text(389, 278, "🎭 Probegespräch im Chat", 12, 700, C["orange"][0], "middle")
    s.pfeil(389, 242, 389, 255, C["orange"][0])
    s.speichern("gespraech.svg")


def lernen():
    s = Svg(900, 330, "Aus den eigenen Zahlen lernen", "Beispielwerte. Gruppen unter 5 Bewerbungen bekommen keine Prozentzahl.")
    s.box(32, 92, 400, 214, "grau", r=16)
    s.text(52, 120, "📊 Kennzahlen", 14, 700)
    for i, (n, p, f) in enumerate((("gesendet", 100, "#93b4f5"), ("Antwort", 78, "#6a97f0"),
                                   ("Gespräch", 12, C["blau"][0]), ("Zusage", 4, C["gruen"][0]))):
        y = 136 + i * 28
        s.text(52, y + 14, n, 12, 400, MUTED)
        s.add(f'<rect x="130" y="{y+2}" width="{max(6, 2.3*p)}" height="16" rx="8" fill="{f}"/>')
        s.text(140 + max(6, 2.3 * p), y + 15, f"{p} %", 11, 700, INK)
    s.add(f'<rect x="48" y="252" width="368" height="42" rx="10" fill="#fff" stroke="{LINE}"/>')
    s.lines(60, 269, ["💡 Mit Referral führt öfter zum Gespräch", "(20 %) als ohne Referral (6 %)."], 11, 400, INK, abstand=15)
    s.box(468, 92, 400, 214, "grau", r=16)
    s.text(488, 120, "🎯 Lücken, die immer wiederkommen", 14, 700)
    for i, (t, n) in enumerate((("Docker", 9), ("Azure", 7), ("TypeScript", 5))):
        y = 140 + i * 30
        s.text(488, y + 14, t, 12, 600)
        s.add(f'<rect x="580" y="{y+2}" width="{n*22}" height="16" rx="8" fill="{C["orange"][0]}"/>')
        s.text(588 + n * 22, y + 15, f"{n} Anzeigen", 11, 400, MUTED)
    s.pfeil(668, 236, 668, 250, C["gruen"][0])
    s.box(500, 254, 336, 40, "gruen", r=12, schatten=False)
    s.text(668, 279, "Lernplan mit Nachweis fürs Profil", 12, 700, C["gruen"][0], "middle")
    s.speichern("lernen.svg")


def daten():
    s = Svg(900, 300, "Code und Daten getrennt", "Das Repo enthält nur Werkzeuge und Regeln. Deine Daten bleiben auf deinem Rechner.")
    s.box(32, 96, 330, 160, "blau", r=18)
    s.text(52, 126, "📦 Repo, öffentlich", 14, 700, C["blau"][0])
    s.box(538, 96, 330, 160, "gruen", r=18)
    s.text(558, 126, "🔒 Datenordner, nur lokal", 14, 700, C["gruen"][0])

    def chips(x, y, items, f):
        cx, cy = x, y
        for t in items:
            w = len(t) * 7.2 + 22
            if cx + w > x + 296:
                cx, cy = x, cy + 36
            s.add(f'<rect x="{cx}" y="{cy}" width="{w}" height="26" rx="13" fill="#fff" stroke="{C[f][0]}" stroke-opacity=".35"/>')
            s.text(cx + w / 2, cy + 17, t, 12, 600, INK, "middle")
            cx += w + 8
    chips(52, 144, ["tools/", "skills/", "docs/", "vorlagen/", "portale.md", "AGENTS.md"], "blau")
    chips(558, 144, ["profil.md", "cv_daten.json", "bewerbungen.json", "bewerbungen/", "recherche/", "star.md"], "gruen")
    s.pfeil(366, 160, 532, 160, C["blau"][0])
    s.text(450, 150, "liest und schreibt", 12, 600, C["blau"][0], "middle")
    s.add(f'<rect x="388" y="186" width="124" height="30" rx="15" fill="{C["rot"][1]}"/>')
    s.text(450, 206, "🚧 Commit-Schutz", 12, 700, C["rot"][0], "middle")
    s.pfeil(703, 258, 703, 270, MUTED)
    s.text(703, 288, "🌐 uebersicht.html", 13, 700, INK, "middle")
    s.speichern("daten.svg")


if __name__ == "__main__":
    for f in (kreislauf, bewerbung, finden, schutz, unterlagen, nachfassen, status, gespraech, lernen, daten):
        f()
    print("SVGs erzeugt in", OUT)
