---
name: interview
description: Verwenden, wenn die Person ein Vorstellungsgespräch (Interview, Teams-Gespräch, Fachgespräch, Kennenlernen) zu einer eingetragenen Bewerbung vorbereiten oder ein Probegespräch üben möchte, oder wenn eine Einladung zum Gespräch kommt.
---

# Interview-Vorbereitung

Ziel ist ein Paket, das zu dem passt, was die Firma gelesen hat (Anzeige, Anschreiben, CV), plus ein Probegespräch im Chat. Grundlage für DACH-Praxis ist `docs/dach_bewerbungsprozess.md`.

## 1. Kontext holen
- Ohne konkrete Stelle: `python3 tools/interview.py` listet Bewerbungen mit Status „Gespräch“. Fehlt die Stelle dort, zuerst Tracker mit `track.py set ... Gespräch` aktualisieren.
- `python3 tools/interview.py <ordner> [--stufe erstgespraech|fachgespraech|finale]` schreibt `bewerbungen/<ordner>/interview/kontext.md`. Nur diese Datei lesen, dazu einmal `docs/dach_bewerbungsprozess.md`. Keine anderen Dateien der Bewerbung einzeln öffnen.
- Abschnitt „Fehlende Teile“ beachten. Fehlt das Anschreiben, nicht raten, sondern sagen, dass nur Anzeige und Profil die Grundlage sind.

## 2. Nur fragen, was fehlt
Termin (Datum, Uhrzeit, Dauer), Format (Teams, Telefon, vor Ort), Gesprächspartner mit Rolle, Stufe, Sie oder Du. Was in der Tracker-Notiz oder der Einladung steht, nicht erneut fragen. Eine Frage pro Nachricht, alles Fehlende zusammen.

## 3. Kurze Firmenrecherche
2–3 aktuelle, belegte Fakten als Gesprächsanker (Produkt, Strategie, Team). Mit `"agy": true` über `tools/agy.sh frei`, sonst selbst per Websuche. Jeder Fakt mit Quelle und Datum im Paket. Unbelegtes weglassen. Gesprächspartner nur mit öffentlicher beruflicher Info, nichts darüber hinaus.

## 4. Paket schreiben
Datei `bewerbungen/<ordner>/interview/vorbereitung_<stufe>.md`, Sprache des Gesprächs (Sprache der Anzeige). Abschnitte:

1. **Kopf** – Termin, Format, Personen, Anrede (Sie/Du), Stufe.
2. **Selbstpräsentation** – etwa 2 Minuten gesprochen, „Ich bin – ich kann – ich will“. Als Stichpunkte zum freien Sprechen, nicht als Vorlesetext.
3. **Wahrscheinliche Fragen** mit Stichpunkt-Antworten, in dieser Reihenfolge:
   - Rahmen (Stunden, Prüfungsphasen, Semesterferien, Start, Kündigungsfrist, Studienende und Pläne danach, Ort/Hybrid)
   - Motivation (warum diese Firma, diese Stelle, mit den Ankern aus Schritt 3)
   - Fachlich, Anforderung für Anforderung aus der Anzeige
   - Lücken: für jede Muss- oder Kann-Anforderung, die das Profil nicht abdeckt, eine Brücke „ehrlich benennen → nächste echte Erfahrung → konkreter Lernweg“
   - Frühere Stufen: was dort offen blieb, kommt wieder
4. **STAR-Zuordnung** – vorhandene Beispiele aus `star.md` den Fragen zuordnen. Fehlt ein passendes, ein neues nur aus Profilfakten bauen und als „neu“ markieren.
5. **Konsistenz** – was Anschreiben und CV behaupten (Zahlen, Tools, Projekte). Jede Aussage dort muss vertieft erklärbar sein, im Gespräch nichts behaupten, was dort nicht steht.
6. **Interne Bewerbung** – nur wenn die Firma im Tracker „intern“ enthält. Wechselmotivation positiv, keine Kritik am jetzigen Team, wann die eigene Führungskraft informiert wird, Vorteil kurze Einarbeitung.
7. **Gehalt** – Bruttostundenlohn. Untergrenze eigener aktueller Lohn (falls im Profil), Anker Marktmedian aus „Veränderliche Fakten“. Ist der Stand dort älter als 6 Monate, vorher prüfen.
8. **Gegenfragen** – 4–6, passend zur Stufe, keine, die die Website schon beantwortet.
9. **Logistik** – Link/Ort, Technik-Check 5 Minuten vorher, Unterlagen griffbereit.
10. **Dankesmail-Entwurf** – 3–5 Sätze, ein konkreter Bezug zum Gespräch, keine Statusfrage, senden innerhalb von 24–48 Stunden im selben Mailverlauf. Nur Entwurf, die Person sendet selbst.

Regeln für alle Texte: nur Fakten aus Profil und eingereichten Unterlagen, keine erfundene Erfahrung, natürlich und nicht nach KI klingend, keine Doppelpunkte in Sätzen, Verfügbarkeit genau wie im Profil.

## 5. Zeigen und üben
- Der Person 2–3 Zeilen zeigen (Schwerpunkte, größte Lücke und Brücke, Gehaltsanker) und den Pfad zum Paket.
- Probegespräch anbieten. Ablauf: Begrüßung und Selbstpräsentation, 2–3 Fachfragen aus der Anzeige, 1–2 Verhaltensfragen (STAR), eine schwierige Frage (Lücke oder Wechselgrund), am Ende Gegenfragen der Person.
- Immer nur eine Frage pro Nachricht. Nach jeder Antwort kurz was gut war, was schärfer werden kann, welches STAR-Beispiel besser gepasst hätte. Im Ton der Person bleiben, nicht zu einem Ideal umschreiben.

## 6. Abschluss
- Neue Fakten, die im Gespräch auftauchen (Zahl, Tool, Projekt), mit Zustimmung in `profil.md` eintragen. Nur im Paket wären sie später „unbelegt“.
- Neue STAR-Beispiele mit Zustimmung in `star.md` (Datenordner) anhängen. Format je Beispiel `## Titel`, Zeile `Passt zu: …`, dann S, T, A, R als Stichpunkte.
- Nach dem Gespräch Tracker-Notiz mit `track.py set` ergänzen (Eindruck, nächste Schritte, Frist). Für die nächste Stufe `interview.py <ordner> --stufe <neu>` erneut ausführen.
