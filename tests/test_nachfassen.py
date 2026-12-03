import sys, pathlib, unittest, tempfile, shutil, subprocess, json, os, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from nachfassen import auswerten  # noqa: E402

H = datetime.date(2026, 3, 1)


def e(status="in Prüfung", tage=0, **kw):
    d = dict(firma="F", stelle="S", art="Werkstudent", status=status, datum="2026-01-01",
             update=(H - datetime.timedelta(days=tage)).isoformat(), notiz="")
    d.update(kw)
    return d


def tag(n):
    return (H - datetime.timedelta(days=n)).isoformat()


class Auswerten(unittest.TestCase):
    def listen(self, *eintraege):
        f, a, u = auswerten(list(eintraege), H)
        return len(f), len(a), len(u)

    def test_konzern_grenze_28(self):
        self.assertEqual(self.listen(e(tage=27)), (0, 0, 0))
        self.assertEqual(self.listen(e(tage=28)), (1, 0, 0))

    def test_kmu_21(self):
        self.assertEqual(self.listen(e(tage=21, groesse="kmu")), (1, 0, 0))
        self.assertEqual(self.listen(e(tage=20, groesse="kmu")), (0, 0, 0))

    def test_startup_abhaken_21(self):
        self.assertEqual(self.listen(e(tage=21, groesse="startup")), (0, 1, 0))

    def test_unbekannte_groesse_wie_konzern(self):
        self.assertEqual(self.listen(e(tage=28, groesse="riesig")), (1, 0, 0))

    def test_abhaken_konzern_56(self):
        self.assertEqual(self.listen(e(tage=55)), (1, 0, 0))
        self.assertEqual(self.listen(e(tage=56)), (0, 1, 0))

    def test_nachgefasst_nicht_erneut(self):
        self.assertEqual(self.listen(e(tage=40, notiz=f"x; nachgefasst {tag(5)}")), (0, 0, 0))

    def test_nachgefasst_plus_14_abhaken(self):
        self.assertEqual(self.listen(e(tage=40, notiz=f"nachgefasst {tag(14)}")), (0, 1, 0))

    def test_juengster_marker_zaehlt(self):
        n = f"nachgefasst {tag(30)}; nachgefasst {tag(3)}"
        self.assertEqual(self.listen(e(tage=40, notiz=n)), (0, 0, 0))

    def test_nachgefasst_vor_update_neue_phase(self):
        self.assertEqual(self.listen(e(tage=30, notiz=f"nachgefasst {tag(60)}")), (1, 0, 0))

    def test_gespraech_termin_plus_10(self):
        self.assertEqual(self.listen(e("Gespräch", tage=20, termin=tag(9))), (0, 0, 0))
        self.assertEqual(self.listen(e("Gespräch", tage=20, termin=tag(10))), (1, 0, 0))
        self.assertEqual(self.listen(e("Gespräch", tage=40, termin=tag(28))), (0, 1, 0))

    def test_gespraech_update_nach_termin_nicht_faellig(self):
        self.assertEqual(self.listen(e("Gespräch", tage=2, termin=tag(12))), (0, 0, 0))

    def test_gespraech_termin_zukunft(self):
        self.assertEqual(self.listen(e("Gespräch", tage=20, termin="2026-03-15")), (0, 0, 0))

    def test_gespraech_ohne_termin_uebersprungen(self):
        f, a, u = auswerten([e("Gespräch", tage=20)], H)
        self.assertEqual((len(f), len(a)), (0, 0))
        self.assertIn("termin fehlt", u[0][1])

    def test_finale_status_nie(self):
        self.assertEqual(self.listen(e("Absage", tage=100), e("Zusage", tage=100), e("keine Antwort", tage=100)),
                         (0, 0, 0))

    def test_kaputtes_datum(self):
        f, a, u = auswerten([e(update="kaputt"), e(update=None)], H)
        self.assertEqual((len(f), len(a), len(u)), (0, 0, 2))


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = dict(os.environ, BEWERBUNGSPILOT_DATEN=str(self.d))

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def run_(self):
        return subprocess.run([sys.executable, str(ROOT / "tools/nachfassen.py"), "--heute", H.isoformat()],
                              env=self.env, capture_output=True, text=True)

    def test_nichts_faellig(self):
        (self.d / "bewerbungen.json").write_text("[]", encoding="utf-8")
        r = self.run_()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Nichts fällig.", r.stdout)

    def test_ausgabe_und_schreibt_nichts(self):
        p = self.d / "bewerbungen.json"
        p.write_text(json.dumps([e(tage=30, firma="Acme", stelle="WS Test"),
                                 e(tage=60, firma="Beta", stelle="WS Daten")], ensure_ascii=False), encoding="utf-8")
        vorher = p.read_bytes()
        r = self.run_()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Nachfrage fällig", r.stdout)
        self.assertIn("Acme", r.stdout)
        self.assertIn("Abhaken vorschlagen", r.stdout)
        self.assertIn("Beta", r.stdout)
        self.assertEqual(p.read_bytes(), vorher)
        self.assertFalse((self.d / "uebersicht.html").exists())


if __name__ == "__main__":
    unittest.main()
