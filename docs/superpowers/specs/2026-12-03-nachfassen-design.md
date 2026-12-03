# Modul 2: Nachfassen, Abhaken, Ergebnis – Design

Stand 03.12.2026. Grundlage für Fristen ist `docs/dach_bewerbungsprozess.md` Abschnitt 4.

## Ziel und Warum
Im Tracker sammeln sich offene Bewerbungen, die seit Wochen still sind. Das Modul zeigt, wo eine Nachfrage fällig ist und was als „keine Antwort“ abgehakt werden kann, entwirft die Nachfass-Mail und hält Nachfragen und Ergebnisse fest, ohne alte Notizen zu überschreiben.

## Ziele
- Ein Befehl listet fällige Nachfragen und Abhak-Kandidaten nach DACH-Fristen.
- Nachfragen werden im Tracker vermerkt, damit pro Phase höchstens eine vorgeschlagen wird.
- Notizen lassen sich ergänzen statt ersetzen (Ergebnis, Feedback, Nachfrage).
- Skill entwirft Nachfass-Mail (60–120 Wörter) nur aus eingereichten Unterlagen.

## Nicht-Ziele
- Kein automatisches Senden, kein automatisches Ändern des Status. Immer Liste zeigen, Person entscheidet (alle, Auswahl, überspringen).
- Keine Kalibrierung/Auswertung (kommt mit Modul 3 Rank und 7 Dashboard).
- Keine neue Datei pro Ergebnis, Ergebnis und Feedback stehen in der Tracker-Notiz.

## Anti-Ziele
- Eine Bewerbung wird ohne Bestätigung auf „keine Antwort“ gesetzt.
- Bestehende Notizen gehen verloren.
- Nachfass-Mail behauptet etwas, das nicht im eingereichten Anschreiben/CV steht.

## Ansätze
- **A: Nur Regeln im Skill**, Agent rechnet Tage selbst. Fehleranfällig bei rund 60 Einträgen.
- **B: Werkzeug + Skill (gewählt).** Fristen deterministisch und testbar in Python, Texte und Entscheidungen im Skill.

## Aufbau

### `tools/track.py` (Erweiterung, bestehende Befehle bleiben gleich)
- `track.py note "<firma>" "<stelle-teil>" "<text>"` hängt `"; <text>"` an die Notiz an (bei leerer Notiz ohne Semikolon). `update` bleibt unverändert, weil eine eigene Nachfrage keine Antwort der Firma ist.
- `track.py feld "<firma>" "<stelle-teil>" <schluessel> <wert>` setzt ein Zusatzfeld. Erlaubt nur `groesse` (`startup|kmu|konzern`), `termin` (JJJJ-MM-TT, Datum des Gesprächs) und `ordner`. Anderes bricht mit Meldung ab. Leerer Wert entfernt das Feld.
- Beide erzeugen die Übersicht neu wie `set`.

### `tools/nachfassen.py [--heute JJJJ-MM-TT]`
Nur Einträge mit Status „in Prüfung“ oder „Gespräch“. Stille Tage = heute − `update`. Größe aus `groesse`, sonst `konzern`.

| Fall | Nachfrage fällig ab | Abhaken vorschlagen ab |
|---|---|---|
| in Prüfung | startup 14, kmu 21, konzern 28 Tage still | startup 21, kmu 42, konzern 56 Tage still |
| Gespräch mit `termin` | termin + 10 Tage, wenn `update` ≤ termin | termin + 28 Tage |
| Gespräch ohne `termin` | nicht berechnet, Hinweis „termin fehlt“ | – |
| bereits nachgefasst | nie erneut in derselben Phase | Nachfrage + 14 Tage ohne neues `update` |

- „Nachgefasst“ = Notiz enthält `nachgefasst JJJJ-MM-TT` mit Datum nach `update` (also nach der letzten Rückmeldung der Firma). Liegt das Datum vor `update`, beginnt eine neue Phase.
- Ein Eintrag erscheint in höchstens einer Liste. Abhaken hat Vorrang.
- Ausgabe Markdown: Tabelle „Nachfrage fällig“ (Nr, Firma, Stelle, Status, still seit Tagen, Größe), Tabelle „Abhaken vorschlagen“ (dasselbe plus Grund), danach Zeilen „übersprungen …“ für Einträge mit kaputtem Datum oder fehlendem Termin. Nichts fällig → „Nichts fällig.“
- Exit 0, schreibt nichts.

### `skills/nachfassen/SKILL.md`
1. `nachfassen.py` ausführen, Tabellen zeigen.
2. Nachfrage: Person wählt Einträge. Pro Eintrag Entwurf 60–120 Wörter in der Sprache der Bewerbung, Anrede wie im Anschreiben, ein Satz Interesse an genau dieser Stelle, ein Bezug aus Anschreiben/CV (bei Ordner `interview.py`-Kontext oder `anschreiben_spec.json`), eine höfliche Frage zum Zeitplan. Ohne Ordner nur Firma und Stelle. Antwort im selben Mailverlauf bzw. an die Kontaktadresse der Anzeige, Portal-Bewerbungen ohne Kontakt → Hinweis, dass Nachfassen dort meist nicht geht.
3. Sagt die Person, dass sie gesendet hat → `track.py note ... "nachgefasst JJJJ-MM-TT"`.
4. Abhaken: Liste zeigen, Person antwortet alle/Auswahl/überspringen → `track.py set ... "keine Antwort"` und `note ... "abgehakt nach N Tagen still (JJJJ-MM-TT)"`. Hinweis, dass `set` mit Notiz-Argument sie ersetzt, darum Notiz nur über `note`.
5. Ergebnis (Absage, Zusage, nach Gespräch): Status mit `set`, Feedback wörtlich mit `note "Feedback: …"`. Neue Fakten nur mit Zustimmung ins Profil.
6. Gesprächstermin bekannt → `track.py feld ... termin JJJJ-MM-TT`. Kleine Firma → `feld ... groesse kmu|startup`.
- Regeln: nichts senden, nichts ohne Bestätigung ändern, keine neuen Behauptungen, keine Doppelpunkte in Sätzen, kein „wollte nur mal nachfragen“.

### Sonstiges
- `skills/bewerbung/SKILL.md`: nach dem Mail-Abgleich einmal `nachfassen.py` laufen lassen und nur bei Treffern eine Zeile nennen. Bei Einladung `feld ... termin` setzen.
- Skill-Links in `.claude/skills` und `.agents/skills`, AGENTS.md und README ergänzen.

## Tests
`tests/test_track.py` (neu): `note` hängt an und lässt `update`; `note` auf leere Notiz ohne Semikolon; `feld` setzt `termin`, leerer Wert entfernt; `feld` mit unbekanntem Schlüssel → Exit ≠ 0; `feld groesse riesig` → Exit ≠ 0.
`tests/test_nachfassen.py` (neu, `--heute` fest): Konzern 27/28 Tage Grenze; kmu 21; Abhaken konzern 56; nachgefasst nach update → nicht erneut fällig, nach +14 Tagen Abhaken; nachgefasst vor update → wieder fällig möglich; Gespräch mit Termin +10; Gespräch ohne Termin → übersprungen; Absage/Zusage nie gelistet; kaputtes Datum → übersprungen; leer → „Nichts fällig.“; schreibt nichts (Datei unverändert).

## Dem Bauenden überlassen
Tabellenformat im Detail, Hilfsfunktionen, Wortlaut des Skills im Rahmen oben.
