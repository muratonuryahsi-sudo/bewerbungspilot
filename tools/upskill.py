#!/usr/bin/env python3
"""Wiederkehrende Lücken aus allen gelesenen Anzeigen zählen (Design: docs/superpowers/specs/2026-12-03-upskill-design.md).
  upskill.py [--min 2] [--alle] [--json]
Quellen: <Datenordner>/bewerbungen/*/stellenanzeige.md und recherche/stellen.json (bewertung.begriffe).
Wortschatz: vorlagen/begriffe.json plus <Datenordner>/begriffe.lokal.json. Schreibt nichts.
"""
import re, sys, json, argparse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from einstellungen import CODE, DATEN
from rank import key as rank_key

WUNSCH = re.compile(r"von vorteil|wünschenswert|idealerweise|wäre schön|nice to have|a plus|ein plus|optional"
                    r"|gerne auch|preferred|bonus", re.I)
ANFORDERUNG = re.compile(r"aufgaben|profil|anforderung|qualifikation|bringst|erwarten|mitbringen|kenntnisse"
                         r"|tasks|requirements|qualifications|responsibilities|what you|your profile|skills", re.I)
STAND_ABSCHNITT = re.compile(r"skills|erfahrung|projekte|kenntnisse|studium", re.I)
FAKTOR_GESPRAECH = 1.5
NICHT_VORHANDEN = re.compile(r"^.*nicht vorhanden.*$", re.I | re.M)


def woerterbuch_laden(daten=DATEN):
    w = json.loads((CODE / "vorlagen" / "begriffe.json").read_text(encoding="utf-8"))
    lokal = pathlib.Path(daten) / "begriffe.lokal.json"
    if lokal.exists():
        try:
            extra = json.loads(lokal.read_text(encoding="utf-8"))
        except ValueError as e:
            sys.exit(f"{lokal.name} ist kein gültiges JSON ({e}).")
        for b, v in extra.items():
            w[b] = {"kategorie": v.get("kategorie", "sonstiges"), "synonyme": v.get("synonyme", [])}
    return w


def muster(woerter):
    out = {}
    for b, v in woerter.items():
        formen = sorted({b, *v.get("synonyme", [])}, key=len, reverse=True)
        alt = "|".join(re.escape(f) for f in formen)
        out[b] = (re.compile(rf"(?<![\w.#+])(?:{alt})(?![\w#+])", re.I), v.get("kategorie", "sonstiges"))
    return out


def treffer(text, m):
    t = {}
    for zeile in (text or "").splitlines():
        g = 0.5 if WUNSCH.search(zeile) else 1
        for b, (rx, _) in m.items():
            if rx.search(zeile):
                t[b] = max(t.get(b, 0), g)
    return t


def _abschnitte(md):
    teile, kopf, rumpf = [], None, []
    for z in md.splitlines():
        if re.match(r"^#{2,6}\s", z):
            teile.append((kopf, rumpf))
            kopf, rumpf = z, []
        else:
            rumpf.append(z)
    teile.append((kopf, rumpf))
    return teile


def anforderungen(md):
    teile = _abschnitte(md or "")
    passend = [r for k, r in teile if k and ANFORDERUNG.search(k)]
    if passend:
        return "\n".join(z for r in passend for z in r)
    return "\n".join(z for z in (md or "").splitlines()
                     if not z.startswith("# ") and not z.lower().startswith("quelle:"))


def profil_stand(profil, cv_text, m):
    teile = _abschnitte(profil or "")
    relevant = [k + "\n" + "\n".join(r) for k, r in teile if k and STAND_ABSCHNITT.search(k)]
    text = ("\n".join(relevant) if relevant else profil or "") + "\n" + (cv_text or "")
    nicht = "\n".join(NICHT_VORHANDEN.findall(profil or ""))
    text = NICHT_VORHANDEN.sub("", text)
    stand = {}
    for b, (rx, _) in m.items():
        n, v = rx.search(nicht), rx.search(text)
        stand[b] = "teilweise" if n and v else "fehlt (bekannt)" if n else "vorhanden" if v else "fehlt"
    return stand


def _json(p, standard):
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else standard
    except ValueError:
        sys.exit(f"{p.name} ist kein gültiges JSON.")


def anzeigen_laden(daten=DATEN):
    daten = pathlib.Path(daten)
    tracker = {e.get("ordner"): e for e in _json(daten / "bewerbungen.json", []) if e.get("ordner")}
    out = []
    for p in sorted((daten / "bewerbungen").glob("*/stellenanzeige.md")):
        md = p.read_text(encoding="utf-8")
        e = tracker.get(p.parent.name)
        if e:
            firma, titel, status = e.get("firma", ""), e.get("stelle", ""), e.get("status")
        else:
            kopf = next((z[2:] for z in md.splitlines() if z.startswith("# ")), p.parent.name)
            firma, _, titel = kopf.partition(" – ")
            status = None
        out.append(dict(key=rank_key(firma, titel), firma=firma.strip(), quelle="ordner", text=anforderungen(md),
                        status=status, bereich=None, band=None))
    for s in _json(daten / "recherche" / "stellen.json", []):
        b = s.get("bewertung") or {}
        if b.get("begriffe"):
            out.append(dict(key=s.get("key") or rank_key(s.get("firma", ""), s.get("titel", "")),
                            firma=s.get("firma", ""), quelle="gedaechtnis", text=None, begriffe=b["begriffe"],
                            status=s.get("status"), bereich=b.get("bereich"), band=s.get("band")))
    return out


def auswerten(anzeigen, m, stand, richtung):
    gesehen, summe = set(), {}
    for a in anzeigen:
        if a["key"] in gesehen or a.get("status") == "ko" or a.get("band") == "eher nicht":
            continue
        gesehen.add(a["key"])
        if a.get("text") is not None:
            t = treffer(a["text"], m)
        else:
            t = treffer("\n".join(a.get("begriffe") or []), m)
        faktor = (FAKTOR_GESPRAECH if a.get("status") in ("Gespräch", "Zusage") else 1)
        if a.get("bereich"):
            faktor *= richtung.get(a["bereich"], 60) / 100
        for b, g in t.items():
            e = summe.setdefault(b, dict(begriff=b, kategorie=m[b][1], anzahl=0, gewicht=0.0,
                                         stand=stand.get(b, "fehlt"), firmen=[]))
            e["anzahl"] += 1
            e["gewicht"] = round(e["gewicht"] + g * faktor, 2)
            if a.get("firma") and a["firma"] not in e["firmen"]:
                e["firmen"].append(a["firma"])
    return sorted(summe.values(), key=lambda e: (-e["gewicht"], -e["anzahl"], e["begriff"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min", type=int, default=2)
    ap.add_argument("--alle", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    m = muster(woerterbuch_laden())
    profil = DATEN / "profil.md"
    cv = DATEN / "cv_daten.json"
    stand = profil_stand(profil.read_text(encoding="utf-8") if profil.exists() else "",
                         cv.read_text(encoding="utf-8") if cv.exists() else "", m)
    e = _json(DATEN / "einstellungen.json", {})
    anzeigen = anzeigen_laden()
    zahl = {"ordner": sum(x["quelle"] == "ordner" for x in anzeigen),
            "gedaechtnis": sum(x["quelle"] == "gedaechtnis" for x in anzeigen)}
    alle = [x for x in auswerten(anzeigen, m, stand, e.get("rank", {}).get("richtung", {})) if x["anzahl"] >= a.min]
    luecken = [x for x in alle if x["stand"] != "vorhanden"]
    staerken = [x for x in alle if x["stand"] == "vorhanden"]
    if a.json:
        print(json.dumps({"anzeigen": zahl, "luecken": luecken, "staerken": staerken}, ensure_ascii=False, indent=1))
        return
    print(f"{zahl['ordner'] + zahl['gedaechtnis']} Anzeigen ({zahl['ordner']} Bewerbungsordner, "
          f"{zahl['gedaechtnis']} aus dem Gedächtnis), Begriffe ab {a.min} Anzeigen")
    for titel, liste in (("Lücken", luecken), ("Stärken", staerken if a.alle else [])):
        if not liste:
            continue
        print(f"\n{titel}")
        print(f"{'Begriff':<22}{'Anz.':>5}{'Gew.':>7}  {'Stand':<16}Firmen")
        for x in liste:
            print(f"{x['begriff']:<22}{x['anzahl']:>5}{x['gewicht']:>7.1f}  {x['stand']:<16}"
                  f"{', '.join(x['firmen'][:3])}")
    if not luecken:
        print("\nKeine Lücken gefunden.")


if __name__ == "__main__":
    main()
