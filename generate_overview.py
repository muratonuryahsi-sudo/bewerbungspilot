#!/usr/bin/env python3
"""Erzeugt uebersicht.html und bewerbungen.md aus bewerbungen.json."""
import json, html, datetime, pathlib, re, subprocess
from zoneinfo import ZoneInfo

import sys
# Datenordner: Argument, sonst tools/einstellungen.py (BEWERBUNGSPILOT_DATEN / .daten), sonst dieser Ordner
ROOT = pathlib.Path(__file__).resolve().parent
if len(sys.argv) > 1:
    ROOT = pathlib.Path(sys.argv[1]).expanduser().resolve()
elif (ROOT / "tools/einstellungen.py").exists():
    sys.path.insert(0, str(ROOT / "tools"))
    from einstellungen import DATEN as ROOT
P = ROOT / "bewerbungen.json"
data = json.loads(P.read_text(encoding="utf-8")) if P.exists() else []
E = ROOT / "einstellungen.json"
NAME = json.loads(E.read_text(encoding="utf-8")).get("name", "") if E.exists() else ""
data.sort(key=lambda d: d["datum"], reverse=True)

ORDER = ["in Prüfung", "Gespräch", "Zusage", "geplant", "unklar", "keine Antwort", "nicht abgeschlossen", "Absage"]
CLS = {"in Prüfung": "open", "Gespräch": "open", "Zusage": "ok", "geplant": "plan",
       "unklar": "plan", "keine Antwort": "muted", "nicht abgeschlossen": "muted", "Absage": "no"}

def fmt(d):
    if not d: return "–"
    try: return datetime.date.fromisoformat(d).strftime("%d.%m.%Y")
    except ValueError: return d

count = lambda s: sum(1 for d in data if d["status"] == s)
sent = [d for d in data if d["status"] not in ("geplant", "nicht abgeschlossen")]
stats = [("Beworben", len(sent)), ("In Prüfung", count("in Prüfung") + count("Gespräch")),
         ("Absagen", count("Absage")), ("Zusagen", count("Zusage")), ("Geplant", count("geplant"))]

DETAIL_STATUS = ("in Prüfung", "Gespräch")

def anschreiben_text(folder):
    """Anschreiben-Text ab der Anrede: aus anschreiben.txt (pdftotext) oder anschreiben.tex."""
    txt, tex = folder / "anschreiben.txt", folder / "anschreiben.tex"
    if txt.exists():
        lines = [l.strip() for l in txt.read_text(encoding="utf-8").splitlines()]
        start = next((i for i, l in enumerate(lines) if l.startswith(("Sehr geehrte", "Dear", "Hallo"))), 0)
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lines[start:])).strip()
    if tex.exists():
        body = tex.read_text(encoding="utf-8").split("\\end{document}")[0]
        blocks = [b.strip() for b in body.split("\n\n")]
        start = next((i for i, b in enumerate(blocks) if b.startswith("\\textbf{")), -1)
        text = "\n\n".join(blocks[start + 1:])
        text = text.replace("\\\\[4pt]", "").replace("\\&", "&").replace("\\%", "%")
        return text.strip()
    return ""

def cv_text(folder):
    """Text des für die Stelle gebauten CV (cv.pdf aus tools/cv.py), leer wenn keiner existiert."""
    pdf = folder / "cv.pdf"
    if not pdf.exists():
        return ""
    r = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True)
    return re.sub(r"\n{3,}", "\n\n", r.stdout).strip() if r.returncode == 0 else ""

def md_html(md):
    """Kleines Markdown → HTML (Überschriften, Listen, fett) für stellenanzeige.md."""
    out, in_list = [], False
    for line in md.splitlines():
        s = html.escape(line.strip())
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        if s.startswith(("* ", "- ")):
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{s[2:]}</li>"); continue
        if in_list: out.append("</ul>"); in_list = False
        if s.startswith("#"):
            out.append(f"<h4>{s.lstrip('#').strip()}</h4>")
        elif s:
            out.append(f"<p>{s}</p>")
    if in_list: out.append("</ul>")
    return "\n".join(out)

def details(d):
    if d["status"] not in DETAIL_STATUS or not d.get("ordner"):
        return ""
    folder = ROOT / "bewerbungen" / d["ordner"]
    ad = folder / "stellenanzeige.md"
    anzeige = md_html(ad.read_text(encoding="utf-8")) if ad.exists() else "<p>Keine Anzeige gespeichert.</p>"
    brief = anschreiben_text(folder)
    brief = f'<div class="letter">{html.escape(brief)}</div>' if brief else "<p>Kein Anschreiben (nicht verlangt).</p>"
    lebenslauf = cv_text(folder)
    lebenslauf = (f'<div class="letter">{html.escape(lebenslauf)}</div>' if lebenslauf
                  else "<p>Standard-Lebenslauf (nicht auf die Stelle angepasst).</p>")
    return (f'<details class="more"><summary>Anzeige, Anschreiben &amp; Lebenslauf</summary>'
            f'<div class="panes"><div class="pane"><h3>Stellenanzeige</h3>{anzeige}</div>'
            f'<div class="pane"><h3>Mein Anschreiben</h3>{brief}</div>'
            f'<div class="pane"><h3>Mein Lebenslauf</h3>{lebenslauf}</div></div></details>')

def rows(items):
    out = []
    for d in items:
        out.append(
            f'<tr><td class="date">{fmt(d["datum"])}</td>'
            f'<td><div class="co">{html.escape(d["firma"])}</div><div class="role">{html.escape(d["stelle"])}</div>{details(d)}</td>'
            f'<td class="art">{html.escape(d["art"])}</td>'
            f'<td><span class="pill {CLS.get(d["status"],"muted")}">{html.escape(d["status"])}</span></td>'
            f'<td class="date">{fmt(d.get("update",""))}</td>'
            f'<td class="note">{html.escape(d.get("notiz",""))}</td></tr>')
    return "\n".join(out)

active = [d for d in data if d["status"] in ("in Prüfung", "Gespräch", "Zusage", "geplant", "unklar")]
active.sort(key=lambda d: ORDER.index(d["status"]))
closed = [d for d in data if d not in active]

stat_html = "".join(f'<div class="stat"><div class="num">{n}</div><div class="lbl">{l}</div></div>' for l, n in stats)
def kennzahlen_html():
    """Abschnitt Kennzahlen aus tools/kennzahlen.py. Fehlt das Werkzeug oder wirft es, leer lassen."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
        import kennzahlen as kz
        heute = datetime.date.today()
        a = kz.auswerten(data, ROOT, heute)
        a90 = kz.auswerten(data, ROOT, heute, 90)
    except Exception as ex:  # Seite soll trotzdem entstehen
        print(f"Warnung: Kennzahlen nicht erzeugt ({ex})", file=sys.stderr)
        return ""
    esc = html.escape
    p = lambda q: "–" if q is None else f"{round(q * 100)} %"

    def balken(t):
        n = t["gesendet"] or 1
        zeilen = [("gesendet", t["gesendet"]), ("mit Antwort", t["antwort"]), ("Gespräch", t["gespraech"]),
                  ("Zusage", t["zusage"])]
        return "".join(f'<div class="bar"><span class="bl">{l}</span><span class="bt"><span class="bf" '
                       f'style="width:{100 * v / n:.0f}%"></span></span><span class="bv">{v}</span></div>'
                       for l, v in zeilen)

    def tabelle(titel, g):
        if not g:
            return ""
        z = "".join(f'<tr class="{"klein" if x["hinweis"] else ""}" title="{esc(x["hinweis"] or "")}">'
                    f'<td class="w">{esc(str(x["wert"]))}</td><td>{x["gesendet"]}</td><td>{x["basis"]}</td>'
                    f'<td>{p(x["quote_antwort"])}</td><td>{p(x["quote_gespraech"])}</td></tr>' for x in g)
        return (f'<div class="kt"><h3>{esc(titel)}</h3><table><tr><th></th><th title="gesendet">Ges.</th>'
                f'<th title="Basis für Quoten">Basis</th><th title="Antwortquote">Antw.</th>'
                f'<th title="Gesprächsquote">Gespr.</th></tr>{z}</table></div>')

    def zeit(w, name):
        return f"<p>Bis {name}: Median {w['median']:g} Tage ({w['min']}–{w['max']}, n={w['n']})</p>" if w["n"] else ""

    t, t90 = a["trichter"], a90["trichter"]
    band = a["gruppen"]["band"]
    kal = (tabelle("Rank-Band (Kalibrierung)", band) if any(x["wert"] != "unbekannt" for x in band)
           else '<div class="kt"><h3>Rank-Band (Kalibrierung)</h3><p>Noch keine Rank-Daten zu beworbenen Stellen.</p></div>')
    return (f'<details class="kz" open><summary><h2>Kennzahlen</h2></summary><div class="card kc">'
            f'<div class="kg"><div><h3>Alle ({t["gesendet"]})</h3>{balken(t)}</div>'
            f'<div><h3>Letzte 90 Tage ({t90["gesendet"]})</h3>{balken(t90)}</div>'
            f'<div><h3>Antwortzeit</h3>{zeit(a["antwortzeit"]["absage"], "Absage")}'
            f'{zeit(a["antwortzeit"]["gespraech"], "Gespräch")}'
            f'<p class="hint">Quoten nur aus Bewerbungen mit Antwort oder älter als {kz.REIF_TAGE} Tage (Basis). Graue Zeilen haben Basis unter {kz.MINDEST} und keine Quote (zu wenig Daten). Zusammenhang, keine Ursache.</p></div></div>'
            f'<div class="kg">{tabelle("Referral", a["gruppen"]["referral"])}{tabelle("Art", a["gruppen"]["art"])}'
            f'{tabelle("Anschreiben", a["gruppen"]["anschreiben"])}{tabelle("Review", a["gruppen"]["review"])}'
            f'{tabelle("Größe", a["gruppen"]["groesse"])}{tabelle("Monat", a["gruppen"]["monat"][:6])}{kal}</div>'
            f'</div></details>')


head = "<tr><th>Datum</th><th>Firma / Stelle</th><th>Art</th><th>Status</th><th>Update</th><th>Notiz</th></tr>"
now = datetime.datetime.now(ZoneInfo("Europe/Berlin")).strftime("%d.%m.%Y, %H:%M")

page = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bewerbungen</title>
<style>
:root {{ --bg:#fbfbfd; --card:#ffffff; --fg:#1d1d1f; --muted:#86868b; --line:#e8e8ed;
  --ok:#1d8a3a; --ok-bg:#e9f6ec; --no:#b3261e; --no-bg:#fbeceb; --open:#0066cc; --open-bg:#e8f1fb; --plan-bg:#f2f2f5; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--fg);
  font:15px/1.45 -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", Helvetica, Arial, sans-serif; }}
.wrap {{ max-width:1080px; margin:0 auto; padding:48px 24px 64px; }}
h1 {{ font:600 34px/1.1 -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", sans-serif; letter-spacing:-.02em; margin:0; }}
.sub {{ color:var(--muted); margin:6px 0 32px; }}
.stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:40px; }}
.stat {{ background:var(--card); border:1px solid var(--line); border-radius:16px; padding:18px 20px; }}
.num {{ font:600 30px/1 -apple-system, "SF Pro Display", sans-serif; letter-spacing:-.02em; }}
.lbl {{ color:var(--muted); font-size:13px; margin-top:6px; }}
h2 {{ font-size:20px; font-weight:600; margin:0 0 12px; letter-spacing:-.01em; }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:16px; overflow-x:auto; margin-bottom:36px; }}
table {{ width:100%; border-collapse:collapse; }}
th {{ text-align:left; font-size:12px; font-weight:500; color:var(--muted); padding:14px 16px; border-bottom:1px solid var(--line); white-space:nowrap; }}
td {{ padding:14px 16px; border-bottom:1px solid var(--line); vertical-align:top; }}
tr:last-child td {{ border-bottom:none; }}
.co {{ font-weight:600; }} .role {{ color:var(--fg); opacity:.8; font-size:14px; }}
.date, .art {{ white-space:nowrap; color:var(--muted); font-variant-numeric:tabular-nums; font-size:14px; }}
.note {{ color:var(--muted); font-size:13px; min-width:160px; overflow-wrap:anywhere; }}
.pill {{ display:inline-block; padding:3px 10px; border-radius:999px; font-size:12px; font-weight:500; white-space:nowrap; }}
.pill.ok {{ color:var(--ok); background:var(--ok-bg); }} .pill.no {{ color:var(--no); background:var(--no-bg); }}
.pill.open {{ color:var(--open); background:var(--open-bg); }} .pill.plan {{ color:var(--fg); background:var(--plan-bg); }}
.pill.muted {{ color:var(--muted); background:var(--plan-bg); }}
details.more {{ margin-top:8px; }}
details.more summary {{ cursor:pointer; color:var(--open); font-size:13px; list-style:none; }}
details.more summary::-webkit-details-marker {{ display:none; }}
details.more summary::before {{ content:"▸ "; }} details.more[open] summary::before {{ content:"▾ "; }}
.panes {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:16px; margin-top:12px; min-width:620px; }}
.pane {{ background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:14px 16px; font-size:13px;
  min-width:0; overflow-wrap:anywhere; }}
.pane h3 {{ font-size:14px; margin:0 0 8px; }} .pane h4 {{ font-size:13px; margin:12px 0 4px; }}
.pane p {{ margin:4px 0; }} .pane ul {{ margin:4px 0; padding-left:18px; }}
.letter {{ white-space:pre-wrap; line-height:1.5; }}
details.kz summary {{ list-style:none; cursor:pointer; }} details.kz summary::-webkit-details-marker {{ display:none; }}
details.kz summary h2 {{ display:inline-block; }}
.kc {{ padding:18px 20px; }} .kc h3 {{ font-size:14px; margin:0 0 8px; }} .kc p {{ margin:4px 0; font-size:13px; }}
.kg {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:20px 28px; margin-bottom:20px; }}
.kg > div {{ min-width:0; }}
.bar {{ display:grid; grid-template-columns:90px 1fr 36px; align-items:center; gap:8px; font-size:13px; margin:4px 0; }}
.bl {{ color:var(--muted); }} .bv {{ text-align:right; font-variant-numeric:tabular-nums; }}
.bt {{ background:var(--plan-bg); border-radius:6px; height:10px; overflow:hidden; }}
.bf {{ display:block; height:100%; background:var(--open); }}
.kt {{ overflow-x:auto; }}
.kt table {{ font-size:13px; width:100%; table-layout:fixed; }}
.kt th, .kt td {{ padding:4px 6px; white-space:nowrap; text-align:right; font-variant-numeric:tabular-nums; }}
.kt th:first-child, .kt td.w {{ text-align:left; width:38%; overflow:hidden; text-overflow:ellipsis; }}
.kt tr.klein td {{ color:var(--muted); }}
.hint {{ color:var(--muted); }}
@media (max-width:760px) {{ .panes {{ grid-template-columns:1fr; min-width:0; }} }}
</style></head><body><div class="wrap">
<h1>Bewerbungen</h1><p class="sub">{html.escape(NAME)} · Stand {now}</p>
<div class="stats">{stat_html}</div>
{kennzahlen_html()}
<h2>Aktiv</h2><div class="card"><table>{head}{rows(active)}</table></div>
<h2>Abgeschlossen</h2><div class="card"><table>{head}{rows(closed)}</table></div>
</div></body></html>"""
(ROOT / "uebersicht.html").write_text(page, encoding="utf-8")

md = ["# Bewerbungs-Tracker", "", "Automatisch aus bewerbungen.json erzeugt (generate_overview.py). Nicht von Hand bearbeiten.", "",
      "| Datum | Firma | Stelle | Art | Status | Update | Notiz |", "|---|---|---|---|---|---|---|"]
for d in data:
    md.append(f'| {fmt(d["datum"])} | {d["firma"]} | {d["stelle"]} | {d["art"]} | {d["status"]} | {fmt(d.get("update",""))} | {d.get("notiz","")} |')
(ROOT / "bewerbungen.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(f"{len(data)} Einträge, Übersicht erzeugt")
