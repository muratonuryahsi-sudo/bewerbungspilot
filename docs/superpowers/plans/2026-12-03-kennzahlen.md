# Kennzahlen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Trichter, Antwortzeit, Gruppenvergleiche und Rank-Kalibrierung aus dem Tracker, als Werkzeug und in `uebersicht.html`.

**Architecture:** `tools/kennzahlen.py` mit reinen Funktionen plus CLI; `generate_overview.py` importiert sie für einen HTML-Abschnitt; `track.py` bekommt das Feld `referral`.

**Tech Stack:** Python 3 stdlib, unittest.

**Spec:** `docs/superpowers/specs/2026-12-03-kennzahlen-design.md`

## Global Constraints
- Mindestmenge 5 gesendete je Gruppe, darunter Quote `None` und Hinweis „zu wenig Daten“.
- Kein JavaScript, keine neuen Abhängigkeiten. Seite bleibt ohne Werkzeug lauffähig.

## Review Focus
- Leerer Tracker oder fehlende Datei → Nullen, keine Division durch 0.
- Eintrag ohne `update` oder mit kaputtem Datum → zählt im Trichter, nicht in der Antwortzeit.
- Referral-Erkennung in Notiz: „Empfehlung“ in „keine Empfehlung“ ist selten, akzeptiert; Feld schlägt Notiz.
- `stellen.json` fehlt → Band `None` für alle, Kalibrierung zeigt „keine Rank-Daten“.
- HTML-Escape aller Gruppennamen (Firmen-/Monatswerte).

---

### Task 1: `tools/kennzahlen.py` und `track.py feld referral`
**Interfaces:** `eintraege_anreichern(eintraege, daten) -> list[dict]`; `trichter(e) -> dict` (Schlüssel `gesendet, antwort, gespraech, zusage, offen, still, quote_antwort, quote_gespraech, quote_zusage`); `antwortzeit(e) -> dict` (`absage`, `gespraech` je `{n, median, min, max}`); `nach_gruppe(e, feld) -> list[dict]` (`wert, gesendet, quote_antwort, quote_gespraech, hinweis`); `zeitraum(e, heute, tage) -> list`; `auswerten(e, daten, heute, tage=None) -> dict`.
**Files:** Create `tools/kennzahlen.py`, `tests/test_kennzahlen.py`; Modify `tools/track.py`, `tests/test_track.py`. Commit `Kennzahlen: Trichter, Gruppen, Kalibrierung`.

### Task 2: HTML, Skills, Doku
**Files:** `generate_overview.py`, `tests/test_overview.py`, `skills/bewerbung/SKILL.md`, `skills/nachfassen/SKILL.md`, `AGENTS.md`, `README.md`. Probelauf mit echten Daten. Commit `Kennzahlen: Abschnitt in der Übersicht`.
