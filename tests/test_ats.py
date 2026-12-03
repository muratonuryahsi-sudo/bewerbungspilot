import sys, pathlib, unittest, tempfile, shutil, subprocess
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ats  # noqa: E402

KONTAKT = {"email": "erika.muster@example.org", "telefon": "+49 170 1234 5678"}
CV = ("Erika Muster\nerika.muster@example.org | 0170 12345678\n\nBerufserfahrung\n"
      "01/2026 - heute Werkstudentin QA, Firma\nTests in Python und Jira\n\nAusbildung\n"
      "10/2023 - 02/2028 Informatik B.Sc.\n\nKenntnisse\nPython, SQL, Git\n") + "Füllwort " * 30
FONTS = ("name type encoding emb sub uni object ID\n------------------------------------ ----------------- "
         "---------------- --- --- --- ---------\nABCDEF+LMRoman10 Type 1C Custom yes yes yes 5 0\n")


def a(text=CV, fonts=FONTS, groesse=50_000, seiten=1, roh=b"", art="cv", kontakt=KONTAKT, begriffe=None):
    return ats.analyse(text, fonts, groesse, seiten, roh, art, kontakt, begriffe)


def hat(liste, s):
    return any(s in x for x in liste)


class Analyse(unittest.TestCase):
    def test_guter_cv(self):
        f, w, i = a()
        self.assertEqual((f, w), ([], []))
        self.assertTrue(hat(i, "Seiten"))

    def test_zu_wenig_text(self):
        f, _, _ = a(text="x")
        self.assertTrue(hat(f, "Textlayer"))
        f, w, _ = a(text="x", art="dokument")
        self.assertEqual(f, [])
        self.assertTrue(hat(w, "Scan"))

    def test_email(self):
        ohne = CV.replace("erika.muster@example.org", "")
        f, _, _ = a(text=ohne)
        self.assertTrue(hat(f, "E-Mail"))
        f, w, _ = a(text=ohne, art="anschreiben")
        self.assertEqual(f, [])
        self.assertTrue(hat(w, "E-Mail"))
        f, _, _ = a(text=CV.replace("erika.muster@example.org", "Erika.Muster@\nexample.org"))
        self.assertEqual(f, [])

    def test_telefon(self):
        _, w, _ = a(text=CV.replace("0170 12345678", "0170 / 1234-5678"))
        self.assertFalse(hat(w, "Telefon"))
        _, w, _ = a(text=CV.replace("0170 12345678", ""))
        self.assertTrue(hat(w, "Telefon"))
        _, w, _ = a(text=CV.replace("0170 12345678", ""), kontakt={"email": KONTAKT["email"]})
        self.assertFalse(hat(w, "Telefon"))

    def test_abschnitte(self):
        _, w, _ = a(text=CV.replace("Kenntnisse", "Sonstiges"))
        self.assertTrue(hat(w, "Kenntnisse"))
        en = CV.replace("Berufserfahrung", "Work Experience").replace("Ausbildung", "Education").replace(
            "Kenntnisse", "Skills")
        _, w, _ = a(text=en)
        self.assertFalse(hat(w, "Abschnitt"))
        andere = CV.replace("Berufserfahrung", "Professional Experience").replace("Ausbildung", "Akademischer Werdegang")
        _, w, _ = a(text=andere)
        self.assertFalse(hat(w, "Abschnitt"))

    def test_datum(self):
        _, w, _ = a(text=CV.replace("01/2026 - heute", "01/2026 – 03/2026"))
        self.assertTrue(hat(w, "U+2013"))
        _, w, _ = a(text=CV.replace("2023–2025", "x") + " 2023-2025")
        self.assertFalse(hat(w, "U+2013"))
        _, w, _ = a(text=CV.replace("01/2026", "Jan 2026").replace("10/2023", "Okt 2023").replace("02/2028", "x"))
        self.assertTrue(hat(w, "MM/JJJJ"))

    def test_zeichen(self):
        _, w, _ = a(text=CV + " Qualiﬁkation")
        self.assertTrue(hat(w, "Ligatur"))
        _, w, _ = a(text=CV + " FÃ¼hrung")
        self.assertTrue(hat(w, "Mojibake"))

    def test_fonts(self):
        _, w, _ = a(fonts=FONTS.replace("yes yes yes", "no no yes"))
        self.assertTrue(hat(w, "eingebettet"))
        _, w, _ = a(fonts=FONTS.replace("Type 1C", "Type 3"))
        self.assertTrue(hat(w, "Type 3"))
        _, w, i = a(fonts=None)
        self.assertFalse(hat(w, "eingebettet"))

    def test_groesse_seiten_aktiv(self):
        _, w, _ = a(groesse=3_000_000)
        self.assertTrue(hat(w, "MB"))
        _, w, _ = a(seiten=3)
        self.assertTrue(hat(w, "Seiten"))
        _, w, _ = a(art="anschreiben", seiten=2)
        self.assertTrue(hat(w, "Seiten"))
        _, w, _ = a(roh=b"<< /URI (https://x) >>")
        self.assertTrue(hat(w, "/URI"))

    def test_begriffe(self):
        _, _, i = a(begriffe=["Python", "Swift", ""])
        self.assertTrue(hat(i, "Swift"))
        self.assertFalse(any("Python" in x for x in i if "nicht im" in x))

    def test_art_aus_name(self):
        self.assertEqual(ats.art_aus_name("Anschreiben_SAP.pdf"), "anschreiben")
        self.assertEqual(ats.art_aus_name("Murat_Lebenslauf.pdf"), "cv")
        self.assertEqual(ats.art_aus_name("Murat_CV.pdf"), "cv")
        self.assertEqual(ats.art_aus_name("Notenspiegel.pdf"), "dokument")


@unittest.skipUnless(shutil.which("tectonic") and shutil.which("pdftotext"), "tectonic/poppler fehlt")
class Echt(unittest.TestCase):
    def test_pdf(self):
        t = pathlib.Path(tempfile.mkdtemp())
        try:
            tex = t / "Lebenslauf.tex"
            body = CV.replace("_", " ").replace("|", "/").replace("\n\n", "\n\n\\noindent ")
            tex.write_text("\\documentclass{article}\\usepackage[T1]{fontenc}\\usepackage[utf8]{inputenc}"
                           "\\begin{document}\n" + body + "\n\\end{document}\n", encoding="utf-8")
            subprocess.run(["tectonic", "-o", str(t), str(tex)], capture_output=True, check=True)
            f, w, i = ats.pruefe(t / "Lebenslauf.pdf", kontakt=KONTAKT)
            self.assertEqual(f, [], (f, w))
            self.assertTrue(hat(i, "Seiten 1"))
        finally:
            shutil.rmtree(t, ignore_errors=True)

    def test_fehlende_datei(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/ats.py"), "/gibt/es/nicht.pdf"],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
