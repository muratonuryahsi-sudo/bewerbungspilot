#!/usr/bin/env python3
"""PDFs so prüfen, wie ein Bewerberportal (Workday, SuccessFactors …) sie liest.
  ats.py <pdf>... [--art cv|anschreiben|dokument] [--begriffe "a,b"]
Art ohne --art aus dem Dateinamen. Kontakt (E-Mail, Telefon) aus einstellungen.json.
Exit 1, wenn mindestens ein Fehler gefunden wurde. Hintergrund: docs/dach_bewerbungsprozess.md Abschnitt 5.
"""
import re, sys, json, argparse, pathlib, subprocess

MIN_ZEICHEN = 200
MAX_BYTES = 2 * 1024 * 1024
MAX_SEITEN = {"cv": 2, "anschreiben": 1}
ABSCHNITTE = {
    "Erfahrung": ("berufserfahrung", "praxiserfahrung", "erfahrung", "experience", "work experience",
                  "professional experience", "employment"),
    "Ausbildung": ("ausbildung", "bildung", "studium", "akademischer werdegang", "werdegang", "education"),
    "Kenntnisse": ("kenntnisse", "skills", "fähigkeiten", "qualifikationen"),
}
STRICHE = {"–": "U+2013", "—": "U+2014", "−": "U+2212"}
DATUM_BEREICH = re.compile(r"(\d{2}[./]\d{4}|\b\d{4})\s*([–—−])\s*(\d{2}[./]\d{4}|\d{4}\b|heute|today)")
MOJIBAKE = ("Ã¤", "Ã¶", "Ã¼", "ÃŸ", "Ã„", "Ã–", "Ãœ")
AKTIV = (b"/URI", b"/Annots", b"/OpenAction", b"/JavaScript")


def art_aus_name(name):
    n = name.lower()
    if re.search(r"anschreiben|cover|motivation", n):
        return "anschreiben"
    if re.search(r"lebenslauf|\bcv\b|_cv|cv_|resume", n):
        return "cv"
    return "dokument"


def _ziffern(s):
    return re.sub(r"\D", "", s or "")


def analyse(text, fonts, groesse, seiten, roh, art, kontakt=None, begriffe=None):
    f, w, info = [], [], []
    text = text or ""
    zeichen = len(text.strip())
    info.append(f"Seiten {seiten}, {zeichen} Zeichen Text")
    if zeichen < MIN_ZEICHEN:
        if art == "dokument":
            w.append(f"Kaum Text ({zeichen} Zeichen), vermutlich Scan. Portale lesen davon nichts")
        else:
            f.append(f"Kein brauchbarer Textlayer ({zeichen} Zeichen). Portal kann nichts auslesen")
    low = text.lower()
    kompakt = re.sub(r"\s+", "", low)

    if kontakt and art in ("cv", "anschreiben"):
        mail = (kontakt.get("email") or "").lower()
        if mail and mail not in kompakt:
            (f if art == "cv" else w).append(f"E-Mail {mail} nicht im Text gefunden")
        tel = _ziffern(kontakt.get("telefon"))[-8:]
        if tel and tel not in _ziffern(text):
            w.append("Telefonnummer nicht im Text gefunden")

    if art == "cv":
        gefunden = [g for g, woerter in ABSCHNITTE.items()
                    if any(re.search(rf"(?m)^\s*{re.escape(x)}\b", low) for x in woerter)]
        for g in ABSCHNITTE:
            if g not in gefunden:
                w.append(f"Abschnitt {g} nicht gefunden (Standardüberschrift verwenden)")
        info.append("Abschnitte: " + (", ".join(gefunden) or "keine"))
        m = DATUM_BEREICH.search(text)
        if m:
            w.append(f"Datumsbereich mit {STRICHE[m.group(2)]} ('{m.group(0)}'), manche Portale verlieren das "
                     "Datum. Besser ' - '")
        if not re.search(r"\b(0[1-9]|1[0-2])[./](19|20)\d{2}\b", text):
            w.append("Keine Daten im Format MM/JJJJ gefunden")
        fehlend = [b for b in (begriffe or []) if b.strip() and b.lower() not in low]
        if fehlend:
            info.append("Begriffe aus der Anzeige nicht im CV (nur ergänzen, wenn belegt): " + ", ".join(fehlend))

    if re.search("[ﬀ-ﬆ]", text):
        w.append("Ligatur im Text (z. B. 'ﬁ'), Wörter werden bei der Suche nicht gefunden")
    if "�" in text:
        w.append("Ersatzzeichen U+FFFD im Text (Zeichen nicht lesbar)")
    if any(m in text for m in MOJIBAKE):
        w.append("Mojibake bei Umlauten (z. B. 'Ã¼' statt 'ü')")

    if fonts is not None:
        zeilen = [z for z in fonts.splitlines()[2:] if z.strip()]
        if any(re.search(r"\bno\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$", z) for z in zeilen):
            w.append("Schrift nicht eingebettet")
        if any("Type 3" in z for z in zeilen):
            w.append("Type 3-Schrift (Bitmap), Text oft schlecht lesbar")

    if groesse > MAX_BYTES:
        w.append(f"Datei {groesse / 1024 / 1024:.1f} MB, viele Portale erlauben nur 2 MB")
    if art in MAX_SEITEN and seiten > MAX_SEITEN[art]:
        w.append(f"{seiten} Seiten, üblich sind höchstens {MAX_SEITEN[art]}")
    aktiv = [k.decode() for k in AKTIV if k in roh]
    if aktiv:
        w.append(f"Aktive Inhalte {', '.join(aktiv)} (für Portale entfernen, Mail-Version darf Links haben)")
    return f, w, info


def _lauf(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None
    except FileNotFoundError:
        return None


def pruefe(pdf, art="auto", kontakt=None, begriffe=None):
    pdf = pathlib.Path(pdf)
    if art == "auto":
        art = art_aus_name(pdf.name)
    text = _lauf(["pdftotext", "-enc", "UTF-8", str(pdf), "-"]) or ""
    fonts = _lauf(["pdffonts", str(pdf)])
    meta = _lauf(["pdfinfo", str(pdf)]) or ""
    m = re.search(r"^Pages:\s+(\d+)", meta, re.M)
    roh = pdf.read_bytes()
    return analyse(text, fonts, len(roh), int(m.group(1)) if m else 0, roh, art, kontakt, begriffe)


def kontakt_laden():
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        from einstellungen import DATEN
        e = json.loads((DATEN / "einstellungen.json").read_text(encoding="utf-8"))
        return {"email": e.get("email", ""), "telefon": e.get("telefon", "")}
    except (OSError, ValueError, SystemExit):
        return None


def bericht(name, f, w, i):
    out = [f"{name}: {'FEHLER' if f else 'Warnungen' if w else 'ok'}"]
    out += [f"  FEHLER {x}" for x in f] + [f"  Warnung {x}" for x in w] + [f"  {x}" for x in i]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", nargs="+")
    ap.add_argument("--art", default="auto", choices=("auto", "cv", "anschreiben", "dokument"))
    ap.add_argument("--begriffe", default="")
    a = ap.parse_args()
    kontakt, fehler = kontakt_laden(), 0
    for p in a.pdf:
        if not pathlib.Path(p).is_file():
            print(f"{p}: FEHLER Datei fehlt")
            fehler += 1
            continue
        f, w, i = pruefe(p, a.art, kontakt, [b.strip() for b in a.begriffe.split(",")])
        fehler += len(f)
        print(bericht(pathlib.Path(p).name, f, w, i))
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
