# holidays

Deutsche Feiertage als iCalendar-Abos (`.ics`): gesetzliche, katholische und inoffizielle Feiertage für alle 16 Bundesländer und bundesweit. Dazu ein Kalender mit Nerd- und Scherztagen.

**→ [Kalender auswählen und abonnieren](https://skroczek.github.io/holidays/)**

## Abonnieren

Auf der Webseite beim gewünschten Kalender auf „In Kalender-App abonnieren“ klicken. Falls das nicht klappt (z. B. bei Google Kalender im Browser), den Link kopieren und in der App als **Abo** per URL hinzufügen. Wer die Datei stattdessen importiert, bekommt spätere Änderungen nicht mit.

## Hinweise

- **Ohne Gewähr:** keine Garantie für Richtigkeit, Vollständigkeit oder Verfügbarkeit. Verbindlich sind die Feiertagsgesetze der Länder.
- **Regionale Feiertage:** Mariä Himmelfahrt (Bayern) und Fronleichnam (Sachsen, Thüringen) sind nur in bestimmten Gemeinden gesetzlich, das Friedensfest nur in Augsburg. Sie stehen deshalb nicht in den Kalendern „Gesetzliche Feiertage“ dieser Länder, sondern in eigenen.
- **Inoffizielle Kalender** enthalten Tage wie Muttertag, Advent oder Silvester. Diese sind nicht automatisch arbeitsfrei.
- **Zeitraum:** drei Jahre zurück bis fünf Jahre voraus. Die Kalender werden jedes Jahr am 1. Januar und bei jeder Änderung am Projekt neu erzeugt.

## Entwicklung

Benötigt werden Python 3.11+ und Node.js 24.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/generate_ical.py   # erzeugt die Kalender, vor dem Frontend nötig

npm ci
npm run dev
```

- `data/ical.yaml`: Liste der Kalender mit Region und Kategorien (`public`, `catholic`, `protestant`, `unofficial`, `augsburg`, `fun`)
- `scripts/holidays_print.py`: inoffizielle Feiertage, Scherztage und Erzeugung der `.ics`-Dateien
- `src/`, `index.html`: Webseite

Veröffentlichte Dateinamen in `data/ical.yaml` bitte nicht ändern, sonst brechen bestehende Abos.

Jeder Push auf `main` veröffentlicht die Seite über GitHub Actions. GitHub kann den jährlichen Lauf abschalten, wenn im Repo 60 Tage nichts passiert. Dann den Workflow unter „Actions“ wieder aktivieren und von Hand starten.

## Mitmachen

Fehler gefunden oder ein Feiertag fehlt? Gerne ein [Issue](https://github.com/skroczek/holidays/issues) oder einen Pull Request erstellen.

Die gesetzlichen Feiertage stammen aus der Python-Bibliothek [holidays](https://github.com/vacanza/holidays).

## Lizenz

[MIT](LICENSE)
