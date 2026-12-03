---
name: upskill
description: Verwenden, wenn die Person wissen will, welche Fähigkeiten in ihren Anzeigen immer wieder fehlen, was sie als Nächstes lernen soll, oder einen Lernplan mit Nachweis (GitHub-Projekt, Zertifikat) möchte.
---

# Upskill aus echten Anzeigen

Das Werkzeug zählt, der Agent plant. Hintergrund und kostenlose Quellen in `docs/dach_bewerbungsprozess.md` Abschnitt 7.

## 1. Lage holen
`python3 tools/upskill.py --json` ausführen und nur diese Ausgabe lesen, keine Anzeigen einzeln öffnen. Unter 5 Anzeigen sagen, dass die Aussage dünn ist, und trotzdem weitermachen. `stand` bedeutet
- `fehlt (bekannt)` steht im Profil unter „Nicht vorhanden“
- `teilweise` Grundlage da, Teil fehlt (Vertiefung, kein Neuanfang)
- `fehlt` kommt im Profil nicht vor. Vor der Planung kurz in `profil.md` prüfen, ob es nur anders heißt (dann kein Planpunkt, sondern Hinweis auf das Synonym für `begriffe.lokal.json`)

## 2. Auswählen
3–5 Lücken, nicht mehr. Kriterien in dieser Reihenfolge: hohes Gewicht, passt zu `rank.richtung` in `einstellungen.json`, neben 20 h Werkstudent in 2–6 Wochen machbar, baut auf Vorhandenem auf. Pro Wahl ein Satz Begründung. Was nicht gewählt wird, in einer Zeile mit Grund.

## 3. Planpunkt schreiben
Pro Lücke
- **Warum** Zahl der Anzeigen und 2–3 Firmen aus der Ausgabe
- **Nachweis** bevorzugt kleines öffentliches GitHub-Projekt mit README, das an ein vorhandenes Projekt aus dem Profil anknüpft. Sonst Hersteller-Zertifikat. Kurs-Teilnahmebestätigungen nur als Notlösung
- **Aufwand** Stunden gesamt und pro Woche
- **Quelle** kostenlos, aus Abschnitt 7 oder vergleichbar. Link vorher prüfen (mit `"agy": true` über `tools/agy.sh frei`, sonst Websuche), mit Prüfdatum
- **Bis dahin** ein ehrlicher Satz für Anschreiben und Gespräch, ohne Übertreibung („Mit Power BI habe ich noch nicht gearbeitet, Excel-Auswertungen kenne ich aus …“)

Regeln für alle Texte wie immer, nur Fakten aus `profil.md`, natürlich, keine Doppelpunkte in Sätzen.

## 4. Ablegen und zeigen
- Ist `upskill.md` im Datenordner schon da, zuerst nach `upskill_alt/<datum>.md` verschieben, dann neu schreiben. Kopf mit Datum, Zahl der Anzeigen, Liste der Planpunkte.
- Der Person 2–3 Zeilen zeigen (gewählte Lücken, erster Schritt, Pfad).
- Begriffe, die beim Lesen von Anzeigen auffallen und im Wortschatz fehlen, als Vorschlag für `begriffe.lokal.json` nennen. Nur mit Zustimmung eintragen.

## 5. Erledigt
Meldet die Person einen Punkt als fertig, nach dem Beleg fragen (Repo-Link, Zertifikat). Mit Zustimmung in `profil.md` eintragen (Skills oder Projekte, ehrliches Niveau) und aus der Zeile „Nicht vorhanden“ nehmen. Ohne Beleg nichts eintragen.
