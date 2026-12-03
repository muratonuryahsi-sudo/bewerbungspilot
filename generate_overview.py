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
    t, t90 = a["trichter"], a90["trichter"]
    az = a["antwortzeit"]["absage"]

    def karte(label, wert, unter):
        return (f'<div class="kk"><div class="kl">{label}</div><div class="kw">{wert}</div>'
                f'<div class="ku">{unter}</div></div>')

    karten = "".join([
        karte("Antwort bekommen", p(t["quote_antwort"]), f'{t["antwort"]} von {t["basis"]} · 90 Tage {p(t90["quote_antwort"])}'),
        karte("Gespräch erreicht", p(t["quote_gespraech"]), f'{t["gespraech"]} von {t["basis"]} · 90 Tage {p(t90["quote_gespraech"])}'),
        karte("Zusagen", t["zusage"], f'aus {t["gespraech"]} Gesprächen'),
        karte("Absage kommt nach", f'{az["median"]:g} Tagen' if az["n"] else "–", "Median" if az["n"] else "noch keine Absagen"),
    ])

    saetze, wenig = kz.erkenntnisse(a)
    punkte = "".join(f'<li><span class="ki">→</span>{esc(s)}</li>' for s in saetze)
    if wenig:
        punkte += f'<li class="leise"><span class="ki">·</span>Noch zu wenig Daten für {esc(", ".join(wenig))}.</li>'
    if not punkte:
        punkte = '<li class="leise"><span class="ki">·</span>Noch keine Auffälligkeiten, dafür braucht es mehr Antworten.</li>'

    schritte = [("gesendet", t["gesendet"], None), ("Antwort", t["antwort"], kz._quote(t["antwort"], t["basis"])),
                ("Gespräch", t["gespraech"], kz._quote(t["gespraech"], t["antwort"])),
                ("Zusage", t["zusage"], t["quote_zusage"])]
    trichter = "".join(
        (f'<div class="tp">{p(q)}</div>' if q is not None or i else "")
        + f'<div class="ts"><b>{n}</b><span>{l}</span></div>' for i, (l, n, q) in enumerate(schritte))

    gr = a["gruppen"]
    reihen = [("Nach Art", "art"), ("Nach Anschreiben", "anschreiben"), ("Nach Referral", "referral"),
              ("Nach Review", "review"), ("Nach Firmengröße", "groesse"), ("Nach Rank-Band", "band")]
    blocks = []
    alle_q = [g["quote_gespraech"] for f in [r[1] for r in reihen] + ["monat"] for g in kz.vergleichbar(gr[f])]
    hoechst = max(alle_q + [0.01])

    def balken(titel, liste, feld):
        z = "".join(f'<div class="vr"><span class="vl">{esc(kz.wert_name(feld, g["wert"]))}</span>'
                    f'<span class="vt"><span class="vf" style="width:{max(2, 100 * g["quote_gespraech"] / hoechst):.0f}%"></span></span>'
                    f'<span class="vn">{p(g["quote_gespraech"])}</span></div>' for g in liste)
        return f'<div class="vb"><h4>{esc(titel)}</h4>{z}</div>'

    for titel, f in reihen:
        v = kz.vergleichbar(gr[f])
        if len(v) >= 2:
            blocks.append(balken(titel, v, f))
    monate = kz.vergleichbar(gr["monat"])[:6]
    if len(monate) >= 2:
        blocks.append(balken("Nach Monat", monate, "monat"))
    vergleich = ("".join(blocks) if blocks else
                 '<p class="leise">Für einen Vergleich braucht es mindestens zwei Gruppen mit je 5 auswertbaren Bewerbungen.</p>')

    z = []
    for titel, f in [("Referral", "referral"), ("Art", "art"), ("Anschreiben", "anschreiben"), ("Review", "review"),
                     ("Größe", "groesse"), ("Rank-Band", "band"), ("Monat", "monat")]:
        if not gr[f]:
            continue
        z.append(f'<tr class="gk"><th colspan="5">{titel}</th></tr>')
        for x in (gr[f][:6] if f == "monat" else gr[f]):
            k = ' class="klein"' if x["hinweis"] else ""
            z.append(f'<tr{k}><td class="w">{esc(kz.wert_name(f, x["wert"]))}</td><td>{x["gesendet"]}</td>'
                     f'<td>{x["basis"]}</td><td>{p(x["quote_antwort"])}</td><td>{p(x["quote_gespraech"])}</td></tr>')
    tabelle = ('<div class="kv"><table><thead><tr><th class="w">Gruppe</th><th>Gesendet</th><th>Basis</th>'
               f'<th>Antwort</th><th>Gespräch</th></tr></thead><tbody>{"".join(z)}</tbody></table></div>')

    return (f'<section class="kz"><h2>Kennzahlen</h2><div class="card kc">'
            f'<div class="kks">{karten}</div>'
            f'<div class="kb"><h3>Was auffällt</h3><ul class="ke">{punkte}</ul></div>'
            f'<div class="kb"><h3>Vom Absenden bis zur Zusage</h3><div class="tr">{trichter}</div></div>'
            f'<div class="kb"><h3>Gesprächsquote im Vergleich</h3><div class="vg">{vergleich}</div></div>'
            f'<details class="kd"><summary>Alle Zahlen</summary>{tabelle}'
            f'<p class="leise">Quoten zählen nur Bewerbungen mit Antwort oder älter als {kz.REIF_TAGE} Tage (Basis). '
            f'Gruppen mit weniger als {kz.MINDEST} davon bekommen keine Quote. Die Zahlen zeigen Zusammenhänge, keine Ursachen.</p>'
            f'</details></div></section>')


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
.kz h2 {{ margin-bottom:12px; }}
.kc {{ padding:clamp(16px, 3vw, 28px); margin-bottom:36px; }}
.kc h3 {{ font-size:15px; font-weight:600; margin:0 0 12px; }}
.kks {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 170px), 1fr)); gap:12px; }}
.kk {{ background:var(--bg); border:1px solid var(--line); border-radius:14px; padding:16px 18px; min-width:0; }}
.kl {{ font-size:13px; color:var(--muted); }}
.kw {{ font:600 30px/1.15 -apple-system, "SF Pro Display", sans-serif; letter-spacing:-.02em; margin:6px 0 4px; }}
.ku {{ font-size:12px; color:var(--muted); }}
.kb {{ border-top:1px solid var(--line); margin-top:24px; padding-top:20px; }}
.ke {{ list-style:none; margin:0; padding:0; }}
.ke li {{ display:flex; gap:10px; font-size:15px; line-height:1.5; padding:6px 0; }}
.ke .ki {{ color:var(--open); font-weight:600; flex:none; }}
.leise, .ke li.leise {{ color:var(--muted); font-size:13px; }}
.tr {{ display:flex; align-items:center; gap:8px; flex-wrap:wrap; }}
.ts {{ flex:1 1 90px; text-align:center; background:var(--open-bg); color:var(--open); border-radius:12px; padding:12px 8px; }}
.ts b {{ display:block; font-size:24px; font-weight:600; }} .ts span {{ font-size:12px; }}
.tp {{ flex:none; font-size:12px; color:var(--muted); text-align:center; min-width:44px; }}
.tp::before {{ content:"→"; display:block; font-size:16px; color:var(--line); color:#c7c7cc; }}
.vg {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap:20px 40px; }}
.vb h4 {{ font-size:13px; font-weight:500; color:var(--muted); margin:0 0 8px; }}
.vr {{ display:grid; grid-template-columns:minmax(0, 130px) minmax(0, 1fr) 44px; gap:10px; align-items:center; margin:7px 0; font-size:14px; }}
.vl {{ overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.vt {{ background:var(--plan-bg); border-radius:6px; height:12px; overflow:hidden; }}
.vf {{ display:block; height:100%; background:var(--open); border-radius:6px; }}
.vn {{ text-align:right; font-variant-numeric:tabular-nums; color:var(--muted); }}
details.kd {{ border-top:1px solid var(--line); margin-top:24px; padding-top:16px; }}
details.kd summary {{ cursor:pointer; color:var(--open); font-size:14px; }}
details.kd[open] summary {{ margin-bottom:12px; }}
.kv {{ overflow-x:auto; border:1px solid var(--line); border-radius:12px; margin-bottom:12px; max-width:760px; }}
.kv table {{ font-size:13px; }}
.kv th, .kv td {{ padding:7px 12px; white-space:nowrap; text-align:right; font-variant-numeric:tabular-nums; border-bottom:1px solid var(--line); }}
.kv thead th {{ font-size:12px; }}
.kv .w {{ text-align:left; width:40%; }}
.kv tr.gk th {{ text-align:left; color:var(--fg); font-weight:600; background:var(--bg); }}
.kv tr.klein td {{ color:var(--muted); }}
.kv tbody tr:last-child td {{ border-bottom:none; }}
@media (max-width:520px) {{
  .wrap {{ padding:28px 14px 48px; }}
  .kv th, .kv td {{ padding:6px 6px; font-size:12px; }}
  .kv .w {{ width:auto; white-space:normal; overflow-wrap:anywhere; }}
  .tp {{ min-width:32px; }}
  .vr {{ grid-template-columns:minmax(0, 100px) minmax(0, 1fr) 40px; }}
}}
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
