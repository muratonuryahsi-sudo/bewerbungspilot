# Modul 7: Kennzahlen und Kalibrierung – Design

Stand 03.12.2026. Vorbild ist das Dashboard aus ai-job-search, angepasst an Werkstudent und Pflichtpraktikum in DACH.

## Ziel und Warum
`uebersicht.html` zeigt heute Tabellen und ein paar Zählkacheln. Nicht sichtbar ist, wo die Bewerbungen hängen bleiben (keine Antwort, Absage vor oder nach dem Gespräch), ob Referral, Anschreiben oder Review etwas bringen, und ob die Rank-Punkte zum Ergebnis passen. Ziel sind ehrliche Zahlen mit Hinweis, wenn die Menge zu klein ist, damit Entscheidungen (mehr Referral, andere Richtung, weniger Masse) auf Daten beruhen.

## Ziele
- `tools/kennzahlen.py` rechnet alles aus `bewerbungen.json`, den Bewerbungsordnern und `recherche/stellen.json`. Ausgabe als Text oder `--json`.
- `generate_overview.py` bekommt einen Abschnitt „Kennzahlen“ mit denselben Funktionen.
- Kalibrierungstabelle Rank-Band gegen Ergebnis, mit Hinweis „noch zu wenig Daten“.
- `track.py feld … referral ja|nein` als sauberes Feld.

## Nicht-Ziele
- Keine automatische Änderung der Rank-Gewichte (Ansatz C verworfen, zu wenig Gespräche).
- Keine Diagramm-Bibliothek, kein JavaScript. Balken in reinem HTML/CSS.
- Keine Nachpflege alter Einträge durch das Werkzeug (Größe, Referral bleiben leer, bis die Person sie setzt).

## Anti-Ziele
- Prozentzahlen aus 2 Bewerbungen, die wie Erkenntnisse aussehen.
- Vergleiche, die Ursache behaupten („Referral verdoppelt die Chance“), wo nur Zusammenhang da ist.

## Ansätze
- A: nur HTML-Abschnitt. Einfach, aber ungetestet und für den Agenten nicht lesbar.
- **B: Werkzeug plus HTML (gewählt).** Eine Rechenstelle, getestet, Text/JSON für den Agenten.
- C: B plus automatische Gewichtsanpassung. Verworfen.

## Begriffe
- **gesendet**: alle Einträge außer Status `nicht abgeschlossen`.
- **Antwort**: Status `Absage`, `Gespräch`, `Zusage`, oder Feld `termin` gesetzt.
- **Gespräch erreicht**: Status `Gespräch` oder `Zusage`, oder Feld `termin` gesetzt (auch wenn danach `Absage`).
- **Zusage**: Status `Zusage`.
- **offen**: `in Prüfung`, `unklar`. **still**: `keine Antwort`.
- **Antwortzeit**: Tage von `datum` bis `update` bei Einträgen mit Antwort (Näherung, `update` ändert sich nur bei `set`). Median und Spanne.
- **Referral**: Feld `referral` (`ja|nein`). Fehlt es, Notiz enthält `referral|empfehlung|empfohlen` → ja, sonst unbekannt.
- **Anschreiben**: im Ordner liegt `anschreiben_spec.json`, `spec.json` (alter Name), `anschreiben.tex` oder `anschreiben.pdf`. **Review**: `bewerbungen/<ordner>/review/` existiert. Ohne `ordner` unbekannt.
- **Rank-Band**: Eintrag in `stellen.json` mit Status `beworben`, Abgleich wie `rank.tracker_treffer` (Firma normalisiert, Titel enthält einander); Band aus dem Eintrag.
- **reif**: Antwort vorhanden oder `datum` mindestens 21 Tage her. Quoten (Trichter und Gruppen) nur über reife Einträge (Spalte „Basis“), sonst ziehen frische Bewerbungen ohne Chance auf Antwort die Quote nach unten. Gezeigt werden immer beide Zahlen, gesendet und Basis.
- **Mindestmenge**: eine Gruppe mit Basis unter 5 zeigt die Zahlen, aber Quote als „–“ und Hinweis „zu wenig Daten“.

## Aufbau

### `tools/kennzahlen.py`
Reine Funktionen auf Listen, Datum `heute` als Parameter:
- `eintraege_anreichern(eintraege, daten) -> list` ergänzt je Eintrag `referral`, `anschreiben`, `review`, `band` (Werte `ja|nein|unbekannt`, Band oder `None`).
- `trichter(eintraege) -> dict` gesendet, Antwort, Gespräch, Zusage, offen, still mit Quoten bezogen auf gesendet (Antwort, Gespräch) und auf Gespräch (Zusage).
- `antwortzeit(eintraege) -> dict` Median, min, max in Tagen, getrennt nach Absage und Gespräch.
- `nach_gruppe(eintraege, feld) -> list` je Wert des Felds (art, groesse, referral, anschreiben, review, band, monat) gesendet, Antwortquote, Gesprächsquote, Hinweis bei < 5.
- `zeitraum(eintraege, heute, tage) -> list` Filter auf die letzten N Tage nach `datum`.
- `auswerten(eintraege, daten, heute, tage=None) -> dict` alles zusammen.
CLI `kennzahlen.py [--tage 90] [--json]`: Text mit Trichter, Antwortzeit, Tabellen je Gruppe, Kalibrierung. Ohne `--tage` alle Einträge. Schreibt nichts.

### `generate_overview.py`
Abschnitt „Kennzahlen“ unter den Kacheln, vor „Aktiv“, zuklappbar (`<details open>`): Trichter als waagrechte Balken (Breite = Anteil an gesendet), Antwortzeit, je eine kleine Tabelle Referral, Art, Anschreiben/Review, letzte 6 Monate, Kalibrierung. Gruppen unter 5 in Grau mit „zu wenig Daten“. Importiert `tools/kennzahlen.py`; fehlt es oder wirft es, bleibt die Seite wie bisher (ohne Abschnitt) und gibt eine Warnung aus.

### Darstellung (überarbeitet 03.12.2026)
Von oben nach unten, damit zuerst der Stand und dann die Handlung sichtbar ist:
- Vier Karten mit den Kernzahlen (Antwort bekommen, Gespräch erreicht, Zusagen, Absage kommt nach), darunter jeweils „X von Basis“ und der Wert der letzten 90 Tage.
- „Was auffällt“, bis zu drei Sätze aus `kennzahlen.erkenntnisse()` (größter Unterschied der Gesprächs- oder Antwortquote je Gruppe, Monatsvergleich). Gruppen ohne genug Daten werden in einer leisen Zeile genannt.
- Trichter als Schritte gesendet, Antwort, Gespräch, Zusage mit Übergangsquote dazwischen.
- „Gesprächsquote im Vergleich“ als Balken je Feld mit mindestens zwei vergleichbaren Gruppen, Balken relativ zur höchsten Quote.
- Alle Zahlen als Tabelle zugeklappt unter „Alle Zahlen“.
Layout mit `auto-fit`/`minmax(min(100%, …))`, geprüft bei 360, 768, 1024 und 1440 px ohne Überlauf und Überlappung.

### `track.py`
`FELDER["referral"]` mit Werten `ja|nein`.

### Skills
- `bewerbung`: beim Eintragen mit Referral `track.py feld … referral ja` setzen.
- `nachfassen`: nach dem Abhaken einmal `kennzahlen.py --tage 90` und die zwei auffälligsten Zahlen in einer Zeile nennen, nur wenn die Gruppen groß genug sind.

## Tests (`tests/test_kennzahlen.py`)
Trichter mit allen Status und `termin` bei Absage; `nicht abgeschlossen` zählt nicht als gesendet; Quote bei 0 gesendet ohne Division durch 0; Antwortzeit Median gerade/ungerade Zahl; Referral aus Feld schlägt Notiz, Notiz-Erkennung, sonst unbekannt; Anschreiben/Review aus Ordnern im temporären Datenordner; Band-Abgleich mit `stellen.json`; Gruppe < 5 → Quote `None` und Hinweis; `zeitraum`; CLI `--json` mit temporärem Datenordner und leerem Tracker; `track.py feld referral vielleicht` wird abgelehnt; `generate_overview.py` enthält „Kennzahlen“ und bleibt ohne Tracker lauffähig.

## Dem Bauenden überlassen
Textlayout, genaue Balkenoptik im bestehenden Stil der Seite, Reihenfolge der Gruppen.
