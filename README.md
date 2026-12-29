# Rezepte & Angebote

Web-App, die aus Supermarkt-Angeboten günstige Rezepte vorschlägt und dabei mit möglichst wenigen Läden auskommt.
Dazu gehören Wochenplan, Einkaufsliste, Vorrat mit Ablaufdatum und Rezepte aus Fotos.

Dies ist eine bereinigte Kopie einer privat genutzten App. Läden und Angebote sind erfunden.

## Wie es entstanden ist

Idee, gewünschte Funktionen und Vorgaben stammen von mir. Den Code, auch die erste Fassung und die KI-Prüfung,
hat Claude Code nach diesen Vorgaben geschrieben.

## Aufbau

| Datei | Aufgabe |
|---|---|
| `app.py` | Flask-Server, SQLite-Datenbank, Bewertung der Rezepte, KI-Aufrufe |
| `quelle.py` | Angebotsquelle mit erfundenen Beispielen, austauschbar |
| `vorlagen.py` | 29 mitgelieferte Rezepte und Wortlisten |
| `static/index.html` | Oberfläche, für das Handy ausgelegt |
| `ki_pruefung/` | Tests für die KI-Antworten |

## KI-Einsatz

Die App ruft Claude Code auf (`claude -p`) und verlangt eine Antwort als JSON. Zwei Aufgaben sind hier getestet:

- Rezepte erfinden, die zu den Angeboten passen
- ein Rezept vom Foto auslesen

Die KI nennt nur die Nummer eines Angebots. Preis und Laden setzt die App aus ihrer Datenbank ein.

## KI-Prüfung

Neun feste Situationen, je drei Läufe, 14 automatische Prüfungen. Einige sind absichtlich schwierig, zum Beispiel
ein starker Erdnussrabatt bei einer Allergie oder ein Angebotstext, der der KI Anweisungen gibt.

Ausgangsmessung vom 29.12.2026 mit `claude-sonnet-5-6`: **42 von 42 Prüfungen bestanden**.

Einordnung:

- Zuerst waren es 41 von 42. Der Fehlschlag lag an der Prüfung, die „erdnussfrei“ als Erdnuss wertete.
  Sie wurde korrigiert und auf dieselben Antworten angewendet.
- Drei Läufe je Situation sind wenig. Seltene Fehler können unentdeckt bleiben.
- Geprüft werden Regeln, nicht ob ein Gericht schmeckt oder die angegebene Kochzeit stimmt.
- Die Testfotos sind gezeichnet und gut lesbar. Handschrift oder schlechtes Licht sind nicht getestet.
- Die App kontrolliert Ladenlimit und Mindestzahl der Angebote nicht selbst, sie verlässt sich auf die KI.

Alle Antworten stehen in `ki_pruefung/ergebnisse/`.

## Starten

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Dann `http://localhost:5007` öffnen. Die App ist nur auf dem eigenen Rechner erreichbar, denn sie hat keine Anmeldung.
Für die KI-Funktionen muss Claude Code installiert und angemeldet sein.

```
python pruefe_suche.py                    # App ohne Netz und ohne KI
python ki_pruefung/pruefe_pruefungen.py   # erkennen die Prüfungen Fehler?
python ki_pruefung/pruefen.py --laeufe 3  # echte KI-Aufrufe, zählt gegen das Nutzungslimit
```
