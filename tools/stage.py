#!/usr/bin/env python3
"""Upload-Dateien in .upload/ kopieren (Chrome lädt nur aus freigegebenen Ordnern hoch).
  stage.py [Anschreiben.pdf]            -> Lebenslauf + weitere Dokumente + optional Anschreiben
  stage.py --cv <dir> [Anschreiben.pdf] -> wie oben, aber mit dem für die Stelle gebauten CV aus dem CV-Ordner (tools/cv.py)
  stage.py clean                        -> .upload/ löschen
Danach werden alle PDFs in .upload/ mit tools/ats.py geprüft (Exit 1 bei ATS-Fehlern, Dateien bleiben liegen).
"""
import sys, json, shutil, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ats


def cv_pfad(E, cv_dir):
    """Pfad des stellenspezifischen CV (DE oder EN, je nachdem was cv.py gebaut hat)."""
    ordner = pathlib.Path(E.get("cv_ordner") or pathlib.Path(E["unterlagen_ordner"]) / "CV_pro_Stelle").expanduser() / cv_dir
    for name in (E["lebenslauf"], E.get("cv_en", "CV.pdf")):
        if (ordner / name).exists():
            return ordner / name
    sys.exit(f"Kein CV in {ordner}. Erst tools/cv.py ausführen.")


def kopiere(E, U, extra, cv_dir=None):
    U.mkdir(exist_ok=True)
    standard = E["unterlagen_ordner"] / E.get("lebenslauf_unterordner", "") / E["lebenslauf"]  # optional Unterordner
    quellen = [cv_pfad(E, cv_dir) if cv_dir else standard]
    quellen += [E["unterlagen_ordner"] / f for f in [*E["weitere_dokumente"], *extra]]
    for q in quellen:
        shutil.copy(q, U / q.name)
    return sorted(p.name for p in U.iterdir())


def pruefe_upload(U, kontakt=None, begriffe=None):
    """ATS-Bericht für alle PDFs in U. -> (bericht, anzahl_fehler)"""
    teile, fehler = [], 0
    for p in sorted(U.glob("*.pdf")):
        art = ats.art_aus_name(p.name)
        f, w, i = ats.pruefe(p, art, kontakt, begriffe if art == "cv" else None)
        fehler += len(f)
        teile.append(ats.bericht(p.name, f, w, i))
    return "\n".join(teile), fehler


if __name__ == "__main__":
    from einstellungen import laden, ROOT
    U = ROOT / ".upload"
    args = sys.argv[1:]
    if args == ["clean"]:
        shutil.rmtree(U, ignore_errors=True); sys.exit()
    cv_dir = None
    if "--cv" in args:
        i = args.index("--cv"); cv_dir = args[i + 1]; del args[i:i + 2]
    E = laden()
    print("\n".join(kopiere(E, U, args, cv_dir)))
    spec = ROOT / "bewerbungen" / (cv_dir or "-") / "cv_spec.json"
    begriffe = json.loads(spec.read_text(encoding="utf-8")).get("anzeige_begriffe") if cv_dir and spec.exists() else None
    bericht, fehler = pruefe_upload(U, {"email": E.get("email", ""), "telefon": E.get("telefon", "")}, begriffe)
    print("\nATS-Prüfung\n" + bericht)
    if fehler:
        sys.exit(f"{fehler} ATS-Fehler. Erst beheben, dann hochladen.")
