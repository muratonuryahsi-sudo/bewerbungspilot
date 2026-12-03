#!/usr/bin/env python3
"""Kennzahlen aus dem Tracker (Design: docs/superpowers/specs/2026-12-03-kennzahlen-design.md).
  kennzahlen.py [--tage N] [--json]
Trichter, Antwortzeit, Vergleiche nach Gruppe und Rank-Kalibrierung. Gruppen unter 5 gesendeten ohne Quote.
Schreibt nichts.
"""
import re, sys, json, argparse, datetime, pathlib, statistics
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rank import key as _key

MINDEST = 5
REIF_TAGE = 21  # jüngere Bewerbungen ohne Antwort zählen nicht in die Quoten
ANTWORT = ("Absage", "Gespräch", "Zusage")
OFFEN = ("in Prüfung", "unklar")
REFERRAL = re.compile(r"referral|empfehlung|empfohlen", re.I)
GRUPPEN = {"referral": "Referral", "art": "Art", "groesse": "Größe", "anschreiben": "Anschreiben",
           "review": "Review", "band": "Rank-Band", "monat": "Monat"}
ANSCHREIBEN_DATEIEN = ("anschreiben_spec.json", "spec.json", "anschreiben.tex", "anschreiben.pdf")
BAND_ORDNUNG = ["sehr gut", "gut", "prüfen", "eher nicht"]


def _norm(s):
    return _key("", s or "")


def _tag(w):
    try:
        return datetime.date.fromisoformat(w)
    except (TypeError, ValueError):
        return None


def _quote(a, b):
    return a / b if b else None


def reif(x, heute):
    """Hat Antwort oder ist alt genug, dass eine hätte kommen können."""
    d = _tag(x.get("datum"))
    return hat_antwort(x) or (d is not None and (heute - d).days >= REIF_TAGE)


def gesendet(e):
    return [x for x in e if x.get("status") != "nicht abgeschlossen"]


def hat_antwort(x):
    return x.get("status") in ANTWORT or bool(x.get("termin"))


def hat_gespraech(x):
    return x.get("status") in ("Gespräch", "Zusage") or bool(x.get("termin"))


def eintraege_anreichern(eintraege, daten):
    daten = pathlib.Path(daten)
    p = daten / "recherche" / "stellen.json"
    try:
        stellen = [s for s in json.loads(p.read_text(encoding="utf-8")) if s.get("status") == "beworben"] \
            if p.exists() else []
    except ValueError:
        stellen = []
    out = []
    for x in eintraege:
        y = dict(x)
        if x.get("referral") in ("ja", "nein"):
            y["referral"] = x["referral"]
        else:
            y["referral"] = "ja" if REFERRAL.search(x.get("notiz") or "") else "unbekannt"
        o = daten / "bewerbungen" / x["ordner"] if x.get("ordner") else None
        y["anschreiben"] = ("ja" if any((o / n).exists() for n in ANSCHREIBEN_DATEIEN) else "nein") if o else "unbekannt"
        y["review"] = ("ja" if (o / "review").is_dir() else "nein") if o else "unbekannt"
        y["band"] = None
        for s in stellen:
            if _norm(s.get("firma")) == _norm(x.get("firma")):
                a, b = _norm(s.get("titel")), _norm(x.get("stelle"))
                if a and b and (a in b or b in a):
                    y["band"] = s.get("band")
                    break
        y["monat"] = (x.get("datum") or "")[:7]
        out.append(y)
    return out


def trichter(e, heute=None):
    g = gesendet(e)
    n = len([x for x in g if heute is None or reif(x, heute)])
    antwort = sum(hat_antwort(x) for x in g)
    gespraech = sum(hat_gespraech(x) for x in g)
    zusage = sum(x.get("status") == "Zusage" for x in g)
    return dict(gesendet=len(g), basis=n, antwort=antwort, gespraech=gespraech, zusage=zusage,
                offen=sum(x.get("status") in OFFEN for x in g), still=sum(x.get("status") == "keine Antwort" for x in g),
                quote_antwort=_quote(antwort, n), quote_gespraech=_quote(gespraech, n),
                quote_zusage=_quote(zusage, gespraech))


def _tage(liste):
    if not liste:
        return dict(n=0, median=None, min=None, max=None)
    return dict(n=len(liste), median=statistics.median(liste), min=min(liste), max=max(liste))


def antwortzeit(e):
    out = {"absage": [], "gespraech": []}
    for x in e:
        a, b = _tag(x.get("datum")), _tag(x.get("update"))
        if not a or not b or b < a:
            continue
        if x.get("status") == "Absage" and not x.get("termin"):
            out["absage"].append((b - a).days)
        elif x.get("status") in ("Gespräch", "Zusage"):
            out["gespraech"].append((b - a).days)
    return {k: _tage(v) for k, v in out.items()}


def nach_gruppe(e, feld, heute=None):
    gruppen = {}
    for x in gesendet(e):
        w = x.get(feld)
        if feld == "monat":
            w = (x.get("datum") or "")[:7]
        gruppen.setdefault(w if w not in (None, "") else "unbekannt", []).append(x)
    out = []
    for w, liste in gruppen.items():
        n = len([x for x in liste if heute is None or reif(x, heute)])
        klein = n < MINDEST
        out.append(dict(wert=w, gesendet=len(liste), basis=n, antwort=sum(hat_antwort(x) for x in liste),
                        gespraech=sum(hat_gespraech(x) for x in liste),
                        quote_antwort=None if klein else _quote(sum(hat_antwort(x) for x in liste), n),
                        quote_gespraech=None if klein else _quote(sum(hat_gespraech(x) for x in liste), n),
                        hinweis="zu wenig Daten" if klein else None))
    if feld == "monat":
        return sorted(out, key=lambda g: g["wert"], reverse=True)
    if feld == "band":
        return sorted(out, key=lambda g: BAND_ORDNUNG.index(g["wert"]) if g["wert"] in BAND_ORDNUNG else 99)
    return sorted(out, key=lambda g: -g["gesendet"])


def zeitraum(e, heute, tage):
    if not tage:
        return list(e)
    grenze = heute - datetime.timedelta(days=tage)
    return [x for x in e if (_tag(x.get("datum")) or datetime.date.min) >= grenze]


def auswerten(eintraege, daten, heute, tage=None):
    e = eintraege_anreichern(zeitraum(eintraege, heute, tage), daten)
    return dict(zeitraum_tage=tage, reif_tage=REIF_TAGE, trichter=trichter(e, heute), antwortzeit=antwortzeit(e),
                gruppen={f: nach_gruppe(e, f, heute) for f in GRUPPEN})


def _p(q):
    return "–" if q is None else f"{round(q * 100)} %"


WERT_NAME = {
    "referral": {"ja": "mit Referral", "nein": "ohne Referral"},
    "anschreiben": {"ja": "mit Anschreiben", "nein": "ohne Anschreiben"},
    "review": {"ja": "mit Review", "nein": "ohne Review"},
    "groesse": {"startup": "Startups", "kmu": "KMU", "konzern": "Konzerne"},
}
VERGLEICH = ("art", "referral", "anschreiben", "review", "groesse", "band")


MONATE = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
          "November", "Dezember")


def monat_name(w):
    m = re.fullmatch(r"(\d{4})-(\d{2})", str(w))
    return f"{MONATE[int(m.group(2)) - 1]} {m.group(1)}" if m and 1 <= int(m.group(2)) <= 12 else str(w)


def wert_name(feld, wert):
    if feld == "monat":
        return monat_name(wert)
    if feld == "band":
        return f"Band „{wert}“"
    return WERT_NAME.get(feld, {}).get(wert, str(wert))


def vergleichbar(gruppen):
    """Gruppen mit Quote, ohne 'unbekannt'."""
    return [g for g in gruppen if g["quote_gespraech"] is not None and g["wert"] != "unbekannt"]


def erkenntnisse(a, maximal=3):
    """Kurze Sätze aus Gruppen mit genug Daten. Nur Vergleich, keine Ursache. Liefert (saetze, zu_wenig)."""
    saetze, zu_wenig = [], []
    for f in VERGLEICH:
        alle = [g for g in a["gruppen"][f] if g["wert"] != "unbekannt"]
        v = vergleichbar(alle)
        if alle and len(v) < 2:
            if f != "art" and any(g["quote_gespraech"] is None for g in alle):
                zu_wenig.append(GRUPPEN[f])
            continue
        if len(v) < 2:
            continue
        hoch = max(v, key=lambda g: (g["quote_gespraech"], g["quote_antwort"]))
        tief = min(v, key=lambda g: (g["quote_gespraech"], g["quote_antwort"]))
        if hoch is tief:
            continue
        if hoch["quote_gespraech"] != tief["quote_gespraech"]:
            saetze.append(f"{wert_name(f, hoch['wert'])} führt öfter zum Gespräch ({_p(hoch['quote_gespraech'])}) "
                          f"als {wert_name(f, tief['wert'])} ({_p(tief['quote_gespraech'])}).")
        elif hoch["quote_antwort"] != tief["quote_antwort"]:
            saetze.append(f"{wert_name(f, hoch['wert'])} bekommt öfter eine Antwort ({_p(hoch['quote_antwort'])}) "
                          f"als {wert_name(f, tief['wert'])} ({_p(tief['quote_antwort'])}).")
    monate = [g for g in a["gruppen"]["monat"] if g["quote_antwort"] is not None][:2]
    if len(monate) == 2 and monate[0]["quote_antwort"] != monate[1]["quote_antwort"]:
        neu, alt = monate
        richtung = "mehr" if neu["quote_antwort"] > alt["quote_antwort"] else "weniger"
        saetze.append(f"Im {monat_name(neu['wert'])} kamen {richtung} Antworten ({_p(neu['quote_antwort'])}) als im "
                      f"{monat_name(alt['wert'])} ({_p(alt['quote_antwort'])}).")
    return saetze[:maximal], zu_wenig


def text(a):
    t = a["trichter"]
    z = ["Zeitraum: " + (f"letzte {a['zeitraum_tage']} Tage" if a["zeitraum_tage"] else "alle Einträge"), "",
         f"{t['gesendet']} gesendet, {t['antwort']} mit Antwort ({_p(t['quote_antwort'])}), "
         f"{t['gespraech']} Gespräch ({_p(t['quote_gespraech'])}), {t['zusage']} Zusage "
         f"({_p(t['quote_zusage'])} der Gespräche). Offen {t['offen']}, still {t['still']}.",
         f"Quoten nur aus {t['basis']} Bewerbungen mit Antwort oder älter als {a['reif_tage']} Tage."]
    s, wenig = erkenntnisse(a)
    z += [""] + [f"- {x}" for x in s] + ([f"- Noch zu wenig Daten für {', '.join(wenig)}."] if wenig else [])
    for k, name in (("absage", "Absage"), ("gespraech", "Gespräch")):
        w = a["antwortzeit"][k]
        if w["n"]:
            z.append(f"Antwortzeit bis {name}: Median {w['median']:g} Tage ({w['min']}–{w['max']}, n={w['n']})")
    for f, name in GRUPPEN.items():
        g = a["gruppen"][f]
        if not g or (f == "band" and all(x["wert"] == "unbekannt" for x in g)):
            if f == "band":
                z += ["", "Rank-Band: keine Rank-Daten zu beworbenen Stellen"]
            continue
        z += ["", f"{name:<14}{'gesendet':>9}{'Basis':>7}{'Antwort':>9}{'Gespräch':>10}"]
        for x in g[:12]:
            z.append(f"{str(x['wert'])[:14]:<14}{x['gesendet']:>9}{x['basis']:>7}{_p(x['quote_antwort']):>9}"
                     f"{_p(x['quote_gespraech']):>10}  {x['hinweis'] or ''}".rstrip())
    return "\n".join(z)


def laden(daten):
    p = pathlib.Path(daten) / "bewerbungen.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def main():
    from einstellungen import DATEN
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tage", type=int)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = auswerten(laden(DATEN), DATEN, datetime.date.today(), a.tage)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.json else text(r))


if __name__ == "__main__":
    main()
