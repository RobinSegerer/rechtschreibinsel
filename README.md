# Rechtschreibinsel

Eine kleine Rechtschreib-App für Kinder. Schweizer Rechtschreibung (ss statt ß), vier grob nach Schwierigkeit gestufte Wortpools, 30 Aufgaben pro Runde. Bei richtigen Antworten wird jeweils ein neues Element der Insel sichtbar. Falsche Antworten werden direkt korrigiert; es gehen keine gesammelten Elemente verloren. Am Schluss gibt es eine Übersicht der Fehler. Kein Zeitlimit, keine Anmeldung, kein API-Key.

## Sofort im Browser (ohne Python)

`Rechtschreibinsel.html` öffnen (bei Bedarf zuerst lokal speichern). Die Datei enthält den gesamten Aufgabenpool und die Vektorgrafik und funktioniert ohne Internet. Der Browser merkt sich nach Möglichkeit die verwendeten Aufgaben im lokalen Speicher; bei deaktiviertem lokalen Speicher nur für die aktuelle Seite. Zum Zurücksetzen die lokalen Websitedaten löschen. Es werden keine personenbezogenen Daten erhoben und keine Daten an Dritte übertragen.

## Streamlit lokal

Python 3.10+ empfohlen. Im entpackten Projektordner:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Alternativ auf Streamlit Community Cloud: diesen Ordner in ein GitHub-Repository laden, eine App anlegen und `app.py` als Entry Point wählen. Die App selbst benötigt keine Secrets. In Streamlit bleibt der Fortschritt im Sitzungsspeicher (nicht dauerhaft über Browser-Neustarts hinweg). Der Webserver bzw. Hosting-Anbieter kann eigene technische Zugriffsprotokolle führen.

## Aufgaben bearbeiten

`aufgaben.txt` ist eine UTF-8-Textdatei. Mit `@1|Doppelkonsonanten` wird ein Block mit Stufe und Kategorie eröffnet. Darunter stehen die Aufgaben:

```
Sonne|Sone|Sonnee
seit|seid|seitt|Wir wohnen ___ einem Jahr hier.
```

Die erste Variante ist richtig, die weiteren sind falsch. Wenn nur eine falsche Variante vorhanden ist, bleibt die dritte Spalte leer. Eine optionale vierte Spalte enthält einen Satz mit genau einer Lücke `___`. Die Engine entfernt sehr offensichtliche Distraktoren (Leerzeichen, drei identische Buchstaben in Folge) und identische Aufgaben. Leichte Aufgaben zeigen zwei, schwerere zwei bis drei Optionen. Die richtige Antwortposition wird zufällig gewählt. Nach Pool-Erschöpfung werden ältere Aufgaben wieder zugelassen. Die Aufgaben sind selbst erstellt, nicht normiert oder professionell lektoriert. Die Schwierigkeitsstufen sind didaktische Annäherungen, keine empirische Kalibrierung.

Die HTML-Version nach Änderungen mit `python build_html.py` neu erzeugen. Der Aufgabenpool kann lokal erweitert werden. Ein LLM ist absichtlich nicht nötig: Die korrekte Schreibweise soll nicht von einer Live-Generierung abhängen.

## Dateien
- `app.py`: Streamlit-Oberfläche
- `engine.py`: Aufgabenpool, Rundenauswahl und Auswertung
- `aufgaben.txt`: Korpus
- `insel.svg`: Insel mit 30 separat einblendbaren Elementen
- `build_html.py`: Generator der eigenständigen HTML-App
- `Rechtschreibinsel.html`: Offline-App
- `test_engine.py`: Tests der Spiellogik

Tests ohne Streamlit: `python -m unittest test_engine.py`.

## GitHub Pages (optional)
Unter Settings → Pages den Branch `main` und `/ (root)` auswählen. `index.html` enthält dieselbe eigenständige Browser-Version.

## Fehler wiederholen
Falsch beantwortete Aufgaben werden in die nächste 30er-Runde übernommen, auch bei einem Stufenwechsel. Richtige Antworten entfernen sie aus der Fehlerliste. Die übrigen Plätze werden möglichst mit neuen Aufgaben gefüllt. Die HTML-Version speichert die Fehlerliste lokal im Browser, die Streamlit-Version innerhalb der laufenden Sitzung.

## Korpusrevision
Siehe [Korpusrevision](KORPUS_REVISION.md). Die optionale fünfte Spalte in `aufgaben.txt` überschreibt die Kategorie eines einzelnen Items, ohne dessen ID zu verändern. Zwei Optionen sind bei gezielten Kontrasten bewusst zulässig.

## Erweiterung auf 978 Aufgaben
`aufgaben_erweiterung.json` enthält 500 zusätzliche Aufgaben mit stabilen IDs. Stufen: Entdecker 204, Abenteurer 388, Wortprofi 126, Wortprofi Plus 260. Siehe [Änderungsprotokoll](ERWEITERUNG_REVIEW.md). Beide Browser-Dateien enthalten den vollständigen Pool.
