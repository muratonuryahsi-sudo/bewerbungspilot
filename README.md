<div align="center">

# 🧭 Bewerbungspilot

**Du schickst einen Stellenlink. Der Agent macht den Rest bis kurz vor „Senden“.**

KI-Assistent für Werkstudentenjobs, Praktika und Abschlussarbeiten.
Läuft lokal mit [Claude Code](https://claude.com/claude-code), [Codex](https://github.com/openai/codex) oder jedem Agenten, der `AGENTS.md` liest.

![Claude Code](https://img.shields.io/badge/Claude_Code-ready-d97757)
![Codex](https://img.shields.io/badge/Codex-ready-000000)
![Python](https://img.shields.io/badge/Python-3-3776ab)
![Daten](https://img.shields.io/badge/Daten-nur_lokal-2ea44f)

</div>

---

## Worum geht's?

Bewerben kostet Zeit, weil jede Stelle dieselbe Fleißarbeit braucht. Anzeige lesen, prüfen ob sie passt, Anschreiben schreiben, Lebenslauf anpassen, Portal ausfüllen, Überblick behalten.

Der Bewerbungspilot nimmt dir genau diese Schritte ab. **Du entscheidest, der Agent arbeitet.** Er schreibt nur, was in deinem Profil steht, und schickt nie etwas ohne dein „senden“ ab.

## So läuft eine Bewerbung

```mermaid
flowchart TD
    A["🔗 Du schickst einen Stellenlink<br/>oder sagst „Jobs suchen“"] --> B["🔍 Agent prüft die Eckdaten<br/>Studiengang · Ort · Dauer · Start"]
    B --> C{"Passt die Stelle?"}
    C -- nein --> X["⛔ Kurze Begründung, fertig"]
    C -- ja --> D["✍️ Anschreiben<br/>aus deinen echten Fakten,<br/>automatisch geprüft"]
    C -- ja --> E["📄 Lebenslauf<br/>auf die Anzeige zugeschnitten"]
    D --> F["🖱️ Formular wird vorbereitet<br/>Felder + Uploads"]
    E --> F
    F --> G{"👤 Du prüfst<br/>und sagst „senden“"}
    G --> H["📊 Eintrag im Tracker<br/>+ Übersicht im Browser"]
    H --> I["📬 Später: Mail-Abgleich<br/>Absage · Einladung · Zusage"]

    classDef you fill:#fff4e5,stroke:#f0a020,color:#000
    classDef agent fill:#e8f1ff,stroke:#3b82f6,color:#000
    classDef stop fill:#fde8e8,stroke:#e05252,color:#000
    class A,G you
    class B,D,E,F,H,I agent
    class X stop
```

<sub>🟧 du &nbsp;·&nbsp; 🟦 Agent</sub>

## Wie das im Chat aussieht

```text
Du:     /bewerbung https://karriere.beispiel.de/werkstudent-data

Agent:  Werkstudent Data Analytics, Beispiel GmbH, München, 20 h/Woche, ab sofort.
        Passt gut. Python und SQL aus deinem Projekt X, Power BI fehlt (ehrlich erwähnt).
        Anschreiben und CV erstellen?

Du:     ja

Agent:  Anschreiben fertig (214 Wörter, 1 Seite, Prüfung bestanden).
        CV auf Deutsch, Schwerpunkt Datenanalyse, 3 Stichpunkte neu formuliert.

Du:     bewerben

Agent:  Formular ausgefüllt, CV und Anschreiben hochgeladen.
        Bitte Einwilligung anhaken. Zusammenfassung: … Absenden?

Du:     senden

Agent:  Abgeschickt und im Tracker eingetragen ✅
```

## Was du sagst, was passiert

| Du sagst | Ergebnis |
|---|---|
| 🔗 **Stellenlink** schicken | Kurzbewertung in wenigen Zeilen. Auf Wunsch Anschreiben und CV. |
| 🔎 **„Jobs suchen“** | Top 5–10 passende, noch offene Stellen mit geprüften Links |
| 🖱️ **„bewerben“** | Formular wird ausgefüllt, du prüfst und sagst „senden“ |
| 📬 **„Status“** | Mails abgleichen, Tracker aktualisieren |
| 📊 `uebersicht.html` öffnen | Alle Bewerbungen auf einen Blick, mit Anzeige, Anschreiben und CV |

## Was du am Ende hast

Für jede Bewerbung einen eigenen Ordner, alles nachvollziehbar:

```text
bewerbungen/
└── 2026-12-02_beispiel-gmbh_werkstudent-data/
    ├── stellenanzeige.md     ← die Anzeige, gesichert (auch wenn sie offline geht)
    ├── anschreiben.pdf       ← 1 Seite, schwarz-weiß, portaltauglich
    └── cv.pdf                ← dein Lebenslauf, passend zu genau dieser Stelle

uebersicht.html               ← Dashboard aller Bewerbungen mit Status
```

## Darauf kannst du dich verlassen

| | |
|---|---|
| ✅ **Nur echte Fakten** | Alles kommt aus deinem Profil. Fehlt dir eine Anforderung, wird nichts erfunden. Das CV-Tool lehnt neue Zahlen und unbekannte Tools sogar ab. |
| ✋ **Du hast das letzte Wort** | Kein Absenden ohne dein „senden“. Logins, Einwilligungen und CAPTCHAs machst immer du. |
| 🧹 **Kein KI-Sound** | Anschreiben werden automatisch auf Floskeln, KI-typische Wörter und Platzhalter geprüft. Fehler stoppen den Bau. |
| 🔒 **Privat** | Profil, Unterlagen und Tracker bleiben auf deinem Rechner. Auf Wunsch in einem eigenen Ordner außerhalb des Repos, dazu ein Commit-Schutz gegen versehentliches Hochladen. |
| ⚡ **Sparsam** | Erst Eckdaten, dann Arbeit. Passt eine Stelle nicht, erfährst du es sofort. |

## Schnellstart

**1. Installieren**

```bash
brew install tectonic poppler
```

```bash
git clone https://github.com/muratonuryahsi-sudo/bewerbungspilot.git && cd bewerbungspilot
```

Dazu Python 3 und Claude Code **oder** Codex CLI. Linux: tectonic laut [tectonic-typesetting.github.io](https://tectonic-typesetting.github.io), dazu `sudo apt install poppler-utils`.

**2. Agent starten**

```bash
claude
```

**3. Einrichten (ca. 15–20 Minuten, einmalig)**

Claude Code `/einrichtung`, Codex `einrichtung starten`.
Der Agent liest deinen Lebenslauf, baut daraus dein Profil, fragt nach deinen Suchkriterien und macht einen Testlauf.

**4. Loslegen.** Ersten Stellenlink schicken. 🎉

## Optional, aber praktisch

| Extra | Was es bringt | Ohne |
|---|---|---|
| **Browser-Steuerung** (Claude in Chrome, Playwright-MCP) | Agent füllt Formulare selbst aus | Du bekommst fertige Antworten zum Kopieren |
| **Gmail-Connector** | Absagen und Einladungen werden automatisch erkannt | Agent fragt dich kurz |
| **agy** (Google Antigravity) | Websuche und Entwürfe werden ausgelagert | Agent recherchiert selbst |

---

<details>
<summary><b>🛠️ Für Neugierige: Wie es unter der Haube funktioniert</b></summary>

<br/>

| Datei / Ordner | Zweck |
|---|---|
| `AGENTS.md` | Regeln für jeden Agenten (`CLAUDE.md` und `GEMINI.md` verweisen darauf) |
| `skills/einrichtung`, `skills/bewerbung`, `skills/interview`, `skills/nachfassen`, `skills/upskill` | Die Abläufe, verlinkt nach `.claude/skills` und `.agents/skills` |
| `tools/anschreiben.py` + `anschreiben_lint.py` | Anschreiben prüfen und als PDF bauen |
| `tools/cv.py` | Lebenslauf pro Stelle aus `cv_daten.json` |
| `tools/interview.py` | Kontext für die Gesprächsvorbereitung bündeln |
| `tools/track.py` | Tracker ändern (auch Notiz anhängen, Termin, Größe), Übersicht neu erzeugen |
| `tools/anzeige_check.py` | Schützt vor versteckten Anweisungen und Betrug in Stellenanzeigen (läuft automatisch) |
| `tools/ats.py` | Prüft PDFs so, wie ein Bewerberportal sie liest (läuft automatisch vor dem Upload) |
| `tools/review.py` | Zweiter, unabhängiger Leser fürs Anschreiben (Gemini, Claude-Subagent oder Checkliste) |
| `tools/rank.py` | Suchergebnisse prüfen, punkten, merken (nichts doppelt vorschlagen) |
| `tools/nachfassen.py` | Wo nachfragen, was abhaken (DACH-Fristen) |
| `tools/kennzahlen.py` | Trichter, Antwortzeit, Vergleiche und Rank-Kalibrierung (auch in `uebersicht.html`) |
| `tools/upskill.py`, `vorlagen/begriffe.json` | Welche Fähigkeiten in den Anzeigen immer wieder fehlen |
| `tools/stage.py`, `tools/gesendet.py` | Uploads bereitstellen, nach dem Senden archivieren |
| `docs/` | Regeln zum Anschreiben, DACH-Bewerbungsprozess |
| `vorlagen/` | Vorlagen für Profil, Einstellungen, Anschreiben und CV |
| `portale.md` | Erfahrungen mit Portalen (Workday, SuccessFactors, StepStone, Taleo …) |
| `profil.md`, `cv_daten.json`, `einstellungen.json`, `bewerbungen*` | Deine Daten, nur lokal (`.gitignore`) |
| `tools/hooks/pre-commit` | Commit-Schutz gegen persönliche Dateien und Kontaktdaten |

</details>

<details>
<summary><b>🔒 Daten außerhalb des Repos (empfohlen, wenn du selbst mitentwickelst)</b></summary>

<br/>

Code und Daten lassen sich trennen. Das Repo enthält dann nur Tools und Regeln, deine Daten liegen in einem eigenen Ordner und können gar nicht versehentlich committet werden.

```bash
mkdir -p ~/bewerbung-daten && echo ~/bewerbung-daten > .daten
```

```bash
git config core.hooksPath tools/hooks
```

Alle Tools lesen und schreiben dann dort (`python3 tools/einstellungen.py` zeigt den Ordner). Alternativ die Umgebungsvariable `BEWERBUNGSPILOT_DATEN` setzen. Persönliche Agent-Regeln gehören in `CLAUDE.local.md`, persönliche Portal-Notizen in `portale.lokal.md`, beides steht in `.gitignore`.

</details>

<details>
<summary><b>✍️ Qualitätsregeln für Anschreiben und CV</b></summary>

<br/>

**Anschreiben** (Regeln in [`docs/anschreiben_regeln.md`](docs/anschreiben_regeln.md))
- Vier kurze Absätze: Einstieg, höchstens zwei Belege, warum genau diese Firma, Rahmen und Schluss.
- **Stoppt den Bau:** Floskeln, Gedankenstrich, Doppelpunkt im Satz, Platzhalter, mehr als 300 Wörter.
- **Warnt:** KI-typische Wörter, Firmenname fehlt, zu lange Absätze, zu viele Sätze mit „Ich“, Zahlen, die nicht im Profil stehen.
- PDF ohne Links und aktive Inhalte, schwarz-weiß, eine Seite.

**CV pro Stelle**
- Passende Projekte und Skills nach vorn, Sprache der Anzeige (DE/EN).
- Stichpunkte dürfen umformuliert werden, aber nur aus echten Fakten.
- Fordert die Anzeige etwas, das du nicht kannst, taucht es nicht auf.

</details>

<details>
<summary><b>🧪 Tests</b></summary>

<br/>

```bash
python3 -m unittest discover -s tests -v
```

</details>

<details>
<summary><b>🪟 Windows</b></summary>

<br/>

`.claude/skills` und `.agents/skills` sind Symlinks. Entweder `git config core.symlinks true` setzen (mit Entwicklermodus) oder die Ordner aus `skills/` dorthin kopieren.

</details>

## Mitmachen

Erfahrungen mit Bewerbungsportalen gerne per Pull Request in [`portale.md`](portale.md), ohne persönliche Daten. Fehler und Ideen als Issue.
