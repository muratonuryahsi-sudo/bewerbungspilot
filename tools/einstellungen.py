"""Gemeinsame Einstellungen und Pfade.

CODE  = dieses Repo (Tools, Vorlagen, Regeln).
DATEN = Ordner mit den persönlichen Daten (profil.md, einstellungen.json, cv_daten.json, bewerbungen.json,
        bewerbungen/, recherche/, .upload/). Reihenfolge:
          1. Umgebungsvariable BEWERBUNGSPILOT_DATEN
          2. erste Zeile der Datei .daten im Repo (lokal, steht in .gitignore)
          3. das Repo selbst (Daten liegen dann per .gitignore lokal im Repo)
`python3 tools/einstellungen.py` gibt den Datenordner aus.
"""
import json, os, pathlib, sys

CODE = pathlib.Path(__file__).resolve().parent.parent


def daten_ordner(code=CODE, env=None):
    env = os.environ if env is None else env
    wert = env.get("BEWERBUNGSPILOT_DATEN", "").strip()
    zeiger = pathlib.Path(code) / ".daten"
    if not wert and zeiger.exists():
        wert = next((z.strip() for z in zeiger.read_text(encoding="utf-8").splitlines() if z.strip()), "")
    if not wert:
        return pathlib.Path(code)
    p = pathlib.Path(wert).expanduser()
    if not p.is_absolute():
        p = (pathlib.Path(code) / p).resolve()
    if not p.is_dir():
        sys.exit(f"Datenordner {p} existiert nicht (BEWERBUNGSPILOT_DATEN oder .daten prüfen).")
    return p


DATEN = daten_ordner()
ROOT = DATEN  # alle Datenpfade hängen an ROOT, Vorlagen und Regeln an CODE


def laden():
    p = DATEN / "einstellungen.json"
    if not p.exists():
        sys.exit(f"einstellungen.json fehlt in {DATEN}. Erst die Einrichtung machen (in Claude Code: /einrichtung).")
    e = json.loads(p.read_text(encoding="utf-8"))
    e["unterlagen_ordner"] = pathlib.Path(e["unterlagen_ordner"]).expanduser()
    return e


if __name__ == "__main__":
    print(DATEN)
