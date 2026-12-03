# Nachfassen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fällige Nachfragen und Abhak-Kandidaten nach DACH-Fristen listen, Notizen ergänzen statt ersetzen.

**Architecture:** `track.py` bekommt `note` und `feld`, neues read-only `tools/nachfassen.py`, Skill `skills/nachfassen/SKILL.md`.

**Tech Stack:** Python 3 stdlib, unittest.

**Spec:** `docs/superpowers/specs/2026-12-03-nachfassen-design.md`

## Global Constraints
- Bestehende `track.py`-Befehle `add|set|rm` unverändert.
- `nachfassen.py` schreibt nie.
- Commits ohne Co-Authored-By.

## Review Focus
- Notiz mit bereits mehreren `nachgefasst`-Markern → jüngster zählt.
- `update` fehlt im Eintrag → übersprungen, kein Absturz.
- `termin` in der Zukunft → nicht fällig.
- `groesse` unbekannt im Eintrag (von Hand gesetzt) → wie konzern behandeln.
- Mehrere Treffer bei `note`/`feld` → Abbruch wie bei `set`.

---

### Task 1: `track.py note|feld`
**Files:** Modify `tools/track.py`; Test `tests/test_track.py` (Datenordner per `BEWERBUNGSPILOT_DATEN`, `generate_overview.py` läuft mit).
- Tests: `test_note_haengt_an_update_bleibt`, `test_note_leere_notiz_ohne_semikolon`, `test_feld_termin_und_entfernen`, `test_feld_unbekannter_schluessel`, `test_feld_groesse_ungueltig`, `test_note_mehrere_treffer`.
- Erlaubte Felder: `groesse ∈ {startup,kmu,konzern}`, `termin` = gültiges ISO-Datum, `ordner` beliebig.
- Commit `Tracker: note und feld`.

### Task 2: `tools/nachfassen.py`
**Interfaces:** `auswerten(eintraege: list[dict], heute: date) -> tuple[list, list, list]` (faellig, abhaken, uebersprungen); CLI `--heute`.
**Files:** Create `tools/nachfassen.py`; Test `tests/test_nachfassen.py`.
- Fristen als Konstanten `NACHFRAGE = {"startup":14,"kmu":21,"konzern":28}`, `ABHAKEN = {"startup":21,"kmu":42,"konzern":56}`, `GESPRAECH_NACHFRAGE = 10`, `GESPRAECH_ABHAKEN = 28`, `NACH_NACHFRAGE = 14`.
- Tests laut Spec-Abschnitt „Tests“ plus Review Focus.
- Commit `Nachfassen: fällige Nachfragen und Abhak-Kandidaten`.

### Task 3: Skill, Links, Doku
**Files:** Create `skills/nachfassen/SKILL.md`, Links `.claude/skills/nachfassen`, `.agents/skills/nachfassen`; Modify `skills/bewerbung/SKILL.md`, `AGENTS.md`, `README.md`.
- Commit `Nachfassen: Skill und Doku`.

### Task 4: Echter Lauf
- `python3 tools/nachfassen.py` auf echtem Tracker, Ergebnis zeigen. Keine Änderung ohne Onur.
