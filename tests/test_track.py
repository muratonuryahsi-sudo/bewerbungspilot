import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os
ROOT = pathlib.Path(__file__).resolve().parent.parent


class Track(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))
        self.schreiben([
            dict(datum="2026-01-01", firma="Firma", stelle="Werkstudent A", art="Werkstudent", status="in Prüfung",
                 update="2026-01-05", notiz="Portal"),
            dict(datum="2026-01-01", firma="Leer", stelle="Werkstudent B", art="Werkstudent", status="in Prüfung",
                 update="2026-01-05", notiz=""),
            dict(datum="2026-01-01", firma="Doppelt", stelle="Werkstudent C1", art="Werkstudent", status="in Prüfung",
                 update="2026-01-05", notiz=""),
            dict(datum="2026-01-01", firma="Doppelt", stelle="Werkstudent C2", art="Werkstudent", status="in Prüfung",
                 update="2026-01-05", notiz="")])

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def schreiben(self, e):
        (self.d / "bewerbungen.json").write_text(json.dumps(e, ensure_ascii=False), encoding="utf-8")

    def lesen(self):
        return json.loads((self.d / "bewerbungen.json").read_text(encoding="utf-8"))

    def track(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "tools/track.py"), *a], env=self.env,
                              capture_output=True, text=True)

    def test_note_haengt_an_update_bleibt(self):
        r = self.track("note", "Firma", "Werkstudent A", "nachgefasst 2026-02-01")
        self.assertEqual(r.returncode, 0, r.stderr)
        e = self.lesen()[0]
        self.assertEqual(e["notiz"], "Portal; nachgefasst 2026-02-01")
        self.assertEqual(e["update"], "2026-01-05")
        self.assertTrue((self.d / "uebersicht.html").exists())

    def test_note_leere_notiz_ohne_semikolon(self):
        self.track("note", "Leer", "B", "Feedback: zu wenig Swift")
        self.assertEqual(self.lesen()[1]["notiz"], "Feedback: zu wenig Swift")

    def test_note_mehrere_treffer(self):
        r = self.track("note", "Doppelt", "Werkstudent", "x")
        self.assertNotEqual(r.returncode, 0)

    def test_feld_termin_und_entfernen(self):
        self.assertEqual(self.track("feld", "Firma", "A", "termin", "2026-02-10").returncode, 0)
        self.assertEqual(self.lesen()[0]["termin"], "2026-02-10")
        self.assertEqual(self.track("feld", "Firma", "A", "termin", "").returncode, 0)
        self.assertNotIn("termin", self.lesen()[0])

    def test_feld_termin_ungueltig(self):
        self.assertNotEqual(self.track("feld", "Firma", "A", "termin", "10.02.2026").returncode, 0)

    def test_feld_unbekannter_schluessel(self):
        r = self.track("feld", "Firma", "A", "status", "Zusage")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.lesen()[0]["status"], "in Prüfung")

    def test_feld_referral(self):
        self.assertEqual(self.track("feld", "Firma", "A", "referral", "ja").returncode, 0)
        self.assertEqual(self.lesen()[0]["referral"], "ja")
        self.assertNotEqual(self.track("feld", "Firma", "A", "referral", "vielleicht").returncode, 0)

    def test_feld_groesse(self):
        self.assertEqual(self.track("feld", "Firma", "A", "groesse", "kmu").returncode, 0)
        self.assertEqual(self.lesen()[0]["groesse"], "kmu")
        self.assertNotEqual(self.track("feld", "Firma", "A", "groesse", "riesig").returncode, 0)


if __name__ == "__main__":
    unittest.main()
