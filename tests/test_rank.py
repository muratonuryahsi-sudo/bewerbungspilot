import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import rank  # noqa: E402

RICHTUNG = {"ki": 100, "data": 85, "qa": 40}
KO_OK = dict(studiengang=True, ort=True, umfang=True, abschluss=True, sprache=True)


def bew(key, **kw):
    b = dict(key=key, ko=dict(KO_OK), muss_gesamt=5, muss_erfuellt=4, bereich="ki", erfahrung=60, referral=False,
             staerken=["Python"], luecken=["Swift"])
    b.update(kw)
    return b


class Rechnen(unittest.TestCase):
    def test_key_normalisiert(self):
        self.assertEqual(rank.key("SAP SE", "Werkstudent (w/m/d) KI-Entwicklung"),
                         rank.key("sap se", "Werkstudent KI Entwicklung (m/w/d)"))

    def test_punkte_beispiel(self):
        self.assertEqual(rank.punkte(bew("k"), RICHTUNG), 79)

    def test_referral(self):
        self.assertEqual(rank.punkte(bew("k", referral=True), RICHTUNG), 85)

    def test_bereich_fehlt_in_einstellungen(self):
        self.assertEqual(rank.punkte(bew("k", bereich="beratung"), RICHTUNG), 67)

    def test_muss_null(self):
        self.assertEqual(rank.punkte(bew("k", muss_gesamt=0, muss_erfuellt=0), RICHTUNG), 51)

    def test_baender(self):
        self.assertEqual([rank.band(p) for p in (75, 74, 60, 59, 45, 44)],
                         ["sehr gut", "gut", "gut", "prüfen", "prüfen", "eher nicht"])


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))
        (self.d / "einstellungen.json").write_text(json.dumps({"rank": {"richtung": RICHTUNG}}), encoding="utf-8")
        (self.d / "bewerbungen.json").write_text(json.dumps([dict(
            firma="Beta GmbH", stelle="Werkstudent Data Analytics (w/m/d)", status="in Prüfung")]),
            encoding="utf-8")
        self.s = self.d / "recherche/stellen.json"

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def rank(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "tools/rank.py"), *a], env=self.env,
                              capture_output=True, text=True)

    def datei(self, name, inhalt):
        p = self.d / name
        p.write_text(json.dumps(inhalt, ensure_ascii=False), encoding="utf-8")
        return str(p)

    def stellen(self):
        return {s["key"]: s for s in json.loads(self.s.read_text(encoding="utf-8"))}

    def neu(self):
        k = [dict(firma="Acme", titel="Werkstudent KI (w/m/d)", url="https://a", deadline="2026-03-05"),
             dict(firma="Acme", titel="Werkstudent KI (m/w/d)", url="https://a2"),
             dict(firma="Gamma", titel="Werkstudent QA", url="https://g"),
             dict(firma="Delta", titel="Praktikum Daten"),
             dict(firma="Beta GmbH", titel="Werkstudent Data Analytics", url="https://b")]
        return self.rank("neu", self.datei("k.json", k))

    def test_neu_doppelt_bekannt_tracker(self):
        r = self.neu()
        self.assertEqual(r.returncode, 0, r.stderr)
        s = self.stellen()
        self.assertEqual(len(s), 4)
        self.assertEqual(s[rank.key("Beta GmbH", "Werkstudent Data Analytics")]["status"], "beworben")
        self.assertEqual(s[rank.key("Delta", "Praktikum Daten")]["status"], "neu")
        r2 = self.neu()
        self.assertIn("schon bekannt", r2.stdout)
        self.assertEqual(len(self.stellen()), 4)

    def test_neu_deadline_falsch(self):
        r = self.rank("neu", self.datei("k.json", [dict(firma="X", titel="Y", deadline="05.03.2026")]))
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.s.exists())

    def test_bewerten_und_ko(self):
        self.neu()
        ka, kg = rank.key("Acme", "Werkstudent KI"), rank.key("Gamma", "Werkstudent QA")
        ko = dict(KO_OK, ort=False)
        unklar = dict(KO_OK, sprache=None)
        r = self.rank("bewerten", self.datei("b.json", [bew(ka, ko=unklar), bew(kg, ko=ko, ko_grund="Hamburg")]))
        self.assertEqual(r.returncode, 0, r.stderr)
        s = self.stellen()
        self.assertEqual(s[ka]["status"], "bewertet")
        self.assertEqual(s[ka]["punkte"], 79)
        self.assertEqual(s[ka]["band"], "sehr gut")
        self.assertEqual(s[kg]["status"], "ko")
        self.assertNotIn("punkte", s[kg])

    def test_bewerten_fehler_schreibt_nichts(self):
        self.neu()
        vorher = self.s.read_bytes()
        ka = rank.key("Acme", "Werkstudent KI")
        for falsch in ([bew("gibt-es-nicht")], [bew(ka, bereich="raketen")], [bew(ka, muss_erfuellt=6)],
                       [bew(ka, erfahrung=120)], [bew(ka, deadline="morgen")]):
            r = self.rank("bewerten", self.datei("b.json", falsch))
            self.assertNotEqual(r.returncode, 0, falsch)
            self.assertEqual(self.s.read_bytes(), vorher)

    def test_liste(self):
        self.neu()
        ka, kg = rank.key("Acme", "Werkstudent KI"), rank.key("Gamma", "Werkstudent QA")
        kd = rank.key("Delta", "Praktikum Daten")
        self.rank("bewerten", self.datei("b.json", [bew(ka), bew(kg, bereich="qa"),
                                                    bew(kd, bereich="data", deadline="2026-02-20")]))
        r = self.rank("liste", "--heute", "2026-03-01")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertLess(out.index("Acme"), out.index("Gamma"))
        self.assertIn("🔥", out.split("Gamma")[0])
        self.assertNotIn("Beta GmbH", out.split("K.-o.")[0])
        self.assertEqual(self.stellen()[kd]["status"], "abgelaufen")
        self.assertTrue((self.d / "recherche/2026-03-01_ranking.md").exists())

    def test_status(self):
        self.neu()
        kg = rank.key("Gamma", "Werkstudent QA")
        self.assertEqual(self.rank("status", kg, "uebersprungen").returncode, 0)
        self.assertEqual(self.stellen()[kg]["status"], "uebersprungen")
        self.assertNotEqual(self.rank("status", kg, "vielleicht").returncode, 0)

    def test_ohne_rank_einstellung(self):
        (self.d / "einstellungen.json").write_text("{}", encoding="utf-8")
        self.neu()
        ka = rank.key("Acme", "Werkstudent KI")
        self.rank("bewerten", self.datei("b.json", [bew(ka)]))
        self.assertEqual(self.stellen()[ka]["punkte"], 67)


if __name__ == "__main__":
    unittest.main()
