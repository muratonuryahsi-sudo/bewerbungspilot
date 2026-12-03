import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import einstellungen as S


class Datenordner(unittest.TestCase):
    def setUp(self):
        self.code = pathlib.Path(tempfile.mkdtemp())
        self.daten = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.code, ignore_errors=True)
        shutil.rmtree(self.daten, ignore_errors=True)

    def test_ohne_angabe_ist_es_das_repo(self):
        self.assertEqual(S.daten_ordner(self.code, env={}), self.code)

    def test_zeigerdatei(self):
        (self.code / ".daten").write_text(f"\n{self.daten}\n")
        self.assertEqual(S.daten_ordner(self.code, env={}), self.daten)

    def test_umgebungsvariable_schlaegt_zeigerdatei(self):
        (self.code / ".daten").write_text("/gibt/es/nicht")
        self.assertEqual(S.daten_ordner(self.code, env={"BEWERBUNGSPILOT_DATEN": str(self.daten)}), self.daten)

    def test_fehlender_ordner_bricht_ab(self):
        with self.assertRaises(SystemExit):
            S.daten_ordner(self.code, env={"BEWERBUNGSPILOT_DATEN": str(self.daten / "fehlt")})

    def test_track_schreibt_in_datenordner_nicht_ins_repo(self):
        env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.daten))
        r = subprocess.run([sys.executable, str(ROOT / "tools/track.py"), "add", "Firma", "Stelle", "Werkstudent",
                            "in Prüfung"], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads((self.daten / "bewerbungen.json").read_text(encoding="utf-8"))
        self.assertEqual(d[0]["firma"], "Firma")
        self.assertTrue((self.daten / "uebersicht.html").exists())
        self.assertTrue((self.daten / "bewerbungen.md").exists())

    def test_gitignore_deckt_lokale_dateien_ab(self):
        g = (ROOT / ".gitignore").read_text(encoding="utf-8").split()
        for f in (".daten", "CLAUDE.local.md", "profil.md", "einstellungen.json", "cv_daten.json", "bewerbungen/", "star.md"):
            self.assertIn(f, g)


if __name__ == "__main__":
    unittest.main()
