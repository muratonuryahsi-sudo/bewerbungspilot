# Modul 6: Upskill aus echten Anzeigen – Design

Stand 03.12.2026. Vorbild ist `/upskill` aus ai-job-search, angepasst an Werkstudent und Pflichtpraktikum in DACH. Hintergrund: `docs/dach_bewerbungsprozess.md` Abschnitt 7.

## Ziel und Warum
Lücken werden heute pro Anzeige ehrlich benannt („noch nicht gearbeitet, arbeite mich gerne ein“), aber niemand sieht, welche Lücke immer wieder auftaucht. Ziel ist eine Zählung über alle gelesenen Anzeigen und daraus ein kleiner Plan mit 3–5 Punkten, der in wenigen Wochen einen echten Nachweis liefert (Projekt auf GitHub oder Hersteller-Zertifikat). Danach darf die Fähigkeit belegt in Profil und CV.

## Ziele
- `tools/upskill.py` zählt Fachbegriffe aus allen Anzeigen und vergleicht sie mit dem Profil.
- Ergebnis als Tabelle: Begriff, Anzahl Anzeigen, Gewicht, Stand im Profil, Beispielfirmen.
- Skill `upskill` macht daraus `upskill.md` im Datenordner: 3–5 Lücken mit Grund, Nachweis, Aufwand, kostenloser Quelle und einem ehrlichen Satz für Anschreiben und Gespräch bis dahin.

## Nicht-Ziele
- Keine Fortschrittsverfolgung im Werkzeug (Ansatz C nicht gewählt). Ist etwas gelernt, trägt die Person es wie bisher mit Beleg in `profil.md` ein.
- Kein Erkennen beliebiger Begriffe per Sprachmodell im Werkzeug. Gezählt wird nur, was im Wortschatz steht.
- Keine Kurs-Empfehlungen ohne Nachweis (Udemy-Zertifikate zählen kaum, Abschnitt 7).

## Anti-Ziele
- Unbelegte Fähigkeiten landen in Profil, CV oder Anschreiben.
- Ein Plan mit zehn Punkten, den niemand umsetzt.
- Lücken in Richtungen, die laut `rank.richtung` kaum zählen, landen oben.

## Ansätze
- A: nur Skill, Agent liest alles selbst. Billig zu bauen, aber jedes Mal anders und teuer bei vielen Anzeigen.
- **B: Werkzeug zählt, Skill plant (gewählt).** Reproduzierbar, testbar, wenig Tokens.
- C: B plus Status je Planpunkt und Übernahme ins Profil. Mehr Aufwand, die Übernahme ins Profil geht heute schon von Hand mit Beleg.

## Aufbau

### Wortschatz `vorlagen/begriffe.json` (Repo, allgemein)
Objekt `{"<Begriff>": {"kategorie": "...", "synonyme": ["..."]}}`. Kategorien: `sprache`, `framework`, `daten`, `cloud`, `devops`, `ki`, `prozess`, `sap`, `office`, `test`, `methode`. Etwa 80–120 Begriffe, die in IT-Werkstudentenanzeigen oft vorkommen (Abschnitt 7 und die vorhandenen Anzeigen als Startpunkt). Treffer ohne Groß/Klein, an Wortgrenzen, Synonyme zählen zum Begriff (z. B. `Power BI` ← `PowerBI`; `Machine Learning` ← `ML`, `maschinelles Lernen`). Persönliche Ergänzungen in `<Datenordner>/begriffe.lokal.json`, gleiche Form, werden dazugemischt.

### Quellen
1. `bewerbungen/*/stellenanzeige.md` im Datenordner. Gezählt wird nur in den Abschnitten unter Überschriften mit `Aufgaben`, `Profil`, `Anforderungen`, `Qualifikation`, `Das bringst du mit`, `Wir erwarten` (und englisch `Tasks`, `Requirements`, `Qualifications`, `Responsibilities`). Hat die Datei keine solche Überschrift, zählt der ganze Text außer Zeilen mit `Quelle:`.
2. `recherche/stellen.json` (Rank-Gedächtnis): Einträge mit optionalem neuen Feld `bewertung.begriffe` (Liste). Der Agent füllt es beim Bewerten aus der gelesenen Anzeige. `passung_regeln.md` und das Bewertungsbeispiel bekommen das Feld. Einträge mit Status `ko` oder Band „eher nicht“ zählen nicht.
Dieselbe Stelle (Rank-Key aus Firma und Titel) zählt nur einmal; Ordner gewinnt vor Gedächtnis.

### Gewicht je Treffer
- Zeile mit `von Vorteil|wünschenswert|idealerweise|wäre schön|nice to have|a plus|ein Plus|optional|gerne auch` → 0,5, sonst 1.
- Pro Anzeige zählt ein Begriff höchstens einmal (größtes Gewicht).
- Anzeige mit Tracker-Status `Gespräch` oder `Zusage` × 1,5 (diese Stellen passten wirklich).
- Faktor Richtung: Bereich der Stelle aus `stellen.json` → `rank.richtung` / 100; ohne Bereich 1. (Ordner-Anzeigen haben meist keinen Bereich, dann 1.)

### Stand im Profil
Aus `profil.md` (Abschnitte Skills, Erfahrung, Projekte) und `cv_daten.json`:
- `vorhanden`: Begriff oder Synonym kommt vor.
- `fehlt (bekannt)`: steht in der Zeile `Nicht vorhanden` des Profils.
- `fehlt`: kommt gar nicht vor.
- `teilweise`: kommt in der Zeile `Nicht vorhanden` und sonst im Profil vor (z. B. lokales Sprachmodell im Projekt, aber „eigene LLM-API-Apps“ nicht vorhanden). Der Skill behandelt das als Vertiefung, nicht als Neuanfang.

### Werkzeug `tools/upskill.py`
- `upskill.py [--min 2] [--alle] [--json]` – Tabelle der Lücken (`fehlt` und `fehlt (bekannt)`), sortiert nach Gewicht, nur Begriffe in mindestens `--min` Anzeigen. `--alle` zeigt auch `vorhanden` (Stärken). `--json` für den Skill.
- Kopf: Zahl der Anzeigen je Quelle, Zeitraum, Zahl unbekannter Abschnittsformate.
- Schreibt nichts außer `--json` auf stdout. Reine Funktionen: `woerterbuch_laden()`, `treffer(text, woerter) -> dict[str, float]`, `anforderungen(md) -> str`, `profil_stand(profil, cv_daten, woerter) -> dict`, `auswerten(anzeigen, stand, richtung) -> list`.

### Skill `skills/upskill/SKILL.md`
1. `python3 tools/upskill.py --json` ausführen, nur diese Ausgabe lesen.
2. Fehlen Anzeigen (unter 5), sagen, dass die Aussage dünn ist, und trotzdem zeigen.
3. 3–5 Lücken wählen: hohes Gewicht, passt zu `rank.richtung`, in Wochen machbar. Begründung je Wahl in einem Satz.
4. Pro Lücke: warum (Zahl, 2–3 Firmen), Nachweis (bevorzugt kleines GitHub-Projekt mit README, das an ein vorhandenes Projekt anknüpft; sonst Hersteller-Zertifikat), Aufwand in Stunden neben 20 h Werkstudent, kostenlose Quelle aus Abschnitt 7 mit vorher geprüftem Link (agy oder Websuche), Satz für Anschreiben und Gespräch bis dahin (ehrlich, ohne Übertreibung).
5. Nach `<Datenordner>/upskill.md` schreiben (mit Datum, alte Fassung nach `upskill_alt/<datum>.md`), der Person 2–3 Zeilen zeigen.
6. Begriffe, die beim Lesen von Anzeigen auffallen und im Wortschatz fehlen, als Vorschlag für `begriffe.lokal.json` nennen, nicht selbst eintragen.
7. Ist ein Punkt erledigt und belegt (Link, Zertifikat), mit Zustimmung in `profil.md` eintragen und aus der Zeile `Nicht vorhanden` nehmen.

### Weiteres
- `upskill.md`, `upskill_alt/`, `begriffe.lokal.json` in `.gitignore` und in den Commit-Schutz.
- Symlinks `.claude/skills/upskill`, `.agents/skills/upskill`. AGENTS.md, README, Skill `bewerbung` (Verweis bei wiederkehrender Lücke) ergänzen.

## Tests (`tests/test_upskill.py`)
`treffer` mit Synonymen, Wortgrenzen (`Java` nicht in `JavaScript`, `R` nicht in jedem Wort, `C#`, `Node.js`), Gewicht 0,5 bei „von Vorteil“, ein Begriff pro Anzeige einmal; `anforderungen` schneidet Angebot und Quelle ab, ohne Überschrift ganzer Text; `profil_stand` mit `Nicht vorhanden` schlägt Treffer; `auswerten` mit Faktor Gespräch und Richtung, Duplikat aus Ordner und Gedächtnis zählt einmal, `ko`-Einträge zählen nicht; CLI mit temporärem Datenordner (`BEWERBUNGSPILOT_DATEN`), ohne `stellen.json` und ohne Anzeigen kein Absturz.

## Dem Bauenden überlassen
Genaue Begriffsliste, Tabellenformat, Regex-Details, Reihenfolge der Ausgabe.
