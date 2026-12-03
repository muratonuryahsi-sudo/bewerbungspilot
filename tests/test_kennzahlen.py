import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import kennzahlen as k  # noqa: E402

HEUTE = datetime.date(2026, 12, 3)


def e(status, datum="2026-11-01", update=None, **kw):
    x = dict(datum=datum, firma=kw.pop("firma", "F"), stelle=kw.pop("stelle", "Werkstudent"), art="Werkstudent",
             status=status, update=update or datum, notiz=kw.pop("notiz", ""))
    x.update(kw)
    return x


class Trichter(unittest.TestCase):
    def test_alle_status(self):
        t = k.trichter([e("in Prüfung"), e("unklar"), e("keine Antwort"), e("nicht abgeschlossen"),
                        e("Absage"), e("Absage", termin="2026-11-10"), e("Gespräch"), e("Zusage")])
        self.assertEqual(t["gesendet"], 7)
        self.assertEqual(t["antwort"], 4)
        self.assertEqual(t["gespraech"], 3)
        self.assertEqual(t["zusage"], 1)
        self.assertEqual((t["offen"], t["still"]), (2, 1))
        self.assertAlmostEqual(t["quote_antwort"], 4 / 7)
        self.assertAlmostEqual(t["quote_zusage"], 1 / 3)

    def test_leer(self):
        t = k.trichter([])
        self.assertEqual(t["gesendet"], 0)
        self.assertIsNone(t["quote_antwort"])
        self.assertIsNone(t["quote_zusage"])


class Antwortzeit(unittest.TestCase):
    def test_median(self):
        a = k.antwortzeit([e("Absage", "2026-11-01", "2026-11-11"), e("Absage", "2026-11-01", "2026-11-21"),
                           e("Absage", "2026-11-01", "2026-11-04"), e("Gespräch", "2026-11-01", "2026-11-05"),
                           e("Gespräch", "2026-11-01", "2026-11-09"), e("in Prüfung"),
                           e("Absage", "2026-11-01", "kaputt")])
        self.assertEqual(a["absage"], dict(n=3, median=10, min=3, max=20))
        self.assertEqual(a["gespraech"]["median"], 6)
        self.assertIsNone(k.antwortzeit([])["absage"]["median"])


class Anreichern(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_felder(self):
        (self.d / "bewerbungen/a/review").mkdir(parents=True)
        (self.d / "bewerbungen/a/anschreiben_spec.json").write_text("{}")
        (self.d / "bewerbungen/b").mkdir(parents=True)
        (self.d / "bewerbungen/c").mkdir(parents=True)
        (self.d / "bewerbungen/c/spec.json").write_text("{}")
        (self.d / "recherche").mkdir()
        (self.d / "recherche/stellen.json").write_text(json.dumps([
            dict(key="x", firma="ACME GmbH", titel="Werkstudent KI (m/w/d)", status="beworben", band="gut")]))
        r = k.eintraege_anreichern([
            e("Absage", ordner="a", notiz="über Referral"),
            e("Absage", ordner="b", referral="nein", notiz="Empfehlung"),
            e("Absage", firma="ACME GmbH", stelle="Werkstudent KI"),
        ], self.d)
        self.assertEqual(k.eintraege_anreichern([e("Absage", ordner="c")], self.d)[0]["anschreiben"], "ja")
        self.assertEqual([x["referral"] for x in r], ["ja", "nein", "unbekannt"])
        self.assertEqual([x["anschreiben"] for x in r], ["ja", "nein", "unbekannt"])
        self.assertEqual([x["review"] for x in r], ["ja", "nein", "unbekannt"])
        self.assertEqual([x["band"] for x in r], [None, None, "gut"])
        self.assertNotIn("referral", e("Absage"))

    def test_ohne_stellen(self):
        r = k.eintraege_anreichern([e("Absage")], self.d)
        self.assertIsNone(r[0]["band"])


class Gruppen(unittest.TestCase):
    def test_mindestmenge(self):
        liste = [e("Absage", referral="ja")] * 5 + [e("Gespräch", referral="ja")] + [e("Absage", referral="nein")] * 2
        g = {x["wert"]: x for x in k.nach_gruppe(liste, "referral")}
        self.assertEqual(g["ja"]["gesendet"], 6)
        self.assertAlmostEqual(g["ja"]["quote_gespraech"], 1 / 6)
        self.assertIsNone(g["ja"]["hinweis"])
        self.assertIsNone(g["nein"]["quote_antwort"])
        self.assertEqual(g["nein"]["hinweis"], "zu wenig Daten")

    def test_monat_und_zeitraum(self):
        liste = [e("Absage", "2026-11-20"), e("Absage", "2026-08-01"), e("Absage", "2025-01-01")]
        self.assertEqual({x["wert"] for x in k.nach_gruppe(liste, "monat")}, {"2026-11", "2026-08", "2025-01"})
        self.assertEqual(len(k.zeitraum(liste, HEUTE, 90)), 1)
        self.assertEqual(len(k.zeitraum(liste, HEUTE, None)), 3)

    def test_nicht_abgeschlossen_zaehlt_nicht(self):
        g = k.nach_gruppe([e("nicht abgeschlossen")], "art")
        self.assertEqual(g, [])


class Reif(unittest.TestCase):
    def test_junge_ohne_antwort_zaehlen_nicht(self):
        liste = [e("Absage", "2026-11-30")] + [e("in Prüfung", "2026-11-25")] * 3 + [e("in Prüfung", "2026-10-01")]
        t = k.trichter(liste, HEUTE)
        self.assertEqual((t["gesendet"], t["basis"]), (5, 2))
        self.assertAlmostEqual(t["quote_antwort"], 0.5)
        g = k.nach_gruppe(liste * 3, "art", HEUTE)[0]
        self.assertEqual((g["gesendet"], g["basis"]), (15, 6))
        self.assertAlmostEqual(g["quote_antwort"], 0.5)


class Erkenntnisse(unittest.TestCase):
    def test_saetze(self):
        liste = ([e("Gespräch", art="Werkstudent")] + [e("Absage", art="Werkstudent")] * 5
                 + [e("Absage", art="Pflichtpraktikum")] * 5
                 + [e("Absage", referral="ja")] * 2)
        a = k.auswerten(liste, pathlib.Path(tempfile.gettempdir()) / "gibtsnicht", HEUTE)
        s, wenig = k.erkenntnisse(a)
        self.assertTrue(any("Werkstudent führt öfter zum Gespräch" in x and "Pflichtpraktikum" in x for x in s), s)
        self.assertIn("Referral", wenig)
        self.assertFalse(any(":" in x for x in s))

    def test_monat_und_leer(self):
        liste = [e("Absage", "2026-11-02")] * 5 + [e("in Prüfung", "2026-10-02")] * 5
        a = k.auswerten(liste, pathlib.Path(tempfile.gettempdir()) / "gibtsnicht", HEUTE)
        s, _ = k.erkenntnisse(a)
        self.assertTrue(any("Im November 2026 kamen mehr Antworten" in x for x in s), s)
        self.assertEqual(k.erkenntnisse(k.auswerten([], self_d := pathlib.Path("/gibtsnicht"), HEUTE)), ([], []))


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def lauf(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "tools/kennzahlen.py"), *a], env=self.env,
                              capture_output=True, text=True)

    def test_leer(self):
        r = self.lauf("--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["trichter"]["gesendet"], 0)
        r = self.lauf()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("gesendet", r.stdout)

    def test_daten(self):
        (self.d / "bewerbungen.json").write_text(json.dumps([e("Absage"), e("Gespräch", termin="2026-11-10")]))
        r = self.lauf("--tage", "9999")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Gespräch", r.stdout)
        self.assertIn("zu wenig Daten", r.stdout)

    def test_overview_mit_kennzahlen(self):
        (self.d / "bewerbungen.json").write_text(json.dumps([e("Absage", firma="<b>X</b>", stelle="KI")]))
        (self.d / "recherche").mkdir()
        (self.d / "recherche/stellen.json").write_text(json.dumps([
            dict(key="x", firma="<b>X</b>", titel="KI", status="beworben", band="gut")]))
        r = subprocess.run([sys.executable, str(ROOT / "generate_overview.py"), str(self.d)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        h = (self.d / "uebersicht.html").read_text(encoding="utf-8")
        self.assertIn("Kennzahlen", h)
        self.assertNotIn("<b>X</b>", h)
        self.assertIn("Rank-Band", h)
        self.assertIn("Was auffällt", h)


if __name__ == "__main__":
    unittest.main()
