# Interview-Vorbereitung Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `tools/interview.py` bündelt den Kontext einer Bewerbung in `kontext.md`, `skills/interview/SKILL.md` erzeugt daraus Vorbereitungspaket und Probegespräch.

**Architecture:** Reines Python (stdlib), liest Datenordner über `einstellungen.DATEN`, schreibt nur in `bewerbungen/<ordner>/interview/`. Skill ist Markdown, keine Logik.

**Tech Stack:** Python 3 stdlib, unittest.

**Spec:** `docs/superpowers/specs/2026-12-03-interview-design.md`

## Global Constraints
- Alles Erzeugte liegt im Datenordner, nie im Repo.
- Keine Änderung an `track.py`, `anschreiben_spec.json`- oder `cv_spec.json`-Format.
- Commits ohne Co-Authored-By-Zeile.
- Skill-Texte generisch (keine persönlichen Daten), Deutsch.

## Review Focus
- Ordner mit `ordner`-Eintrag, aber ohne Unterordner auf der Platte → Kontext mit „fehlt“-Liste statt Absturz.
- `profil.md` mit abweichenden Überschriften (z. B. „## Erfahrung (Auszug)“) → Abschnitt per Präfix gefunden.
- Kein `bewerbungen.json` → Listenmodus meldet „keine Gespräche“, Exit 0.
- `anschreiben_spec.json` mit LaTeX-Zeilenumbruch `\\` in `adresse` → wird nicht in Kontext übernommen (nur betreff/anrede/text).
- Zweiter Lauf überschreibt `kontext.md`, lässt `vorbereitung_*.md` unangetastet.

---

### Task 1: `tools/interview.py` + Tests

**Files:**
- Create: `tools/interview.py`
- Test: `tests/test_interview.py`

**Interfaces:**
- Produces: `kontext(ordner: str, stufe: str = "erstgespraech") -> pathlib.Path` (schreibt Datei, gibt Pfad zurück, `SystemExit` bei unbekanntem Ordner); `gespraeche() -> list[dict]` (Tracker-Einträge mit `status == "Gespräch"`); CLI `interview.py [<ordner>] [--stufe X]`.
- Profilabschnitte per Präfix: `Studium`, `Verfügbarkeit`, `Erfahrung`, `Projekte`, `Skills`, `Interessen`.

- [ ] **Step 1: Tests schreiben** (temporärer Datenordner, Modul per subprocess mit `BEWERBUNGSPILOT_DATEN`):
  - `test_kontext_vollstaendig`: kontext.md enthält Anzeigetext, `text` aus anschreiben_spec, CV-Fokus `entwicklung`, Abschnitt „Verfügbarkeit“, STAR-Titel, und NICHT den Inhalt von `## Stammdaten`.
  - `test_fehlende_dateien`: nur stellenanzeige.md vorhanden → Exit 0, „fehlt: anschreiben_spec.json“ und „fehlt: cv_spec.json“ im Text.
  - `test_ordner_ohne_verzeichnis`: Tracker hat ordner, Verzeichnis fehlt → Exit 0, Datei angelegt, „fehlt: stellenanzeige.md“.
  - `test_unbekannter_ordner`: Exit ≠ 0, stderr enthält „nicht im Tracker“.
  - `test_liste_nur_gespraeche`: zwei Einträge (Gespräch, in Prüfung) → Ausgabe nur der erste.
  - `test_liste_ohne_tracker`: kein bewerbungen.json → Exit 0, „keine Gespräche“.
  - `test_schreibt_in_datenordner`: Pfad liegt unter Datenordner `bewerbungen/<ordner>/interview/kontext.md`.
  - `test_vorbereitung_bleibt`: vorhandene `interview/vorbereitung_x.md` bleibt gleich und wird im Kontext als früheres Paket gelistet.
- [ ] **Step 2:** `python3 -m unittest tests.test_interview` → FAIL (Modul fehlt).
- [ ] **Step 3:** `tools/interview.py` implementieren.
- [ ] **Step 4:** Tests → PASS, ganze Suite `python3 -m unittest discover tests` → PASS.
- [ ] **Step 5:** Commit `Interview: Kontext-Werkzeug tools/interview.py`.

### Task 2: Skill, Hook, Doku

**Files:**
- Create: `skills/interview/SKILL.md`
- Modify: `tools/hooks/pre-commit` (Regex um `star\.md$`), `.gitignore` (`star.md`), `AGENTS.md` (Skills, Dateien, Werkzeuge), `README.md` (eine Zeile)
- Test: `tests/test_hook.py` (+ `test_star_wird_gestoppt`), `tests/test_daten.py` (gitignore enthält `star.md`, falls dort Liste geprüft wird)

- [ ] **Step 1:** Test `test_star_wird_gestoppt`: `self.hook("star.md","x").returncode == 1`. → FAIL.
- [ ] **Step 2:** Hook-Regex und `.gitignore` ergänzen → PASS.
- [ ] **Step 3:** SKILL.md nach Spec-Abschnitt „skills/interview/SKILL.md“ schreiben (Frontmatter `name: interview`, description mit Auslösern „Vorstellungsgespräch“, „Interview“, „Gespräch vorbereiten“, „Probegespräch“).
- [ ] **Step 4:** AGENTS.md/README ergänzen, `skills/bewerbung/SKILL.md` Verweis bei Status „Gespräch“.
- [ ] **Step 5:** ganze Suite → PASS, Commit `Interview: Skill, STAR-Datei geschützt, Doku`.

### Task 3: Echter Lauf
- [ ] `python3 tools/interview.py` (Liste) und `python3 tools/interview.py 2026-11-25_1und1_ios-core-customer-app` → kontext.md prüfen, Größe nennen. Kein Commit (Daten).
