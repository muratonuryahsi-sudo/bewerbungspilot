# Modul 3: Rank mit Stellen-Gedächtnis – Design

Stand 03.12.2026. Vorbild ist `/rank` aus ai-job-search, angepasst an Werkstudent und Pflichtpraktikum in DACH.

## Ziel und Warum
Suchergebnisse bekommen heute eine Passung 1–5 nach Gefühl, Bewerbungen werden von Hand gegen den Tracker geprüft und übersprungene Stellen tauchen in der nächsten Suche wieder auf. Ziel ist eine nachvollziehbare Punktzahl, harte K.-o.-Prüfung vor dem Punkten und ein Gedächtnis aller gesehenen Stellen.

## Ziele
- K.-o.-Kriterien zuerst. Eine Stelle mit K.-o. bekommt keine Punkte, nur den Grund.
- Punktzahl 0–100 aus vier Teilen, Gewichte fest im Werkzeug, Richtungs-Prioritäten pro Person in `einstellungen.json`.
- Gedächtnis `recherche/stellen.json` (Datenordner, schon gitignored): jede Stelle nur einmal, Status, Punkte, Frist.
- Bereits beworbene Stellen (Tracker) und übersprungene werden nie wieder vorgeschlagen.
- Abgelaufene Fristen fallen automatisch raus.

## Nicht-Ziele
- Kein eigenes Scraping. Suche bleibt wie heute (agy oder Websuche), das Werkzeug nimmt die Kandidaten nur auf.
- Keine Firmenrecherche beim Ranken (gehört zur einzelnen Bewerbung).
- Keine Prompt-Injection-Prüfung (Modul 8).
- Keine Kalibrierung aus Ergebnissen (Modul 7 zeigt Zahlen, Gewichte bleiben vorerst fest).

## Anti-Ziele
- Punkte aus dem Titel allein, ohne gelesene Anzeige.
- Eine K.-o.-Stelle oben in der Liste.
- Persönliche Prioritäten fest im Repo-Code.

## Ansätze
- A: nur Regel-Dokument, Agent punktet frei. Billig, aber nicht reproduzierbar.
- B: Punktwerkzeug ohne Gedächtnis.
- **C: B plus Stellen-Gedächtnis (gewählt).** Agent liest jede Anzeige und füllt ein kleines JSON, das Werkzeug rechnet, filtert und merkt sich alles.

## Aufbau

### Regeln `docs/passung_regeln.md`
Definiert K.-o.-Kriterien, die vier Teile, Bereiche und Bänder (siehe unten), damit Agent und agy gleich bewerten.

**K.-o.** (je true = passt, false = K.-o., null = unklar → Warnung ⚠, kein K.-o.)
- `studiengang` Studiengang laut Profil zugelassen und Einschreibung gefordert passt
- `ort` Pendelradius laut Profil oder hybrid/remote
- `umfang` Werkstudent: Stunden passen zur Verfügbarkeit. Pflichtpraktikum: Dauer und Start passen zum Zeitfenster
- `abschluss` nicht nur Master oder Absolventen
- `sprache` geforderte Sprachen und Niveau laut Profil vorhanden

**Teile**
| Teil | Gewicht | Wert |
|---|---|---|
| Fach | 35 % | Anteil erfüllter Muss-Kriterien, `muss_erfuellt / muss_gesamt` × 100 (nur Muss, Wünschenswertes zählt nicht) |
| Richtung | 30 % | Wert des Bereichs aus `einstellungen.json` → `rank.richtung`, fehlt er → 60 |
| Erfahrung | 20 % | 0–100 vom Agenten nach Tabelle (80+ gleiche Art Arbeit, 60–79 verwandt, 40–59 angrenzend, <40 fremd) |
| Chance | 15 % | 60 Grundwert, +40 bei Empfehlung (Referral) |

Bereiche: `ki`, `automatisierung`, `data`, `beratung`, `software`, `qa`, `sonstiges`.
Bänder: ≥75 sehr gut, 60–74 gut, 45–59 prüfen, <45 eher nicht.
Frist ≤ 7 Tage → 🔥. Frist vorbei → abgelaufen.

### Gedächtnis `recherche/stellen.json`
Liste von Objekten: `key`, `firma`, `titel`, `url`, `ort`, `art`, `status` (`neu|bewertet|ko|uebersprungen|beworben|abgelaufen`), `gesehen` (Datum), `deadline` (JJJJ-MM-TT oder fehlt), nach Bewertung `bewertung` (das JSON des Agenten), `punkte`, `band`, `bewertet` (Datum).
`key` = normalisiert Firma + Titel (klein, ohne `(w/m/d)`, `m/w/d`, Sonderzeichen, Mehrfach-Leerzeichen).

### Werkzeug `tools/rank.py`
- `rank.py neu <kandidaten.json>` – Kandidaten `[{firma, titel, url, ort?, art?, deadline?}]` aufnehmen. Bekannte Keys überspringen (Zähler „schon bekannt“). Treffer im Tracker (gleiche Firma normalisiert, Titel enthält einander) → `beworben`. Gibt neue Keys mit URL aus, die bewertet werden müssen.
- `rank.py bewerten <bewertung.json>` – Liste `[{key, ko: {studiengang, ort, umfang, abschluss, sprache}, ko_grund?, muss_gesamt, muss_erfuellt, bereich, erfahrung, referral, deadline?, staerken: [], luecken: []}]`. Prüft Felder (unbekannter Key, Bereich, Zahlen außerhalb 0–100, `muss_erfuellt > muss_gesamt` → Fehler mit Key, nichts geschrieben). Ein `false` in `ko` → Status `ko`, sonst Punkte und `bewertet`.
- `rank.py liste [--top N]` (Standard 10) – erst Abgleich: Tracker-Treffer → `beworben`, Frist vorbei → `abgelaufen` (wird gespeichert). Dann Markdown: Rangliste der `bewertet` (Punkte, Band, 🔥, ⚠ bei unklarem K.-o., Stärken/Lücken je eine Zeile, Link), Abschnitt „K.-o.“ mit Grund, Abschnitt „Noch nicht bewertet“. Schreibt dieselbe Ausgabe nach `recherche/<heute>_ranking.md`.
- `rank.py status <key> <uebersprungen|beworben|neu>` – Status von Hand setzen.
- `--heute` für Tests bei `liste`.

### Skill
Abschnitt „Jobsuche“ in `skills/bewerbung/SKILL.md` wird ersetzt:
1. Suche wie bisher, Ergebnis als `kandidaten.json` in den Scratchpad/`recherche/`.
2. `rank.py neu …`
3. Für jeden neuen Key die Anzeige wirklich lesen (agy `anzeige` oder Web-Fetch), nach `docs/passung_regeln.md` bewerten, alle in eine `bewertung.json`.
4. `rank.py bewerten …`, dann `rank.py liste`, Top 5–10 im Chat kurz zeigen.
5. Person wählt → „Neue Stelle“. Lehnt sie ab → `rank.py status <key> uebersprungen`.
`agy.sh recherche` gibt zusätzlich einen JSON-Block mit den Kandidatenfeldern aus.

### Einstellungen
`einstellungen.json` → `"rank": {"richtung": {"ki": 100, …}}`. Beispiel in `vorlagen/einstellungen.beispiel.json` mit neutralen Werten. Einrichtungs-Skill fragt die Reihenfolge der Bereiche ab. Onurs Werte: ki 100, automatisierung 100, data 85, software 75, beratung 70, qa 40, sonstiges 30 (aus profil.md Suchkriterien).

## Tests (`tests/test_rank.py`)
- `key` normalisiert `(w/m/d)`, Groß/klein, Sonderzeichen gleich.
- `neu`: Doppelte nur einmal, bekannte übersprungen, Tracker-Treffer → beworben.
- `bewerten`: Punkte exakt (Beispiel 4/5 Muss, ki=100, Erfahrung 60, kein Referral → 0,35·80 + 0,30·100 + 0,20·60 + 0,15·60 = 79), Referral +40 auf Chance, fehlender Bereich in Einstellungen → 60, K.-o. false → Status ko ohne Punkte, null → bewertet mit ⚠.
- `bewerten` Fehlerfälle: unbekannter Key, Bereich unbekannt, `muss_erfuellt > muss_gesamt`, `muss_gesamt = 0` (→ Fach 0 und Warnung statt Division durch null). Datei bei Fehler unverändert.
- `liste`: Sortierung nach Punkten, 🔥 bei Frist ≤ 7 Tage, Frist vorbei → abgelaufen gespeichert, übersprungen/beworben nicht in Rangliste, Datei `recherche/<heute>_ranking.md` geschrieben.
- `status`: setzt Wert, unbekannter Status → Fehler.

## Dem Bauenden überlassen
Markdown-Format im Detail, Normalisierung im Detail, Wortlaut von Regeln und Skill im Rahmen oben.
