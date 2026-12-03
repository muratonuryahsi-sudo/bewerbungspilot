# Modul 1: Interview-Vorbereitung – Design

Stand 03.12.2026. Erstes von acht Modulen nach dem Vorbild von ai-job-search, angepasst an DACH (Grundlage `docs/dach_bewerbungsprozess.md`).

## Ziel und Warum
Vor einem echten Gespräch zu einer eingetragenen Bewerbung ein Vorbereitungspaket erzeugen, das zu dem passt, was die Firma gelesen hat (Anschreiben, CV, Anzeige), und danach ein Probegespräch im Chat führen. Erste echte Nutzung ist ein internes Werkstudenten-Gespräch per Teams (30 Minuten).

## Ziele
- Ein Befehl sammelt den Kontext einer Bewerbung in einer Datei, damit der Agent nicht viele Dateien einzeln lesen muss.
- Paket mit DACH-Teilen: Selbstpräsentation „Ich bin – ich kann – ich will“, Werkstudent-Rahmenfragen, Gehalt brutto pro Stunde, Sie/Du, interne Bewerbung, Dankesmail-Entwurf.
- STAR-Beispiele sammeln sich über Bewerbungen hinweg in `star.md` im Datenordner.
- Probegespräch im Chat mit kurzem Feedback pro Antwort.

## Nicht-Ziele
- Kein Cache für Firmenrecherche, kein allgemeines Üben ohne konkrete Bewerbung.
- Dankesmail wird nur entworfen, nie automatisch gesendet.
- Keine Änderung an `track.py` oder an den bestehenden Spec-Formaten.

## Anti-Ziele (wäre ein Fehlschlag)
- Antworten mit Erfahrung, die nicht in `profil.md` steht, oder Aussagen, die dem eingereichten Anschreiben/CV widersprechen.
- Unbelegte Firmenfakten im Paket.
- Persönliche Daten im Repo (alles Erzeugte liegt im Datenordner).

## Ansätze
- **A: Nur Skill.** Agent liest alle Dateien selbst. Schnell gebaut, aber teurer und fehleranfälliger.
- **B: Skill + Werkzeug (gewählt).** `tools/interview.py` bündelt den Kontext deterministisch und testbar, der Skill schreibt Paket und führt das Probegespräch.

## Aufbau

### `tools/interview.py`
- `interview.py` ohne Argument: listet Tracker-Einträge mit Status „Gespräch“ (Firma, Stelle, Ordner, Notiz).
- `interview.py <ordner> [--stufe <name>]` (Standard-Stufe `erstgespraech`): sucht den Tracker-Eintrag mit `ordner == <ordner>` und schreibt `bewerbungen/<ordner>/interview/kontext.md` mit diesen Abschnitten:
  1. Tracker-Eintrag (Firma, Stelle, Art, Status, Datum, Notiz)
  2. Stellenanzeige (`stellenanzeige.md`)
  3. Eingereichtes Anschreiben (Betreff, Anrede und Text aus `anschreiben_spec.json`)
  4. Eingereichter CV (aus `cv_spec.json` Sprache, Fokus und Begriffe, plus Hinweis ob eigener `cv.pdf` oder Standard-CV)
  5. Profil-Auszug (Abschnitte Studium, Verfügbarkeit, Erfahrung, Projekte, Skills, Interessen aus `profil.md`, per Überschrift)
  6. Vorhandene STAR-Beispiele (`star.md` im Datenordner)
  7. Frühere Pakete dieser Bewerbung (Dateinamen `interview/vorbereitung_*.md`)
  8. Liste fehlender Teile („fehlt: anschreiben_spec.json“)
- Ein unbekannter Ordner bricht mit klarer Meldung ab. Fehlende Einzeldateien brechen nicht ab, sie erscheinen in Abschnitt 8.
- Gibt am Ende Pfad und Größe der Datei aus. Nutzt `einstellungen.DATEN`.

### `skills/interview/SKILL.md`
1. `interview.py` ausführen, `kontext.md` lesen, dazu `docs/dach_bewerbungsprozess.md` einmal.
2. Nur fragen, was fehlt: Datum/Uhrzeit, Format, Gesprächspartner, Stufe, Sie oder Du.
3. Firmenrecherche kurz (optional über `agy.sh`), nur Fakten mit geprüfter Quelle, 2–3 Gesprächsanker.
4. Paket `bewerbungen/<ordner>/interview/vorbereitung_<stufe>.md` schreiben:
   Kopf (Termin, Format, Personen, Anrede) · Selbstpräsentation (ca. 2 Minuten, Ich bin/kann/will) · Wahrscheinliche Fragen mit Stichpunkt-Antworten (Rahmen, Motivation, Fachlich, Lücken als Brücke „ehrlich → Nähe → Lernweg“) · STAR-Zuordnung · Konsistenz (was in Anschreiben/CV steht und vertieft werden kann) · Interne Bewerbung (nur wenn Firma „intern“ enthält) · Gehalt (brutto/h aus eigener Lage und Markt laut DACH-Doc) · 4–6 Gegenfragen · Logistik · Dankesmail-Entwurf (24–48 h, 3–5 Sätze).
5. Onur 2–3 Zeilen zeigen, Probegespräch anbieten. Im Probegespräch eine Frage nach der anderen, nach jeder Antwort kurz was gut war, was schärfen, welches STAR besser passt.
6. Abschluss: neue Fakten nur mit Zustimmung in `profil.md`, neue STAR-Beispiele mit Zustimmung in `star.md`, nach dem Gespräch Tracker mit `track.py set` aktualisieren.
- Regeln: nur Fakten aus Profil und eingereichten Unterlagen, keine Doppelpunkte in Sätzen, Sprache des Gesprächs (DE/EN) laut Anzeige.

### `star.md` (Datenordner, gitignored)
Freies Markdown, je Beispiel eine `##`-Überschrift mit Titel, Zeile „Passt zu“ mit Stichworten, dann S/T/A/R. Wird vom Skill ergänzt, nie vom Werkzeug.

### Sonstiges
- `.gitignore` und Commit-Hook um `star.md` ergänzen.
- AGENTS.md: Skill und Werkzeug eintragen. README kurz ergänzen.
- `.claude/skills` und `.agents/skills` zeigen bereits auf `skills/`, der neue Ordner ist damit sichtbar.

## Tests (`tests/test_interview.py`)
Mit temporärem Datenordner (`BEWERBUNGSPILOT_DATEN`):
- Kontext enthält Anzeige, Anschreibentext, CV-Fokus, Profilabschnitte, STAR.
- Fehlende Dateien landen in „fehlt“, kein Abbruch.
- Unbekannter Ordner → Exit-Code ≠ 0 mit Meldung.
- Ohne Argument werden nur Einträge mit Status „Gespräch“ gelistet.
- `kontext.md` liegt im Datenordner, nicht im Repo.
- Hook blockiert `star.md`.

## Dem Bauenden überlassen
Genaue Formatierung von `kontext.md`, Hilfsfunktionen, Wortlaut des Skills im Rahmen oben.
