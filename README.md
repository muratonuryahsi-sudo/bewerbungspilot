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

## Das große Bild

Eine Bewerbung ist kein einzelner Schritt, sondern ein Kreislauf. Was du bei einer Stelle lernst, macht die nächste besser.

```mermaid
flowchart LR
    S["🔎 Finden<br/><sub>suchen · bewerten</sub>"] --> P["🛡️ Prüfen<br/><sub>Anzeige sicher?</sub>"]
    P --> U["✍️ Unterlagen<br/><sub>Anschreiben · CV</sub>"]
    U --> A["📤 Absenden<br/><sub>Formular · Tracker</sub>"]
    A --> W["⏳ Warten<br/><sub>Mails · Nachfassen</sub>"]
    W --> G["🎤 Gespräch<br/><sub>Vorbereitung · Probe</sub>"]
    W --> L
    G --> L["📈 Lernen<br/><sub>Kennzahlen · Lücken</sub>"]
    L -. "bessere Auswahl" .-> S
    L -. "neue Fähigkeit im Profil" .-> U

    classDef phase fill:#e8f1ff,stroke:#3b82f6,color:#000
    classDef learn fill:#e9f6ec,stroke:#1d8a3a,color:#000
    class S,P,U,A,W,G phase
    class L learn
```

Jede Phase hat ein eigenes Werkzeug und ist unten genauer erklärt. Du kannst überall einsteigen. Ein einzelner Stellenlink startet direkt bei 🛡️ Prüfen.

### Eine Bewerbung im Schnelldurchlauf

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

## Die Phasen im Detail

### 🔎 1. Finden und bewerten

Sagst du „Jobs suchen“, sammelt der Agent offene Stellen (selbst oder über agy) und legt sie in ein **Gedächtnis** (`recherche/stellen.json`). Was dort schon steht, wird nie ein zweites Mal vorgeschlagen. Bewertet wird nur nach gelesener Anzeige, nie nach dem Titel.

```mermaid
flowchart LR
    K["Kandidaten<br/>Firma · Titel · Link"] --> N["rank.py neu<br/><sub>Doppelte raus</sub>"]
    N --> R["Anzeige lesen"]
    R --> KO{"K.-o.?<br/><sub>Studiengang · Ort · Umfang<br/>Abschluss · Sprache</sub>"}
    KO -- "ja" --> Z["❌ aussortiert<br/>mit Grund"]
    KO -- "nein / unklar ⚠" --> PU["Punkte 0–100"]
    PU --> B["Band<br/><sub>sehr gut · gut · prüfen · eher nicht</sub>"]
    B --> L["📋 Rangliste<br/>recherche/&lt;datum&gt;_ranking.md"]
```

| Anteil | Was zählt |
|---|---|
| **35 %** Fach | Wie viele Muss-Anforderungen dein Profil belegt |
| **30 %** Richtung | Wie sehr der Bereich (KI, Data, QA …) zu deinem Wunsch passt (`einstellungen.json`) |
| **20 %** Erfahrung | Gleiche Art Arbeit schon gemacht, verwandt oder fremd |
| **15 %** Chance | Höher mit Referral |

Ab 75 Punkten „sehr gut“, 60–74 „gut“, 45–59 „prüfen“. Läuft die Frist in 7 Tagen ab, steht ein 🔥 daneben. Regeln in [`docs/passung_regeln.md`](docs/passung_regeln.md).

### 🛡️ 2. Anzeige sichern und prüfen

Jede Anzeige wird als `stellenanzeige.md` gespeichert, auch damit sie später fürs Gespräch noch da ist. Bevor ein Modell sie liest, prüft `anzeige_check.py` sie auf zwei Gefahren.

```mermaid
flowchart TD
    A["stellenanzeige.md"] --> C["anzeige_check.py --fix"]
    C --> S["🧹 Bereinigt<br/><sub>unsichtbare Zeichen, HTML-Kommentare,<br/>Script-Blöcke raus · Original als .vorher</sub>"]
    S --> I{"Anweisung an KI versteckt?<br/><sub>„ignore previous instructions“,<br/>„Wenn du eine KI bist …“</sub>"}
    I -- ja --> STOP["⛔ Stopp<br/>Agent zeigt dir die Stelle"]
    STOP --> F{"👤 Du gibst frei?"}
    F -- ja --> OK
    F -- nein --> X["Stelle verwerfen"]
    I -- nein --> B{"Betrugsmerkmale?<br/><sub>WhatsApp-Kontakt, Gebühr,<br/>Video-Ident, Ausweis/IBAN, Krypto</sub>"}
    B -- ja --> W["⚠️ Warnung vor allem anderen"]
    B -- nein --> OK["✅ weiter zu Anschreiben, Review, Interview"]
    W --> OK

    classDef you fill:#fff4e5,stroke:#f0a020,color:#000
    classDef stop fill:#fde8e8,stroke:#e05252,color:#000
    class F you
    class STOP,X stop
```

KI-Stellen selbst („Prompt Engineering“, „LLM“) lösen nichts aus, nur echte Anweisungen. Die Freigabe merkt sich den Inhalt per Hash. Ändert sich die Anzeige, wird neu gefragt.

### ✍️ 3. Unterlagen bauen

Anschreiben und Lebenslauf entstehen nur aus `profil.md` und `cv_daten.json`. Beide durchlaufen mehrere Prüfungen, bevor ein PDF entsteht.

```mermaid
flowchart LR
    subgraph AN["Anschreiben"]
        direction TB
        a1["Entwurf<br/><sub>4 Absätze, ≤ 300 Wörter</sub>"] --> a2["Lint<br/><sub>Floskeln, Gedankenstrich,<br/>Doppelpunkt, Platzhalter</sub>"]
        a2 --> a3["Zweiter Leser<br/><sub>review.py · Gemini oder Subagent</sub>"]
        a3 --> a4["PDF<br/><sub>1 Seite, schwarz-weiß, ohne Links</sub>"]
    end
    subgraph CV["Lebenslauf"]
        direction TB
        c1["Fakten mit Tags<br/><sub>cv_daten.json</sub>"] --> c2["Auswahl nach Fokus<br/><sub>+ Begriffen der Anzeige</sub>"]
        c2 --> c3["Schutz<br/><sub>keine neuen Zahlen,<br/>keine fremden Tools</sub>"]
        c3 --> c4["PDF<br/><sub>1 Seite, DE oder EN</sub>"]
    end
    a4 --> ATS["🤖 ats.py<br/><sub>liest das PDF wie ein Portal</sub>"]
    c4 --> ATS
    ATS --> OUT["📁 bewerbungen/&lt;ordner&gt;/<br/>+ Unterlagen-Ordner"]
```

| Prüfung | Stoppt bei | Warnt bei |
|---|---|---|
| **Lint** (Anschreiben) | Floskeln, Gedankenstrich, Doppelpunkt im Satz, Platzhalter, > 300 Wörter | KI-typische Wörter, Firmenname fehlt, Zahl nicht im Profil |
| **Review** | übernimmt nur eindeutige Verbesserungen, die belegt sind und keinen neuen Lint-Fehler bringen | – |
| **CV-Schutz** | neue Zahl oder unbekannter Begriff in einem umformulierten Stichpunkt | – |
| **ATS** | kein Textlayer, E-Mail oder Telefon nicht lesbar, aktive Inhalte | ungewöhnliche Überschriften, Ligaturen, Datumsformat, Größe |

### 📤 4. Absenden

```mermaid
sequenceDiagram
    autonumber
    actor Du
    participant Ag as Agent
    participant Po as Portal
    Ag->>Ag: stage.py legt Uploads nach .upload/
    Ag->>Po: Formular per Scan-Snippet lesen (maxLength je Feld)
    Ag->>Po: Felder ausfüllen, Lebenslauf und Anschreiben einzeln hochladen
    Po-->>Du: Login, Einwilligung, CAPTCHA
    Du->>Po: erledigst du selbst
    Ag->>Du: Zusammenfassung aller Angaben
    Du->>Ag: „senden“
    Ag->>Po: Absenden
    Ag->>Ag: track.py add + gesendet.py (Anschreiben archivieren)
```

Erfahrungen mit einzelnen Portalen (Workday, SuccessFactors, StepStone …) sammelt [`portale.md`](portale.md) und der Agent liest sie vor jedem Formular.

### ⏳ 5. Warten und nachfassen

Der Tracker (`bewerbungen.json`) kennt sieben Zustände. Mails werden einmal pro Sitzung abgeglichen, mit Gmail-Connector automatisch.

```mermaid
stateDiagram-v2
    direction LR
    state "in Prüfung" as pr
    state "Gespräch" as ge
    state "Zusage" as zu
    state "Absage" as ab
    state "keine Antwort" as ka
    [*] --> pr: abgeschickt
    pr --> ge: Einladung
    pr --> ab: Absage
    pr --> ka: zu lange still
    ge --> zu
    ge --> ab
    ge --> ka
```

`nachfassen.py` schlägt vor, wann eine kurze Nachfrage passt und wann eine Bewerbung als „keine Antwort“ abgehakt wird. Die Fristen richten sich nach der Firmengröße, weil Konzerne in DACH deutlich langsamer antworten.

| Firma | Nachfragen nach | Abhaken nach |
|---|---|---|
| Startup | 14 Tagen | 21 Tagen |
| KMU | 21 Tagen | 42 Tagen |
| Konzern | 28 Tagen | 56 Tagen |
| nach einem Gespräch | 10 Tagen | 28 Tagen |

Nach einer Nachfrage wartet das Werkzeug weitere 14 Tage. Es schreibt nichts selbst, du entscheidest.

### 🎤 6. Gespräch vorbereiten

`interview.py` bündelt, was die Firma von dir gelesen hat (Anzeige, eingereichtes Anschreiben, CV) mit Profil-Auszug und deinen STAR-Beispielen. Daraus entsteht pro Gesprächsrunde ein Paket.

```mermaid
flowchart LR
    K["kontext.md<br/><sub>Anzeige · Anschreiben · CV<br/>Profil · STAR</sub>"] --> P["vorbereitung_&lt;stufe&gt;.md"]
    R["Firmenrecherche<br/><sub>2–3 belegte Fakten</sub>"] --> P
    P --> I1["Selbstpräsentation"]
    P --> I2["wahrscheinliche Fragen<br/><sub>+ ehrliche Brücken für Lücken</sub>"]
    P --> I3["Gehalt · Gegenfragen<br/>Dankesmail-Entwurf"]
    P --> PR["🎭 Probegespräch im Chat<br/><sub>eine Frage nach der anderen, mit Feedback</sub>"]
```

### 📈 7. Aus den eigenen Zahlen lernen

Zwei Werkzeuge schauen auf alle Bewerbungen zusammen.

```mermaid
flowchart LR
    T["bewerbungen.json<br/>+ Ordner + Gedächtnis"] --> KZ["kennzahlen.py"]
    KZ --> K1["Trichter<br/><sub>gesendet → Antwort → Gespräch → Zusage</sub>"]
    KZ --> K2["Vergleiche<br/><sub>Referral · Art · Anschreiben<br/>Review · Größe · Monat · Band</sub>"]
    KZ --> K3["„Was auffällt“<br/><sub>in uebersicht.html</sub>"]
    A["alle Anzeigen<br/>+ Begriffe aus der Suche"] --> UP["upskill.py"]
    UP --> U1["Lücken, die immer wiederkommen"]
    U1 --> U2["upskill.md<br/><sub>Lernplan mit Nachweis</sub>"]
```

- **Kennzahlen** zählen eine Bewerbung erst, wenn sie eine Antwort hat oder älter als 21 Tage ist, sonst drücken frische Bewerbungen die Quote. Gruppen unter 5 bekommen keine Prozentzahl, damit aus 2 Fällen keine falsche Erkenntnis wird.
- **Upskill** vergleicht die Fachbegriffe aller Anzeigen mit deinem Profil (mit Synonymen, z. B. „LLM“ und „Sprachmodell“) und zeigt, welche Lücke sich am meisten lohnt. Der Lernplan endet immer mit einem Nachweis, der ins Profil kann.

## Wo was liegt

```mermaid
flowchart TB
    subgraph Repo["📦 Repo (öffentlich)"]
        direction LR
        T1["tools/"] ~~~ S1["skills/"] ~~~ D1["docs/ · vorlagen/<br/>portale.md"]
    end
    subgraph Daten["🔒 Datenordner (nur lokal)"]
        direction LR
        P["profil.md<br/>cv_daten.json<br/>einstellungen.json"] ~~~ B["bewerbungen.json<br/>bewerbungen/&lt;ordner&gt;/"] ~~~ R["recherche/<br/>star.md · upskill.md"]
    end
    Repo -- "liest und schreibt" --> Daten
    Daten -- "generate_overview.py" --> H["🌐 uebersicht.html"]
```

Der Datenordner kann im Repo liegen (Standard) oder irgendwo anders (`.daten`). Ein Commit-Schutz verhindert in beiden Fällen, dass persönliche Dateien oder Kontaktdaten hochgeladen werden.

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
