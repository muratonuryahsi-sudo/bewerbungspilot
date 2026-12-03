import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import upskill  # noqa: E402

WOERTER = {
    "Java": {"kategorie": "sprache", "synonyme": []},
    "JavaScript": {"kategorie": "sprache", "synonyme": ["JS"]},
    "C#": {"kategorie": "sprache", "synonyme": []},
    "C++": {"kategorie": "sprache", "synonyme": []},
    "Node.js": {"kategorie": "framework", "synonyme": ["NodeJS"]},
    ".NET": {"kategorie": "framework", "synonyme": []},
    "Power BI": {"kategorie": "daten", "synonyme": ["PowerBI"]},
    "Machine Learning": {"kategorie": "ki", "synonyme": ["ML", "maschinelles Lernen"]},
    "Python": {"kategorie": "sprache", "synonyme": []},
    "SAP": {"kategorie": "sap", "synonyme": []},
}
M = upskill.muster(WOERTER)


def anz(key, text, status=None, bereich=None, quelle="ordner", firma="F", band=None):
    return dict(key=key, firma=firma, quelle=quelle, text=text, status=status, bereich=bereich, band=band)


class Treffer(unittest.TestCase):
    def test_synonyme_und_grenzen(self):
        t = upskill.treffer("Erfahrung mit JavaScript und PowerBI, Kenntnisse in maschinelles Lernen", M)
        self.assertEqual(set(t), {"JavaScript", "Power BI", "Machine Learning"})
        self.assertNotIn("Java", t)

    def test_sonderzeichen(self):
        t = upskill.treffer("C#, C++ und Node.js sowie .NET", M)
        self.assertEqual(set(t), {"C#", "C++", "Node.js", ".NET"})
        self.assertNotIn("C#", upskill.treffer("Abc und Cxx", M))

    def test_wunsch_gewicht(self):
        t = upskill.treffer("- Python\n- SAP-Kenntnisse von Vorteil\n", M)
        self.assertEqual(t["Python"], 1)
        self.assertEqual(t["SAP"], 0.5)

    def test_einmal_pro_anzeige_groesstes_gewicht(self):
        t = upskill.treffer("Python wünschenswert\nPython Python Pflicht\n", M)
        self.assertEqual(t["Python"], 1)

    def test_kurzform_nur_als_wort(self):
        self.assertNotIn("Machine Learning", upskill.treffer("HTML und XML", M))
        self.assertIn("Machine Learning", upskill.treffer("ML-Modelle", M))


class Anforderungen(unittest.TestCase):
    def test_schnitt(self):
        md = ("# SAP – Werkstudent\n\nQuelle: Python-Link\n\n## Aufgaben\n- Java\n## Profil\n- C#\n"
              "## Angebot\n- Power BI Kurs\n## Unterlagen\nSAP\n")
        a = upskill.anforderungen(md)
        self.assertIn("Java", a)
        self.assertIn("C#", a)
        self.assertNotIn("Power BI", a)
        self.assertNotIn("SAP", a)

    def test_ohne_ueberschrift(self):
        a = upskill.anforderungen("# X\nQuelle: Python\nWir suchen Java\n")
        self.assertIn("Java", a)
        self.assertNotIn("Python", a)

    def test_englisch(self):
        a = upskill.anforderungen("## About us\nPython\n## Requirements\n- Java\n## Benefits\n- SAP\n")
        self.assertEqual(set(upskill.treffer(a, M)), {"Java"})


class Stand(unittest.TestCase):
    def test_profil(self):
        profil = ("## Skills\n- Programmierung: Python, Java\n"
                  "- Nicht vorhanden (ehrlich sagen): Power BI, SAP/BTP, ML/Text Mining\n")
        s = upskill.profil_stand(profil, "C# Projekt", M)
        self.assertEqual(s["Python"], "vorhanden")
        self.assertEqual(s["C#"], "vorhanden")
        self.assertEqual(s["Power BI"], "fehlt (bekannt)")
        self.assertEqual(s["SAP"], "fehlt (bekannt)")
        self.assertEqual(s["Machine Learning"], "fehlt (bekannt)")
        self.assertEqual(s["Node.js"], "fehlt")
        s = upskill.profil_stand("## Projekte\n- ML-Prototyp\n## Skills\n- Nicht vorhanden: ML-Produktion\n", "", M)
        self.assertEqual(s["Machine Learning"], "teilweise")


class Auswerten(unittest.TestCase):
    STAND = {k: "fehlt" for k in WOERTER}

    def ergebnis(self, anzeigen, richtung=None):
        return {e["begriff"]: e for e in upskill.auswerten(anzeigen, M, self.STAND, richtung or {})}

    def test_zaehlen_und_faktoren(self):
        e = self.ergebnis([anz("a", "SAP"), anz("b", "SAP", status="Gespräch"),
                           anz("c", "SAP von Vorteil"), anz("d", "Python", bereich="qa")], {"qa": 40})
        self.assertEqual(e["SAP"]["anzahl"], 3)
        self.assertAlmostEqual(e["SAP"]["gewicht"], 1 + 1.5 + 0.5)
        self.assertAlmostEqual(e["Python"]["gewicht"], 0.4)

    def test_duplikat_und_ausschluss(self):
        e = self.ergebnis([anz("a", "SAP"), anz("a", "SAP", quelle="gedaechtnis"),
                           anz("k", "Java", status="ko", quelle="gedaechtnis"),
                           anz("n", "Java", status="bewertet", band="eher nicht", quelle="gedaechtnis")])
        self.assertEqual(e["SAP"]["anzahl"], 1)
        self.assertNotIn("Java", e)

    def test_begriffe_liste_aus_gedaechtnis(self):
        a = dict(key="g", firma="G", quelle="gedaechtnis", text=None, begriffe=["power bi", "Python"],
                 status="bewertet", bereich=None)
        e = self.ergebnis([a])
        self.assertEqual(set(e), {"Power BI", "Python"})

    def test_sortierung(self):
        e = upskill.auswerten([anz("a", "SAP Python"), anz("b", "SAP")], M, self.STAND, {})
        self.assertEqual(e[0]["begriff"], "SAP")


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def lauf(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "tools/upskill.py"), *args],
                              capture_output=True, text=True, env=self.env)

    def test_leer(self):
        r = self.lauf()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("0 Anzeigen", r.stdout)

    def test_echt(self):
        for i, firma in enumerate(("Alpha", "Beta")):
            o = self.d / "bewerbungen" / f"2026-12-0{i + 1}_{firma.lower()}_ws"
            o.mkdir(parents=True)
            (o / "stellenanzeige.md").write_text(f"# {firma} – Werkstudent\n## Profil\n- Power BI\n- Python\n",
                                                 encoding="utf-8")
        (self.d / "bewerbungen.json").write_text(json.dumps([dict(
            firma="Alpha", stelle="Werkstudent", status="Gespräch", ordner="2026-12-01_alpha_ws")]), encoding="utf-8")
        (self.d / "profil.md").write_text("## Skills\n- Python\n", encoding="utf-8")
        r = self.lauf("--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        daten = json.loads(r.stdout)
        luecken = {e["begriff"]: e for e in daten["luecken"]}
        self.assertEqual(luecken["Power BI"]["anzahl"], 2)
        self.assertAlmostEqual(luecken["Power BI"]["gewicht"], 2.5)
        self.assertNotIn("Python", luecken)
        self.assertEqual(daten["anzeigen"]["ordner"], 2)
        r = self.lauf()
        self.assertIn("Power BI", r.stdout)

    def test_kaputtes_lokales_woerterbuch(self):
        (self.d / "begriffe.lokal.json").write_text("{kaputt", encoding="utf-8")
        r = self.lauf()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("begriffe.lokal.json", r.stdout + r.stderr)

    def test_lokales_woerterbuch(self):
        (self.d / "begriffe.lokal.json").write_text(json.dumps({"Zaubertool": {"kategorie": "devops"}}),
                                                    encoding="utf-8")
        w = upskill.woerterbuch_laden(self.d)
        self.assertIn("Zaubertool", w)
        self.assertIn("Python", w)


if __name__ == "__main__":
    unittest.main()
