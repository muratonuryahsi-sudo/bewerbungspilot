---
name: nachfassen
description: Verwenden, wenn die Person bei stillen Bewerbungen nachfragen will, alte Bewerbungen ohne Antwort aufräumen möchte, eine Absage/Zusage mit Feedback festhalten will oder fragt, wo sie nachhaken sollte.
---

# Nachfassen, Abhaken, Ergebnis

Fristen und Regeln stehen in `docs/dach_bewerbungsprozess.md` Abschnitt 4. Das Werkzeug rechnet, der Agent schreibt Texte und fragt nach.

## 1. Lage holen
`python3 tools/nachfassen.py` zeigt zwei Tabellen („Nachfrage fällig“, „Abhaken vorschlagen“) und übersprungene Einträge. Tabellen so zeigen, ohne Kommentar zu jeder Zeile. Übersprungene mit fehlendem Termin kurz nennen und nach dem Gesprächsdatum fragen.

## 2. Nachfragen
- Die Person wählt Nummern. Nur für diese Entwürfe schreiben.
- Pro Eintrag 60–120 Wörter, Sprache der Bewerbung, Anrede wie im Anschreiben (Sie/Du, Name).
  - ein Satz Interesse an genau dieser Stelle (Titel, Kennziffer falls vorhanden)
  - ein konkreter Bezug aus dem eingereichten Anschreiben oder CV (`anschreiben_spec.json` im Ordner der Bewerbung, sonst nur Firma und Stelle)
  - eine höfliche Frage zum Stand oder Zeitplan
- Betreff wie die Bewerbung mit „Nachfrage“ davor. Antwort im selben Mailverlauf oder an die Kontaktadresse der Anzeige.
- Portal ohne Kontaktperson oder Adresse → sagen, dass Nachfassen dort meist nicht geht, und den Eintrag überspringen.
- Keine neuen Behauptungen, keine Floskeln wie „wollte nur mal nachfragen“, keine Doppelpunkte in Sätzen, kein Druck.
- Die Person sendet selbst. Sagt sie „gesendet“ → `python3 tools/track.py note "<firma>" "<stelle-teil>" "nachgefasst JJJJ-MM-TT"`. Nie `set` mit Notiz benutzen, das ersetzt die alte Notiz.

## 3. Abhaken
- Liste der Kandidaten mit Nummern zeigen und fragen: alle, Auswahl oder überspringen. Ohne klare Antwort nichts ändern.
- Pro bestätigtem Eintrag
  - `python3 tools/track.py set "<firma>" "<stelle-teil>" "keine Antwort"`
  - `python3 tools/track.py note "<firma>" "<stelle-teil>" "abgehakt nach N Tagen still (JJJJ-MM-TT)"`
- Danach in einer Zeile sagen, wie viele abgehakt wurden.

## Kennzahlen
Nach dem Abhaken einmal `python3 tools/kennzahlen.py --tage 90`. Die zwei auffälligsten Zahlen in einer Zeile nennen (z. B. Antwortquote, Gesprächsquote mit und ohne Referral), nur aus Gruppen mit Quote, nie aus „zu wenig Daten“. Als Zusammenhang formulieren, nicht als Ursache.

## 4. Ergebnis festhalten
- Absage, Zusage, Einladung → Status mit `track.py set` ohne Notiz-Argument, dann Details mit `note`.
- Feedback wörtlich, so wie die Person es erzählt: `note ... "Feedback: …"`. Nichts deuten oder ergänzen.
- Neue Fakten über die Person (Tool, Zahl, Projekt) nur mit Zustimmung in `profil.md`.
- Einladung zum Gespräch → `track.py feld "<firma>" "<stelle-teil>" termin JJJJ-MM-TT` und Skill `interview` anbieten.
- Kleine Firma oder Startup → `track.py feld ... groesse kmu` bzw. `startup`, sonst gilt konzern.

## Regeln
- Nichts senden, nichts ohne Bestätigung ändern.
- Pro Phase höchstens eine Nachfrage. Das Werkzeug schlägt keine zweite vor.
- Kurz bleiben, Status in einer Zeile.
