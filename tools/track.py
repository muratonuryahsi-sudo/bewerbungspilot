#!/usr/bin/env python3
"""Tracker pflegen + Übersicht neu erzeugen.
  track.py set "<firma>" "<stelle-teil>" <status> ["notiz"]   # vorhandenen Eintrag ändern (update=heute)
  track.py add "<firma>" "<stelle>" <art> <status> ["notiz"] ["ordner"]  # neuen Eintrag; ordner = bewerbungen/<ordner> für Detailansicht
  track.py rm "<firma>" "<stelle-teil>"
  track.py note "<firma>" "<stelle-teil>" "<text>"             # Text an Notiz anhängen (update bleibt)
  track.py feld "<firma>" "<stelle-teil>" <groesse|termin|ordner|referral> "<wert>"  # Zusatzfeld setzen, leerer Wert entfernt
"""
import json, sys, subprocess, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from einstellungen import ROOT, CODE
P = ROOT / "bewerbungen.json"
d = json.loads(P.read_text(encoding="utf-8")) if P.exists() else []
today = datetime.date.today().isoformat()


def _datum(w):
    try:
        return bool(datetime.date.fromisoformat(w))
    except ValueError:
        return False


FELDER = {"groesse": lambda w: w in ("startup", "kmu", "konzern"), "termin": _datum, "ordner": lambda w: True,
          "referral": lambda w: w in ("ja", "nein")}
cmd, firma, stelle, *rest = sys.argv[1:]
hit = lambda e: e["firma"] == firma and stelle.lower() in e["stelle"].lower()
if cmd == "add":
    art, status, *n = rest
    e = dict(datum=today, firma=firma, stelle=stelle, art=art, status=status, update=today, notiz=n[0] if n else "")
    if len(n) > 1: e["ordner"] = n[1]
    d.append(e)
elif cmd == "set":
    status, *n = rest
    m = [e for e in d if hit(e)]
    assert len(m) == 1, f"{len(m)} Treffer"
    m[0].update(status=status, update=today, **({"notiz": n[0]} if n else {}))
elif cmd in ("note", "feld"):
    m = [e for e in d if hit(e)]
    assert len(m) == 1, f"{len(m)} Treffer"
    if cmd == "note":
        (text,) = rest
        m[0]["notiz"] = f"{m[0]['notiz']}; {text}" if m[0].get("notiz") else text
    else:
        key, wert = rest
        if key not in FELDER:
            sys.exit(f"Feld {key} nicht erlaubt, nur {', '.join(FELDER)}")
        if wert and not FELDER[key](wert):
            sys.exit(f"Ungültiger Wert für {key}: {wert}")
        if wert:
            m[0][key] = wert
        else:
            m[0].pop(key, None)
elif cmd == "rm":
    m = [e for e in d if hit(e)]
    assert len(m) == 1, f"{len(m)} Treffer"
    d.remove(m[0])
P.write_text("[\n" + ",\n".join(" " + json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in d) + "\n]\n", encoding="utf-8")
subprocess.run([sys.executable, str(CODE / "generate_overview.py"), str(ROOT)], check=True)
