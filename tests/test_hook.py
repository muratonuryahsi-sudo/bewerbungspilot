import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os
ROOT = pathlib.Path(__file__).resolve().parent.parent


class PreCommit(unittest.TestCase):
    def setUp(self):
        self.r = pathlib.Path(tempfile.mkdtemp())
        self.d = pathlib.Path(tempfile.mkdtemp())
        (self.r / "tools/hooks").mkdir(parents=True)
        shutil.copy(ROOT / "tools/einstellungen.py", self.r / "tools")
        shutil.copy(ROOT / "tools/hooks/pre-commit", self.r / "tools/hooks")
        (self.d / "einstellungen.json").write_text(json.dumps(
            {"email": "erika@example.org", "telefon": "+49 170 1234 5678", "strasse": "Musterweg 7"}))
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))
        for c in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"]):
            self.git(*c)

    def tearDown(self):
        shutil.rmtree(self.r, ignore_errors=True)
        shutil.rmtree(self.d, ignore_errors=True)

    def git(self, *a):
        return subprocess.run(["git", *a], cwd=self.r, env=self.env, capture_output=True, text=True)

    def hook(self, name, text):
        (self.r / name).parent.mkdir(parents=True, exist_ok=True)
        (self.r / name).write_text(text)
        self.git("add", "-f", name)
        return subprocess.run([sys.executable, str(self.r / "tools/hooks/pre-commit")], cwd=self.r, env=self.env,
                              capture_output=True, text=True)

    def test_normale_datei_geht(self):
        self.assertEqual(self.hook("README.md", "Hallo Welt").returncode, 0)

    def test_star_wird_gestoppt(self):
        self.assertEqual(self.hook("star.md", "x").returncode, 1)

    def test_persoenliche_datei_wird_gestoppt(self):
        r = self.hook("profil.md", "x")
        self.assertEqual(r.returncode, 1)
        self.assertIn("persönliche Datei", r.stderr)
        self.assertEqual(self.hook("bewerbungen/a/stellenanzeige.md", "x").returncode, 1)

    def test_email_wird_gestoppt(self):
        self.assertEqual(self.hook("a.md", "Mail erika@example.org").returncode, 1)

    def test_telefon_in_anderer_schreibweise_wird_gestoppt(self):
        self.assertEqual(self.hook("b.md", "Tel 0170 12345678").returncode, 1)


if __name__ == "__main__":
    unittest.main()
