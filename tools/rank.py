#!/usr/bin/env python3
"""Suchergebnisse prüfen, punkten und merken (Regeln: docs/passung_regeln.md).
  rank.py neu <kandidaten.json>        # [{firma, titel, url?, ort?, art?, deadline?}] ins Gedächtnis aufnehmen
  rank.py bewerten <bewertung.json>    # [{key, ko{...}, muss_gesamt, muss_erfuellt, bereich, erfahrung, referral, begriffe?, ...}]
  rank.py liste [--top N] [--heute JJJJ-MM-TT]   # Rangliste, auch nach recherche/<heute>_ranking.md
  rank.py status <key> <uebersprungen|beworben|neu>
Gedächtnis: <Datenordner>/recherche/stellen.json. Richtungswerte: einstellungen.json -> rank.richtung.
"""
import json, sys, re, argparse, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from einstellungen import DATEN

GEWICHT = {"fach": 0.35, "richtung": 0.30, "erfahrung": 0.20, "chance": 0.15}
CHANCE, CHANCE_REFERRAL, RICHTUNG_STANDARD = 60, 100, 60
BEREICHE = ("ki", "automatisierung", "data", "beratung", "software", "qa", "sonstiges")
KO = ("studiengang", "ort", "umfang", "abschluss", "sprache")
STATUS_HAND = ("uebersprungen", "beworben", "neu")
FRIST_HEISS = 7
STELLEN = DATEN / "recherche" / "stellen.json"


def key(firma, titel):
    t = re.sub(r"\(?\b[mwd]\s*/\s*[mwd]\s*/\s*[mwd]\b\)?", " ", f"{firma} {titel}".lower())
    return re.sub(r"[^a-z0-9äöüß]+", "-", t).strip("-")


def _norm(s):
    return key("", s)


def punkte(b, richtung):
    fach = 100 * b["muss_erfuellt"] / b["muss_gesamt"] if b["muss_gesamt"] else 0
    werte = {"fach": fach, "richtung": richtung.get(b["bereich"], RICHTUNG_STANDARD),
             "erfahrung": b["erfahrung"], "chance": CHANCE_REFERRAL if b.get("referral") else CHANCE}
    return int(round(sum(GEWICHT[k] * v for k, v in werte.items())))


def band(p):
    return "sehr gut" if p >= 75 else "gut" if p >= 60 else "prüfen" if p >= 45 else "eher nicht"


def _datum(w, wo):
    try:
        return datetime.date.fromisoformat(w).isoformat()
    except (TypeError, ValueError):
        sys.exit(f"{wo}: Datum {w!r} nicht im Format JJJJ-MM-TT")


def laden():
    return json.loads(STELLEN.read_text(encoding="utf-8")) if STELLEN.exists() else []


def speichern(stellen):
    STELLEN.parent.mkdir(parents=True, exist_ok=True)
    STELLEN.write_text(json.dumps(stellen, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def richtung():
    p = DATEN / "einstellungen.json"
    e = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    return e.get("rank", {}).get("richtung", {})


def tracker_treffer(s):
    p = DATEN / "bewerbungen.json"
    for e in (json.loads(p.read_text(encoding="utf-8")) if p.exists() else []):
        if _norm(e.get("firma", "")) == _norm(s["firma"]):
            a, b = _norm(e.get("stelle", "")), _norm(s["titel"])
            if a and b and (a in b or b in a):
                return True
    return False


def cmd_neu(pfad, heute):
    stellen = laden()
    bekannt = {s["key"] for s in stellen}
    neu, doppelt = [], 0
    for k in json.loads(pathlib.Path(pfad).read_text(encoding="utf-8")):
        s = {"key": key(k["firma"], k["titel"]), "firma": k["firma"], "titel": k["titel"]}
        for f in ("url", "ort", "art"):
            if k.get(f):
                s[f] = k[f]
        if k.get("deadline"):
            s["deadline"] = _datum(k["deadline"], s["key"])
        if s["key"] in bekannt:
            doppelt += 1
            continue
        s.update(status="beworben" if tracker_treffer(s) else "neu", gesehen=heute)
        bekannt.add(s["key"])
        neu.append(s)
    speichern(stellen + neu)
    offen = [s for s in neu if s["status"] == "neu"]
    print(f"{len(offen)} neu zu bewerten, {len(neu) - len(offen)} schon beworben, {doppelt} schon bekannt")
    for s in offen:
        print(f"- {s['key']}  {s.get('url', '(keine URL)')}")


def pruefen(b, keys):
    k = b.get("key")
    if k not in keys:
        return f"unbekannter key {k!r}"
    if b.get("bereich") not in BEREICHE:
        return f"{k}: bereich {b.get('bereich')!r} nicht in {', '.join(BEREICHE)}"
    if set(b.get("ko", {})) != set(KO):
        return f"{k}: ko braucht genau {', '.join(KO)}"
    if any(v not in (True, False, None) for v in b["ko"].values()):
        return f"{k}: ko-Werte nur true, false oder null"
    g, e = b.get("muss_gesamt"), b.get("muss_erfuellt")
    if not (isinstance(g, int) and isinstance(e, int) and 0 <= e <= g):
        return f"{k}: muss_erfuellt ({e}) muss zwischen 0 und muss_gesamt ({g}) liegen"
    if not (isinstance(b.get("erfahrung"), (int, float)) and 0 <= b["erfahrung"] <= 100):
        return f"{k}: erfahrung muss 0–100 sein"
    return None


def cmd_bewerten(pfad, heute):
    stellen = laden()
    nach_key = {s["key"]: s for s in stellen}
    liste = json.loads(pathlib.Path(pfad).read_text(encoding="utf-8"))
    for b in liste:
        fehler = pruefen(b, nach_key)
        if fehler:
            sys.exit(f"Fehler, nichts gespeichert: {fehler}")
        if b.get("deadline"):
            b["deadline"] = _datum(b["deadline"], b["key"])
    r = richtung()
    for b in liste:
        s = nach_key[b["key"]]
        s.update(bewertung=b, bewertet=heute)
        if b.get("deadline"):
            s["deadline"] = b["deadline"]
        if b["muss_gesamt"] == 0:
            print(f"Warnung {b['key']}: keine Muss-Kriterien, Fach = 0")
        if False in b["ko"].values():
            s["status"] = "ko"
            s.pop("punkte", None), s.pop("band", None)
        else:
            s["status"], s["punkte"] = "bewertet", punkte(b, r)
            s["band"] = band(s["punkte"])
    speichern(stellen)
    print(f"{len(liste)} bewertet")


def cmd_liste(top, heute):
    stellen = laden()
    h = datetime.date.fromisoformat(heute)
    for s in stellen:
        if s["status"] in ("neu", "bewertet", "ko") and tracker_treffer(s):
            s["status"] = "beworben"
        if s["status"] in ("neu", "bewertet", "ko") and s.get("deadline") and \
                datetime.date.fromisoformat(s["deadline"]) < h:
            s["status"] = "abgelaufen"
    speichern(stellen)

    def heiss(s):
        return bool(s.get("deadline")) and (datetime.date.fromisoformat(s["deadline"]) - h).days <= FRIST_HEISS

    rang = sorted((s for s in stellen if s["status"] == "bewertet"),
                  key=lambda s: (-s["punkte"], not heiss(s)))[:top]
    out = [f"# Ranking {heute}", "", "| # | Punkte | Band | Firma | Stelle | Stärken | Lücken | Link |",
           "|---|---|---|---|---|---|---|---|"]
    for i, s in enumerate(rang, 1):
        b = s["bewertung"]
        marke = (" 🔥 " + s["deadline"] if heiss(s) else "") + (" ⚠ unklar: " + ", ".join(
            k for k, v in b["ko"].items() if v is None) if None in b["ko"].values() else "")
        out.append(f"| {i} | {s['punkte']}{marke} | {s['band']} | {s['firma']} | {s['titel']} | "
                   f"{'; '.join(b.get('staerken', []))} | {'; '.join(b.get('luecken', []))} | {s.get('url', '')} |")
    if not rang:
        out.append("| – | – | – | keine bewerteten Stellen | | | | |")
    out += ["", "## K.-o.", ""]
    ko = [s for s in stellen if s["status"] == "ko"]
    out += [f"- {s['firma']} – {s['titel']}: " + (s["bewertung"].get("ko_grund") or ", ".join(
        k for k, v in s["bewertung"]["ko"].items() if v is False)) for s in ko] or ["keine"]
    out += ["", "## Noch nicht bewertet", ""]
    out += [f"- {s['key']}  {s.get('url', '(keine URL)')}" for s in stellen if s["status"] == "neu"] or ["keine"]
    text = "\n".join(out) + "\n"
    (DATEN / "recherche" / f"{heute}_ranking.md").write_text(text, encoding="utf-8")
    print(text)


def cmd_status(k, status):
    if status not in STATUS_HAND:
        sys.exit(f"Status nur {', '.join(STATUS_HAND)}")
    stellen = laden()
    treffer = [s for s in stellen if s["key"] == k]
    if not treffer:
        sys.exit(f"key {k} nicht im Gedächtnis")
    treffer[0]["status"] = status
    speichern(stellen)
    print(f"{k} -> {status}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("befehl", choices=("neu", "bewerten", "liste", "status"))
    ap.add_argument("args", nargs="*")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--heute", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    heute = _datum(a.heute, "--heute")
    if a.befehl == "neu" and len(a.args) == 1:
        cmd_neu(a.args[0], heute)
    elif a.befehl == "bewerten" and len(a.args) == 1:
        cmd_bewerten(a.args[0], heute)
    elif a.befehl == "liste" and not a.args:
        cmd_liste(a.top, heute)
    elif a.befehl == "status" and len(a.args) == 2:
        cmd_status(*a.args)
    else:
        ap.error("falsche Argumente, siehe --help")


if __name__ == "__main__":
    main()
