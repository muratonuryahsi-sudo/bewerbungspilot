# Anzeige-Check Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Jede Anzeige auf Anweisungen an KI, versteckte Inhalte und Betrugsmerkmale prüfen, bevor ein Modell oder die Person damit arbeitet.

**Architecture:** `tools/anzeige_check.py` (reine Funktionen `pruefe`, `bereinigen`, Freigabe per Hash) plus CLI; eingebunden in `agy.sh`, `review.py`, `interview.py`.

**Tech Stack:** Python 3 stdlib, POSIX sh, unittest.

**Spec:** `docs/superpowers/specs/2026-12-03-anzeige-check-design.md`

## Global Constraints
- Stoppen nur bei Anweisungen und Tag-/Bidi-Zeichen, nie bei KI-Themen.
- Freigabe-Datei `<ordner>/.anzeige_freigabe` = SHA-256 der bereinigten Anzeige.
- Keine neuen Abhängigkeiten.

## Review Focus
- Echte KI-Stellenanzeigen (alle `stellenanzeige.md` im Datenordner) ergeben keine Fehler.
- Datei mit Windows-Zeilenenden oder BOM → BOM gilt nicht als Fund über der Schwelle, kein Absturz.
- `--fix` zweimal → `.vorher` bleibt das Original.
- Freigabe nach Bereinigung: Hash über den bereinigten Text, damit `--fix` die Freigabe nicht bricht.
- `agy.sh anschreiben` mit Fund → `agy` wird nie aufgerufen.

---

### Task 1: `tools/anzeige_check.py`
**Interfaces:** `pruefe(text) -> tuple[list[str], list[str]]`; `bereinigen(text) -> tuple[str, dict[str, int]]`; `freigegeben(pfad: Path) -> bool`; `freigeben(pfad: Path) -> None`; `lesen_geprueft(pfad: Path) -> str` (bereinigt, wirft `AnzeigeFehler` mit Bericht bei Fehlern ohne Freigabe).
**Files:** Create `tools/anzeige_check.py`, `tests/test_anzeige_check.py`. Commit `Anzeige-Check: Injection und Betrug erkennen`.

### Task 2: Einbindung, Regeln, Skill
**Files:** `tools/agy.sh`, `tools/review.py`, `tools/interview.py`, Tests in `tests/test_anzeige_check.py`, `tests/test_review.py`, `tests/test_interview.py` nach Bedarf, `AGENTS.md`, `README.md`, `skills/bewerbung/SKILL.md`, `.gitignore` (`*.vorher` nicht nötig, liegt im Datenordner). Probelauf auf echten Anzeigen. Commit `Anzeige-Check: Einbindung in agy, Review, Interview`.
