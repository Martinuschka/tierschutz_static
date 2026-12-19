# Tierschutz im Kiez e.V. – statische Webseite

Statische Neuauflage von <https://tierschutz-im-kiez.de> (vorher WordPress mit Avada).
Reines HTML, CSS und etwas JavaScript. Kein Build-Schritt für den Betrieb, keine Cookies,
keine externen Dienste: Schriften und Bilder liegen lokal im Repo.

## Inhalt

| Pfad | Zweck |
| --- | --- |
| `index.html`, `*/index.html` | Alle Seiten, die URLs entsprechen der WordPress-Seite (`/adoption/`, `/kontakt/`, …) |
| `404.html` | Fehlerseite |
| `assets/css`, `assets/js` | Design und Navigation |
| `assets/img` | Logo und alle Fotos aus dem Original, in mehreren Größen |
| `assets/fonts` | Bricolage Grotesque und Figtree (lokal eingebunden, kein Google-Fonts-Aufruf) |
| `assets/pdf` | Satzung und Beitragsordnung |
| `tools/` | Generator (`build.py`) und die aus WordPress übernommenen Texte |

## Seiten neu erzeugen

Die HTML-Dateien werden von `tools/build.py` erzeugt. Texte ändern: in `tools/build.py`
anpassen, dann im Repo-Root ausführen:

```bash
python3 -m pip install beautifulsoup4   # einmalig
python3 tools/build.py
```

Für GitHub Pages ohne eigene Domain (Adresse `…github.io/tierschutz_static/`) wird die
404-Seite mit dem Unterpfad gebaut: `SITE_BASE=/tierschutz_static/ python3 tools/build.py`.

## Lokal ansehen

```bash
python3 -m http.server 8000
```

Dann <http://localhost:8000> öffnen.

## Noch zu erledigen (nicht im WordPress-Export enthalten)

- Die **Datenschutzerklärung** ist unverändert aus WordPress übernommen. Sie nennt noch
  Cookie-Banner, Matomo, Kommentarfunktion, Google Drive und Kontaktformular. Diese
  Dienste gibt es auf der statischen Seite nicht mehr. Der Text sollte angepasst werden.
- Fünf Seiten waren im WordPress-Export leer (Patenschaften, Sachspenden, Ehrenamtlich helfen,
  Pflegestelle, Kooperation). Ihre Texte wurden aus den vorhandenen Inhalten der Seiten
  „Mitmachen“ und FAQ zusammengestellt.
- Das Kontaktformular und die Kommentarfunktion gibt es nicht mehr. Kontakt läuft über E-Mail.
- News-Beiträge gibt es auf der statischen Seite nicht mehr.
