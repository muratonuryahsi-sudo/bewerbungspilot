#!/usr/bin/env python3
"""Fällige Nachfragen und Abhak-Kandidaten nach DACH-Fristen listen (schreibt nichts).
  nachfassen.py [--heute JJJJ-MM-TT]
Fristen siehe docs/dach_bewerbungsprozess.md Abschnitt 4. Größe aus Feld groesse (startup|kmu|konzern), sonst konzern.
"""
import json, sys, re, argparse, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from einstellungen import DATEN

NACHFRAGE = {"startup": 14, "kmu": 21, "konzern": 28}
ABHAKEN = {"startup": 21, "kmu": 42, "konzern": 56}
GESPRAECH_NACHFRAGE = 10
GESPRAECH_ABHAKEN = 28
NACH_NACHFRAGE = 14
OFFEN = ("in Prüfung", "Gespräch")
MARKER = re.compile(r"nachgefasst (\d{4}-\d{2}-\d{2})")


def _d(w):
    try:
        return datetime.date.fromisoformat(w)
    except (TypeError, ValueError):
        return None


def auswerten(eintraege, heute):
    """-> (faellig, abhaken, uebersprungen); Elemente (eintrag, grund/info)."""
    faellig, abhaken, ueber = [], [], []
    for e in eintraege:
        if e.get("status") not in OFFEN:
            continue
        upd = _d(e.get("update"))
        if upd is None:
            ueber.append((e, f"update-Datum fehlt oder kaputt ({e.get('update')})"))
            continue
        groesse = e.get("groesse") if e.get("groesse") in NACHFRAGE else "konzern"
        still = (heute - upd).days
        marker = [d for d in (_d(m) for m in MARKER.findall(e.get("notiz", ""))) if d]
        nachfrage = max(marker) if marker and max(marker) > upd else None

        if nachfrage:
            seit = (heute - nachfrage).days
            if seit >= NACH_NACHFRAGE:
                abhaken.append((e, f"nachgefasst vor {seit} Tagen, keine Antwort"))
            continue

        if e["status"] == "Gespräch":
            termin = _d(e.get("termin"))
            if termin is None:
                ueber.append((e, "termin fehlt (track.py feld ... termin JJJJ-MM-TT)"))
                continue
            if upd > termin or heute < termin:
                continue
            nach = (heute - termin).days
            if nach >= GESPRAECH_ABHAKEN:
                abhaken.append((e, f"Gespräch vor {nach} Tagen, keine Antwort"))
            elif nach >= GESPRAECH_NACHFRAGE:
                faellig.append((e, f"Gespräch vor {nach} Tagen"))
            continue

        if still >= ABHAKEN[groesse]:
            abhaken.append((e, f"{still} Tage still ({groesse})"))
        elif still >= NACHFRAGE[groesse]:
            faellig.append((e, f"{still} Tage still ({groesse})"))
    return faellig, abhaken, ueber


def tabelle(titel, zeilen):
    out = [f"## {titel}", "", "| Nr | Firma | Stelle | Status | Grund |", "|---|---|---|---|---|"]
    out += [f"| {i} | {e['firma']} | {e['stelle']} | {e['status']} | {g} |" for i, (e, g) in enumerate(zeilen, 1)]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--heute", type=datetime.date.fromisoformat, default=datetime.date.today())
    a = ap.parse_args()
    p = DATEN / "bewerbungen.json"
    eintraege = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    faellig, abhaken, ueber = auswerten(eintraege, a.heute)
    if not faellig and not abhaken:
        print("Nichts fällig.")
    if faellig:
        print(tabelle("Nachfrage fällig", faellig) + "\n")
    if abhaken:
        print(tabelle("Abhaken vorschlagen (keine Antwort)", abhaken) + "\n")
    for e, g in ueber:
        print(f"übersprungen {e.get('firma')} – {e.get('stelle')}: {g}")


if __name__ == "__main__":
    main()
