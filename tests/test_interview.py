import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
ORD = "2026-01-01_firma_stelle"

PROFIL = """# Profil
## Stammdaten
GEHEIM-STAMMDATEN
## Studium
Informatik, 5. Semester
## Verfügbarkeit
20 Stunden pro Woche
## Erfahrung (Auszug)
Werkstudent QA
## Skills
Python
"""


class Interview(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))
        (self.d / "profil.md").write_text(PROFIL, encoding="utf-8")
        self.tracker([dict(firma="Firma", stelle="Werkstudent X", art="Werkstudent", status="Gespräch",
                           datum="2026-01-01", update="2026-01-02", notiz="Teams 15.01.", ordner=ORD),
                      dict(firma="Andere", stelle="Praktikum Y", art="Praktikum", status="in Prüfung",
                           datum="2026-01-01", update="2026-01-01", notiz="")])
        self.o = self.d / "bewerbungen" / ORD

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def tracker(self, eintraege):
        (self.d / "bewerbungen.json").write_text(json.dumps(eintraege, ensure_ascii=False), encoding="utf-8")

    def voll(self):
        self.o.mkdir(parents=True)
        (self.o / "stellenanzeige.md").write_text("ANZEIGE-TEXT Swift", encoding="utf-8")
        (self.o / "anschreiben_spec.json").write_text(json.dumps(
            {"betreff": "Bewerbung X", "anrede": "Hallo Team,", "text": "ANSCHREIBEN-TEXT", "adresse": "A \\\\ B"}),
            encoding="utf-8")
        (self.o / "cv_spec.json").write_text(json.dumps({"lang": "de", "fokus": ["entwicklung"],
                                                         "anzeige_begriffe": ["Swift"]}), encoding="utf-8")
        (self.d / "star.md").write_text("## STAR-TITEL Testautomatisierung\nPasst zu: Test\n", encoding="utf-8")

    def run_(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "tools/interview.py"), *a], env=self.env,
                              capture_output=True, text=True)

    def kontext(self):
        return (self.o / "interview/kontext.md").read_text(encoding="utf-8")

    def test_kontext_vollstaendig(self):
        self.voll()
        r = self.run_(ORD)
        self.assertEqual(r.returncode, 0, r.stderr)
        k = self.kontext()
        for s in ("ANZEIGE-TEXT", "ANSCHREIBEN-TEXT", "Bewerbung X", "entwicklung", "20 Stunden", "Werkstudent QA",
                  "STAR-TITEL", "Teams 15.01."):
            self.assertIn(s, k)
        self.assertNotIn("GEHEIM-STAMMDATEN", k)
        self.assertNotIn("A \\\\ B", k)

    def test_fehlende_dateien(self):
        self.o.mkdir(parents=True)
        (self.o / "stellenanzeige.md").write_text("ANZEIGE", encoding="utf-8")
        r = self.run_(ORD)
        self.assertEqual(r.returncode, 0, r.stderr)
        k = self.kontext()
        self.assertIn("fehlt: anschreiben_spec.json", k)
        self.assertIn("fehlt: cv_spec.json", k)

    def test_ordner_ohne_verzeichnis(self):
        r = self.run_(ORD)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("fehlt: stellenanzeige.md", self.kontext())

    def test_unbekannter_ordner(self):
        r = self.run_("gibt-es-nicht")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("nicht im Tracker", r.stderr)

    def test_liste_nur_gespraeche(self):
        r = self.run_()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Werkstudent X", r.stdout)
        self.assertIn(ORD, r.stdout)
        self.assertNotIn("Praktikum Y", r.stdout)

    def test_liste_ohne_tracker(self):
        (self.d / "bewerbungen.json").unlink()
        r = self.run_()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("keine Gespräche", r.stdout)

    def test_schreibt_in_datenordner(self):
        self.voll()
        self.run_(ORD)
        self.assertTrue((self.d / "bewerbungen" / ORD / "interview/kontext.md").exists())
        self.assertFalse((ROOT / "bewerbungen" / ORD).exists())

    def test_vorbereitung_bleibt(self):
        self.voll()
        v = self.o / "interview/vorbereitung_erstgespraech.md"
        v.parent.mkdir(parents=True)
        v.write_text("ALT", encoding="utf-8")
        self.run_(ORD, "--stufe", "fachgespraech")
        self.assertEqual(v.read_text(encoding="utf-8"), "ALT")
        k = self.kontext()
        self.assertIn("vorbereitung_erstgespraech.md", k)
        self.assertIn("fachgespraech", k)


if __name__ == "__main__":
    unittest.main()
