# Passung bewerten (für `tools/rank.py`)

Gilt für Agent und agy gleich. Bewertet wird nur aus der gelesenen Anzeige und `profil.md`, nie aus dem Titel allein. Ist die Anzeige nicht lesbar, Stelle nicht bewerten, sondern im Gedächtnis auf `neu` lassen und sagen.

## 1. K.-o.-Kriterien (`ko`)
Jeder Wert ist `true` (passt), `false` (K.-o.) oder `null` (Anzeige sagt nichts dazu). `null` führt nicht zum Ausschluss, sondern zu ⚠ in der Liste.

| Feld | `false`, wenn |
|---|---|
| `studiengang` | geforderte Fachrichtung schließt den Studiengang aus dem Profil aus, oder keine Einschreibung möglich |
| `ort` | Ort außerhalb des Pendelradius aus dem Profil und kein Hybrid/Remote |
| `umfang` | Werkstudent: Stunden passen nicht zur Verfügbarkeit. Pflichtpraktikum: Dauer oder Start passt nicht zum Zeitfenster im Profil |
| `abschluss` | nur Master-Studierende, Absolventen oder Berufserfahrene |
| `sprache` | geforderte Sprache fehlt im Profil oder Niveau klar darüber |

Bei `false` kurz `ko_grund` angeben (z. B. „nur Master“, „Hamburg, kein Hybrid“).

## 2. Punkte
| Feld | Bedeutung |
|---|---|
| `muss_gesamt` | Anzahl der Muss-Anforderungen in der Anzeige (Studium/Einschreibung nicht mitzählen, das ist K.-o.) |
| `muss_erfuellt` | davon durch Profilfakten belegt. Nur zählen, was in `profil.md` steht |
| `bereich` | Schwerpunkt der Aufgaben: `ki`, `automatisierung`, `data`, `beratung`, `software`, `qa`, `sonstiges` |
| `erfahrung` | 80–100 gleiche Art Arbeit schon gemacht, 60–79 verwandt, 40–59 angrenzend, unter 40 fremd |
| `referral` | `true`, wenn eine Empfehlung oder ein Referral-Link existiert |
| `deadline` | Bewerbungsfrist JJJJ-MM-TT, nur wenn in der Anzeige genannt |
| `staerken`, `luecken` | je 1–3 kurze Punkte, Lücken ehrlich |
| `begriffe` | optional, Fachbegriffe aus Aufgaben und Anforderungen der Anzeige (Tools, Sprachen, Methoden), für `tools/upskill.py` |

Gewichte im Werkzeug: Fach 35 %, Richtung 30 % (Wert des Bereichs aus `einstellungen.json` → `rank.richtung`, fehlt er 60), Erfahrung 20 %, Chance 15 % (60, mit Referral 100).

Bänder: ab 75 sehr gut, 60–74 gut, 45–59 prüfen, darunter eher nicht. Frist in 7 Tagen oder weniger → 🔥.

## Beispiel
```json
[{"key": "acme-werkstudent-ki-entwicklung",
  "ko": {"studiengang": true, "ort": true, "umfang": true, "abschluss": true, "sprache": null},
  "muss_gesamt": 5, "muss_erfuellt": 4, "bereich": "ki", "erfahrung": 60, "referral": false,
  "deadline": "2027-01-15",
  "staerken": ["Python und FastAPI aus Studienprojekt"], "luecken": ["kein Azure"],
  "begriffe": ["Python", "FastAPI", "Azure", "Scrum"]}]
```
