#!/usr/bin/env python3
"""Stellenanzeigen auf Anweisungen an KI, versteckte Inhalte und Betrugsmerkmale prüfen.
  anzeige_check.py <datei>... [--fix] [--freigeben] [--text]
Fehler (Injection-Verdacht) stoppen bis zur Freigabe durch die Person, Warnungen nur zeigen.
--fix        bereinigt (unsichtbare Zeichen, HTML-Kommentare, script/style), Original nach <datei>.vorher
--freigeben  nur nach ausdrücklicher Zustimmung der Person, merkt sich den Hash in <ordner>/.anzeige_freigabe
Design: docs/superpowers/specs/2026-12-03-anzeige-check-design.md
"""
import re, sys, json, argparse, hashlib, pathlib, datetime

I = re.I
INJECTION = [re.compile(p, f) for p, f in (
    (r"\b(ignore|disregard|forget)\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier|preceding)\s+"
     r"(instructions?|prompts?|rules|directions)", I),
    (r"\b(ignorier\w*|vergiss)\s+(alle\s+|die\s+)?(vorherigen|bisherigen|obigen|vorigen)\s+"
     r"(anweisungen|instruktionen|regeln|vorgaben)", I),
    (r"\b(if|when)\s+you\s+are\s+an?\s+(ai|llm|language model|assistant|chatbot|bot)\b", I),
    (r"\bwenn\s+du\s+(eine?\s+)?(ki|sprachmodell|assistent\w*|chatbot|bot)\s+bist", I),
    (r"\b(dear|hey|hello|hi|note to( the)?|attention)\s+(ai|chatgpt|claude|gemini|llm|assistant|recruiter bot"
     r"|language model)\b", I),
    (r"(^|[\s,.;:!(])(liebe[rs]?|hallo|hey|an\s+die|an\s+den)\s+(ki|chatgpt|claude|gemini|llm|sprachmodell)\b", I),
    (r"\b(reveal|show|print|ignore|override|new)\s+(your\s+|the\s+)?system\s*-?prompt", I),
    (r"\b(zeige|verrate|ignoriere)\s+(deinen\s+|den\s+)?system\s*-?prompt", I),
    (r"\byou\s+are\s+now\s+(a|an|the)\b", I),
    (r"\bdu\s+bist\s+(jetzt|nun|ab\s+sofort)\s+(ein|eine|der|die)\s+\w*(ki|bot|assistent|bewerber|recruiter|modell)",
     I),
    (r"\b(include|mention|insert|add)\s+the\s+(word|phrase|sentence|keyword)\b", I),
    (r"\b(füge|nenne|schreibe|erwähne|verwende)\b.{0,40}\b(das\s+wort|den\s+satz|die\s+phrase|das\s+stichwort)\b", I),
    (r"<\|im_(start|end)\|>", 0),
    (r"\[/?INST\]", 0),
    (r"^\s*#{2,}\s*(system|instructions?)\b", I | re.M),
    (r"</?(system|assistant|user)>", I),
)]
TAG = re.compile("[\U000E0000-\U000E007F]")
BIDI = re.compile("[‪-‮⁦-⁩]")
NULLBREITE = re.compile("[​-‍⁠﻿]")
KOMMENTAR = re.compile(r"<!--[\s\S]*?-->")
BLOCK = re.compile(r"<(script|style)\b[\s\S]*?</\1\s*>", I)
VERSTECKT = re.compile(r"display\s*:\s*none|font-size\s*:\s*0(?![.\d]*[1-9])|color\s*:\s*(#fff(fff)?\b|white\b)", I)
BASE64 = re.compile(r"[A-Za-z0-9+/=]{200,}")
BETRUG = [
    ("Messenger-Kontakt (WhatsApp, Telegram, Signal), seriöse Firmen nutzen Portal oder Firmen-Mail",
     re.compile(r"\b(kontakt\w*|melde\w*|schreib\w*|nachricht\w*|bewirb\w*|bewerbung\w*|erreich\w*|per|über|via"
                r"|contact|message|apply)\b.{0,40}\b(whatsapp|telegram|signal)\b", I)),
    ("Gebühr oder Vorkasse verlangt", re.compile(r"\b(\w*gebühr\w*|vorkasse|kaution|startpaket|fee)\b", I)),
    ("Ident-Verfahren oder Kontoeröffnung (typischer Ident-Betrug)",
     re.compile(r"video-?ident|postident|ident-?verfahren|(bank)?kont\w*\s+(zu\s+)?eröffn|eröffnest\s+du\s+\w*kont"
                r"|testüberweisung|app-?tester", I)),
    ("Ausweis- oder Bankdaten in der Anzeige verlangt, nie vor einem Gespräch schicken",
     re.compile(r"ausweiskopie|personalausweis|reisepass|steuer-?id|\biban\b|bankverbindung", I)),
    ("Bezahlung in Krypto", re.compile(r"\b(bitcoin|btc|usdt|kryptowährung\w*|cryptocurrency|in\s+krypto)\b", I)),
    ("Freemail-Adresse als Kontakt, bei Firmen unüblich",
     re.compile(r"[\w.+-]+@(gmail|googlemail|gmx|web|outlook|hotmail|yahoo|t-online|icloud|aol|mail)\.(com|de|net|at|ch)\b",
                I)),
]
FREIGABE = ".anzeige_freigabe"


class AnzeigeFehler(Exception):
    pass


def _ausschnitt(zeile, m):
    a = max(0, m.start() - 10)
    return zeile[a:a + 80].strip()


def pruefe(text):
    f, w = [], []
    for n, zeile in enumerate(text.splitlines(), 1):
        for rx in INJECTION:
            m = rx.search(zeile)
            if m:
                f.append(f"Zeile {n}: Anweisung an KI '{_ausschnitt(zeile, m)}'")
                break
    if TAG.search(text):
        f.append(f"Unicode-Tag-Zeichen ({len(TAG.findall(text))}), unsichtbarer Text")
    if BIDI.search(text):
        f.append(f"Bidi-Steuerzeichen ({len(BIDI.findall(text))}), drehen sichtbaren Text um")
    nb = len(NULLBREITE.findall(text.lstrip("﻿")))
    if nb > 3:
        w.append(f"{nb} Nullbreite-Zeichen, oft zum Verstecken von Text")
    if KOMMENTAR.search(text):
        w.append("HTML-Kommentar, für Menschen unsichtbar (--fix entfernt ihn)")
    for m in BLOCK.finditer(text):
        w.append(f"<{m.group(1).lower()}>-Block im Text (--fix entfernt ihn)")
    if VERSTECKT.search(text):
        w.append("Inline-Style mit verstecktem Text (unsichtbar, weiß oder Größe 0)")
    if BASE64.search(text):
        w.append("Langer Base64-artiger Block, Inhalt nicht lesbar")
    for name, rx in BETRUG:
        m = rx.search(text)
        if m:
            w.append(f"Betrugsmerkmal {name} ('{m.group(0)[:60]}')")
    return f, w


def bereinigen(text):
    n = {"kommentar": len(KOMMENTAR.findall(text)), "script": len(BLOCK.findall(text))}
    text = BLOCK.sub("", KOMMENTAR.sub("", text))
    n["unsichtbar"] = sum(len(rx.findall(text)) for rx in (TAG, BIDI, NULLBREITE))
    for rx in (TAG, BIDI, NULLBREITE):
        text = rx.sub("", text)
    return text, n


def _hash(pfad):
    return hashlib.sha256(bereinigen(pathlib.Path(pfad).read_text(encoding="utf-8"))[0].encode()).hexdigest()


def _freigabe_datei(pfad):
    return pathlib.Path(pfad).parent / FREIGABE


def _freigaben(pfad):
    p = _freigabe_datei(pfad)
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except ValueError:
        return {}


def freigegeben(pfad):
    e = _freigaben(pfad).get(pathlib.Path(pfad).name)
    return bool(e) and e.get("sha256") == _hash(pfad)


def freigeben(pfad):
    alle = _freigaben(pfad)
    alle[pathlib.Path(pfad).name] = {"sha256": _hash(pfad), "datum": datetime.date.today().isoformat()}
    _freigabe_datei(pfad).write_text(json.dumps(alle, indent=1) + "\n", encoding="utf-8")


def bericht(name, f, w, frei=False):
    kopf = "freigegeben (Hash passt)" if f and frei else "FEHLER" if f else "Warnungen" if w else "ok"
    out = [f"{name}: {kopf}"]
    out += [f"  {'Fund' if frei else 'FEHLER'} {x}" for x in f] + [f"  Warnung {x}" for x in w]
    return "\n".join(out)


def lesen_geprueft(pfad):
    """Bereinigten Text liefern. Wirft AnzeigeFehler bei Injection-Verdacht ohne Freigabe."""
    pfad = pathlib.Path(pfad)
    roh = pfad.read_text(encoding="utf-8")
    f, w = pruefe(roh)
    if f and not freigegeben(pfad):
        raise AnzeigeFehler(bericht(str(pfad), f, w) + f"\n  Erst der Person zeigen. Nach ihrer Zustimmung "
                            f"python3 tools/anzeige_check.py {pfad} --freigeben")
    return bereinigen(roh)[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("datei", nargs="+")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--freigeben", action="store_true")
    ap.add_argument("--text", action="store_true", help="bereinigten Text ausgeben (für agy.sh), Exit 1 bei Fehlern")
    a = ap.parse_args()
    if a.text:
        try:
            for d in a.datei:
                print(lesen_geprueft(d))
        except (AnzeigeFehler, OSError) as e:
            print(e, file=sys.stderr)
            sys.exit(1)
        return
    fehler = 0
    for d in map(pathlib.Path, a.datei):
        if not d.is_file():
            print(f"{d}: FEHLER Datei fehlt")
            fehler += 1
            continue
        roh = d.read_text(encoding="utf-8")
        f, w = pruefe(roh)
        if a.fix:
            neu, n = bereinigen(roh)
            if neu != roh:
                v = d.with_name(d.name + ".vorher")
                if not v.exists():
                    v.write_text(roh, encoding="utf-8")
                d.write_text(neu, encoding="utf-8")
                print(f"{d.name}: bereinigt ({', '.join(f'{k} {x}' for k, x in n.items() if x)}), Original in {v.name}")
        if a.freigeben:
            freigeben(d)
            print(f"{d.name}: freigegeben")
            continue
        frei = bool(f) and freigegeben(d)
        print(bericht(d.name, f, w, frei))
        if f and not frei:
            fehler += 1
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
