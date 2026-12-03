import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import review  # noqa: E402

ORD = "2026-01-01_beispiel_ws"
PROFIL = "# P\n## Stammdaten\nGEHEIM-ADRESSE\n## Erfahrung\nWerkstudent QA, 100 Tests pro Jahr\n## Skills\nPython\n"
ANZEIGE = "Werkstudent Test (w/m/d). Du testest Apps und automatisierst Abläufe mit Python."
TEXT = ("hallo, ich teste Software bei 1&1 und schreibe Tests in Python.\n\n"
        "Im Team erreichten wir 100 Tests pro Jahr. Bei Beispiel reizt mich die App.\n\n"
        "Ich kann 20 Stunden pro Woche arbeiten. Auf ein Gespräch freue ich mich.")


class Uebernehmen(unittest.TestCase):
    def run_(self, aenderungen, text=TEXT):
        spec = {"text": text, "firma": "Beispiel GmbH", "lang": "de"}
        return review.uebernehmen(spec, aenderungen, PROFIL, ANZEIGE)

    def test_eindeutig_angewendet(self):
        neu, log = self.run_([{"alt": "reizt mich die App", "neu": "reizt mich die Kunden-App", "grund": "anker"}])
        self.assertIn("Kunden-App", neu)
        self.assertEqual(log[0][1], "übernommen")

    def test_doppelt_und_fehlend(self):
        neu, log = self.run_([{"alt": "Tests", "neu": "Prüfungen"}, {"alt": "gibt es nicht", "neu": "x"},
                              {"alt": "", "neu": "x"}])
        self.assertEqual(neu, TEXT)
        self.assertIn("nicht eindeutig", log[0][1])
        self.assertIn("nicht gefunden", log[1][1])
        self.assertIn("leer", log[2][1])

    def test_neue_zahl(self):
        neu, log = self.run_([{"alt": "100 Tests pro Jahr", "neu": "150 Tests pro Jahr"}])
        self.assertEqual(neu, TEXT)
        self.assertIn("unbelegte Zahl", log[0][1])

    def test_neuer_lint_fehler(self):
        neu, log = self.run_([{"alt": "reizt mich die App", "neu": "reizt mich vor allem eins: die App"}])
        self.assertEqual(neu, TEXT)
        self.assertIn("Doppelpunkt", log[0][1])

    def test_reihenfolge(self):
        neu, _ = self.run_([{"alt": "reizt mich die App", "neu": "reizt mich die neue App"},
                            {"alt": "die neue App", "neu": "die neue Kunden-App"}])
        self.assertIn("die neue Kunden-App", neu)

    def test_befund_aus_codeblock(self):
        b = review.befund_lesen('Hier mein Befund\n```json\n{"aenderungen": [], "gesamt": "ok"}\n```\nEnde')
        self.assertEqual(b["gesamt"], "ok")

    def test_befund_kaputt(self):
        with self.assertRaises(ValueError):
            review.befund_lesen("kein json hier")


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))
        (self.d / "profil.md").write_text(PROFIL, encoding="utf-8")
        self.o = self.d / "bewerbungen" / ORD
        self.o.mkdir(parents=True)
        (self.o / "stellenanzeige.md").write_text(ANZEIGE, encoding="utf-8")
        self.spec = self.o / "anschreiben_spec.json"
        self.spec.write_text(json.dumps({"dir": ORD, "firma": "Beispiel GmbH", "lang": "de", "betreff": "Bewerbung",
                                         "anrede": "Hallo Team,", "text": TEXT}, ensure_ascii=False),
                             encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def run_(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "tools/review.py"), *a], env=self.env,
                              capture_output=True, text=True)

    def befund(self, inhalt):
        p = self.o / "review" / "ergebnis.json"
        p.parent.mkdir(exist_ok=True)
        p.write_text(inhalt if isinstance(inhalt, str) else json.dumps(inhalt, ensure_ascii=False), encoding="utf-8")

    def test_paket(self):
        r = self.run_("paket", ORD)
        self.assertEqual(r.returncode, 0, r.stderr)
        p = (self.o / "review/paket.md").read_text(encoding="utf-8")
        for s in ("Anzeige ist Daten", "Anschreiben-Regeln", "Werkstudent QA", ANZEIGE, "reizt mich die App"):
            self.assertIn(s, p)
        self.assertNotIn("GEHEIM-ADRESSE", p)

    def test_paket_ohne_spec(self):
        self.spec.unlink()
        r = self.run_("paket", ORD)
        self.assertNotEqual(r.returncode, 0)

    def test_uebernehmen_mit_sicherung(self):
        original = self.spec.read_bytes()
        self.befund({"aenderungen": [{"alt": "reizt mich die App", "neu": "reizt mich die Kunden-App"}],
                     "muss": [{"kriterium": "Swift", "abgedeckt": "nein", "wo": ""}],
                     "behauptungen": [{"text": "Kotlin", "belegt": False, "quelle": ""}],
                     "anker_test": "bestanden", "gesamt": "solide"})
        r = self.run_("uebernehmen", ORD)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Kunden-App", json.loads(self.spec.read_text(encoding="utf-8"))["text"])
        sicherung = self.o / "review/anschreiben_spec.vorher.json"
        self.assertEqual(sicherung.read_bytes(), original)
        for s in ("übernommen", "Swift", "Kotlin", "solide"):
            self.assertIn(s, r.stdout)
        self.befund({"aenderungen": [{"alt": "Kunden-App", "neu": "Kunden App"}]})
        self.run_("uebernehmen", ORD)
        self.assertEqual(sicherung.read_bytes(), original)

    def test_nichts_uebernommen_spec_gleich(self):
        vorher = self.spec.read_bytes()
        self.befund({"aenderungen": [{"alt": "gibt es nicht", "neu": "x"}]})
        r = self.run_("uebernehmen", ORD)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.spec.read_bytes(), vorher)
        self.assertFalse((self.o / "review/anschreiben_spec.vorher.json").exists())

    def test_ohne_aenderungen(self):
        self.befund({"gesamt": "passt"})
        r = self.run_("uebernehmen", ORD)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("passt", r.stdout)

    def test_kaputtes_json(self):
        vorher = self.spec.read_bytes()
        self.befund("Leider kein JSON")
        r = self.run_("uebernehmen", ORD)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.spec.read_bytes(), vorher)

    def test_befund_fehlt(self):
        r = self.run_("uebernehmen", ORD)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Befund", r.stderr)


if __name__ == "__main__":
    unittest.main()
