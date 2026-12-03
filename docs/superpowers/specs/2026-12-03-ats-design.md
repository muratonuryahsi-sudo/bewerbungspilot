# Modul 5: ATS-Prüfung der PDFs – Design

Stand 03.12.2026. Vorbild `verify_pdf.py` aus ai-job-search, Hintergrund `docs/dach_bewerbungsprozess.md` Abschnitt 5.

## Ziel und Warum
Portale (Workday, SuccessFactors, Personio …) lesen den Textlayer der PDFs und füllen daraus Formularfelder. Heute prüfen wir nur Seitenzahl und aktive Inhalte, und die Standard-CVs aus dem Unterlagen-Ordner gar nicht. Ziel ist eine Prüfung dessen, was ein Parser wirklich sieht, automatisch beim Bauen und vor jedem Upload.

## Ziele
- `tools/ats.py` prüft beliebige PDFs, Ergebnis als Fehler, Warnungen, Info.
- `cv.py` und `anschreiben.py` prüfen ihr frisch gebautes PDF.
- `stage.py` prüft alle PDFs in `.upload/` nach dem Kopieren.
- Begriffe aus der Anzeige, die im CV-Text fehlen, als Info (nie als Aufforderung, Unbelegtes einzubauen).

## Nicht-Ziele
- Keine Nachbildung eines echten Parsers, keine Spaltenanalyse per Koordinaten.
- Keine Bearbeitung der Standard-CVs, nur Bericht.
- Keine neue Abhängigkeit (nur `pdftotext`, `pdffonts`, `pdfinfo` aus poppler, schon Pflicht).

## Anti-Ziele
- Hinweise, die zum Keyword-Stopfen verleiten.
- Ein gescanntes Zeugnis blockiert den Upload (bei weiteren Dokumenten nur Warnung).

## Ansätze
- A: eigenständiges Werkzeug, nur von Hand.
- **B: Werkzeug plus Einbindung in cv.py, anschreiben.py, stage.py (gewählt).**

## Aufbau

### `tools/ats.py`
`analyse(text, fonts, groesse, seiten, roh, art, kontakt, begriffe) -> (fehler, warnungen, info)` rein auf Daten, dazu `pruefe(pdf, art="auto", kontakt=None, begriffe=None)` holt die Daten mit poppler und ruft `analyse`.

`art`: `cv`, `anschreiben`, `dokument`. `auto` nach Dateiname (`anschreiben|cover|motivation` → anschreiben, `lebenslauf|cv|resume` → cv, sonst dokument).

| Prüfung | cv | anschreiben | dokument |
|---|---|---|---|
| Textlayer unter 200 Zeichen | Fehler | Fehler | Warnung („vermutlich Scan“) |
| E-Mail aus `einstellungen.json` nicht im Text | Fehler | Warnung | – |
| Telefon (letzte 8 Ziffern) nicht im Text | Warnung | Warnung | – |
| Abschnitte Erfahrung, Ausbildung, Kenntnisse (DE oder EN) fehlen | Warnung je Gruppe | – | – |
| Datumsbereich mit Unicode-Strich zwischen Jahren/Monaten (U+2013, U+2014, U+2212) | Warnung mit Beispiel | – | – |
| keine Daten im Format MM/JJJJ oder MM.JJJJ | Warnung | – | – |
| Ligaturen (U+FB00–FB06), Ersatzzeichen U+FFFD, Mojibake (`Ã¤`, `Ã¶`, `Ã¼`, `ÃŸ`) | Warnung | Warnung | Warnung |
| Schrift nicht eingebettet oder Type 3 (`pdffonts`) | Warnung | Warnung | Warnung |
| Größe über 2 MB | Warnung | Warnung | Warnung |
| Seiten cv > 2, anschreiben > 1 | Warnung | Warnung | – |
| `/URI`, `/Annots`, `/OpenAction`, `/JavaScript` | Warnung („für Portale entfernen“) | Warnung | Warnung |
| `begriffe` nicht im Text | Info „nicht im CV, nur ergänzen wenn belegt“ | – | – |

Info immer: Seiten, Zeichen, gefundene Abschnitte.

Gruppen der Abschnitte (klein, Wortanfang):
- Erfahrung: berufserfahrung, praxiserfahrung, erfahrung, experience, work experience, employment
- Ausbildung: ausbildung, bildung, studium, education
- Kenntnisse: kenntnisse, skills, fähigkeiten, qualifikationen

CLI `ats.py <pdf>... [--art X] [--begriffe "a,b"]`: Bericht je Datei, Exit 1 bei mindestens einem Fehler. Kontakt aus `einstellungen.json`, fehlt sie, Kontaktprüfungen auslassen.

### Einbindung
- `cv.py bauen`: nach dem Bau `pruefe(pdf, "cv", kontakt, spec.anzeige_begriffe)`. Fehler → `CvFehler`. Warnungen und Info in `info["ats"]`, CLI druckt sie.
- `anschreiben.py bauen`: nach dem Bau `pruefe(pdf, "anschreiben", kontakt)`. Fehler → in `fehler` mit Präfix „ATS:“, PDF ist gebaut, CLI endet mit Exit 1. Warnungen in `warn`.
- `stage.py`: nach dem Kopieren jede `.pdf` in `.upload/` prüfen, Bericht drucken. Mit `--cv <dir>` die `anzeige_begriffe` aus `bewerbungen/<dir>/cv_spec.json` mitgeben. Fehler → Hinweis und Exit 1, Dateien bleiben liegen.
- Skill `bewerbung`: ATS-Warnungen der Person in einer Zeile nennen, Fehler vor dem Upload beheben.

## Tests (`tests/test_ats.py`)
`analyse` mit künstlichen Eingaben: zu wenig Text → Fehler bei cv, Warnung bei dokument; E-Mail fehlt → Fehler cv, Warnung anschreiben; Telefon mit anderer Formatierung gefunden; fehlende Abschnittsgruppe → Warnung, englische Überschriften zählen; `2023–2025` → Warnung, `2023-2025` nicht; ohne MM/JJJJ → Warnung; Ligatur und Mojibake → Warnung; Font `no` eingebettet → Warnung; 3 MB → Warnung; `/URI` → Warnung; Begriffe → Info nur fehlende; `art` aus Dateiname. Ein Test baut mit tectonic ein kleines PDF und ruft `pruefe` (übersprungen ohne tectonic). `stage.py`-Test: gestagte PDF ohne Textlayer als Lebenslauf → Exit 1 und Bericht.

## Dem Bauenden überlassen
Berichtsformat, Regex-Details, Reihenfolge der Ausgaben.
