# Wetter-App — Arbeitsregeln

## Versionierung (bei JEDER Aenderung)

Die App traegt ihre Version an genau einer Stelle in `index.html`:

```html
<span class="ver">v3.30</span>
```

Bei jeder Aenderung, die gepusht wird:

1. **Minor-Nummer um 1 erhoehen** (`v3.30` -> `v3.31`).
2. **`index.html` bleibt die aktive Datei** — sie wird bearbeitet, nicht umbenannt.
3. **Zusaetzlich eine Kopie mit Versionsnummer ablegen**, Schema
   `wetter-giessen-v<major>_<minor>.html`, also `wetter-giessen-v3_31.html`.
   Inhalt identisch zu `index.html` (`cp index.html wetter-giessen-v3_31.html`).
4. Beide Dateien im selben Commit.

### Zwei Fallstricke

- **Minor immer zweistellig schreiben** (`v3.30`, nicht `v3.3`). Die
  Update-Pruefung rechnet `major*1000 + minor`: `v3.3` ergibt 3003 und liegt
  damit *unter* `v3.29` (3029) — der Update-Hinweis bliebe aus.
- Nach `.99` auf die naechste Major wechseln (`v3.99` -> `v4.00`).

### version.json braucht keine Pflege

`checkUpdate()` fragt `version.json` (rund 20 Bytes) statt der ganzen
`index.html` (251 KB gzip, Stand v4.69; frueher 174 KB) - die App prueft alle
zehn Minuten, das waeren sonst rund 35 MB am Tag. Die Datei schreibt der Workflow `version.yml` bei jedem
Push auf `main`, der `index.html` anfasst. Nicht von Hand aendern; wenn sie
fehlt oder veraltet ist, faellt die App auf den alten Weg zurueck und liest
die Versionsnummer aus der Seite selbst.

Der Workflow committet `version.json` auf `main`. Vor dem naechsten
`main`-Push also `git fetch origin main` - wie bei RADOLAN.

### Wozu die Kopie

`checkUpdate()` in `index.html` laedt die eigene URL neu und vergleicht die
Versionsnummer; steht online eine hoehere, erscheint der Balken „Neue Version
verfuegbar". Die Versionsdateien sind das Archiv daneben — eine alte Fassung
laesst sich direkt im Browser oeffnen, ohne Git.

## Veroeffentlichen (immer sofort)

GitHub Pages liefert den Branch `main` aus. Eine fertige Version wird
**sofort** veroeffentlicht, ohne Rueckfrage:

1. Auf dem Arbeitsbranch committen und pushen.
2. Nach `main` mergen (`git merge --no-ff`), `main` pushen.
3. Pruefen, dass die Live-URL die neue Versionsnummer liefert:
   `curl -s https://luperttrading-lab.github.io/wetter/ | grep -o 'class="ver">v[0-9.]*'`
   (Pages braucht 1-2 Minuten).

Die Versionierung oben gilt fuer Aenderungen an `index.html`. Reine
Pipeline- oder Doku-Aenderungen (Python-Skripte, Workflows, diese Datei)
brauchen keine neue Versionsnummer.

## Im Chat immer die Version nennen

Jede Antwort, die eine Aenderung abschliesst, endet mit der Versionsnummer,
die gerade live ist - sonst ist unklar, ob das Beschriebene schon beim Nutzer
angekommen ist. Sieht der Nutzer eine Aenderung nicht, ist die erste Frage:
welche Fassung hat er geladen? Der Update-Balken nennt die Version, die
ONLINE liegt, nicht die geladene.

## Link ueber der Kostenzeile (Nutzer, 26.10.2026)

Jede Antwort endet mit dem Link zur App, um die es gerade ging, als vorletzte Zeile DIREKT ueber der Kostenzeile -
anklickbar, ohne Codeblock: Wetter-App <https://luperttrading-lab.github.io/wetter/>, Rasen-App
<https://luperttrading-lab.github.io/wetter/rasen/>, bei Testseiten die Seite selbst (z. B.
<https://luperttrading-lab.github.io/wetter/rasentest.html>). Ging es um beide Apps, beide Links in einer Zeile.
Die Versionsnummer steht wie bisher im Text davor.

## Datenpipelines

- RADOLAN, BfS-Achse, BfS-Stationen: Actions committen ihre JSON-Dateien
  auf `main` (kleine Dateien, seltene Laeufe).
- **GitHub-Zeitplaene sind unzuverlaessig** (gemessen: solar10 03.09. 2 von 68
  Terminen; RADOLAN 19./20.10. 6 von 48; UV-Prognose 3-5 h zu spaet). Was
  regelmaessig laufen MUSS, laeuft als SCHLEIFE in einem Job (5,5 h) und
  startet am Ende seinen Nachfolger per workflow_dispatch (`actions: write`,
  concurrency mit cancel-in-progress, Nachfolger nur bei success): so
  `solar10.yml` (seit 05.09.) und `radolan.yml` (seit 20.10., Abruf :07/:37,
  Rueckfall-Cron alle 4 h). Laeufe, die nur einmal am Tag zaehlen, pruefen
  stattdessen ihr Zeitfenster selbst (`uv_prognose.py`).
- **Solar 10-Minuten** (`solar10.py`, alle 15 min, ~60 Stationen): schreibt
  nach Branch `daten` **ohne Historie** (jeder Lauf ersetzt den einzigen
  Commit per force-push). Die App liest
  `https://raw.githubusercontent.com/luperttrading-lab/wetter/daten/solar10/`.
  Nie `daten` nach `main` mergen und nie Daten dieser Pipeline auf `main`
  committen - sonst waechst das Repo um etwa 1 GB im Jahr.

### ICON-D2-RUC-Vergleich (seit 21.10.2026)

Nutzer: "erst messen, dann in die App" - RUC kommt nur in index.html, wenn es
an der Station Giessen/Wettenberg (01639) messbar gewinnt. `ruc.py` (Workflow
`ruc.yml`, Schleife, Abruf stuendlich um :42 UTC; ein RUC-Lauf ist ~37 min
nach der vollen Stunde vollstaendig) holt den neuesten Lauf vom DWD
(`opendata.dwd.de/weather/nwp/v1/m/icon-d2-ruc/p/<VAR>/r/<Lauf>/s/PT0hhH00M.grib2`,
TOT_PREC und T_2M fuer +1..+14 h, ~17 MB je Lauf) und schreibt zum SELBEN
Zeitpunkt die Vergleichsvorhersagen mit: Open-Meteo best_match (= was die App
zeigt) und icon_d2, MOSMIX ueber Bright Sky. Nachholen geht nicht - Open-Meteo
liefert nur den neuesten Lauf. Daten: Branch `ruc-daten` (mit Historie, NICHT
nach main mergen), `ruc/JJJJ-MM-TT.jsonl` je UTC-Tag, `ruc/stand.json`,
`ruc/gitter.json`. FALLE: "r" ist beim DWD das NATIVE ICON-Dreiecksgitter
(542 040 Zellen, CCSDS-gepackt), kein Laenge/Breite-Raster - eccodes noetig,
Zellmitten aus CLAT/CLON; naechste Zelle 0,4 km neben der Station, 16 Zellen
bis 5 km (gespeichert: Zelle, Mittel und Max der 5 km). TOT_PREC ist ab
Laufbeginn aufsummiert -> Stundenwert = Differenz, Stempel = Stundenende.
`ruc_auswertung.py` (einmal je Workflow-Lauf) holt die Stationsmessung von
Bright Sky und schreibt `ruc/auswertung.md` / `.json`: je Vorlauf (Stunden
nach dem Abruf) POD/FAR/CSI ab 0,1 und 0,5 mm/h, Regen-MAE, Temperatur
MAE/Bias - nur auf der GEMEINSAMEN Stichprobe aller Modelle. Dazu ein
Tagesvergleich RUC gegen App mit Vorzeichentest (Stunden sind abhaengig).
Erste Auswertung sinnvoll nach ~2 Wochen mit mehreren Regentagen.

**BEENDET am 10.11.2026 (Nutzer: "RUC-Vergleich beenden").** Endstand `ruc/auswertung.md` vom 10.11. 12:58 UTC, 485
Abrufe, 21 Tage: Tagesvergleich RUC gegen App besser 1, schlechter 3, gleich 17 (Vorzeichentest p = 0,63). Ueber alle
Vorlaeufe 1-13 h (n = 6175, 408 Regenstunden): CSI ab 0,1 mm RUC 0,486 / RUC 5 km 0,499 / App 0,487 / ICON-D2 0,489 /
MOSMIX 0,425; Regen-MAE 0,040 / 0,038 / 0,038 mm; Temperatur-MAE RUC 0,72 gegen App 0,75 Grad. Kein messbarer Gewinn ->
RUC kommt NICHT in die App. `ruc.yml` ist nur noch von Hand startbar (kein Zeitplan, kein Nachfolger), `ruc.py` /
`ruc_auswertung.py` und der Zweig `ruc-daten` bleiben. Nebenbefund: MOSMIX trifft Regen fast immer (POD 0,96), meldet
ihn aber in 57 % der Faelle falsch (FAR) - deckt sich mit dem Rasen-Fall vom 25.10.

## Bright Sky: "sunshine" ist die VORANGEGANGENE Stunde

Der Wert mit Stempel 14:00 beschreibt 13 bis 14 Uhr (ebenso `precipitation`
und `solar`). `cloud_cover` und `icon` dagegen sind Momentanwerte ZUM
Stempel. Wer beides nebeneinander zeigt oder verrechnet, muss den Sonnenwert
eine Stunde zurueckschieben. Das hat zweimal zugeschlagen: v3.32 bei der
UV-Treppe (Treppe eine Stunde versetzt), v4.29 in der Stundenleiste ("60 min
Sonne" neben "bewoelkt"). `sonnenMoeglich(t)` rechnet deshalb ebenfalls die
Stunde VOR t.

## Datenquellen und Lizenzen

Welche Quelle was liefert, was sie heute kostet (nichts) und was bei einer
kommerziellen Nutzung zu klaeren waere, steht in `LIZENZEN.md`. Kurzfassung:
Esri-Satellitenkacheln und Open-Meteo waeren die Knackpunkte, DWD und
Bright Sky sind auch kommerziell frei.

## Knifflige Einstellungen: nicht raten, waehlen lassen

Wenn ein Wert nur am Geraet zu beurteilen ist - Geschwindigkeiten, Abstaende,
Farben, Schwellen -, nicht schaetzen und auch nicht die App mehrfach umbauen.
Zwei Wege, beide haben sich bewaehrt:

1. **Regler in die App**, sichtbar nur dort, wo es gebraucht wird, mit
   Zahlenanzeige und Speicherung im Geraet. Der Nutzer stellt ein, nennt den
   Wert, der wird Voreinstellung. So entstand die Kachelbewegung (v3.97:
   Ausschlag und Dauer, gewaehlt 1,0 Grad / 0,6 s).
2. **Eine eigene HTML-Seite mit mehreren Varianten nebeneinander**, im Repo
   und ueber GitHub Pages erreichbar, zum Vergleichen am Telefon. So entstand
   `wackeltest.html` mit neun Wackelvarianten.

Der Umweg spart am Ende Zeit: Beim Wackeln kosteten fuenf Runden Raten
(v3.89 bis v3.93) mehr als der Regler, der die Frage in einem Zug geklaert hat.
Bei Bewegungen zusaetzlich immer pruefen, ob die Bedienungshilfe "Bewegung
reduzieren" aktiv ist - sie hat monatelang wie ein Programmierfehler ausgesehen
(siehe v3.94).

## Pruefen vor dem Commit

`index.html` ist eine einzelne Datei mit zwei Inline-Scripts. Syntaxcheck:

```bash
python3 - <<'PY'
import io,re
s=io.open('index.html',encoding='utf-8').read()
b=re.findall(r'<script(?![^>]*src=)[^>]*>(.*?)</script>',s,re.S)
io.open('/tmp/app.js','w',encoding='utf-8').write("\n;\n".join(b))
PY
node --check /tmp/app.js
```

## Kostenzeile unter jeder Antwort

Jede Antwort im Chat endet mit einer Kostenzeile. Ablauf, ohne Ausnahme,
auch bei kurzen Antworten:

1. `python3 tools/kosten.py` ausfuehren.
2. Die Ausgabe **woertlich** als letzte Zeile der Antwort setzen.
3. Nichts dahinter, nicht umformatieren, nicht schaetzen.

Die Zeile sieht so aus:

```
<sub>08.09. 19:11 Uhr · Arbeit 4 min · Frage 0,25 · heute 18,85 · ges. 229,16 $</sub>
```

**Nicht in einen Codeblock setzen.** Die Zeile geht roh in die Antwort, sonst
zeigt die App einen Kasten mit sichtbaren `<sub>`-Tags statt der kleinen Zeile -
und genau das ist mit "nicht umformatieren" gemeint. Passiert leicht, weil drei
Backticks im Fliesstext sonst ueberall richtig sind.

Laeuft das Skript nicht (kein Sitzungsprotokoll, anderes Werkzeug), das
offen sagen statt eine Zahl zu erfinden.

### Preisstand

Die Preistabelle wurde am **08.09.2026** gegen
<https://platform.claude.com/docs/en/about-claude/pricing> geprueft. Das Skript
haelt je Modell nur noch **Eingabe- und Ausgabepreis**; die Cachepreise leitet es
aus den dokumentierten Faktoren ab (5 min = 1,25x Eingabe, 1 h = 2x Eingabe,
Lesen = 0,1x Eingabe, bei Fable/Mythos 5.1 = 0,025x). Zwei Zahlen je Modell
statt fuenf, die veralten koennen.

Mitgerechnet werden ausserdem: **Fast Mode** (`speed: "fast"`, nur Opus 5 und
Opus 4.8, doppelter Preis 10/50 $ je Mio.), **US-Datenresidenz**
(`inference_geo: "us"`, Faktor 1,1 auf alles) und **Websuchen**
(0,01 $ je Suche). Alle drei stehen im Protokoll und wurden vorher stillschweigend
mit 0 bzw. dem Standardpreis bewertet.

**Opus 5.5** (seit 29.09.2026 in der Tabelle) hat eigene Preise: 4 / 20 $ je Mio.,
Cache lesen **0,05x** Eingabe. `claude-opus-5` ist auch Praefix von `claude-opus-5-5` -
ohne eigenen Eintrag lief 5.5 zum Opus-5-Preis, bei diesem Nutzungsmuster 50 % zu hoch.
Fast Mode ist deshalb ebenfalls je Modell hinterlegt (Opus 5.5: 8 / 40 $).

**Gegenprobe gegen Claude Code selbst:** Das Protokoll enthaelt gelegentlich Zeilen
`"type": "cost-state"` mit Claude Codes eigener Rechnung (`modelUsage.costUSD`). Mit
unserer Formel auf dieselben Token nachgerechnet: 13,1567765 $ gegen 13,1567765 $ -
identisch auf sieben Stellen. Als Quelle fuer die Zeile taugt `cost-state` nicht: es
wird nur sporadisch geschrieben und zaehlt je Prozess, nach jedem Container-Neustart
von null.

**Unteragenten** (Stand 08.10.2026, mit einem Haiku-Agenten nachgewiesen) schreiben
ein EIGENES Protokoll: `<sitzung>.jsonl` und daneben `<sitzung>/subagents/agent-<id>.jsonl`.
Bis dahin fehlten ihre Kosten in der Zeile vollstaendig. Das Skript liest die Dateien jetzt
mit; ihre `user`-Zeilen (Auftraege des Haupt-Claude) verschieben die Fragegrenze nicht.
`-v` nennt Zahl und Kosten der Unteragenten.

**Haiku 5.5** ist nach Laenge der Anfrage gestaffelt: bis 100.000 Token 0,10 / 0,50 $,
darueber 0,50 / 2,50 $ (`STAFFEL` im Skript). **Sonnet 5.5** liest den Cache seit Oktober
zu 0,05x (0,10 $/M), am 29.09. stand dort noch 0,1x.

Modell-IDs werden per **laengstem Praefix** aufgeloest, weil im Protokoll oft ein
Datum anhaengt (`claude-haiku-4-5-20251001`). Ohne das greift der Rueckfall auf
Opus-Preise und Haiku waere um Faktor 5 zu teuer.

### Was die Zahlen bedeuten

- **Arbeit** — Spanne vom letzten echten Nutzerbeitrag bis jetzt, also die reine
  Bearbeitungszeit. Dieselbe Grenze wie bei „Frage": Werkzeugergebnisse stehen im
  Protokoll ebenfalls als `user`, zaehlen hier aber nicht als Beginn. Unter einer
  Minute steht `<1 min`, ab 90 Minuten `1 h 34 min`. Ist der Beitrag laenger als
  36 Stunden her (Sitzung nach langer Pause fortgesetzt), faellt das Feld weg,
  statt eine sinnlose Zahl zu zeigen.
- **Frage** — alle Antworten seit dem letzten echten Nutzerbeitrag, diese Sitzung.
- **heute** — Summe des lokalen Tages ueber **alle Projekte**, nicht nur diese
  Sitzung. Sonst waere die Zahl in einem eintaegigen Chat identisch mit „ges."
  und truege keine eigene Information. `-v` nennt die beteiligten Projekte.
- **ges.** — die gesamte laufende Sitzung.

Ein Claude-Code-Protokoll haengt am **Arbeitsverzeichnis**, nicht am Repository:
der Ordner `~/.claude/projects/-home-user-wetter/` ist der cwd `/home/user/wetter`
mit `-` statt `/`. Zwei Clones desselben Repos an verschiedenen Pfaden ergeben also
zwei getrennte Protokollordner. Deshalb kann „ges." nie ueber Repos hinweg zaehlen,
„heute" dagegen schon.

### In der Cloud zaehlt jeder Chat nur sich selbst

Das gilt so nur auf einem Rechner, auf dem alle Sitzungen dasselbe
`~/.claude/` teilen. Claude Code im Browser gibt **jedem Chat einen eigenen
Container**; dessen `~/.claude/projects/` ist beim Start leer und enthaelt
danach genau ein Protokoll - das des laufenden Chats.

Folge: Ein zweiter Chat zum selben Repo faengt bei „ges. 0" an und zeigt
unter „heute" ebenfalls nur seine eigenen Kosten. Er kann die Zahlen des
ersten Chats nicht sehen, auch nicht die des gleichen Tages. Die Summe ueber
mehrere Chats muss von Hand gebildet werden.

Zum Vergleichen: Diese Sitzung stand am 22.09.2026 bei 840 $ ueber 20 Tage,
2078 Nachrichten in einem einzigen Protokoll. Ein neuer Chat daneben zeigt
davon nichts.

### Was das Skript rechnet

Es liest das Sitzungsprotokoll `~/.claude/projects/<cwd mit - statt />/*.jsonl`
und bewertet jede Assistenz-Nachricht mit den API-Listenpreisen **ihres eigenen
Modells** (Modellwechsel mitten im Chat werden also korrekt getrennt).
`-v` gibt zusaetzlich Summen je Tag und je Modell aus. Die Cache-TTL wird nicht
geraten: das Protokoll nennt sie je Nachricht selbst
(`usage.cache_creation.ephemeral_1h_input_tokens` bzw. `..._5m_...`), danach wird
gerechnet. `--ttl5` greift nur noch bei alten Protokollen ohne diese Aufteilung.

Drei Stolpersteine, die im Skript bereits geloest sind:

- **Entdopplung nach `message.id`** — im Protokoll steht dieselbe Nachricht beim
  Streaming mehrfach; ohne das kommt etwa das Dreifache heraus.
- **„Letzte Frage" = ab dem letzten echten Nutzerbeitrag** — Werkzeugergebnisse
  stehen ebenfalls als `user` im Protokoll, zaehlen aber nicht als Frage.
- **Tagesgrenze in Ortszeit** — ueber `zoneinfo("Europe/Berlin")`, die
  Zeitumstellung ist damit abgedeckt. Bis v4.30 stand dort ein festes `TZ = 2`,
  das ab dem 25.10.2026 Uhrzeit und Tagesgrenze um eine Stunde verschoben haette.

### Lange Sitzungen ueber mehrere Tage

Pausen aendern an der Abrechnung nichts: jede Nachricht traegt ihre eigenen,
gemessenen Token-Zahlen. Eine lange Pause laesst den Cache ablaufen, der naechste
Aufruf schreibt den ganzen Verlauf neu - das steht dann als grosser
`cache_creation_input_tokens`-Wert im Protokoll und wird zum Schreibpreis
bewertet. Genau richtig, ohne dass etwas geschaetzt werden muesste.

`-v` zeigt bei langen Sitzungen zusaetzlich die gelesene Datei, die Anzahl der
Nachrichten und die abgedeckte Zeitspanne - damit laesst sich pruefen, ob wirklich
die richtige Sitzung gezaehlt wurde.

Die Protokolldatei wird ueber den Pfad gesucht: erst das aktuelle Verzeichnis,
dann aufwaerts durch die Elternordner. Erst wenn das nichts findet, faellt das
Skript auf das zuletzt geaenderte Protokoll **irgendeines** Projekts zurueck und
warnt dabei auf stderr. Ohne diese Warnung liefert ein Aufruf aus dem falschen
Ordner eine plausible, aber fremde Zahl.

### Grenzen

- Die Zeile entsteht, **bevor** die Antwort geschrieben ist. Die Token der Antwort
  selbst fehlen und tauchen erst in der naechsten Zeile auf (bei „Frage" 10-50 Cent).
- Nur die eine Sitzung wird gezaehlt, andere Chats zum selben Projekt haben eigene
  Protokolle. Gezaehlt wird die zuletzt geaenderte; `-v` weist auf weitere hin.
- Die Skill `.claude/skills/kostenzeile/` traegt Skript und Ablauf, damit beides in
  einer neuen Sitzung nicht fehlt. `.claude/settings.json` gibt den Aufruf frei,
  sonst fragt Claude Code bei jeder Antwort nach.
- API-Listenpreise, keine Rechnung. Mit Abo zahlt man den Pauschalpreis.
- Der Cache-Schreibpreis ist die groesste Stellschraube: Nach jedem Modellwechsel und
  nach jeder Pause laenger als die Cache-Gueltigkeit kostet die naechste Frage 3-10 $,
  weil der ganze Verlauf neu in den Cache geschrieben wird. Sonst 10-30 Cent.


Der Syntaxcheck allein genuegt nicht. Jede sichtbare Aenderung wird im
Browser mit echten Daten angesehen, bevor sie gepusht wird - Playwright und
Chromium sind da, `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`. Ein kleiner
lokaler Server (`python3 -m http.server 8899`) und ein Skript, das die Seite
laedt, das Ergebnis ausliest und einen Screenshot macht. Fast jeder Fehler
dieser Sitzung - verzerrte Diagramme, abgeschnittene Zeilen, unsichtbare
Elemente - ist so aufgefallen und nicht beim Lesen des Codes.

## Aufklappbare Abschnitte

Seit v4.18 ist jede Abschnittsueberschrift ein Schalter: Titel, eine feine
Linie bis zum Rand, dort ein runder Knopf. `klappBauen()` baut die Zeilen im
Code um - wer einen Abschnitt hinzufuegt, traegt ihn nur in `KLAPP_ABS` ein.
Seit v4.86 (Nutzer) ist OFFEN die Voreinstellung (v4.20-v4.85: zugeklappt);
zu bleibt nur, was von Hand zugeklappt wurde (`klapp_<name>` = "0"). "Alle
Abschnitte auf / zu" (`klappAlle`) steht seit v6.31 im Menue am Zahnrad oben
(vorher als Knoepfe `#kAlle` ueber dem ersten Abschnitt), beide werden gemerkt. Folge: beim Start wird alles gerechnet und das Radar
sofort geladen (vorher erst beim Aufklappen).

### Erster Start und Geheimknopf (v5.08)

Nutzer: "beim Start weniger Einblendungen" + Geheimknopf, um das zu sehen.
NEUE Nutzer finden `KLAPP_ZU_NEU` zugeklappt (umkreis, bilanz, pv, mond,
planeten, iss, meteore, ereignisse) und die Kacheln `KZ_STD` ohne Pollen.
BESTANDSNUTZER behalten "alles offen": das erste Script prueft als
Allererstes, ob schon Eintraege ausser Zwischenspeichern (/cache/i) da sind,
und setzt dann `klappBestand` (einmalig, Marke `klappStd2`). Wer neue Teile
hinzufuegt, die nur Kenner brauchen: in `KLAPP_ZU_NEU` eintragen.
GEHEIMKNOPF: 3 s auf die Versionsnummer (`.ver`) -> `erstStartUmschalten()`
legt alle Eintraege ausser /cache/i in EINEN Eintrag `erstStartSicherung`,
loescht sie und laedt neu = Ansicht eines neuen Nutzers, mit dunklem Balken
unten "So sieht die App beim ersten Start aus" + Knopf "Zurueck zu meinen
Einstellungen" (oder nochmal 3 s). Zurueck stellt alles exakt wieder her;
was in der Vorschau eingestellt wurde, verfaellt. Geprueft (Playwright):
Bestand A -> Vorschau -> zurueck, Eintraege identisch, Cache bleibt.

### Aufklappen per Kachel (v4.62)

Tippen auf eine Kachel oben klappt ihren Zielabschnitt auf (`sec._setzen(true,
false)` - NICHT gemerkt) und springt hin; der Abschnitt traegt dann
`_autoAuf`. Scrollt man danach ganz nach oben (scrollY <= 30, nachdem man
einmal ueber 250 war), klappen alle `_autoAuf`-Abschnitte wieder zu. Von
Hand geoeffnete bleiben offen; wer einen per Kachel geoeffneten von Hand
antippt, uebernimmt ihn. Das Ziel sucht `kzZiel(z,true)` auch in
zugeklappten Abschnitten.

### Fuenf Kacheln zum Ausprobieren (v4.63)

Im Pool, nicht in `KZ_STD`: `iss` (naechster SICHTBARER Ueberflug aus
`_issPasses`), `vitd` (`vitdTag` heute: "ab"/"bis"/"vorbei"), `luft`
(`_aqi.european_aqi`, `aqiCat`, `luftTreiber`), `himmel` (hellster Planet,
der bis zum naechsten Sonnenaufgang >= 10 Grad hoch steht und fuer den es
dunkel genug ist - `plDuskOf` wie im Bild), `regen24` (`_rainHourly`).
Teures laeuft ueber `kzMerk(k,ms,fn)` (Planeten 5 min, Vitamin D 10 min),
weil `kzRender` bei jeder Datenlieferung laeuft. Neue `kzRender()`-Aufrufe
nach `_aqi`, `renderIss` und `_rainHourly`. Beschriftungen kurz halten: die
Kachel ist ein Drittel breit, "11:38–14:50" oder "Luftqualitaet" werden
abgeschnitten.

v4.64 (Nutzer): ISS-Kachel ab 72 h bis zum naechsten sichtbaren Ueberflug
"keiner · naechster in X Tagen". `issWhen` ab 7 Tagen mit Datum ("Do 15.10.")
- vorher stand nur "Do", und die Kachel zeigte so "Do 06:27" fuer einen
Ueberflug 16 Tage spaeter. `issCountdown` ab 48 h in Tagen ("in 356 Std"
war unlesbar), ab morgen mit dem Tag davor.

v4.65 (Nutzer: "nichts hinschreiben, was man nicht lesen kann"): Kachelzeilen
schneiden nicht mehr mit "..." ab. `kzPassen(box)` nach jedem `kzRender` und
per ResizeObserver: zu breite Zeile erst bis 88 % verkleinern (darunter
unleserlich), sonst umbrechen. Gemessen mit einer Range, nicht scrollWidth -
das ist gerundet, ein halbes Pixel Ueberhang reichte fuer "...". Kacheln
einer Reihe gleich hoch (`.kz .k{display:flex}`). PV-Kachel heisst "PV heute"
("PHOTOVOLTAIK" passt in Grossbuchstaben in kein Drittel).

v4.66 (Nutzer: "Regen heute zu lang, zu viel Text, wir verlieren Platz"):
Texte so gekuerzt, dass bei 375/390/430 pt NICHTS mehr umbricht (Test misst
`style.whiteSpace==='normal'` nach `kzPassen`). Regel: Unterzeile <= ~13
Zeichen, Beschriftung <= 10. "Regen heute" -> "Tagesregen", Wert nur das
Gefallene, Unterzeile "bis X erwartet"; Heute "bisher 13–23" (ganze Grad);
UV jetzt "☀ bis 19:08"; Sonne "noch 6:14 h"; UV heute "jetzt 1,7";
"7 Tage" / "2 Regentage"; Regen "nächste 2 h", "jetzt / bis ~14:35",
"in 25 min / 30 min leicht". Neues Feld `kurz` je Kachel = Beschriftung,
solange Daten fehlen (vorher der lange Name aus dem Pool).

v4.67 (Nutzer, New York: noch immer dreizeilige Kacheln - je nach Zustand):
Die Grenze ist eng. Bei 375 pt ist `#kz` 305 px breit, eine Drittelkachel hat
rund 77 px Text: Unterzeile ~12 Zeichen, Wert ~8. Deshalb ALLE Zustaende
gekuerzt, nicht nur die gerade sichtbaren: ISS Tag in die Beschriftung ("ISS
MORGEN", Wert nur die Uhrzeit, Unterzeile "53° · 6 min"); Luft Wort nur bei
<= 5 Zeichen neben der Zahl, sonst in die Unterzeile; Morgen bei Regen die
Menge, "Gewitter"/Schnee/Glaette gehen vor, lange WMO-Woerter gekuerzt
(Griesel, Schnee, Glaette, Glatteis, Schauer); Regen 2 h "in X min" +
Staerke; Tagesregen "noch 2,4 mm"; Regen 24 h "~0,4 mm"; Frost "gem.
-12–-5"; Wind Boeen dreistellig ohne Punkt; Taupunkt "gesaettigt" bei 100 %.
Innenabstand der Kachel rechts 9 -> 7 px. `kzPassen` misst mit 1 px Reserve
(bei +0,2 px blieb "Boeen 125 N..." stehen).
Pruefung: `p467.py` im Scratchpad rendert ~30 Worst-Case-Texte als Kacheln
bei 375 und 390 pt und meldet Umbruch/Verkleinerung.

v4.68: UV-Werte als farbige Pille (`kzUvPille`, Farben `bfsBadgeCol` wie das
UV-Abzeichen) statt des Worts "niedrig". Kachel "Planet": der ZUERST sichtbare
Planet (Nutzer), bei gleicher Zeit der hellere. ISS-Hauptkarte zeigt "~" vor
der Uhrzeit, wenn der Ueberflug mehr als 3 Tage entfernt und nur grob
gerechnet ist - wie in der Liste.

v4.73 (Nutzer: B+C): Kachel "Sonne" zeigt kein "UV jetzt" mehr (steht in
"UV heute"). Stattdessen WECHSELT sie ruhig: "bis 19:06 / noch 8:06 h" <->
"☀ 2:40 h / bisher" (nach Sonnenuntergang "ab 07:23 / in 11:23 h" <->
"☀ 5:01 h / heute"). Sonnenstunden `kzSonneHeute()`: Summe `sd` der
10-Minuten-Station seit Mitternacht (Wert i endet bei t0+i*dt), sonst Bright
Sky `sunshine` stuendlich; am 29.09. beides 301 min. Allgemein: eine Kachel
darf `v2`/`s2` liefern, `kzZeile` legt beide Texte in dieselbe Grid-Zelle
(Breite = der laengere), `#kz.kzw2` schaltet um. Erst ausblenden, dann
einblenden (je halbe Blendzeit) - Ueberblenden liess beide Texte halb
uebereinander stehen. Laeuft auch bei "Bewegung reduzieren" (eine Blende ist
keine Bewegung). Regler unter dem Zahnrad: Haupttext / Zusatz / Blende,
Voreinstellung 6 / 3 / 0,8 s (`KZ_WE_STD`, gespeichert `kzWechsel`) - noch
nicht vom Nutzer gewaehlt. `kzPassen` misst Wechselzeilen je Text einzeln
(die Spans sind so breit wie die Zelle, die Range meldete sonst Ueberbreite).
"☀ 10:16 h bisher" passt in KEINE Unterzeile (375 pt) - darum wechselt der
Wert mit.
v4.75 (Nutzer: "sehe keine Aenderung"): Der Wechsel lief nur ab 1 Minute
Sonne - morgens ohne Sonne stand die Kachel still und sah kaputt aus. Jetzt
auch "☀ 0 min / bisher", sobald die Sonne auf ist und Daten da sind.
v4.91 (Nutzer, 03.10. Nebel): ERSTE SONNE. Solange heute < 10 min Sonne
gemessen sind und noch welche erwartet wird, zeigt die Kachel zuerst
"☀ ~11:30 / erste Sonne" (dann "bis 19:00 / noch" und "☀ 0 min / bisher").
`kzSonneErwartet()`: aus `chartRows` (Bright Sky = MOSMIX, NICHT `fullRows` -
das endet bei jetzt), erste Stunde mit >= 30 min erwarteter Sonne, Beginn =
Stempel minus Sonnenminuten, auf 15 min gerundet; "☀ bald" ab 15 min vorher.
MOSMIX-Sonnenminuten sind Erwartungswerte. Modelle streuten am 03.10. um 09 Uhr
von 08:00 (ECMWF) ueber 10:00 (ICON-EU) bis 11:30/11:45 (MOSMIX/ICON-D2) -
Nebelaufloesung ist schwer. Gegenprobe mit der 10-Minuten-Station steht aus.
Bearbeiten-Fuss: Hinweis in eigener Zeile, das Minus darin als grauer Kreis
wie auf den Kacheln (`.kzminI`); Zahnrad ist jetzt ein Knopf "⚙ Tempo"
LINKS, "Fertig" rechts (vorher 15-px-Zeichen direkt neben "Fertig" - Nutzer
traf "Fertig" statt Zahnrad).

v5.03 (Nutzer, 05.10. 10:19 Nebel: Kachel "☀ ~11:30", Stundenleiste 10-11 Uhr
schon 28 min, draussen spitzte die Sonne durch): `kzSonneErwartet()` nimmt die
erste Stunde mit >= 10 statt >= 30 erwarteten Sonnenminuten. Zusaetzlich
verschwindet "erste Sonne", sobald die Station in den letzten 30 min >= 2 min
Sonne gemessen hat (`kzSonneHeute().zuletzt`). Geprueft mit eingespielten
Stunden: 0/28/35 -> "☀ bald" (10:30), 9/21/32 -> 10:45, 0/0/5/40 -> 12:15.
Die 10-min-Station liefert mit rund 30-40 min Verzug (05.10. 10:19: letzte
Werte 09:50) - die ersten Strahlen sieht man draussen frueher als die App.
v5.04: Auch die gerade abgelaufene Stunde zaehlt mit (Stempel bis 60 min alt;
fuer vergangene Stempel liefert Bright Sky die BEOBACHTETE Sonnenscheindauer).
Vorher sprang "bald" zum Stundenwechsel zurueck (11:01: Stempel 11 Uhr fiel
raus, 12 Uhr mit 35 min ergab "~11:30"). Geprueft 0/28/35/45: 09:30 und 10:10
"~10:30", 10:19 bis 12:05 durchgehend "bald".

v5.05 (Nutzer: "Pollenflug-Kachel"): Kachel `pollen` (einmalig per
`kzPollenNeu` ans Ende der eigenen Auswahl gehaengt). Quelle in Deutschland
der amtliche DWD-Pollenflug-Gefahrenindex (`s31fg.json`, acht Arten inkl.
Hasel und Esche, Stufen 0 / 0-1 / ... / 3, Ausgabe gegen 11 Uhr fuer
heute/morgen/uebermorgen). Die DWD-Datei hat KEINEN CORS-Kopf - darum holt
`pollen.py` (Workflow `pollen.yml`, 09:35 und 10:35 UTC) sie nach
`pollen.json` auf `main` (rund 6 KB, nur bei Aenderung). Region: naechster
Stuetzpunkt in `POL_PUNKTE` (mehrere je Teilregion, von Hand; Gießen/Wetzlar/
Marburg/Kassel -> 91, Frankfurt/Wiesbaden/Darmstadt -> 92, an 40 Staedten
geprueft), ab 45 km Abstand Ausland -> CAMS (`_pollenCams`, nur Graeser,
Birke, Erle, Beifuss, Ambrosia - CAMS kennt weder Hasel noch Esche).
Grenznah (Luxemburg) gilt die deutsche Nachbarregion. Vor 11 Uhr ist der
Stand von gestern - `polTage` verschiebt dann um einen Tag; aelter als
gestern -> nichts. Kachel: staerkste Art + farbige Pille (Stufe), Wechsel
zweitstaerkste Art und "POLLEN DI" (Wochentag morgen) - "morgen" + Pille
braucht 91-108 px, die Drittelkachel hat 78. Die grosse Kachel "Pollenflug"
unten (`pollenSubBauen`) zeigt ebenfalls zuerst DWD mit Regionsname.
Im Oktober steht ueberall 0 - die Kachel zeigt dann "keine".

v5.06 (Nutzer, 09.10.: ISS "keiner / in 6 Tagen" unverstaendlich - las sich
als "keiner in 6 Tagen"): ab 72 h jetzt "ISS / in 6 Tagen / Do ~19:31", ab 7
Tagen Unterzeile "So 18.10." (mit Uhrzeit brach sie um); gar keiner im
Rechenfenster "keiner / bis 29.10.". WOLKEN bei Planet und ISS (Nutzer:
"erkennen, ob die Planeten sichtbar sind oder Wolken"): `kzWolke(t)` nimmt
`issCloudAt` (Open-Meteo cloud_cover stuendlich, 7 Tage) und die Stufen von
`issAmpel` (<= 33 klar, <= 66 diesig, darueber bedeckt). Klar: nichts; diesig:
blasse Wolke hinter dem Wert; bedeckt: dunkle Wolke und der Wert blass
(`kzBlass`). Hinter dem WERT, nicht der Beschriftung - "ISS MORGEN" fuellt
die Beschriftung schon (10 px). Planet: Zeit = Erscheinen des Planeten
("jetzt im" = jetzt); Wolken ausserhalb `kzMerk`, weil sie nach der Rechnung
kommen. ISS ab 72 h ohne Wolke (Vorhersage zu unsicher).

v5.07 (Nutzer: Textpruefung aller Kachelzustaende, jede Kachel als Satz
gelesen wie beim ISS-Fall). Geaendert: ISS "53° · 6 min" -> "ab SW · 6 min"
(Grad las sich als Temperatur; ab 10 min "SW · 12 min"); Planet "ab 03:33 O"
-> "03:33 im O" (einzelnes O wie Null; "ab 03:33 im SO" 94 px zu breit);
Morgen "2,5 mm" -> Tropfen + "2,5 mm" (`KZ_TROPFEN`; "2,5 mm Regen" braucht
89 px, Platz 78 - das Wort fiel deshalb IMMER weg); Pollen "keine / DWD-Index"
-> "keine / heute", morgen "keine / erwartet". Gemessen bei 375 pt
(`p507m.py`: Text in eine Kachel, Breite gegen Platz). NICHT geaendert, weil
vom Nutzer gewaehlt oder zu breit: UV "klar 3,5" / "erw." / "gem."
("wolkenlos 3,5" passt nur auf 88 %), Wind "Boeen 35 · S" (Richtung = woher;
"aus SW" passt dreistellig nicht).

v5.09 (Nutzer-Screenshot 20.10.: Kachel "Regen 24 h" "ab 16:00 ~2,1 mm",
Abschnitt "Regen ab 17 Uhr ~1,7 mm gesamt"): zwei Fehler. (1) Der Abschnitt
`renderRainHours` nannte den STEMPEL statt des Stundenbeginns (precipitation =
Stunde VOR dem Stempel) - jetzt `hLbl` = Stempel - 1 h, auch an der Achse.
(2) Die Kachel nahm bis zu 25 Stunden (Fenster now-30 min bis now+24,5 h),
der Abschnitt 24 - jetzt beide `slice(0,24)`. Geprueft mit eingespieltem
Regen nur im Stempel 17 Uhr: beide "ab 16", beide 0,4 mm.
VARIANTENSEITE `regentest.html` (Nutzer: Tagesregen mit Stundenbalken 0-24
Uhr, evtl. morgen): A Drittelkachel nur heute, B Drittelkachel heute <->
morgen im Wechsel, C doppelt breit mit 48 Balken. Echte Daten (gefallen:
Bright Sky, nur vergangene Stempel; erwartet: Open-Meteo, Rueckfall MOSMIX)
oder "Beispiel: Schauertag". Balken 16 px hoch, volle Hoehe ab 1 mm/h,
dunkelblau gefallen, hellblau erwartet, roter Strich jetzt. Wahl steht aus.

v5.10 (Nutzer nach regentest.html: nicht doppelt breit, nicht 0-24 Uhr,
sondern ab JETZT 24 Stunden; Tag/Nacht eingefaerbt; Grafik als ZWEITE
ANSICHT statt darunter, damit die Kachel nicht hoeher wird): Kachel
"Regen 24 h" wechselt Text <-> Stundenbalken (`kzRegenGrafik(H)`, dieselben
24 Stunden wie Text und Abschnitt). Nacht = Sonnenuntergang bis -aufgang
(`sunMoment`, gestern bis uebermorgen) leicht dunkler, Mitternacht als
Strich mit Wochentag ("Mi"), volle Hoehe ab 1 mm/h. Die Grafik liegt
ABSOLUT in der Kachel (`.kzbal`, top 25 px, Rechts 13 px frei fuer die
Punkte) - im Fluss der Wertzeile machte sie die Zeile hoeher bzw. wurde vom
overflow:hidden der Zeile beschnitten. Kachelhoehe gleich den Nachbarn
(61 px). Nur Tests mit eingespielten Stundenwerten (Open-Meteo aus dem
Pruefstand nicht erreichbar). `regentest.html` bleibt als Archiv.

v5.11 (Nutzer, Variante 1 aus `regentest2.html`): "Tagesregen" und "Regen 24 h"
in EINER Kachel (`regenHeute`, Name "Regen bis 24 Uhr + 24 Std"). Ansicht 1
"BIS 24 UHR" (Nutzer: bis 24 Uhr sind nicht 24 Stunden): Wert = ganzer Tag
(gefallen + erwartet), Unterzeile "erwartet" / "1,2 gefallen" / "gefallen".
Ansicht 2: Stundenbalken (`kzRegenGrafik`) mit Ueberschrift "24 h 2,6 mm",
nur wenn in 24 h Regen kommt. Das WANN steht wieder als Zusatz in der Kachel
"Regen" (`kzRegenDanach`, laeuft, solange `regen24` nicht gewaehlt ist).
Einmalig (`kzRegenZus`): beide gewaehlt -> regen24 raus, nur regen24 -> wird
regenHeute. `regen24` bleibt im Pool. `kzRegen24H()` liefert die 24 Stunden
fuer beide Kacheln. MESSUNG statt Mockup: "Regen heute" 89 px und
"24 h · ~2,6 mm" 99 px passen NICHT in 78 px - das Mockup war rund 7 px
breiter als die App. "Bis 24 Uhr" 73 px, "24 h 2,6 mm" 81 px (auf 88 %).

v5.12 (Nutzer, Variante D aus `nachttest.html`; Sonne = TAGESLICHT, nicht
Sonnenschein): Stundenbalken mit Tag hellgelb (`.kzbd`) und Nacht blaugrau
(`.kzbn`), dazu `KZ_SONNE` / `KZ_MOND` in der Mitte jedes Abschnitts ab 14 %
Breite (`.kzbs`). Sperrzone um den Mitternachtsstrich 28 % (Wochentag ~15 px +
halbes Zeichen auf ~73 px Grafik), auf der Seite des Wochentags (rechts, ab
78 % links vom Strich); bei 14 % stand der Mond noch direkt am "Mi". Geprueft
09:00/14:00/20:30/23:30/03:00/06:30. Wochentag aus dem exakten Zeitpunkt
(`mnMs`), nicht aus Prozent zurueckgerechnet (23:59:59 ergaebe den Vortag).

v5.13 (Nutzer, 20.10. 16:04: Kachel "Regen in 5 min", Abschnitt "Regen ab 18
Uhr" - "nicht konsistent"): Radar und Modell wurden nie abgeglichen. Jetzt
`regenIntervall(a,b,mmStd)`: Teil von [a,b), den der Nowcast abdeckt
(`regenRadarTeil`, Schritt i = [t_i, t_i+5 min), nass ab roher Schwelle TH,
Menge = geeichte Bodenrate), Rest anteilig aus dem Modell. Gilt fuer
`kzRegen24H` (Kachel/Balken), `renderRainHours` (Abschnitt, Zusatz "erste 2 Std
aus dem Radar"), `bilanzRest` ("bis 24 Uhr") und `kzRegenDanach` (Zusatz der
Kachel "Regen"). `_kz.nowcast.zeit` neu; nach jedem Nowcast zeichnet
`renderRainHours(_rainHrD)` neu. Dabei behoben: `bilanzRest` behandelte den
Stempel als STUNDENBEGINN (precipitation = Stunde VOR dem Stempel) - die
laufende Stunde fehlte, 23-24 Uhr ebenso. Geprueft: Modell Regen ab 17 Uhr,
Radar 16:10-16:40 leicht und danach trocken -> Abschnitt "ab 16 Uhr", 17-18
Uhr trocken, "bis 24 Uhr" = 24 h = 1,1 mm, Zusatz "ab 18:00".

v4.76 (Nutzer): Wechsel mit BELIEBIG vielen Varianten. Eine Kachel liefert
`alt:[{l?,v?,s?},...]` (oder weiter `v2`/`s2`); `kzVarianten(x)` macht daraus
eine Liste, `kzZeile(k,arr)` legt alle Texte in eine Zelle, sichtbar ist
`_kzWeC mod n` (Klasse `.an`). Alle Kacheln schalten im selben Takt: gerade
Takte dauern "Haupttext", ungerade "Zusatz" - bei 3 Planeten stehen die also
abwechselnd 6 und 4 s. Planet: ALLE Planeten, die ab jetzt bis zur
Morgendaemmerung sichtbar werden, in der Reihenfolge ihres Erscheinens,
Beschriftung "Planet 2/3"; untergegangene fallen raus (Suche beginnt jetzt).
Regen (wenn die 2 h trocken sind): Zusatz "ab 09:00 / morgen 28 %" aus
`_rainHourly` (`kzRegenDanach`, Suche ab +1,5 h). Open-Meteo `precipitation`
ist die Summe der Stunde VOR dem Stempel - Beginn = Stempel - 1 h; die Kachel
"Regen 24 h" zeigte deshalb bis v4.75 eine Stunde zu spaet. "morgen · 28 %"
brach um, "morgen 28 %" passt (auf 10,5 px), bei "morgen" und 100 % faellt
die Zahl weg.
v4.77 (Nutzer): Der Regen-Zusatz erscheint nur, wenn "Regen 24 h" NICHT
gewaehlt ist - sonst stand dieselbe Uhrzeit zweimal da.
v4.78 (Nutzer): Wechsel auch fuer Heute ("max 16 Uhr", `kzWaermsteStunde`
aus chartRows; "max um 15 Uhr" brach um), UV heute ("Spitze 13:25" = Zeit
des erwarteten bzw. gemessenen Tageshoechstwerts, auch "UV morgen") und
7 Tage (nasse Tage zusammengefasst "Do–Sa, Di", alle 7 "jeden Tag", laenger
als 12 Zeichen -> kein Zusatz). Regler-Ueberschrift "Wechsel der Kacheln".
v4.79 (Nutzer): Zahnrad als SVG (`KZ_GEAR`, 20 px bei "Tempo", 17 px bei
"Kacheln waehlen") - das Zeichen U+2699 war am iPhone kaum als Zahnrad zu
erkennen. Minus im Hinweis `vertical-align:middle; top:-1px` - Mitte auf
0,3 px mit der Textmitte (vorher sass es tiefer).
v4.80 (Nutzer: Variante A, "ruhig"): Wechselnde Kacheln tragen PUNKTE
(`.kzdots`, einer je Ansicht, der dunkle = aktuelle) - senkrecht im rechten
Innenrand, weil sie oben rechts "UV MORGEN" ueberdeckten (Abstand zum Text
jetzt >= 1,3 px). "Planet 1/3" entfaellt. EIN Takt fuer alle Ansichten
(`kzWe().takt`, Voreinstellung 5 s; alte Speicherung an/aus -> takt = an),
dazu Blende und "Faerbung" (leichtes Blau hinter wechselnden Kacheln,
`--kzwf` = Prozent x 0,16, Voreinstellung aus). Regler (`kzRegler`): 32 px
Flaeche, 26-px-Knopf, touch-action:none, Tippen auf die Bahn setzt den Wert,
Ziehen per Pointer-Capture - vorher reagierten sie am iPhone schwer.
v4.81 (Nutzer): Bearbeiten-Modus schliesst nur noch bei einem TIPPEN
ausserhalb (<= 10 px Bewegung, pointercancel = Scrollen bricht ab) und nie
auf Hoehe von Kacheln/Reglern/Fuss - vorher schloss ihn schon das Aufsetzen
zum Scrollen rechts neben den Werten. Ueberschriften "Wackeln beim
Sortieren", "Wechsel der Kacheln", "Faerbung wechselnder Kacheln" (Regler
dort heisst "Staerke").
v4.82 (Nutzer): Voreinstellung des Wechsels Takt 4 s / Blende 1,5 s /
Faerbung aus; neuer Speicherschluessel `kzWechsel2` (die Testwerte im alten
`kzWechsel` gelten nicht mehr). "Regen 24 h": liegt der Beginn morgen, wechselt
die Unterzeile "morgen" / Menge. DATENFRISCHE (`kzAlter`, `KZ_QUELLE`,
`KZ_ALT`, `_kzStand`): jede Quelle merkt ihren letzten Abruf (mess = Zeit der
letzten DWD-Messung 100 min, radar 25, om = Open-Meteo stuendlich 200, fc =
Tagesvorhersage 200, aqi 200); ist sie aelter, wird die Kachel blass
(`.kzalt`, Deckkraft .6) und wechselt zusaetzlich auf "Stand HH:MM". Ohne
Ausfall unsichtbar. Sonne/PV/Planet/ISS/Mond sind nicht erfasst (Rechnung).
v4.83 (Nutzer): WISCHEN statt Timer als Standard (`kzWe().modus`
"wischen"|"auto", gespeichert in `kzWechsel2`). Wischen: Kachel steht still,
Wisch nach links = naechste, nach rechts = vorherige Ansicht NUR dieser
Kachel (`kzWeSchritt`, `_kzWeI[id]`, an Ort und Stelle umgeschaltet - die
Blende laeuft). Waagrecht >= 28 px und > 1,6 x senkrecht; gemeint ist die
Kachel, auf der der Finger AUFSETZTE (`_kzP0.id`), nicht die beim Loslassen.
`.kz:not(.edit) .k{touch-action:pan-y}`. Tippen (<= 14 px) oeffnet weiter den
Abschnitt. Im Auto-Modus gilt der alte Takt (Wisch geht auch dort bis zum
naechsten Takt). Einstellungen: Umschalter "Wischen | Automatisch"; der
Regler "Takt" erscheint nur bei Automatisch (Blende und Faerbung in beiden).
Der Knopf heisst "Einstellungen" (nicht mehr "Tempo" - dort steht mehr als
Tempo). Nicht am iPhone geprueft (Mausereignisse im Browser).
v4.84 (Nutzer): Der Auto-Modus heisst "Auto + Wischen" - Wischen geht dort
auch, und ein Wisch startet den Takt NEU (`kzWeSchritt` ruft
`kzWechselLauf()`), sonst schaltete es gleich wieder von allein weiter. Der
Takt setzt die Ansichten nicht mehr auf den gemeinsamen Zaehler zurueck,
sondern rueckt jede Kachel von IHRER Ansicht eins weiter (`_kzWeI` gilt in
beiden Modi, `kzIdx` liest nur noch das). Der Neustart gilt fuer alle
Kacheln (ein Timer), nicht nur die gewischte.
v4.85 (Nutzer): "Auto + Wischen" ist VOREINSTELLUNG (`KZ_WE_STD.modus`
"auto"). Gespeichert wird jetzt mit `mv:2`; ein Modus ohne diese Marke (aus
v4.83/84, da war "wischen" nur Voreinstellung) gilt nicht mehr - Takt, Blende
und Faerbung bleiben erhalten. Dabei behoben: in der Ladezeile stand
`if(!o)return null;` HINTER einem `//`-Kommentar (lief nur dank try/catch).

### Die Falle: ein verstecktes Canvas ist null Pixel breit

Wer einen Abschnitt zuklappt, findet ihn beim naechsten Start zugeklappt vor
- und dort wird gezeichnet, waehrend das Canvas `display:none` hat. Es bleibt
dann auf seiner Standardbreite von 300 Pixeln stehen, und nach dem Aufklappen
steht ein verzerrtes Bild da. Das faellt nicht beim ersten Start auf, sondern
erst beim zweiten.

Darum traegt sich jeder Abschnitt mit Canvas in `KLAPP_NACH` ein und zeichnet
beim Aufklappen neu. Beim Jahresbild kommt ein `ResizeObserver` auf dem Canvas
dazu: Er faengt jede Ursache ab - Einhaengen, Aufklappen, Drehen des Geraets.
Betroffen waren `uvchart`, `bfsOvl`, `vitdCv`, `planetenCv`, `planetenSunCv`,
`pvCv`, `mjCv` und die Stundenleiste, deren Scrollposition sich im
Verborgenen ebenfalls nicht setzen laesst.

## Benachrichtigung und Dateien

Nutzerwunsch (30.09.2026): IMMER eine Nachricht aufs iPhone, wenn etwas fertig
ist - der Nutzer hat die Claude-App dann oft geschlossen. Das gilt nicht nur
fuer veroeffentlichte Versionen, sondern fuer jede abgeschlossene Aufgabe
(auch Analysen, Pipeline-Aenderungen, Antworten auf laengere Auftraege) und
fuer jede Rueckfrage, ohne die es nicht weitergeht. Das Werkzeug
`PushNotification` meldet nur "requested" - die Zustellung laesst sich nicht
pruefen; deshalb steht die Kernaussage im Text der Nachricht selbst, nicht
nur "fertig".

Ist eine Aufgabe fertig und veroeffentlicht, geht eine kurze
Push-Benachrichtigung aufs iPhone. Dateien, an denen gearbeitet wurde -
Screenshots, Vergleichsseiten -, gehen vor dem Ende der Antwort an den Nutzer.

## Kompass im Planetenbild (v4.39-v4.41)

Knopf "Richtung zeigen" unter der Planetenlegende, danach ein roter Strich
dort, wohin das Handy zeigt. iOS: `webkitCompassHeading` (MAGNETISCH Nord)
und `webkitCompassAccuracy` (+-Grad, -1 = unkalibriert), Erlaubnis nur nach
Tippen. Android: `deviceorientationabsolute`, 360 - alpha, ohne Genauigkeit.
Dazu die Missweisung (`plMissweisung`, gefittet an 30 NOAA-Punkten in
Deutschland, Rest <= 0,04 Grad, +0,14 Grad/Jahr) - Wettenberg +3,8 Grad.
Glaettung als Vektor mit 0,25 s Zeitkonstante. Am iPhone geprueft
(27.09.2026): "funktioniert sehr gut"; das angezeigte +-10 Grad ist die
Selbsteinschaetzung von iOS, keine Messung. Eine Eichung am Mond (Handy
draufhalten, tippen -> Versatz merken, dann +-2-3 Grad) hat der Nutzer
vorerst abgelehnt - "sieht so schon ganz gut aus".

v4.40: dazu die HOEHE als waagrechter Strich und ein Ring im Kreuzungspunkt.
Gezielt wird mit der OBERKANTE (Zeigestock, Bildschirm zum Betrachter) - die
Achse, auf die sich auch webkitCompassHeading bezieht. Hoehe = beta
(W3C: Hochkomponente der y-Achse ist sin beta, gamma spielt keine Rolle).
Nicht die Rueckkamera: das waere asin(-cos beta cos gamma), und dann passte
die Kompassrichtung nicht mehr zur selben Achse.

v4.41: Knopf "Ton" (nur bei laufendem Kompass): Parksensor-Piepen zum
naechstgelegenen sichtbaren Koerper (Planeten nur, wenn dunkel genug; Mond
immer; Positionen fuer JETZT, nicht fuer die gewaehlte Uhrzeit). Abstand ist
der Grosskreiswinkel, Pause waechst linear von 60 ms an der Schwelle bis 1 s
ab 40 Grad. Dauerton-Schwelle: bis v4.43 ein Regler, seit v4.44 fest 3 Grad. v4.42: zwei Bestaetigungspiepser beim Einschalten
(trennt "Ton kommt nicht durch" von "kein Ziel"); am Tag ohne Planet und
Mond ist die Sonne das Ziel. iOS-Stummschalter: `navigator.audioSession.type =
"playback"`, wo Safari es kennt.

v4.43: vier Klaenge zur Wahl (`pl_ton_klang`: hell 880 Hz, weich 520 Hz,
tief 330 Hz Dreieck, steigend 300-700 Hz nach Naehe), Voreinstellung "weich"
bis der Nutzer waehlt. Jeder Piepser blendet weich ein/aus
(setTargetAtTime) - hartes setValueAtTime knackte und klang schaerfer.

v4.44: Schalter statt Knopftext (Beschriftung fest, Schiebeschalter zeigt den
Zustand - "Ton aus" war nicht zu deuten: Zustand oder Aktion?). Dauerton fest
ab 3 Grad, vom Nutzer draussen gewaehlt; der Regler ist weg. Ziel waehlen:
Koerper im Bild (28 px Fangradius, `cv._plPkte`) oder in der Legende
antippen -> festes Ziel (`PL_TON.fix`), gestrichelter Ring; "automatisch"
hebt es auf. Nur bei laufendem Kompass. Festes Ziel braucht keine
Dunkelheit, nur den Horizont.

v4.58: EICHTEST (Nutzer, 28.09.2026 - mit Finsternisbrille an der Sonne).
Schalter "Eichtest" (nur bei laufendem Kompass). "Messpunkt": 0,4 s warten
(Tippen ruckelt), 1 s die geglaetteten ROHwerte mitteln (`PL_KOMP.hdRoh`,
`hochRoh`), mit der berechneten Position des Ziels vergleichen (gewaehltes
Ziel, sonst Sonne, sonst Mond). Gespeichert wird der rohe Versatz plus die
gerade geltende Eichung (`pl_eich_log`, hoechstens 200 Punkte). Bloecke je
Eichung: Mittel und Streuung des Rests. "Eichung uebernehmen" = Mittel des
laufenden Blocks, wirkt auf Strich, Ring und Ton (`pl_eich`), bis "Eichung
aus"; der Kompassknopf zeigt dann "geeicht". "Kopieren" legt die Tabelle
als Text in die Zwischenablage. Zweck: trennen, was eine Eichung wegnimmt
(fester Versatz) und was bleibt (Zittern), und pruefen, ob der Versatz nach
15-30 min noch gilt. Ergebnis steht noch aus.

v4.93 (Nutzer, 03.10.: "man trifft den Eichknopf nicht"): Bei laufendem
Kompass UND Eichtest ist ein TIPP IRGENDWO (<= 10 px, <= 700 ms; nicht auf
Knoepfen/Links/Legende/Drehraedern - `closest(...)` in der pointerup-Pruefung)
ein Eichpunkt (`plEichTipp`): Messung wie "Messpunkt", danach SOFORT Eichung
= Mittel aller Punkte seit dem Einschalten des Eichtests (`PL_EICH.sitz`).
Bestaetigung: Dreiklang 659/831/988 Hz (`plEichKlang`, AudioContext wird schon
beim Tipp angelegt - iOS), Einblendung "Geeicht: Kompass 4,7 Grad zu weit
rechts" 3,5 s, im Kasten eine Skala -15..+15 Grad mit Punkt. Im Eichtest
waehlt ein Tipp aufs Bild KEIN Ziel mehr (Ziel ueber die Legende).
Getestet nur mit Mausklicks und gesetzten Kompasswerten, nicht am iPhone.
v4.59 (Nutzer): Nur die Kompassrichtung wird geeicht, die Hoehe nicht (wird
weiter gemessen und in der Tabelle gezeigt). ERLEDIGT in v4.68 (siehe unten),
vorher galt: `altaz()` rechnet GEOZENTRISCH und ohne Refraktion - der
Mond steht vom Standort aus bis ~0,95 Grad tiefer (Parallaxe ~ 0,95 Grad x
cos Hoehe), die Luft hebt bei 10 Grad um 0,1, bei 2 Grad um 0,3 Grad. Eine
Hoeheneichung am Mond wuerde die Parallaxe als Geraetefehler lernen.
Tageslicht-Trick zum Anpeilen der Sonne: Schatten des Handys auf der Hand
am kleinsten = Oberkante zeigt zur Sonne (etwa 1-2 Grad).

v4.68: `altaz()` liefert jetzt die SCHEINBARE Hoehe: Mond minus 0,951 Grad x
cos h (mittlere Horizontalparallaxe, schwankt 0,90-1,01), dazu fuer alle
Koerper die Refraktion nach Saemundsson ab -1 Grad. Geprueft gegen PyEphem
(Wettenberg, 29./30.09.2026): Mondhoehe 7,80/27,63/53,88 gegen 7,70/27,56/
53,75 Grad - Rest 0,07-0,13 Grad (vorher rund 0,9). Das Azimut des Monds liegt
0,4-0,65 Grad neben PyEphem - das ist die verkuerzte Mondtheorie, unter der
Kompassgenauigkeit. `altaz()` wird nur im Planetenteil (und der Kachel
"Planet") benutzt; Auf-/Untergangszeiten anderswo rechnen eigene Formeln.

v4.94 (Nutzer, 03.10.: "am Himmel von oben beleuchtet, im Bild von der Seite"):
Die Lage der Mondsichel im Planetenbild kam aus BILDkoordinaten
(atan2(Y(sonne)-y, X(sonne)-x)) - das Bild zieht 360 Grad Azimut ueber die
Breite und staucht die Hoehe, eine Gerade darin ist kein Grosskreis. Jetzt
Anfangsrichtung des Grosskreises Mond -> Sonne in alt/az, gemessen vom Zenit
zu wachsendem Azimut (= rechts im Bild). Geprueft gegen PyEphem (chi - q,
Positionswinkel des hellen Randes minus parallaktischer Winkel) an vier
Zeitpunkten: Betrag auf 0,1 Grad gleich (03.10. 11:55: 48 Grad links von
oben, vorher im Bild fast waagrecht). Das Mondfoto selbst wird nicht
gedreht (Krater stehen also nicht exakt), nur der Schatten.
v4.95 (Nutzer): dasselbe fuer die Kachel "Mond" und die Mondkarte
(`moonSvg(mo,dreh)`, `mondHellDreh(frac)`): Grundzeichnung Lichtseite rechts
(zunehmend) bzw. links (abnehmend), Schattenmaske gedreht um (Winkel am Himmel
- (+-90)). Nur solange der Mond ueber dem Horizont steht, sonst Grundzeichnung.
Geprueft: 03.10. 11:05 48 Grad links von oben, 04.10. 06:00 132,6 Grad
(PyEphem 132,7).

v4.96 (Nutzer, 03.10.: "Anzeige direkt ueber dem Mond"): Im Bild "Mond im
Jahr" sass das Kaestchen mit den beiden Dauern mittig oben auf der
heute-Senkrechten - bei langem Mondbogen (17 h 55 min) genau auf dem Ring.
Jetzt 10 px NEBEN der Senkrechten, Seite und Hoehe nach der kleinsten
Ueberdeckung (Kurvenpunkt 1, Voll-/Neumond 6, Ring 1000; Gleichstand: oben,
rechts). Geprueft an sechs Tagen (Jan, Maerz, Juni, Aug, Okt, Dez): kein Ring
verdeckt. Dabei nachgeprueft: der Mondschatten im Planetenbild DREHT sich mit
der gewaehlten Uhrzeit (03.10.: 06:00 114 Grad, 07:30 82, 09:30 54, 13:00 52) -
zwischen Vormittag und Nachmittag aendert er sich wirklich kaum (PyEphem
09:05 48, 12:30 56, 13:40 63 Grad).

v4.97 (Nutzer: "kann das falsch aussehen, weil die Sonne von hinten kommt?"):
LICHTWEG im Planetenbild - der Grosskreis Sonne -> Mond als gestrichelte
gelbe Linie mit Pfeilspitze am Mond. Gerechnet als Slerp der Einheitsvektoren
(Ost, Nord, Oben) in 1-Grad-Schritten, Azimut stetig fortgesetzt; gezeichnet
nur im Fenster, ueber dem Horizont und bis 76 Grad, nur wenn der Mond oben
ist. Liegt auf dem Overlay (`planetenSunCv`) wie die Sonne, damit der Pfeil
nicht unter "Jetzt" verschwindet. Zeigt, warum die helle Seite nicht auf die
Sonne IM BILD zeigt: 03.10. 08:20 Mond 62 Grad SW, Sonne 7 Grad OSO (94 Grad
auseinander) - der Bogen verlaesst den Mond nach links oben.

v4.98 (Nutzer: "unverzerrte Darstellung zum Anklicken", Lichtweg "mit
Einschaltung und Erklaerung"): Umschalter "Panorama | Himmelskarte" ueber dem
Planetenbild (`pl_ansicht`, Voreinstellung Panorama) und Schalter "Lichtweg"
(`pl_lichtweg`, Voreinstellung AUS) mit Erklaerzeile `#plInfo` (`plLwNote`).
HIMMELSKARTE (`plKarteZeichnen`): stereographisch, Zenit Mitte, Horizont Rand,
N oben, O LINKS (Blick nach oben), r = R tan(z/2). Winkeltreu - die Sichel
wird aus der Karte gerichtet (0,5 Grad entlang des Grosskreises Mond -> Sonne,
projiziert, atan2), Lichtweg und helle Seite passen exakt. Geprueft gegen
PyEphem: Winkel der hellen Seite zum Zenit -65,7/-58,8/-119,2 gegen
-66,0/-58,9/-119,5 Grad (03.10. 08:20, 15:00; 04.10. 07:00). Hoehe
`PL_KARTE_TOP` + 2R + 26 (Raeder und "Jetzt" liegen darueber). `plTexF`
(Planetenportraets) ist jetzt top-level; der Fuss von drawPlaneten (Raeder,
Legende) ist die innere Funktion `plTail()`, die Karte ruft sie auch. Kompass
in der Karte: Speiche in Blickrichtung, Ring auf der Hoehe. Am iPhone nicht
geprueft.

v4.99 (Nutzer): dritte Ansicht BLICK ("durchs Handy", `plBlickZeichnen`,
`pl_ansicht`="blick"). Gnomonisch wie ein Kamerabild, 60 Grad breit
(`PL_BLICK_FOV`), Mitte = Kompassrichtung + Hoehe der Oberkante (Eichung gilt),
oben = zum Zenit; die Drehung des Handys um die eigene Achse (gamma) wird
nicht ausgewertet. Grosskreise = Geraden (Horizont waagrecht, Lichtweg gerade),
nichts gespiegelt - die Sichel steht wie am Himmel. Ohne Kompass steht die
Mitte auf dem gewaehlten Ziel, sonst Mond, Sonne, hellster Planet, sonst S 20
Grad (`plBlickMitte`, Hoehe 12-80 Grad). Mond, Sonne, gewaehltes Ziel ausserhalb:
Pfeil am Rand mit Winkelabstand. Zeile "Handy zeigt SSO 160 Grad - Hoehe 35"
steht in `#plInfo` (im Bild ueberdeckte sie die Richtungsbeschriftung).
Lichtweg-Erklaerung sagt jetzt "Mond unter dem Horizont", wenn er unten ist.
Getestet nur mit gesetzten Kompasswerten im Browser, nicht am iPhone.

v5.00 (Nutzer: "als laege das Handy auf dem Tisch", Blick von unten ins Handy
"unintuitiv"): Himmelskarte jetzt von OBEN gesehen - N oben, O RECHTS wie eine
Landkarte (`plKartePkt`: x = cx + r sin(az - rot)). Mit laufendem Kompass
dreht sie mit (`o.rot` = Blickrichtung, oben = vorn; gegen die Richtung
geprueft: Blick W -> S links, N rechts). Der Mond ist dadurch seitenverkehrt
zum Himmel (die Karte ist das Spiegelbild); die Sichel wird weiter aus der
Karte gerichtet und passt zum Lichtweg. Die Erklaerzeile sagt das und
verweist fuer den echten Anblick auf "Blick". Nach v4.99 kam laut Regel v5.00.

v5.01 (Nutzer, 04.10. 07:40: "den Ortungskreis sieht man hinter dem Schild
nicht"): Im Panorama liegen Kompass-Strich, Hoehenlinie, Ring und
Beschriftungen jetzt auf dem Overlay (`planetenSunCv`, VOR Raedern und
"Jetzt"), Ring Radius 16 statt 9 (der Mond hat 12,5 und deckte ihn ganz zu).
Liegt die Hoehe in der oberen Zone, steht "Hoehe 64 Grad" direkt neben dem
Ring statt am Rand unter dem Zeitrad.

v5.02 (Nutzer, 04.10. 12:27, Handy flach auf dem Buergersteig der
Weiherstrasse, OSM-Richtung 177,5 Grad): iOS-Kompass 178 Grad, App 188 Grad
"geeicht". Ursache: eine gespeicherte Eichung (`pl_eich`, rund -10 Grad aus
frueheren Tipps im Eichtest) - sie bleibt, bis "Eichung aus" gedrueckt wird;
"Loeschen" nahm nur die Messpunkte weg. Jetzt: "Loeschen" nimmt Punkte UND
Eichung weg (Rueckfrage nennt beides), der Kompassknopf zeigt die Groesse
("geeicht 10 Grad"). Kalibrierhilfe ohne Himmel: Handy flach an einer
geraden Strasse anlegen, deren Richtung bekannt ist (Weiherstrasse 177,5 /
357,5 Grad geografisch, aus OSM-Weg 4910338, 94 m gerade).

## Regenradar (v4.45)

Eigener Abschnitt `radarSec` (Klapp-Schluessel `radar`), laedt erst beim
Aufklappen, danach hoechstens alle 5 min. Bright Sky `/radar`, format=plain
(der Browser holt es gzip - trocken rund 1 KB, sonst einige hundert KB),
50 km um den Ort (+6 km Rand), eine Stunde zurueck bis zwei voraus, 5-min-Takt.
Entscheidungen des Nutzers (27.09.2026): Quelle Bright Sky statt DWD-WMS-Bild,
50 km, Film mit Schieber.

**Projektion:** Das Radarraster ist polar-stereographisch, die Esri-Kacheln
Mercator. `rkStereo(lat,lon)` rechnet nach dem proj-String der Bright-Sky-Doku
(lat_ts 60, lon_0 10, WGS84, x_0/y_0 aus der Doku); Pixelmitte Spalte c bei
x=1000c, Zeile r bei y=-1000r, Zeile 0 = Norden. Geprueft gegen die vier
Gitterecken der Doku, die Ecken der Antwort und `latlon_position`: 0,0 m.
Je Bildschirmpixel (halbe Aufloesung) wird die Zelle einmal nachgeschlagen
(`RK.karte`), jedes Bild ist dann nur ein Nachschlagen. Farbe nach
`radarBoden()` (geeicht), Regen ja/nein nach der rohen Rate (>= 0,1 mm/h).

**Scheinechos (v4.46, `rkEntstoeren`):** Anlass Norden, 27.09.2026 - ein
Fleck mit "31 mm/h" stand stundenlang an der Emsmuendung (Windparks
Eemshaven/Delfzijl, rund 8 km vor dem DWD-Radar Emden) und wanderte in der
Vorhersage als Regen weiter. Filter: (1) Maske = in der gemessenen Stunde in
>= der Haelfte der Bilder nass (3x3-Nachbarschaft) UND allein (11x11-Fenster
im Mittel <= 25 nasse Zellen), eine Zelle breiter; (2) in der Vorhersage
wandert die Maske mit (Versatz je Bild <= 3 Zellen, der die meisten nassen
Zellen deckt); (3) Einzelpunkte <= 2 Zellen fallen in allen Bildern weg.
Norden: Vorhersage 150 -> 15 nasse Zellen (erster Test), im Browser danach 0.
Grenze: ein echter Schauer, der eine Stunde auf demselben km2 steht, faellt
mit weg. Seit v4.68 ist auch der Balken "Niederschlag 2 Std" (und damit die
Kachel "Regen") gefiltert: `loadNowcast` holt 7 km Umkreis (15x15 Zellen)
und die letzte Stunde dazu, `renderNowcast` laesst `rkEntstoeren` darueber
laufen und liest danach die Mittelzelle (`_nowStoer` = Zahl der Stellen).
Vorher: 1 km, nur ab jetzt, ungefiltert - an der Kueste "Regen jetzt" durch
ein Windpark-Echo, das die Karte schon ausblendete.

v4.88 (Nutzer-Vergleich mit WetterOnline, 01.10.2026 07:04): ZWEI Fehler.
(1) Der Filter loeschte echten Regen. Im 15x15-Fenster des Balkens galt
Niesel der letzten Stunde als "fest und allein" (das Fenster ist zu klein, um
Nachbarschaft zu sehen), und in der Vorhersage suchte sich die mitwandernde
Maske (+-3 Zellen je Bild, kumulativ) genau den ankommenden Regen: Balken
07:45-09:00 trocken, roh durchgehend 0,12-0,72 mm/h. Auch auf der Karte
(70 km) verschwanden rund 1 % der nassen Vorhersagezellen, im 7-km-Fenster
28 %. Jetzt loescht `nulle` je Bild nur, wenn ein Ring von 3 Zellen um die
(verschobene) Maske hoechstens 25 % nass ist (ab 8 Ringzellen). Ein
Windpark ueber trockenem Meer faellt weiter weg; steckt er in echtem Regen,
bleibt er stehen. Den Fall Norden (27.09.) konnte ich nicht nachspielen -
Bright Sky liefert nur die letzten Stunden; am 01.10. regnete es dort
flaechig, alter und neuer Filter liessen fast alles stehen.
(2) Ueberschrift "Regen in 5 Min · ~5 Min lang" beschrieb einen einzelnen
Balken und verschwieg 85 min Regen danach. `nowEreignisse()`: nasse Schritte
zu Ereignissen, Luecken bis 15 min ueberbrueckt; regnet es jetzt, zaehlt das
Jetzt-Ereignis (mit "in X Min maessig", wenn danach ein groesseres kommt),
sonst das GROESSTE (Summe der Bodenrate). Ueberschrift, Staerke und Kachel
"Regen" nutzen dieselben Ereignisse; "haelt ueber 2 Std an", wenn es bis
zum Ende reicht. Balken "jetzt" ist blass (`.bar.blass`), wenn er ueber 0,1,
aber unter der Jetzt-Schwelle (0,25 bei trockener Station) liegt - vorher
blau, ohne mitzuzaehlen.

**Grenzen (v4.89, Nutzer: "zur Orientierung, haben die anderen Karten auch"):**
Staats- und Landesgrenzen in Radar- UND Wolkenkarte (`grenzenZeichnen`, vor
den Orten, ueber dem Regen; v4.90 (Nutzer): SCHWARZ 1,4 px, Staat 1,9 px,
auf hellem Saum 40 % - v4.89 war weiss auf dunklem Saum). Daten `grenzen.json` (136 KB, gzip 54 KB), gebaut von `tools/grenzen.py`
aus BKG VG250, Ebene LI, AGZ 1+2, Douglas-Peucker 100 m, Koordinaten in
1e-4 Grad als Differenzen. Geladen beim ersten Zeichnen, danach zeichnen
beide Karten neu; nur Linien, deren Rahmen das Fenster schneidet (3,8 ms je
Radarbild im Test). NICHT VG2500: lag um Wettenberg bis 1,8 km neben VG250
(90 % unter 581 m), auf der 130-km-Karte bis 5 px. Quellvermerk "Grenzen ©
GeoBasis-DE / BKG (2026)" steht unter beiden Karten (Pflicht nach
dl-de/by-2-0, siehe LIZENZEN.md). Nebenbei: Ortsnamen bekamen
`lineJoin="round"` - die schwarze Kontur zog an M, N, W, A Gehrungsspitzen
("Marburg", "Nidda", "Weilburg"). Ausland zeigt nur die deutsche
Staatsgrenze; Grenzen zwischen Nachbarlaendern fehlen.

**Kein Pfeil (v4.92, Nutzer: "sieht aus wie eine Ortsangabe"):** Unter 3 km/h
statt weisser Beschriftung ein dunkler Kasten wie die Zeitanzeige: "Kein Pfeil
– Regen zieht kaum" unter dem Standort; die Zeile unter der Karte sagt dann
"Kein Pfeil: der Regen bewegt sich kaum (unter 3 km/h ...)" statt "Zug nach S,
0 km/h". Anlass 03.10. 09:20 Nebel: 40-216 Zellen mit 0,1-0,2 mm/h standen
eine Stunde still (Niesel aus dem Nebel, Wind 6 km/h) - 0 km/h war richtig
gemessen, sah aber nach Fehler aus.

**Zugpfeil (v4.47, `rkZug`/`rkZugZeichnen`):** Das Radarbild von vor 30 min
wird bis 30 Zellen verschoben, bis es die nassen Zellen von jetzt am besten
deckt (>= 30 Zellen, Deckung >= 30 %); sonst jetzt -> +30 min aus der
Vorhersage; ohne Regen der Wind in 700 hPa (Open-Meteo, `rkWindZug`). Laeuft
NACH dem Scheinecho-Filter - ein stehender Windpark taeuschte sonst 0 km/h
vor. Gitternord weicht um (Laenge - 10) Grad ab, die Nordrichtung am Ort
kommt aus `rkStereo`. Pfeil durch den Standort, Striche stromauf: "was dort
ist, erreicht dich nach dieser Zeit". Stunden, solange zwei Striche ins
Bild passen, sonst 30 bzw. 15 min; hoechstens vier Striche. Geprueft nur an
einem echten Schauer (Giessen 27.09. 17 Uhr: Radar 55 km/h nach 82 Grad,
700 hPa 47 km/h nach 61 Grad) und kuenstlichen Bewegungen.

v4.48: Messung aus ALLEN 10-Minuten-Paaren der gemessenen Stunde (Versatz
bis 12 Zellen, Deckung >= 30 %), Median der Komponenten; Rueckfall die
Vorhersage jetzt -> +30 min, dann 700 hPa. Anlass: kurzlebige Schauer bei
Giessen (225 -> 31 Zellen in 30 min) - der 30-min-Vergleich fand nur 10 %
Deckung, die App schrieb "kein Regen im Bild", obwohl der Film Regen zeigte.
10-min-Paare: 40-46 km/h nach 63-67 Grad, App 43 km/h nach 64 Grad,
700 hPa 46 km/h nach 65 Grad. Andere Radar-App zum selben Zeitpunkt:
Richtung rund 70 Grad. Der Hinweis unterscheidet jetzt "kein Regen im Bild"
von "zu wenig Regen fuer eine Messung".

v4.49 (Wunsch des Nutzers): Ausschnitt = Wolkenkarte (`WOLK`, rund
130 x 110 km, `rkFenster`), Abfrage-Radius `rkAbfrageKm()` deckt das Fenster
plus 8 km; rund 1,6-mal mehr Daten als bei 50 km. Die Ortsbeschriftung ist
jetzt `wolkOrteZeichnen()` und wird von beiden Karten benutzt - gleiche Orte
an gleicher Stelle. Am Pfeil nur noch die Zeitstriche (nur solche, die im
Bild liegen); Richtung und Tempo stehen in der Zeile unter der Karte. Kein
25-km-Ring mehr. Zeitkaestchen oben rechts (links oben steht Kreuztal).

v4.50 (Wunsch des Nutzers): EINE Karte "Wolken & Regen" mit Umschalter
Wolken | Regen | Beides (`karteModus()`, gemerkt als `karte_modus`,
Voreinstellung Regen). Der Block `wolkenSec` liegt jetzt IM Abschnitt
`radarSec` und ist kein eigener Klapp-Abschnitt mehr (aus `KLAPP_ABS`
entfernt); sein Titel ist ausgeblendet, `renderWolken` schreibt aber weiter
die Standzeit hinein (die Radarzeile liest sie dort). Sichtbarkeit per CSS
ueber `#radarSec[data-modus]`. "Beides": `wolkEbene()` (die weisse Ebene
der Wolkenkarte, genau das WOLK-Fenster) wird im Radar unter die
Regenfarben gelegt; die Wolkenregler bleiben sichtbar und zeichnen ueber
`drawWolken()` auch das Radar neu. In "Wolken" wird kein Radar geladen. v4.51: Radarkarte mit
demselben Innenabstand (Standard-`.nowcard`) und Radius wie die Wolkenkarte
und ohne Abdunkeln des Satellitenbilds - vorher war sie breiter (andere Orte
fielen weg) und dunkler. Beide jetzt 350 x 326 px im Test.

v4.52 (Nutzer: Variante B): In "Beides" bewegen sich die Wolken im Film mit.
Die Wolkenabfrage (`wolkenURL`) holt zusaetzlich `hourly` mit
`past_hours=2&forecast_hours=3` - in DERSELBEN Abfrage, kein weiterer Abruf;
Cache-Schluessel deshalb `wolkCache5`. `renderWolken` baut `_wolkStunden`
(Zeiten ueber `utc_offset_seconds` in echte Zeitpunkte). `wolkEbene(zeit)`
blendet zwischen den beiden umgebenden Stunden und verschiebt jede mit dem
Zugpfeil bis zum Bildzeitpunkt; am Rand wird der Randwert fortgesetzt. Die
reine Wolkenansicht nutzt weiter die aktuellen Werte (`wolkEbene()` ohne
Zeit). Getestet nur mit nachgebauter Open-Meteo-Antwort, weil der
Prueframer an dem Tag ins Tageslimit von Open-Meteo lief (HTTP 429) - am
Geraet mit echten Daten noch ansehen.

v4.61 (Nutzer, 29.09.2026): "Beides" wieder entfernt - "bringt nicht so viel".
Nur noch Wolken | Regen; gespeichertes "beides" wird zu "regen". Der Code
(`wolkEbene(zeit)`, `_wolkStunden`, hourly in `wolkenURL`) ruht und laesst
sich zuruecknehmen, indem der Knopf wieder ins HTML kommt und `karteModus()`
"beides" wieder zulaesst. v4.69: der ruhende Code ist ENTFERNT (Stundenwerte in
`wolkenURL`, `_wolkStunden`, Zeit-Zweig in `wolkEbene`, Beides-Zweige in
Radar, Hinweis und CSS); Cache-Schluessel jetzt `wolkCache6`. Zurueckholen
aus `wetter-giessen-v4_68.html`.

v4.53: Orte unter dem Zugpfeil fallen weg (Nutzer: "Herborn kann man unter
dem Pfeil nicht lesen"). `rkZugZeichnen(...,true)` zeichnet nichts und
liefert die belegten Flaechen (Linie +-8 px, Striche, Zeitbeschriftungen);
`wolkOrteZeichnen(x,P,W,H,sperr)` laesst jeden Ort weg, dessen Punkt
hoechstens 8 px daneben liegt, und legt keine Beschriftung darauf.

v4.54: Zeitkasten oben rechts immer gleich breit (Nutzer). Ein unsichtbarer
Platzhalter "00:00 in 188 min · Vorhersage" liegt per CSS-Grid in derselben
Zelle wie der echte Text; `el('rkZeit').textContent` enthaelt deshalb beide.
v4.55: Text linksbuendig - die Uhrzeit steht immer an derselben Stelle (Nutzer).

v4.57 (Nutzer, Norden 28.09.2026): Pfeil zeigte 6 km/h nach O, der Wind in
3 km Hoehe blies mit 72 km/h nach NO (Wind-App des Nutzers: 70 km/h). Die
Radarechos lagen schwach ueber der Nordsee (Windparks/Meeresechos), wuchsen
und schrumpften an Ort und Stelle; auch ohne die fest stehenden Zellen kamen
nur rund 25 km/h heraus. Zwei Aenderungen: (1) Gegenprobe `rkZugPruefen()`:
der 700-hPa-Wind wird jetzt IMMER geholt (je Ort 30 min zwischengespeichert);
ab 20 km/h Hoehenwind gilt der Wind, wenn das Radartempo unter einem Drittel
liegt oder die Richtung um mehr als 90 Grad abweicht (`RK.zug.verworfen`,
der Hinweis nennt das verworfene Radartempo). (2) Suchbereich 20 statt 12
Zellen je 10 min (bis 120 km/h); ueber 800 nassen Zellen eine gleichmaessige
Stichprobe, damit grosse Regenflaechen nicht bremsen (Norden: 36 ms).

v4.60 (Nutzer, Norden 29.09.2026, Vergleich mit anderer Radar-App ~50 km/h
nach NNO): App zeigte 22 km/h NO aus dem Radar. Ursache: breites Regenband
mit 3400 nassen Zellen - verschoben oder nicht deckte es sich fast gleich gut
(82 % gegen 80 %), der Median fiel auf 13-22 km/h. Neu: ueber 600 nassen
Zellen werden nur die KERNE verfolgt (Schwelle = 600. staerkster Wert in
Bild A, dieselbe fuer B). Alle 11 Paare dann (-7,5) Zellen je 10 min =
52 km/h nach 33 Grad; 700 hPa 44 km/h nach 28 Grad. Unter 600 nassen Zellen
unveraendert 0,1 mm/h. Stichprobe jetzt bis 1500 Kernzellen; 88 ms.

v5.43 (Nutzer, Bildschirmfilm 24.10. 21:56: "Macht der Pfeil Sinn, so wie die Wolken
ziehen?"): Pfeil "nach NO, 28 km/h aus dem Radar", im Film rueckte ein Nord-Sued-Band von
WESTEN heran (Ostkante ~40 km/h nach O, nachgemessen je Zeile). ZWEI Fehler der Messung:
(1) Sie zaehlt nur, wie viele nasse Zellen aus A in B landen. Schiebt sich ein Band von
aussen ins Bild, waechst die nasse Flaeche und A landet bei JEDER kleinen Verschiebung ganz
in B - Gleichstand, 0 gewinnt (22:20: "0 km/h", verworfen, Hoehenwind 59 km/h NO). (2) In
der Stunde davor stand nur schwaches Gekruemel im Bild, das mit dem Wind nach NO zog.
Jetzt ZUERST `rkZugVorhersage(fr)`: die DWD-Vorhersage verschiebt das Feld selbst (= der
Film ab jetzt), gemessen wird nur der Versatz - normierte Korrelation von log(1+10 mm/h),
15-min-Schritte ab dem Bild "jetzt" (bis 7), grob auf 3-km-Bloecken +-10 (bis 120 km/h),
fein +-3 Zellen, je Schritt Korrelation >= 0,5, Median ab 2 Schritten. Messung der
gemessenen Stunde und der alte 30-min-Rueckfall bleiben dahinter, die Gegenprobe mit dem
Hoehenwind (v4.57) bleibt. Geprueft 24.10. 22:20 an 15 Orten (Bright Sky direkt):
Korrelation 0,82-0,99, gleich der vollen Suche (Wettenberg 40/83 Grad gegen 40/86, Koeln
40/93 gegen 44/92, Freiburg 20/99 gegen 20/99); alte Messung dort 0 km/h (Wettenberg,
Freiburg), 69 statt 44 (Koeln). Live Wettenberg 44 km/h nach O, im Film erreicht die Kante
am "1 h"-Strich den Ort nach ~1 h. 36-88 ms je Aufruf (Chromium). Bei langen Baendern
zeigt der Pfeil die Bewegung QUER zum Band - Zellen IM Band ziehen oft mit dem Wind
schraeg (hier NO), fuer "wann kommt der Regen" zaehlt nur die Querbewegung.

**Bewusst NICHT gemacht (04.10.2026, Nutzer):** Zugpfeil in der Wolkenkarte.
Wolken ziehen je Hoehe verschieden (tief 850 hPa, mittel 700, Cirrus 300 hPa -
oft doppelt so schnell und 30-90 Grad anders), ein zweiter Pfeil neben dem
Radarpfeil haette mehr verwirrt als geholfen. Grundsatz des Nutzers: Auftraege
ueberdenken und Dinge, die den Laien verwirren, lieber nicht bauen.

## Warnungen aufs Handy: gebaut und wieder entfernt (25./26.10.2026)

Nutzer am 25.10.: "wenn die Warnung reinkommt eine Mitteilung aufs Handy". Gebaut als `warnung.py` in der RADOLAN-Schleife
(Takt 15 min, Bright Sky /alerts fuer feste Orte -> ntfy.sh, Stand im Zweig `warn-stand`, Kanal im Secret `NTFY_TOPIC`),
getestet mit eigenem Testkanal. Das Secret wurde nie angelegt; am 26.10. entschied der Nutzer: "Das mit den Warnungen
lassen wir - dafuer gibt es andere Apps, sie werden ja ganz oben angezeigt." Entfernt: `warnung.py`, `warnung.json`, die
Schritte in `radolan.yml` (wieder der Stand vom 20.10., Abruf :07/:37). Einen Zweig `warn-stand` gibt es nicht - ohne
Secret wurde nie ein Stand gesichert (am 26.10. nachgesehen). Zurueckholen aus Commit 246d49b. Die Warnkarten IN der App (Bright Sky /alerts, `?warntest`) bleiben.

## Rasen-App (Ordner `rasen/`, ab 26.10.2026)

Nutzer: "als separate App bauen - fuer die Wetter-App wird das zu komplex" (Auftrag: Rasenwachstum in mm/Tag,
naechster Maehtermin, Eichung aus gemessenen Hoehen). EIGENE App unter `https://luperttrading-lab.github.io/wetter/rasen/`
(eigenes Icon/Manifest, Speicher `localStorage.rasenApp`, mehrere Flaechen). Der Rasenteil der Wetter-App (`rz*` in
index.html) bleibt vorerst unveraendert; `planer.js` ist ein Port davon. Dateien: `index.html` (UI), `modell.js` (reines
Wachstumsmodell, Node-testbar), `wetter.js`, `planer.js`, `MODELL.md` (Formeln, 45 Parameter mit Herkunft, Grenzen,
Quellen), `README.md`, `test_modell.js`, `test_app.py`. Gebaut am 25./26.10. per Workflow: 3 Modellentwuerfe -> Synthese ->
Kritik, parallele Implementierung gegen einen Vertrag, Integration, 2 Pruefrunden (Modell/Code/UX, je Fund 2 Skeptiker).
VERSIONIERUNG: eigene Nummer `r1.xx` oben rechts in rasen/index.html UND `?v=1.xx` an den drei `<script src>` (Cache);
KEINE Kopie-Dateien wie bei der Wetter-App, keine Aenderung an version.json. Bei jeder Aenderung an rasen/: `node
rasen/test_modell.js` gruen, `python3 rasen/test_app.py stub` (Server 8899 in der Repo-Wurzel; Screenshots nach
$RASEN_SHOTS), dann commit + merge nach main wie gewohnt. MODELL (Kurz): Hoehe(t+1) = Hoehe(t) + Gmax*k*fT*fW*fL*fN;
Gmax 4 mm/Tag (Schaetzwert, Anker = Wetter-App gd 60: 10/15/20 Grad -> ~20 mm in 7 Tagen), fT Gauss Topt 19 / sigma 7
(PACE-Turf-Form), fW FAO-56-Bodenspeicher (Sand 22 / Lehm 39 mm, p 0,45, Kc 0,9), fL Saettigung 6 MJ, fN Duengestufe mit
Puls 42/90 Tage, Deckel 150 mm. Eichung = Kalman in ln k (nur k ist aus Hoehen lernbar), Huber 1,6, Ausreisser 0,35-2,8
(n<2: 1/4-4), Band 80 % (+-50 % ungeeicht). Termine: Ein-Drittel (1,5 x Schnitt), Zielhoehe, Wetterfenster aus planer.js.
BEKANNT/OFFEN: Open-Meteo aus dem Pruefstand zeitweise nicht erreichbar (SSL-EOF) - die App faellt dann auf Klima +
"Erneut versuchen" zurueck, Bilder mit vollen Daten kommen aus `test_app.py stub`; ntfy-Erinnerung nur beim Oeffnen der App
(Delay bis 3 Tage, nicht zuruecknehmbar); Sommerzeit-Versatz der Open-Meteo-Stunden wie in der Wetter-App; `test_app.py stub`
meldet "Fehlerfall: Erneut versuchen" rot - Artefakt der eingefrorenen Uhr, im Browser stimmt die Box (geprueft 26.10.); Rasentyp/
Boden/Duengung nur als Stufen. Verbindlicher Bauvertrag lag im Scratchpad (vertrag.md) - Inhalt steht sinngemaess in
README.md und MODELL.md.

## Sonnenkarte im UV-Abschnitt (v4.56)

Die Karte "Sonne" (Bogen, Auf-/Untergang, Sonnenstunden) stand als letzte
Karte in "Details". Seit v4.56 steht sie ganz oben im Abschnitt, der jetzt
"Sonne, UV & Vitamin D" heisst (Klapp-Schluessel weiter `uvvitd`), VOR dem
Schalter Gestern|Heute - sie zeigt nur heute. Eigenes Gitter `gridSonne`,
gefuellt beim Bau des Hauptgitters; `gridUv` entsteht getrennt mit den
UV-Daten. Das Hauptgitter nimmt `uvSec` das `hidden` ab, damit die Sonne
auch ohne UV-Daten erscheint.

## Das UV-Modell: wo die Zahlen herkommen

Die Herleitungen stehen ausfuehrlich als Kommentare in `index.html`. Hier nur,
was ein neuer Chat wissen muss, bevor er etwas daran aendert.

Zwei Kurven, zwei ganz verschiedene Wege:

- **Schwarze Glocke ("max. moeglich")** = CAMS-Klarhimmel von Open-Meteo,
  korrigiert mit `uvCamsFaktor()`: Geo-Korrektur nach Breite und Hoehe
  (`0,9506 + 0,0128*(Breite-50) + 0,0538*Hoehe[km]`, seit v4.31 gefittet gegen
  MESSUNG/CAMS an 28 BfS-Stationen) mal dem **Stationsfaktor** aus
  `uv-station.json`. Fuer Wettenberg: 0,969 x 1,078 = 1,045.
  **Dieselbe Formel steht in `uv_klarcheck.py` (`cams_faktor`)** - beide
  muessen gleich bleiben, sonst misst der Stationsfaktor die Differenz der
  Formeln statt der Geraete.
- **Bunte Saeulen** = Glocke x Durchlass^`UV_K_EXP`. Der Durchlass ist
  gemessen: DWD-Globalstrahlung im 10-Minuten-Takt (`solar10`) geteilt durch
  die Klarhimmel-Globalstrahlung. **Nichts davon kommt vom BfS** - dass die
  Saeulen und das amtliche Bild darunter dieselben Zacken zeigen, sind zwei
  unabhaengige Messgeraete an derselben Station unter denselben Wolken.

**Claude-Sichtung der UV-Action (geplante Aufgabe im Konto, nicht im Repo):** lief taeglich vom 04.09. bis 28.10.2026,
liest nur `uv_klarcheck.log` / `uv-station.json` und meldet sich bei klarem Tag, neuem Stationsfaktor, Waechter-Alarm oder
gescheiterter Action. Am 28.10. (Nutzer: "im Winter sind die UV-Werte sowieso schwach") umgestellt auf WOECHENTLICH,
montags 19:23 Uhr, nur April bis September (`CRON_TZ=Europe/Berlin 23 19 * 4-9 1`), erster Lauf Mo 05.04.2027; sie liest
dann die Laeufe der ganzen Woche aus der Git-Historie. Der erste Lauf im April (1.-7.) ist eine WINTERBILANZ seit 28.10.
und meldet sich immer (Nutzer: "den ganzen Winter mit auswerten"). Die GitHub Action selbst rechnet weiter taeglich, auch im Winter.

### v4.70: Prognosesaeulen im UV-Bild

Rechts von der Messung (ab Ende der 10-Minuten-Werte, sonst ab jetzt) blasse
Saeulen (`UV_PROG_ALPHA` 0,3, gestrichelte Oberkante, keine Punkte) fuer den
Rest des Tages. Durchlass = Bright Sky `solar` (MOSMIX, Stunde VOR dem
Stempel) / Mittel von `gClear` ueber dieselbe Stunde, zwischen den
Stundenmitten linear, dann `uvKurveD` wie bei der Messung (`uvProgStd()`, aus
`chartRows`). Ergebnis in `window._uvProg` ({max, t, ab}). Ausserhalb
Deutschlands kein `solar` -> keine Prognose. Anlass: Open-Meteos `uv_index`
(CAMS, "mit Wolken") lag am 30.09. bei 3,35 gegen 3,4 klar - die Wolken
wirken darin kaum, die Kachel "UV heute" zeigte so faktisch den Klarwert.
v4.71: Kachel "UV heute" (`kzUvHeute`), vom Nutzer gewaehlt (30.09.2026):
vor Aufgang und vormittags bei UV < 0,5 "3,1 erw." / "klar 3,5"; tagsueber
"1,6 jetzt" / "erw. 3,1" (v4.72, vorher "max ~3,1"), sobald die Prognose fuer den
Rest unter dem Gemessenen liegt "max 3,2" ohne Tilde; nachmittags UV < 0,5
"3,3 gem." / "Tagesmax"; nach Sonnenuntergang "UV MORGEN" "3,1 erw." /
"klar 3,6" (`kzUvMorgen`: Stundenklarwert x `uvKurveD(uvProgK(t))`, dafuer
Luftabfrage `forecast_days=2`). Erwartet = max(gemessen, Prognose Rest).
Die Tageswerte rechnet seit v4.74 `uvTagRechnen()` SELBST (Glocke
`makeSunBell`, Messung `solar10Werte`, Prognose `uvProgK`, 5-min-Schritt;
gegen drawUV auf 0,01 gleich). Bis v4.73 las die Kachel `window._uvHeute`
aus `drawUV` - lief sie vor dem ersten Zeichnen, stand "3,6 max / maessig"
(Klarwert) statt "3,2 erw." da (Nutzer, 30.09. 07:55). `drawUV` schreibt
`_uvHeute` weiter und ruft `kzRender`, wenn sich eine Zahl aendert. Ohne
Prognose steht jetzt "3,6 klar" statt "3,6 max". `kzUvJetzt()` nimmt jetzt die letzte
10-Minuten-Messung (wie das Abzeichen), Open-Meteo nur noch als Rueckfall -
das gilt auch fuer die Kachel "Sonne / UV". "klar" = `uv_index_clear_sky`.
Geprueft mit verstellter Uhr am 29.09.: 06:30 3,1 erw.; 10:30 1,5 jetzt /
max ~3,1; 13:15 2,5 jetzt / max 3,2; 15:30 1,4 / max 3,3; 18:15 3,3 gem.;
20:00 UV morgen 3,1 / klar 3,6. Ohne Prognose (Ausland) wie bisher der
Klarwert.
v4.87 (Nutzer): Nach Sonnenuntergang bis MITTERNACHT zuerst noch "UV heute"
"3,3 gem." / "Spitze 13:15" (gemessenes Tagesmaximum), im Wechsel "UV morgen"
"1,9 erw." / "klar 3,5". Ab Mitternacht gilt der Morgenzweig des neuen Tages
("erw." / "klar", Zusatz "Spitze"). Ohne Messung (Ausland) wie bisher nur
"UV morgen". Geprueft 30.09. 20:45 mit echten Daten und Uhr 01.10. 00:30.

### Prognose gegen Messung (uv_prognose.py, ab 30.09.2026)

Stimmt "erw." in der Kachel "UV heute"? Am 30.09. sagte die App morgens 3,1,
gemessen wurden 3,3 - ein Tag, kein Beleg. `uv_prognose.py` (Workflow
`uv-prognose.yml`, 07:20 und 22:05 Ortszeit) oeffnet die LIVE-APP in headless
Chromium und liest `uvTagRechnen()` / `kzUvMorgen()` aus - genau der
Rechenweg, den der Nutzer sieht, kein zweites Modell in Python. Morgens:
erwartetes Tagesmaximum (`erw_tag`), Klarwert; abends: gemessenes Maximum und
die Erwartung fuer MORGEN (wird beim naechsten Tag als `vortag` verbucht - so
zeigt sie die Kachel ab Sonnenuntergang). Log `uv_prognose_log.json`, darin
`_auswertung` (Bias, Streuung, mittlerer Fehler, Bias in %; `--auswerten`
lokal). Unter etwa 10 Tagen unbelastbar. Grenzen: (1) Ein Handstart des
Workflows nach Sonnenaufgang erfasst nur den Rest des Tages (`erw_tag` nimmt
das schon Gemessene hinzu). (2) Antwortet Open-Meteo dem geteilten Runner mit
429, bricht der Lauf nach zwei Versuchen ab - dann fehlt der Tag, es wird
nichts Falsches eingetragen. Lokal getestet mit eingespielter Luftabfrage
(die eigene Abfrage der App scheitert im Pruefstand).

**20.10.2026: Laufzeiten repariert, Befund systematisch.** GitHub startete die
geplanten Laeufe 3-5 h zu spaet (07:20 -> 12:11, 22:05 -> 01:28 am Folgetag),
und die Rolle hing an der Uhrzeit: der verspaetete Morgenlauf verbuchte als
"gemessenes Maximum" den Stand VOR der Tagesspitze (20.10.: 1,46 statt ~2,1).
Jetzt entscheidet der SONNENSTAND (`fenster()`, Auf-/Untergang aus der App):
morgens bis 2 h nach Aufgang und solange gemessen < 0,5, abends ab 1 h vor
Untergang bis Mitternacht; ausserhalb wird nichts eingetragen. Je drei
Cron-Laeufe pro Fenster (:37/:43, nicht :00/:05). Neue Eintraege tragen
`gueltig`; alte Abendlaeufe vor 13:00 gelten als ungueltig (`_gilt`).
Ergebnis mit 12 gueltigen Tagen: Morgenprognose an ALLEN 12 Tagen unter dem
gemessenen Maximum (Vorzeichentest p ~ 0,0005), Bias -0,28 UV (-14 %), klare
Tage 1-5 %, Tage mit Wolkenluecken 25-40 %. Vermutete Ursache: Jensen - MOSMIX
`solar` ist ein Stundenmittel (Erwartungswert ueber Sonne und Wolke), die
Tagesspitze ein Maximum ueber 10-Minuten-Werten; E[max] >= max E. Naechster
Schritt (Nutzer zugestimmt, steht aus): Spitze aus Stunden mit erwarteter
Sonne (MOSMIX `sunshine` >= ~10 min) mit Klar-Durchlass rechnen, nur fuer die
Zahl "erw.", nicht fuer die Saeulen - dann 2-3 Wochen vorwaerts vergleichen.
ERLEDIGT in v6.06 auf anderem Weg (Potenz auf roh/klar, p = 0,6) - siehe die Notiz v6.06.

**AUSFALL 10.11.-20.12.2026 (behoben 21.12.):** v6.06 machte aus `const BFS_UV_STATIONS` ein `var`; `uv_klarcheck.py` und
`uv_durchlass.py` suchten woertlich nach "const" und brachen 41 Laeufe lang mit "BFS_UV_STATIONS nicht gefunden" ab. Die Tage
09.11.-19.12. fehlen in `uv_klarlog.json` und `uv_durchlasslog.json` fuer immer (das BfS haelt nur heute und gestern vor) - die
Winterbilanz im April hat diese Luecke. Jetzt `(?:const|let|var)`. REGEL: wer eine Variable umbenennt oder umdeklariert,
sucht sie auch in den *.py-Skripten. Gleichzeitig scheiterte `muell_aurich.py` seit 30.11. (Listen statt Tupel aus json.loads,
nur wenn eine Strasse einheitlich ist UND schon eine alte Datei liegt - darum lief der erste Lauf); ausserdem verglich die
Stichprobe bei vereinten Strassen Tonnen, die das gepruefte Haus nicht hat (haette jede Woche einen vollen Lauf ausgeloest).
Beides fiel niemandem auf, weil fehlgeschlagene Laeufe nirgends gemeldet werden.

### Erledigt (v4.33): Vitamin D - zweite Flaeche fuer Sonne >= 45 Grad

Das Jahresbild zeigt jetzt zwei Flaechen: hellgruen UV >= 3 bei klarem Himmel,
dunkelgruen Sonne >= 45 Grad (Schattenregel). Beide Regeln sind Naeherungen und
irren in entgegengesetzte Richtungen: UV >= 3 ist bei flacher Sonne zu
grosszuegig (das Verhaeltnis Vitamin-D- zu Sonnenbrand-Wirkung ist nur ueber
UV-Index ~5,5 annaehernd konstant), 45 Grad ist zu streng (Webb/Kline/Holick
1988: in Edmonton, 52 Grad Nord, endet die Bildung erst im Oktober - Ende
September, bei rund 37 Grad Hoechststand, bildete sich noch Previtamin D).
Wettenberg: UV >= 3 an rund 205 Tagen, Sonne >= 45 Grad an 157 (4. April bis
7. September).

Das 45-Grad-Fenster wird GESCHLOSSEN berechnet (cos H0 = (sin 45 - sin phi sin
delta)/(cos phi cos delta)), nicht gesucht - 1,3 ms statt 125 ms fuers Jahr,
Abweichung zur Suche hoechstens 18 s.

**Die Falle dabei: `ortsMs()` und `std()`/`ortsStundeDez()` gehen durch die
Intl-Zeitzonenrechnung und kosten je Aufruf rund 0,2 ms.** In Schleifen ueber
366 Tage dominieren sie alles andere. Erledigt in v4.69: `vitdTag(d,K,off)`
nimmt den Tagesversatz aus `vitdJahr` mit und rechnet ohne `ortsMs`,
Beginn/Ende ueber `stdOff` statt `ortsStundeDez`. 267 -> rund 90 ms
(Chromium, Mittel aus 3), Ergebnis in Berlin und New York hoechstens 1 s
anders. Der Rest: `tzVersatzMin` je Tag (rund 30 ms) und die UV-Suche.

### Erledigt (v4.31): Breitenkorrektur neu, mit Waechter

Die alte Geo-Formel (`0,939 - 0,0199*(Breite-50) + ...`) war gegen die
DWD-*Prognose* gefittet, und die faellt nach Norden zu steil ab. Die
Stationsfaktoren haben den Fehler geschluckt: Stuttgart 0,930, Giessen 1,120,
Norderney 1,175, Cuxhaven 1,227 - einzeln plausibel, zusammen ein Trend von
+0,033 je Grad bei t = 3,6. An Orten ohne Station in der Naehe stand der Fehler
offen da: Kueste rund 15 % zu wenig UV, Alpen 7 % zu viel.

Neu gefittet gegen Messung/CAMS: a = 0,9506, b = +0,0128 +- 0,0081 je Grad,
c = +0,0538 +- 0,029 je km. **Sicher ist nur, dass -0,0199 falsch war** (vier
Standardfehler); die neue Breitensteigung ist nicht sicher von null
verschieden. `uv_klarlog.json` wurde dabei umgerechnet (verh x alt/neu,
schwarz x neu/alt), damit alte und neue Eintraege dieselbe Formel meinen.

**Der Waechter** in `uv_station.py` regressiert bei jedem Lauf die
Stationsmediane gegen Breite und Hoehe und setzt in `uv-station.json`
`"waechter": {"alarm": true}`, sobald |t| >= 3. Gegen das Protokoll von vorher
schlaegt er an (t = +3,6), gegen das umgerechnete nicht (t = -0,9 / -0,4). Steht
dort ein Alarm, gehoert die Geo-Formel neu gefittet - nicht die Faktoren
vergroessert.

### Erledigt (v4.38): die Saeulen lernen aus der Messung

Saeule = Glocke x f(Durchlass). f ist keine Formel mehr (`min(1,k)^p` mit
Deckel), sondern die **gelernte Kurve** aus `uv-durchlass.json`, Feld
`kurve.kurve` = Liste `[Durchlass, f, n]`. `uv_durchlass.py` bildet sie bei
jedem Klarcheck-Lauf (taeglich) neu: Median je 5-%-Band ab 30 Paaren, danach
monoton gemacht, gedeckelt bei 1,0. Die App (`uvKurveD`) interpoliert linear;
fehlt die Kurve oder ist sie unplausibel, gilt wieder die Potenz.

**Bezug wie in der App:** Jedes q wird vorher durch Geo-Korrektur x
Stationsfaktor x Tagesgang geteilt (`_korrigiert`). Stationen ohne Faktor
zaehlen mit 1, wie in der App. Damit ist der alte offene Punkt "rechnet gegen
das rohe CAMS" fuer die Kurve erledigt; `p_gesamt` rechnet weiter roh, wird
aber nur noch als Rueckfall gebraucht.

Stand 17 Tage, 15 326 Paare: bei voller Sonne f = 0,96, nicht 1,0 - darum
klebten die Saeulen an Sonnentagen an der Glocke. Guete, jeder Tag aus den
anderen vorhergesagt (steht im Klarcheck-Log, die 10-Uhr-Routine sieht sie):
Tagesbias Median alt -2,6 %, neu -0,6 %; typischer Fehler je 10 min 14,9 ->
14,3 %. Der Gewinn ist klein und sitzt bei Sonne; die Streuung von Tag zu Tag
(-10 bis +7 %) bleibt - die kommt von Ozon und Dunst, die die
Globalstrahlung nicht sieht.

Der Testregler "Saeulen stauchen" (v4.32) ist entfernt, ein gespeicherter
Wert `saeuleF` wird beim Start geloescht.

### Frueher offen: uv_durchlass.py rechnet gegen das ROHE CAMS

`q = Messung / Glocke` mit `glocke = cs_max * (mu/mu_max)^2,42` - ohne
Geo-Korrektur und ohne Stationsfaktor. Der Kommentar dort sagt "der kuerzt
sich", das stimmt aber nur fuer das Verhaeltnis innerhalb einer Station, nicht
fuer die Regression durch den Ursprung ueber alle Stationen. Die Aussagen aus
v4.28 ("gemessen nie ueber 1,0", "Luecke 8 % zu hoch") beziehen sich auf diese
rohe Glocke. Die Richtung bleibt, die genauen Prozente koennen sich um einige
Punkte verschieben.

### Erledigt (v4.26): der Exponent kommt jetzt aus der Datei

`UV_K_EXP` startet auf 0,669, aber `uvDurchlassLaden()` holt alle sechs
Stunden `uv-durchlass.json` und nimmt das Feld **`p_gesamt`** - EIN Exponent
ueber alle Sonnenschein-Klassen (Stand 14 Tage: 0,685 aus 10 741 Paaren,
r2 0,75). Die Klassentrennung bringt nichts, "volle Sonne" bleibt mit r2 0,21
unbrauchbar. Faellt die Datei aus oder liegt der Wert ausserhalb 0,35-0,95,
bleibt 0,669 stehen.

Wichtiger als der Wert ist, was dabei herauskam: Sagt man jeden Tag einzeln
mit dem Exponenten der anderen 13 vorher, schwankt der Bias zwischen -17 %
und +8 %. Der Wechsel von 0,669 auf 0,685 verschiebt ihn um 0,8
Prozentpunkte. **Am Exponenten ist nichts mehr zu holen.** Wer die UV-Saeulen
besser machen will, muss am Tag ansetzen, nicht an p.

`uv_durchlass.py --nur-auswerten` bewertet das Protokoll neu, ohne einen Tag
zu holen - der Sammellauf zieht rund 20 Stationsbilder und dauert Minuten.

### Erledigt (v4.26): der Stationsfaktor nimmt eine zweite Sonnenklasse

`MIN_SONNE` bleibt bei 0,90. Neu ist eine zweite Klasse 70-90 %, die **je
Station** zugelassen wird, wenn sie mindestens `MIN_TAGE_2 = 3` Tage hat und
ihre Streuung hoechstens `MAX_STREU_2 = 0,06` betraegt.

Die Mindestanzahl ist die halbe Regel, nicht Beiwerk: Ein einzelner Tag hat
Streuung 0,000 und saehe damit am vertrauenswuerdigsten aus. Schneefernerhaus
ist genau dieser Fall und liegt 17,5 % neben seinen sieben Klartagen. An den
24 Stationen mit beiden Klassen:

    ohne Mindestanzahl, SD<=0,06   18 zugelassen  Median 2,1 %  MAX 17,5 %
    ab 3 Tagen,         SD<=0,06    6 zugelassen  Median 0,8 %  max  3,4 %

Wettenberg steht damit auf 1,113 aus 7 Tagen statt 1,094 aus 1, und nicht
mehr vorlaeufig. Sonst betroffen: Andernach (1,097), Zingst (neu, 1,080).

### Erledigt (v4.25): der Tagesgang der Truebung

Die Klarhimmelglocke ist nicht mehr symmetrisch um den Sonnenhoechststand:
Faktor `1 + b*(Stunden seit Hoechststand)` mit `b = -0,0075/h`, geklemmt auf
+-6 %, angewandt in `uvCamsAnwenden`, `makeSunBell` und `physUvAt`.

**Nicht** der Wert aus `uv-durchlass.json` (-0,0094 +- 0,001): dessen Fehler
behandelt 2619 Punkte als unabhaengig, obwohl Punkte derselben Station am
selben Tag es nicht sind. Geclustert nach Tagen -0,0080 (SD 0,0125), nach
Stationen -0,0069 (SD 0,0086); 11 von 14 Tagen und 17 von 21 Stationen
negativ. Die Richtung steht, die Groesse nicht - das 95-%-Band der
Sechs-Stunden-Spanne reicht von -0,8 % bis -8,5 %.

Die Glocke braucht den Faktor extra: `makeSunBell` fittet A*mu^k an die
Stundenwerte, und mu ist symmetrisch um den Hoechststand - eine schiefe
Kippung kann diese Regression gar nicht abbilden.

### Erledigt (v4.28): die Saeule darf die Glocke nicht ueberragen

`UV_K_MAX` stand auf 1,40 und liess eine Saeule 25 % ueber der
Klarhimmelglocke zu. Am 22.09.2026 war das den ganzen Mittag zu sehen:
"Wolkendurchlass 106 %", Saeulen ueber der schwarzen Kurve, die amtliche
BfS-Messung daneben unter ihr.

**Ursache:** Wolkenraender verstaerken die *Globalstrahlung*, aber kaum das
*UV*. Der Pyranometer sieht bei Sonne durch eine Luecke die direkte Strahlung
plus Reflexion von den Wolkenflanken; das UV ist schon zur Haelfte diffus und
wird vom umstehenden Wolkenfeld zugleich beschnitten. Dazu wandte die App den
Exponenten bis 1,40 an, obwohl `uv_durchlass.py` ihn nur auf
`dl in (0,08 ; 0,97)` fittet.

Gemessen, 12 771 Paare aus 22 Stationen, Median Messung/Glocke:

    Durchlass   0,60-0,80  0,80-0,90  0,90-0,97  0,97-1,00  >1,00
    gemessen        0,757      0,851      0,894      0,920  0,938
    Modell alt      0,782      0,896      0,960      0,989  1,015

In **keinem** Band liegt der gemessene Median ueber 1,0.

### Geprueft (v4.68): "Sonne durch eine Luecke" - Korrektur lohnt nicht mehr

Nachgerechnet am 29.09.2026 gegen die GELERNTE Kurve (v4.38), 22 Tage,
Messung / Kurve, Durchlass ab 0,97:

    wirklich klar (alle Schichten <15 %)   n=1786  1,009
    Luecke (eine Schicht >= 15 %)          n=2504  0,985
    Luecke mit tiefen Wolken >= 15 %       n=1226  0,971

Die Kurve hat den Unterschied weitgehend geschluckt: aus 8 % sind 2,4 %
(klar gegen Luecke) geworden. Die Tagesmediane streuen im Lueckenfall von
0,88 bis 1,03 - ein Faktor fuer 2-3 % ginge im Rauschen unter und braeuchte
dazu Wolkenschichten je 10 Minuten in der App. Nicht eingebaut. Neu pruefen,
wenn die Tage deutlich mehr werden.

Frueher (v4.28, gegen die rohe Glocke):

Der Deckel nimmt die Spitze, nicht die Ursache. Bei Durchlass ab 0,97
trennen sich die beiden Faelle klar:

    wirklich klar (alle Schichten <15 %)   n=559   q = 0,971
    Sonne durch eine Luecke                n=1229  q = 0,918

Gegen ein Modell von 1,00 ist der zweite Fall 8,4 % zu hoch, der erste nur
3 %. Die Zutaten zur Unterscheidung liegen bereit: Sonnenminuten je zehn
Minuten aus `solar10`, Bewoelkung je Schicht von Open-Meteo (`wl`/`wm`/`wh`
stehen im Durchlassprotokoll schon drin). Ein Daempfungsfaktor nur fuer den
Lueckenfall waere der naechste Schritt.

### Erledigt (v4.27): die Radar-Eichung ist angeschlossen

`regenRadarLaden()` holt `regen-radar.json`, `radarBoden(mmh)` rechnet die
Radarrate in eine geschaetzte Bodenrate um. Drei Punkte, die jeder nachlesen
sollte, der daran arbeitet - ausfuehrlich im Kommentar bei
`radarSchwelleJetzt()`:

1. **Die Stufenfaktoren sind nicht monoton.** niesel 2,95, leicht 0,83, hart
   an der Grenze 0,5: Radar 0,49 ergaebe 1,45 mm/h, Radar 0,51 nur 0,42. Ein
   staerkeres Echo waere weniger Regen. Stattdessen eine stetige Potenzkurve
   durch zwei Anker, flach ausserhalb; die Bodenrate geht mit r^0,53. Der
   Lader prueft `1+b > 0` und verwirft die Eichung, wenn das Protokoll
   spaeter eine fallende Kurve liefert.

2. **Anker ist NICHT das Feld `faktor`.** Das ist der Median der Quotienten,
   und der ist nicht der Quotient der Mediane (niesel 2,95 gegen 1,90; leicht
   0,83 gegen 0,85). Er gehoert auch nicht an den Klassenmedian, weil der
   Quotient bei kleinem r am groessten ist. Genommen wird
   `mess_median / radar_median`.

3. **Der Faktor gilt nur, WENN es unten regnet.** `regen_radar.py` zaehlt nur
   Stunden mit >= 0,2 mm an der Station. Wie oft das Gegenteil eintritt,
   steht in derselben Datei unter `_boden_trocken`: bei Radar 0,10-0,25
   bleibt der Boden in 66 % der Stunden trocken. Darum bleibt die
   **Erkennung** auf den rohen Radarwerten (`radarSchwelleJetzt`,
   `NOWCAST_TH`, jeder Vergleich, der entscheidet OB es regnet), und geeicht
   wird nur, was als **Menge** dasteht.

Ohne geladene Datei ist `radarBoden()` die Identitaet.

### Offen: die Klasse "regen" hat erst 4 Paare

Oberhalb von 1,17 mm/h gilt flach der Faktor der Klasse "leicht" (0,85).
Sobald `regen` 30 Paare hat, gehoert ein dritter Anker in `regenRadarLaden()`.
Der Nieselanker ist mit Standardfehler 0,60 (n=34) ebenfalls noch grob.

## Zuletzt verwendete Orte (v5.14)

Nutzer: "die letzten gesuchten Orte speichern". Im Standort-Dialog unter den
festen Orten eine Zeile "Zuletzt verwendet:" (`#locZulWrap`, `#locZul`),
Knoepfe wechseln direkt wie die festen, das x rechts entfernt nur den
Eintrag. Speicher `locZuletzt` (hoechstens 6, neuester zuerst), geschrieben
in `saveGo` -> `fertig` per `locZulMerken(neu, LOC)`: der NEUE und der
VERLASSENE Ort - so ist der vorige Ort immer einen Tipp entfernt, auch wenn
er vor v5.14 eingestellt wurde. Feste Orte (`LOC_FEST`) und der aktuelle Ort
erscheinen nicht; gleich = 0,01 Grad. Geprueft (Playwright): New York ->
Neustadt -> Muenchen, Liste und Wechsel stimmen, x loescht ohne Wechsel.
v5.15 (Nutzer): die fuenf festen Orte (Wettenberg, Huettenberg, Norden,
Muenchen, Kiel; Knoepfe `locWtb` usw. und die Konstanten ausser
`LOC_WETTENBERG`, das Vorgabeort bleibt) sind ENTFERNT - es gibt nur noch die
Liste, Kopf "Zuletzt verwendet – direkt wechseln:", hoechstens 8. Leer: Hinweis
`#locZulLeer`. Das x fragt nach (`confirm("„Ort“ aus der Liste loeschen?")`).
Folge fuer Bestandsnutzer: die Liste beginnt leer; ein Ort steht erst drin,
wenn man ihn einmal uebernommen bzw. von ihm weggewechselt hat.
v5.16 (Nutzer: "Logikfehler - wir haben gar keinen Ort eingegeben"): Im
Hauptschritt steht "Uebernehmen" nur, wenn Breite/Laenge/Name vom aktuellen
Ort abweichen (`apStand()`, bei `schritt("haupt")`, am Ende von `show()` und
bei jeder Eingabe); sonst nur ein breiter Knopf "Schliessen". Suche, GPS und
Einfuegen haben ihren eigenen Knopf im Bestaetigungsschritt. Ortsknoepfe
(`.loc-go`) etwas blauer: hell #dcebf9 / Rand #9fc5ea, dunkel #1d3550 / #3a5f88.

## Kachel "7 Tage" mit Tagessaeulen (v5.17)

Nutzer: statt "jeden Tag" / "Do–Sa" Saeulen, dazu die unsicheren Folgetage.
Zweite Ansicht `kzTageGrafik(W)`: bis 16 Tage aus `_fcTage` (Open-Meteo
`precipitation_sum`, forecast_days=16), Beschriftung "16 Tage". Je Tag eine
Spalte (`.kzbw b`), Wochenende hinterlegt (`.we`), ab Tag 8 blass (`.un`,
Deckkraft .4) mit Trennstrich (`.ab`) und "unsicher" rechtsbuendig (8 px;
Platz ~41 px, Wort ~39 px - nur ab 14 Tagen). Feste Skala: volle Hoehe ab
10 mm/Tag, darueber gedeckelt. Ansicht 1 unveraendert (Summe 7 Tage, Regentage).
IPHONE-FEHLER dabei behoben (Nutzer-Screenshot 20.10. 22:23): Die Stundenbalken
der Kachel "24 h" fehlten, der Streifen war halb so hoch - WebKit schnitt die
absolut liegende `.kzbal` am overflow:hidden der Wertzeile `.v` bzw. der
Wechselzelle ab, genau dort stehen die Balken. Chromium tut das nicht, darum
fiel es im Test nie auf. Jetzt `.v:has(.kzbal)` und `.kzwe>span:has(.kzbal)`
mit overflow:visible. Am iPhone noch nicht bestaetigt (kein WebKit im Pruefstand).
Pruefstand: Chromium kommt nicht selbst ins Netz; `netz.py` im Scratchpad leitet
alle Abrufe per `page.route` ueber Python (Proxy + CA-Bundle) - so laeuft die
App mit ECHTEN Daten.
v5.18 (Nutzer: "grauen Hintergrund verstehe ich nicht" -> "mini klein Sa und So"):
unter den hinterlegten Wochenend-Spalten steht "Sa So" (`.kzbwt`, 7 px, wie
eine Achse; einzeln "Sa"/"So" am Rand), mittig unter der Gruppe, per CSS
`clamp()` im Streifen gehalten. Gemessen: "Sa So" 22 px, "Sa" 10 px - die Schrift
ist breiter als die beiden Spalten (~9 px), steht also mittig darunter.
UNTEN statt oben (Nutzer schlug oben vor): 9 Folgetage enthalten immer ein
Wochenende, oben stiesse es jedes Mal an "unsicher". Saeulen dafuer 20 statt
27 px hoch (8 px Schriftzeile). Geprueft mit Beginn Di/Fr/Sa/So, hell und dunkel.
v5.19 (Nutzer): "unsicher" in der Grafik entfernt (blass genuegt; die 16-Tage-Liste
blendet dieselben Tage ab, `.fc-row.far`). VARIANTENSEITE `wochenendtest.html`
fuer die Markierung des Wochenendes (Nutzer: grau unverstaendlich, Sa/So sehr klein,
evtl. Rot + Legende): A grau + "Sa So" 7 px (= App), B 6 px, C rot hinterlegt +
Legende "Sa/So" oben rechts, D roter Strich an der Grundlinie + Legende, E rot +
rotes "Sa So", F ohne Wochenende. Echte Daten (Open-Meteo 16 Tage) oder Beispiel.
Wahl steht aus. Langes Druecken auf eine Kachel ist schon belegt (450 ms =
Bearbeiten/Sortieren) - eine Vergroesserung per Druecken ginge nur ueber eine
andere Geste.
v5.20 (Nutzer, statt der Varianten A-F): ROTER PUNKT unter Samstag und Sonntag
(`.kzbwp`, 3 px - bei 4 px beruehrten sich Sa und So, Spaltenabstand 4,5 px),
mittig unter der Spalte per calc((1+i) px + (100% - (n+1) px) * (i+0,5)/n),
geprueft auf 0,1 px gegen die Spaltenmitten. Kein grauer Hintergrund, kein
"Sa So" mehr. Saeulen 21 px, darunter 6 px Punktzeile. ERKLAERUNG per Tipp:
`kzPunktTipp(tile,e)` im Tipp-Zweig von `ende` - landet ein Tipp in der
untersten ~12 px der SICHTBAREN Grafik, erscheint 2,8 s die Blase `#kzTipp`
"Roter Punkt = Wochenende (Sa/So)" ueber der Kachel, statt zum Abschnitt zu
springen; weiter oben springt der Tipp wie immer. Geprueft mit Mausklicks
(Punktzeile: Blase, kein Sprung; oben: Sprung), nicht am iPhone.
`wochenendtest.html` bleibt als Archiv.
v5.21 (Nutzer: "Punkte kaum zu sehen und kaum zu druecken - auf Druck die Kachel
groesser machen"): GROSSANSICHT. Eine Kachel darf `gross()` liefern (HTML); dann
oeffnet ein Tipp `kzGrossZeigen(html,ziel)` statt zu springen - Fenster im Stil
des Standort-Dialogs (`loc-ovl`/`loc-box`), Knoepfe "Vorhersage" (springt zu
`ziel`) und "Schliessen", Tipp daneben oder Esc schliesst. Klicks auf den
Hintergrund in den ersten 450 ms zaehlen nicht (iOS schickt den Klick des
oeffnenden Tipps erst nach pointerup). Bisher nur `regen7`: `kzTageGross(W)`,
16 Spalten (~17 px) mit mm-Wert, Wochentag (Sa/So rot), Datum; Kopf "7 Tage |
unsicher"; Summen 7 Tage und Tag 8-16; Skala volle Hoehe = max(10 mm, Hoechstwert).
Ziel der Kachel jetzt `fcSec` (16-Tage-Liste) statt `bilanzSec`. In der Kachel
statt zweier 3-px-Punkte EIN roter Strich je Wochenende (`.kzbwp`, 3 px hoch,
von Spaltenbeginn a bis Spaltenende b - auf 0,1 px gegen die Spalten geprueft).
`kzPunktTipp` und `#kzTipp` sind entfernt. Kandidat fuer dieselbe Grossansicht:
die 24-h-Stundenbalken von `regenHeute`.

v5.22 (Nutzer: "Heute bisher brauchen wir in der ersten Kachel nicht, steht oben
drueber"): Kachel "Heute" zeigt nur noch "max 15 Uhr" (waermste Stunde), kein
"bisher 4–11" mehr und damit keinen Wechsel. Nebenbei verschwindet ein
Widerspruch: die Zeile darueber zeigt 3,5°, die Kachel rundete auf "bisher 4".
v5.23 (Nutzer: "auf die 24-Stunden-Prognose gedrueckt kommt die Regenbilanz der
letzten 30 Tage - da muss das kleine Fenster aufgehen"): `regenHeute.gross()`
oeffnet `kzStundenGross(H,gef,rest)` - dieselben 24 Stunden wie Kachel und
Abschnitt (`kzRegen24H`), 24 Saeulen auf Tag/Nacht-Hintergrund mit Sonne/Mond
(nicht auf dem Mitternachtsstrich), Skala links (volle Hoehe 1/2/gerade mm je
Stunde), Uhrzeiten alle 3 Stunden (Stundenbeginn), an Mitternacht der Wochentag;
Text: Summe 24 h, staerkste Stunde, "Heute bis 24 Uhr" (gleiche Zahlen wie die
Kachel, `regenHeute.zahlen()`), Hinweis Radar fuer die ersten 2 h. Knopf
"Regen je Stunde" -> `rainHrSec`. `gross()` darf jetzt {html,ziel,knopf}
liefern (regen7 weiter nur HTML, Knopf "Vorhersage"). Tag/Nacht gemeinsam in
`kzTagNacht(W0,W1)`. Geprueft mit eingespielter Open-Meteo-Antwort (Pruefstand
holt sie per curl; Chromium kommt zu langsam durchs Netz), hell und dunkel.
v5.24 (Nutzer: "bei der 2-Stunden-Kachel die Grafik, damit man sieht, ob es 2 Stunden
durchregnet oder nur 5 Minuten"): Kachel "Regen" bekommt, sobald in den 2 h Regen
kommt, die zweite Ansicht "Regen 2 h" (`kzNowGrafik(_kz.nowcast)`): die 25
Radarschritte als Balken, gleiche Regeln wie der Abschnitt `nowcastSec` (nass ab
roher TH, Hoehe = geeichte Bodenrate / max(Spitze, 0,5), erster Balken blass
unter der Jetzt-Schwelle), Strich und "1 h" bei +1 Stunde (mit hellem Saum, sonst
bei Dauerregen unlesbar). Bei "Trocken" bleibt es beim Zusatz `kzRegenDanach`.
Tipp springt weiter zum Abschnitt (der zeigt dieselben Balken gross).
v5.25 (Nutzer, Vorbild andere App: "Farbe der Balken nach der Regenmenge, mit
sinnvollen Stufen"): `regenFarbe(mm,tag)` / `regenLegende(tag)`, Farben
`REGEN_FARB` = die acht Stufen der Radarkarte (RK_STUFEN, deckend). STUNDEN
(Radar-Rate, Modell je Stunde): Schwellen wie die Karte 0,1/0,5/1/2/5/10/20/50
mm/h - Rot ab 20 liegt in DWD-Starkregen "markant" (15-25 l/m2 in 1 h), Violett
ab 50 ueber "extrem" (> 40). TAGE: eigene Schwellen 0,1/1/3/5/10/20/30/50 mm in
denselben Farben - Rot ab 30, Violett ab 50 = DWD-Dauerregen markant (30-50 l/m2
in 24 h) bzw. Unwetter. DWD-Schwellen per Websuche geprueft (nur Portale, nicht
dwd.de selbst; Stufe 2 dort einheitlich). Gefaerbt: Kacheln Regen 2 h, 24 h,
16 Tage; Abschnitte 2 h und 24 h (mit Legende); beide Grossansichten (mit
Legende). NICHT die Regenbilanz - dort heisst dunkel/hell gefallen/erwartet.
Unsichere Tage 8-16 blasser (.55 Kachel, .6 gross) - bei .4 waren Rot/Orange/
Violett nicht mehr zu trennen. Legende 16 Tage: "Rote Wochentage = Wochenende",
weil Rot jetzt auch 30 mm heisst. RK_STUFEN und REGEN_FARB gemeinsam aendern.
VARIANTENSEITE `farbtest.html` (Nutzer, 21.10.: "nicht so bunt, eher Farbverlauf,
ohne Gelb und Orange", Vorbild Screenshot einer anderen App - Balken Hellgruen ->
Gruen -> Stahlblau -> Blau -> Indigo -> Violett, Farbe an die Hoehe gekoppelt, Achse
Null/Gering/Mittel/Stark; welche App, liess sich per Websuche nicht klaeren). Sechs
Paletten mit je 8 Stufen an den Schwellen REGEN_STD/REGEN_TAG: A jetzt, B wie die
andere App (Farben aus dem Screenshot gemessen), C nur Blau, D Blau -> Violett,
E Tuerkis -> Blau -> Violett, F Blau mit Rot/Violett erst ab 20 mm/h bzw. 30 mm/Tag.
Umschalter Hell/Dunkel und Stufen/Fliessend (Fliessend = in log(mm) zwischen den
Stufen interpoliert), je Palette L* der Stufen. Beispieldaten, keine echten. Wahl
steht aus; mit ihr klaeren, ob die Radarkarte (RK_STUFEN) mitzieht.
v5.27 (Nutzer: "B, D, E in der echten App ansehen, zum Auswaehlen, spaeter eins
fest"): FARBTEST in der App. `REGEN_PAL` {A (= REGEN_FARB), B, D, E} mit den Farben
aus farbtest.html; unter JEDER Regenlegende (`regenLegende`: Abschnitte 2 h/24 h,
alle drei Grossansichten) die Zeile "Farbtest A B D E" mit Mini-Verlauf, gemerkt als
`regenPalette`. `regenFarbe` liefert `var(--rf0..7, Fallback A)`, `regenPalSetzen`
setzt die acht Variablen auf <html> - ein Tipp faerbt alles sofort um, auch die
offene Grossansicht, ohne neu zu zeichnen. Radarkarte bleibt A (RK_STUFEN
unveraendert); "wie auf der Radarkarte" (`.rpal-karte`) ist bei B/D/E per
`html[data-rpal]` ausgeblendet. Geprueft (Playwright, eingespielte Daten): Wechsel
in der Grossansicht, Fenster bleibt offen, Kacheln/Abschnitte folgen, Wahl ueberlebt
Neuladen, hell und dunkel. AUFRAEUMEN nach der Wahl: Gewinner in REGEN_FARB, `.rpal`,
`REGEN_PAL`, `regenPal*`, den Klick-Listener und die CSS-Regeln entfernen.
VORBILD-APP ENTSCHLUESSELT (21.10. 16:08, Nutzer-Screenshot Erlental/Wettenberg,
Reiter Wahrscheinlichkeit|Intensitaet|Regenradar|Wind - vermutlich "RegenVorschau"):
15-min-Balken, 2 h, Achse Null/Schwach/Mittel/Stark in Dritteln. Bright Sky
(radar_erl.json, 16:11 geholt) hat denselben Verlauf: 16:00-17:15 0,12 mm/h (kleinste
Radarstufe) -> dort Balken GENAU auf "Schwach" (1/3); 17:45 ~0,44 (15-min-Mittel) ->
0,427; 18:00 ~1,0 -> 0,567. Hoehenskala damit noch offen (log: Mittel ~2,4, Stark
~50 mm/h; linear: Mittel ~1,4) - braucht einen Screenshot mit >= 3 mm/h. FARBE ist
exakt eine Funktion der Hoehe, linear gemischt zwischen Ankern auf den Achslinien:
Schwach = teal (0,128,128), Mittel = blau (0,0,255) - gemessen auf 1 Einheit genau
(h 0,357/0,427/0,567 -> (0,119,136)/(0,92,163)/(0,38,217)); darueber Richtung Rot
~(212,34,43) bei Stark (aus dem Froendenberg-Bild, 2 Punkte) - die Violetttoene sind
Blau-Rot-Mischungen. Unter Schwach Gruen (nur JPEG, unsicher). Niesel 0,12 mm/h steht
dort auf 1/3 Hoehe, bei uns (Grossansicht, Skala 2) auf 6 %.
v5.28 (Nutzer: "eher E"): Palette E (Tuerkis -> Blau -> Violett) fest in
`REGEN_FARB`; Farbtest-Zeile, `REGEN_PAL`, `regenPal*`, CSS-Variablen `--rf*` und
`.rpal*` entfernt, ein gespeichertes `regenPalette` wird beim Start geloescht. Die
RADARKARTE behaelt ihre bunten Farben (RK_STUFEN): Tuerkis/Blau gingen auf dem
Satellitenbild (Wald, Wasser) unter - Balken und Karte haben seitdem verschiedene
Farben bei gleichen Schwellen, der Satz "wie auf der Radarkarte" ist weg. Kein
Gruen (Nutzer fragte): in der Vorbild-App steht Hellgruen fuer Werte UNTER der
kleinsten Radarstufe, bei uns ist das trocken. Offen: feste (log) Hoehe und
fliessende Farbe wie die Vorbild-App - Nutzer hat noch nicht entschieden.
ZWEITER SCREENSHOT (Frankfurt 16:26, Radar 16:29 geholt, radar_ffm.json): FARBE
an allen 9 Balken bestaetigt (teal -> blau bis Mittel, darueber blau -> rot, Rest
<= 2 Einheiten). HOEHE: von 5 Zuordnungen (Punkt, 15 min vor/um/nach, Max) passt
das Mittel der 15 min AB Balkenzeit am besten (Auswahl nach Guete - Vorsicht).
Gemeinsam mit Erlental (n=8, ohne Plateau): h = 0,551 + 0,321*log10(R), r2 0,88,
rmse 0,038 (linear r2 0,77, setzte "Stark" auf 4,7 mm/h - unplausibel). Damit
Schwach ~0,2 / Mittel ~2,3 / Stark ~25 mm/h, rund eine Dekade je Drittel (95 %:
Faktor 6-46). Dazu ein BODEN: 4 Frankfurter Balken mit 0,24-0,44 mm/h stehen genau
auf "Schwach" - erkannter Regen steht dort mindestens auf 1/3. Welcher Punkt
"Frankfurt" ist, weiss ich nicht (Zentrum 50,111/8,682 angenommen).
DRITTE RUNDE (21.10. 17:06, Ausgewertet erst 17:34 - Vorhersagelauf der App da
schon ersetzt): Die App heisst auf dem Home-Bildschirm "Regen?" (Pro) = RegenVorschau
Pro von CH-Software (App Store id327754661; Reiter Wahrscheinlichkeit, Intensitaet,
Regenradar mit Zugpfeil +1h/+2h, Wind). Beschreibung sagt nichts zur Berechnung.
WAHRSCHEINLICHKEIT (Kurve Huettenberg): ist NICHT der Anteil nasser Radarzellen im
Umkreis - gegen Radien 0,5-25 km und Schwellen 0,12-0,36 mm/h stets ~+20 Punkte
daneben (Radar 95-100 % nass, App 67-79 %). Form: ~98 % bis +15 min, Absturz auf
~67 % bei +25-30 min, dann flach 70-79 % -> vermutlich Vorlaufzeit-Vertrauen, nicht
Flaechenanteil. Ob sie in die BALKEN eingeht: nicht pruefbar, weil Kurve
(Huettenberg) und Balken (Frankfurt) verschiedene Orte sind. Dagegen spricht: die
Balken kleben 45-75 min EXAKT auf "Schwach", waehrend die Kurve 67-99 % durchlaeuft.
Naechster Test: beide Reiter fuer DENSELBEN Ort zur selben Minute. Auf ihrer KARTE
ist Gruen die schwaechste Regenstufe; in den Balken liegt dieselbe Stufe auf Tuerkis
("Schwach"), Gruen nur darunter.
VIERTE RUNDE (21.10. 18:09, beide Reiter fuer Frankfurt UND Erlental, Radar 18:10
geholt - radar_ffm3/erl3.json): Wahrscheinlichkeit P und Balkenhoehe h sind eine
FESTE Funktion voneinander: P = 25 + 135*h bis "Schwach", darueber 70 + 82*(h-1/3);
16 Paare an beiden Orten, Rest <= 1,8 Punkte (Null = 25 %, Schwach = 70 %, Mittel
~97 %). Beide Reiter zeigen also DIESELBE Groesse in zwei Skalen; P saettigt bei
100 %, die Balken gehen darueber hinaus (Froendenberg 0,83). Und die Balken sind
KEINE reine mm/h-Skala: Bright Sky ~0,7 mm/h ergab in Erlental "Mittel", in
Frankfurt "Schwach"; Erlental 18:50 Einbruch auf Schwach bei 0,96 mm/h im Radar.
Die log-Eichung oben (Schwach 0,2 / Mittel 2,3 / Stark 25) ist damit HINFAELLIG.
Unter Schwach wird gemischt Gruen (0,255,0) bei Null -> teal; gemessen (0,157,98)
bei h 0,257 und (0,222,33) bei 0,087. Unter Schwach liegen Balken nur am Rand eines
Regengebiets (P < 70 %). Nicht weiter verfolgen, solange wir nichts uebernehmen.
FUENFTE RUNDE (21.10. 20:26, beide Reiter fuer Frankfurt, Erlental, Huettenberg):
die Formel von 18:09 gilt NICHT fest - P lag 3-14 Punkte darunter. Linear bis
"Schwach": 18:09 P = 24,5 + 134*h (rmse 0,7), 20:26 P = 15,0 + 147*h (rmse 2,6,
je Ort 12,9 / 15,3 / 16,1 Grundwert). Die STEIGUNG bleibt (~45-50 Punkte je
Drittel), der GRUNDWERT wandert mit der Lage (flaechiger Regen 25 %, ausklingende
Schauer ~15 %) und ist innerhalb eines Laufs an allen drei Orten gleich. Trockene
Balken (h = 0) haben 12-16 %, nicht 25 %. Also: P = Grundwert der Lage + Anteil aus
demselben Wert wie der Balken; der Balken selbst kennt den Grundwert nicht.
Herkunft des Grundwerts unbekannt (Vermutung: Modell- oder Flaechenwert).
v5.29 (Nutzer-Screenshot 20:28: "0,1 auf grau (Nacht) kann man kaum erkennen"):
gemessen (WCAG-Kontrast) hellste Stufe (160,230,220) auf hellem Nachtgrund 1,07:1,
auf Weiss 1,41, Tag 1,30. Dunklere Stufen allein brachten nur ~1,4 (Nachtgrund und
Tuerkis sind fast gleich hell). Jetzt im HELLEN Modus eine feine Kontur um jeden
Regenbalken und die Legendenfelder (inset 1px rgba(0,60,80,.22); .kzs-bb, .kzg-a,
Kachelbalken, .nowcard .bar, .rleg i), Farben E unveraendert. Varianten verglichen
(kontrast_varianten.png: A jetzt, B dunklere Hellstufen, C Kontur, D beides) - C
gewaehlt, weil es die vom Nutzer gewaehlten Farben laesst. Dunkler Modus ohne Kontur
(hellste Stufe dort 9:1); dort sind eher die violetten Stufen schwach (1,7-2,0:1).
v5.30 (Nutzer: "alle Kombinationen selbst kontrollieren", 16 Tage "Regenmenge
obendrueber zu eng - links daneben", "in den Grafikfenstern nur Schliessen"):
(1) KONTRASTPRUEFUNG aller 8 Stufen gegen 12 Hintergruende (Grossansicht hell/dunkel
x weiss/Tag/Nacht, Kachel hell/dunkel x Nacht, Abschnitt, unsicher .6): schwach waren
hell die Stufen 0-1 (1,04-1,5:1, seit v5.29 Kontur) und DUNKEL die Stufen 4-7 auf
Nachtgrund 1,5-2,1:1, unsicher .6 1,5-1,7:1 -> im dunklen Modus jetzt helle Kontur
(inset 1px rgba(255,255,255,.22)). Nachbarstufen 4/5/6 sind gleich hell (1,08-1,2:1),
unterscheiden sich nur im Farbton. Visuell geprueft: alle Stufen in 2 h, 24 h (Tag und
Nacht), 16 Tage (sicher und unsicher), Kacheln, hell und dunkel.
(2) `kzTageGross`: Skala links (Hilfslinien halbe/volle Hoehe, 10 mm, sonst naechste
Zehnerstufe; `.kzg-pl` 24 px Rand, `.kzg-gr` im Saeulenbereich) statt Zahlen ueber den
Saeulen; Wochentag 9,5 px (<= 350 px Breite 8 px) - bei 375 pt sonst 0,8 px zu breit,
gemessen per Range: 320/375/430 pt passen jetzt.
(3) `kzGrossZeigen(html)`: nur noch "Schliessen" (volle Breite); ziel/knopf aus gross()
werden nicht mehr benutzt.
(4) 24-h-Grossansicht: Skala glatt 1/2/5/10/20... wie bei 2 h (vorher ceil(mx/2)*2 =
"56 / 28"), 2,5 nicht mehr als "3".
v5.31 (Nutzer: "zwei Kacheln Regen bis 24 Uhr und Regen naechste 24 Stunden -
brauchen wir nur eine?"): `regen24` ist ENTFERNT (Pool, KZ_DEF, KZ_QUELLE). Neben
`regenHeute` brachte es nichts Eigenes: dieselben 24 Stundenbalken, dieselbe 24-h-
Summe ("~2,6 mm" = Ueberschrift "24 h 2,6 mm"), und der Beginn "ab 16:00" steht als
Zusatz in der Kachel "Regen" (`kzRegenDanach`) - den schaltete regen24 sogar AB,
solange es gewaehlt war. Dazu tippte regen24 zum Abschnitt statt die Grossansicht zu
oeffnen. Migration bei jedem Start (ohne Marke): beide gewaehlt -> regen24 raus, nur
regen24 -> an seine Stelle regenHeute. `kzRegenDanach` laeuft jetzt immer. Geprueft
(Playwright): drei gespeicherte Auswahlen, Pool ohne "Regen · naechste 24 Std",
Kachel "Regen" Trocken <-> "ab 13:00 / heute 70 %". Zurueckholen aus
`wetter-giessen-v5_30.html`.
v5.32 (Nutzer: "Regen in 24 Stunden macht mehr Sinn, weil die Grafik auch 24 Stunden
zeigt und nicht bis 24 Uhr"): v5.31 UMGEKEHRT - `regen24` ist wieder DIE 24-h-Kachel
(in `KZ_STD`), `regenHeute` ("Bis 24 Uhr") ist entfernt. Der Kalendertag ("Heute bis 24
Uhr X mm, davon Y gefallen") steht nur noch in der Grossansicht, die jetzt `regen24`
oeffnet (`kzRegenTagZahlen()`). Im Vergleichsbild sprach dafuer: "Bis 24 Uhr 0,4 mm
gefallen" neben Balken, die nur morgen Regen zeigen. `kzRegenDanach` ist wieder aus,
solange regen24 gewaehlt ist (v4.77). Migration bei jedem Start: regenHeute -> regen24
an derselben Stelle; beide gewaehlt -> Platz von regenHeute frei.
FREIE PLAETZE (Nutzer: "Kacheln irgendwo hin, und sie muessen dort bleiben, wo ich sie
hinsetze"): `_kzWahl` ist eine Liste von Plaetzen, `null` = frei (`kzSlots()`: unbekannte
Kacheln -> null, freie Plaetze am Ende weg). Minus laesst den Platz frei, "+" setzt in den
ersten freien Platz, Ziehen auf einen freien Platz verschiebt, auf eine Kachel TAUSCHT.
Ausgefuehrt wird erst beim LOSLASSEN (`_kzDrag.ziel`, Markierung `.kzziel`) - ein Tausch
bei jedem Ueberfahren haette die Kacheln entlang des Fingerwegs verschoben. Im
Bearbeiten gestrichelte freie Plaetze (`.kzleer`) bis Reihenende, bei voller Reihe eine
neue Reihe. Ausserhalb unsichtbar, eine Luecke bleibt als Luecke stehen.
PAUSE (Nutzer: "die Grafiken kurz laenger angucken"): Knopf rechts in der Fusszeile neben
"Kacheln waehlen", nur bei "Auto + Wischen" und wechselnden Kacheln. `_kzPause` haelt
den Takt an (Wischen geht weiter), angehalten dunkler Knopf "Weiter". Nicht gespeichert -
nach Neuladen laeuft der Takt wieder. Symbole als SVG (U+23F8 wird am iPhone ein Emoji).
Geprueft (Playwright, Maus): Migration, Entfernen, Verschieben in freien Platz, Tausch,
"+" in die Luecke, Pause 9 s ohne Wechsel, hell und dunkel. Am iPhone nicht geprueft.
v5.33 (Nutzer-Screenshot 09:44: "beim ersten Mal koennte man erwarten, die Grafik geht
von 0 bis 24 Uhr - umstellen oder 'jetzt' mit Pfeil an den Start"): Pfeil, NICHT 0-24 Uhr -
Kachel, Summe und Abschnitt rechnen ab jetzt, und abends zeigte eine 0-24-Grafik fast nur
Vergangenheit. Beide Grossansichten (24 h und 2 h) beschriften den Start mit "jetzt ->"
(`.kzs-jz`, fett, linksbuendig wie `.kzs-x0`); der Abschnitt "Regen je Stunde" hatte
"jetzt" schon. `kzAchseFrei(root)` blendet danach jede Achsbeschriftung aus, die an die
vorige stoesst (gemessen per getBoundingClientRect, NACH dem Einblenden - im verborgenen
Fenster ist alles 0 breit). Stoesst der Wochentag an "jetzt ->", faellt zuerst der Pfeil
(21:40: "jetzt  Fr" ab 375 pt), reicht das nicht (23:20, Mitternacht in Spalte 2), bleibt
der Pfeil und der Wochentag faellt weg - der Mitternachtsstrich bleibt. Geprueft 09:44 /
21:40 / 23:20 bei 320 / 375 / 430 pt (Playwright mit verstellter Uhr).
v5.34 (Nutzer: "der Pfeil soll auf jetzt ZEIGEN, nicht nach rechts - von oben auf die
Achse bzw. auf die Saeule; vielleicht hast du eine bessere Idee"): "jetzt ->" ist weg.
TEST in beiden Grossansichten (24 h und 2 h), Zeile "Test jetzt: A B C" unter der
Legende, gemerkt als `kzJetztStil` (Voreinstellung A): A Dreieck + "jetzt" von oben auf
die Saeule der laufenden Stunde bzw. auf die Achse (Nutzervorschlag), B roter Strich
durchs Bild mit Dreieck + "jetzt" ueber dem Bild, C Dreieck von unten an der Achse mit
"jetzt" daneben. x = GENAUE Uhrzeit (09:44 = 73 % der ersten Stunde), nicht der
Spaltenbeginn. Alle drei stehen im HTML (`kzJetztMarke(x,h)`), CSS zeigt die gewaehlte
(`#kzGrossIn[data-jz]`), Umschalten ohne Neuzeichnen (`kzJzSetzen`, misst die Achse neu).
Farbe Rot #d23a3a (Rot kommt in Palette E nicht vor). Grafik 20 px tiefer gesetzt
(Platz fuer A/B oben). Befund im Test: A legt "jetzt" ueber die Nachbarsaeulen, wenn es
regnet, und springt mit der Saeulenhoehe; B und C stoeren nicht. AUFRAEUMEN nach der
Wahl: `kzJzStil`, `kzJzSetzen`, die beiden anderen Varianten, `.kzjzw`, Klick-Listener
in `kzGrossZeigen` und die CSS-Regeln.
v5.35 (Nutzer waehlt B: "den jetzigen Zeitpunkt haben wir schon oft mit Strichen
markiert"): in beiden Grossansichten nur noch der rote Strich an der genauen Uhrzeit
(`.kzjzl`) mit Dreieck + "jetzt" ueber dem Bild (`.kzjz`, `kzJetztMarke(x)`). A, C,
Testzeile, `kzJzStil`/`kzJzSetzen` und CSS entfernt, gespeichertes `kzJetztStil` wird
beim Start geloescht. Nebenbei: "staerkste Stunde" nennt den Wochentag, wenn sie nicht
heute liegt (10:05: "Fr 07-08 Uhr" - vorher las sich "08-09 Uhr" wie die vergangene
Stunde von heute); "~0,2 mm" bricht nicht mehr zwischen Zahl und Einheit um.
Beobachtung aus dem Nutzer-Screenshot 10:05: die erste 24-h-Spalte ist die gerade
ABGELAUFENE Stunde (09-10, Fenster ab jetzt - 30 min, v5.09) - der Strich steht deshalb
am Anfang der ZWEITEN Spalte. Genau dafuer ist er gut.
v5.36 (Nutzer-Screenshots 23.10. 16:29: "nicht synchron - einmal kommt der staerkere
Regen, einmal ist er schon vorbei"): Das 24-h-Fenster begann seit v5.09 bei jetzt - 30 min.
Von :00 bis :30 war die erste Saeule damit die ABGELAUFENE Stunde - mit dem MODELLwert:
16:29 "staerkste Stunde 15-16 Uhr (1,0 mm)", das Radar zeigte den Regen erst ab 16:50
(Modell eine Stunde zu frueh). Und "24 Stunden ab jetzt" zaehlte diese Vergangenheit mit.
Jetzt `regen24Stunden(h)` fuer Kachel, Grossansicht UND Abschnitt "Regen je Stunde":
Stempel > jetzt (erste Saeule = laufende Stunde), die laufende Stunde zaehlt erst ab
jetzt (`regenIntervall(max(Beginn,jetzt), Ende, Modell)`). `regenBeginn(H,fr)`: genauer
Beginn = erster nasser Radarschritt; Radar dort trocken -> Ende des Radarfensters; sonst
Stundenbeginn. Kachel "ab 16:45" statt "jetzt" fuer die ganze laufende Stunde, Abschnitt
"Regen ab 16:45 Uhr" statt "Regen aktuell". Grossansicht: "Ab jetzt bis Sa 16 Uhr 2,7 mm"
(das Fenster endet mit der vollen Stunde, also 23-24 h), Legende "erste Saeule: Rest der
laufenden Stunde", links vom jetzt-Strich grau = schon vorbei (`.kzjzv`). 2-h-Text:
Zahl und Einheit mit festem Leerzeichen ("1,5 mm/h"). Geprueft 16:29 und 16:05 mit
nachgebautem Fall (Modell 15-16 Uhr 1,0 mm, Radar trocken bis 16:45).
v5.37 (Nutzer, 16:38: "grauer Balken bei der aktuellen Zeit - wozu?"): das Grau
"schon vorbei" links vom jetzt-Strich (`.kzjzv`, v5.36) ist wieder entfernt. Es war
ein dritter Hintergrundton neben Tag gelb / Nacht blau ohne eigene Legende und sah
nach Daten aus; der rote Strich und "erste Saeule: Rest der laufenden Stunde"
genuegen. Bekannte Kante: Ein einzelner nasser Radarschritt am Ende der laufenden
Stunde (16:55, 0,03 mm) bleibt unter der 0,1-mm-Stundenschwelle - die Kachel sagt dann
"ab 17:00", die 2-h-Kachel "in 20 min".
v5.38 (Nutzer: "nichts weniger stark zeichnen in den 24 Stunden - aber weitere 24
Stunden zum Rueberscrollen, blass, ob ueberhaupt Regen kommt"; Mond hinter der Saeule
beheben): Grossansicht von "Regen 24 h" zeigt 48 Stunden (`regen24Stunden(h,48)`,
Stundenabfrage jetzt `forecast_days=3`), sichtbar 24,4 Stunden, Rest per Wischen
(`.kzs-sr` overflow-x, Inhalt `.kzs-in` N/24,4 breit). Skala links fest (`.kzs-yl`
ausserhalb des Scrollbereichs). Stunde 25-48 blass (`.kzs-bb i.un`, .5), gestrichelte
Grenze `.kzs-ab` mit "unsicherer" darueber. Skala ueber ALLE 48 Stunden (Hoehen beim
Scrollen vergleichbar; Folge: kommt danach mehr Regen, werden die ersten 24 flacher).
Text: zusaetzlich "Danach bis So 17 Uhr ~5,7 mm (unsicherer)" bzw. "trocken"; Legende
"nach links wischen: die 24 Stunden danach". Mitternachtsstriche jetzt alle (vorher nur
der erste), `kzTagNacht` rechnet Sonnenzeiten bis +3 Tage. Sonne/Mond liegen VOR den
Saeulen (`.kzs-s`, Kachel `.kzbs`: z-index 3) - in Norden 23.10. 18:44 steckte der Mond
hinter einer 2-mm-Saeule. Kachel und Abschnitt bleiben bei 24 Stunden.
SOMMERZEIT-FALLE (dabei gefunden): Open-Meteo liefert die Zeiten mit EINEM festen
Versatz (`utc_offset_seconds`) fuer die ganze Antwort - am 23.10. 96 Stunden fuer
23.-26.10., obwohl der 25.10. 25 Stunden hat, keine doppelte 2-Uhr-Stunde. Der Browser
las "2026-10-25T03:00" als MEZ: alles nach der Umstellung eine Stunde zu spaet.
`omZeitenAbsolut(d)` haengt den Versatz an ("...T03:00:00+02:00"), bisher NUR fuer die
Stundenabfrage Regen/Wolken (Kachel 24 h, Abschnitt, Grossansicht, bilanzRest,
kzRegenDanach, Wolkenschichten). Andere Open-Meteo-Abfragen (Luft/UV, Wolkenkarte,
ISS-Wolken ...) haben dasselbe Muster und sind zweimal im Jahr fuer bis zu ~2 Tage
eine Stunde versetzt - offen. Geprueft mit Uhr 23.10. 18:44 und Zeiten im Open-Meteo-
Format (+02:00): 48 Stunden enden "So 17 Uhr" (die Nacht hat 25 Stunden), 320/375 pt,
hell und dunkel, gescrollt.
v5.39 (Nutzer: "die anderen Regenradare haben grauen Untergrund, bei uns ist der
schwaechste Regen blaugrau auf gruen" -> "bau den Umschalter zum Ausprobieren"): TEST
"Untergrund (Test): Satellit | Relief | Grau" unter der Regenkarte (`#rkGrund`, gemerkt
`rk_grund`, Voreinstellung Satellit). `RK_GRUND`: Satellit = WOLK_TILE wie bisher;
Relief = Esri World_Hillshade (`services.arcgisonline.com/.../Elevation/World_Hillshade`),
in der Ebene fast weiss, darum je Kachel per `multiply` mit #d3d7dc grau getoent (wie
WetterOnline); Grau = keine Kacheln, Flaeche #cdd2d8, nur Grenzen und Orte (wie "Regen?",
ohne Esri - der Lizenzpunkt in LIZENZEN.md fiele fuer die Regenkarte weg). Auf Grau sind
die Regenfarben deckend (Alpha >= .92), Legende ebenso (`leg.dataset.grau`); auf dem
Satelliten wie bisher durchscheinend. Hintergrund-Cache-Schluessel enthaelt den Untergrund.
Quellvermerk "Untergrund: Esri" nur bei Satellit/Relief. Wolkenkarte unveraendert
(Satellit). Geprueft mit ECHTEN Daten (Bright-Sky-Radar und Esri-Kacheln ueber
`netz.py` im Scratchpad, 23.10. 20:05), hell und dunkel. AUFRAEUMEN nach der Wahl:
Gewinner fest, `rkGrund`, `.rk-grund`, Klick-Listener, Test-Zeile.
v5.40 (Nutzer, Vergleich 20:45 mit WetterOnline und "Regen?": "das Grau ist bei den
anderen dunkler, wir haben mehr Wolken, deren Farben sind besser zu erkennen"). GEMESSEN
in den Bildschirmfotos: WetterOnline Grau ~190, schwaechste Stufe Cyan (170,254,255);
"Regen?" Grund (193,202,210), Gruen (0,255,0); unser Relief-Grau ~(208,212,215) und
Hellblau (150,205,255) - das Hellblau hat fast dieselbe Helligkeit wie ein Grau um 190
(L* ~80 gegen ~77), darum verschwand es. Flaechenanteil "Regen" im Bild: wir 50 %,
WetterOnline (Mitte) 27 %. Bright Sky 20:50, 120x120 km: 62 % nass, davon 51
Prozentpunkte roh 1 = 0,12 mm/h (kleinste Radarstufe), ab 0,24 mm/h nur 11 %.
Aenderungen: Grau dunkler (Relief multiply #bcc0c5, flach #bfc4ca, ~190), auf Grau eigene
Palette `RK_GRAU_RGBA` (0,1 helles Cyan 165,248,255 - HELLER als der Grund; 0,5 80,175,250;
Rest wie gehabt, deckend), Legende folgt. Zweite Testzeile "Kleinste Stufe: zeigen |
blass | aus" (`rk_schwach`, roh < 0,2 = roh 1; blass = Deckkraft .4) - NUR die Karte,
Balken/Kachel "Regen 2 h" bleiben bei 0,1. Satellit unveraendert. Geprueft mit echten
Daten (20:50), 375 pt einzeilig, 320 pt bricht die erste Zeile um.
v5.41 (Nutzer: "auf jeden Fall blass oder aus, nicht mit Gelb/Gruen, eher die andere
Farbskala, zum Umschalten - ich teste die naechsten Tage"): dritte Testzeile "Farben:
Verlauf | Bunt" (`rk_farbe`, `rkFarbe()`, `rkPalette(grau)`), Voreinstellung VERLAUF =
Palette E der Balken (`REGEN_FARB` -> `RK_E_RGBA`, gleiche Schwellen wie RK_STUFEN), auf
Grau deckend, auf dem Satelliten 85 %. "Bunt" = bisher (RK_RGBA / RK_GRAU_RGBA). Kleinste
Stufe nur noch "blass | aus", Voreinstellung blass; ein gespeichertes "zeigen" gilt als
blass. Drei Zeilen (Untergrund / Farben / Kleinste Stufe) - in zwei brach "aus" bei 390 pt
um. Legende folgt Untergrund UND Farbe. Gemessen: E 0,1 (160,230,220) L* 87 und E 0,5
L* 75 liegen nahe am Grau (L* 79, Kontrast 1,24 bzw. 1,14) - sie heben sich ueber den
Farbton ab, nicht ueber die Helligkeit; das Cyan von "Bunt" hat 1,46. Geprueft mit echten
Daten (21:15, Bright Sky + Eichung), Grau/Relief/Satellit. AUFRAEUMEN nach der Wahl:
Verlierer-Palette, `rk_farbe`-Zeile, ggf. `rk_schwach`/`rk_grund`.
v5.42 (Nutzer, Screenshot "Regen?" 18:07: "Pfeil in der Mitte des Punkts enden lassen
statt dahinter"): Die Spitze des Zugpfeils endet AM Standort - die weisse Spitze reicht bis
an den weissen Ring des Punkts (`R0` = 8 px vor der Mitte), die dunkle Kontur darunter;
vorher lief der Pfeil durch den Punkt und endete 27 px dahinter. Nicht exakt in der Mitte:
der Punkt liegt obenauf und haette die Spitze verdeckt. Reihenfolge jetzt Hof (rot, 22 %) ->
Pfeil -> Punkt, damit der Hof die Spitze nicht rosa toent. Zeitstriche unter 42 px vor der
Mitte (stiessen an die Spitze, 8-26 px) und keine 24 px hinter dem vorigen (Beschriftungen
ueberlappten, z. B. 6 km/h "1 h 2 h 3 h 4 h") entfallen - nur bei langsamem Zug. Ohne Strich
ist der Pfeil mindestens 48 px lang. Freiflaechen fuer die Orte folgen der neuen Lage (der
Ort hinter dem Punkt, z. B. "Giessen", erscheint wieder). Geprueft mit echtem Zug (44 km/h
nach 73 Grad, 24.10. 18:10) und gesetzten 6/25/57/110 km/h. BEWUSST SO GELASSEN (Nutzer:
"macht nichts, wenn es drunter steht - besser als drueber"): kommt der Regen aus N/NO, kann
eine Strichbeschriftung unter dem Zeitkasten oben rechts liegen. Nicht "reparieren".
v5.44 RASEN-PLANER (Nutzer 25.10.: Erinnerung zum Rasenmaehen; "erst mal integrieren", Kachel
mit dem Wichtigsten, Tipp oeffnet ein Fenster, Einstellungen separat). Vorlauf: Testseite
`rasentest.html` (bleibt, mit Beispiel-Lagen und simulierten Nachrichten). In der App: Kachel
`rasen` ("Rasen maehen", NICHT in KZ_STD; Bestandsnutzer einmalig per `kzRasenNeu` angehaengt),
Ansicht 1 "RASEN trocken/nass/weich/Tau + seit/bis", Ansicht 2 "MAEHEN heute|morgen|Mi 28. +
09-17 Uhr", Ansicht 3 "DANACH nass bis Sa", wenn danach >= 2 Tage kein Fenster kommt. Tipp ->
`rzGross()` (kzGrossZeigen + neues Feld `nach` = Knoepfe verdrahten): Gras jetzt, Empfehlung,
"Heute gemaeht", "Einstellungen" (Regler zeichnen erst beim Loslassen neu), Stundenleiste
gestern..+6 Tage (Kaestchen antippen = Werte). Code-Block `RASEN`/`rz*` vor KZ_DEF, CSS `.rz-*`.
Speicher `rasen` (beim ersten Mal aus `rasenTest` der Testseite uebernommen).
DATEN (eigene Abrufe, nur wenn die Kachel gewaehlt ist, alle 30 min bzw. bei Ortswechsel):
Open-Meteo stuendlich past_days=14/forecast_days=8/timeformat=unixtime (Rueckfall: Bright Sky
MOSMIX, Luftfeuchte aus Taupunkt); Messungen der naechsten DWD-Station 74 h (Bright Sky
/weather, nur observation_type != forecast) ueberschreiben die Modellstunden; Radar am Ort
(Bright Sky /radar 3 km, Mittelzelle) fuellt die Stunden seit der letzten Messung und 2 h
voraus. Anlass: 25.10. MOSMIX meldete fuer 13-14 Uhr 2 mm, Station und Radar blieben trocken.
REGELN (geschaetzt, nicht belegt - am Garten nachpruefen): Regen >= 0,1 mm/h nass; Abtrocknen
2/3/5/8 h nach <0,5/<2/<5/mehr mm in 6 h, Sonne/Wind >= 15 km/h doppelt, Luftfeuchte ueber der
Tau-Grenze halb so schnell; nach >= 10 mm in 24 h Boden 18 h weich (>= 25 mm: 24 h); Tau ab 90 %
Luftfeuchte; zu kalt unter 4 Grad. Erlaubt Mo-Sa in der Maehzeit (Voreinstellung 9-19),
nur bei Tageslicht (Sonnenzeiten Open-Meteo bzw. eigene Formel, gegen PyEphem 1 min), nie an
Sonn- und Feiertagen (bundesweit + Fronleichnam; 32. BImSchV laut Ratgebern Mo-Sa 7-20 Uhr).
Fenster = zusammenhaengende gute Stunden >= Dauer, Sicherheit 1 - max. Regenrisiko. Empfehlung
= hoechste Sicherheit vor der Frist mit 5 % Abschlag je Tag Vorlauf (Optimal Stopping: gut heute
schlaegt besser in 4 Tagen); "Gras ist schon hoch" oder unbekanntes Datum = erste gute
Gelegenheit, hohes Gras trocknet 50 % langsamer und ist 5 % frueher taunass. Faellig nach Tagen
oder nach Wuchs (Gradtage ueber 5 Grad). OFFEN: Erinnerung aufs Handy - Kanal nicht gewaehlt
(ntfy: App plant beim Oeffnen zeitversetzte Nachrichten, bis 3 Tage, ersetzbar; oder Web-Push mit
Service Worker); zweite Stufe waere eine GitHub-Schleife, die bei Vorhersageaenderung korrigiert.
Geprueft (Playwright, 25.10. 14:4x): Bestandsauswahl bekommt "rasen", Bright-Sky-Rueckfall und
Open-Meteo-Weg (nachgebaute Antwort), Kachel nass/bis 17 Uhr <-> morgen 9-17 Uhr, Fenster,
Regler speichert, Heute gemaeht setzt die Frist neu, hell und dunkel, 390 pt.
v5.45 (Nutzer: "eventuell noch eine Mittagspause einplanen"): MITTAGSPAUSE einstellbar
(`pause`, `pVon`, `pBis`), Voreinstellung AN 13-15 Uhr; ersetzt den festen Schalter `mittag`
(Mittagsruhe 13-15, Voreinstellung aus) aus v5.44, ein gespeichertes `mittag` wird verworfen.
Rechtslage: in Hessen KEINE Pflicht - die Laermschutzverordnung des Landes ist seit 01.01.2005
aufgehoben; "aus Ruecksicht auf die Nachbarn" sollen 13-15 Uhr moeglichst nur unaufschiebbare
Arbeiten laufen (Infoblatt Laermschutz der Stadt Neu-Anspach, gelesen); eine eigene Satzung von
Wettenberg fand die Websuche nicht. Pausenstunden zaehlen als "nicht deine Zeit", ein Fenster
wird dort geteilt (9-13 und 15-17). Dabei behoben (seit v5.44): im Fenster (.loc-box) griff
`.loc-box input` (volle Breite, appearance:none, Feldrahmen) - Haekchen waren unsichtbar,
Regler dicke Kaesten; jetzt `.loc-box .rz input[type=...]` mit normalen Bedienelementen.
v5.46 (Nutzer-Screenshot v5.44: "Regler kaum zu erkennen und viel zu hoch"; "Gradtage ist ein
komischer Begriff"): Regler im Rasen-Fenster jetzt EIGENE flache Form (`.loc-box .rz
input[type=range]`): 28 px Flaeche, 5-px-Bahn mit blauer Fuellung bis zum Knopf (CSS-Variable `--p`,
gesetzt in `rzEinstHtml` und in `oninput` per `rzP`), weisser 24-px-Knopf mit Schatten, hell und
dunkel - nicht mehr die System-Regler (v5.45), deren Aussehen am iPhone nicht pruefbar war.
"Gradtage" ist weg: im Wuchs-Modus stellt man den "Abstand bei 15 Grad" in ganzen Tagen ein
(intern weiter `gd` = Tage x 10, Waermesumme der Tagesmittel ueber 5 Grad; gespeicherte Werte auf
Zehner gerundet), darunter "bei 10 Grad 12 Tage, bei 20 Grad 4 Tage". Im Fenster "seither gewachsen:
48 %" statt "34 von 60 Gradtagen"; nicht faellig in der Vorhersage -> Kachel "Maehen / spaeter /
waechst kaum" statt "kein Fenster". Testseite rasentest.html gleich umbenannt.
v5.47 (Nutzer: bei "Heute gemaeht" erkennen, ob man getippt hat, und ein kleines X zum Loeschen):
nach dem Tipp steht statt des Knopfs ein gruenes Feld "Heute gemaeht" mit rundem x (`.rz-ok`,
`data-rzk="zurueck"`); x stellt Datum UND "Gras ist schon hoch" von davor wieder her (gemerkt in
`E.vor`; ohne Vorwert: Datum unbekannt). Erkennbar bleibt es, solange "zuletzt gemaeht" = heute.
Bei 320 pt bricht "Einstellungen" in eine eigene Zeile um (`.rz .loc-row` flex-wrap). Dabei:
Abtrocknungs-Etappen brechen bei neuem Regen ab ("... wieder Regen ab 16 Uhr.") statt "Regen
vorbei ab 11 Uhr - wieder Regen ab 12 Uhr" zu reihen (Nutzer-Screenshot v5.44), kein "...." mehr.
v5.48 (Nutzer, So 25.10. 15:00, Kachel "RASEN nass bis 17 Uhr": "irrelevant, heute ist
Sonntag, sowieso kein Maehen erlaubt"): `rzHeuteFrei()` liefert "" solange heute noch eine
ERLAUBTE Stunde kommt (`c.erlaubt`, Ende > jetzt + 15 min), sonst den Grund ("Sonntag",
Feiertagsname, "kein Maehtag", "vorbei"). Ist er gesetzt, zeigt die Kachel nur die naechste
Gelegenheit ("MAEHEN morgen 9-13 Uhr", ggf. im Wechsel "Danach nass") - den Zustand des
Grases nicht. Das Fenster sagt unter "Maehen" "Heute kein Maehen - Sonntag." bzw. "Fuer heute
ist die Maehzeit vorbei."; der Abschnitt "Gras jetzt" bleibt (fuer morgen nuetzlich).
Geprueft So 15:06 echt sowie Mo 10:00 (Zustand + Maehen heute), Mo 16:50 ("vorbei", Sonne
17:13), Di 07:00 (Tau bis 9 Uhr + heute 9-13).
v5.49 (Nutzer-Screenshots 25.10. 15:03, Norden: "Heute gemaeht" an/aus laesst die Anzeige springen, beide
Ansichten passen nicht aufs Display): Rasen-Fenster umgebaut. (1) Knoepfe "Heute gemaeht" / "Einstellungen"
DIREKT unter der Ueberschrift "Maehen" - darueber aendert sich beim Tippen nichts, der Knopf bleibt unter dem
Finger (vorher 17 px Sprung). Darunter immer drei Zeilen (`rzMaehHtml`: Stand / Termin / Begruendung);
`rzMaehAlt()` rechnet beim Oeffnen den ANDEREN Zustand mit, `rzGrossBinden` setzt `.rz-m` auf die groessere
Hoehe (`RASEN.mMin`, beim Oeffnen 0) - Leiste und Quelle stehen in allen Zustaenden auf demselben Pixel
(gemessen 320/375/393 pt). Knopfreihe als Grid 1,12fr/1fr (beide Zustaende gleich breit), unter 360 pt
untereinander. (2) Kompakter: Kopf "Rasen" + Ort/Stand in einer Zeile, "Heute kein Maehen - Sonntag" als Zusatz
in der Ueberschrift, "Naechster Regen" entfaellt, wenn die Etappen schon mit "wieder Regen" enden, Hinweis
"Kaestchen antippen = Werte" in der Leistenueberschrift, die Werte erscheinen als Blase UEBER der Zeile (statt im
Fluss - die schob Legende und Quelle), Leistenzeilen fest 18 px, Quelle kuerzer ("geschaetzt" statt "gerechnet").
393 x 779 (= iPhone 15/16 Pro nach Statusleiste): 874-894 px Inhalt -> 728-743, sichtbar 759. (3) ALLE Fenster
(`.loc-ovl`, auch Standort-Dialog): Abstand oben = Statusleiste + 8 px (env(safe-area-inset-top)) - wegen
viewport-fit=cover lag der obere Rand des Fensters unter der Statusleiste, "Rasen" war dort verdeckt. Unten
Home-Balken - 8 px. Am iPhone nicht geprueft (Chromium kennt die Raender nicht, gerechnet mit 59/34 pt).
v5.50 (Nutzer, Kachel "MAEHEN spaeter / waechst kaum": "heute spaeter oder irgendwann?"): Im Wuchs-Modus,
wenn die Waermesumme bis zum Ende der Vorhersage nicht reicht, steht jetzt das Datum: "nach 1.11." (= letzter
Vorhersagetag, wie "Nicht faellig bis So 1.11." im Fenster). Gemessen: "nach 1.11." 74 px, Platz 79 (375 pt);
"nach 12.11." auf 13,5 px verkleinert. Keine Hochrechnung ueber die Vorhersage hinaus (waere eine Annahme
gleichbleibender Temperatur).
v5.51 (Nutzer: "du koenntest einen Termin ausrechnen, du hast ja die Wetterdaten"; "was waere im Sommer an
einem schoenen Sonntag?"; "ist die Mittagspause sichtbar?"). TERMIN im Wuchs-Modus ueber die Stundenwerte hinaus:
`rzTagesTemp()` holt Tagesmittel (Open-Meteo daily temperature_2m_mean, past_days=60, forecast_days=16 -> auch
"zuletzt gemaeht" vor > 14 Tagen zaehlt), `rzKlimaLaden()` das Mittel 2018-2025 je Kalendertag (Archiv-API,
ERA5, +-7 Tage geglaettet, `rzKlima` im Geraet ein Jahr je Ort; zaehlt bei Open-Meteo rund 200 Abfragen, darum
einmalig). `rzFaellig`: Stunden -> Tagesvorhersage -> Klima, `grob` = unsicherste Quelle, keine 28-Tage-Grenze
mehr. Liegt der Termin (minus "frueh") hinter den Stundenwerten: `P.spaet`, Kachel "MAEHEN ~2.4. / Winterpause"
(ab 45 Tagen, sonst "geschaetzt"), Fenster "Faellig etwa Fr 2.4.2027 (in 159 Tagen)" + Quelle. Ohne Klima wie
v5.50 "nach 9.11." (Ende der Tagesvorhersage). Beispiel 25.10. (gemaeht heute, 60er Schwelle): Vorhersage bis 9.11.
bringt 22, ab Anfang November 1-3 Grad - Termin im April (Testklima aus genaeherten Monatsmitteln; das echte
Archiv lieferte im Pruefstand 429). EMPFEHLUNG korrigiert (Sommer-Simulation Mo 10:30, trocken): "Heute 15-19 Uhr"
statt jetzt - der Laengenbonus reichte bis Dauer + 3 h; jetzt bis Dauer + 1 h. Und: unter fast gleich guten
Fenstern (bis 3 Punkte unter dem besten) gewinnt das FRUEHESTE (5 % gegen 7 % Regenrisiko schob "morgen 9-13"
hinter "15-17"). "Moeglich waere schon ..." erst ab 1 h Vorsprung. SOMMER-SONNTAG (Simulation, Uhr per
page.clock, `om_sommer.json` im Scratchpad): Kachel "Maehen morgen 9-13 Uhr", Fenster "heute nicht - Sonntag",
Sonntagszeile ganz "Sonn-/Feiertag"; Mittagspause = die weissen Spalten 13-15 an Werktagen.
v5.52 (Nutzer: "in der Mittagspause ist gutes Wetter weiss - Pause, Maehbeginn und -ende anders deutlich machen,
ueber alle Tage"): Leiste im Rasen-Fenster zeigt in JEDEM Kaestchen das Wetter (Klasse aus z/pp/hell, unabhaengig
von `erlaubt`); "nicht deine Zeit" (Pause, ausserhalb von/bis, Sonn-/Feiertag, abgewaehlter Tag; nur bei
Tageslicht) liegt darueber. TEST "Darstellung (Test): A | B | C" unter der Quelle (`rz_darst`, `rzDarst()`,
Voreinstellung B): A blass (.3), B blass + Band "Maehzeit | Pause | Maehzeit" ueber der Leiste + senkrechte
Linien durch alle Zeilen (Beginn/Ende durchgezogen, Pause gestrichelt; je Zeile `.rz-vl`, top/bottom -1 px
ueberbrueckt die 2-px-Zeilenluecke), C schraffiert (`::after`, weisse bzw. dunkle Streifen) + Band + Linien.
Linien gemessen: Mitte auf 0,0 px in der Spaltenluecke (`calc((100% + 1px) * i / 16 - 1.5px)`). Befund: in A sieht
blasses Gruen aus wie "Regenrisiko erhoeht" (hellgruen), schwache Farben (trocknet ab, Boden weich) verschwinden
fast. Legende: "Sonn-/Feiertag" und "nicht deine Zeit / Pause" ersetzt durch "blass/schraffiert: nicht deine
Zeit". Die Testzeile kostet ~30 px (Oktober-Daten: 781 px Inhalt bei 753 sichtbar). AUFRAEUMEN nach der Wahl:
Gewinner fest, `RZ_DARST`/`rzDarst`/`rz_darst`, `.rz-dt`, `data-rzd`-Zweig, nicht gewaehlte CSS (`.zu` bzw. `.zu2`).
v5.53 (Nutzer: "B ist am einfachsten zu verstehen"; "fuer Fruehjahr und Herbst noch dunkel anzeigen, im Sommer
nicht noetig"): B fest - A/C, `RZ_DARST`/`rzDarst`, Testzeile, `data-rzd`, `.zu2`, `.rz-dt` entfernt, ein gespeichertes
`rz_darst` wird geloescht. Dunkle Stunden in Nachtfarbe (`.rz-dunkel` #b9c2d8, dunkel #26324d; vorher beige-grau
#ddd7cc, sah aus wie "nicht deine Zeit"). Band: je Stunde m/n/p (Maehzeit / Maehzeit aber dunkel / Pause) aus der
HEUTIGEN Zeile (`hell` der Stundenwerte, sonst morgen); "dunkel"-Stueck `.rz-bn` (#9aa6c0, dunkel #2c3a5c) - im
Oktober 17-19 Uhr, im Sommer (Untergang 21:35, Maehzeit bis 19) gar nicht. Ein Band-Stueck unter 3 Stunden bleibt
ohne "Maehzeit"-Text (passt nicht, ~31 px). Geprueft Oktober (echte Daten) und Sommer-Simulation, hell und dunkel.
v5.54 (Nutzer zum Bild v5.53: "ist es nur bis 19 Uhr dunkel? Dunkel als Kasten oder oben drueber wie die
Mittagspause?"): Das "dunkel"-Stueck endete an der 19-Uhr-Linie (Ende der Maehzeit) und las sich wie "bis 19 Uhr
dunkel". Jetzt endet der Maehzeit-KASTEN, wo es dunkel wird; "dunkel" steht OHNE Kasten wie "Pause" ueber der
GANZEN dunklen Strecke der heutigen Zeile (17-22 Uhr), darunter ein 3-px-Strich in Nachtfarbe, Text mit
Hintergrund ueber der 19-Uhr-Linie (`.rz-bp.rz-bn`). Gezeigt nur, wenn die Strecke die Maehzeit beruehrt (morgens
6-8 dunkel bei Maehbeginn 9: kein Hinweis). Die Kaestchen bleiben blaugrau (Dunkelheit aendert sich je Tag).
v5.55 (Nutzer: "du musst die Kachel oben hinzufuegen" - als KASTEN im Band verstanden, Rueckfrage abgelehnt):
"dunkel" wieder als Kasten in Nachtfarbe (`.rz-bs.rz-bn`), aber ueber die ganze dunkle Strecke (17-22 Uhr), der
Maehzeit-Kasten endet bei Dunkelheit. Die Rasen-Kachel der Startseite war vorhanden (live geprueft, Bestandsauswahl:
"MAEHEN ~2.4. / Winterpause"); fuer NEUE Nutzer ist sie weiterhin NICHT in `KZ_STD`.
v5.56 (Nutzer: "v5.55-Satz war nicht fuer dich"; "Maehen auch unten hinzufuegen - als letztes zum Aufklappen?"):
Abschnitt `rasenSec` "Rasen maehen" (Klapp-Schluessel `rasen`) NACH der 16-Tage-Vorhersage, nicht ganz unten - dort
endet der Wetterblock, danach kommen Details/Sonne/Astro. Fuer neue Nutzer zu (`KLAPP_ZU_NEU`); Daten werden nur
geholt, wenn der Abschnitt offen ist oder die Kachel gewaehlt (zu + ohne Kachel: RASEN.Z bleibt leer, geprueft).
Gleicher Inhalt wie das Fenster (`rzGrossHtml({abschnitt:true})`, ohne Titel "Rasen"). Weil es jetzt ZWEI Ansichten
gibt, haengt alles je Ansicht am Behaelter (`#kzGrossIn` bzw. `#rasenBox`): `_einst`, `_mMin`, Blase `#rzDet` und
Regler-Zahlen `#rzo_*` per `root.querySelector`. `rzZeichne(root)`, `rzAbschnitt()`, `rzGrossNeu()` zeichnet beide.
Auffrischen alle 5 min (Jetzt-Linie; Daten weiter alle 30 min). CSS der Bedienelemente `:is(.loc-box,.nowcard) .rz`.
v5.55 ("dunkel" als Kasten) beruhte auf dem Missverstaendnis - bleibt, bis der Nutzer entscheidet (v5.54 = ohne Kasten).
v5.57 (Nutzer klaert: "Kasten" meinte die KAESTCHEN je Tag und Stunde - "dunkel weglassen und nur oben drueber
schreiben"): dunkle Stunden haben kein Kaestchen mehr (`.rz-nacht`, leer; auch Regen/Tau in der Nacht entfaellt -
zeigt sich morgens als nass/trocknet ab). Im Band steht "dunkel" als Text (kein Kasten) ueber JEDER dunklen
Strecke der heutigen Zeile, 1 Stunde = Mond-Zeichen; die Linien laufen nicht durch das Wort. Legende ohne "dunkel".
Damit ist v5.55 (Kasten im Band) ueberholt. Jede Zeile endet an IHRER Dunkelheit (24.10. Sommerzeit bis 18 Uhr,
ab 25.10. bis 17 Uhr). Oktober: "dunkel" 6-8 und 17-22 Uhr; Sommer: nur Mond bei 21 Uhr.
v5.58 (Nutzer: "nochmal ueberlegen, was in die Grafik muss, was Sinn macht - noch zu unuebersichtlich"): EINFACHE
Leiste `rzLeisteEinfach` (Voreinstellung) neben der bisherigen (`rzLeiste`, "ausfuehrlich"), TEST "Grafik (Test):
einfach | ausfuehrlich" unter der Quelle (`rz_leiste`, `rzLeisteArt()`). Einfach = nur die Entscheidung "wann maehen":
Spalten = Maehzeit ohne Pause (7-px-Luecke) und ohne Stunden, die an ALLEN Tagen dunkel sind (Oktober: 9-12 | 15-16);
Zeilen heute + 6 (kein "gestern"); Sonn-/Feiertag/abgewaehlter Tag = EIN grauer Balken "Sonntag - kein Maehen";
fuenf Farben (gut, Regenrisiko = pp > Schwelle, Regen, noch nass = nass/Tau/weich, zu kalt), dunkel = leeres Feld
mit feinem Rand, vergangene Stunden blass, Jetzt-Strich in der laufenden Stunde, Empfehlung umrandet. Statt Band und
Linien ein Satz: "Spalten: deine Maehzeit 9-19 Uhr, Luecke = Pause 13-15 - ab 17 Uhr dunkel." Legende nur mit Farben,
die vorkommen. Blase wie gehabt (Zeile = eigenes Grid `.rz-er`, Huelle `.rz-el` relativ). AUFRAEUMEN nach der Wahl:
Verlierer-Funktion + CSS, `rz_leiste`, `data-rzl`, `.rz-dt`.
v5.59 (Nutzer zur einfachen Leiste, Maehzeit 9-20: "sollte bis zum Maehzeit-Ende gehen ... dunkel anzeigen, wenn die
Maehzeit laenger ist - nur Oktober/April - aber nicht die Zeitachse wechseln, das verwirrt"): Spalten IMMER die ganze
Maehzeit ohne Pause (kein Weglassen dunkler Stunden mehr). Dunkle Stunden einer Zeile werden EIN Balken "dunkel"
(`.rz-dunkel2`, `grid-column: span n`, bis zur naechsten Luecke; 1 Stunde = Mond), wie der Sonntag-Balken. Satz unter
der Leiste nur noch Maehzeit und Pause. Geprueft 9-20 Uhr: Oktober "dunkel" 17-20 in jeder Zeile, Sommer alles Kaestchen
bis 19 Uhr - gleiche Achse 9-12 | 15-19.
v5.60 (Nutzer, Norden 17:13): Blase im Rasen-Fenster "Luftfeuchte" statt "Feuchte". WARNKARTEN im dunklen Modus
(Nutzer: "Sturmboeen geht unter"): bis v5.59 hatte `html.dunkel .alert.*` nur einen dunklen Hintergrund, die Schrift blieb
die dunkle Farbe des hellen Modus (#9a3d12 auf #33210f). Jetzt helle Schrift, kraeftiger Rand 1,5 px und 6-px-Farbbalken
links (minor #fcd34d/#b08d1c, moderate #fdba74/#ea7a2f, severe #fecaca/#ef4444, extreme #f5d0fe/#d946ef). Heller Modus
unveraendert. OFFEN: Warnung als Nachricht aufs Handy mit einstellbarer Stufe - Empfehlung an den Nutzer: DWD-App
WarnWetter (Standort per GPS, Stufen und Alarm einstellbar, offiziell) statt Eigenbau; Eigenbau ginge ueber ntfy (App +
geheimer Topic) und eine GitHub-Schleife, die Bright Sky /alerts pollt - Haken: GitHub-Zeitplaene unzuverlaessig, der Ort
der App ist dem Server unbekannt (Reise nach Norden!). Entscheidung steht aus.
v5.61 (Nutzer, ausfuehrliche Leiste im Dunkelmodus: "oben bei dunkel und Pause den Button umranden"): `html.dunkel
.rz-bp` mit 1-px-Rahmen (oben und seitlich, Ecken oben rund) - gefuellt bleibt nur der Maehzeit-Kasten. Heller Modus
unveraendert. Die Wahl einfach/ausfuehrlich steht weiter aus.
v5.62 (Nutzer: "nimm die einfache Variante, aber die Mittagspause oben drueber und dunkel auch oben drueber, unten unter
dunkel alle kleinen Kacheln dunkel"): `rzLeisteEinfach` ist DIE Leiste. Kopfzeile `.rz-eband` ueber den Stundenzahlen:
"Pause" ueber der Pausen-Luecke (Luecke jetzt 24 px), "dunkel" ueber jeder Strecke von Stunden, die an mindestens einem der
7 Tage dunkel sind (heller Modus mit Nachtfarben-Flaeche, dunkler Modus beide Woerter umrandet wie v5.61). In den Zeilen
jedes dunkle Kaestchen einzeln in Nachtfarbe (`.rz-dunkel` #c3cbdd / #24304a, antippbar), kein Balken mehr. Satz darunter
"Spalten = deine Maehzeit 9-20 Uhr." AUFGERAEUMT: ausfuehrliche Leiste `rzLeiste` (Band, Linien, blass, gestern, 6-22 Uhr),
Testumschalter (`rz_leiste`, `data-rzl`, `.rz-dt`), 27 CSS-Regeln (.rz-tl/.rz-ax/.rz-r/.rz-vl/.rz-band/.rz-bs/.rz-bp/
.rz-dunkel2/.rz-weich/.rz-tau/.rz-aus/.rz-frei/.rz-uns/.rz-r1/.rz-r3 ...); gespeicherte `rz_darst`/`rz_leiste` werden geloescht.
Zurueckholen aus `wetter-giessen-v5_61.html`.
v5.63 (Nutzer: "Pause und dunkel wie im hellen Modus mit eigener Farbe, Pause darf anders sein - dann keinen Rahmen"):
Kopfzeile der Leiste mit FLAECHEN statt Rahmen, beide Modi: Pause sandfarben (#eee7d8 / dunkel #3b3427), dunkel in
Nachtfarbe (#dfe4ef / #26324d); Rahmen aus v5.61/v5.62 entfernt.
v5.64 (Nutzer: "die Farbe 1-2 px weiter aussen rum, ohne andere Abstaende zu aendern"): Flaechen "Pause"/"dunkel"
per gleichfarbigem Schatten (`--lb`, drei box-shadows) links/rechts/oben +2 px, unten +1 px - Elementgrenzen gemessen
unveraendert (Pause 190,8-225,5, dunkel 274,5-348,5 px). Testfalle: die App schaltet nach Sonnenuntergang selbst auf
dunkel - fuer helle Screenshots die Klasse `dunkel` ausdruecklich entfernen.
v5.65 (Nutzer: "rechts und links nichts hinzufuegen, sonst zu breit; schwierig, wenn nur die letzte Stunde dunkel ist;
oben den Button ohne Text, der kommt nur beim Tippen"): Kopffelder "Pause"/"dunkel" OHNE Schrift, so breit wie ihre Spalten,
Schatten nur oben +2 / unten +1 px. Tipp (`data-rzb` p / m = morgens / a = abends) -> Blase "Mittagspause 13-15 Uhr - in den
Einstellungen aenderbar oder abschaltbar" bzw. "Dunkel - Sonnenuntergang heute 17:13 Uhr, Sa 31.10. 17:02 Uhr - gemaeht wird
nur bei Tageslicht" (aus RASEN.SONNE); zweiter Tipp schliesst. Legende zeigt "dunkel", sobald dunkle Kaestchen vorkommen.
v5.66 (Nutzer: "koennen wir den Warnhinweis testen?"): `?warntest` in der Adresse -> `warnTest()` haengt unter die echten
Warnungen vier Testkarten (Stufe 1-4, "TEST - ... - keine echte Warnung"), auch wenn der Abruf scheitert. Nur im Browser
nutzbar (die Home-Bildschirm-App nimmt keine Adress-Zusaetze). Geprueft mit echter Lage 25.10. 17:45: Norden
"SCHWERE STURMBOEEN" (moderate) bis 21 Uhr + Testkarten; ohne Zusatz keine Testkarten.
v5.67 (Nutzer-Screenshot So 25.10. 19:31, Norden, 7 Tage: "nach 7 Tagen passt die Anzeige nicht, wenn ich heute
gemaeht angeklickt habe"): drei Fehler. (1) "faellig So 1.11." - ein Sonntag. Faellt der Termin auf Sonntag, Feiertag
oder einen abgewaehlten Tag, gilt jetzt der letzte Maehtag davor (`rzFrist`, nicht der Maehtag selbst oder frueher -
dann der naechste danach), Text "faellig Sa 31.10. (eigentlich So 1.11.)"; gilt in beiden Modi. "Fruehestens vor
Faelligkeit" zaehlt ab dem verschobenen Tag (Beispiel: Empfehlung Do statt Fr). (2) "Moeglich waere schon Di 27.10."
zwei Tage nach dem Maehen - es nahm die erste trockene Stunde ueberhaupt. Jetzt nur ein Fenster aus `P.W` (beginnt bei
"Fruehestens"), das mehr als 1 h vor der Empfehlung liegt; "Trocken genug ab" nur ohne Fenster bei faelligem Termin
(vorher auch bei "Faellig etwa 2.4." und "Nicht faellig bis"). (3) Der Faelligkeitstag lag hinter der Leiste (heute +
6). Die Leiste reicht jetzt bis Faelligkeit/Empfehlung, hoechstens heute + 7 (`rzLeisteBis`), und zwar fuer BEIDE
Zustaende von "Heute gemaeht" (`rzMitAlt`) - sonst kaeme beim Tippen eine Zeile hinzu. Geprueft (Playwright, Testdaten):
So "heute gemaeht" -> Sa 31.10. faellig in der Leiste, Empfehlung Do 29.10.; Mo 26.10. 10:00 vorher/nachher/zurueck je
8 Zeilen, Quelle auf demselben Pixel. Fehlen am letzten Tag Stunden (Datenende), erscheinen sie als dunkel.
v5.68 (Nutzer, Screenshot 19:36: "wenn dunkel hinpasst, bitte hinschreiben, Pause auch - die Pause-Spalte breit
genug formatieren"): Kopffelder der Leiste tragen wieder Schrift ("Pause", "dunkel", 9 px, Farben wie v5.64), die
Flaechen bleiben so breit wie ihre Spalten (v5.65), der Tipp erklaert weiter. Pausenluecke 34 statt 24 px ("Pause"
26,7 px). Passt "dunkel" nicht mit 2 px Rand je Seite in seine Strecke (eine Stunde: 21-29 px), entfernt
`rzGrossBinden` die Schrift - das Feld bleibt leer (verborgen = 0 breit: nicht anfassen). Dabei: fehlende Stunden am
Datenende galten als "dunkel" (Kopffeld zu breit, Kaestchen dunkel) - jetzt leer und nicht mitgezaehlt. Gemessen
(Testdaten): 393 pt Maehzeit bis 20 "dunkel" in 70,7 px, 320 pt bis 19 in 38,3 px, 393 pt bis 18 (eine Stunde,
28,6 px) leer; Stundenspalten bei 393 pt 21,5 px (vorher ~22,5).
v5.69 (Nutzer, 20:04: "heute gemaeht, 7 Tage eingestellt - Empfehlung Donnerstag macht keinen Sinn"): Die Wertung
`rzPlanen` zog 5 % je Tag AB JETZT ab (Optimal Stopping aus v5.44) - vor der Faelligkeit gewann damit immer der frueheste
Tag, den "Fruehestens vor Faelligkeit" zuliess (So gemaeht, faellig Sa -> Do). Jetzt 5 % je Tag ABSTAND ZUR FAELLIGKEIT
(`w.ad`, beide Richtungen), unter den fast gleich guten (3 Punkte) das mit dem kleinsten Abstand, dann das frueheste.
Ist der Rasen faellig/ueberfaellig oder "sofort", waechst der Abstand mit jedem Tag - dann wie bisher das frueheste.
"Moeglich waere schon ..." nur noch, wenn faellig oder sofort. Verschobener Termin kuerzer: "faellig Sa 31.10. (statt So)"
(v5.67 "(eigentlich So 1.11.)" brach am iPhone um). Geprueft (Testdaten): So gemaeht -> Sa 31.10. 10-13; Mo gemaeht ->
Mo 2.11. 9-13 (Risiko 11 % gegen Sa 3 %, Sa waere 2 Tage zu frueh); faellig heute/ueberfaellig -> heute; Sa ab 11 Uhr
Regen, Sa Risiko 40 % oder Sa ganz nass -> Fr 30.10. 15-17.
v5.70 (Nutzer-Screenshot 20:29, "Gras ist schon hoch": "eine Zahl hinten dran, wie gut die gewichtete Maehqualitaet
ist - evtl. waere Freitag besser als Mittwoch"): Spalte "Wert" (20 px) rechts in der Leiste = Wertung x 100 des Fensters,
das die Empfehlung an diesem Tag waehlen wuerde (`rzTagFenster`: am Empfehlungstag die Empfehlung, sonst bis 3 Punkte
unter dem besten das frueheste). Empfehlungstag gruen. "–" = kein Fenster, leer = vor "Fruehestens" (dort wird nicht
gesucht). Tipp auf die Zahl -> Blase mit der Rechnung (`rzWertText`): trocken mit 97 % (Regenrisiko 3 %) · Abstand zum
Termin -5 % je Tag (hoechstens -40 %) · Fenster lang genug bzw. -10 % · Regel 3 Punkte. "SOFORT" (Gras hoch / Datum
unbekannt) waehlt jetzt ebenfalls nach der Wertung (Abstand = Tage ab heute) statt das erste Fenster ueberhaupt - sonst
haette die Zahl der Empfehlung widersprechen koennen; Erklaertext beim Haekchen angepasst. Achte Zeile nur, wenn sie ein
Maehtag ist (die Nutzer-Leiste zeigte "So 1.11. Sonntag" als achte Zeile). Befund zur Frage Mi/Fr: bei "Gras hoch"
verliert jeder Tag Warten 5 Punkte - Fr gewinnt nur, wenn Mi deutlich riskanter ist. Stundenspalten 393 pt 21,8 px,
320 pt 12,8 px (vorher 15,3).
v5.71 (Nutzer: "um die Zahl einen Kreis - eine Flaeche als Kreis"): Wertung als runde Flaeche 20 px (`.rz-w`), hell
#e3e7ed / dunkel #2b3442, Empfehlungstag gruen gefuellt (#2e9e4a weisse Schrift / dunkel #3fae5a dunkle Schrift), "–" ohne
Kreis. Schrift 9,5 px, ab 100 8,5 px (`.w3`): "100" 13,9 px, "99" 12,0 px im 20-px-Kreis.
v5.72 (Nutzer-Screenshots 20:39, Wuchs-Modus "Faellig etwa 3.4.2027" nur "–", 8 Tage nur am Sa eine Zahl: "bitte immer
eine Zahl angeben"): JEDER Maehtag bekommt eine Wertung (`rzTagWertung`, ersetzt `rzTagFenster`): Fenster aus `P.W`, sonst
gute Fenster des Tages auch vor "Fruehestens" (`frueh`), sonst trockene ueber der Risikogrenze (`risk`), Formel wie
`rzPlanen` (Abstand zum Termin, ohne Termin -40 %); kein trockenes Fenster von "Dauer" = 0. Die Blase sagt bei
frueh/risk "nicht empfohlen", bei 0 "kein trockenes Fenster" bzw. "fuer heute ist deine Maehzeit vorbei". Sonn-/Feiertage
ohne Zahl (Balken). Die Leiste reicht bis Empfehlung/Faelligkeit, soweit Stunden da sind (vorher hoechstens heute + 7;
MOSMIX reicht weiter), Termine ueber heute + 10 zaehlen dafuer nicht. Geprueft (Testdaten): 8 Tage -> Mo 2.11. faellig
und empfohlen (90), davor 56-87; Wuchs April -> 51-59; Mo 17:30 heute 0.
v5.73 (Nutzer: "was ist, wenn der Index nicht die Dringlichkeit beruecksichtigt?" + "Grafik etwas nach oben schieben
und noch eine Woche sichtbar"): (1) Die ZAHL ist nur noch das Wetter (`rzWetterWert` = trocken-Chance x Laenge, je Tag
das Fenster mit dem besten Wetter); die EMPFEHLUNG waegt weiter den Abstand zum Termin (rzPlanen, 5 % je Tag). Darum
kann ein Tag mit hoeherer Zahl hinter der Empfehlung liegen - die Blase sagt "Empfohlen ist Di - fuer die Wahl zaehlt
auch der Abstand zum Termin (5 Tage ab heute: -25 %)". (2) Leiste 14 Tage (Open-Meteo `forecast_days=15`, Bright Sky
bis +15 Tage), zweite Woche blasser (.55) mit gestrichelter Linie davor, Legende "blasser: zweite Woche, Vorhersage
unsicherer". `rzLeisteBis`/`mehr` entfernt - die Zeilenzahl haengt nicht mehr vom Zustand ab. (3) Oben nur noch der
Zustand ("Nass - es regnet"), die Begruendung (Letzter Regen, Abtrocknen, Radar) steht unter der Leiste als "Gras
jetzt". 393 x 779: beide Wochen und die Legende ohne Scrollen sichtbar. Geprueft mit verlaengerten Testdaten
(`om_synth15.json`, zweite Woche = Kopie der ersten), hell und dunkel.
v5.74 (Nutzer-Screenshot 20:59 mit echter 15-Tage-Vorhersage: "8 Tage als Fenster lassen, die anderen zum Hochscrollen
- aber die gleichen Farben"): Die Tageszeilen liegen in einem eigenen Scrollbereich `.rz-sc` (Kopf "Pause/dunkel" und
Stundenzahlen bleiben stehen), Hoehe in `rzGrossBinden` gemessen = genau 8 Zeilen + 1 px, so lugt die gestrichelte Linie vor
Tag 9 unten hervor (ab dort "Vorhersage unsicherer"). KEIN Abblassen mehr (v5.73 .55 machte auf dunkel Beige zu Khaki und
Blau zu Stahlblau). `overscroll-behavior:contain`, Scrollstand bleibt beim Neuzeichnen. Blasen jetzt per
getBoundingClientRect relativ zu `.rz-el` (`rzBlasePlatz`) - offsetTop kennt das innere Scrollen nicht. Legende: "Weitere
Tage: in der Leiste nach oben wischen". Geprueft 393/320 pt: 202 px hoch, 8 von 14 Zeilen ganz sichtbar, Blase an Zeile 12
nach dem Scrollen 3-4 px ueber der Zelle.
v5.75 (Nutzer: "20 % als Voreinstellung"): Rasen "Regenrisiko hoechstens" Voreinstellung 20 statt 30 % (`RZ_STD.risiko`).
Einmalig: gespeichert 30 ohne Marke `rv` -> 20 (das war die alte Voreinstellung, der Speicher schreibt immer alle Werte);
danach `rv:2`, ein spaeter bewusst gewaehltes 30 bleibt. Geprueft: neu 20, alt 30 -> 20, eigene 10 bleibt, 30 mit rv bleibt.
v5.76 (Nutzer-Screenshot Mo 26.10. 07:14, Norden: "Mittwoch 100 zu hoch, wenn es morgens noch geregnet hat; Freitag
sollte schlechter sein als Samstag, weil Donnerstag Regen war"): Die Zahl in der Leiste bewertete nur das BESTE FENSTER
(trocken-Chance x Laenge) - ein Tag mit einem trockenen Fenster um 11 bekam 100, obwohl die halbe Maehzeit nass war. Jetzt
eine TAGESZAHL (`rzTagFaktoren`, `rzWetterWert`): trocken-Chance des Fensters x Laengenbonus x Anteil der guten Stunden an
den Maehstunden des Tages (0,5 + 0,5 x Anteil; halbe nasse Maehzeit = x0,75) x Vorregen (Regen in den 24 h vor dem
Fensterbeginn, bis -15 %: 1 mm x0,96, 3 mm x0,91, 10 mm x0,85, log-Verlauf). Die Blase nennt alle drei Teile ("4 von 6
Maehstunden gut: x0,83 · 2,2 mm Regen in den 24 h davor: x0,93"). Die EMPFEHLUNG (`rzPlanen`) rechnet unveraendert mit der
trocken-Chance und dem Abstand zum Termin - der empfohlene Tag kann eine niedrigere Zahl tragen als ein spaeterer, die Blase
erklaert das. Dieselbe Formel in der Rasen-App (`rasen/planer.js tagFaktoren/wetterWert`, r1.03, `out[tag].faktoren`).
Geprueft: Testdaten Mo 2,2 mm Vorregen -> 86 statt 93; Planer-Test Tag mit 6 mm Morgenregen 56 (2 von 6 gut), Folgetag 95.
v5.77 (Nutzer: "warum sind nur die morgendlichen Kaestchen umrandet, mittags nicht?" -> "alle Fenster markieren, wenn es
keinen Unterschied gibt; die Regenwahrscheinlichkeit in die gruenen Kacheln schreiben"): Rahmen um ALLE Fenster des
empfohlenen Tages, deren Regenrisiko hoechstens 3 Punkte ueber dem empfohlenen Fenster liegt (`recW` in rzLeisteEinfach;
vorher nur das eine Fenster, die Pause teilte den Tag in zwei). In gruenen und beigen Kaestchen steht das Regenrisiko in %
(`.rz-pp`, 8,5 px, dunkle Schrift auf Gruen, braun auf Beige); `rzGrossBinden` misst die Kaestchenbreite und blendet die
Zahlen unter 17 px aus (Klasse `rz-schmal` am Behaelter - 320 pt: 13 px; die Regel braucht hoehere Spezifitaet als
`.rz-er>i>.rz-pp`, sonst gewinnt display:flex). Legende "Zahl im Kaestchen = Regenrisiko in % · Rahmen = empfohlene
Fenster" als Block (`.rz-leg .rz-legun{display:block}` - als inline-flex brach der Satz in zwei Spalten). Geprueft 393 pt
hell/dunkel (Mo 9-12 und 15-16 umrandet, Zahlen 19 px breit) und 320 pt (keine Zahlen, Legende ohne den Zahl-Satz).
v5.78 (Nutzer-Screenshot 26.10. 07:55, Norden, "Gras ist hoch"/Datum unbekannt: Di 27.10. Wert 63 empfohlen (zwei gruene
Stunden nach nassem Vormittag), Mi 28.10. Wert 91 nicht - "nicht den hoechsten Wert nehmen statt den frueheren, wo es noch
nasser ist?"): `rzPlanen` wertet jedes Fenster jetzt mit der TAGESZAHL `rzWetterWert` (trocken-Chance x Laenge x Anteil
guter Stunden x Vorregen) mal dem Abstandsabschlag (5 % je Tag, hoechstens 40 %) - vorher nur trocken-Chance x Abschlag,
und die war an beiden Tagen ~95 %, so gewann der fruehere. Jetzt Di 63 x 0,95 = 60 gegen Mi 91 x 0,90 = 82 -> Mittwoch.
Grund, den der Nutzer nicht genannt hat, der aber traegt: ein Tag mit zwei trockenen Stunden ist zerbrechlich (Vorhersage
eine Stunde verschoben = Fenster weg), einer mit sieben haelt das aus; der Vorregen sagt, ob der Boden weich ist.
Gleichstandsregel (3 Punkte -> naeher am Termin, dann frueher) bleibt. Folge: auch bei faelligem/ueberfaelligem Rasen
kann ein spaeterer, deutlich besserer Tag gewinnen (bis 8 Tage Abschlag, danach fest 40 %) - vom Nutzer so gewollt.
Blase eines nicht empfohlenen Tages nennt jetzt "Wahlwert 51 gegen 86". Geprueft (Playwright, Stub `om_v578.json` im
Scratchpad: Mo Regen, Di bis 8 Uhr Regen -> Fenster 11-13 Wert 54, Mi trocken Wert 95): Empfehlung Mi 8-13 Uhr, Rahmen
um Mi 8-12 und 15-16, Di ohne Rahmen; mit `om_synth15.json` (alle Tage ~95) weiter "heute 15-17". Rasen-App r1.04:
dasselbe fuer den Fall "ueber der Zielhoehe" in `empfehlen()` (vorher erster Tag mit trockenem Fenster; jetzt bester
Wetterwert mal Abschlag je Tag Warten, 3 Punkte Gleichstand -> frueher); im Terminfenster waehlte sie schon vorher den
besten Wert. `rasen/test_app.py stub`: wie r1.03 (nur der bekannte Uhr-Artefakt "Erneut versuchen").
NUTZER BESTAETIGT (26.10. 08:15, Screenshot Norden v5.78: Mi 9-12 mit 0 % umrandet, Mi 15-16 mit 4/6 % nicht):
"so ist es ok" - die 3-Punkte-Regel fuer den Rahmen (v5.77) bleibt; bei 0-3 % nachmittags waere der Rahmen auch dort.
v5.79 (Nutzer, zwei Screenshots 09:02: "warum ist das Diagramm anders, wenn man die Kachel antippt (Fenster) und wenn
man runterscrollt (Abschnitt)?" + "ein kleines Kreuz oder Schliessen-Knopf, immer moeglich und sichtbar"): (1) Die Daten
waren gleich; im ABSCHNITT stand die Tagesliste auf So 1.11. bis So 8.11., weil der Wisch zum Seitenscrollen den inneren
Scrollbereich (.rz-sc, v5.74) bis ans Ende geschoben hatte - overscroll-behavior:contain hielt dabei die Seite fest. Jetzt
zeigt der Abschnitt ALLE 14 Tage untereinander ohne eigenes Scrollen (`rzLeisteEinfach(P,alle)` -> `.rz-sc.rz-alle`,
rzGrossBinden setzt dort keine Hoehe, Legende ohne "nach oben wischen"); das FENSTER behaelt 8 Tage + Scrollbereich.
(2) KREUZ oben rechts in JEDER Grossansicht (`kzGrossZeigen`: Huelle `.kzg-wrap` um `.loc-box`, Knopf `#kzGrossX` liegt
NEBEN dem scrollenden Kasten, nicht darin - sonst scrollte es mit dem Inhalt weg; 30 px rund, SVG-Kreuz, hell/dunkel),
der Knopf "Schliessen" unten bleibt. Damit der Titel nicht unters Kreuz laeuft: `#kzGrossIn .rz-kopf` und `.kzg-titel`
mit padding-right 34 px. Geprueft (Playwright 393 pt, hell/dunkel): Kreuz 10 px vom rechten, 8 px vom oberen Rand, steht
nach dem Scrollen an derselben Stelle, "Norden · Stand" endet 12 px davor, "Regen · naechste 2 Stunden" 58 px davor, ein
langer Titel bricht davor um (Range-Messung - die Block-Breite taugt nicht, sie reicht immer bis zum Rand); Abschnitt
14 Zeilen, 353 px, max-height none. regen24/regen7 liessen sich im Pruefstand nicht oeffnen (Stub liefert nur
Rasen-Daten); deren Titel sind kurz und linksbuendig.
UNTERSCHIED DER BEIDEN BILDER 06:59/08:13 (26.10., Nutzer: "liegen 1 Stunde auseinander und sehen komplett anders aus"):
zwei Wettermodelle. 06:59 war Open-Meteo vom Handy nicht erreichbar -> stiller Rueckfall auf MOSMIX (Fr/Sa/Mo 2.11.
trocken), 08:13 Open-Meteo (Fr Luftfeuchte 97-100 % = Tau den ganzen Tag, Mo 2.11. 7 mm Regen). Beide Quellen um 08:40
geholt und gegen die Bilder gehalten: Open-Meteo passt exakt auf 08:13 (Di 12/32 %, Mi 0/0/0/0 und 4/6). Der Rueckfall
steht nur in der Quellenzeile unten (`rzQuelle`). OFFEN (Nutzer gefragt): Ersatz sichtbar kennzeichnen ("MOSMIX-Ersatz"
neben "Stand", Werte blasser). Zweiter Unterschied: Maehzeit 8-19 (06:59) gegen 8-20 (08:13) - vom Nutzer umgestellt?
v5.80 (Nutzer: "nicht 'Heute gemaeht' als Standard oben schon angeklickt lassen, wenn man die App oeffnet oder nach
einer neuen Version neu startet"): kein Standard, ein GEISTERKLICK. Der Tipp auf die Kachel oeffnet das Fenster schon bei
pointerup; den zugehoerigen Klick schickt iOS (und Chromium mit Touch) danach an das Element, das JETZT an der Stelle
liegt - im frisch geoeffneten Fenster. Liegt die Kachel auf der Hoehe des Knopfs "Heute gemaeht" (Fenster: y 109-151 pt
bei 393 pt, je nach Kachelreihe und Scrollstand), gilt der Rasen als heute gemaeht und wird gespeichert; v5.21 hatte nur
den HINTERGRUND fuer 450 ms geschuetzt. Jetzt faengt `kzGrossZeigen` in der Capture-Phase JEDEN Klick im Fenster in den
ersten 450 ms nach dem Oeffnen ab (`ov._auf`) - gilt fuer alle Grossansichten, auch fuers neue Kreuz (v5.79), das der
Geisterklick sonst sofort geschlossen haette. Nachgestellt im Pruefstand (`v580.py`, Chromium mit has_touch, Seite so
gescrollt, dass die Kachel unter dem Knopf liegt): vorher letzt = 2026-10-26 nach dem Oeffnen, nachher null; ein echter
Tipp nach 600 ms setzt heute, das x nimmt es zurueck.
v5.81 (Nutzer: "Ja, kennzeichne den MOSMIX-Ersatz sichtbar" - nach den Bildern 06:59/08:13, siehe v5.79): Faellt
Open-Meteo im Rasen-Teil aus (`rzLaden` -> `rzBrightSky`, RASEN.SRC "bs"), steht direkt unter dem Kopf von Fenster UND
Abschnitt ein gelber Kasten `.rz-ersatz` (`rzErsatzHtml`): "Ersatz: DWD-MOSMIX - Open-Meteo um 06:59 nicht erreichbar
(<Grund>). Ab Tag 3 weichen die Modelle oft stark ab." + Knopf "Open-Meteo erneut versuchen" (`data-rzk="omneu"`, setzt
RASEN.t = 0 und laedt; zeigt "laedt ..." und ist so lange gesperrt). Grund aus der Fehlermeldung (`rzOmGrund`: timeout ->
"keine Antwort in 15 s", 429 -> "Tageslimit, HTTP 429", fetch/network -> "keine Verbindung"), gemerkt in RASEN.omFehler /
omT. Kachel bekommt die zusaetzliche Ansicht "RASEN / MOSMIX / Ersatzdaten". Im Ersatzbetrieb versucht `rzBereit`
Open-Meteo schon nach 5 statt 30 Minuten wieder. Werte bewusst NICHT blasser (v5.74: Abblassen verfaelscht Farben).
Erster Entwurf (5 Zeilen) schob die Leiste zu weit nach unten - gekuerzt auf 3 Zeilen + Knopf. Geprueft (Playwright,
`v581.py`: Open-Meteo-Stundenabfrage mit HTTP 429, Bright Sky echt): Kasten in Fenster und Abschnitt, Kachel-Ansicht
passt ohne Verkleinerung, Knopf -> Open-Meteo antwortet -> Kasten in beiden weg, Fenster bleibt offen; hell und dunkel.
v5.82 (Nutzer, Screenshots 09:22 Fenster/Abschnitt: "im Abschnitt sieht man zwei Wochen komplett - lieber auch scrollen?
Man muss nur leicht erkennen, dass man scrollen kann; halbe Zeile einblenden wirkt komisch, oder ein Doppelpfeil"): KEIN
Scrollen, sondern ein KNOPF unter Tag 8 in Fenster UND Abschnitt: "6 weitere Tage bis So 8.11." bzw., liegt die Empfehlung
dort, "6 weitere Tage · Empfehlung Sa 7.11." (gruen) -> Tag 9-14 klappen auf (`.rz-mehr` hidden), Knopf wird "Weniger Tage
zeigen". Gemerkt im Geraet (`rz_woche2`), Wechsel zeichnet beide Ansichten neu (`rzGrossNeu`). Begruendung: ein innerer
Scrollbereich in einer scrollenden Seite fing am iPhone den Wisch ab (v5.79, "anderes Diagramm"); eine halbe Zeile wirkt
abgeschnitten; ein Doppelpfeil sagt nicht, WO man wischen muss. Entfernt: `.rz-sc`-Scroll und `.rz-alle` (v5.74/v5.79), die
Hoehenmessung in rzGrossBinden, `rzLeisteEinfach(P,alle)` -> `(P)`, Scrollstand in rzZeichne, Legende "nach oben wischen";
"unter der gestrichelten Linie ... unsicherer" nur noch, wenn aufgeklappt. Geprueft (`v582.py`, 393 pt, hell/dunkel):
zu 8 Zeilen (Mo 26.10.-Mo 2.11.) in beiden Ansichten, auf 14 (bis So 8.11.), wieder zu 8, Fenster bleibt offen; Empfehlung
in Woche 2 (fällig nach 12 Tagen) -> Knopf nennt Sa 7.11., einzeilig 34 px.
v5.83 (Nutzer, Screenshot 09:36: Kopfbalken "dunkel" ab 16 Uhr, weil Mo 2.11. und So 8.11. um 16 Uhr dunkel sind - heute
war 16 Uhr aber noch gruen, "man wundert sich"; "die Breite soll mit dem Tag darunter uebereinstimmen, beim Dunkler- wie beim
Hellerwerden, im Fruehjahr also laenger"): Kopfbalken "dunkel" folgt der ERSTEN Zeile (heute) statt "an mindestens einem der
Tage dunkel" (v5.62). Spaetere Tage zeigen ihre zusaetzlich dunklen Stunden nur als Kaestchen. Geprueft (`v583.py`, Stub):
heute dunkel 17-19, irgendein Tag 16-19 -> Balken 17-19; Maehzeit ab 7: heute 7 dunkel -> Morgenfeld nur ueber 7 (ohne
Schrift, eine Spalte zu schmal, v5.68). Fruehjahrsfall nicht mit Daten geprueft, die Regel ist dieselbe (nur heute zaehlt).
Nebenbei (Nutzer: "unten im Abschnitt auch die sechs Tage ausblenden"): ist seit v5.82 so, beide Ansichten teilen rz_woche2.
v5.84 / Rasen-App r1.05 (Nutzer, Erlental 09:42: "Naechste Chance heute 15-17 Uhr - ich koennte doch jetzt schon
maehen"): FEHLER im Vorregen-Faktor (v5.76). Er zaehlte den Regen der 24 h vor FENSTERBEGINN mit harter Kante: fuer
09:44 fiel der Regen von gestern 09:44-15 Uhr noch hinein (2,2 mm, x0,927 -> Wert 86), fuer 15 Uhr nicht mehr (x1,00 ->
93) - so gewann der Nachmittag, obwohl beide Fenster trocken waren (echte Daten nachgerechnet). Jetzt (`rzTagFaktoren`,
planer.js `tagFaktoren`): EIN Bezugspunkt je Tag = erste gute Stunde des Tages (sonst Fensterbeginn), alle Fenster eines
Tages haben denselben Faktor; jede Regenstunde gleitend gewichtet 1 - Alter/24 h (direkt davor voll, vor 24 h null), statt
Kante. Erlental danach: beide Fenster heute x0,992 (gewichtet 0,13 mm) -> Gleichstand -> das fruehere: "Naechste Chance:
Jetzt bis 13 Uhr". NEU dabei: beginnt das empfohlene Fenster jetzt (<= 5 min), steht "Jetzt bis 13 Uhr" statt "Heute,
09:46-13 Uhr", Kachel "MAEHEN jetzt / bis 13 Uhr". Blase nennt den Bezug ("2,2 mm Regen in den 24 h vor 9 Uhr (je aelter,
desto weniger): x0,99"). Regression: Norden-Fall v5.78 weiter Mittwoch (Di 56, Wahlwert 54 gegen 86); test_modell 228/228,
test_app stub wie bisher.
v5.85 TEST (Nutzer: "wenn es am Vortag geregnet hat, gruene Kacheln mit leichtem Verlauf links weiss, rechts gruen -
eine Stunde, die sich ins Gruene vorkaempft - oder eine andere Idee?"): Umschalter "Vorregen (Test): Verlauf | Tropfen | aus"
unter der Legende der Rasen-Leiste (`rz_vr`, `rzVrArt()`, Voreinstellung Verlauf). VERLAUF: gruene und beige Kaestchen,
deren gewichteter Regen der 24 h davor (`rzVorregen(t)`, 1 - Alter/24 h, Kurve wie fR) Staerke >= 0,15 hat (~0,4 mm),
bekommen `.rz-vr` = linear-gradient links hell (hell weiss, dunkel Kartenfarbe, Deckkraft 0,2 + 0,5 x Staerke) -> rechts
Kaestchenfarbe; Zellblase nennt den Vorregen; Legende "heller Anfang = Regen in den 24 h davor, Boden evtl. noch weich".
TROPFEN (mein Gegenvorschlag): blauer Tropfen oben rechts am Wert-Kreis, wenn der Tages-Vorregenfaktor (v5.84) den Wert um
>= 3 % senkt (fR <= 0,97); Legende "Tropfen am Wert = Regen davor senkt den Wert (Wert antippen)". Begruendung fuer den
Tropfen: seit v5.84 ist der Vorregen EIN Faktor je Tag - ein Verlauf je Stunde behauptet eine Stundengenauigkeit, die die
Rechnung nicht hat; ob das Gras wirklich noch nass ist, entscheiden die Abtrocknungsregeln (schraffiert), nicht der Faktor.
Geprueft (`v585.py`, Stub om_v578: Mo Regen, Di bis 7 Uhr): Verlauf Di 11/12/15/16 (0,36 -> 0,29), Tropfen nur Di (56),
"aus" nichts; hell und dunkel. Erlental 26.10. zeigt in keiner Variante etwas (Regen endete 18 h vor der ersten guten
Stunde, gewichtet 0,13 mm). AUFRAEUMEN nach der Wahl: Verlierer-Zweig + CSS, `rz_vr`, `rzVrArt`, `.rz-vrt`, Klick `vr:`.
v5.86 / Rasen-App r1.06 (Nutzer, Screenshot 09:58: "Do 5.11. hat einen recht hohen Wert dafuer, dass es die zwei Tage
vorher geregnet hat - waere das nicht ein Tag fuer den Tropfen?"): ja - das Gewicht aus v5.84 (1 - Alter/24 h) vergass Regen
nach 24 h ganz. Open-Meteo Erlental: Di 3.11. 5,6 mm (1-7 Uhr), Mi 4.11. 0,6 mm Niesel bis 13 Uhr, Do ab 8 Uhr trocken -> fuer
Do zaehlte praktisch nichts. Jetzt Halbwertszeit mit Rueckblick 72 h (`rzVorregen`, `RZ_VR`) - und weil das einen echten
ZIELKONFLIKT hat, waehlt der Nutzer: Einstellungen "Regen der Vortage zaehlt: wenig | mittel | stark" (`E.vortag`,
Voreinstellung mittel; `rzVrPar`): wenig = Halbwertszeit 12 h / Abzug hoechstens 10 %, mittel = 18 h / 12 %, stark = 24 h /
15 %. Erlental 26.10. (gestern 18 mm bis 15 Uhr), mit echten Open-Meteo-Daten im Pruefstand:
    wenig   heute 87, Do 5.11. 97          -> Empfehlung "Jetzt bis 13 Uhr"
    mittel  heute 84, Do 5.11. 95 Tropfen  -> Empfehlung Mi 28.10. 15-17 ("Moeglich waere schon heute 10:15")
    stark   heute 80, Do 5.11. 93 Tropfen  -> Empfehlung Mi 28.10.
Jede Stufe, die Do sichtbar abwertet, schiebt nach 18 mm gestern die Empfehlung von heute auf Mittwoch (Gras hoch/Datum
unbekannt: nur 5 % je Tag Warten). Blase nennt die Stufe ("zaehlt nach 18 Stunden noch halb, Einstellung mittel").
Rasen-App r1.06 fest auf mittel (planer.js tagFaktoren: Halbwertszeit 18 h, 12 %), keine eigene Wahl. Geprueft: alle drei
Stufen im Fenster umgeschaltet und gespeichert, Verlauf/Tropfen folgen; test_modell 228/228, test_app stub 51 ok + bekannter
Uhr-Artefakt. Zwischenstand lag nach einem versehentlichen Abbruch kurz als WIP-Commit auf dem Arbeitszweig.
v5.87 (Nutzer, Screenshot 10:36, Stufe mittel, Verlauf: "Montag klar wegen Sonntag-Regen, aber warum Dienstag?" + "links
etwas heller, rechts etwas dunkler - fast zu gleichmaessig gruen"): Dienstag ist gewollt - derselbe Grund wie beim Do 5.11.
(Regen von vor zwei Tagen): So 25.10. 17,6 mm bis 15 Uhr, fuer Di 9 Uhr 42 h alt, bei Halbwertszeit 18 h gewichtet 2,5 mm ->
Faktor 0,937, Wert 87 (Mo 6,4 mm gewichtet -> 0,900 / 84; Do 5.11. 1,1 mm -> 0,963 / 95). VERLAUF kraeftiger: links hell
(Deckkraft 0,3 + 0,55 x Staerke statt 0,2 + 0,5), bis 50 % Kaestchenfarbe (dort steht die Zahl), ab 58 % fest dunkler
(hell rgba(0,45,10,.26), dunkel aufgehellt rgba(255,255,255,.16)). Geprueft mit echten Open-Meteo-Daten Erlental, hell und dunkel.
v5.88 / Rasen-App r1.07 (Nutzer: "haengt an der Jahreszeit, ob der Rasen noch nass ist - Temperatur, Hochsommer oder
Herbst - in den gruenen Kacheln mit Tropfen bzw. Verlauf beruecksichtigen?"; davor: "Dienstag?? Montag war ganz trocken"):
Vorregen klingt jetzt nach der VERDUNSTUNG seither ab statt nach der Uhr. Open-Meteo-Stundenabfrage um
`et0_fao_evapotranspiration` erweitert (c.et, Stunde VOR dem Stempel); `rzVorregen(t)` laeuft von t rueckwaerts (bis 72 h)
und gewichtet jede Regenstunde mit 0,5^(Verdunstung danach / eh), eh = 1 / 1,5 / 2 mm fuer wenig / mittel / stark;
liefert auch `ev` = Verdunstung seit dem letzten Regen (Blase: "seit dem letzten Regen 1,4 mm Verdunstung (zaehlt halb nach
1,5 mm)"). Nachts verdunstet fast nichts -> Regen vom Sonntagnachmittag ist Montag frueh kaum "verbraucht". Ohne et
(MOSMIX-Ersatz, alter Cache der Rasen-App) Monatsmittel `RZ_ET0_MON` bzw. `ET0_MON` (0,3 ... 4,0 mm/Tag, grob) nur bei
Tageslicht. Verdunstung Erlental: 25.-28.10. je 1,0-1,4 mm/Tag; Juli typisch ~4 (Archiv war wegen Tageslimit nicht abrufbar).
Gemessen (mittel, echte Daten 26.10. 11 Uhr): heute 82 (x0,88), Di 90 (x0,90), Do 5.11. 92 (x0,93); dieselben Daten mit
Verdunstung x3,5 als Hochsommer-Annahme: heute 87, Di 98 (x0,98, Verlauf nur noch 8-9 Uhr schwach), Do 96. Im Oktober bleibt
der Dienstag also markiert - physikalisch richtig, der Boden ist zwei Tage nach 18 mm bei ~1,2 mm Verdunstung/Tag noch
feucht; im Sommer waere er frei. Rasen-App: wetter.js holt et0 stuendlich, planer.js tagFaktoren gleich (eh 1,5 mm, 12 %).
Test: test_modell 228/228, test_app stub 51 ok + bekannter Uhr-Artefakt, Planer direkt (18 mm, 1,43 mm verdunstet) x0,893.
v5.89 / Rasen-App r1.08 (Nutzer: "bei den Usern wird nicht verstanden: 'Heute gemaeht' ungeklickt liest sich wie 'heute
ist gemaeht'"): Knopf heisst jetzt als FRAGE "Heute gemaeht?"; gesetzt bleibt das gruene Feld "✓ Heute gemaeht" mit x -
Fragezeichen gegen Haken trennt Aufforderung und Zustand. Rasen-App: "Heute gemaeht?" bzw. ohne Eintrag "Wann gemaeht?"
(vorher "Zuletzt gemaeht", las sich wie die Beschriftung eines Werts), Hinweistexte nennen den neuen Knopf. FALLE dabei: ein
`// Kommentar` HINTER einem Ausdruck mitten in einer Codezeile kommentiert den Rest der Zeile aus - hier den Knopf
"Einstellungen" und das schliessende </div>; der Syntaxcheck merkte es nicht (ASI), erst der Screenshot (Fenster in zwei
Spalten). Kommentare deshalb immer auf eine eigene Zeile. Geprueft 393/320 pt, hell/dunkel, vorher und nachher je 42 px hoch.
v5.90 (Nutzer: "den Verlauf in der dunklen Ansicht auch von Weiss nach Gruen, nicht Schwarz nach Gruen"): dunkler Modus nimmt
denselben Verlauf wie hell (links weiss nach Staerke, Mitte Kaestchenfarbe, rechts rgba(0,45,10,.26)). Geprueft mit echten
Daten Erlental, dunkel und hell.
v5.91 / Rasen-App r1.09 (Nutzer, Norden 11:49: "Mittwoch ist doch schon trocken - Donnerstag 5.11. hat Verlauf, ich sehe
keinen Unterschied zu Freitag"): Im November verdunsten in Norden ~0,9-1,2 mm am Tag; der Regen von Di 3.11. (bis 19 Uhr,
dazu Mo 2.11. ~6 mm) klang bis Do kaum ab und fiel erst am Fr aus dem 72-h-Rueckblick - ein Sprung ohne Bedeutung. Jetzt
setzt ein GANZER TAG OHNE REGEN zurueck (`RZ_VR.frei` = 24 h am Stueck, planer.js FREI): `rzVorregen` bricht rueckwaerts ab,
sobald vor einer Regenstunde 24 trockene Stunden liegen. Damit auch Erlental Di 27.10. frei (Montag ganz trocken) - die
Frage "Dienstag???" von 10:55 ist so beantwortet. Gemessen (echte Daten, mittel): Norden Mi 4.11. x0,91 (9,6 mm ohne
trockenen Tag dazwischen), Do 5.11. und Fr 6.11. x1,00; Erlental Mo 26.10. x0,88, Di 27.10. x1,00, Mi 28.10. x0,98 (0,6 mm
nachts), Do 5.11. x0,93 (Mi-Niesel + Di-Regen ohne trockenen Tag). Blase: "9,6 mm Regen vor 9 Uhr ohne trockenen Tag dazwischen,
seit dem letzten Regen 0,2 mm Verdunstung" bzw. "vor 9 Uhr mindestens 24 Stunden kein Regen". Planer direkt: 28 h trocken ->
0 mm, 18 h -> 15 mm (x0,895). test_modell 228/228, test_app stub 51 ok + bekannter Uhr-Artefakt.
v5.92 (Nutzer: "Verlauf etwas mehr im Hellen beginnen" + "schwarzer Rahmen sieht man im Tag-Modus schlecht, weisser auch -
gelb, eine Farbe fuer Tag und Nacht"): Rahmen der empfohlenen Fenster in BEIDEN Modi gelb #ffc21a 3 px mit feiner dunkler
Innenkante rgba(110,70,0,.55) (sonst verschwindet er auf dem weissen Verlaufsanfang), Wert-Kreis des empfohlenen Tages mit
gelbem Ring 2,5 px, Legende mit gelbem Muster "gelber Rahmen = empfohlene Fenster". Verlauf: links 14 % satt weiss
(Deckkraft 0,5 + 0,45 x Staerke statt 0,3 + 0,55), Uebergang bis 55 %, ab 60 % dunkler. Beinahe wieder die Kommentar-Falle aus
v5.89 (Kommentar hinter ";" vor weiterem Code in derselben Zeile) - vor dem Test gefunden; Diff jetzt immer auf "//" in
neuen Zeilen pruefen. Geprueft mit echten Daten Norden, hell und dunkel.
v5.93 (Nutzer: "das Gelb aussen rum, dass die Kachel nicht kleiner wird"): Rahmen der empfohlenen Fenster AUSSERHALB des
Kaestchens: box-shadow 0 0 0 2,5px #ffc21a + 0 0 0 3px rgba(120,80,0,.5) - zusammen 3 px = genau die Luecke zwischen den
Kaestchen; nebeneinander liegende Fenster ergeben einen durchgehenden Rahmen. Kaestchen gemessen gleich gross wie die
Nachbarn (17 x 22 px bei 393 pt). Legendenmuster mit 3/6 px Abstand. Hell und dunkel mit echten Daten Norden geprueft.
v5.94 (Nutzer, Norden 12:14: "zwei Tage markieren - Mittwoch duenner, Donnerstag dicker gelber Streifen"): ZWEITER TAG.
`rzPlanen` liefert neben `rec` jetzt `alt` = bester Wahlwert eines ANDEREN Tages, wenn er hoechstens 5 Punkte unter `rec`
liegt (Wahlwert = Tageszahl x Abstandsabschlag; je Tag das beste Fenster). Rahmen 1,5 px gelb (`.alt`, Kaestchen und
Wert-Kreis) um alle Fenster dieses Tages bis 3 Punkte Regenrisiko ueber `alt`; die Empfehlung behaelt 2,5 px. Text
"Fast gleich gut: Do 5.11., 8-13 Uhr (duenner Rahmen)." - ist `alt` zugleich die "Naechste Gelegenheit", entfaellt
dieser Satz (sonst zweimal derselbe Tag). Legende "dünn = fast gleich gut". Norden 26.10. (gemaeht heute, 8 Tage, faellig
Di 3.11. mit Niesel 0,1 mm/h 7-19 Uhr bei 2-6 % Wahrscheinlichkeit): Mi 4.11. Wahlwert 83,5 (Tag 88 x 0,95), Do 84,6
(94 x 0,90) - Gleichstand, Mi gewinnt ueber den Abstand zur Faelligkeit.
v5.95 (Nutzer, Norden: "vor allem jetzt im Herbst, wo es wirklich schlecht abtrocknet" - Mittwoch nach Niesel-Dienstag
erst spaeter, Donnerstag ganz): ABTROCKNEN NACH VERDUNSTUNG (`rzBewerten`, `RZ_TROCKEN_MM` 0,1). Bis v5.94 zog jede trockene
Stunde 1 "Standardstunde" ab (Sonne >= 30 min oder Wind >= 15 km/h: 2, Luftfeuchte >= Tau-Grenze: 0,5) - die Novembernacht
trocknete wie ein Julimittag. Jetzt zieht jede Stunde ET0 / 0,1 mm ab (`rzEt`: Open-Meteo et0, sonst Monatsmittel bei
Tageslicht). Die Tabelle 2/3/5/8 Standardstunden (x1,5 hohes Gras) bleibt = 0,2/0,3/0,5/0,8 mm Wasser auf dem Gras. Eichung:
trueber Herbsttag ET0 ~0,1 mm/h = wie bisher 1 je Stunde; Sommersonne 0,4-0,6 mm/h 4-6-mal schneller, Herbstnacht 0,01 mm/h
zehnmal langsamer. `c.hell` wird jetzt VOR der Zustandsrechnung gesetzt (der Rueckfall von rzEt braucht es). Wichtig: waehrend
Regen wird nichts abgezogen und `need` = max(need, Tabelle) - nach Starkregen haelt nachfolgender Niesel den grossen Vorrat.
Norden 26.10. (Mo 2.11. ~5,4 mm, Di 3.11. Niesel 7-19 Uhr): Mi 4.11. alt ab 8 Uhr trocken, neu nass bis 15 Uhr -> Empfehlung
Do 5.11. 8-13 (Tag 94) statt Mi, kein zweiter Tag. Vergleich alt/neu ueber 29 Tage Norden und Erlental: geaendert sind fast
nur MORGENSTUNDEN nach Abend-/Nachtregen (statt "trocken"/"Tau" jetzt "trocknet noch ab" bis 10-11 Uhr); "weich" verschwindet
oft hinter laengerem "nass" (der Boden-Zaehler laeuft parallel ab). Nicht am Rasen geprueft - Schaetzwerte. Nasse Blaetter
verdunsten eher etwas mehr als ET0 (kein Spaltoeffnungswiderstand), nicht beruecksichtigt. Rasen-App r1.10: dasselbe in
`planer.js bewerten()` (`TROCKEN_MM`, `etStd`).
v5.96 / Rasen-App r1.11 (Nutzer, Norden 12:58, zwei Screenshots: "warum ist der Maehtermin mit 'Heute gemaeht' DICHTER
dran als ohne? Dann ist das Maehen ja laenger her"): FEHLER. Der Abschlag 5 % je Tag (v5.69/v5.78) war bei 40 % gedeckelt
(`Math.max(.6, ...)`) - ab dem 8. Tag kostete Warten nichts mehr. Bei "Gras ist schon hoch" (sofort, Abstand = Tage ab
heute) lagen Do 5.11. (Tag 10) und Fr 6.11. (Tag 11) beide auf x0,60, und Fr gewann mit dem besseren Wetter (92 gegen 86;
hohes Gras trocknet langsamer, Do 8 Uhr noch nass). Nach "Heute gemaeht" (faellig Di 3.11.) war Do nur 2 Tage weg -> Do.
Jetzt `rzAbschlag(ad)` = max(0,1; 1 - 0,05 x ad) ohne 40-%-Deckel (0,1 erst ab 18 Tagen, die Stunden reichen 15). Dazu der
Gleichstand RELATIV: Empfehlung bis 3 % unter dem besten Wahlwert (vorher 3 Punkte), zweiter Tag (v5.94) bis 6 % (vorher 5
Punkte) - bei Wahlwerten um 40 waeren 3 Punkte 7,5 % gewesen und haetten Mi 28.10. mit einer Stunde (Wert 45) gewinnen
lassen. Ohne Termin (rzTagWertung, Wuchs-Modus Monate weg) bleibt der feste Abschlag 40 %. Ergebnis mit echten Daten
Norden 13:00: Gras hoch -> Do 5.11. 9-13 (43,1), duenn Fr 6.11. (41,4), "Moeglich waere schon Sa 31.10. 12 Uhr"; heute
gemaeht -> Do 5.11. 8-13 (84,6). Regression v5.78 (om_v578) weiter Mi 28.10. 8-13. Mathematisch: ohne Deckel kann "sofort"
(Abzug ab heute) nie einen SPAETEREN Tag waehlen als "faellig in n Tagen" (Abzug ab Tag n) - mit Deckel ging das. Rasen-App
r1.11: dieselbe Aenderung in `empfehlen()` fuer "ueber der Zielhoehe" (vorher Deckel 40 %, Gleichstand 3 Punkte).
v5.97 (Nutzer: "die 0 rechts, wenn kein Regen ist und es nur am Tau liegt, ist zu gering - vor allem, wenn man eine
Alternative sucht, wenn man maehen MUSS"): NOTWERT fuer Tage ohne trockenes Fenster (`rzNotFenster`, `RZ_NOT`). Guete je
erlaubter Stunde: trocken 1, zu kalt 0,6, Tau 0,5, Boden weich 0,5, noch nass 0,5 bis 0,25 nach dem Rest der Abtrocknung
(`c.nw`, in rzBewerten gemerkt), Regen 0 (Fenster mit Regenstunde zaehlen nicht). Fenster von "Dauer" Stunden: 0,3 x
mittlere Guete x (1 - Regenrisiko), kuerzer anteilig, gleich gute Folgestunden haengen sich an - hoechstens 30, echte Fenster
liegen meist ueber 40. In der Leiste als Zahl im GESTRICHELTEN Kreis ohne Flaeche (`.rz-w.nw`), nur Regen bleibt 0 im vollen
Kreis. NOTLOESUNG (`P.not` in rzPlanen): kommt das erste trockene Fenster erst 3 Tage nach dem Start (heute bei sofort/
ueberfaellig, sonst Faelligkeitstag) oder gar nicht, der beste Notwert davor mal Abstandsabschlag; Text "Notfalls: Mi 28.10.,
12-13 Uhr - kein Regen erwartet, aber noch nass vom Regen davor (gelb gestrichelt)", Kaestchen und Kreis gelb gestrichelt
(`.not`), ohne Empfehlung in der Kachel eine Ansicht "NOTFALLS Mi 28.10. / 12-13 Uhr". Blase: "Notwert 15 - am wenigsten
schlecht 12-13 Uhr ...". Geprueft mit echten Daten Norden 14:34 (Tau-Tage 14-15 statt 0, Empfehlungen unveraendert) und einer
SIMULIERTEN nassen Woche (`om_nass.json`: Luftfeuchte 27.10.-5.11. +14 Punkte; `om_nass2.json`: alles ab 27.10. +25 = gar
kein Fenster): Notfalls Mi 28.10., in der Kachel bei fehlendem Fenster. Rasen-App unveraendert (zeigt weiter 0).
v5.98 (Nutzer, Screenshot 15:12: "gestrichelten Kreis mit Symbol in den Index, den Index als Symbol-Erklaerung zum
Aufklappen; Text oben und 'Gras jetzt' unten - Empfehlung und Erklaerungen an EINER Stelle, leicht lesbar"): (1) `rzMaehHtml`
schreibt unter Stand (z1) und Termin (z2) eine Liste `<dl class="rz-dl">` mit Beschriftung links: Dann / Danach / Auch gut /
Frueher / Notfalls (bzw. Schaetzung, Wachstum), nach einem Strich der Zustand: Gras jetzt / Trocken bzw. Erwartet / Morgen
frueh / Radar bzw. Regen. Der Block "Gras jetzt" unter der Leiste (seit v5.73) ist entfernt, rzGrossHtml zeigt oben nur noch
die Zustandszeile. Weil "Gras jetzt" in rzMaehHtml steht, rechnet rzMaehAlt es fuer beide Zustaende mit - die Leiste steht
beim Tippen auf "Heute gemaeht?" weiter auf demselben Pixel (gemessen 320/393 pt). (2) Legende als `<details class="rz-legd">`
"Symbol-Erklaerung", eingeklappt, offen/zu gemerkt (`rz_leg`, Toggle in rzGrossBinden): oben Spalten/Mittagspause, die
Farbflaechen nebeneinander, darunter je Zeile Symbol + Text (`.rz-lz`): Zahl im Kaestchen, dicker/duenner gelber Rahmen,
gelb gestrichelt (Notloesung), Wert-Kreis "92", gestrichelter Kreis "15", heller Anfang, Tropfen, gestrichelte Linie. Der
Testumschalter Vorregen liegt mit darin. Quelle bleibt sichtbar darunter. Die Leiste rueckt um die "Gras jetzt"-Zeilen nach
unten (Norden: ~4 Zeilen).
v5.99 (Nutzer, Screenshot 15:38: "Leerzeichen vor dem Fragezeichen, bei Einstellungen ein Pfeil; offen nicht 'Einstellungen
zu', sondern wie 'Heute gemaeht' mit Kreis und Kreuz, gelb"): Knopf "Heute gemaeht\u00a0?" (geschuetztes Leerzeichen - das ?
bricht nie allein um), geschlossen "Einstellungen" mit Pfeil NACH UNTEN (`.rz-einb`; der Nutzer schlug "nach rechts" vor -
die Einstellungen klappen aber darunter auf, und "6 weitere Tage" / "Symbol-Erklaerung" zeigen schon nach unten), offen ein
gelbes Feld `.rz-ok.rz-ein` mit rundem Kreuz wie das gruene "Heute gemaeht"; Tipp aufs Feld oder aufs Kreuz klappt zu
(beide tragen data-rzk="einst"). Gleich gross wie die Nachbarn (393 pt 140 x 42, 320 pt untereinander 248 x 42), hell und
dunkel geprueft. Rasen-App unveraendert ("Heute gemaeht?" ohne Leerzeichen).
v6.00 (Nutzer: "Pfeil nach unten bei Einstellungen sehr gut geloest, Zumachen auch gut - beim Wert keine gestrichelte
Linie, sondern ein duenner durchgehender Strich, sieht besser aus und verwirrt weniger"): Notwert-Kreis `.rz-w.nw` mit 1 px
durchgehendem Ring (hell #98a2b3, dunkel #6d7b90) statt 1,5 px gestrichelt; der Kreis der Notloesung 1,5 px durchgehend gelb.
Die Kaestchen der Notloesung bleiben gelb GESTRICHELT (`.rz-er>i.not`). Legende "Kreis ohne Fuellung = kein trockenes
Fenster, nur Notwert bis 30". Nach v5.99 laut Regel v6.00.
v6.01 (Nutzer-Screenshot 16:03: "Mo 26.10." ragt ins erste Kaestchen; die vergangenen Stunden heute dunkel - "einfach so
lassen, wir haben den roten Strich", man erkennt nicht, dass die ersten zwei Regen waren): (1) Datumsspalte nicht mehr fest
46 px, sondern `var(--rzk)`: rzGrossBinden misst die breiteste Beschriftung (`.rz-er>.rz-k` mit justify-self:start ist so
breit wie ihr Text) und setzt die Spalte auf Breite + 2 px - die iPhone-Schrift ist breiter als die im Pruefstand, darum
am Geraet gemessen. Abstand Datum -> erstes Kaestchen jetzt >= 5,4 px (auch mit kuenstlich 12,5 px Schrift). Kaestchen bei
393 pt 16,2 statt ~17 px; deshalb (2) Grenze fuer die Prozentzahlen in den Kaestchen (`rz-schmal`) 14 statt 17 px (mit
getBoundingClientRect statt gerundetem offsetWidth) - bei 393/375 pt bleiben die Zahlen, bei 320 pt (10,6 px) nicht.
(3) Vergangene Stunden NICHT mehr abgeblasst (`.rz-vorbei` ohne opacity, seit v5.58 waren es .3) und zaehlen fuer die
Legende mit.
v6.02 (Nutzer: "Verlauf" auf die Frage nach der Vorregen-Anzeige; "die Punkte jetzt abarbeiten"): (1) VORREGEN
entschieden - der Verlauf bleibt, der Gegenvorschlag Tropfen am Wert-Kreis (`.rz-wt`), der Testumschalter (`.rz-vrt`,
`rzVrArt`, Klick `vr:`) und seine Legendenzeile sind entfernt, ein gespeichertes `rz_vr` wird beim Start geloescht.
(2) TAU ALS WASSERMENGE (`RZ_TAU` {rate 0,02 mm/h, max 0,2 mm, hohes Gras x1,5, nass ab 0,005 mm}, in `rzBewerten`
Speicher `dw` = `c.dw`): ab der Grenze "Tau ab Luftfeuchte" kommen 0,02 mm je Stunde dazu, jede Stunde verdunstet ET0
(`rzEt`) - auch bei hoher Luftfeuchte -, Regen leert den Speicher (dann zaehlt der Regenvorrat); taunass ist die Stunde,
wenn zur Stundenmitte noch >= 0,005 mm liegen. Bis v6.01 war jede Stunde ab 90 % (hohes Gras 85 %) "Tau" und darunter
sofort trocken. Zahlen per Websuche: Taunaechte auf Gras typisch 0,1-0,2 mm (HESS 23, 1179, 2019: 0,14 +- 0,12 mm je
Nacht), hoechste gemessene Rate auf Weide 0,032 mm/h; Blattwasser verdunstet etwa mit ET0 (Interzeption in MIKE SHE).
Vergleich alt/neu mit echten Daten (`v602cmp.py`, Norden 14:34, Erlental 10:00): morgens Tau 1-2 Stunden laenger (Oktober/
November bis ~11-12 Uhr), dafuer fallen "Tau"-Stunden mitten am Tag weg, die nur an der 90-%-Grenze hingen (Norden 13.10.
".tt..t" -> trocken); hohes Gras Norden Sa 31.10. vorher ganz Tau (85-89 % den ganzen Tag), jetzt ab 13 Uhr frei.
Empfehlungen verschieben sich teils (Erlental heute gemaeht: Mo 2.11. 10-13 -> 12-13; Gras hoch: Sa 31.10. 9-13 -> Di
27.10. 15-17). Notwert: Tau-Guete nach der Menge 0,75 (fast weg) bis 0,5 (voller Speicher). Blase einer Tau-Zelle nennt
die Menge ("Tau, noch 0,13 mm auf den Halmen"). Nicht am Rasen geprueft - Rate und Deckel sind Schaetzwerte.
RASEN-APP r1.12 (Nutzer: "die Punkte abarbeiten, die noch fehlen" - Rasen-App war bei v5.97-v6.02 nicht nachgezogen):
(1) Tau als Wassermenge wie v6.02 (`planer.js TAU`, `bewerten` setzt `c.dw` und `c.nw`). (2) NOTWERT: `notFenster`/`notTxt`
(Formel wie `rzNotFenster`), `tagesFenster` liefert fuer Tage ohne trockenes Fenster `not` und `notwert` (1-30, null = nur
Regen); die Liste zeigt ihn im Kreis ohne Fuellung (duenner Ring wie v6.00), "–" nur noch, wenn auch kein Notfenster
existiert. (3) NOTLOESUNG in `empfehlen()`: kommt das erste Tag mit Wert > 0 erst 3 Tage nach dem Start (ueberfaellig: heute,
sonst Beginn des Terminfensters) oder gar nicht, der beste Notwert davor x 5 % Abzug je Tag; ohne jedes trockene Fenster ist
sie die Empfehlung (`art` "Notlösung", Termin orange), sonst `notfalls` als erster Hinweis unter dem Status. Zeile gelb
(`.mf-row.not`), "notfalls 16–17 Uhr · noch nass vom Regen davor" NUR in dieser Zeile (an jedem nassen Tag waeren es drei
Zeilen), die Blase jedes Tages nennt das Notfenster. (4) "Heute gemäht ?" / "Wann gemäht ?" mit geschuetztem Leerzeichen
(v5.99). (5) Der Erklaersatz unter der Liste ist eine aufklappbare "Symbol-Erklärung" (`#mfLeg`, offen/zu `rasenLeg`), je
Symbol eine Zeile, nur vorkommende. Geprueft: test_modell 228/228, test_app stub 51 ok + bekannter Uhr-Artefakt, Szenario
(`r112.py`: 6 bzw. 15 nasse Tage auf den Stub) hell/dunkel. Stub-Werte sinken durch den Tau (Stub ohne et0 -> Monatsmittel,
Oktober 0,1 mm/h: Tau bis ~10-11 Uhr statt 9; morgen 88 -> 81, Anfang November 9-13 -> 15-17 Uhr).
v6.03 / Rasen-App r1.13 (Nutzer, Norden 28.10. 08:58, Screenshot "Gras ist schon hoch": empfohlen Di 3.11. 8-13 Uhr,
obwohl heute 15-17 Uhr trocken - "Gras ist schon hoch heisst ja, wir sollten moeglichst bald maehen"): ASYMMETRISCHER
Abschlag. `rzAbschlag(d)` nimmt jetzt den VORZEICHENBEHAFTETEN Abstand `d = rzAbstand(f,tag)`: vor dem Termin 5 % je Tag,
danach 10 % (Untergrenze 0,1 ab 9 Tagen). Bezug ist der Faelligkeitstag, bei "sofort" (Gras hoch / Datum unbekannt) und bei
UEBERFAELLIG heute - vorher zaehlte ueberfaellig ab dem vergangenen Termin, alle Tage lagen dann schon tief im Abschlag und
unterschieden sich kaum. Begruendung: zu spaet maehen schadet mehr als zu frueh (mehr als ein Drittel der Halmlaenge). Mit
den Werten aus dem Screenshot: heute 60 x 1,0 = 60 gegen Di 97 x 0,40 = 39 (vorher 0,70 = 68) -> heute 15-17 Uhr. `w.d` neu
neben `w.ad` (Gleichstandsregel sortiert weiter nach |d|). Blase: "(2 Tage ab heute, schon ueberfaellig: -20 %, je Tag Warten
10 %)", Einstellungstext "je Tag Warten 10 %". Geprueft mit Live-Daten Norden (Open-Meteo im Pruefstand nicht erreichbar ->
MOSMIX-Ersatz): Gras hoch -> Do 29.10. 15-17 (73 x 0,9) statt spaeter; heute faellig -> heute; 3 Tage ueberfaellig -> heute
(Do 72 im 3-%-Gleichstand); faellig Di 3.11. -> Mo 2.11. (85 x 0,95). Rasen-App r1.13: "ueber der Zielhoehe" 10 % statt 5 % je
Tag (`empfehlen()`, auch die Notloesung), Texte angepasst; test_modell 228/228, test_app stub 51 ok + bekannter Uhr-Artefakt.
OFFEN (angeboten, nicht beauftragt): Abschlag je Tag Vorlauf fuer die Unsicherheit der Vorhersage.
v6.04 / Rasen-App r1.14 (Nutzer, Erlental 28.10. 19:15: "warum ist Mittwoch schon ab frueh gruen?" -> "Tau stufenlos,
das wuerde mehr Sinn machen"): Die Nacht zum Mi 4.11. lag laut MOSMIX knapp UNTER 90 % (gar kein Tau), die Naechte daneben
knapp darueber (voller Tau bis 10-12 Uhr) - ein Kippschalter. Jetzt `rzTauRate(c)` (planer.js `tauRate`): Rate = 0,02 mm/h x
s x Wolken x Wind, s = (Luftfeuchte - 86) / 8 auf 0..1 (86 % nichts, 90 % halb, 94 % voll), Wolken = 0,5 + 0,5 x (1 -
Bedeckung), Wind = 1 / (1 + (V / 4,4 m/s)^4) (16 km/h halb). Hohes Gras x1,5 (vorher: Grenze 5 % tiefer). Der Speicher
(v6.02: Deckel 0,2 mm, ET0 verdunstet, nass ab 0,005 mm) bleibt. Herkunft: Mitte 90 % = Blattnaesse-Regel (Sentelhas et
al. 2008, feste 90-%-Schwelle am besten, 87-92 % richtig); Wolken/Wind ABGESCHWAECHT nach der Taumengen-Formel von Beysens
(2016, NREL pvdeg `dew_yield`) - Beysens allein gibt bei Bedeckung null, damit waeren fast alle trueben Herbstmorgen ab 7-8
Uhr trocken gewesen (geprueft und verworfen). Breite +-4 % und die Daempfung sind GESCHAETZT. Daten: Open-Meteo `cloud_cover`
(Stundenmittel wie rh), MOSMIX `cloud_cover`, Stationsmessung `cloud_cover`; fehlt sie: halb bedeckt. Einstellung "Tau ab
Luftfeuchte" in BEIDEN Apps ENTFERNT (`RZ_STD.rh` / `STD.rh` bleiben ungenutzt stehen). Vergleich (MOSMIX 28.10. abends,
Stunden 6-16, alt -> neu): Erlental Mi 4.11. Tau 5 -> 3 h (Nachtrate 0,004-0,008 mm/h), 2.11. 8 -> 4 h, 7.11. 7 -> 5 h;
Norden 3.11. (Wind 19 km/h) 6 -> 3 h, 5.11. 8 -> 3 h, 2.11. 0 -> 2 h (87 %, vorher gar nichts). Empfehlungen an beiden Orten
unveraendert (Do 29.10. 10-13). Open-Meteo war aus dem Pruefstand nicht erreichbar (429) - geprueft mit MOSMIX-Ersatz;
test_modell 228/228, test_app stub 51 ok + bekannter Uhr-Artefakt.
v6.05 (Nutzer, Screenshot vom iPhone eines Freundes 29.10. 07:47, Maehzeit 7-19 Uhr: "Pause" und "dunkel" ueber der
Leiste halb abgeschnitten, ueber der 7 ein Stummel; "allgemein gueltig formatieren, iPhone und Android"): KEIN
Geraeteproblem - Chromium zeigte es bei 320/360/375/393/412/430 pt genauso. Ursache: das Feld "dunkel" am MORGEN steht im
HTML hinter "Pause", aber in einer Spalte weiter links; die automatische Grid-Platzierung (sparse) setzt so ein Feld in
eine NEUE Zeile, die 13 px des Bands teilten sich auf zwei Zeilen (je 5 px, Schrift halbiert). Tritt auf, sobald die
Maehzeit vor Sonnenaufgang beginnt UND eine Pause gilt - bei 8 Uhr Beginn im Oktober nie, darum fiel es im Test nicht auf.
Jetzt `.rz-eband>.rz-elab{grid-row:1}`. Passt "dunkel" nicht in seine Strecke (eine Stunde; bei 320/360 pt auch zwei),
steht statt eines leeren Felds ein Mond (`RZ_MOND_K`, in rzGrossBinden gemessen wie bisher). Geprueft bei allen sechs
Breiten: alle Felder in einer Zeile, 13 px hoch, Schrift ganz drin.
WETTER-ANIMATION (06.11.2026, Nutzer nach einem YouTube-Video, in dem eine KI-gebaute App bei Regen "regnet":
"nur fuer Regen macht es keinen Sinn - wenn, dann auch andere Wetterlagen"): VARIANTENSEITE `wettertest.html`. Die echte
App laeuft darin in einem Rahmen (gleiche Herkunft), die Seite haengt eine Leinwand `#wtCv` als erstes Kind in `#hero`
und zeichnet: Regen leicht/stark, Niesel, Schnee, Schneeregen, Gewitter (alle 6-14 s weiches Aufhellen, zwei Stoesse,
0,6 s), Nebel (5 ziehende weiche Flecken), Sturm (Windstriche), Sturm + Regen (schraeg, tan = Wind/90 <= 0,75). Waehlbar:
Staerke dezent/kraeftig, Ebene "hinter den Kacheln" (Kacheln sind halbdurchsichtig, im dunklen Modus .07 - Flocken
sieht man dort voll), "nur oben" (bis 4 px ueber #kz), "ueber allem"; Ansicht hell/dunkel/wie die App; "Bewegung
reduzieren" = stehendes Bild. Grundsatz (mein Vorschlag, Nutzer zugestimmt): animiert wird nur, was gerade draussen
PASSIERT; Sonne, Wolken, klare Nacht bleiben ruhig. Zeichnen kostet im Pruefstand < 0,1 ms je Bild (101 Tropfen).
EINGEBAUT in v6.07 (nur oben, dezent) - siehe dort. Damals geplant: Ausloeser aus Radar am Ort/Station (wie Kachel "Regen") bzw. Bright-Sky-
`condition`, Pause bei unsichtbarem Startbereich (IntersectionObserver), `?wettertest` zum Erzwingen.
v6.06 (Nutzer 10.11.: "1-5 durchfuehren" nach einer Durchsicht der App): (1) STARTFEHLER. `typeof X!=="undefined"`
schuetzt NICHT vor einem top-level `let`/`const`, dessen Zeile noch nicht gelaufen ist (TDZ -> ReferenceError). `kzRender()`
laeuft beim Start vor `let _rainHourly`: die Kachel "Regen 24 h" warf bei jedem ersten Zeichnen (nur als Warnung in der
Konsole sichtbar, die Kachel blieb leer bis zur naechsten Datenlieferung). Jetzt `var` fuer `_rainHourly`/`_lastFcJ`,
`lastUVH`, `BFS_UV_STATIONS`, `_issSat`..., `_issHorizonDays`, `fullRows`... - alles, was Kacheln vor seiner Zeile lesen.
Regel: was `kzRender` anfasst, wird mit `var` erklaert. (2) REGENKARTE fest (Nutzer waehlte Relief / Verlauf / blass):
Untergrund Esri World_Hillshade, je Kachel per multiply mit #bcc0c5 (`RK_TILE`, `RK_FILL`), Farben = Palette E der Balken
(`RK_PAL` aus `REGEN_FARB`, deckend), kleinste Radarstufe (roh < 0,2 mm/h) mit 40 % (`RK_BLASS`). Entfernt: die drei
Testzeilen (`#rkGrund`, `.rk-grund`), `RK_GRUND`, `RK_RGBA`, `RK_GRAU_RGBA`, `RK_E_RGBA`, `rkGrund`/`rkFarbe`/`rkSchwach`/
`rkPalette`; gespeicherte `rk_grund`/`rk_farbe`/`rk_schwach` werden geloescht. Balken und Karte haben damit wieder
DIESELBEN Farben. Wolkenkarte unveraendert (Satellit). Zurueckholen aus `wetter-giessen-v6_05.html`. Geprueft mit
eingespielten Stufen 0,12-60 mm/h (10.11. war trocken), hell und dunkel. (3) UV "erw." KORRIGIERT (der offene Schritt aus
"Prognose gegen Messung"): `uvErwSpitze(roh,klar)` = klar x (roh/klar)^`UV_ERW_P`, p = 0,6 - nur die ZAHL in der Kachel
"UV heute"/"UV morgen" (`uvTagRechnen().prog.max`, `kzUvMorgen().erw`; die Rohwerte stehen daneben als `roh`), die blassen
Prognosesaeulen bleiben das Stundenmittel. Grund (Jensen): MOSMIX `solar` ist ein Stundenmittel, die Tagesspitze ein
Maximum ueber 10-Minuten-Werte. Fit an 60 Tag-Paaren (morgens + Vortag, 30.09.-09.11.): p = 0,59 (Bootstrap 95 % 0,47-0,71).
Jeder Tag aus den anderen vorhergesagt: Morgenprognose Bias -0,24 -> -0,01 UV, mittlerer Fehler 0,29 -> 0,19; Vortag
-0,25 -> -0,05, 0,29 -> 0,24. Nach Bewoelkung (roh/klar): 0,3-0,5 Bias -0,39 -> 0,00 (n=9), 0,5-0,7 -0,33 -> -0,06 (14),
0,7-0,85 -0,21 -> -0,05 (23), ab 0,85 -0,11 -> -0,01 (13). UNTER 0,3 nur EIN Tag (+0,16 zu hoch) - dort ist die Potenz
eine Extrapolation (10.11.: morgen roh 0,21 -> erw. 0,43 bei klar 1,26). Nur Herbsttage (Klarwert 1,1-3,5); ob p im
Sommer haelt, ist offen. `uv_prognose.py` schreibt deshalb `erw_roh` mit und `_auswertung.korrektur` nennt `p_fit` neben
`p_app` - weicht p_fit ab ~30 neuen Tagen deutlich von 0,6 ab, `UV_ERW_P` nachziehen. FALLE im Pruefstand: ein Sperrfilter
"api.open-meteo.com" trifft als Teilwort auch "air-quality-api.open-meteo.com" - "//api.open-meteo.com" nehmen.
v6.07 WETTER-ANIMATION in der App (Nutzer: "nur oben im kleinen Kopfbereich, nicht auf dem ganzen Bildschirm", alle Lagen
statt nur Regen; Vorlage `wettertest.html`, bleibt als Archiv). Leinwand `#waCv` als erstes Kind von `#hero`, z-index -1
(`.hero{isolation:isolate}` - ueber dem Hintergrund des Kastens, unter Text und Kacheln), von der Oberkante bis 4 px ueber
`#kz`, unten per mask-image weich auslaufend. AUSLOESER = das Symbol, das oben steht: `zustandZeigen()` merkt `_zuIc`
(Symbol) und `_zuMb` (Bodenrate aus dem Radar, sonst null) und ruft `waPruefen()`. rain -> `waRegen(mm/h)` (unter 0,5 Niesel =
viele kurze Tropfen, 0,5-8 mm/h in vier Stufen dichter/laenger/schneller), snow, sleet, hail, thunderstorm (Regen + weiches
Aufhellen alle 6-14 s, zwei Stoesse in 0,25 s), fog (5 ziehende Flecken); Windstriche bei trockenem Symbol ab Boeen 62 km/h
(`WA_STURM`, Bft 8) oder Symbol "wind". Wind kippt den Regen (tan = Wind/90, hoechstens 0,75; bei Sturm die Boe). Sonne,
Wolken, klare Nacht: nichts. Meldet nur die Station etwas (kein Radar), muss sie juenger als 2 h sein. Dichte `WA_K` 0,9,
Deckkraft `WA_A` 0,4 - bei 390 pt 28-52 Tropfen bzw. 18 Flocken; Zeichnen 0,015 ms je Bild. Laeuft nur, solange der Kasten
zu sehen (IntersectionObserver) und die Seite im Vordergrund ist. EINSTELLUNG unter Kacheln waehlen > Einstellungen:
"Wetter-Animation oben" Aus | Standbild | Bewegt (`wetterAnim`); ohne eigene Wahl entscheidet "Bewegung reduzieren"
(dann Standbild, der Hilfetext sagt es - siehe v3.94), "Bewegt" schaltet ausdruecklich ein. VORSCHAU-Knoepfe Regen /
Schnee / Gewitter / Nebel / Sturm: 12 s, scrollt nach oben (an trockenen Tagen saehe man sonst nichts; die
Home-Bildschirm-App nimmt keine Adress-Zusaetze). Im Browser `?wettertest=regen|niesel|schnee|schneeregen|gewitter|nebel|
sturm|sturmregen`. Modul steht bei `_condIcon` und nutzt nur `var`/Funktionen (v6.06-Regel). Geprueft (Playwright): alle
Lagen hell/dunkel, Ausloeser ueber `zustandZeigen` (Radar 0,3/3/15 mm/h -> Niesel/Regen/Starkregen, Station Schnee,
Schneeregen, Gewitter, Nebel, Boeen 70 trocken und mit Regen, Boeen 30 nichts, Station 5 h alt nichts), Einstellung,
Vorschau, Pause beim Wegscrollen, reduzierte Bewegung, 320/390/430 pt. Nicht am iPhone geprueft; Staerke und Dichte sind
meine Wahl ("dezent") - bei Bedarf Regler nachruesten.
v6.08 (Nutzer-Screenshot 10.11. 17:44, Temperaturverlauf mit Achse 11/8/5/2/-1: "die Null-Linie auf jeden Fall immer
einzeichnen, dass man sieht, wann Frost ist oder war"): `chartSkala(mn,mx)` -> {lo,hi,st,T}. Linien stehen jetzt auf GANZEN
Vielfachen des Schritts (1/2/5/10 Grad, hoechstens 7 Abstaende) statt auf Vierteln des Bereichs - die Null ist damit von
selbst eine Linie, sobald sie im Bereich liegt: blau (`CO.frost`, hell #2f7fe0 / dunkel #7fb8ff, 1,4 px, ueber der Flaeche,
unter der Kurve), "0°" fett in derselben Farbe an der Achse. Nebenbei behoben: bei nicht durch 4 teilbarem Bereich stand
die gerundete Zahl bis 0,5 Grad neben ihrer Linie. FROSTNAEHE (`CHART_FROST_NAH` 5): liegt der Tiefstwert des Fensters
(72 h zurueck, 48 h voraus) bei hoechstens 5 Grad, wird der Bereich nach unten bis 0 gezogen (Linie am unteren Rand);
bei Dauerfrost mit Hoechstwert ab -5 Grad nach oben bis 0. BEWUSST NICHT "immer": im Sommer (14-30 Grad) laege die Kurve
sonst in der oberen Haelfte, unter -5 Grad Hoechstwert ist ohnehin alles Frost. Geprueft (Playwright, echte Kurve auf acht
Spannen gestreckt, hell/dunkel): 0,3..9,2 -> Linien 0/2/.../10; 3,2..12 -> 0..12, Null am unteren Rand; -6..2,4;
-4,5..-1,2 -> Null am oberen Rand; -13..-7,5 und 14..30,5 ohne Null; 1,1..2,9 -> 0..5 in 1er-Schritten.
VARIANTENSEITE `symboltest.html` (Nutzer 10.11.: "die kleinen Symbole fuer Sonne und Wolken etwas schicker - sehen so
elementar aus"; die jetzigen stammen aus v4.08, `ikonentest.html` Variante B). Fuenf Saetze mit allen zwoelf Zustaenden,
je im Kopf (54 px), als Stundenleiste (28 px) und 16-Tage-Liste (26 px), hell/dunkel: A Stand der App, B plastisch (Sonne
mit Lichthof und runden Strahlen, "bewoelkt" in zwei Lagen, Sterne beim Mond, schraege Tropfen), C Linie (Kontur in
`currentColor`, Farbe nur fuer Sonne/Regen/Blitz; Sonne und Mond per Maske hinter der Wolke ausgeschnitten), D flach (zwei
Toene je Flaeche, kein Verlauf/Schatten), E kraeftig (satte Verlaeufe, Lichtringe statt Strahlen, blaeuliche Wolken, Regen
als Striche). Wolke und Mondsichel sind je EIN berechneter Pfad (`WOLKE` aus drei Kreisen, `sichel()`), viewBox 24 wie
`icon()` - der Gewinner laesst sich direkt in `icon(name,size)` einsetzen. Unten laeuft die ECHTE App im Rahmen: die Seite
ersetzt `F.icon` und ruft `zustandZeigen()`, `renderStrip(chartRows||lastRows)`, `renderForecast(_lastFcJ)`. Befund beim
Bau: auf dem hellen, cremefarbenen Kasten tragen weisse Wolken nur ueber Schatten bzw. Ton - D brauchte dunklere Toene
(#dae2eb/#bdc9d7), sonst sah "bewoelkt" wie ein halber Balken aus; Lichthof/Ringe muessen ganz im 24er-Feld liegen (sonst
gerade Kante). ABGELEHNT (Nutzer 10.11.: "prima gemacht, aber alles keine Verbesserung - wenn, dann muesste sich
etwas bewegen"): keiner der Saetze B-E wird uebernommen, die Zeichnung der App bleibt. Seite bleibt als Archiv.
VARIANTENSEITE `symbolbewegt.html` (Nutzer 10.11.: "die Sonne, die Strahlen sich bewegen, die Wolken ein bisschen -
guck, ob man was simulieren kann, was gut aussieht"): die Symbole der App UNVERAENDERT (`iconBew(name,size,M)` =
`icon()` aus v6.08, nur die Sonne ganz ins 24er-Feld gerueckt - ihre Strahlen sind in der App am Rand abgeschnitten,
beim Drehen saehe man die Kante), bewegt per SMIL im SVG selbst: Strahlen drehen (8-fach gleich, also 45 Grad je
Umlauf/8), Scheibe atmet, Wolken pendeln waagrecht, Tropfen/Flocken/Hagel fallen mit Ein- und Ausblenden, Blitz zuckt,
Nebel- und Windbaender schieben, Mond wiegt +-3 Grad. Drei Staerken `STUFEN` (ruhig: Umlauf 110 s, Wolke +-0,45
Einheiten in 11 s; deutlich: 48 s, +-0,85 in 7,5 s; lebhaft: 20 s, +-1,35 in 4,8 s) + "steht still", je Kopf 54 px,
Leiste 28 px, alle zwoelf Zustaende; unten die ECHTE App im Rahmen (Staerke, "ueberall" | "nur oben im Kopf").
SMIL statt CSS, weil die Regel `prefers-reduced-motion` der App jede CSS-Animation abschaltet. `sparen(win,wurzel)`:
IntersectionObserver haelt per `svg.pauseAnimations()` alles an, was nicht zu sehen ist (auch seitlich weggescrollte
Zellen der Stundenleiste), ein MutationObserver findet neu gezeichnete Symbole. GEMESSEN (Chromium ohne GPU, App im
Rahmen, 5 s): still 0,5 % Hauptfaden / 5,8 % eines Kerns ueber alle Prozesse; EIN Symbol im Kopf per SMIL 15,6 % /
28,4 %; alle sichtbaren (8 von 122) 34,6 % / 55,5 %; ohne `sparen` 47 % Hauptfaden. Jedes SMIL-Bild laesst das ganze
Dokument neu malen. Gegenprobe: dasselbe Kopf-Symbol als EBENEN (je ein <svg> fuer Strahlen, Scheibe, Wolke,
uebereinander, CSS-Animation nur auf `transform` des <svg>, will-change) 1,1 % / 15,4 % - die Bewegung laeuft dann im
Compositor. FOLGERUNG fuer einen Einbau: nicht SMIL, sondern Ebenen + CSS-transform, nur das Kopfsymbol (hoechstens
noch die sichtbaren Zellen), Schalter wie die Wetter-Animation (Aus | Standbild | Bewegt; die Kill-Regel braucht dann
eine Ausnahme fuer diese Klasse). Vorbilder (Websuche): Meteocons (meteocons.com, MIT, bewegte SVG/Lottie) und amCharts
(CC BY 4.0, CSS). Nicht am iPhone geprueft (kein WebKit im Pruefstand). Wahl der Staerke und des Orts steht aus.
Nachtrag 10.11. (Nutzer am iPhone, dunkle Ansicht - die Seite LAEUFT dort): "Teils, Nacht ist ja Quatsch" (als
Beschriftung verstanden -> "Klare Nacht" / "Nacht, teils bewoelkt"), "bei klarer Nacht koennten noch ein paar Sterne
funkeln", "beim Regen und allen 4 statt 3 und etwas filigraner, so dass man den Schnee noch als Schnee erkennt auf dem
kleinen Bild - evtl. werden 4 auch zu klein - Apple hat das aber so". Eingebaut: drei Funkelsterne neben dem Mond
(`stern(x,y,r,i)`, vierzackig, Deckkraft 1 -> 0,15 -> 1, je Stern anderer Takt); Schalter "Regen, Schnee" (`NIED`,
gemerkt `nied`, Voreinstellung "4"): "3 wie jetzt" | "4 fein" (vier Tropfen Massstab 0,46 statt 0,62-0,68 in W-Form
`P4`, Schnee vier Sterne Radius 1,75 mit Strich 0,8 statt drei mit 1,15, Hagel vier Koerner r 1,2) | "4 Striche" (Regen
als vier schraege Striche 1,15 breit wie bei Apple, Schnee wie "4 fein"). Befund: bei 28 px bleibt der Schnee in allen
drei Fassungen klein (Stern ~4 px); in der hellen Ansicht ist er auf der cremefarbenen Karte blass.
GEWAEHLT (Nutzer 10.11.): "4 sind besser und Striche statt Tropfen. Und beim Nebel 3 statt 2 und Wind 4 statt 3
Puste-Striche." -> Voreinstellung `NIED` "strich" (Marke `nv2`, eine aeltere gespeicherte Wahl gilt nicht mehr); NEBEL drei
Baender (y 16 / 19,1 / 22,2, Strich 1,7 statt 2,1, Wolke 0,9 hoeher); WIND vier Puste-Striche `band(y,x0,x1,w,dir,i)`
(Strich 1,7 statt 2,25): zwei mit Kringel nach oben, einer nach unten, der vierte glatt, Enden VERSETZT - uebereinander
gestapelt sahen die drei Kringel wie eine 8 aus. Offen: Staerke der Bewegung, wo sie laeuft, und ob die neue Zeichnung
(Striche, Sterne, Nebel, Wind) auch stehend in `icon()` der App soll.
VARIANTENSEITE `himmeltest.html` (Nutzer 10.11., sieben Screenshots der Apple-Wetter-App: "in anderen Apps gibt es
halt ein richtiges schoenes Bild als Hintergrund und keine Symbole"): die echte App im Rahmen, dazu eine Leinwand `#hiCv`
als erstes Kind von `#hero` (z-index -2, also UNTER `#waCv` - Regen/Schnee der App fallen davor). GEMALT, kein Foto:
Verlauf nach Sonnenhoehe (`sonnenhoehe(ms,lat,lon)`, Naeherung ~1 Grad; Tag blau, um den Horizont violett/orange, Nacht
marineblau), mit der Bedeckung ins Grau gezogen (ab 50 %, Regenwolken dunkler); Wolken = Rauschen in 5 Oktaven
(`rauschen`, `feld(seed)` 320x200, links/rechts nahtlos, leicht verzogen), Schwelle = QUANTIL, damit wirklich N der
Flaeche Wolke ist (`textur`), zwei Lagen, die verschieden schnell ziehen (3 und 7 px/s, 10 Bilder/s); Sterne nur in der
dunklen Ansicht unter -3 Grad Sonnenhoehe. `passen()` haelt die Schrift lesbar: helle Ansicht Himmel mindestens 62 %
hell (mit Weiss gemischt), dunkle hoechstens 34 % (abgedunkelt) - ein Nachthimmel in der hellen Ansicht wird darum
blass-lila. Schalter: Lage (wie jetzt aus `snap.cloud`/`_zuIc`, sonst zehn feste Faelle; Regen/Schnee schalten
`_wa.test` der App dazu), Staerke aus/dezent/mittel/kraeftig (Voreinstellung kraeftig), Flaeche "oben, laeuft aus"
(Maske, Kacheln bleiben auf der Karte) | "ganze Karte" (Kacheln dann staerker hinterlegt, unten ein Schleier in
Kartenfarbe), Symbol zeigen | weglassen (`#condIc`), Ansicht. Text im Kopf bekommt einen Schein in Kartenfarbe.
GEMESSEN (Chromium ohne GPU, 5 s): aus 2 % Hauptfaden / 6 % eines Kerns, Himmel bei 10 Bildern/s 8,5 % / 17,8 %
(bei 15: 12,2 % / 22,6 %). Fuer einen Einbau: Wolkenlagen einmal zeichnen und per CSS-transform schieben (wie bei den
Symbolen gemessen), oder ganz stehen lassen. GRENZE, dem Nutzer gesagt: Apples Bilder sind gestaltete, in Echtzeit
gerechnete Szenen ueber den GANZEN Bildschirm mit duenner weisser Schrift; unsere Karte traegt farbige Temperatur,
Pfeile und neun Kacheln - das Bild kann nur dahinter liegen. Kleine Symbole hat Apple auch (Stundenleiste, Tagesliste:
weisse Glyphen). Nicht am iPhone geprueft. Wahl steht aus.
VARIANTENSEITE `designtest.html` (Nutzer 10.11., Bildschirmfilm Apple-Wetter Tokio -> New York: "sogar mit
Ueberblend-Effekt"; "unsere App ist technisch auf hohem Niveau, sieht aber nach einer Billig-App aus - irgendwie stimmt das
Design nicht, die Kacheln oben finde ich gut, aber keine Idee, was wir umgestalten"). GEMESSEN im ersten Bildschirm
(390 x 844, Kopf + Karte): 41 Textelemente, 9 Schriftfarben, 8 Schriftstaerken (400-900, am haeufigsten 800), 10
Schriftgroessen, 11 Elemente mit Rahmen; dazu Werkzeug sichtbar ("Kacheln waehlen", "Pause", "Alle auf/zu", Version,
Stationszeile) und ein Farbschleier in Temperaturfarbe hinter der Seite (`#bg`). Die Seite zeigt die ECHTE App in vier
Fassungen, NUR per CSS in den Rahmen gelegt (Aufbau unveraendert): A wie jetzt; B "ruhig" (Klasse `dz-ruhig`: Temperatur in
Schriftfarbe statt Temperaturfarbe, Gewicht 300 statt 830; Kachelwerte 650 statt 800 und ohne Farbe; `--line` fast
unsichtbar = keine Rahmen; `#bg`, Stationszeile, Version weg; "Live"-Abzeichen als gruener Punkt; Abschnittstitel normal
geschrieben 18 px statt VERSALIEN mit Linie; "jetzt"-Spalte grau statt orange; Fusszeile der Kacheln blass) -> 5 Farben,
0 Rahmen, Staerken 300-750; C = B + Himmel oben in der Karte (wie himmeltest, kraeftig); D "wie Apple" (`dz-apple`, immer
dunkel: Leinwand als erstes Kind von <body> hinter Kopf UND Karte, Karte durchsichtig, Zahl 96 px Gewicht 200 weiss und
mittig, Symbol weg, Kacheln als Glas mit backdrop-filter). UEBERBLENDEN: `neu()` merkt das alte Bild (`Z.alt`), der neue
Himmel wird darunter gezeichnet, das alte blendet in `BLENDE` = 1,3 s aus (im Film rund 1 s). `himmel(...,apple)` laesst in D
hellere Himmel zu (bis 40 % statt 34 %). FALLE: `#bg` (fixed, z-index 0) liegt sonst UEBER einer Leinwand im <body>.
Nicht am iPhone geprueft; die duenne Zahl steht im Pruefstand gesperrt ("3 , 5"), das ist dessen Schrift. Wahl steht aus;
bei einer Wahl B/C/D wird das ein Umbau von index.html in Schritten (Farben, Schrift, Rahmen, Hintergrund einzeln).
Nachtrag 10.11. (Nutzer, Screenshot Apple "Tokio": "Apple hat ganz oben keinen Kasten um die oberste Wetteransicht,
und der Hintergrund ist der gesamte Hintergrund fuer alles"): Entwurf E "Himmel ueberall" (`flaeche:"fest"`, Klasse
`dz-fest`; D heisst jetzt "Himmel im Kopf"): Leinwand `position:fixed` ueber das ganze Fenster, bleibt beim Scrollen
stehen; ALLE Karten werden Glas, weil sie `background:var(--card)` nutzen - `--card:rgba(26,34,54,.42)` + backdrop-filter
16 px auf `.strip-card/.chart-card/.nowcard`; Abschnittstitel mit Schatten. Dafuer ist das Rauschen jetzt auch SENKRECHT
nahtlos (`rauschen(...,per,py)`, `PY` = 4 Zellen) und `schicht()` legt die Textur im richtigen Seitenverhaeltnis
untereinander - vorher wurde sie auf hohen Flaechen 1,7-fach in die Hoehe gezogen (Ballen statt Schlieren). GEMESSEN
(Chromium ohne GPU, 5 s, Himmel zieht mit 10 Bildern/s): B ohne Himmel 1,6 % Hauptfaden / 7,8 % eines Kerns, D 13 % /
23 %, E 18,5 % / 34 % (ganzes Fenster + Weichzeichner hinter jeder Karte). Fuer einen Einbau von E: Himmel STEHEND oder
als zwei fertig gemalte Lagen per CSS-transform, Weichzeichner sparsam. Zeichnungen auf Canvas, die mit der Kartenfarbe
"radieren" (FLAECHE), muessten bei durchsichtigen Karten geprueft werden. Nicht am iPhone geprueft.
Nachtrag 10.11. 21:14 (Nutzer, Bildschirmfilm Apple "Tokio" beim Scrollen; er sah bei uns Entwurf D: "bei Apple bleibt
beim Scrollen oben die Ortschaft stehen und der Hintergrund mit den Sternen; der Hintergrund ist etwa drei Viertel vom
Bildschirm - entweder komplett bis unten oder 75 %, dann weiss ich nicht, welche Farbe der Rest bekommt"). Im Film
gemessen: EIN Verlauf ueber den ganzen Bildschirm, oben dunkel, unten heller; die Sterne stehen nur im oberen Teil - es
gibt keine Restfarbe. Der Kopf schrumpft auf "Tokio / 5 Grad | Wolkenlos" und bleibt stehen, die Karten verschwinden
darunter. Entwurf E entsprechend: Sterne blenden zwischen 50 und 85 % der Hoehe aus, Nacht unten heller (54,62,112);
`header` sticky (Rand -16 px, damit er die ganze Breite deckt), dahinter `#hiKopf` = AUSSCHNITT derselben Himmel-Leinwand an
der Stelle des Kopfs (`kopfZeichnen`, nach jedem Himmelbild) - so ist der Kopf dicht und man sieht keine Kante, unten 12 px
weich; `#dzMini` "2,8 Grad | Klar" erscheint, sobald die grosse Zahl unter dem Kopf liegt (`miniPruefen` am Scroll-Ereignis,
absolut gesetzt, damit nichts springt). Die Testseite stellt einmalig auf E (Marke `ev2`). Geprueft bei Scroll 0/330/1200,
Tag und Nacht; C und D unveraendert (Kopf nicht sticky).
v6.09 (Nutzer-Screenshot 10.11. 19:02, Bild "Mond im Jahr": "das Kaestchen mit den Stunden kann auf jeden Fall
groesser"): Kasten mit den beiden Dauern in `mjZeichnen` Schrift 14 statt 10 px (800), 46 statt 32 px hoch, Mond-/
Sonnenzeichen Radius 7 / 4,8 statt 5 / 3,4, Ecken 10 px; Breite = Text + 43 (bei 393 pt rund 118 statt 85 px). Die Suche
nach dem freien Platz (v4.96: neben der heute-Senkrechten, Ring = 1000 Strafpunkte) rechnet mit der neuen Groesse.
Geprueft mit verstellter Uhr an sechs Tagen (12.01., 20.03., 21.06., 28.08., 03.10., 10.11.) bei 393 pt und am 10.11. bei
320 pt: kein Ring verdeckt, Kasten ganz im Bild. Der Tipp-Kasten `#mjTip` (HTML) ist unveraendert.
v6.10 SYMBOLE NEU GEZEICHNET, DAS GROSSE OBEN BEWEGT SICH (Nutzer 10.11. nach `symbolbewegt.html`: "4 sind besser und
Striche statt Tropfen, beim Nebel 3 statt 2 und Wind 4 statt 3 Puste-Striche", "bei klarer Nacht ein paar Sterne
funkeln", "entweder ruhig oder deutlich, lebhaft ist zu viel - in der App die Geschwindigkeit verstellen mit Antippen,
eventuell auch mit aus, also Stufe 1 2 3"). `iconTeile(name)` liefert je Symbol eine Liste TEILE {d: Verlaeufe/Filter als
Funktion der id, b: Zeichnung, a: Bewegung oder null}; `icon(name,size)` legt sie in EIN <svg> (stehend, ueberall wie
bisher: Stundenleiste, Listen, Kacheln, `sunSmall`), `iconBewegt(name,size,M)` legt je Teil ein eigenes <svg>
uebereinander (`.ib`) und bewegt nur dessen transform/opacity per CSS (`@keyframes sbDreh/sbPuls/sbPendel/sbFall/
sbFlocke/sbBlitz/sbFunkel/sbWieg`, Laengen als px in CSS-Variablen, Dauer in `--sd`). NICHT SMIL: gemessen (Chromium
ohne GPU, 5 s) Stufe 0 2,1 % Hauptfaden / 6,0 % eines Kerns, Stufe 3 1,4 % / 9,0 % (SMIL auf der Testseite: 15,6 % /
28,4 %). ZEICHNUNG: Regen vier schraege Striche, Schnee vier feine Sterne, Schneeregen Strich/Stern im Wechsel, Hagel
vier Koerner (alle in W-Form `P4`), Nebel drei Baender, Wind vier Puste-Striche mit versetzten Kringeln, klare Nacht mit
drei Sternen, Sonne ganz im 24er-Feld (r 6,1 statt 6,6; Strahlen waren am Rand abgeschnitten), <svg> mit
overflow:visible (Schatten). BEWEGT wird nur das grosse Symbol im Kopf: `symbGross(name)` in `zustandZeigen`, eingesetzt
nur bei Aenderung (`il._sbK`, `il._sbN`) - sonst begaenne die Bewegung bei jeder Datenlieferung von vorn. STUFEN
`SB_STUFEN` 0 = steht, 1 ruhig (Strahlenumlauf 110 s, Wolke +-0,45 Einheiten in 11 s), 2 dazwischen, 3 deutlich (48 s,
+-0,85 in 7,5 s); gemerkt `symbBew`; ohne eigene Wahl Stufe 2, bei "Bewegung reduzieren" 0 - eine gewaehlte Stufe gilt
immer (`html.sbw` hebt die Kill-Regel fuer `.ib>svg` auf). BEDIENUNG: Antippen des Symbols oder des Worts darunter
(`#mainBox .cnd`) schaltet aus -> 1 -> 2 -> 3 -> aus, Blase `#sbTip` "Symbol bewegt sich · Stufe 2 von 3" 1,9 s;
dazu unter Kacheln waehlen > Einstellungen "Wettersymbol oben bewegen: Aus | 1 | 2 | 3" (`#sbSeg`, `sbAnzeigen`). Ist der
Kasten nicht im Bild, ruht die Bewegung (`html.sbaus`, IntersectionObserver). Geprueft (Playwright): alle zwoelf
Symbole stehend 54/28 px hell und dunkel, alle zwoelf bewegen sich, Antippen 3-0-1-2-3, Einstellung, Knoten bleibt bei
wiederholtem `zustandZeigen`/`kzRender`, "Bewegung reduzieren" (Start 0, nach Antippen laeuft Stufe 1 mit echter
Dauer). Nicht am iPhone geprueft. Testseiten `symbolbewegt.html`/`symboltest.html` setzen fuer ihre Vorschau
`F.symbGross` und `_sbK=null`. Zurueckholen der alten Zeichnung aus `wetter-giessen-v6_09.html`.
v6.11 ENTWURF E, SCHRITT 1 "RUHIG" (Nutzer 10.11. nach `designtest.html`: "E einbauen"; Einbau in Schritten: v6.11 Farben
und Schrift, v6.12 Himmel und Glas-Karten, v6.13 stehender Kopf). Ein Block am ENDE des <style> ("v6.11 RUHIG"), Vorsatz
`html:root` (derselbe Rang wie `html.dunkel`, gewinnt als spaetere Regel) - zuruecknehmen = Block loeschen. Gilt in ALLEN
Ansichten: `--line` fast unsichtbar (keine Rahmen), `--bg-a/b` einfarbig (#f2f3f6 / #0d1219), `#bg` (Schleier in
Temperaturfarbe) aus, grosse Temperatur in Schriftfarbe und Gewicht 300 (vorher Temperaturfarbe, 830; `!important`, weil
die Farbe inline gesetzt wird), "Live"-Abzeichen als gruener Punkt (demo gelb, veraltet in Warnfarbe), Kachelwerte 650 ohne
Farbe (Pillen mit eigenem Hintergrund ausgenommen: `:not([style*="background"])`), Fuss der Kacheln blass (.55, im
Bearbeiten voll), Abschnittstitel normal geschrieben 18 px ohne Linie, Karten ohne Rand, "jetzt"-Spalte grau. ANDERS als im
Entwurf: Version und Stationszeile BLEIBEN (leiser) - die Version zeigt, welche Fassung geladen ist. `themaFarbe()` setzt
`theme-color` auf den Seitengrund (vorher Temperaturfarbe aus `setHaze`). Geprueft (Playwright, echte Daten, 393 pt): ganze
Seite hell und dunkel, keine Fehler.
v6.12 ENTWURF E, SCHRITT 2 "HIMMEL" (neue Ansicht, VOREINSTELLUNG): `ANSICHTEN` = himmel | auto | hell | dunkel (Knopf oben
schaltet im Kreis, Wolken-Zeichen = Himmel; Blase "Himmel" / "klassisch ..."). Einmalig bekommen ALLE "himmel" (Marke
`ansichtV2`, gesetzt im ersten Script vor dem Zeichnen) - die drei klassischen Ansichten bleiben als Rueckweg, falls der
Himmel am iPhone Aerger macht (kein WebKit im Pruefstand). "himmel" = Klassen `dunkel` + `himmel` am <html>.
HIMMEL (`hi*`, Modul vor `LABELS`, nur var/Funktionen): `#hi` fest hinter der Seite; je Zustand eine Szene `.hiS` =
Verlauf als CSS (dazu Sonnenschein als radial-gradient), Sterne als eine Leinwand (nur bis 86 % der Hoehe), zwei
Wolkenlagen als KLEINE Leinwaende (640 x 200..600; Textur 2 x nebeneinander), die der Browser streckt und per
`@keyframes hiZug` um -50 % schiebt, `steps(Dauer x 10)` = 10 Schritte/s. Kein JS je Bild. Neue Szene blendet 1,3 s ueber
die alte. `hiLage()`: Sonnenhoehe (`_sunMu`, auf 0,5 Grad), Bedeckung `snap.cloud`, sonst aus `_zuIc`; vor den ersten Daten
der Himmel vom letzten Mal (`himmelFarbe` = oben|unten|N|nass|Glas - das erste Script setzt daraus `--hi-o/-u/-k`, damit
beim Start nichts aufblitzt). `hiPruefen()` haengt an `zustandZeigen`, `ansichtAnwenden`, resize, 60 s. Farben wie Testseite
(`hiFarben` = `himmel(...,apple)`), `hiPassen`: Himmel hoechstens 40 % hell, Wolken 56 %.
GEMESSEN (Chromium ohne GPU, 6 s, Bedeckung 68 %): Wolken ziehen in 10 Schritten/s 0,0 % Hauptfaden / 11 % eines Kerns,
stehend 0,2 % (= klassisch dunkel); stufenlos waeren es 51 % (ohne Weichzeichner 26,5 %) - darum `steps()`. Testseite
Entwurf E: 18,5 % / 34 %.
GLAS: `--card` = `var(--hi-k)`, Deckung nach Himmelshelligkeit (nachts 42 % wie im Entwurf, am Tag bis 74 %): die Farben
der dunklen Ansicht (Links, Warnrot, Diagramme) gingen auf mittelblauem Tagglas unter. Kacheln oben `--hi-t` (nachts
weisses, am Tag dunkles Glas). Weichzeichner nur auf `.strip-card/.chart-card/.nowcard` und den Kacheln. `--muted/--faint`
und `CO.muted/faint` im Himmel heller. Wo `--card` als SCHRIFTfarbe dient (`.pvtage/.pvsicht button.on`, `.mj-tip`), steht
im Himmel fest #1a212c. KOPF: Temperatur 96 px / 200 weiss mittig, darunter Symbol (30 statt 54 px, `sbGroesse()`,
Antippen wie v6.10) NEBEN dem Wort - der Entwurf hatte das Symbol weggelassen, es bleibt, weil es erst in v6.10 gewuenscht
wurde. Einstellung "Himmel im Hintergrund: Wolken stehen | ziehen" (`himmelZug`; ohne Wahl entscheidet "Bewegung
reduzieren", `html.hizug` hebt die Sperre auf, `html.histeh` haelt an). `?himmel=klar|heiter|wolkig|bedeckt|regen|abend|
nacht|nachtw|nachtb` zeigt feste Lagen. `theme-color` = obere Himmelsfarbe. Die Testseiten designtest/himmeltest/
symbolbewegt/symboltest laden jetzt `wetter-giessen-v6_10.html` (sie greifen in die App ein und passen nicht mehr zur neuen).
Geprueft (Playwright): Tag/Nacht/jetzt, ganze Seite, Umschalten im Kreis, Bestandsnutzer "hell" -> Himmel, Neuladen behaelt
die Wahl, Farben schon vor den Daten gesetzt, Einstellung, "Bewegung reduzieren". OFFEN: am iPhone ansehen (Weichzeichner,
Leiste von Safari, Statusleiste); Regen-Animation liegt weiter nur im frueheren Kasten.
v6.13 ENTWURF E, SCHRITT 3 "STEHENDER KOPF" (Nutzer 10.11.: "bei Apple bleibt beim Scrollen oben die Ortschaft stehen
und der Hintergrund"): nur in der Ansicht "himmel". `header` ist `position:sticky;top:0` (z-index 40, unter den Fenstern
`.loc-ovl` 400) und reicht per negativem Rand bis zur Bildschirmkante, auch unter die Statusleiste (Rand/Polster =
`max(16px, env(safe-area-inset-top))` wie `#app`). Dahinter `#hiK` (erstes Kind des Kopfs): eine ZWEITE Himmel-Szene,
gleich gebaut wie die in `#hi` und an derselben Stelle (`hiSzene(...,hmax,links)`: nur so hoch wie der Kopf + 40 px, um die
Lage des Kopfs nach links geschoben - auf breiten Fenstern sitzt die App mittig); gleiche Sternfolge, gleiche Texturen,
gleicher Startversatz der Bewegung (`--hv` aus `HI.t0`) -> keine Kante, unten 12 px weich. Nicht `background-attachment:
fixed` (iOS kann das nicht verlaesslich). KLEINE ZEILE: `.plz` umschliesst jetzt `#stationTxt` und `#hiMini`; liegt die
grosse Temperatur unter dem Kopf (`hiMini()` am Scroll-Ereignis, per rAF gedrosselt), blendet die Stationszeile aus und
"1,7 Grad | Bewoelkt" ein (`html.himini`); ohne Zahl oben (laedt, veraltet) bleibt die Stationszeile. `kzAbstand()` nimmt im
Himmel die Kopfhoehe + 6, damit der Sprung von einer Kachel UNTER dem Kopf landet. Geprueft (Playwright, 393 pt und 900 px
breit, Tag und Nacht): Kopf bei Scroll 0/180/420/1400 an derselben Stelle (91 px hoch), keine Kante, Sprung landet 6 px
unter dem Kopf, klassische Ansichten unveraendert. NICHT pruefbar ohne iPhone: Hoehe mit Statusleiste (59 pt), Verhalten
beim Gummiband-Ziehen (der Kopf wandert mit der Seite, der Himmel dahinter steht - kurz versetzt).
v6.14 (Nutzer, iPhone-Bild 10.11. 22:45 nach v6.13: "0,3 Grad | Bewoelkt etwas groesser, wenn es oben stehen bleibt -
oder wird das unruhig?"): (1) TEST Groesse der kleinen Zeile `#hiMini`: Einstellungen > "Zeile unter dem Ort beim
Scrollen (Test): 14 | 16 | 18 | 20" (`hiMiniGr`, CSS-Variable `--hmg`, Voreinstellung 18, vorher fest 14). Unruhig wird es
nicht, solange die Hoehe der Zeile IMMER freigehalten ist (`.plz{min-height}`): Kopfhoehe oben und gescrollt gemessen
gleich (134 / 134,3 / 136,7 / 139,1 px bei 14/16/18/20). Zu lange Texte kuerzt `text-overflow`. AUFRAEUMEN nach der Wahl:
`HI_MINI_GR`, `hiMiniGr/hiMiniSetzen`, `#hmSeg`, Wert fest in die CSS. (2) STATUSLEISTE: im Bild ist sie ein DECKENDER
Balken (59 pt) mit harter Kante - iOS legt ihn bei `apple-mobile-web-app-status-bar-style: default` in der Farbe
`theme-color` ueber die Seite, obwohl die Seite darunter weiterlaeuft (`env(safe-area-inset-top)` = 59: der Ortsname
sass im Bild bei 63 pt). Der Himmel kann dort also NICHT durchscheinen. Bis v6.13 war `theme-color` die obere Farbe des
Verlaufs; bei bedecktem Himmel liegen hellere Wolken davor -> Kante. Jetzt `hiRand(C,L,B)`: mittlere Farbe des obersten
Streifens (64 px) mit beiden Wolkenlagen (Mittel ueber die Texturbreite, alpha-gewichtet), in `HI.rand`, `themaFarbe()`
nimmt sie. Im Pruefstand mit vorgelegtem Balken: bedeckt und klare Nacht ohne sichtbare Kante, teils bewoelkt bleibt
ein schwacher Streifen (der Balken ist einfarbig, der Himmel nicht). ECHTE Loesung waere `black-translucent` (Himmel bis
zur Kante, weisse Uhr): dann braucht die klassische helle Ansicht einen eigenen dunklen Streifen, und iOS liest die
Angabe vermutlich nur beim Hinzufuegen zum Home-Bildschirm (App loeschen und neu anlegen) - nicht gemacht, dem Nutzer
angeboten.
v6.15 (Nutzer, iPhone-Bild 10.11. 22:46, Blase "Symbol bewegt sich - Stufe 3 von 3": "im Kopfbereich haben wir keine
Symbole mehr, und die unten bei der stuendlichen Prognose bewegen sich nicht"): Das Symbol oben gibt es noch (30 px neben
dem Wort), aber eine Wolke pendelt dort nur um ~1 px - die Stufe wirkte nirgends sichtbar. Jetzt bewegen sich auch die
Symbole der STUNDENLEISTE: `renderStrip` schreibt `data-ic` an die Zelle `.ic`, `sbLeiste()` (nach jedem renderStrip und in
`sbSetzen`) haengt einen IntersectionObserver an alle Zellen (121) und setzt nur in SICHTBARE `iconBewegt(name,28,M)`, in
alle anderen wieder das stehende `icon()` - im Test 7-8 Zellen mit 8-12 Ebenen, beim Schieben der Leiste wechseln sie, ist
die Leiste aus dem Bild, bewegt sich nichts. `html.sbaus` (Kopf nicht im Bild) haelt nur noch `#hero .ib` an. Einstellung
heisst "Wettersymbole bewegen", Blase "Symbole bewegen sich - Stufe n von 3". 16-Tage-Liste und Kacheln bleiben stehend.
WEICHZEICHNER ENTFERNT (backdrop-filter auf Karten und Kacheln, v6.12): gemessen ohne GPU, Kopf + Leiste Stufe 2, oben auf
der Seite: mit 38-41 % eines Kerns, nur Karten 32-35 %, ohne 17-24 %; Stufe 0: 0-11 %. Im Bildvergleich am Tag kein
Unterschied, nachts scheinen einzelne Sterne durch Kacheln und Karten. Merke: jede stufenlose Bewegung laesst den
Kompositor JEDES Bild neu zusammensetzen - alles, was dabei im Bild liegt (Weichzeichner, grosse Ebenen), zahlt mit;
die Wolken (steps, 10/s) allein kosten kaum etwas.
v6.16 (Nutzer 11.11.: "sieht gut aus, aber unten bei der 16-Tage-Vorhersage bewegen sich die Icons nicht; die
Stundenprognose bitte auch nochmal pruefen"): `sbLeiste()` gilt jetzt fuer Stundenleiste UND 16-Tage-Liste - Zellen
`#strip .ic[data-ic]` und `#fcList .fi[data-ic]` (dort `data-gr="26"`), `renderForecast` ruft sie am Ende. Weiter nur
SICHTBARE Zellen bewegt, alle anderen stehend. Geprueft (Playwright, Himmel und klassisch hell, 16 Tage mit eingespielten
Tageswerten, weil Open-Meteo im Pruefstand gesperrt ist): oben 7 Stundenzellen bewegt (11 Ebenen, in 1,3 s alle 11 an
anderer Stelle), bei der Liste 16 Zeilen bewegt (52 Ebenen, 50 veraendert) und die Stundenleiste steht, Stufe 0 haelt alles
an, zurueck nach oben wechselt es wieder. Aufwand ohne GPU mit der Liste im Bild, Stufe 2: Himmel 26 %, klassisch 13,5 %
eines Kerns (Stufe 0: 10 % / 2 %). FALLE im Pruefstand: scheitert der Abruf der Tagesvorhersage, traegt die Huelle
`.kbody` von `#fcSec` die Klasse `hidden` - ein direkt aufgerufenes `renderForecast` nimmt sie nicht weg, die Liste bleibt
0 px hoch und der IntersectionObserver meldet nichts (sah erst wie ein Fehler der neuen Funktion aus).
v6.17 BEDECKTER HIMMEL (Nutzer 11.11. 12:08, zwei iPhone-Bilder nebeneinander, unsere App v6.15 und Apple "Bewoelkt":
"bei uns etwas langweilig, sieht nach Nebel aus"). GEMESSEN in den Bildern: unser Himmel war eine voellig gleichfoermige
Flaeche (137,143,152; Streuung 0), Apple Schieferblau (105..141, 115..149, 129..161) mit Helligkeit 95-141 nebeneinander,
unten ruhig (85,98,111). URSACHE: bei geschlossener Decke (N >= 0,985) deckt die nahe Wolkenlage alles, und ihre helle und
dunkle Farbe (206,212,222 / 150,160,176) drueckte `hiPassen` beide auf dieselbe Helligkeit (56 %) - kein Abstand mehr.
Jetzt in `hiFarben`: Wolke hell (152,162,180), Luecke dunkel (64,76,96), Grund oben (70,82,102) / unten (84,97,112); Regen
dunkler (124,134,152 / 58,68,86 / 50,60,78 / 70,82,98). `hiTextur`: bei geschlossener Decke laeuft Hell -> Dunkel zwischen
dem 10. und 90. Perzentil des Rauschens (vorher fast der ganze Wertebereich = ueberwiegend Mittelton). SCHLEIER `.hiV`
(Staerke = Grauanteil g, `C.schleier`): ueber den Wolken oben etwas dunkler, untere Haelfte laeuft in die Grundfarbe aus
(ruhig hinter den Karten). Die ferne Lage entfaellt bei geschlossener Decke (war unsichtbar). Ergebnis bedeckt am Tag:
Wolke (136,143,157), Luecke (82,94,113). Nicht so plastisch wie Apple (dort gerechnete Wolkenkoerper mit Lichtkanten bis
Helligkeit 190; bei uns Rauschen und Deckel 56 %, damit die weisse Schrift lesbar bleibt). STATUSLEISTE: im Bild (v6.15)
hatte sie die Farbe `--hi-o` (88,104,127 = oberer Verlauf), NICHT `theme-color` (waere 137,143,154 gewesen) - iOS nimmt
dort offenbar den Hintergrund des <html>. Der bekommt jetzt die Randfarbe `--hi-r` (= `HI.rand`, mit Wolken und Schleier),
sofort gesetzt und als 6. Feld in `himmelFarbe` fuer das erste Script. Glas-Deckung rechnet jetzt mit max(Verlauf,
0,8 x Randfarbe). Geprueft (Playwright): bedeckt, Regen, wolkig, heiter, Nacht bedeckt, jetzt (echt bedeckt).
v6.18 (Nutzer 11.11.: "haben wir bei bewoelkt immer das gleiche Bild - ein bisschen abwechselnd, auch bei den anderen
Wetterlagen" + "wie sehen die Regen-Bilder aus, koennen wir da den Regen leicht regnen lassen?"): (1) ABWECHSLUNG. Bis
v6.17 waren Rauschfelder (Saat 11 / 29), Startversatz der Wolken und Sterne fest - jedes Oeffnen zeigte dasselbe Bild.
`hiNeuesBild()` wuerfelt `HI.saat` (Felder `11+saat` / `29+saat`, Sterne `7+saat`) und `HI.ph0` (Versatz bis 2000 s):
beim Start und wenn die App laenger als 30 min im Hintergrund war (am iPhone bleibt die Seite oft tagelang geladen).
Innerhalb einer Sitzung bleibt das Muster (sonst spraengen die Wolken bei jedem Farbwechsel); alte Felder werden
verworfen. Kostet je neuem Bild einmal die Feldrechnung (2 x 64 000 Punkte, 5 Oktaven). (2) NIEDERSCHLAG UEBER DEM GANZEN
HIMMEL: in der Ansicht "himmel" liefert `waBereich()` die ganze Himmelsflaeche (`voll`), `waBauen` haengt `#waCv` dann in
`#hi` (ueber den Szenen, `z-index:3`, ohne Auslauf-Maske) statt in den Kasten - Regen, Niesel, Schnee, Schneeregen,
Hagel, Gewitter, Nebel, Windstriche fallen hinter Kacheln und Karten (durch das Glas schwach sichtbar). Der stehende Kopf
bekommt nach jedem Bild eine Kopie des obersten Streifens (`waKopf`, Leinwand `#waK` in `#hiK`) - sonst hoerte der
Regen an seiner Unterkante auf. Klassische Ansichten unveraendert (Kasten oben, 60 Bilder/s). SPARSAM: ueber dem ganzen
Himmel 1,5-fache statt doppelte Aufloesung und nur jedes zweite Bild (30/s, `_wa.tz`), dafuer ist der Regenstrich
mindestens so lang wie der Weg je Bild (sonst flimmert er). GEMESSEN ohne GPU: jedes Bild doppelt 68-76 % eines Kerns,
jedes zweite 42 %, mit 1,5-fach 43 % (Schwankung), Standbild 7 %. Einstellung heisst jetzt "Wetter-Animation" (Aus |
Standbild | Bewegt), Hilfetext nennt "im Himmel hinter den Karten". Ansehen im Browser: `?himmel=regen&wettertest=regen`
(auch niesel, schnee, gewitter, nebel, sturm); in der App ueber die Vorschau-Knoepfe in den Einstellungen. Geprueft
(Playwright): drei Starts = drei Wolkenbilder; Regen/Niesel/Schnee/Gewitter ueber dem Himmel, im Kopf und gescrollt;
Wechsel klassisch <-> Himmel haengt die Leinwand um; Standbild; Aus. Nicht am iPhone geprueft.
v6.19 (Nutzer 11.11. 12:33, UV-Bild mit Messung nur bis 09:50, "3 h alt": "warum gibt es keine UV-Daten?"): KEIN Fehler
bei uns - der DWD lieferte seit 08:50 UTC keine 10-Minuten-Werte mehr. Nachgesehen: Zweig `daten` um 11:34 UTC frisch
geschrieben (`solar10.yml` lief), aber `letzter` = 08:50Z in ALLEN 62 Stationsdateien; auf opendata.dwd.de standen die
"now"-Dateien aller 10-Minuten-Produkte (solar, air_temperature, precipitation, wind) fuer 01639 seit 08:50-09:15 UTC
still. SO PRUEFEN beim naechsten Mal: `git fetch origin daten`, `letzter` der Stationsdateien gegen die Commit-Zeit;
dann Last-Modified unter `.../10_minutes/solar/now/`. In der App geaendert: (1) LUECKE FUELLEN - die blassen Saeulen
beginnen jetzt IMMER am Ende der Messung (`tA=_tE` in `drawUV`, ebenso `uvTagRechnen`), bis v6.18 nur bei Messung juenger
als 1 h, sonst ab jetzt (Loch 09:50-12:33). Fuer vergangene Stunden traegt Bright Sky die GEMESSENE Stundensumme `solar`
(am 11.11. fuer 10 und 11 Uhr vorhanden) - die Luecke zeigt also Stundenmessung, danach MOSMIX. (2) GRUND nennen: bei
alter Messung zweite Zeile unter dem Bild - "Der DWD liefert seit 09:50 Uhr keine 10-Minuten-Werte - ab da Stundenwerte
(blass)", wenn unser Abruf (`_solar10Json.aktualisiert` aus stationen.json) mehr als 75 min NACH dem letzten Wert lief;
sonst "Der Abruf der 10-Minuten-Werte haengt seit ...". (3) Dunkle Ansichten: Kurve "max. moeglich" hell (#c9d3e0 statt
fest #3a4453, auch in der Legende), Ortsname im Bild `CO.uvTitel` (war fest #12324f), "UV INDEX" im Logo weiss (war
`CO.karte` = dunkel auf dunkelblau). Geprueft mit den echten Daten des Ausfalls (Playwright, Himmel / dunkel / hell):
`_uvProg.ab` 09:50, Hinweis mit DWD-Grund.
v6.20 (Nutzer 11.11. 12:35, Bild: unsere UV-Grafik 0-4 / 6-21 Uhr ueber der amtlichen 0-3 / 7-18 Uhr: "sollte
eigentlich immer gleich sein"): ZWEI Fehler, beide seit dem 01.11. (1) HOEHE: das BfS stellt seine Achse zum Monatsersten
um (bfs-achse.json: September 6, Oktober 4, seit 01.11. 3 an 42 von 43 Stationen). Die App liess nur 4-12 zu
(`UV_AX_MIN`, `UV_AX_STUFEN`) - die gemessene 3 wurde beim Laden verworfen, die eigene Regel begann bei 4. Jetzt gemessen
ab 2, eigene Regel ab 3. Im BfS-Bild nachgemessen: Linien alle 0,5 UV, 109,7 px je Stufe, Rahmen oben = Achse + 0,5 (wie
bisher gerechnet). (2) ZEIT: das Winterbild zeigt 7-18 Uhr statt 6-21 (Beschriftung im Bild gelesen, 12 Gitterlinien). Die
App rechnete fest mit 6-21: die Kurven, die sie UEBER das amtliche Bild legt, waren waagrecht gestaucht (Glocke 8:30-14:30
statt 8-16:15 Uhr) und standen mit Teiler 4,5 statt 3,5 zu niedrig - der Nutzer hatte nur die Skala bemerkt. Jetzt
`uvStunden()` -> [von,bis]: gemessen (`_bfsStdMess` aus bfs-achse.json, neuer Schluessel `stunden` {slug:{datum:[von,bis]}})
fuer das eigene Bild bzw. die naechste Station bis 150 km, bis 3 Tage alt; sonst Winterzeit 7-18, Sommerzeit 6-21
(`uvSommerzeit()`); ohne Station in 150 km (Ausland) wie bisher 6-21. `drawUV` und `drawBfsOverlay` nehmen das fuer
`t6`/`t21` (die Namen blieben, sie heissen jetzt Achsenanfang/-ende) und die Stundenbeschriftung. WANN das BfS die
Stunden umstellt, weiss ich nicht (vermutet: mit der Y-Achse am Monatsersten oder mit der Zeitumstellung) - darum misst
die Pipeline: `bfs_achse.py stunden_aus_pixeln()` zaehlt die senkrechten Gitterlinien in der Box (x 0,125-0,900, Zeilen
0,19-0,42 der Hoehe, nur graue Pixel), 15 Abstaende = 6-21, 11 = 7-18, andere ungerade Zahlen symmetrisch um 12:30
(Winterzeit) / 13:30 (Sommerzeit), sonst nichts. Lokal an den Bildern vom 10. und 11.11. geprueft (ueber PPM - Pillow
ist im Pruefstand defekt): beide (7, 18). Grafik OHNE BfS-Bild: Hoehe jetzt aus dem Seitenverhaeltnis der BfS-Box
(496 x 384) statt Faktor 1,80 x Achse / 15 - der galt nur fuer 0-6 und 15 Stunden, mit 0-3 waere sie halb so hoch
gewesen. Nebenbei: das Wort "schwarz" unter dem amtlichen Bild war in den dunklen Ansichten unsichtbar (`.uvsw`).
Geprueft (Playwright, echte Daten + das amtliche Bild vom 11.11. eingespielt, Himmel/hell/dunkel): eigene Grafik 0-3 und
7-18, beide Boxen gleich gross, Glocke auf dem amtlichen Bild 8:00-16:15 mit Scheitel 12:10, Messbalken darunter.
PRUEFSTAND: uvi.bfs.de laedt im Browser dort nicht - Bild per curl (UA/Referer der Pipeline) holen und mit
`pg.route("**/uvi.bfs.de/**", ...fulfill(body=png))` einspielen.
v6.21 NEBELHIMMEL (Nutzer 11.11. 17:58, sechs Bilder OHNE Text: unsere App fuer Giessen / Staufenberg / Erlental - ueberall
"Nebel 5,9 Grad" - und Apple fuer dieselben Orte: "Dunst 7 Grad" (zweimal) und "Nieselregen 8 Grad"; von mir als Vergleich
der Bilder gelesen). NACHGEPRUEFT (Bright Sky, Station 01639): 17:30 Uhr Sicht 268 m, 17:00 Uhr 400 m, Zustand fog, kein
Niederschlag in den letzten 10/30/60 min, 5,9 Grad -> "Nebel" (Sicht unter 1 km) und "trocken" stimmen AN DER STATION;
Apples "Dunst" und "Nieselregen" sind Modellwerte je Ort. Davor (12-16 Uhr) mass die Station 0,1-0,4 mm/h Niesel; ob das
Radar den sah, liess sich nicht mehr pruefen (Bright Sky /radar reicht nur wenige Stunden zurueck). Alle drei Orte zeigen
bei uns denselben Zustand, weil sie dieselbe Station nehmen (2,8 / 5,5 / 9,1 km). GEAENDERT: bei Nebel zeigte der Himmel
das Bild "bedeckt" (dunkelblau mit kraeftiger Wolkenstruktur, im Nutzerbild 36..96), Apple ein fast gleichfoermiges
neutrales Grau (108,108,102 oben -> 127,128,124 unten, Streuung 1). Jetzt `hiNebelFarben(L)`: neutrales Grau (nachts
84,85,82 -> 102,102,99; am Tag an der 40-%-Grenze), EINE Schwadenlage mit wenig Abstand hell/dunkel, halb durchscheinend,
gross und langsam (`hiNah(L)`: Massstab 3,2 / 3 px/s / Deckkraft .55 statt 2,5 / 7 / 1), keine Sterne. `hiLage()` liefert
`nebel:1`, wenn oben das Nebel-Symbol steht (`_zuIc==="fog"`); im Speicher `himmelFarbe` Feld 4 = 2 (0 trocken, 1 nass).
Glas im Nebel ohne Blau (`--hi-k` rgba(28,31,36,..), `--hi-t` rgba(22,25,30,.36)) - marineblaue Karten stachen auf dem
Grau heraus. Die ziehenden Flecken der Wetter-Animation (v6.07/v6.18) liegen weiter darueber. Ansehen:
`?himmel=nebel|nachtnebel` (+ `&wettertest=nebel`). Geprueft (Playwright): beide festen Lagen, echter Weg (`_zuIc`
auf fog und zurueck: Himmel, Glas, Speicher, Schwaden folgen), gescrollt mit stehendem Kopf. Nicht am iPhone geprueft.
BEFUND AUS DEN BILDERN, NICHT GEAENDERT: in zwei der drei Bilder waren die wechselnden Kacheln leer bzw. blass - mitten
in der Blende. Takt 4 s mit Blende 1,5 s (vom Nutzer in v4.82 gewaehlt) heisst: 37,5 % der Zeit ist ein Text nicht voll
lesbar. Dem Nutzer als Frage vorgelegt (kuerzere Blende, z. B. 0,6 s = 15 %).
v6.22 (Nutzer 11.11. zu den sechs Bildern von 17:58: "bei uns steht Nebel, im iPhone Dunst; bei uns ueberall Nebel, im
iPhone Giessen Nieselregen - koennen oder muessen wir etwas anpassen?"). Antwort aus den Daten: fuer DIESEN Moment nichts
(Station 17:30: Sicht 268 m, 0,0 mm in 60 min, 5,9 Grad; 18:00: 535 m, 0,0 mm) - aber beim Nachpruefen DREI Fehler gefunden:
(1) NEBEL KAM FAST NIE. "Nebel" stand nur, wenn Bright Sky das Symbol "fog" lieferte. Station 01639, 01.09.-11.11.: 56
Stunden mit Sicht unter 1 km, davon EINE mit "fog" (49 "dry", 6 "rain"). Jetzt `sichtZustand(ic,vis)`: gemessene Sicht
unter `SICHT_NEBEL` 1000 m -> Nebel (so meldet es auch der DWD), bis unter `SICHT_DUNST` 4000 m und bedeckt -> "Dunst"
(Symbol und Himmel wie Nebel); fachlich reicht Dunst bis 8 km (wetterdienst.de/DWD), 4 km ist MEINE Wahl (darueber merkt
man wenig; die Kachel sagt 4-10 km "diesig"). Nur wenn trocken (Regen/Schnee gehen vor), Messung hoechstens 2 h alt
(`_condSicht`, `_condSichtT`), nie aus Vorhersagezeilen; Dunst nicht bei "klar"/"teils bewoelkt" (die Sonne fiele aus dem
Symbol). Gilt im Kopf (Schritt 3 in `zustandZeigen`) und fuer gemessene Zellen der Stundenleiste (nasse Stunden
ausgenommen). Kachel "Sichtweite": 1-4 km hiess "Nebel" -> "Dunst"; unter 1 km in Metern ("270 m" statt "0 km"), bis
10 km eine Nachkommastelle.
(2) VORHERSAGE ALS "LIVE". Bright Sky mischt in /weather Messung und MOSMIX; nach der vollen Stunde ist die Zeile der
laufenden Stunde zuerst eine VORHERSAGE (11.11. 18:15: 18:00 = 6,1 Grad, "cloudy"). `render` nahm die letzte Zeile als
"jetzt", das Abzeichen sagte trotzdem "Live - DWD" (`snap` trug `_fc` nicht), und `tryCurrent` verwarf die echte Messung
(current_weather 18:00: 5,9 Grad, Nebel, 535 m), weil ihr Stempel nicht NEUER war als der der Vorhersagezeile - bis zur
naechsten Messung, oft eine halbe Stunde und laenger. Fuenf Minuten nach den Nutzerbildern stand im Test "Bewoelkt 6,1"
statt "Nebel 5,9". Jetzt: ist die letzte Zeile `_fc`, gilt die juengste MESSUNG - letzte gemessene Stundenzeile oder
`_liveVor` (Live-Abfrage derselben Station, die nicht neuer ist als die Vorhersagezeile) -, solange sie hoechstens
`MESS_VOR_MIN` 90 min alt ist; danach die Vorhersage mit Abzeichen "Prognose" (gelber Punkt). `_kopfMess` = diese Messung:
auch fuer die Zelle "jetzt" der Stundenleiste und `kzLetzte()` (Kacheln Wind/Luftdruck/Taupunkt, Datenfrische); die
Detailkacheln lesen nur Messzeilen (`messAll`). "heute" gilt auch, wenn die letzte Zeile heute ist (sonst stuende kurz
nach Mitternacht "Veraltet"). OFFEN: der Temperaturverlauf zeigt am Strich "jetzt" weiter den Wert der Stundenzeile
(Vorhersage) - oben 5,9, im Verlauf 6,1.
(3) FALSCHER HINWEIS IM UV-BILD (mein Fehler aus v6.19): das Alter hing am letzten TAGESLICHT-Wert von `solar10Werte`
(Daemmerung faellt weg) - jeden Abend "2 h alt" und seit v6.19 "Der DWD liefert seit 16:10 Uhr keine 10-Minuten-Werte",
obwohl bis 17:50 geliefert war. Jetzt `solar10Letzter()` (Feld `letzter` der Stationsdatei).
Geprueft (Playwright, echte Daten 18:17-18:20): Kopf "17:30 Uhr, 5,9, Nebel" bei letzter Zeile 18:00 Vorhersage; Zelle
"jetzt" gleich; ohne Live-Abfrage die Stundenzeile 17:00; Messung aelter als 90 min -> "Prognose 6,1 Bewoelkt"; nur
Messzeilen -> wie bisher; 16 erzwungene Faelle fuer Nebel/Dunst (268/999 m Nebel, 1000/2500 m Dunst, 4000 m bedeckt,
klar + 2500 m bleibt klar, klar + 600 m Nebel, 3 h alt nichts, Radar/Niesel gehen vor). Mitternacht nur am Code
geprueft (`isToday` ist const). Apples "Nieselregen" fuer Giessen: an der Station nicht gemessen (0,0 mm 17-18 Uhr);
MOSMIX hatte fuer die Stunde ebenfalls 0,3 mm erwartet. Nicht am iPhone geprueft.
v6.23 (Nutzer 11.11., Bilder Apple-Wetter "Erlental" mit den drei Ansichten Wetterlage / Niederschlag / Wind: "die
Regenwahrscheinlichkeit ist in der Stundenprognose unter den Wolkensymbolen abgebildet, und in der Tagesliste gibt es
jetzt Wind ueber den ganzen Tag und Regen fuer jede einzelne Stunde - ich glaube, das ist neu"): REGENWAHRSCHEINLICHKEIT
IN DER STUNDENLEISTE. Bright Sky liefert sie in den MOSMIX-Zeilen mit (`precipitation_probability` = mehr als 0,1 mm in
der Stunde VOR dem Stempel, nur Vorhersage; laut openapi.json) - die Zelle T zeigt den Wert mit Stempel T+1 (`_nx`, wie
bei den Sonnenminuten). Neue feste Zeile `.pp` direkt unter dem Symbol (12 px, Zelle 164 statt 157 px hoch), blau
(`--rain`), nur KOMMENDE Stunden (nicht "jetzt": dort gelten Messung und Radar; nicht die abgelaufene Stunde - die hatte
im ersten Versuch "60 %", weil ihre Folgezeile noch Vorhersage war), ab `STRIP_PP_MIN` 20 %, auf 5 % gerundet. Bekannter
Widerspruch, dem Nutzer gesagt: die Kachel "Regen" (Radar) kann "Trocken naechste 2 h" sagen, waehrend die Leiste fuer
dieselben Stunden 55 % zeigt (MOSMIX; am 11.11. abends genau so, gemessen wurden 0,0 mm). Die Symbole der
Vorhersagezellen bleiben Bright Skys `icon` ("cloudy" auch bei condition "rain" mit 0,2-0,4 mm) - Apple zeigt dort
Regenwolken. OFFEN (Nutzer gefragt, nicht gebaut): Umschalter ueber der 16-Tage-Liste "Wetter | Regen | Wind" wie bei
Apple - Regen = je Tag 24 Stundenbalken + mm + %, Wind = Verlauf mit Boeen und Spanne; Daten waeren Open-Meteo stuendlich
(16 Tage, ~20 KB zusaetzlich), sinnvoll nur fuer die ersten 7 Tage (danach Langfristtrend). Geprueft (Playwright, echte
Daten, Himmel/hell, 393/320 pt): Zahlen 27 px breit in 50-px-Zellen, vergangene Zellen und "jetzt" leer.
v6.24 (Nutzer 11.11. 18:33, Bild der Stundenleiste v6.23: "nutzen die Tropfen den ganzen Spielraum nach unten aus? Der
Regenbereich koennte noch etwas laenger nach unten gehen - nicht viel"): nein - die Regenstriche (`strich` in `iconTeile`)
endeten bei 21,9 von 24 Einheiten, bei 28 px blieben unten 2,4 px frei. Jetzt 3,8 statt 2,9 Einheiten lang (gleiche
Neigung, dx +-0,72), zweite Reihe 2,4 statt 1,9 tiefer: Unterkante 23,3 Einheiten (gemessen bei 28 px: Strichende 26,5 px
+ runde Kappe). Gilt fuer Regen und die beiden Striche im Schneeregen; Schnee, Hagel, Gewitter unveraendert. BEWEGUNG:
Fallweg der Striche -2,4 .. +1,6 statt -2,2 .. +2,2 (kommt weiter hinter der Wolke hervor, laeuft unten weniger weit) -
sonst liefe der ausblendende Strich in die Zeile mit der Regenwahrscheinlichkeit (v6.23), die 2 px unter dem Symbolfeld
beginnt (gemessen: Symbol unten 409,9, Zahl oben 411,9). Geprueft (Playwright): alt/neu nebeneinander bei 28 und 112 px,
Zelle der Leiste mit bewegtem Regensymbol ueber "55 %". Nicht am iPhone geprueft.
v6.25 (Nutzer 11.11. 18:42 zu v6.24: "besseren Regeneffekt versuchen - die Tropfen etwas kleiner, also kuerzer, und die
Laenge nach unten gehen, dann sieht man mehr, was sich bewegt" + "das Sonnensymbol in der Kachel Sonne koennte sich auch
drehen wie die anderen Wettersymbole"): v6.24 war eine FEHLDEUTUNG - dort wurden die STRICHE laenger (3,8 Einheiten), gemeint
war der FALLWEG. (1) REGEN im Symbol (`regen()` in `iconTeile`, Konstanten `RK` Neigung .38, `RL` Laenge 1,6, `RP` Periode
4,2, `RW` Breite 1,1): vier Bahnen, je Bahn Tropfen im Abstand RP, Bahn 2 und 4 um eine halbe Periode versetzt. Stehend
acht kurze Tropfen von der Wolke bis zum unteren Rand (y 15,6-23,5). Bewegt: ALLE Tropfen in EINER Ebene (14 Linien),
die entlang der Neigung um genau eine Periode rueckt (`@keyframes sbRegen`, Dauer `td` x 0,5 = 0,78/0,67/0,58 s, also rund
6 Einheiten/s statt 3) und nahtlos von vorn beginnt - jeder Tropfen kommt hinter der Wolke hervor (sie liegt obenauf) und
faellt bis unten. Die Ebene liegt in einer Huelle `.ibk` (overflow:hidden + mask-image, unten 14 % weich) - die Ebene
selbst bewegt sich mit, darum kann sie sich nicht selbst beschneiden. `t.b(id,bew)`: nur bewegt liegen auch die Tropfen
ober- und unterhalb des Felds in der Ebene. Selektoren `.ib>svg` ueberall um `.ib>.ibk>svg` ergaenzt (Sparregel `html.sbw`,
Pause `html.sbaus`). GEMESSEN (Chromium ohne GPU, 7 Regenzellen der Leiste, Stufe 2): alt 35 Ebenen / 11,8 % eines Kerns,
neu 14 Ebenen / 10,0 %. Schneeregen: `strich()` 2,2 lang, faellt jetzt ebenfalls von hinter der Wolke bis zum Rand (9,7
Einheiten statt 4). Hagel, Schnee unveraendert. (2) KACHEL "SONNE": statt des Schriftzeichens U+2600 die gezeichnete Sonne
(`kzSonneSym()`, Huelle `.kzso` 1,08 em): ab Stufe 1 von "Wettersymbole bewegen" `iconBewegt("clear-day")`, bei 0 das
stehende `icon()`; `sbSetzen` ruft dafuer `kzRender()`. Damit die Drehung beim Neuzeichnen der Kacheln (jede
Datenlieferung) nicht zurueckspringt, beginnen Drehen und Atmen in `iconBewegt` nach der UHR (`animation-delay` =
-(Date.now() mod Dauer)) - gilt fuer alle Sonnen. Gemessen: Winkel 2,9 -> 7,9 -> 13,0 Grad ueber ein `kzRender` hinweg.
Breite: 1,5 px schmaler als das Zeichen (375 pt: "10:16 h" 73,4 statt 74,9 px von 79,3), Kachelhoehe unveraendert; bei
320 pt bricht "10:16 h" um wie vorher. Liegt der Kopf nicht im Bild, ruht die Sonne (`#kz` liegt in `#hero`). Geprueft
(Playwright): Bildfolgen alt/neu bei 28/54/112 px hell und dunkel, Stundenleiste mit Regenzellen ueber "55 %" (Huelle endet
2 px ueber der Zahl), Kopf 30 px (Himmel) und 54 px (hell), Stufen 0-3, "Bewegung reduzieren" ohne und mit eigener Wahl,
Pause beim Wegscrollen. Nicht am iPhone geprueft (mask-image auf der Huelle ist dort neu fuer die Symbole; `#waCv` nutzt es
seit v6.07). Zurueckholen der alten Striche aus `wetter-giessen-v6_24.html`.
v6.26 (Nutzer, zwei iPhone-Bilder Norden 12.11. 06:42 mit Warnkarte "Sturmboeen": "die Kopfzeile ist etwas gross, die
Warnungen verschwinden hinten dran etwas, beim Schieben geht oben relativ viel Platz verloren"): Der stehende Kopf (v6.13,
nur Ansicht "himmel") hatte unten 20 px Leerraum, sein Himmel `#hiK` reichte 10 px ueber den Kopf hinaus (letzte 12 px
weich), und der Rand -4 px zog den Inhalt noch hinein - die ERSTE KARTE lag in Ruhe 14 px unter dem Kopf, ihr oberer Rand
war ausgeblendet. Fiel im Pruefstand nie auf: ohne Warnung beginnt dort der Kasten ohne eigene Kante. Jetzt Polster oben
+2 statt +4, unten 6 statt 20, Rand unten 0, `#hiK` endet mit dem Kopf (letzte 8 px weich), Version 4 statt 7 px unter den
Knoepfen (`.kopf-r`, vorher Inline-Stil). Gemessen (393 pt, `?warntest`): verdeckt war bis Statusleiste + 87,7 px, jetzt
+ 61,7 (-30 %); erste Karte beginnt 12 px hoeher und genau an der Kopfkante. Schriften unveraendert (Ort 23 px, kleine Zeile
`--hmg`). BEWUSST NICHT gebaut: ein Kopf, der beim Scrollen schrumpft - Ort und "7,8 Grad | Bewoelkt" brauchen zwei Zeilen
("Giessen / Wettenberg" + Zeile passen bei 393 pt nicht neben die drei Knoepfe), der Gewinn waere 3-4 px gewesen. Mehr
ginge nur mit kleinerer Schrift oder ohne die Knoepfe im gescrollten Zustand. Klassische Ansichten unveraendert (Kopf
20-71 px wie vorher). Nicht am iPhone geprueft (Statusleiste 59 pt kennt Chromium nicht; der Abstand haengt nicht davon ab).
v6.27 TEMPERATURVERLAUF MIT ZOOM UND 30 TAGEN (Nutzer 12.11.: "so wie er jetzt ist, mit einem Finger zum Schieben und mit
zwei Fingern zusammenziehen, dass man auch mehr historische Daten bekommt"). (1) ZOOM: `chartViewH` = Stunden in der Breite
(12 h bis 30 Tage, `CHART_VIEW_MIN/MAX`, Voreinstellung wie bisher `CHART_VIEW_H` 48, nicht gespeichert). Zwei Finger
(Touch-Ereignisse auf der ganzen `.chart-card`, `chartZoom(vh,fokT,fokPx)`): die Zeit unter den Fingern bleibt dort; beim
HERAUSzoomen bleibt das Datenende bei hoechstens 88 % der Breite (der Cursor steht fest in der Mitte - um "jetzt" herum
waere sonst die rechte Haelfte leer). Oben links die Spanne als Knopf `#chartZoom` ("14 Tage" + Pfeil) = zurueck zum
Standard, ebenso Doppeltipp (`chartStandard`). Am Rechner Strg + Mausrad. Unter der Kurve die Zeile `.chart-hint`.
(2) AELTERE WERTE: `chartHistLaden()` holt EINMAL je Seitenaufruf 30 Tage Stundenwerte (Bright Sky /weather, 656 Zeilen =
445 KB roh), sobald man herauszoomt (> 60 h) oder dem Datenanfang auf eine halbe Bildbreite nahe kommt - nie beim Start.
Liefert Bright Sky < 48 Zeilen (Ausland), Open-Meteo `past_days` mit `timeformat=unixtime`. Sie liegen in `_chartHist`,
NICHT in fullRows/chartRows (davon lebt der Rest der App); `chartAlle(rows)` haengt sie davor und nimmt Zeilen auf, die
beim Neuladen vorn aus dem 74-h-Fenster fallen (sonst Luecke). (3) ZEICHNEN: die Leinwand ist nur noch so breit wie das
Fenster, `chartMalen()` zeichnet je Bild den sichtbaren Ausschnitt (binaere Suche `chartIdx`, 0,6 ms ohne / 1,2 ms mit 30
Tagen im Bild); vorher eine Leinwand ueber ALLE Daten, per CSS verschoben - mit 30 Tagen bei 12 h Zoom 20 000 CSS-px.
Gerechnet wird weiter in denselben gedachten Pixeln (`chartScrollX`, `chartGeom` aus `chartGeoBauen()`), darum blieben
Cursor und Schwung fast unveraendert. Je Zeile EINMAL gemerkt: `_ct` Zeit, `_cn` Nacht, `_cd` Tag (new Date/Intl je Bild
waeren zu teuer), `_ch` Stunde erst bei Bedarf. SKALA: Grundfenster (wie bisher) plus sichtbare aeltere Werte.
BESCHRIFTUNG: >= 26 px je Tag Wochentag (haelt sich am Rand, solange der Tag zu sehen ist; reicht das Bild > 6,5 Tage von
jetzt weg, bei ALLEN das Datum), darunter nur Montage "Mo 9.11."; ab 9 px je Stunde Uhrzeiten (6/12/18, ab 18 px alle 3 h);
Tagesgrenze jetzt genau um Mitternacht (vorher 23:30). Cursor nennt das Datum, wenn er > 5,5 Tage von jetzt steht.
STELLE HALTEN: wer die Kurve in den letzten 5 min angefasst hat (`_chartTouchT`), behaelt Stelle (`_chartMitteT`) und Zoom
ueber `load()` hinweg; sonst wie bisher zurueck auf "jetzt" und 48 h. FEHLER BEIM BAU, den der Test fand: Ziehen und
Schwung rechneten in Pixeln - kamen die aelteren Werte waehrend des Schiebens an, sprang die Kurve 4 Wochen zurueck. Jetzt
in ZEIT (`sT`, `chartSetzeZeit`). Geprueft (Playwright mit echten Touch-Ereignissen per CDP, echte Bright-Sky-Daten):
Grundansicht alt/neu gleich, 6/14/30 Tage, 12 h, Schieben bis Anfang und Ende, ein Finger auf der Achse + einer in der
Kurve, senkrechtes Wischen scrollt die Seite, load() nach Beruehrung haelt / nach 6 min setzt zurueck, Himmel/hell/dunkel,
393/320 pt. NICHT am iPhone geprueft: ob Safari beim Zusammenziehen die Seite mitzoomt (`touch-action:pan-y` auf der Karte,
`gesturestart` unterbunden, preventDefault im touchmove). NEBENBEFUND (Nutzerbild Norden 06:54, Knick 7,8 -> 3 -> 8 Grad):
kein Fehler der App - gemessen 6,3-7,8 Grad, MOSMIX sagte fuer 07 Uhr noch 2,9 Grad (Warmluft kam frueher). Die
Stundenzeilen kamen dabei von NORDERNEY (03631, Insel, 14 km), "Live" von Norden-Leybuchtpolde (02763). Angeboten, nicht
gebaut: Vorhersage an die letzte Messung anhaengen (Abweichung klingt ueber einige Stunden ab).
v6.28 (Nutzer, iPhone-Bild Barcelona 12.11. 06:45, Ansicht "Himmel" bei Regen: "der Regen ist vor oder hinter den
Kacheln etwas stark"): Die Regen-Leinwand `#waCv` liegt seit v6.18 fest hinter der Seite (`#hi`); das Glas der Kacheln
(`--hi-t`, nachts 11 % Weiss) liess die Striche fast voll durch, sie liefen quer durch die kleinen Kacheltexte. Jetzt
`waKacheln(c)` in `waZeichne` (nach Regen/Schnee/Nebel/Windstrichen, VOR dem Blitz - der hellt alles gleich auf): je Bild
die Lage der Kacheln messen (`#kz .ki`, 6-12 Rechtecke, Liste in `_wa.kn`, von `waPruefen` verworfen) und dort per
`destination-out` abschwaechen (Ecken 13 px). Unter dem stehenden Kopf NICHT (clip ab Kopfunterkante - 6 px) - seine
Kopie des Regens (`waKopf`) bekaeme sonst Loecher. Im Standbild zieht ein Scroll-Ereignis (rAF) die Aussparung nach.
ZWEI REGLER unter Kacheln waehlen > Einstellungen > Wetter-Animation (`wetterAnimE` = {st,ka}, `waE()`, `waESetzen`):
"Staerke" 30-160 % (Faktor auf alle Deckkraefte in `waFarben` und den Nebel, Voreinstellung 100) und "Kacheln" 0-100 %
= Rest hinter den Kacheln (Voreinstellung 30, MEINE Wahl - noch nicht vom Nutzer bestaetigt; nur in der Ansicht "Himmel"
sichtbar, `.kzreg.wakl`). Wer an einem Regler zieht und es regnet gerade nicht, bekommt 25 s Regen-Vorschau OHNE Sprung
nach oben (`waProbeHalten`, `waProbe(n,bleib)`); eine laufende Vorschau wird verlaengert statt neu gebaut. Gemessen
(Playwright, gleiche Tropfen, stehendes Bild): mittlere Deckkraft in den Kacheln 0,503 -> 0,149 (Faktor 0,296), bei 0 %
genau 0; gescrollt bleiben Kacheln unter dem Kopf unveraendert (Faktor 1,0); Aufwand ohne GPU 57/49 % gegen 58/51 % eines
Kerns (kein Unterschied), `waZeichne` ~1,1 ms. Klassische Ansichten unveraendert (Leinwand endet ueber den Kacheln).
Die Karten darunter (`--hi-k`, 42-74 % deckend) und die Schrift direkt auf dem Himmel bleiben wie sie waren - dafuer
ist der Regler "Staerke". Nicht am iPhone geprueft.
v6.29 (Nutzer 12.11. 08:07, zwei iPhone-Bilder der Einstellungen: "das sind die Standardeinstellungen, die du bitte
uebernehmen sollst" + "ob wir die Staerke des Regens oder Niesel oder die Windstaerke fuer die Wolken mit beruecksichtigen
koennen"). (1) VOREINSTELLUNGEN, alle vom Nutzer am Geraet gewaehlt: Wechsel der Kacheln Blende 0,5 s (war 1,5) und
Faerbung 80 % (war aus) - `KZ_WE_STD`; Wetter-Animation Staerke 80 % / Kacheln 50 % - `WA_E_STD` (v6.28 hatte 100 / 30
als meine Wahl); Wettersymbole Stufe 3 (war 2) - `sbStufe()`; unveraendert bestaetigt: Wackeln 1,0 Grad / 0,6 s, Auto +
Wischen, Takt 4 s, Bewegt, Wolken ziehen. Wer selbst etwas gespeichert hat, behaelt es; "Bewegung reduzieren" entscheidet
ohne eigene Wahl weiter (Symbole 0, Standbild, Wolken stehen). ZEILE UNTER DEM ORT fest 18 px: Test aus v6.14 entfernt
(`HI_MINI_GR`, `hiMiniGr`, `hiMiniSetzen`, `#hmSeg`, `--hmg`), gespeichertes `hiMiniGr` wird geloescht. Damit ist auch die
offene Frage "Blende kuerzer?" (v6.21) erledigt.
(2) WETTERABHAENGIG. Schon da (v6.07): Regen in fuenf Stufen nach der Bodenrate des Radars (Niesel unter 0,5 mm/h,
dann 0,5-8 mm/h dichter/laenger/schneller), der Wind kippt den Regen, Windstriche ab Boeen 62 km/h. NEU: (a) OHNE Radar
(Ausland - Anlass Barcelona, Kachel "kein Radar") stand fest die mittlere Stufe (1,5 mm/h); jetzt `waStationsRate()`:
10-Minuten-Summe x 6, sonst 30 Minuten x 2, sonst Stundensumme der Zeile (`snap.p60`, bei "Prognose" die erwartete),
sonst wie bisher. Das Wort oben bleibt dort "Regen" (Niesel nennt nur das Radar). (b) WOLKENTEMPO nach Wind:
`hiTempo()` = 0,3 + Wind/17, begrenzt 0,3-3,6 (Windstille 2 px/s, 12 km/h 7 px/s wie bisher, 30 km/h 14, ab ~55 km/h
25 px/s; ferne Lage je 46 %), Wind aus `waWind()` (Mittelwind, 60 % der Boee, ab Sturm die Boee, auf 5 km/h gerundet,
Messung hoechstens 2 h alt; Station ohne Windmesser oder alte Messung -> Faktor 1). Das ist der Wind in 10 m Hoehe -
in Wolkenhoehe weht es meist staerker und aus anderer Richtung; fuer ein Hintergrundbild genuegt das. Die Lage der
Textur haengt am aufsummierten Weg `HI.s` (nicht an der Uhr): beim Tempowechsel springt nichts (gemessen <= 1,8 px).
Schritte je Sekunde = Tempo / 0,7 px, 4 bis 20 (vorher fest 10 fuer beide Lagen). BEWUSST NICHT: die Zugrichtung - ein
Handy hat kein Norden, links/rechts haette keine Bedeutung und wuerde nur Fragen wecken ("warum heute andersherum?").
Ansehen im Browser `?himmel=wolkig&hwind=40`. Gemessen (Chromium ohne GPU, Bedeckung 68 %, 6 s): Wind 0 / 12 / 30 /
60 km/h = 7 / 14 / 18 / 22 % eines Kerns; gegen v6.28 bei Faktor 1 kein Unterschied (11,5-11,8 gegen 8,8-15,5 %).
Geprueft (Playwright): Voreinstellungen ohne Speicher (alle Regler und Schalter wie im Nutzerbild), gespeicherte Werte
bleiben, Tempo je Wind, echter Weg ueber `snap` (auch ohne Wind und 3 h alt), sechs Regenfaelle ohne Radar, Radar
unveraendert. Nicht am iPhone geprueft.
v6.30 (Nutzer, iPhone-Bild Erlental 12.11. 08:25, Ansicht "Himmel": "warum sind die Kacheln weniger gefaerbt als die
anderen Container unten - sollten die nicht gleich sein, oder kann ich das einstellen?"): Absicht aus v6.12, nie vom
Nutzer gewaehlt und ohne Einstellung: Kacheln oben mit eigenem hellen Glas `--hi-t` (nachts 11 % Weiss, am Tag 32 %
Dunkelblau, Nebel 36 % Grau), Karten mit dem dichteren `--hi-k` (42-74 %, damit Links, Warnrot und Diagramme lesbar
bleiben). Jetzt REGLER unter Kacheln waehlen > Einstellungen > "Kacheln oben: Glas" > "Deckung" 0-100 % (`himmelKachel`,
`hiKaDeck()`, `hiKachelGlas()`, `HI_KA_STD` 0 = wie bisher; nur in der Ansicht "Himmel" sichtbar): 0 = helles Glas,
100 = exakt das Glas der Karten. `hiPruefen` merkt beide Farben (`HI.gT`, `HI.gK`), der Regler setzt nur `--hi-t` neu
(kein Neubau der Szene). Gemischt wird VORMULTIPLIZIERT - geradlinig waere die Mitte nachts heller als beide Enden.
Geprueft (Playwright, bedeckt / Nacht / Nebel): 0 % unveraendert, 100 % Kachel = Karte auf die Stelle genau
(z. B. rgba(22,30,48,.66)), Wert ueberlebt Neuladen, klassische Ansichten unberuehrt. Die blaue "Faerbung wechselnder
Kacheln" (seit v6.29 Voreinstellung 80 %) liegt weiter obendrauf - wechselnde Kacheln bleiben also blauer als die Karten.
Wechselwirkung: der Regen hinter den Kacheln (v6.28, Regler "Kacheln" 50 %) wird durch dichteres Glas zusaetzlich
gedaempft. Voreinstellung bleibt 0, bis der Nutzer einen Wert nennt. Nicht am iPhone geprueft.
v6.31 ZAHNRAD IM KOPF (Nutzer, iPhone-Bild 12.11. mit markierter Flaeche unter den Kacheln: "Kacheln waehlen / Pause"
und "Alle auf / Alle zu" "verdecken zu viel vom wichtigen Startbildschirm - einfach ganz oben zu den anderen Symbolen;
sonst wird auch nicht gefunden, dass unter den Kacheln die Einstellungen sind"). Vierter Knopf `#menuBtn` (Zahnrad,
zwischen Ansicht und Aktualisieren) oeffnet das Menue `#kopfMenu` (`kopfMenuAuf/Zu/Tun`, Hintergrund `#kopfMenuHg` faengt
den Tipp daneben; zu auch bei Scrollen und Esc): "Kacheln waehlen und sortieren" (Bearbeiten), "Einstellungen" (Bearbeiten
+ Regler offen, `#kzReg` wird unter den Kopf gescrollt), "Alle Abschnitte aufklappen / zuklappen" (`klappAlle`), und -
nur bei "Auto + Wischen" mit wechselnden Kacheln - "Kachelwechsel anhalten / fortsetzen" (`_kzPause`). ENTFERNT aus der
Seite: die Zeile `#kAlle` und der Normalzustand der Fusszeile `#kzFoot` ("Kacheln waehlen", "Pause", "Kacheln
einblenden"); `#kzFoot` traegt `.leer` (display:none) ausser im Bearbeiten und solange angehalten ist - dann steht dort
nur der Knopf "Weiter" (sonst saehe niemand, warum die Kacheln stehen). Gewinn bei 393 pt: "Stuendlich" beginnt 68 px
hoeher (570 -> 502). Tippt man das Zahnrad IM Bearbeiten, beendet der Tipp das Bearbeiten (Aussentipp, `_kzZuT`) und
oeffnet kein Menue. EINMALIGER HINWEIS am Zahnrad (`#kopfTip`, 9 s, "Neu: ... findest du jetzt hier") nur fuer
Bestandsnutzer: das erste Script setzt `menuHinweis` = "zeigen", wenn schon Eintraege da sind, sonst "1" (neue Nutzer
bekommen nichts, v5.08). KOPF MIT VIER KNOEPFEN: links bleiben bei 393 pt 209 statt 247 px. (a) `ortPassen()` (nach dem
Setzen des Namens und per ResizeObserver am Kopf): bricht der Ortsname um, schrumpft die Schrift des Blocks `.place` in
1-px-Schritten bis 17 px ("Giessen / Wettenberg" 21 px bei 393 pt, 20 px bei 375 pt); passt er auch dann nicht (320 pt,
"Frankfurt am Main / Sachsenhausen"), bleibt es wie bisher zweizeilig in voller Groesse. Die Schrift am iPhone ist breiter
als im Pruefstand - der Wert stellt sich dort selbst ein. (b) Die Stationszeile darf breiter sein als der Block und laeuft
unter den Knoepfen durch (`header .place{min-width:0}`, `small` nowrap, max-content, hoechstens 100vw - 100 px, sonst
"..."); `#hiMini` ebenso. Kopfhoehe 393 pt 75,6 statt 77,7 px. Geprueft (Playwright mit Touch, Himmel / hell / dunkel,
320-430 pt): alle fuenf Menuepunkte, Tipp daneben, Zahnrad im Bearbeiten, Einstellungen von Scroll 1500 aus, Alle zu 0/17
und auf 17/17, Pause -> "Weiter" -> weg, Hinweis einmal / nach Neuladen nicht / neuer Nutzer nie. OFFEN (dem Nutzer
vorgeschlagen): die Ansicht (Himmel / hell / dunkel) ebenfalls ins Menue, dann waeren es wieder drei Knoepfe. Die
CSS-Regeln `.kalle` und `.kzfoot .wahl` sind tot und stehen noch. Zurueckholen aus `wetter-giessen-v6_30.html`.
Nicht am iPhone geprueft.
v6.32 (Nutzer 12.11.: "der Wind beeinflusst, wie schnell die Wolken ziehen - kannst du das mit dem Regen auch machen,
wie stark er ist, ob es nieselt oder sehr stark regnet, oder haben wir das schon? Und beim Schnee genauso"). REGEN: gab
es schon (v6.07 `waRegen`: Niesel unter 0,5 mm/h, dann fuenf Stufen 0,5 / 1 / 2 / 4 / 8 mm/h dichter, laenger, schneller;
v6.29 ohne Radar aus der Station) - nichts geaendert. SCHNEE fiel immer gleich (2,4 Flocken je 10 000 px2, 42 px/s);
jetzt `waSchnee(mm/h)` in fuenf Stufen (`waStufe(b,.2,4)`, Grenzen 0,29 / 0,61 / 1,3 / 2,75 mm/h Wasser): Dichte
1,1 -> 7,5, Sinktempo 34 -> 62 px/s, Flockengroesse x0,85 -> x1,35 (`L.schnee.g`); bei 393 x 852 sind das 33 / 81 /
130 / 178 / 226 Flocken. Menge unbekannt -> wie bisher 2,4 / 42. SCHNEEREGEN: beide Anteile x0,6 bis x2,2. Hagel fest.
MENGE: `waRate()` = `_zuMb` (setzt `zustandZeigen` nur beim Regen), sonst die geeichte Radarrate `radarBoden(_nowMmh)`
ab 0,1 mm/h (bei Schnee/Schneeregen setzt zustandZeigen `_zuMb` nicht - das Radar misst die Rate, nicht die Art),
sonst `waStationsRate()`. Das Wort oben bleibt "Schnee" (keine Staerkestufen im Text). Die Stufen sind MEINE Wahl,
nicht an echtem Schneefall geprueft (12.11. kein Schnee) - bei Bedarf nachstellen. Geprueft (Playwright, erzwungener
Zustand): Schnee mit Radar 0,12-6 mm/h und ohne Radar (10-min-, Stundensumme, nichts), Schneeregen, Regen unveraendert;
Zeichnen bei starkem Schnee 2,1 ms je Bild. Vorschau-Knopf "Schnee" zeigt weiter die mittlere Dichte.
v6.33 WOLKENTEMPO ALS S-KURVE (Nutzer 12.11.: "bei 4 km/h bei uns schon recht zuegig, in Norden mit 35 km/h nicht so
viel Unterschied - verstaerken, oder wird das bei noch mehr Wind zu viel? Eine nicht lineare Skala, die bei 60 km/h nicht
nochmal verdoppelt - ueberleg mal"). NACHGEMESSEN in der App: Erlental Wind 4,3 km/h -> 4,1 px/s, Norden 35,3 km/h ->
16,5 px/s - nur Faktor 4, kein Datenfehler; Ursache die Gerade mit hohem Sockel aus v6.29 (0,3 + Wind/17). Jetzt
`hiWindTempo(w)` = v0 + (vm - v0) x tanh((w/w0)^p) fuer die nahe Lage in px/s, `HI_WIND` = {v0 0,8, vm 30, w0 45,
p 1,4}; `hiTempo()` = das / 7 x Tempo-Regler. Tabelle (neu / alt, px/s): 0 km/h 0,8 / 2,1 - 5: 2,1 / 4,2 - 10: 4,3 / 6,2 -
20: 9,9 / 10,3 - 35: 18,5 / 16,5 - 50: 24,8 / 22,7 - 60: 27,2 / 25,2 - 90: 29,7 / 25,2. 35 gegen 5 km/h jetzt Faktor
8,8 (vorher 3,9), 60 gegen 35 nur 1,5, darueber fast nichts mehr. Ferne Lage wie bisher 46 %. Ohne frische Windmessung
Faktor 1 (7 px/s). REGLER "Tempo" 50-160 % (`himmelTempo`, `hiTempoEigen`, Faktor auf die ganze Kurve, baut mit 160 ms
Verzug neu) und WIND-VORSCHAU "Vorschau km/h: 0 | 10 | 35 | 70" (`#hiProbe`, `hiWindProbe`, 20 s, setzt `HI.testWind`,
danach zurueck auf die Messung bzw. `HI.urlWind` aus `?hwind=`) unter "Himmel im Hintergrund" - zwei Orte sieht man nie
nebeneinander, darum die Vorschau. Der Hilfetext nennt den Wind, mit dem gerade gerechnet wird ("Jetzt: 5 km/h").
`hiWindJetzt()`: Vorschau/URL, bei festen Lagen (`?himmel=`) null, sonst `waWind()`. Gemessen (Chromium ohne GPU,
Bedeckung 68 %): Vorschau 0 / 10 / 35 / 60 / 90 km/h = 9 / 10 / 23 / 23 / 23 % eines Kerns (nahe Lage ab 14 px/s bei
20 Schritten/s gedeckelt). Echte Orte 12.11.: Norden 18,5 px/s (fern 8,4), Erlental 2,2 px/s. Kurve und Deckel sind MEINE
Wahl - der Nutzer stellt mit Vorschau und "Tempo" ein und nennt den Wert. Nicht am iPhone geprueft.
v6.34 (Nutzer 12.11. nach v6.33: "ein bisschen schneller - bei 30-35 km/h, was ja schon ziemlich windig ist, fast nur ein
bisschen zu langsam; ein Regler mit Faktor, dabei stehen, wie schnell, dann sage ich dir den Wert"): Den Regler "Tempo" gab
es seit v6.33 (50-160 %, Anzeige in Prozent). Jetzt Bereich x0,5 bis x3,0 (`HI_TEMPO_MIN/MAX`, Speicher weiter
`himmelTempo` in Prozent, Schritt 0,1), Anzeige als FAKTOR ("x1,4"), und der Hilfetext nennt, was gerade gezeichnet wird:
"Vorschau 35 km/h (1 min, nochmal tippen = aus): 26 px/s, Bildschirmbreite in 15 s." bzw. "Jetzt 10 km/h: 4,3 px/s, ..."
(`hiTempoPx()` = Tempo der nahen Lage, 7 bzw. im Nebel 3 px/s x `hiTempo()`; `hiDauerTxt`). WIND-VORSCHAU 60 statt 20 s
(`HI_PROBE_MS`), jeder Zug am Regler verlaengert sie, Tipp auf den aktiven Knopf beendet sie (`hiWindProbeEnde`). Der
Faktor gilt fuer die GANZE Kurve (auch Windstille und Sturm): bei 35 km/h x1,0 = 18,5 px/s, x1,5 = 28, x2 = 37, x3 = 56;
70 km/h x3 = 86 px/s. Gemessen (Chromium ohne GPU, Bedeckung 68 %, 6 s): 35 km/h x1 / x1,5 / x2 / x3 = 23 / 27 / 33 / 30 %
eines Kerns, 70 km/h x3 = 29 % - der Aufwand ist bei 20 Schritten/s gedeckelt (ab x2 laeuft auch die ferne Lage mit 20),
schneller heisst nur groessere Schritte (x3 bei 35 km/h: 2,8 px je Schritt). Voreinstellung bleibt x1,0, bis der Nutzer
einen Wert nennt - dann entscheiden: `HI_WIND.vm` (ganze Kurve) anheben oder nur die Mitte (`w0` kleiner). Nicht am
iPhone geprueft.
v6.35 (Nutzer 12.11.: "nimm als Standard 2,0"; Wolken nach Windrichtung nach meiner Einschaetzung VERWORFEN - "du hast
recht, das ist schlecht, lassen wie sie sind"; "aber die Striche entgegengesetzt von den Wolken ist bloed - wenn wir Wolken
haben, die Striche ganz weg, generell die Striche in Wolkenrichtung, auch bei hell und dunkel; wenn es klar ist, lassen,
dass man den Wind sieht"). (1) TEMPO-STANDARD x2,0 (`HI_TEMPO_STD` 200; wer selbst etwas gespeichert hat, behaelt es):
35 km/h = 37 px/s, 70 km/h = 57, Windstille 1,6, ohne Windmessung 14 px/s. (2) RICHTUNG: die Wolken ziehen nach LINKS
(`hiZug`), die Wetter-Animation lief nach rechts (Windstriche, schraeger Regen, treibender Schnee, Nebelflecken). Jetzt
zeichnet `waZeichne` gespiegelt (`WA_LINKS`, c.translate/scale(-1,1) um die vier Teile; Kacheln-Aussparung, Blitz und
Kopf-Kopie danach) - gerechnet wird unveraendert, gilt in ALLEN Ansichten. Der grosse Regen faellt damit nach links unten
wie in den kleinen Regensymbolen. (3) WINDSTRICHE NUR OHNE WOLKEN: `hiWolkenZiehen()` = Ansicht "Himmel" UND "Wolken
ziehen" UND Bedeckung >= `HI_WOLKEN_MIN` 15 % (nicht im Nebel); dann liefert `waLage()` bei Sturm (Boeen ab 62 km/h,
trocken) bzw. Symbol "wind" NICHTS - die Wolken zeigen den Wind. Striche bleiben: bei klarem Himmel, wenn die Wolken
stehen (Einstellung oder "Bewegung reduzieren"), und in den klassischen Ansichten (dort gibt es keine Wolken).
`hiZugSetzen` ruft dafuer `waPruefen`. Vorschau-Knopf "Sturm": mit ziehenden Wolken startet er die Wind-Vorschau 70 km/h
(`hiWindProbe`) statt Strichen; `?wettertest=sturm` zeigt die Striche weiter immer (Pruefweg). Hilfetext nennt die Regel.
15 % ist MEINE Wahl. Geprueft (Playwright): Sturm trocken bei 68 / 20 % keine Striche, 14 / 4 % Striche, Wolken stehen ->
Striche, klassisch hell/dunkel Striche; Richtung an einem gesetzten Strich gemessen (innen +50 px = im Bild -50 px, alle
drei Ansichten), Wolken -37 px in 1 s bei 35 km/h; gespeicherte 130 % bleiben. FALLE beim Messen: die Verschiebung per
Kreuzkorrelation zweier Bilder taugt bei 7 Strichen nicht (lieferte einmal +38 statt -32 px). Nicht am iPhone geprueft.
v6.36 GLAS IN HIMMELSFARBE (Nutzer 12.11. 10:50, drei iPhone-Bilder: unsere App Norden bei blauem Himmel mit Warnkarte
"Sturmboeen", daneben Apple-Wetter "Nissi Beach": "die Containerfarbe an den Hintergrund anpassen wie beim iPhone, auch die
Warnmeldung - auffaellig, aber passend zum Hintergrund, je nach Helligkeit, Tag oder Nacht oder Wetter"). GEMESSEN: Apple
Himmel (74,118,176), Karte (79,129,196) - fast dieselbe Farbe; bei uns Himmel (53,108,185), Kacheln (50,60,78), Warnkarte
(74,36,16) mit Rand (234,122,47). Das Glas der Karten war fest Marineblau (22,30,48), nur die Deckung folgte der Helligkeit.
(1) KARTEN: `hiKartenGlas()` (von `hiPruefen`, Daten in `HI.gl` = {S mittlerer Himmel mit Wolken, ka Deckung wie bisher
0,42-0,74, basis dunkles Glas}). `hiGlasZiel(S)`: Zielfarbe der Karte = Farbton von S, am Tag dunkler (Leuchtdichte nach WCAG
`hiY` x0,8, hoechstens 0,16), nachts etwas heller als der Himmel (+0,012 bis 0,048); daraus die Glasfarbe G = (Ziel -
(1-ka) S) / ka. REGLER "Karten: Farbe > Himmel" 0-100 % (`himmelGlas`, `hiGlasTon`, `hiGlasSetzen`, `HI_GLAS_STD` 70 = MEINE
Wahl): 0 = dunkles Glas wie bis v6.35, 100 = die Zielfarbe; dazwischen geradlinig gemischt. Beispiel klarer Tag: Glas
rgba(38,71,118,.7) statt rgba(22,30,48,.7), Karte im Bild (43,82,137) statt (34,57,94). Gemessen bei 70 % in acht Lagen
(klar, heiter, wolkig, bedeckt, Regen, Abend, Nacht, Nebel): weisse Schrift 7,5-14,6 : 1, kleine graue Schrift 4,0-7,7 : 1;
bei 100 % am Tag weiss ~5 : 1. `--muted` / `--faint` (und `CO.muted/faint`) im Himmel dafuer etwas heller (#cdd7e7 / #b1bdd1).
Die Kacheln oben folgen ueber "Deckung" (v6.30: 100 % = Glas der Karten); ihr helles Grundglas ist unveraendert. Der Regler
setzt nur die CSS-Variable (kein Neubau der Szene) und traegt das Glas in Feld 5 von `himmelFarbe` nach (erstes Script).
(2) WARNKARTE in der Ansicht "Himmel": dasselbe Glas wie die Karten, darueber ein Verlauf in der Warnfarbe (26 % links ->
5 % bei 60 %), Rand 2 px + Balken 7 px, Titel und Zeichen in heller Warnfarbe, Text weiss, Schein (box-shadow) in der
Warnfarbe - `--wf` / `--wr` / `--wt` je Stufe (gelb, orange, rot, violett). Blau und Orange sind Gegenfarben: durchscheinend
gemischt wird es grau-braun, darum traegt die Flaeche nur wenig Warnfarbe, Rand und Titel tragen sie. Klassische Ansichten
unveraendert (hell cremefarben, dunkel braun). Geprueft (Playwright): acht Lagen x Regler 0 / 70 / 100 mit `?warntest`,
Regler in den Einstellungen, Wert und Glas ueberleben Neuladen (erstes Script malt schon mit dem neuen Glas), hell/dunkel
unveraendert. Nicht am iPhone geprueft. OFFEN: Wert des Reglers vom Nutzer.
v6.37 SONNE IM HIMMEL, BLAUE STATT GRAUE TAGWOLKEN (Nutzer 12.11. 11:28, zwei iPhone-Bilder fuer denselben Strand, Apple
"Nissi Beach" und unsere v6.36: "die Farben sind beim iPhone Wetter wesentlich besser, die Sonne wird eingeblendet").
GEMESSEN: Apple Himmel oben (68,105,152) -> unten (126,167,219), Wolkenschleier (110,138,173), Karten (80,130,196), Sonne als
weisse Scheibe mit Schein; bei uns Himmel (73,117,181) - also NICHT blasser als Apple -, aber Wolken (129,139,155) = neutrales
Grau ueber dem halben Bild, unten (133,139,147), Kacheln (57,87,128). URSACHE im Code: `hiPassen` dunkelt GLEICHMAESSIG ab - aus
weissen Tagwolken (255,255,255) wurde (143,143,143), aus dem hellen Blau unten (152,202,246) ein Graublau (80,106,129).
Jetzt in `hiFarben` Farben, die bei gleicher Helligkeit blau bleiben: Wolkenrand (196,218,250) -> (130,144,166), Wolkenkern
(102,134,186), Himmel oben (40,104,202), unten (98,152,226) mit eigener Grenze 50 % (`hiPassen(c,wolke,lmax)`, .4 + .1 x tag;
50 % = Helligkeit von Apples Karten, auf denen dort weisse Schrift steht) -> (86,133,198). Nacht, bedeckt, Regen, Nebel
unveraendert. SONNE: `C.sonne` = hiSm(.5,7,h) x (1 - hiSm(.55,.92,N)), 0 bei Regen/Nebel/Einstellung aus - voll bis ~55 %
Bedeckung, ab ~90 % weg, unter 7 Grad Sonnenhoehe schwaecher und waermer (`C.sonneF`). `hiSonne(s,C,B,vorn)`: zwei Ebenen
`.hiSo` aus CSS-Verlaeufen (steht still): Scheibe (Radius `B.sr` = 5,6 % der Kopfbreite, 16-28 px) + Schein (5,2 r) UNTER den
Wolken - sie ziehen davor vorbei -, ein schwaecherer Schein (3,4 r) UEBER den Wolken, damit eine Wolke vor der Sonne aufleuchtet.
ORT (`B.sx/B.sy` in `hiPruefen`, im Szenenschluessel): 41 % der Kopfbreite, 1,25 r unter der Unterkante des stehenden Kopfs =
in der Luecke zwischen "Live" und dem Datum ueber der grossen Temperatur; zwischen `#badge` und `#hero .when` mit 8 px Abstand
gehalten (320 pt: genau in der Mitte der Luecke, 0 px Ueberdeckung). Die Kopf-Kopie `#hiK` bekommt dieselbe Sonne (keine Kante).
Der weite Schein (`C.glanz`, jetzt .2 statt .3) sitzt an der Sonne statt fest oben rechts und zaehlt in `hiRand` (Farbe der
Statusleiste) mit - im Nutzerbild war die Leiste (54,112,196) kraeftiger als der Himmel darunter. Einstellung "Mit Sonne | Ohne
Sonne" (`himmelSonne`, `#hiSoSeg`) unter "Himmel im Hintergrund". Ort, Groesse und Staerke der Sonne sind MEINE Wahl. Stehen
Warnkarten ueber dem Kasten, liegt die Sonne hinter der ersten Karte (scheint durchs Glas). KARTEN: Formel unveraendert
(`HI_GLAS_STD` 70), sie folgen dem blaueren Himmel: heiter (56,87,130) -> (53,91,148), weisse Schrift 7,4 -> 6,8 : 1.
BEWUSST NICHT heller: bei Regler 100 % (Karte (56,105,176), weiss 5,5 : 1) gehen die FARBIGEN Texte unter - blau ("heute 0 mm
gefallen", "Letzter Regen", "Gras ist noch nass"), gruen ("kein Vitamin D"), rot ("nicht sichtbar - ISS im Erdschatten"),
violett ("in 100 Tagen"); sie sind fest fuer fast schwarze Karten gewaehlt (einzelne Hex-Werte in CSS/JS, keine Variablen) und
sind schon bei 70 % am Tag schwach (Blau auf Karte ~2,3 : 1). Apples Karten tragen nur Weiss. NAECHSTER SCHRITT (dem Nutzer
vorgeschlagen): Farbtexte in der Ansicht "Himmel" aufhellen, dann koennen die Karten heller. Aufwand unveraendert (heiter,
Wolken ziehen: 17,3 gegen 17,0 % eines Kerns). Geprueft (Playwright): klar/heiter/wolkig/bedeckt/Abend/Nacht/Regen/Nebel,
320/375/393/430 pt, Warnkarten, gescrollt, Sonnenhoehe 2/5/10/30 Grad, Schalter, klassische Ansichten ohne Szene. Nicht am
iPhone geprueft. NEBENBEFUND, offen: unser "Nissi beach" nahm die Station Kythira (24,6 km, 19,4 Grad, Abzeichen "Live - DWD"),
Apple zeigt Nissi Beach/Ayia Napa (Zypern) mit 22 Grad - vermutlich ein anderer Ort gleichen Namens bzw. falsches Abzeichen
fuer eine Nicht-DWD-Station. Einmal im Pruefstand gesehen, nicht wiederholbar: UV-Grafik nur ~20 px hoch.
v6.38 SONNE ALS SCHEIN STATT SCHEIBE (Nutzer 12.11. nach v6.37: "gibt es in der iPhone-App, dass man die Sonne sieht, oder
ist die immer nur angedeutet? Als Kugel, als Scheibe wie den Mond ist schwierig - die Sonne ist so strahlend, dass man sie
nicht wirklich sieht; guck, ob es Bilder gibt"). GEMESSEN in seinem eigenen Apple-Bild (Nissi Beach 11:28, 1179 px breit):
Mitte des Scheins bei (714,122) = 61 % der Breite, 41 pt unter der Oberkante; fast weiss (Mittel > 240) auf 27 015 px = Radius
~31 pt; danach faellt die Helligkeit stetig von 245 auf ~140 ueber ~130 pt; groesster Sprung zwischen Nachbarpixeln im Profil
4 von 255 - es gibt KEINEN Rand. Dazu ein schwacher farbiger Ring (Halo) und zwei blasse Linsenflecken. Zweites Bild
(MacRumors-Leitfaden iOS 15, "Sunnyvale / Sunny", 5:41): Schein mit Strahlen oben rechts + Linsenfleck; das Nachtbild
daneben ("London / Clear") zeigt nur Sterne, keinen Mond. Forenbeitrag (nur aus der Zusammenfassung der Websuche, Seite
selbst 403): der Linsenfleck bewegt sich, der Ort der Sonne haengt von der Tageszeit ab - passt zu 61 % um 11:28 und
"oben rechts" um 17:41. Eine Scheibe zeigt Apple in keinem der Bilder. GEAENDERT `hiSonne`: ein Kern, der ohne Kante
auslaeuft (ein Verlauf, Radius 5,2 x `B.sr`: 100 % -> 82 % bei 12 % -> 56 % bei 18 % -> 32 % bei 26 % -> 0), und vier feine
Lichtstreifen = acht ungleich lange Strahlen (`HI_STRAHL`: Winkel 14/58/103/149 Grad, halbe Laenge 1,7-2,7 r, Dicke ~0,3 r,
gedrehte Ellipsen-Verlaeufe als <i> in `.hiSo`, also unter den Wolken). Alles steht still; gemessen (heiter, Wolken ziehen,
ohne GPU) 18,2 / 17,7 gegen 16,8 / 16,0 % eines Kerns bei v6.36 (v6.37 mit Scheibe: 17,3 gegen 17,0) - etwa ein Punkt mehr.
Geprueft wie v6.37 (320-430 pt, Warnkarten, gescrollt, Sonnenhoehe 2-30 Grad, Schalter, klassisch). BEWUSST NICHT:
Linsenflecken und Halo-Ring (saehen auf unserer Karte wie Schmutz aus), Ort nach Tageszeit (die Luecke zwischen "Live" und
Datum ist der einzige freie Platz), Mond als Scheibe im Nachthimmel (dem Nutzer angeboten - Phase und Auf-/Untergang haben
wir). FALLE BEIM BAU: ein Ersetzen "von Marke A bis Marke B" per Skript loeschte vier Funktionen dazwischen (hiLage, hiMass,
hiSterne, hiWolke); `node --check` merkt das nicht (fehlende Funktion = Laufzeitfehler), und weil `hiPruefen` den Schluessel
VOR dem Bauen setzt, blieb der Himmel nach dem ersten Fehler leer. Aufgefallen im Browsertest. Seitdem nach jedem
Block-Ersetzen: Liste der top-level-Funktionen gegen `git show HEAD:index.html` vergleichen (`fehlen: []`).
SONNENSTAND BEI APPLE, GEMESSEN (Nutzer 12.11., drittes Apple-Bild 11:44: "weiss nicht, ob der Sonnenstand von der Hoehe
der echten Sonne abhaengt, Sommer und Winter"). Drei Bilder desselben Orts (Nissi Beach/Ayia Napa, 34,99 N 33,97 O, 393 x 852
pt), Mitte des Scheins (Schwerpunkt der Pixel mit Mittel > 235, nur y < 100 pt) gegen den gerechneten Sonnenstand (NOAA-Formel):
10:30 -> x 200 pt (51 %), y 25 pt, Hoehe 35,5 Grad, Azimut 162,9; 11:28 -> 233 pt (59 %), 40 pt, 37,3 / 179,9 (= wahrer Mittag);
11:44 -> 246 pt (62,5 %), 46 pt, 37,1 / 184,7. BEFUND: waagrecht wandert die Sonne mit der Tageszeit nach rechts (45 pt in 74 min,
~2,1 pt je Grad Azimut - die ganze Breite waeren ~190 Grad, also eher "Tagesbogen ueber die Bildschirmbreite" als ein echter
Blick); senkrecht SANK sie um 21 pt, waehrend die echte Sonne um 1,8 Grad stieg bzw. gleich blieb. Eine Lochkamera, die die
echte Richtung abbildet (Blickrichtung, Neigung, Brennweite frei), passt nicht: bester Rest 54 pt bei ~3 pt Messgenauigkeit.
Also stilisiert, nicht massstaeblich. OFFEN: ob die Hoehe ueberhaupt eingeht (Sommer/Winter) - aus Bildern EINES Tages nicht zu
klaeren; moeglicher Stoerfaktor: Apples Hintergrund koennte auf die Lage des Geraets reagieren (ungeprueft). Test, den der
Nutzer machen kann: zur selben Minute Staedte mit sehr verschiedener Sonnenhoehe (Reykjavik, Giessen, Ayia Napa, Lagos/
Kapstadt) fotografieren, Handy gleich halten. Apples Versionshinweise zu iOS 15 (nur aus Berichten): Hintergruende, die
"Sonnenstand, Wolken und Niederschlag genauer darstellen". FUER UNS (meine Empfehlung): Sonne NICHT nach echtem Stand setzen -
frei ist nur die Luecke zwischen "Live" und Datum; ein wandernder weisser Kern laege morgens auf "Live", abends auf dem Datum,
im Winter tiefer auf der Temperatur.
NACHTRAG 12.11. 12:10 (Nutzer macht den Staedtetest: Dakar und Luxor zur selben Minute, Vorschau-Blatt "Stadt hinzufuegen",
Blatt beginnt 59 pt unter der Oberkante). Gemessen: Dakar Schein bei x 139 pt (35 %), 63 pt unter der Blattkante - echte Sonne
48,6 Grad hoch, Azimut 141, 104 min VOR dem wahren Mittag, Tagesanteil (Aufgang 0 .. Untergang 1) 0,347; Luxor x 251 pt (64 %),
55 pt - 40,5 Grad, Azimut 211, 97 min NACH Mittag, Tagesanteil 0,650. WAAGRECHT passt am besten der TAGESANTEIL: Steigung im
Blatt (251-139)/(0,650-0,347) = 370 pt je ganzem Tag, in der Ayia-Napa-Reihe (Vollbild) (246-200)/(0,526-0,406) = 378 pt -
beide ~ Bildschirmbreite (393 pt), auf 2 % gleich; mit Azimut oder Stundenwinkel allein streuen die fuenf Punkte 16-19 pt.
Also: Sonnenaufgang am linken Rand, Untergang am rechten; im Blatt steht der wahre Mittag bei 49,7 % (Mitte), im Vollbild bei
59-60 % (Versatz ~38 pt, Grund unbekannt). Gegenprobe Pressebild Sunnyvale 17:41 (Untergang 19:58): Tagesanteil ~0,83 ->
erwartet ~81 %, im Bild ~80 %. SENKRECHT weiter kein Zusammenhang "hoehere Sonne = hoeher im Bild": Dakar (48,6 Grad) steht
8 pt TIEFER als Luxor (40,5 Grad); in Ayia Napa sank der Schein 21 pt bei gleicher Sonnenhoehe (dort vom oberen Bildrand
angeschnitten - die Hoehenwerte sind unsicher). Fuer Sommer/Winter (Hoehe) taugt der Test nicht: 49 gegen 41 Grad ist zu wenig
Abstand; es braeuchte z. B. Reykjavik oder Oslo (um 10 Grad) gegen eine Stadt mit fast senkrechter Sonne. Die Jahreszeit geht
aber ueber die TAGESLAENGE ein (gleiche Uhrzeit = anderer Tagesanteil).
v6.39 GROSSE SONNE MIT WEITEM SCHEIN, HIMMEL GEDECKTER (Nutzer 12.11. 12:12, unsere v6.38 "Luxor" neben Apple "Luxor": "ich
haette gern die Sonne so gross und mit dem groesseren Schein aussen rum aehnlich wie auf der iPhone-App, den Hintergrund noch
ein bisschen in der Farbe angepasst"). GEMESSEN bei Apple (Ringmittel um die Sonne, Hintergrund ~128 von 255): fast weiss
(245) nur bis 15-20 pt, danach LANGSAMER Abfall - 222 bei 30 pt, 195 bei 45, 177 bei 60, 157 bei 80, 149 bei 110, weg erst bei
~190 pt; blasser Ring bei ~155 pt; Stern mit etwa acht weichen Zacken. Unsere v6.38: fast weiss bis 16 pt, bei 64 pt schon
nichts mehr - gross wirkt Apples Sonne durch den Schein, nicht durch den Kern. JETZT `HI_SONNE_P` = Apples Profil x 0,93 als
Liste [Abstand in `B.sr`, Deckkraft] (ein Verlauf, Radius 7,92 r; `B.sr` = 6,1 % der Kopfbreite, 17-27 px, 24 bei 393 pt),
`HI_STRAHL` = vier breite kurze Ellipsen (achtzackiger Stern) + drei feine lange Strahlen, `HI_RING` [6,3 r, halbe Breite
0,7 r, Deckkraft 0,075] innen warm / aussen kuehl. Ort: weiter 41 % der Kopfbreite, jetzt 0,7 r unter der Kopfunterkante
(`B.kb`). LESBARKEIT: der Schein liegt hinter Kopf, "Live" und Datum (bei 55 pt Abstand ~40 % Weiss) - mit Sonne (Klasse
`hison` am <html>, ab `C.sonne` > 0,3) bekommen Kopf und Kasten einen dunkelblauen Schriftsaum (text-shadow 0 0 7px
rgba(6,32,78,.7)), `.htop` volle Deckkraft. `hiSonneA(d,r)` liefert das Profil auch fuer `hiRand`: die Farbe der Statusleiste
rechnet den Schein dicht unter der Leiste (Kopfunterkante - 60 px) mit, als MITTEL ueber die Breite - die Leiste ist
einfarbig, der Schein nicht: direkt ueber der Sonne ist sie etwas dunkler, in den Ecken etwas heller als der Himmel darunter
(sauber ginge es nur mit `black-translucent`, v6.14). HIMMEL: Apple oben (63,100,150), Mitte (73,115,170), unten
(121,164,219); wir oben (61,118,203), unten (84,132,198). Jetzt etwa auf halbem Weg: `hiFarben` Tag oben (52,102,176), unten
(104,150,212) mit Grenze 53 % -> (97,140,198); weiter Schein `glanz` .12. KARTEN: `hiSatt(c,k)` - das Ziel in `hiKartenGlas`
kommt aus einem um 35 % gesaettigteren S, damit die Karten trotz gedeckterem Himmel blau bleiben (klar: 51,92,152; ohne
60,92,140; Apple 79,130,197). Aufwand unveraendert (17,3 / 18,0 gegen 17,3 % eines Kerns). Geprueft: klar/heiter/wolkig/
bedeckt/Abend/Nacht/Regen/Nebel, 320-430 pt (320: Kern beruehrt "Live" und Datum, lesbar), Schalter, klassisch. NICHT gebaut:
Linsenflecken; Ort nach Tageszeit (siehe oben). Kern bewusst kleiner als bei Apple (dort ueberstrahlt er Uhr und Akku).
v6.40 FARBDURCHSICHT (Nutzer 12.11. 12:28, Bild Luxor v6.39: "das Wort Prognose passt farblich gar nicht - generell noch mal
gucken, was farblich zusammenpasst und was nicht"). ERST GEMESSEN: Pruefskript (Scratchpad `t58.py`) liest fuer JEDE Schrift
der Seite die Farbe und - aus einem zweiten Bildschirmfoto mit durchsichtiger Schrift - die Flaeche, die wirklich dahinter
liegt, und rechnet den Kontrast (WCAG). Ansicht Himmel, klarer Tag, 406 Texte: 29 unter 2 : 1, 42 zwischen 2 und 3; nach dem
Umbau 5 und 20 (Rest: Schrift ueber dem Sonnenschein mit Saum, ein gesperrter Knopf, ein Messartefakt); Nacht 1 / 2, bedeckt
1 / 9. DREI URSACHEN: (1) Farben der HELLEN Ansicht ohne dunkles Gegenstueck (#c62828, #7a4dd8, #1c66c4, #1f7a4d, #5c6b80,
#26334a, #2c3e50, #7a8798) - auch klassisch dunkel kaum lesbar ("Heute noch trocken" 1,5 : 1, "~18:34" 1,3 : 1). Neuer Block
am ENDE des <style> ("v6.40 FARBDURCHSICHT"), `html:root.dunkel ...` = gilt klassisch dunkel UND Himmel: Ereignis-Warnung
#ff9d94, Countdown violett #c9bcff, Regenbilanz/Umkreis blau #93c5ff, Vitamin-D gruen #8fe0a8, Nebentexte `--muted`,
`.pl-note` wieder `--plMut` (das Planetenbild ist am Tag HELL), BfS-Platzhalter dunkle Schrift. (2) Farben aus dem
Programmcode: `txtF(hex)` hellt eine Kategorie-Farbe fuer SCHRIFT mit Weiss auf, bis die Leuchtdichte reicht (>= 0,5 im
Himmel, 0,42 klassisch dunkel; hell unveraendert) - Vergleich zu gestern, "Sonne"-Kachel, Luftqualitaet (Karte und Kachel),
ISS "Himmel ..." und "nicht sichtbar", Vitamin-D-Zeit, "gestrichelt"/"grau" in der BfS-Notiz. Punkte, Balken und Flaechen
behalten die Originalfarbe. (3) FAST SCHWARZE KAESTEN auf blauem Glas (zweite Messung `t59.py`: alle Flaechen mit eigener
deckender Farbe): das Abzeichen "Prognose"/"Veraltet" (seit v6.11 ohne Kasten gedacht; `html.dunkel .badge.demo` gewann aber
gegen `html:root .badge` - jetzt Punkt + Wort wie "Live", "Veraltet" behaelt die Warnfarbe); nur im Himmel: `--stufe`/`--feld`
als dunkelblaues Glas rgba(6,22,54,.34/.4) (Regenbilanz-Kaesten, Rasen-Knoepfe, Felder; im Fenster `.loc-box` wieder
deckend), `.met-amp`, `.rz-mehrk`, `.rz-frei2`, `.rz-w`, Zeiger-Schilder im Temperaturverlauf, Rasen-"Ersatz" als
bernsteinfarbenes Glas; `.uvnote` Deckkraft .95 in `--muted`, grobe ISS-Zeilen .72 statt .5, Fuss heller, `--faint` #bcc7da.
ZEICHNUNGEN: `hiKarteHex(dunkler)` = die Farbe, die eine Karte im Himmel wirklich hat (Glas ueber dem mittleren Himmel);
`CO.karte` (Raender/Radieren) nimmt sie, `CO.scheibe`/`CO.rose`/`CO.vitdGrund` eine dunklere Fassung - vorher fest #1a212c
(schwarzes Feld im Vitamin-D-Bild, schwarze ISS-Scheibe). Gilt nach dem naechsten Zeichnen. STATUSLEISTE: im Nutzerbild
schrieb iOS Uhr und Akku SCHWARZ - die Leiste war durch den Sonnenschein auf (88,128,185) = Helligkeit 48 % gestiegen; bei
(61,118,203) = 44 % war die Schrift weiss. `HI.rand` jetzt auf 43 % begrenzt (`hiPassen(...,.43)`), klar -> (78,113,165).
Mit Sonne (`hison`): auch Abschnittstitel mit dunkelblauem Saum, Stationszeile weiss. NICHT angefasst: UV-Pille (amtliche
Farbskala), Kategorie-Farben der Rasen-Kaestchen, die gefaerbten "wechselnden" Kacheln (Nutzerwahl 80 %), das helle
Planetenbild. FALLE im Pruefstand: `netz2.hole(netz2.ALLE)` OHNE Sperre fuer Open-Meteo - haengt die Verbindung, blockiert der
Python-Handler alle anderen Abrufe und die Seite bleibt leer (Hoehe 852, 10 Texte). Nicht am iPhone geprueft.
v6.41 BEWOELKTER TAG WAR ZU DUNKEL (Nutzer 12.11. 12:29, Erlental "Bewoelkt" v6.39 neben Apple "Meist bewoelkt": "fuer diese
Uhrzeit viel zu dunkel - ist ja tagsueber und nicht Daemmerung"). GEMESSEN (linker Rand, ohne Schrift): unser Bild im Mittel
(88,106,132) = 109 von 255, Apple (131,160,199) = 163; Apples Wolken 176-210, unsere 95-119; unten Apple Blau (89,132,186) ->
(147,179,218), wir Grau (94,113,138). URSACHE: der Grauanteil `g` in `hiFarben` begann bei 50 % Bedeckung - bei 88 % (7/8)
waren Himmel und Wolken zu 75 % Schiefergrau wie unter einer Regendecke (das Bild "bedeckt" aus v6.17 war an Apples ganz
geschlossener Decke geeicht, die wirklich dunkel ist). JETZT: `g=hiSm(.8,1,N)` (88 % -> 0,31, 95 % -> 0,74, 100 % -> 0,88) -
bis ~85 % helle Wolken vor Blau. Am Tag dazu: Wolkengrenze 67 statt 56 % (`hiPassen(rand,1,.56+.11*tag*(1-.55*g))`, unter
der geschlossenen Decke 62 %), geschlossene Decke heller (Wolke 168,176,190 statt 152,162,180; Luecke 100,112,134 statt
64,76,96; Grund 86,100,124 / 108,122,144; Regen 140,150,166 / 76,88,108 / 64,76,98 / 86,98,118), und die Wolken LAUFEN NACH
UNTEN AUS: `C.fade` = 0,9 x tag x (1 - hiSm(.8,.97,N)), in `hiWolke(...,fade)` einmal per `destination-in` ins Wolkenbild
gerechnet (voll bis 40 % der Bildschirmhoehe, bei 84 % nur noch 1 - fade; kostet beim Ziehen nichts) - unten steht wie bei
Apple der blaue Himmel, ruhig hinter den Karten; bei geschlossener Decke und nachts nicht. Schleier oben .58 statt .5 (auch in
`hiRand`). `C.hell` = Sonne ODER (Tag und Bedeckung > 30 %) setzt die Klasse `hison` (dunkelblauer Schriftsaum, v6.39).
ERGEBNIS: 88 % -> Wolken (153,168,189), Himmel (63,101,160) -> (104,139,188); 100 % -> Wolken (150,158,172) / (100,115,140).
Lesbarkeit (Pruefskript `t58.py`, ohne den Saum gerechnet): 88 % 1 Text unter 2 : 1 und 14 unter 3 : 1; 100 % 1 und 13 (mit
Wolkengrenze 67 % waren es dort 9 und 20 - "Live", Datum, Abschnittstitel auf den hellsten Stellen ~2 : 1, darum 62 %).
Testlage `?himmel=meist` (h 21, N 0,88). Nacht und Abend unveraendert. Apple bleibt heller (weisse Wolken bis 210): dort steht
nur grosse Schrift im Himmel, bei uns auch 11-px-Zeilen. Nicht am iPhone geprueft.
v6.42 RUHIGERE KARTEN, WENIGER SCHATTEN AN DER TEMPERATUR (Nutzer 12.11. nach v6.41: "die Temperatur oben weniger schwarzen
Schatten, selbst auf hellerem Hintergrund"; "Container sind manchmal immer noch zu kontrastreich im Verhaeltnis zum
Hintergrund - sie muessen gar nicht so doll auffallen, etwas mehr die Farbe vom Hintergrund, bei der iPhone-App wirkt das
ruhiger"). GEMESSEN Karte gegen den Himmel dahinter (Leuchtdichte-Kontrast): Apple 1,07 : 1 (Luxor) und 1,21 : 1 (Erlental);
wir 1,5-1,6 auf Blau und 2,8-3,0 auf hellen Wolken (v6.41 hatte den Himmel heller gemacht, die Karten nicht). JETZT
`hiGlasZiel`: Ziel = 1,2 : 1 dunkler als der mittlere Himmel S, hoechstens Leuchtdichte 0,19 (vorher S x 0,8, hoechstens
0,16); `HI_GLAS_STD` 100 statt 70 (Regler "Karten: Farbe > Himmel": 0 = dunkles Marineblau, 100 = dieses Ziel); Deckung des
Glases am Tag hoechstens 66 statt 74 % (mehr vom Himmel dahinter scheint durch). ERGEBNIS: klar Karte (55,104,175) statt
(51,92,152), 88 % (67,103,155), bedeckt (78,98,130), Nacht (35,42,85); Abstand zum Himmel 1,24-1,26 : 1 auf Blau, 1,8-1,9 auf
hellen Wolken; weisse Schrift auf der Karte 5,5-6,2 : 1, ueber einer hellen Wolke 4,3-4,9. PREIS (Pruefskript, klar): Texte
ab 4,5 : 1 von 226 auf 91, das Feld 3-4,5 waechst auf 301, unter 3 : 1 von 25 auf 31 - fast alles Schrift, die beim Scrollen
ueber den Sonnenschein laeuft. Dagegen: `txtF`-Ziel im Himmel 0,62 statt 0,5, `--muted` #d8e1ef, `--faint` #c8d2e3 (auch
`CO`), die Farbtexte aus v6.40 im Himmel eine Stufe heller (#ffbdb6, #ddd5ff, #b5d7ff, #a8ecbc), Kachel-Beschriftung 76 statt
62 % Weiss, Unterzeile 82 statt 70 %. TEMPERATUR: `.temp` nur noch `text-shadow:0 1px 14px rgba(6,32,78,.16)` (vorher der
Saum 0 0 7px .7 aus v6.39 bzw. 0 1px 10px schwarz .35), das Wort darunter `.cnd .lbl` halb so stark; kleine Schrift behaelt
den Saum. NICHT angefasst: die Faerbung wechselnder Kacheln (auf dem neuen Glas kaum noch sichtbar: 12,8 % von 47,134,207
ueber 55,105,178). REGENBILANZ: die blauen Saeulen (#2f86cf) verschwanden auf der Karte in Himmelsfarbe - im Himmel jetzt
hell (#d6eaff gefallen, 50 % davon erwartet), Legende in allen Ansichten "kraeftig = gefallen, blass = erwartet" statt
"dunkelblau / hellblau"; "max ... mm" im Bild in `CO.faint`. Wer einen eigenen Reglerwert gespeichert hat, behaelt ihn - mit
der neuen Formel etwas heller. Nicht am iPhone geprueft.
v6.43 KARTEN NACH APPLES KONTRAST (Nutzer 12.11.: "bei der iPhone-Wetter-App den Kontrast messen zwischen Vordergrund und
Hintergrund von den Boxen und das so bei uns anpassen"). GEMESSEN in sechs Apple-Bildern (Nissi Beach 10:30 / 11:28 / 11:44,
Luxor, Dakar, Erlental), Box (x 22-28 pt) gegen den Himmel direkt daneben (x 2-10 pt), alle 20 pt Hoehe: (1) jede Box hat EINE
feste Farbe ueber ihre ganze Hoehe - Nissi (80,130,196), Luxor (79,130,197), Dakar (66,115,188), Erlental (94,138,194) -,
beide Boxen eines Bilds dieselbe; der Himmel dahinter wird nach unten heller. (2) Diese Farbe hat die Leuchtdichte des Himmels
auf mittlerer Hoehe (~56 % des Bildschirms) und ist etwas kraeftiger blau (R -7, B +9 gegen den gleich hellen Himmel).
(3) Darum ist die obere Box an ihrer Oberkante 1,07-1,20 : 1 HELLER (Dakar 1,37), in der Mitte 1,00, an der Unterkante
1,13-1,15 : 1 DUNKLER als der Himmel; die untere Box ganz unten 1,4-1,6 : 1 dunkler. (4) Schrift IN der Box (Nissi,
Box-Leuchtdichte 0,217): Weiss 3,9 : 1, Nebenzeile (213,253,254) 3,6, blasser Tiefstwert (148,200,250) 2,2, Trennlinie 1,5.
WIR bis v6.42: Ziel 1,2 : 1 dunkler als der Himmel, Glas 66 % deckend (Wolken schienen durch). JETZT wie Apple: `hiGlasZiel`
Ziel = Leuchtdichte des mittleren Himmels S (Verhaeltnis 1,0), hoechstens 0,21 (weiss >= 4,0 : 1); Glas am Tag bis 84 %
deckend (`ka`, Anstieg x1,25) = ruhige einheitliche Flaeche; Saettigung wie bisher x1,35. ERGEBNIS: klar (63,120,201),
88 % (75,118,181), bedeckt (90,113,148), Regen (74,90,118), Abend (92,75,109), Nacht unveraendert (35,42,85, 42 %); gegen
den Himmel ganz oben 1,17-1,25 heller, ganz unten 1,15-1,26 dunkler, auf der hellsten Wolke 1,7 dunkler. Schrift auf der
Karte (klar): Weiss 4,4 : 1, `--muted` 3,4 -> nach Aufhellen (#e2e9f4) ~3,7, `--faint` (#d2dbea) ~3,2. Pruefskript klar:
1 Text unter 2 : 1, 57 zwischen 2 und 3 (v6.42: 1 / 30; vor dem Aufhellen 4 / 89), 333 zwischen 3 und 4,5, 36 darueber - das
ist Apples Niveau (dort 3,9 / 3,6 / 2,2), aber wir haben viel mehr kleine Nebentexte. Innere Kaesten (`--stufe`, `.rz-mehrk`
...) von 34 auf 22 % Dunkelblau (Apples Schalterfeld: 1,2 : 1 zur Box). Sonnenzahl der Stundenleiste (#c79100, 1,25 : 1) im
Himmel #ffdc8a. Regler "Karten: Farbe > Himmel" bleibt (100 = dieses Ziel, 0 = dunkles Marineblau). Nicht am iPhone geprueft.
v6.44 HIMMEL BIS ZUR BILDSCHIRMKANTE + SICHERUNG DER EINSTELLUNGEN (Nutzer 12.11. 13:03, Apple neben unserer v6.42: "wie
bekommt die iPhone-App es hin, dass Bild und Farbe bis oben hingehen? Wir haben wieder so einen haesslichen Balken, der nicht
ins Bild passt, auch die Farbe passt nicht ganz"). GEMESSEN im Nutzerbild: Balken (84,113,155) mit SCHWARZER Uhr, Himmel direkt
darunter (91,127,182) links / (110,143,190) Mitte. Die Grenze aus v6.40 (Helligkeit <= 43 %) hat die weisse Uhr NICHT
gebracht - iOS waehlt die Schriftfarbe nach einer Regel, die ich nicht kenne (bei 61,118,203 weiss, bei 84,113,155 schwarz).
URSACHE DES BALKENS: `apple-mobile-web-app-status-bar-style: default` - iOS legt einen deckenden Balken ueber die
Statusleiste. JETZT `black-translucent`: die Seite reicht bis zur Kante, Uhr und Akku stehen weiss darueber; im Himmel liegt
dort der stehende Kopf mit seinem Himmels-Ausschnitt (`#hiK`), nichts weiter noetig. Klassische Ansichten: fester Streifen
`#stLeiste` (Hoehe `env(safe-area-inset-top)`, hell #27313f fuer die weisse Uhr, dunkel Seitenfarbe, im Himmel aus), sonst
rollte der Inhalt unter die Uhr; `--st-test` stellt den Rand im Pruefstand nach. HAKEN (per Websuche, nicht am Geraet
geprueft): (1) WebKit-Fehler 260508 (offen seit 08/2023): ein schon angelegtes Home-Bildschirm-Symbol uebernimmt eine
geaenderte Statusleisten-Angabe NICHT - das Symbol muss geloescht und neu angelegt werden; fuer Bestandsnutzer aendert sich
sonst nichts. (2) WebKit-Fehler 301994 (11/2025): Meldungen, dass seit iOS 26.1 die Statusleiste in Home-Bildschirm-Apps
wieder Platz beansprucht; Apple konnte keinen Unterschied 18.6 / 26.0 / 26.1 nachstellen - ob `black-translucent` auf dem
Geraet des Nutzers greift, zeigt erst der Versuch. (3) Mit dem alten Symbol loescht iOS dessen Speicher. Darum NEU im
Zahnrad-Menue "Einstellungen sichern" (`einstDialog`, `einstSicherung`, `einstEinspielen`): alle localStorage-Eintraege
ausser /cache/i und `erstStartSicherung` als JSON-Text ({wetterApp:1,stand,daten}) - "Sicherung kopieren" (Zwischenablage,
Rueckfall Feld markieren), in der neuen App einfuegen, "Einspielen" (Rueckfrage, ersetzt alle Eintraege ausser Zwischenspeichern,
laedt neu). Geprueft (Playwright mit Zwischenablage): 16 Eintraege / 6 KB kopiert, falsche Eingabe abgewiesen, Wert nach dem
Einspielen wieder da, fremder Eintrag weg; Streifen hell / dunkel / Himmel. ABLAUF fuer den Nutzer: altes Symbol oeffnen ->
Zahnrad -> Einstellungen sichern -> kopieren (zur Sicherheit in Notizen ablegen) -> Symbol loeschen -> Safari, Seite oeffnen,
Teilen -> Zum Home-Bildschirm -> neue App -> Zahnrad -> Einstellungen sichern -> einfuegen -> Einspielen. Die Rasen-App
(eigenes Symbol, eigener Speicher) ist nicht betroffen.
v6.45 "BEWOELKT" WAR ZU BLAU (Nutzer 12.11. 13:22, Huettenberg v6.44 neben Apple "Bewoelkt": "fuer bewoelkt ein bisschen zu
blau"). GEMESSEN am linken Rand (ohne Schrift): Apple (98,108,120) Saettigung 18 %, Helligkeit 109; wir (109,136,175) 38 %,
140; Apples Karten (79,92,107) 26 %, unsere 57 %. DATEN: Station meldete 88 % (7/8), Symbol "cloudy", dazu 12 von 30 min
Sonne - eine Stunde vorher (12:29, Erlental, ebenfalls 88 %) zeigte Apple "Meist bewoelkt" mit hellem blauem Bild. Apples
Wechsel zwischen den beiden Bildern laesst sich aus unserer Stationsmeldung also NICHT nachbilden (auch nicht ueber die
Sonnenminuten: die waren um 13 Uhr hoeher als um 12 Uhr). URSACHE bei uns: v6.41 hatte den Beginn des Grauanteils `g` von 50
auf 80 % Bedeckung geschoben (Anlass "zu dunkel") - bei 7/8 waren es nur noch 0,31. Dunkel war damals aber die Decke
selbst, und die ist seit v6.41 heller. JETZT `g=hiSm(.74,.9,N)`: 6/8 (75 %) 0,01 - 80 % 0,28 - 85 % 0,68 - 7/8 0,84 - ab 90 %
0,88. Bis 6/8 weiter helle Wolken vor Blau; ab 7/8, wo oben das Wort "Bewoelkt" steht, ueberwiegend grau. Dazu: graue
Grundfarben etwas neutraler (Grund 90,101,120 / 110,121,140, Luecke 102,113,131); `hiTextur`: ab ~75 % weitet sich das
Fenster hell -> dunkel bis zum 90. Perzentil (`wf`, `se`) - bei 7/8 lag sonst fast die ganze Wolke im dunklen "Kern", das
Bild war dunkler und blauer als die geschlossene Decke; KARTEN: Saettigungszuschlag 1,35 - 0,5 x Grauanteil (`HI.gl.gr`),
unter grauem Himmel also x0,93 statt x1,35. ERGEBNIS bei 88 % am Tag: Himmel (105,120,144) Saettigung 27 %, Helligkeit 123;
Karte (97,112,136) 29 %; geschlossene Decke 20 % / 136. Pruefskript (Lesbarkeit, 422 Texte): 2 unter 2 : 1 (bekanntes
Messartefakt), 14 zwischen 2 und 3, 353 bis 4,5, 53 darueber. Heller als Apple (109) bleibt es mit Absicht (v6.41: "tagsueber
und nicht Daemmerung"). Auch nachts gilt die Regel (7/8 = dunkle graue Decke statt Dunkelblau). Testlage `?himmel=meist`.
Nicht am iPhone geprueft.
v6.46 WEICHER SCHRIFTSCHATTEN IM HIMMEL (Nutzer 12.11. nach v6.45: "unten bei Temperaturverlauf und Stuendlich und so ist
auch der schwarze Schein hinter der weissen Schrift - sieht nicht huebsch aus"). Der enge dunkle Saum (text-shadow 0 0 7px
.75 + 0 1px 2px .55, seit v6.39/v6.40 fuer die Lesbarkeit am Sonnenschein; ohne `hison` sogar schwarz .45) lag seit v6.41
auch an bewoelkten Tagen (`hison` = Sonne ODER helle Wolken) um Abschnittstitel, Kopf und die Zeilen im Kasten - auf grauen
Wolken sieht er wie ein Schmutzrand aus. JETZT ueberall nur ein weiter, schwacher, dunkelblauer Schatten (Titel 0 1px 12px
.18-.22, Kopf/Kasten 0 1px 10px .2-.26, Wort unter der Temperatur .2; die Temperatur selbst wie seit v6.42). AUSNAHME neue
Klasse `hisonne` (`C.sonne` > 0,3, gesetzt neben `hison` in `hiPruefen`): Kopf, Zeile "Live / Datum" (`.hero .htop`) und die
Abschnittstitel behalten einen Saum (0 0 7px .6 + 0 1px 2px .38) - sie liegen am bzw. laufen beim Scrollen ueber den weissen
Kern des Scheins; mit weichem Schatten verschwand dort "Temperaturverlauf" zur Haelfte (im Test gesehen). Auf blauem Himmel
faellt der dunkelblaue Saum kaum auf. Die uebrigen Zeilen im Kasten (Gefuehlt, Heute bisher, Vergleich) sind auch bei Sonne
weich. Geprueft (Playwright, `e/t62.py`: alt gegen neu, Lagen meist / bedeckt / klar / nacht, Titel in Bildmitte und direkt
unter dem Kopf): Titel und kleine Kopfzeilen auf den hellsten Wolken lesbar. Nicht am iPhone geprueft.
v6.47 UEBERGANG STATUSLEISTE -> HIMMEL, KACHELN = CONTAINER (Nutzer 12.11. 13:52, Bild "Region Dakar" v6.46: "die Kacheln
oben haben einen anderen Hintergrund als unten die Boxen (Container), und der Streifen oben am Bildschirmrand ist immer noch
in einer anderen Farbe - weiss nicht, ob man das beheben kann ... wenn es dunkel ist, muss es ja auch dunkler werden ... lass
dir was einfallen, dass man den Uebergang nicht sieht"). GEMESSEN: Balken 0-59 pt einfarbig (84,113,154); direkt darunter der
Himmel links (117,145,189), Mitte (126,155,195), rechts (63,110,179); Kacheln (110,130,161) grau, Container (67,121,198)
blau; Hinweis "Warmer Sommertag" (48,29,13) fast schwarz. Die Balkenfarbe ist `--hi-r` = `HI.rand` an der 43-%-Grenze
(Luma 0,428 in drei Bildern: Erlental 13:03, Huettenberg 13:22, Dakar 13:52) - sie folgt also dem Himmel, ist aber EINE
Farbe, der Himmel darunter hat Struktur. (1) UEBERGANG: `#hi::after` und `#hiK::after` (nur Ansicht "himmel", z-index 4,
ueber Szenen und Regen-Leinwand) = Flaeche in `--hi-r`, per mask-image deckend bis `--sat` und von dort ueber 96 px als
S-Kurve auslaufend (1 / .9 / .65 / .35 / .1 / 0). An der Naht haben Balken und Seite dieselbe Farbe; der Sonnenkern (Kopf +
~17 px) liegt knapp unter dem Ende. Reines CSS, wirkt ab dem ersten Bild (das erste Script setzt `--hi-r` aus dem Speicher),
folgt jeder Szene (Nacht 9,13,38). Mit durchscheinender Leiste (neues Symbol, v6.44) sieht es genauso aus - "Himmel mit
Wolken bis ganz oben" gibt es damit nicht mehr, dafuer in BEIDEN Faellen keine Kante. `HI.rand` jetzt OHNE Sonnenschein
(`hiRand(C,L,B,1)`): mit Schein war die Leiste ueber blauem Himmel grau (91,112,143), jetzt (61,108,178); das Glas der
Karten rechnet weiter mit `HI.randG` (samt Schein, unveraendert). (2) `--sat` = `var(--st-test,env(safe-area-inset-top,0px))`
an `:root`; `#app`, Kopf, `#kzSat`, `#stLeiste` nutzen es - damit laesst sich der iPhone-Rand im Pruefstand ERSTMALS ganz
nachstellen (`--st-test:59px` NACH dem Laden setzen, im Init-Script geht es verloren; Kopf dann 0-119 px, Titel bei ~64 pt
wie im Nutzerbild). `e/t63.py` legt dazu einen Balken in `--hi-r` ueber die oberen 59 px. (3) KACHELN: `HI_KA_STD` 100 =
dasselbe Glas wie die Karten (v6.30-v6.46: 0, eigenes helles Glas); ein gespeichertes 0 gilt einmalig nicht mehr (Marke
`himmelKachelV2`); Regler "Kacheln oben: Glas" bleibt. (4) HINWEIS im Kasten (`.heat`, "Warmer Sommertag", Frost): in beiden
dunklen Ansichten helle Schrift (#ffc48a / #a9d4ff; vorher dunkelbraun auf dunkelbraun 2,3 : 1), im Himmel Glas der Karten
mit einem Hauch Farbe und feinem Rand. Geprueft (Playwright, nachgestellter Balken): heiter, klar, meist, Nacht, Regen mit
Animation, gescrollt, klassisch hell/dunkel (Streifen `#stLeiste` unveraendert). NICHT pruefbar: ob iOS den Balken wirklich
in `--hi-r` malt (gefolgert aus der Luma 0,428) und pixelgenau bei 59 pt endet - bleibt eine feine Linie, die deckende
Strecke der Maske um 1-2 px verlaengern. OFFEN: die Uhr war bei fast gleicher Balkenfarbe einmal schwarz (13:03), einmal
weiss (13:52) - wonach iOS das waehlt, ist unklar (Vermutung: nach der Farbe beim Start der App).
v6.48 (Nutzer 12.11. 14:12, stark vergroesserter Ausschnitt "Luxor" v6.47: "bei dem Ortsnamen ist immer noch ein kleiner
Farbunterschied zu dem Rest oben drueber, quasi ein sehr duenner Strich in einer anderen Farbe"). ZWEI Dinge im Bild.
(1) DER STRICH GEHOERT iOS, nicht uns: gemessen in VIER Nutzerbildern (Erlental 13:03 v6.42, Huettenberg 13:22 v6.44, Dakar
13:52 v6.46, Luxor 14:12 v6.47) ist die LETZTE Pixelzeile des Balkens (Zeile 176 von 0-176 = 59 pt) um 10,5 % dunkler als
der Balken (84,113,154 -> 75,101,138; Faktor 0,893-0,896 = Schwarz mit ~10 % Deckung), ueber die ganze Breite, unabhaengig
von unserer Seite. iOS zeichnet unter seinem Statusleisten-Feld eine Haarlinie; bis v6.46 ging sie im groesseren Farbsprung
unter, seit dem weichen Uebergang (v6.47: Balken und Seite gleich, 52,102,176 oben wie unten) ist sie das Einzige, was
bleibt. Aus der Seite heraus NICHT zu entfernen (sie liegt im Balken, nicht darunter). Verworfen: die Seite darunter
ebenfalls 10 % dunkler beginnen lassen - aus der Linie wuerde eine Stufe mit Verlauf, eher sichtbarer. Einziger Weg: die
durchscheinende Statusleiste (v6.44, neues Home-Symbol) - dann zeichnet iOS (vermutlich) weder Balken noch Linie; ob das
iOS des Nutzers die Angabe beachtet, ist offen. RISIKOLOSER TEST fuer den Nutzer: die App in Safari oeffnen und ein ZWEITES
Mal zum Home-Bildschirm hinzufuegen (anderer Name), das alte Symbol bleibt mit allen Einstellungen; erst wenn das neue ohne
Balken startet, Einstellungen uebertragen (Zahnrad > Einstellungen sichern) und das alte loeschen. (2) KASTEN HINTER DER
STATIONSZEILE (im selben Bild, unser Fehler seit v6.31): `header .place small` und `#hiMini` haben `overflow:hidden` (fuer die
"..."-Kuerzung) - der Schriftschatten wurde am Elementrand abgeschnitten und stand als Rechteck da. Jetzt 12 px Polster
ringsum, per negativem Rand ausgeglichen; `.plz` dafuer `display:flow-root` + min-height +4 px (sonst wandert der negative
Rand durch `.plz` nach aussen: Kopf 3,6 px niedriger, kleine Zeile 12 px hoeher - im Test gemessen), `max-width` +24 px
(border-box), `pointer-events:none` (die Flaeche liegt ueber `.plz` VOR den Knoepfen). Gemessen alt/neu: Kopf 0-118,6,
Stationstext 20/85, kleine Zeile 20/90 - identisch; Kuerzung bei 320 pt bleibt; alle vier Knoepfe 57 von 57 Treffpunkten
(`e/t66.py`, Rundung beachten: elementFromPoint trifft die Ecken runder Knoepfe nicht). Nicht am iPhone geprueft.
v6.49 (Nutzer 12.11. 14:09, drei Bilder der Einstellungen: "Haben wir das als Standardeinstellung?"): JA - alle gezeigten
Werte sind die eingebauten Voreinstellungen, am Code nachgesehen: Wackeln 1,0 Grad / 0,6 s (`KZ_BEW_STD`), Auto + Wischen,
Takt 4 s, Blende 0,5 s, Faerbung 80 % (`KZ_WE_STD`), Wetter-Animation Bewegt, Staerke 80 % / Kacheln 50 % (`WA_E_STD`),
Wettersymbole 3 (`sbStufe`), Wolken ziehen (`hiZug`), Tempo x2,0 (`HI_TEMPO_STD` 200), Mit Sonne (`hiSonneAn`), Karten:
Farbe -> Himmel 100 % (`HI_GLAS_STD`), Kacheln oben: Glas 100 % (`HI_KA_STD`). EINSCHRAENKUNG: Bewegt, Wolken ziehen und
Symbolstufe 3 gelten nur, wenn am Geraet "Bewegung reduzieren" AUS ist - sonst Standbild / Wolken stehen / Stufe 0, bis man
selbst waehlt. Aus den Bildern ist nicht zu sehen, ob ein Wert gespeichert oder Voreinstellung ist (beides sieht gleich aus).
ANZEIGEFEHLER dabei gefunden (im ersten Bild sichtbar): der Regler "Karten: Farbe > Himmel" stand auf 100 %, die orange
Fuellung endete in der Mitte. Ursache: `hg` (`#hiRegGl`, neu in v6.36) fehlte in der Liste `[...].forEach(kzRegler)` - ohne
`kzRegler` setzt niemand `--p` (CSS-Rueckfall 50 %), und der Regler hatte auch die eigene Bedienung nicht (Tippen auf die
Bahn, Ziehen per Pointer-Capture; er lief ueber die Systembedienung). Gemessen (`e/t67.py`, alle zehn Regler: Wert gegen
`--p`): vorher neun richtig, `hiRegGl` leer; jetzt zehn richtig, Tipp bei 25 % und Ziehen auf 80 % setzen Wert, Fuellung,
Anzeige und Speicher. Merke: wer einen Regler in `#kzReg` hinzufuegt, traegt ihn in diese Liste ein. Nicht am iPhone geprueft.
v6.50 (Nutzer, iPhone-Bild Norden 12.11. 16:39, Temperaturverlauf "4 Tage": "die Striche fuer die Tage etwas deutlicher,
dass man sieht, wie viele Tage gerade eingeblendet sind - nicht zu doll, aber staerker als jetzt, sieht man gar nicht"): Die
Tagesgrenzen in `chartMalen` nahmen die Gitterfarbe `CO.gitter` (dunkel/Himmel 10 % Weiss, hell 9 % Dunkel), gestrichelt 2/3.
Jetzt eigene Farbe `CO.tagLinie` aus `CHART_TAG_A` = [.3, .24] (dunkel/Himmel 30 % Weiss, hell 24 % Dunkel), Strich 3/3, weiter
1 px. Die Abstufung beim Herauszoomen bleibt: unter 26 px je Tag Nicht-Montage halb so stark, unter 14 px nur Montage.
Verglichen (`e/t68.py`, Himmel Abend/Tag/Nacht, hell, dunkel; 24 Std, 4, 14, 30 Tage) mit 22 / 30 / 40 % - 30 % ist MEINE
Wahl; dem Nutzer das Blatt mit allen Stufen geschickt, er nennt bei Bedarf "schwaecher"/"staerker" (dann nur `CHART_TAG_A`
aendern). Nebenbefund, nicht geaendert: die "jetzt"-Linie ist fest rgba(23,32,46,.35) - in der klassischen dunklen Ansicht
kaum zu sehen. FALLE im Pruefstand: `chartZoom(vh)` OHNE Brennpunkt (fokT, fokPx) gibt eine leere Kurve und "Invalid Date" -
immer `chartZoom(vh,Date.now(),chartGeom.viewW*.62)`. Nicht am iPhone geprueft.
v6.51 WEICHER ORTSWECHSEL UND START (Nutzer 12.11. 17:14, Bildschirmfilm Luxor -> Erlental -> Norden: "sanfter umblenden -
die aktuelle Einstellung ausblenden und die andere einblenden mit den Farben, dass man nicht die einzelnen Elemente sieht;
das Umstellen kann schon 2 Sekunden dauern, aber so, dass es nicht so aufploppt"). IM FILM GEMESSEN (60 Bilder/s): der
Ortswechsel LAEDT DIE SEITE NEU (`saveGo` -> `location.href`); Tipp -> 0,53 s Ladekasten "Messwerte werden geladen" ->
1,2 s Temperatur 7,8 und halbleere Kacheln -> 1,47 s Sprung auf 7,3 (Live-Messung) -> 1,6 s Warnkarte schiebt alles 37 px
nach unten, Kacheln fuellen sich, Himmel wechselt. JETZT: (1) VOR dem Neuladen `sanftWeg(dann)`: Klasse `sanft-aus` am
<html> - Inhalt (.16 s) und Dialog (.26 s) blenden aus, der Himmel bleibt; nach `SANFT_AUS_MS` 270 ms wird geladen
(Marke `ortWechsel` im sessionStorage). (2) Die NEUE Seite beginnt verborgen: das erste Script setzt `sanft`
(`#app>:not(header):not(.state)` und `header .plz` Deckkraft 0; Kopf mit Ortsname und Himmel stehen sofort, nach einem
Wechsel blendet der Name ein, `sanft-ort`). (3) `load()` meldet fuenf Teile an, die sonst sichtbar nachruecken
(`sanftAuf`: live = current_weather, warn = Warnungen, radar = Nowcast, regen = Stundenregen, tage = Tagesvorhersage);
jeder meldet sich ab, ob er gelingt oder scheitert (`sanftZu`; `loadCached` hat dafuer den neuen letzten Parameter
`immer`). Sind alle da - laengstens `SANFT_MAX` 1,8 s nach den Hauptdaten (`sanftHaupt`) -, blendet `sanftZeigen()` ALLES
in einem Zug ein (`sanft-ein`, .7 s; zwei Bilder Vorlauf, damit das Gezeichnete steht). Der Himmel blendet wie bisher
selbst um (1,3 s ab den ersten Daten). Gilt fuer JEDEN Kaltstart, nicht nur den Ortswechsel; die stille Auffrischung beim
Zurueckkehren ist unberuehrt. LADEKASTEN: erscheint nur noch, wenn die Hauptdaten laenger als 1,5 s brauchen (weich, CSS-
Animation `sanftLaden`). FEHLERFALL: `sanftZeigen()` sofort, die Fehlerkarte (`.state`) ist nie verborgen. SICHERUNG: nach
9 s zeigt das erste Script in jedem Fall; `pageshow` mit `persisted` nimmt die Klassen weg (Zurueck-Cache). Die Blenden
laufen auch bei "Bewegung reduzieren" (eine Blende ist keine Bewegung; `!important` gegen die Sperrregel). PREIS: bis alles
steht, dauert es laenger - im Film 1,6 s, jetzt geschaetzt 2,2-2,6 s (0,27 s aus + Neuladen + ~1 s Daten + 0,7 s ein).
Was nach dem Einblenden noch kommt (UV/Luft, Sonnenminuten, Rasen), rueckt weiter einzeln nach. Geprueft (Playwright,
`e/t70.py`: Protokoll in der Seite alle 50 ms + Videoaufnahme ueber das Neuladen; `e/t71.py`): Luxor -> Erlental / Norden -
Temperaturwechsel, Warnkarten (0 -> 2) und Radar-Kachel aendern sich alle VOR `sanft-ein`; hell / dunkel / Himmel,
Fehlerfall, "Bewegung reduzieren" (Dauer 0,7 s). FALLE im Pruefstand: `time.sleep` im Testskript haelt auch den Netz-Umweg
(`page.route` ueber Python) an - nur `pg.wait_for_timeout` nehmen; die Zeiten dort sind langsamer als am Handy.
NICHT angefasst: der Knopf "Aktualisieren" (`load()` blendet weiter hart auf den Ladekasten um). Nicht am iPhone geprueft.
v6.52 EIN ZUG BEIM ORTSWECHSEL (Nutzer 12.11.: "beim Ortswechsel wurde erst der dunkle Bereich geladen, der dann spaeter
nachgefaerbt wurde - kein fleckiges Auftreten von Elementen oder Regionen wie Kopfzeile, Fusszeile oder Mittelteil").
GEMESSEN (Video, Farbe je Region ueber die Zeit, `e/regionen.py` im Scratchpad: Rand oben / Kopf / y 300 / 550 / unten / Mitte)
an v6.51, New York (Tag) -> Erlental (Nacht): nach dem Neuladen (1) der wolkenlose Verlauf aus dem Speicher, (2) der obere
Streifen und die Statusleiste (`--hi-r`) SOFORT dunkel, waehrend die Mitte blau blieb, (3) eine erste Szene (Sonnenhoehe des
neuen Orts, Wolken des alten, neues Zufallsmuster) blendete 1,3 s ein, (4) nach den Daten eine zweite, (5) dann erst der
Inhalt; der Ortsname kam schon beim Laden. JETZT: (a) `hiWeiterMerken()` (in saveGo vor dem Neuladen) legt Muster (`saat`),
zurueckgelegten Weg der Wolken (`ph`) und Lage (h, N, nass, nebel) in sessionStorage `hiWeiter`; `hiInit` uebernimmt sie
(hoechstens 15 s alt), die ERSTE Szene der neuen Seite ist damit derselbe Himmel an derselben Stelle und steht SOFORT (keine
Blende; gilt auch beim Kaltstart - vorher 1,3 s aus dem wolkenlosen Verlauf). (b) Solange der Inhalt verborgen ist
(`sanftWartet()`), baut `hiPruefen` nicht um. (c) `sanftZeigen` setzt `sanft-ein` und ruft `hiPruefen(SANFT_EIN_MS)`: Szene,
Inhalt, Ortsname, Stationszeile und Regen-Leinwand (`#waCv`) blenden in DENSELBEN zwei Bildern ein, alle 1,0 s (vorher Inhalt
0,7 s, Himmel 1,3 s). (d) `--hi-r` (oberer Streifen, Statusleiste, Hintergrund), `--hi-k` (Glas der Karten) und `--hi-t`
(Kacheln) sind per `@property` als <color> registriert und blenden mit `transition` ueber, Dauer `--hi-bl` = die der Szene
(sonst sprangen sie); gesetzt erst im Bild, in dem die Szene einzublenden beginnt (`beides()` in hiPruefen). Regler fuer Glas
und Kacheln setzen `--hi-bl` 0 (sonst folgten sie dem Finger mit 1,3 s Verzug). Bei "Bewegung reduzieren" laeuft die Blende
ebenfalls (`html:root.sanft-ein .hiS`, `html:root.himmel.sanft-ein` mit !important), sonst wechselt dort alles im selben Moment
ohne Blende. Ohne @property (Safari vor 16.4) springen die drei Farben zu Beginn der Blende - zeitgleich, nicht vorher.
Ergebnis (Video): die alte Szene steht bis zu den Daten unveraendert (Farbe an allen sechs Stellen konstant ueber das
Neuladen), dann aendern sich alle Regionen innerhalb derselben Sekunde; in beiden Richtungen (Tag -> Nacht, Nacht -> Tag)
und mit "Bewegung reduzieren" (Szene, Variablen und Inhalt gemessen deckungsgleich). PREIS: bis die Daten da sind, steht nur
der alte Himmel mit den Knoepfen da (im Pruefstand 2-3 s, am Handy kuerzer); der Ladekasten erscheint wie bisher erst nach
1,5 s. Spaeter nachkommende Daten (z. B. Live-Messung nach SANFT_MAX) bauen den Himmel wie bisher noch einmal um - dann
aber ebenfalls einheitlich (Szene und Farben gleich lang). Nicht am iPhone geprueft.
v6.53 HIMMEL SCHON BEIM ERSTEN BILD, STREIFEN IN DER SZENE (Nutzer 12.11., Bildschirmfilm 18:05 vom iPhone mit v6.52:
"es wechselt immer noch mit unterschiedlichen Farben zu Zeitpunkten" - "vor allem Kopf- und Fusszeile, die eine Farbe sind
und nicht wie das Hintergrundbild"). IM FILM GEMESSEN (30 Bilder/s, `e/regionen.py`): (1) Norden -> Erlental: nach dem
Neuladen 0,17 s lang (11,33-11,50 s) der GANZE Bildschirm einfarbig - nur der Verlauf von #hi ohne Wolken und Sterne, Kopf und
Fuss flach, im Kopf fehlte das Wolken-Symbol des Ansicht-Knopfs. Ursache: WebKit malt das erste Bild der neuen Seite, bevor
das grosse Hauptscript (~10 000 Zeilen) geparst und bis `ansichtAnwenden` gelaufen ist; die Szene entstand erst dort. Auch
Chromium malt so (first-paint 95 ms, erste Szene 350 ms) - im Pruefstand verdeckte das beim Ortswechsel das Festhalten des
alten Bilds. (2) Dakar -> Norden: der Kopf (#hiK mit dem Streifen #hiK::after in --hi-r) blendete 0,6-0,8 s LAENGER als Mitte
und Rand (fertig 7,2 s statt 6,4 s); die Statusleiste selbst folgte --hi-r gleichmaessig. Vermutung: WebKit malt den
maskierten Streifen nicht in jedem Bild neu, wenn sich nur die geerbte, per @property ueberblendete Farbe aendert.
JETZT: (a) Das ganze Himmel-Modul (vorher im Hauptscript zwischen sbInit und LABELS, ~600 Zeilen) steht in einem EIGENEN
fruehen <script> direkt hinter `<div id="hi">`, am Ende `hiPruefen()` - die erste Szene steht VOR dem ersten Bild (gemessen
Chromium: Szene 147-238 ms, first-paint 164-264 ms; v6.52: 92-100 / 321-377). Dafuer ohne Hauptscript lauffaehig:
`hiReduziert()` statt waReduziert, `hiMuFrueh()` (Sonnenhoehe aus locProfile, Formel wie _muFallback) wenn `_muFallback`
fehlt, `typeof _zuIc`, `hiWartet()` (Klasse `sanft` und SANFT.fertig, ersetzt sanftWartet), waWind/themaFarbe liefen schon in
try. Die Sonne braucht die Lage des Kopfs - den gibt es im fruehen Script noch nicht: Geometrie von der alten Seite
(`hiWeiter.B`) bzw. vom letzten Mal (`himmelGeo` in localStorage). Die Kopie hinter dem stehenden Kopf (#hiK) baut hiPruefen
nach, sobald es den Kopf gibt (gleiche Szene, Weg der Wolken bis jetzt, ohne Blende) - auch waehrend des Haltens. `HI.B`
merkt die Geometrie der stehenden Szene. (b) Der Streifen in Balkenfarbe (v6.47) ist eine Ebene JEDER Szene (`.hiS>.hiB`,
Farbe inline, gleiche Maske) und blendet mit der Szene per Deckkraft; `#hi::after`/`#hiK::after` sind weg. Weil er jetzt
UNTER der Regen-Leinwand liegt, laeuft der Regen (`#hi>#waCv`, `#hiK>#waK`) mit der umgekehrten Maske selbst darunter aus -
gleiches Bild wie vorher (Vergleich alt/neu mit nachgestellter 59-pt-Leiste, oben und gescrollt, mit Regen). --hi-r bleibt
fuer Statusleiste/Hintergrund (ueberblendet per @property). Geprueft (Playwright): Ortswechsel New York -> Erlental im Video
- alter Himmel bis zu den Daten unveraendert, dann alle sechs Messstellen inkl. Kopf in derselben Sekunde (15,20-16,30 s);
Szene/Variablen/Inhalt deckungsgleich auch bei "Bewegung reduzieren"; klassisch hell/dunkel, Fehlerfall ohne Fehler.
NICHT geaendert, dem Nutzer gesagt: die Statusleiste selbst ist mit dem alten Home-Symbol ein einfarbiger iOS-Balken
(Haarlinie 10 % dunkler in Zeile 176 auch in diesem Film) - Himmel bis zur Kante nur mit neuem Symbol (v6.44); unten laufen
die Wolken am Tag absichtlich aus (v6.41, wie Apple). Nicht am iPhone geprueft.
v6.54 (Nutzer 12.11., iPhone-Bild des Standort-Dialogs: "die Orte unten einfach als Liste, etwas flacher die Namen" und
"die Einstellungsseite besser strukturiert und sortiert, die Ueberschriften groesser"): (1) ZULETZT VERWENDETE ORTE als
Liste in EINEM Kasten (`.loc-row.loc-zul`: Spalte, Rand, Ecken 12 px), Zeilen 36 px statt Knoepfe nebeneinander (vorher
40 px im Pruefstand, am iPhone deutlich hoeher), feine Linie dazwischen, Name links (15,5 px), x rechts (44 px breite
Tippflaeche, fragt weiter nach); leere Liste ohne Kasten. Bedienung unveraendert (`locZulZeigen`). (2) EINSTELLUNGEN
(Zahnrad > Einstellungen, `#kzReg`) in drei Gruppen mit grosser Ueberschrift (`.kzgr`/`.kzgrt` 20 px, Trennlinie), darin
Unterueberschriften 15 px in Schriftfarbe (`.kzgr .kzregt`; vorher 12 px grau, alles in einer Reihe): HIMMEL (nur in der
Ansicht Himmel: Wolken stehen/ziehen + Wind-Vorschau + Tempo, Sonne, Farbe der Karten, Glas der Kacheln oben; in den
klassischen Ansichten statt dessen ein Satz mit Verweis auf den Wolken-Knopf, `.kzKlass`), BEWEGUNG (Wetter-Animation mit
Staerke/Kacheln/Vorschau, Wettersymbole), KACHELN (Wechsel mit Takt/Blende, Faerbung wechselnder Kacheln, Wackeln beim
Sortieren). Vorher stand das Wackeln oben und der Himmel unten. Die Bausteine (ids, Regler, Hilfetexte) sind unveraendert,
nur umgestellt; alle zehn Regler geprueft (`e/t67.py`: Fuellung = Wert, Tipp und Ziehen). Geprueft Himmel und hell, 393 pt.
v6.55 (Nutzer 12.11.: "alle Standorte in der Liste zeigen, lang andruecken, so dass man die Reihenfolge aendern kann"):
(1) Die Liste zeigt ALLE Orte, auch den aktuellen (gruener Punkt + "hier" statt x; ein Tipp darauf schliesst nur den
Dialog). Fehlt er in `locZuletzt`, setzt `locZulZeigen` ihn oben hinein. Ueberschrift "Deine Orte - lang druecken zum
Verschieben:". (2) VERSCHIEBEN: 0,42 s druecken (unter 8 px Bewegung) hebt die Zeile an (`.zieh`: weiss bzw. #2a3a52,
Schatten), sie folgt dem Finger, die anderen ruecken in 0,15 s nach; beim Loslassen neue Reihenfolge in `locZuletzt`, danach
schluckt `LZ.war` den Klick (sonst wechselte der Ort). Pointer-Ereignisse; ein nicht-passiver touchmove-Hoerer auf der Liste
verhindert waehrend des Ziehens das Scrollen des Dialogs (iOS), `-webkit-touch-callout`/`user-select` aus, contextmenu
unterdrueckt (Android). Ein Wisch ohne Halten scrollt wie bisher. (3) EIGENE REIHENFOLGE bleibt: `locZulMerken` rueckt
bekannte Orte nicht mehr nach oben (bis v6.54 "neuester zuerst"); NEUE Orte kommen oben hinein, der verlassene gleich
darunter, falls er fehlt. Hoechstens 20 statt 8 (`LOC_ZUL_MAX`). Geprueft (Playwright, Touch per CDP und Maus): Norden 2
Zeilen nach unten, Luxor ganz nach oben, Wisch ohne Halten aendert nichts, Tipp auf "hier" schliesst, x loescht nach
Rueckfrage, Tipp auf Norden wechselt und die Reihenfolge bleibt; Himmel und hell. Nicht am iPhone geprueft.
v6.56 ORTE WISCHEN (Nutzer 12.11.: "durch links und rechts wischen die Orte der Liste wechseln wie in der iPhone-Wetter-
App"): Links wischen = naechster Ort der Liste "Deine Orte" (v6.55, eigene Reihenfolge), rechts = voriger; am Anfang/Ende
federt es nur (kein Umlauf, wie Apple). NUR OBEN: Kopf, Warnkarten, Wetterkasten (`owZone`: header, #alerts, #hero ohne
#kz/#kzPool/#kzReg/#kzFoot, Eingabefelder, Links) - Kacheln (Ansicht wechseln, v4.83), Stundenleiste, Verlauf, Karten
und Regler wischen selbst waagrecht. Gesperrt im Bearbeiten (`_kzEdit`), bei offenem Dialog/Menue, waehrend sanft/
sanft-aus (`owGesperrt`). Erkennung (Touch-Ereignisse auf den drei Bereichen, touchmove nicht passiv): nach 10 px
entscheidet |dx| > 1,5 |dy| (sonst scrollt die Seite wie immer). Waehrenddessen folgt der Inhalt dem Finger (Klasse
`ortzieh`, `--wx`/`--wo` auf `#app>:not(header):not(.state)` und `header .place`, Deckkraft bis -45 %), der Himmel steht;
unten eine Pille `#ortPkt` mit Punkten (aktueller Ort weiss, Ziel heller) und dem Zielnamen ("Muenchen ›" / "‹ Norden").
Wechsel ab einem Viertel der Breite (hoechstens 100 px) oder mit Schwung: ab 30 px und 0,35 px/ms in dieselbe Richtung,
gemessen ueber die letzten 100 ms mit `e.timeStamp` (`owZeit`; mit performance.now() taeuschte eine beschaeftigte Seite
langsame Finger vor). Sonst federt alles in 0,24 s zurueck (`ortlos`). Beim Wechsel fliegt der Inhalt in 0,23 s zur Seite
(Bewegung reduzieren: nur ausblenden), dann `ortGehen(p,{sofort,wisch})` - der Weg von saveGo (Profil, Liste, Himmel
weiterreichen, neu laden) steht jetzt dort, saveGo ruft ihn auf. Fehlt dem Ort die Zeitzone, wird sie hoechstens 2,5 s
geholt. NEUE SEITE: sessionStorage `ortWisch` (n/v) -> erstes Script setzt `wisch-n`/`wisch-v`; der verborgene Inhalt
liegt 64 px zur Seite und schiebt sich beim Einblenden (sanft-ein, 1 s) in 0,8 s herein - nicht bei "Bewegung
reduzieren" (dort nur die Blende). Danach zeigt `owAnkunft` die Punkte 1,7 s. Der Klick, den der Browser nach einem Wisch
schickt, wird 0,45 s lang verschluckt (Capture auf document). Waehrend des Ziehens `html{overflow-x:clip}` (der Inhalt
verbreitert sonst die Seite). Hinweis im Standort-Dialog unter der Liste (`#locZulWisch`, ab 2 Orten). Geprueft
(Playwright, Touch per CDP und als TouchEvent in der Seite, Himmel/hell/Bewegung reduzieren): kurz und langsam -> zurueck,
senkrecht -> Seite scrollt, auf den Kacheln -> kein Wechsel, weit links -> naechster Ort (Zeitleiste: Inhalt 64 -> 0 px,
Deckkraft 0 -> 1 in 1 s, Punkte ab +0,4 s), kurz mit Schwung rechts -> voriger, Anfang der Liste federt (51 px, nur
Punkte), Tipp danach wirkt, im Bearbeiten und hinter dem Dialog nichts. FALLE im Pruefstand: CDP-Touch kommt bei voller
Seite nur alle 60-100 ms an - Schwung dort nicht messbar, darum der Test mit `new Touch()/TouchEvent` in der Seite (auch
die sind verzoegert, aber mit 30-ms-Schritten reicht es). Nicht am iPhone geprueft (Safari-Wischgeste "zurueck" vom
linken Rand gibt es nur im Browser, nicht in der Home-Bildschirm-App).
v6.57 (Nutzer, iPhone-Bild Standort-Dialog 20:31: "Das hier brauchen wir nicht. Aber den Ort sollte man auch mit x
loeschen koennen" - gelesen als das Wort "hier" neben dem aktuellen Ort; Rueckfrage vom Nutzer abgelehnt): Das gruene "hier"
ist weg (`.loc-hier` samt CSS), der gruene Punkt bleibt; auch der AKTUELLE Ort hat jetzt ein x - ausser er ist der einzige
(dann gaebe es nichts, wohin die App wechseln koennte). Loeschen des aktuellen Orts: Rueckfrage "„Erlental“ aus der Liste
loeschen? Die App wechselt dann zu „Muenchen“.", Nachbar = der naechste in der Liste, am Ende der vorige; dann
`ortGehen(z,{ohneAlt:1})` - `locZulMerken(p,null)`, sonst haette der Wechsel den geloeschten Ort als "verlassenen" gleich
wieder eingetragen. Geprueft (Playwright): Erlental (Mitte) -> Muenchen, Liste ohne Erlental; Kiel (Ende) -> Muenchen; ein
einzelner Ort ohne x; Himmel und hell.
v6.58 WISCHEN ROBUSTER, VORABRUF, KACHELN WECHSELN DEN ORT (Nutzer 12.11., Bildschirmfilm v6.57: "manchmal klappt das
Scrollen nicht / auch nicht, wenn man auf den Kacheln links rechts wischt / der Bildaufbau sieht nicht gut aus"). IM FILM
GEMESSEN: der Inhalt folgte dem Finger nicht sichtbar und verschwand beim Loslassen in 1-2 Bildern (CSS-Variablen --wx/--wo am
<html> mit transition liefen am iPhone nicht), danach je Wisch 1,45-2,3 s leerer Himmel, dann 1 s Blende. JETZT: (1) Ziehen =
Inline-Stil (translate3d + opacity) nur auf den sichtbaren Bloecken (#alerts, #hero, #content, .foot, header .place;
`owElemente`), je Bild hoechstens einmal (rAF, `owSetzen`/`owStil`); Loslassen = Web-Animation mit festen Werten (`owAnim`, der
Endzustand steht vorher als Stil da). Die CSS-Regeln mit --wx/--wo sind weg. (2) VORAB: sobald beim Ziehen ein Ziel feststeht,
holt die alte Seite dessen Messung (Bright Sky weather), Live-Wert, Warnungen, Radar 7 km, Stundenregen und - wenn dessen
Zwischenspeicher nicht frisch ist - die 16 Tage (`vorabHolen`, `VORAB_MEM`). Beim Loslassen wartet sie darauf, laengstens
`OW_WARTE` 1,5 s (Abrufe brechen beim Neuladen ab), legt alles in sessionStorage `ortVorab` (`vorabSichern` in ortGehen); die
neue Seite nimmt es je Teil EINMAL (`vorabNimm`/`vorabOder` in load, tryCurrent, loadExtras, loadNowcast; 16 Tage ueber den
fcCache), hoechstens `VORAB_MS` 3 min alt. Adressen fuer beide Seiten aus denselben Funktionen (`urlHaupt`, `urlLive`,
`urlWarn`, `urlRadar7`, `urlRegenStd`, `urlTage`) - wer eine dieser Abfragen aendert, aendert sie dort. Nach einer
Wisch-Ankunft holt die Seite den naechsten Ort in derselben Richtung schon (`owNachbarVorab`, 2 s nach dem Einblenden).
Gescheiterter Hauptabruf wird beim naechsten Ziehen neu versucht. (3) SEITE AUS DEM CACHE: ein Ortswechsel laedt nicht mehr
`?v=<Zeit>` (v3.37), sondern `seiteUrl()` = `?v=<Version>&o=1|2` (abwechselnd - dieselbe Adresse hiesse "neu laden" und prueft
immer nach); GitHub Pages erlaubt 10 min Cache. `seiteVorab()` holt die naechste Seite schon beim Ziehen in den HTTP-Cache (in
Chromium nachgewiesen: Navigation danach transferSize 0; Safari nicht pruefbar). FALLE im Pruefstand: `page.route` schaltet den
HTTP-Cache von Playwright AB - Cache-Tests nur ohne route (eigener Server mit Cache-Control, `e/cachesrv.py`). (4) ANKUNFT: die
Pille mit Ortsname und Punkten steht schon im ERSTEN Bild der neuen Seite (erstes Script baut sie aus locProfile/locZuletzt,
gleicher Text wie zuletzt auf der alten Seite - dort wird beim Loslassen das Ziel schon der aktuelle Punkt); `owAnkunft`
blendet sie nur noch aus. Nach einem Wisch SANFT_MAX 1,2 statt 1,8 s und Blende/Hereinschieben 0,55 statt 1 / 0,8 s.
(5) KACHELN: "Wechsel" hat drei Modi - "Auto" (neu, Voreinstellung, `modus:"ort"`): Kacheln wechseln im Takt, Wischen ueber die
Kacheln wechselt den Ort wie ueberall oben; "Auto + Wischen" (v4.85, `auto`) und "Wischen" (v4.83): ein Wisch auf einer Kachel
MIT Punkten schaltet deren Ansicht, auf den anderen Kacheln wechselt er den Ort (`owZone`). Ein gespeichertes "auto" (mv:2,
meist die alte Voreinstellung) wird einmalig "ort", gespeichert wird jetzt mv:3 - wer Auto + Wischen will, waehlt es neu.
Knoepfe nach Textbreite (`#kzSeg button{flex:1 1 auto}`), einzeilig bei 320 und 393 pt. (6) `touch-action:pan-y` auf Kopf,
Warnungen und Wetterkasten (waagrecht gehoert der Seite, iOS faengt schraeg begonnene Wische sonst als Scrollen ab) und Winkel
bis |dx| > 1,15 |dy| (gut 40 Grad) statt 1,5. GEMESSEN (Pruefstand, Netz ueber Python, langsam): Navigation 0,6-0,9 s nach
Wischbeginn; die neue Seite holt Messung/Live/Warnungen/Radar nicht mehr selbst, Hauptdaten dort nach ~0,9 s statt ~3,6 s.
Geprueft (Playwright, Touch per CDP und in der Seite): kurz/langsam zurueck (Web-Animation laeuft), senkrecht scrollt, Kachel
mit Punkten im Modus Auto -> naechster Ort, Schwung rechts -> voriger, Auto + Wischen -> Kachelansicht 0 -> 1 ohne Ortswechsel,
Standort-Dialog (Loeschen + Wechsel), Himmel / hell / "Bewegung reduzieren". Nicht am iPhone geprueft.
v6.59 SCHNELLER UMSCHALTEN (Nutzer 12.11., zwei Bildschirmfilme 21:30/21:34: "das Umschalten dauert immer noch relativ
lang" - der zweite zeigt Apple: Inhalt wechselt im selben Bild, nur der Hintergrund blendet ~1 s ueber). GEMESSEN im ersten
Film (Bild fuer Bild, Streuung der Temperaturzone, schwarzer Streifen unten = Navigation): je Wechsel 1,07-1,41 s ohne
Inhalt = alte Seite wartet 0,32-1,05 s auf den Vorabruf + neue Seite 0,36-0,75 s bis zur Blende (dann 0,4 s Blende). Das
Ziehen und Wegfliegen von v6.58 laeuft (Inhalt faellt in ~0,17 s weg). DREI URSACHEN behoben: (1) FORMATIERER: `tzTeile` baute
bei JEDEM Aufruf ein neues Intl.DateTimeFormat, das Planetenbild ruft es tausendfach (`altaz` -> `astTzOff`); dazu bauten
`timeHM`/`hourShort`/`dateWD`/`dateShort`/`ymd` ueber toLocale*String(..., Optionen) intern jedes Mal einen. CPU-Profil der
neuen Seite (Chromium, CPU 4x gedrosselt): renderPlaneten 2,0 s von 7,5 s, alles VOR dem Einblenden. Jetzt `dtf(loc,o)`
(Zwischenspeicher je Sprache+Optionen, `_dtfC`) und `dtfS` (wie toLocale*String, ungueltiges Datum -> "Invalid Date" statt
Fehler), `astTzOff` je Tag und Zone gemerkt (`_astTzC`, Rechnung in `astTzOffR`). Danach loadExtras 2,25 -> 0,22 s,
render 1,5 -> 0,9 s. Ausgaben geprueft (Node und Seite): gleiche Texte wie vorher. REGEL: nie `new Intl.DateTimeFormat` oder
toLocale*String mit Optionen in Schleifen - `dtf`/`dtfS` nehmen. (2) WETTER-ANIMATION: `waKacheln`/`waKopf` massen je Bild
~10 Rechtecke (getBoundingClientRect erzwingt beim Seitenaufbau jedes Mal ein Layout, 0,7 s im Profil). Jetzt `waMass()`
hoechstens alle 0,4 s (Seitenkoordinaten, beim Zeichnen um scrollY versetzt; `_wa.km`/`_wa.kr`, geloescht in waPruefen), und
solange die Seite verborgen aufgebaut wird (SANFT.an und nicht fertig), zeichnet `waSchritt` gar nicht. Aussparung hinter den
Kacheln nachgemessen (Alpha Kachel/daneben 0,1/0,3 bzw. gescrollt 0,3/0,9). (3) VORABRUF FRUEHER: beide Nachbarn in der Liste
werden geholt, sobald eine Seite steht (`owNachbarnVorab`, 1,5 s nach dem Einblenden, nach einem Wisch 0,6 s und die
Wischrichtung zuerst; dazu beim Zurueckkehren in die App) samt der naechsten Seite in den HTTP-Cache (`seiteVorab`, hoechstens
alle 9 min). Jeder Teil hat sein Alter (`VORAB_ALT`: Radar 4 min, Live 8 min, sonst `VORAB_MS` 10 min); `vorabHolen` holt nur,
was fehlt oder in unter 1 min verfaellt, und nimmt laufende Abrufe mit. Loslassen: nur noch 120 ms Wegfliegen abwarten (vorher
230), Wegfliegen 200 ms; nach einem Wisch SANFT_MAX 0,8 s und Blende/Hereinschieben 0,35 s (v6.58: 1,2 / 0,55). Pruefstand:
Navigation 0,5 s nach Wischbeginn (davon 0,3 s die Geste), Hauptdaten der neuen Seite nach 0,37-0,50 s. PREIS: jeder Start mit
mindestens zwei Orten holt im Hintergrund die Daten beider Nachbarn (je ~6 kleine Abrufe) und einmal die Seite (~250 KB, aus dem
Cache, wenn juenger als 10 min). GRENZE: ein Ortswechsel bleibt ein Neuladen (1 MB HTML parsen, Himmel-Rauschfelder rechnen,
rendern) - "im selben Bild" wie Apple geht erst, wenn ein Ort in der Seite gewechselt werden kann (LAT/LON/LOC sind Konstanten,
~200 Stellen). Nicht am iPhone geprueft.
v6.60 (Nutzer 12.11.: "die Kopf- und Fusszeile ist immer noch farbig anders"). GEMESSEN im Bildschirmfilm 21:30 (v6.58,
Farbe je Bild: Statusleiste links neben der Uhr, Himmel am linken Rand knapp darunter, Mitte, unterster Streifen):
(1) Ruhend stimmen Statusleiste und Himmel darunter ueberein (z. B. 88,100,121 / 88,100,121), aber beim UEBERBLENDEN zieht
die Leiste 0,05-0,2 s hinterher (Norden -> New York: Himmel ab 4,46 s, Leiste ab 4,54 s, fertig 5,04 statt 4,89 s). Mit dem
alten Home-Symbol (Statusleiste "default") malt iOS die Leiste SELBST in der Farbe des <html> (--hi-r) und folgt ihr verzoegert.
Jetzt laeuft der Uebergang von --hi-r 0,12 s voraus (negative transition-delay). (2) Beim Seitenwechsel zeigten die
untersten ~60 pt (Bildzeile 2376 von 2556 = 792 pt = Bildschirm minus Statusleiste) 0,1-0,3 s lang die Farbe der
Statusleiste statt Himmel. Vermutung: iOS zeigt eine neue Seite in den ersten Bildern mit einem um die Statusleiste kuerzeren
Fenster. #hi reicht jetzt 200 px ueber die Szene hinaus (Hoehe Szene + 200 in hiPruefen, CSS bottom:-200px, darunter die untere
Farbe). Liegt die Luecke ausserhalb der Web-Ansicht, malt iOS dort die <html>-Farbe und das hilft nicht - am iPhone nicht
pruefbar. DIE EIGENTLICHE LOESUNG fuer die Kopfzeile bleibt das neue Home-Symbol (black-translucent seit v6.44, siehe v6.48:
zweites Symbol anlegen, Einstellungen sichern/einspielen) - dann gibt es keine Leiste von iOS und keine Haarlinie mehr.
v6.61 UNTERER RAND BEIM SEITENWECHSEL (Nutzer 12.11., Bildschirmfilm 22:08 mit v6.60: "oben sieht man keinen Farbwechsel
mehr - aber die Fussleiste ist immer erst noch in der [falschen] Farbe, bevor die richtige kommt; die muesste man vorladen").
GEMESSEN (Bild fuer Bild, linke Randspalte): bei JEDEM der fuenf Wechsel standen 6-11 Bilder (0,1-0,2 s) lang die untersten
59 pt (ab Zeile 793 von 852) EXAKT in der Farbe der Statusleiste (= Hintergrund des <html>, --hi-r), darueber der Himmel bis
793 pt. 59 pt = safe-area-inset-top. URSACHE (damit ist die Vermutung aus v6.60 ersetzt): als Home-Bildschirm-App mit
Statusleiste "default" ist `100dvh` nur Bildschirm MINUS Statusleiste; `body{min-height:100dvh}` machte das Dokument, solange
`showState("loading")` #hero und #content verbirgt, genau 793 pt hoch. iOS zeigt unterhalb des Dokuments die Farbe des <html>;
ein festes Element (#hi, auch mit den +200 px aus v6.60) kann dort nicht malen - feste Elemente vergroessern das Dokument
nicht. Sobald die Daten da sind, ist das Dokument ~7900 px hoch und der Streifen weg. JETZT `body{min-height:calc(100dvh +
var(--sat) + env(safe-area-inset-bottom))}`: nie kuerzer als der Bildschirm (iPhone: 793 + 59 + 34 = 886 pt; am Rechner
unveraendert, beide Raender 0). Folge: waehrend des Ladens und in der Fehleranzeige laesst sich die Seite um ~34 pt schieben.
Nachgestellt (Playwright, Fenster 393 x 793, --st-test 59 px): Dokument beim Laden 852 statt 793, danach wie vorher. Das
+200 px an #hi (v6.60) bleibt - es deckt jetzt die Strecke unter dem Layout-Fenster. Die Voreil-Zeit der Statusleiste (v6.60,
-0,12 s) hat gewirkt (Nutzer: "oben richtig gut"). Nicht am iPhone geprueft.
v6.62 (Nutzer 12.11. ~22:20, wenige Minuten nach v6.61, ohne Film: "die Fusszeile laedt immer noch falsch"). NICHT
ENTSCHEIDBAR, welche Fassung er sah: seit v6.58 kommen die Wisch-Seiten `?v=<Version>&o=1|2` bis zu 10 min aus dem HTTP-Cache -
eine neue Fassung kam beim Wischen erst nach dem Update-Balken (oder nach Ablauf des Cache) an. Im Film 22:08 stand oben
"v6.60". ZWEI AENDERUNGEN: (1) NEUE FASSUNG SOFORT: findet `checkUpdate` online eine hoehere Nummer, merkt es sie in
`window._verOnline`; `seiteUrl()` nimmt dann DIESE Nummer (neue Adresse = frisch vom Server), `_seiteVorab` wird zurueckgesetzt.
Der naechste Wisch laedt damit die neue Fassung, auch ohne Tipp auf den Balken. (2) UNTERER STREIFEN SICHERER: im Film 22:08
nachgesehen - in den Streifen-Bildern fehlt im Kopf das Wolken-Symbol des Ansicht-Knopfs (setzt erst das Hauptscript), die
feste Pille `#ortPkt` (Unterkante 801 pt) ist bei 793 pt ABGESCHNITTEN, Kopfknoepfe stehen richtig (safe-area-inset-top gilt
schon). Also: der Streifen steht genau so lange, wie das Hauptscript (1 MB) den Web-Prozess belegt, und ALLES unterhalb 793 pt
fehlt, auch feste Elemente - das Dokument endet dort. Erklaerung (aus dem WebKit-Aufbau gefolgert, nicht am Geraet belegt): nach
dem Laden einer Seite rechnet iOS zuerst mit Fenster minus Statusleiste; die Korrektur (viewport-fit=cover -> volle Hoehe)
erreicht den Web-Prozess erst, wenn das Hauptscript durch ist. Die CSS-Regel aus v6.61 haengt an dvh/env in genau diesem
Moment. Darum zusaetzlich im ERSTEN Script, nur als Home-Bildschirm-App (`navigator.standalone` bzw. display-mode standalone):
`document.body.style.minHeight = max(screen.height, innerHeight) + 80 px` - feste Zahl, unabhaengig von dvh/env; die CSS-Regel
hat jetzt 2 x --sat Reserve. Nachgestellt (Playwright, Fenster 793, screen 852, standalone erzwungen): Dokument ab dem ersten
Zustand 932 px, im Browser unveraendert 852. BLEIBT ES AUCH MIT v6.62 (Versionsnummer oben rechts im Film pruefen!), dann malt
iOS in diesen Bildern grundsaetzlich nur 793 pt - aus der Seite heraus nicht zu aendern, weil Statusleiste und unterer Rest
DIESELBE Farbe bekommen (Hintergrund des <html>); dann hilft nur, das Neuladen beim Ortswechsel abzuschaffen (Ort in der Seite
wechseln - grosser Umbau, LAT/LON/LOC an ~200 Stellen, dazu alle Zwischenstaende je Ort).
v6.63 UNTERER STREIFEN: EIN MITLAUFENDES STUECK HIMMEL (Nutzer 12.11., Bildschirmfilm 22:27: "Immer noch - das bekommst
du bestimmt hin, oben bei der Kopfzeile hast du es ja auch geschafft"). GEMESSEN im Film (Bild fuer Bild): oben rechts steht
v6.62 - die feste Mindesthoehe war also geladen und hat NICHTS bewirkt. Bei allen vier Wechseln stehen ab dem ERSTEN Bild der
neuen Seite 6-17 Bilder (0,1-0,28 s) lang die untersten 59 pt (ab 793 von 852) in exakt der Farbe der Statusleiste desselben
Bilds ((11,16,35), (42,46,75), (69,75,92), (59,102,170)). Darueber aendert sich in dieser Zeit nichts (Bilddifferenz 0,01 von
255, derselbe Himmel wie auf der alten Seite), die FEST stehende Pille ist bei 793 pt abgeschnitten, das Wolken-Symbol des
Ansicht-Knopfs steht schon - "der Streifen dauert, solange das Hauptscript laeuft" (v6.62) ist damit NICHT belegt, und die
Dokumenthoehe (v6.61/v6.62) ist nicht die Ursache. ERKLAERUNG (Websuche 12.11.; WebKit-Fehler 301108 "REGRESSION (iOS 26):
meta viewport does not work correctly for viewport-fit=cover", offen, letzter Kommentar 12.11.2026; die Einzelheiten nur aus
den Beschreibungen fremder Projekte, die ihn umgehen - nicht am Geraet belegt): als Home-Bildschirm-App bekommt die Seite
unter iOS 26 ein um die Statusleiste zu kurzes Fenster. Fest stehende Elemente koennen im Rest darunter NICHT malen,
mitlaufender Inhalt schon (so fuellen andere den Streifen: html{min-height:...}). Bei uns passiert das nur in den ersten
Bildern jeder neu geladenen Seite; unser Himmel (#hi) steht fest und der Inhalt ist in dem Moment verborgen (sanft) - uebrig
blieb die Farbe des <html>. JETZT `#hiF` (im HTML VOR #hi, gleiche Ebene, #hi malt darueber): ein NICHT fest stehendes
Stueck desselben Himmels - `hiSzene(fu,C,L,B,0,0,ab)` baut dieselbe Szene, um die Lage des Stuecks nach oben geschoben
(Parameter `ab`: ohne Sterne - die enden bei 86 % -, ohne Sonne und Balkenstreifen), Behaelter position:absolute, die untersten
`HI_FUSS` 170 px des ersten Bildschirms. hiPruefen baut es mit den anderen Szenen (gleiche Blende, gleicher Weg der Wolken);
sichtbar ist es nur, wo #hi nicht malt. Nur als Home-Bildschirm-App (`hiFussAn`: navigator.standalone / display-mode
standalone; im Browser `?hifuss=1`), nur die ersten `HI_FUSS_MS` 4 s (`hiFussWeg` entfernt es samt Szene). PILLE (#ortPkt):
unten jetzt mindestens --sat + 6 px (iPhone 65 statt 50 px) - sie laege sonst im Streifen und wuerde abgeschnitten.
STATUSLEISTE WIEDER "default" (vorher seit v6.44 black-translucent): derselbe WebKit-Fehler trifft laut mehreren Projekten
genau die durchscheinende Leiste mit viewport-fit=cover - ein NEU angelegtes Symbol haette den Streifen dann DAUERHAFT
(fest stehende Elemente malen dort nie). Die Empfehlung aus v6.44/v6.48 (neues Symbol fuer "Himmel bis zur Kante") ist damit
ZURUECKGENOMMEN; das alte Symbol mit deckender Leiste ist unter iOS 26 der bessere Weg. "Einstellungen sichern" bleibt.
TECHNIK-ZEILE: das erste Script schreibt die Fensterhoehe beim Laden mit (`window._fen`: Zeit, innerHeight, sichtbare Hoehe;
bei resize, DOMContentLoaded, load, zwei Bilder), `fensterDiag()` zeigt sie klein unter Zahnrad > "Einstellungen sichern"
("Fenster beim Laden 793 px @ 0,03 s -> 852 px @ 0,31 s, Bildschirm, Raender, lvh, dvh, App-Modus") - bleibt der Streifen,
ist das die erste echte Messung vom Geraet (Bildschirmfoto davon erbitten, nicht wieder raten). GEPRUEFT (Playwright,
`e/t93.py`, `e/t94.py`): das kurze Fenster nachgestellt mit `#hi{clip-path:inset(0 0 calc(100% - 793px) 0)}` - mit #hiF
weicht der untere Rand hoechstens 1 von 255 Stufen vom vollen Himmel ab (Nacht, Nacht bedeckt, bedeckt, heiter, Regen),
ohne im Mittel 4-53 Stufen; mit ziehenden Wolken (Wind 60 km/h) ist die Naht bei 793 px nicht groesser als der Unterschied
ueblicher Nachbarzeilen (0,56-0,77 gegen 0,56-0,69); Szene steht vor dem ersten Bild (130 gegen 140 ms); nach 5 s ist #hiF
weg, Neubau des Himmels laeuft; im Browser ohne ?hifuss nichts; Wisch-Regression (`e/t82.py`) Himmel und hell ohne Fehler.
NICHT am iPhone geprueft - ob mitlaufender Inhalt im kurzen Fenster wirklich malt, ist aus den fremden Berichten gefolgert.
v6.64 UNTERER STREIFEN: HIMMEL BEIM WECHSEL EINFARBIG (Nutzer 12.11. nach v6.63: "der untere Rand blinkt immer noch -
komplette Rueckseite in einer Farbe von oben bis unten, Kopfzeile und Fusszeile identisch, dann den Rest rueberladen").
v6.63 (#hiF, mitlaufendes Stueck Himmel) hat am iPhone NICHT geholfen - auch mitlaufender Inhalt malt in den ersten Bildern
unter 793 pt offenbar nicht; #hiF, `hiFussWeg`, `HI_FUSS*` sind wieder entfernt (Parameter `ab` von hiSzene bleibt ungenutzt).
Was feststeht (Filme 22:08, 22:27): der Streifen hat exakt die Farbe der Statusleiste = Hintergrund des <html> (--hi-r).
JETZT der Vorschlag des Nutzers: `#hiDeck` (fest, hinter #hi im HTML, also darueber; Farbe --hi-r) deckt den Himmel zu,
solange die Klasse `hiflach` am <html> steht; `#hiK` (Himmel im Kopf) wird dabei durchsichtig. ALTE Seite: `hiFlachAn()` in
`owLos` und `ortGehen` (Blende 0,2 s, waehrend der Inhalt wegfliegt). NEUE Seite: das erste Script setzt `hiflach` sofort;
`hiFlachWeg(ms)` in `sanftZeigen` nimmt es weg (Blende = SANFT_EIN_MS, fruehestens `HI_FLACH_MS` 700 ms nach Seitenbeginn;
Sicherung nach 9 s, pageshow persisted). Auf der einfarbigen Flaeche ist der Streifen unsichtbar, egal warum iOS ihn malt.
Nur als Home-Bildschirm-App (`hiFussAn`, im Browser `?hifuss=1`) - im Browser bleibt der durchgehende Himmel (v6.52).
PREIS: beim Ortswechsel und bei jedem Start ist der Himmel kurz einfarbig und blendet mit dem Inhalt ein (die Fortsetzung
der Wolken ueber das Neuladen, v6.52, sieht man in der App nicht mehr). Geprueft (`e/t95.py`): neue Seite bei 250 ms
einfarbig von oben bis unten (Spanne 0), Decke blendet mit dem Inhalt aus, ohne ?hifuss unveraendert; Wisch-Regression ohne
Fehler. Bleibt der Streifen SELBST DANN sichtbar, hat er nicht die Farbe --hi-r der neuen Seite - dann Technik-Zeile
(Zahnrad > Einstellungen sichern) und Film ansehen; letzter Weg: Ortswechsel ohne Neuladen. Nicht am iPhone geprueft.
v6.65 HIMMEL UND INHALT BLENDEN ZUSAMMEN EIN (Nutzer 12.11., Bildschirmfilm 23:12 mit v6.64: "das Blinken unten ist jetzt
weg ... es knallt noch etwas rein, statt dass es sanft eingeblendet wird"). GEMESSEN im Film (60 Bilder/s, Farbe links Mitte /
unten, Streuung der Temperaturzone): bei allen fuenf Wechseln und beim Start erscheint der Himmel in EINEM Bild (z. B. 3,77 s:
Mitte (11,16,35) -> (28,33,65), kein Zwischenwert), und zwar 0,15-0,45 s NACH dem Inhalt (Inhalt 3,39-3,57 s); auch das
Zudecken auf der alten Seite geschah in 2 Bildern. Zwei Ursachen: (1) die Decke #hiDeck blendete per CSS-Uebergang mit einer
im selben Bild gesetzten Variablen (--hf) - am iPhone lief er nicht (wie die Variablen-Uebergaenge beim Ziehen, v6.58; ob
dort "Bewegung reduzieren" die Dauer auf 0 setzte, ist offen); (2) die Decke wartete bis HI_FLACH_MS 700 ms nach Seitenbeginn,
der Inhalt nicht. JETZT: `hiFlachBl(zu,ms)` blendet #hiDeck und #hiK als WEB-ANIMATION (element.animate, wie owAnim), die
Klasse `hiflach` setzt nur den Endzustand (CSS ohne transition, --hf entfaellt). `sanftZeigen` wartet, solange die Decke noch
gesperrt ist (`hiFlachRest()`, HI_FLACH_MS jetzt 450 ms - der Streifen stand hoechstens 0,28 s), und ruft `hiFlachWeg` im
SELBEN Bild, in dem `sanft` faellt, mit derselben Dauer und Kurve (ease). Nach einem Wisch Blende/Hereinschieben 0,55 statt
0,35 s (SANFT_EIN_MS und die drei CSS-Regeln wisch-n/-v), beim Start weiter 1 s. Gemessen (Playwright, `e/t96.py`, ?hifuss=1,
alle 15 ms): Decke 1 -> 0 und Inhalt 0 -> 1 beginnen im selben Bild und enden zusammen, auch bei "Bewegung reduzieren";
ohne ?hifuss unveraendert; Wisch-Regression (`e/t82.py`) ohne Fehler. PREIS: nach einem Wisch steht alles 0,2 s spaeter.
Nicht am iPhone geprueft - springt der Himmel dort weiter, laeuft auch element.animate nicht, dann Film ansehen.
v6.66 (Nutzer 12.11., Bildschirmfilm 23:22 mit v6.65: "es blinkt immer noch ein bisschen, wenn du es fein aufgeloest
anguckst, und teilweise bleibt es beim Schieben stecken"). GEMESSEN (120 Bilder/s, Farbe je Bereich, Versatz des Inhalts per
Kreuzkorrelation): die Blenden aus v6.65 laufen weich (Web-Animation wirkt). DREI Fehler uebrig. (1) AUFBLITZEN: in den ersten
6-7 Bildern JEDER neuen Seite eine fast schwarze Flaeche (11,16,35) statt der Farbe der alten Seite, im Kopf fehlt dabei das
Wolken-Symbol (Hauptscript laeuft noch); dann Sprung auf die richtige Farbe. Ursache: --hi-r ist per @property animierbar
registriert (v6.52, Grundwert #090d26); beim Laden bekam <html> mit der Klasse "himmel" den Uebergang, und die gemerkte Farbe
galt als AENDERUNG vom Grundwert aus. Ohne "Bewegung reduzieren" blendete die neue Seite 1,3 s von fast Schwarz auf (im
Pruefstand nachgestellt, `e/t97.py`); mit "reduzieren" ist der Uebergang zwar sofort fertig, am iPhone aber erst gezeichnet,
wenn der Hauptfaden frei ist - bis dahin steht der Grundwert [Folgerung aus dem Film, nicht am Geraet belegt]. Jetzt setzt
das erste Script `style.transition="none"` auf <html>, bevor es Klassen und Farben setzt; das Himmel-Script nimmt es nach zwei
Bildern (spaetestens 400 ms) wieder weg. Pruefstand: erstes Bild der neuen Seite = Farbe der alten (83,113,158). (2) SCHIEBEN
HAENGT: beim Losziehen sprang der Inhalt um 42-53 px und stand dann 0,15-0,23 s still (9-14 Bilder), ebenso nach dem
Loslassen. Ursachen: Klassen am <html> (ortzieh: overflow-x:clip -> neues Layout; ortlos: pointer-events am body -> alle
~3100 Elemente neu; hiflach) und das Anlegen eigener Ebenen fuer die bewegten Bloecke erst beim ersten Versatz. Jetzt
`html{overflow-x:clip}` fest, `#alerts,#hero,#content,#app>.foot,header .place{will-change:transform}` dauerhaft (einziger
fester Baustein darin ist #kzSat, ein unsichtbarer Messpunkt), Zustand als JS-Merker `OW.zieht`/`OW.los` statt Klassen, die
Decke auf der ALTEN Seite per Inline-Stil + Web-Animation (keine Klasse; pageshow raeumt auf). Chromium, Prozessor sechsfach
gedrosselt (`e/t99.py`): Stil-Neuberechnung beim Wisch 31 -> 12 ms, Malen 44 -> 29 ms, groesste Bildluecke beim Losziehen
93-145 -> 61-76 ms (`e/t98.py`). (3) "BEWEGUNG REDUZIEREN" IST BEIM NUTZER WOHL AN [Wahrscheinlich]: im Film flog der Inhalt
nach dem Loslassen nie weiter, sondern verblasste an Ort und Stelle (der Zweig fuer "reduzieren"), und zwischen den Wechseln
bewegt sich nichts (Wolken, Symbole). Darum (a) fliegt der Inhalt jetzt IMMER weiter und die neue Seite schiebt sich IMMER von
der Seite herein - das setzt nur die Fingerbewegung fort, wie iOS selbst beim Blaettern (v6.56 hatte das bei "reduzieren"
abgeschaltet, das war meine Wahl); (b) die Blenden des Himmels (neue Szene `.hiS`, Farben --hi-r/-k/-t) laufen auch bei
"reduzieren" (!important gegen die Sperre `*{transition-duration:.001ms}`) - im Film sprang eine spaeter nachkommende Szene
in EINEM Bild (3,64 s und 8,07 s). Eine Blende ist keine Bewegung (Grundsatz seit v4.73). Die Technik-Zeile (Zahnrad >
Einstellungen sichern) nennt jetzt "Bewegung reduzieren an/aus". Bildvergleich alt/neu (Himmel, oben und gescrollt):
Aufbau gleich. Wisch-Regression (`e/t82.py` himmel / himmel red / hell) ohne Fehler. Nicht am iPhone geprueft. GRENZE: jeder
Ortswechsel ist weiter ein Neuladen (1 MB HTML); ganz ohne Uebergangsbild ginge es nur mit einem Ortswechsel IN der Seite.
v6.67 (Nutzer 13.11. 07:04, iPhone-Bild "Region Dakar": Inhalt ~100 pt nach rechts verschoben, nicht verblasst, Pille
"< Buenos Aires" steht - "beim Wischen bleibt der Bildschirm manchmal in der Haelfte stecken"). URSACHE (im Pruefstand
nachgestellt, `e/t103.py`): touchmove/touchend gehen an das Element, auf dem der Finger AUFGESETZT hat, und steigen von dort
auf. `kzRender` baut alle Kacheln per innerHTML neu (bei jeder Datenlieferung - nach einem Ortswechsel trudeln noch Sekunden
lang Daten ein); beginnt der Wisch auf einer Kachel und wird sie dabei ersetzt, haengt das Element nicht mehr im Dokument, die
Ereignisse erreichen #hero nicht mehr - `owEnde` lief nie, der Inline-Versatz blieb stehen (Chromium: 22,5 px, Pille sichtbar).
Gilt fuer jedes ersetzte Element im Kopf oder Kasten. JETZT: `owStart` haengt touchmove/touchend/touchcancel an das beruehrte
Element selbst (`OW.tz`, `owLoesen` nimmt sie wieder ab) statt an die Bereiche - an das Ziel selbst wird ein Ereignis auch
ohne Dokument zugestellt. RUECKFALL: eine Beruehrung irgendwo (document, capture) oder das Verlassen der App
(visibilitychange) bei haengendem Wisch (`OW.zieht` ohne `OW.los`) federt ihn zurueck. Geprueft (Playwright, CDP-Touch):
kzRender mitten im Wisch kurz -> zurueck, weit -> Ortswechsel; Temperatur neu geschrieben, touchcancel, verlorenes Ende +
Tipp in der Stundenleiste, verlorenes Ende + App verlassen -> alles zurueck (`e/t104.py`); Wisch-Regression `e/t82.py`
himmel / himmel red / hell ohne Fehler. Nicht am iPhone geprueft.
v6.68 FARBE DES NAECHSTEN ORTS (Nutzer 13.11., Bildschirmfilm 07:11 mit v6.66: "den Uebergang zwischendrin" - gemessen:
nach dem Ausblenden der alten Seite 13 Bilder (0,22 s) fast schwarz (11,16,35) = Grundwert #090d26 der registrierten Farbe
--hi-r, waehrend Statusleiste und unterster Streifen die gemerkte Farbe (34,37,50) hatten; im Kopf fehlte der Wolken-Knopf
(Hauptscript lief noch), im selben Bild wie der Knopf sprang die Decke auf die richtige Farbe. Nutzer: "die Notfarbe gleich
in der richtigen Farbe der Seite, die dann kommt - wir laden schon die beiden naechsten"). JETZT: (1) `hiZiel(p)` rechnet aus
den VORAB geholten Daten (v6.58/v6.59: Live-Messung, sonst letzte Stundenzeile) die Lage des Ziels wie `hiLage` -
Sonnenhoehe am Ziel (`hiMuFrueh(ms,la,lo)`), Bedeckung, nass (Meldung nur mit feinen Werten wie zustandZeigen), Nebel/Dunst
(`sichtZustand`) - und daraus Verlauf (o/u) und Farbe der Statusleiste (rr) mit DEMSELBEN Wolkenmuster (HI.saat, zwei
Texturen, `hiRand(...,tex)`), wie die neue Seite sie rechnet. Merker `HI_ZIEL` je Ort 3 min; `owNachbarnVorab` rechnet beide
Nachbarn gleich nach ihrem Vorabruf (6-11 ms je Ort im Pruefstand), nur als Home-Bildschirm-App. (2) `hiFlachAn(T)`: die
alte Seite deckt gleich in der ZIELfarbe zu (Decke mit fester Farbe als Inline-Stil, --hi-r = Statusleiste zieht in 200 ms
mit); kommt die Farbe erst beim Gehen (Vorabruf lief noch), blendet die Decke in 150 ms um und `ortGehen` wartet 160 ms.
Ohne Daten bleibt die Farbe dieses Orts. (3) `hiZielMerken(T)` schreibt die Zielfarben in `himmelFarbe` (Feld 5 Glas
bleibt), `hiWeiterMerken(T)` die Ziel-Lage in `hiWeiter` - die neue Seite beginnt mit Statusleiste, Decke und Himmel (unter
der Decke) des NEUEN Orts; die echte Rechnung nach den Daten trifft meist denselben Himmel (Pruefstand: --hi-r vorher =
nachher, Lage gleich bis auf 0,5 Grad Sonnenhoehe). (4) Das erste Script haengt eine Regel `html:root.himmel #hiDeck
{background:<gemerkte Farbe>}` an <head> - die Decke haengt in den ersten Bildern nicht mehr an der Variablen (deren
Grundwert war das Schwarz; warum Safari ihn dort zeigte, ist [Vermutung]: die vererbte registrierte Farbe kam bei den
Kindern von <html> erst nach dem Hauptscript an). Im Browser (nicht Home-Bildschirm) unveraendert: dort gibt es keine Decke,
der Himmel laeuft wie v6.52 weiter. Geprueft (`e/t105.py`, standalone nachgestellt): Erlental -> Muenchen, Decke auf der
alten Seite sofort (99,111,131), erste Bilder der neuen Seite dieselbe Farbe, nach dem Einblenden --hi-r unveraendert;
Wisch 2,5 s nach dem Start (Vorabruf noch nicht fertig) -> Farbe beim Gehen nachgezogen; "Bewegung reduzieren";
Wisch-Regression `e/t82.py` himmel / himmel red / hell ohne Fehler. Nicht am iPhone geprueft.
v6.69 STERNE FUNKELN (Nutzer 13.11.: "wenn wir Dunkelheit haben und es ist klar, dass die Sterne minimal funkeln"):
`hiSterne(sz,B,a,hmax,fk)` - bei fk (Bedeckung < 60 %, trocken, kein Nebel; hiSzene) stehen die helleren Sterne (q > 0,8,
Deckkraft > 0,3; bei 393 pt rund 50, im Kopf ~11) nicht auf der Leinwand, sondern als <i class="hiFk"> (10 px, radialer
Verlauf, wie der Leinwandstern). CSS-Animation `hiFunkel` Helligkeit 100 % -> --hif, alternate, steps; Dauer je Stern
1,8-4,4 s, Versatz nach der UHR - der Kopf (#hiK) funkelt im Gleichtakt (geprueft: gleicher Stern, gleiche Helligkeit).
AUFWAND: Dauer und Versatz sind ganze Vielfache von 0,2 s, 5 Stufen je Sekunde - so wechseln ALLE Sterne im selben Moment.
Gemessen ohne GPU (Nacht klar, 6 s): ohne Funkeln 22-23 %, verstreute Stufen (10/s und 5/s) 30-34 %, ausgerichtet 25-26 %
eines Kerns. Laeuft auch bei "Bewegung reduzieren" (Helligkeit ist keine Bewegung, v4.73; !important gegen die Sperre).
REGLER Einstellungen > Himmel > Sterne > "Funkeln" 0-100 % (`himmelFunkeln`, `HI_FK_STD` 40 = MEINE Wahl, noch nicht vom
Nutzer gewaehlt): --hif = 1 - 0,8 x Wert (40 % -> 0,68; 100 % -> 0,2), 0 % = Klasse hifk0, Sterne stehen. Knopf "klarer
Nachthimmel (20 s)" (`hiNachtProbe`, HI.test = "nacht") zum Ansehen am Tag. Geprueft (`e/t106.py`, `e/t107.py`): Nacht klar
49/11 funkelnde Sterne, Nacht bedeckt und Tag 0, Regler 0 / 100 (kleinste Helligkeit 0,22), "Bewegung reduzieren" laeuft,
Vorschau. Nicht am iPhone geprueft.
v6.70 WISCHEN WEICHER (Nutzer 13.11., Bildschirmfilm 08:22 mit v6.68: "der Uebergang von einer zur anderen Farbe ist sehr
krass und sprunghaft - beim Wischen den Nachbarn schon mit reinziehen und den Hintergrund mit aus- und einblenden sanfter").
GEMESSEN im Film: beim Loslassen sprang der Himmel in ~0,1 s auf die Zielfarbe (Statusleiste in einem Bild); beim ersten
Wechsel kam die neue Seite in EINEM Bild herein, beim zweiten blendete sie 0,3 s. JETZT: (1) VORSCHAU BEIM ZIEHEN
(`owVorFarbe`, `owVorStil`, `owVorWeg`): steht das Ziel fest und ist seine Farbe bekannt (`hiZiel`, v6.68), bekommt die Decke
diese Farbe und blendet mit dem Finger ein - Deckkraft OW_VOR_MAX (0,7) x Weg / halbe Breite; im Kopf dieselbe Farbe als
Schicht `.hiKd` ueber seiner Himmels-Kopie (sonst stuende der Kopf heller da). Gesetzt im selben Bild wie die Verschiebung
(owSetzen). Abbruch: zurueck in 240 ms. Loslassen: `hiFlachAn` blendet von der erreichten Deckkraft auf 1 (250 ms,
`hiFlachBl(zu,ms,vd,vk)`), Statusleiste (--hi-r) in 300 ms. Die Statusleiste folgt NICHT schon beim Ziehen (--hi-r am
<html> je Bild = ganze Seite neu berechnen, v6.66). Nur als Home-Bildschirm-App; ohne Daten des Ziels keine Vorschau.
(2) ANKUNFT: `sanftRuhig(start,500)` startet die Blende erst, wenn drei Bilder hintereinander im normalen Takt kamen
(Abstand unter 40 ms), laengstens 500 ms - eine Blende, die beginnt, waehrend die Seite noch rechnet, ist vorbei, bevor das
naechste Bild steht (Vermutung zum Film, im Pruefstand nicht nachstellbar). Nach einem Wisch 0,8 statt 0,55 s
(SANFT_EIN_MS und die CSS-Regeln wisch-n/-v). Geprueft (`e/t108.py`, standalone nachgestellt, Touch per CDP): 60 / 150 /
20 px gezogen -> Decke und Kopfschicht 0,21 / 0,53 / 0,07 in der Zielfarbe; Abbruch -> 0 in 0,5 s; ganzer Wisch -> 0,61 ->
1; neue Seite blendet in 0,73 s in 20 Bildern; "Bewegung reduzieren" ebenso; Wisch-Regression `e/t82.py` ohne Fehler.
Nicht am iPhone geprueft.
v6.71 (Nutzer 13.11., zwei iPhone-Bilder "Region Dakar" 08:37 deutscher Zeit = 07:37 Ortszeit: "oben das Mondsymbol unter
der Temperatur, die Sonne ist schon da, unten in der Sonnenanzeige war auch schon Sonnenaufgang - irgendwas stimmt nicht").
Himmel und Sonnenkarte hatten RECHT (Aufgang 07:09, 28 min vorher); falsch war das Symbol: oben stand die MOSMIX-Zeile mit
Stempel 07:00 (Abzeichen "Prognose", "vor 37 Min") - vor Sonnenaufgang, Bright Sky gibt ihr "clear-night". Jetzt
`tagNachtJetzt(ic)`: fuer Kopf (`zustandZeigen`, nach allen anderen Schritten) und die Zelle "jetzt" der Stundenleiste
(Symbol und Klasse night) entscheidet der Sonnenstand JETZT am Ort (`isNight(Date.now())`), nicht der Stempel der Zeile -
-day/-night wird getauscht, das Wort bleibt ("Klar"). Geprueft (`e/t109.py`, Uhr per page.clock, Dakar echte Daten):
07:37 UTC Zeile 07:00 clear-night -> Kopf und "jetzt" clear-day; 06:50 UTC bleibt Nacht. Gleiches gilt abends (Zeile vor
Untergang, jetzt danach -> Mond). NEBENBEFUND im selben Bild, nicht geaendert: "Heute bisher ↓ 27,7" lag UEBER der grossen
Zahl 26,9 - "bisher" zaehlt nur Messungen (Dakar: SYNOP der Nacht), die grosse Zahl war die MOSMIX-Vorhersage (Messung
aelter als 90 min, v6.22).
v6.72 FUNKELN SICHTBAR (Nutzer 13.11.: "auch bei 100 % kaum Funkeln"): v6.69 liess die Helligkeit langsam (1,8-4,4 s je
Richtung) und gleichmaessig schwanken - auf einem 2-px-Stern kaum zu sehen; dazu stand der Zielwert als var() in @keyframes
(nicht jeder Safari kennt das - [Vermutung], am iPhone nicht nachgeprueft). Jetzt `hiFunkelAnim(n)` = Web-Animation je
Stern mit festen Werten (CSS-Keyframes und --hif/hifk0 entfernt): Folge aus dem eigenen Zufall des Sterns (data-h, gleich in
#hi und #hiK), 10-22 Stufen zu 0,2 s, jede Helligkeit haelt 1-3 Stufen, Helligkeit 1 - 0,92 x Staerke x v^1,6 (meist hell),
in jedem achten Wert ein Aufblitzen (voll hell, 1 + 0,6 x Staerke so gross). Funkelnd ist jetzt rund jeder dritte Stern
(q > 0,7, Deckkraft > 0,25; 393 pt ~77, Kopf ~20), Radius mindestens 1 px. Raster 0,2 s nach der Uhr (alle Stufen gleichzeitig).
Web-Animationen gelten auch bei "Bewegung reduzieren" (die CSS-Sperre greift dort nicht). Regler wirkt sofort (Animationen neu).
Gemessen (`e/t110.py`): 40 % Helligkeit 0,65-1,0, 100 % 0,09-1,0 mit Aufblitzen; Kopf und Himmel gleich; ohne GPU 45-47 %
gegen 37 % eines Kerns ohne Funkeln (mehr Sterne, Groesse mitanimiert) - am iPhone mit GPU deutlich weniger.
v6.73 (Nutzer 13.11., Bild Dakar v6.71: "wir haben die Sonne dick oben am Himmel - Geschmackssache, aber wir koennten die
kleine Sonne unten ausblenden"): in der Ansicht "Himmel" entfaellt das Symbol neben dem Wort, wenn die Sonne im Himmel steht
(Klasse hisonne = C.sonne > 0,3) und das Symbol clear-day oder partly-cloudy-day ist (`#condIc[data-ic]`, gesetzt in
zustandZeigen nach tagNachtJetzt). Mond, Wolken, Regen, Nebel bleiben; "Ohne Sonne" und die klassischen Ansichten zeigen es
wie bisher; das Wort schaltet per Tipp weiter die Bewegung der Symbole. Geprueft (`e/t111.py`, Dakar per page.clock).
v6.74 (Nutzer 13.11., Bild Norden 09:02 mit v6.73: "die Sterne - das ist mehr Blinken und kein Funkeln", "das Wind-Symbol
ist nicht deutlich genug", "lass das Sonnensymbol drin - sonst muessten wir sie alle raus machen oder keins"). (1) v6.73
ZURUECKGENOMMEN: das kleine Symbol neben dem Wort steht immer (auch die Sonne bei sichtbarer Sonne im Himmel). (2) FUNKELN
WEICH (`hiFunkelAnim`): statt Stufen (0,2 s) und Aufblitzen je Stern 8-14 zufaellige Helligkeiten (1 - 0,85 x Staerke x
v^1,4, meist hell), dazwischen 0,25-0,7 s sanft ueberblendet (ease-in-out), an hellen Stellen kaum groesser (bis 1 + 0,25 x
Staerke). Neuer Regler "Tempo" x0,5-x2,0 (`himmelFunkelTempo`, `HI_FK_TP_STD` 100) teilt die Dauern. Der Kompositor
arbeitet dabei in jedem Bild - im Pruefstand (ohne GPU) ~33 % eines Kerns, vergleichbar mit v6.72. (3) WINDSTRICHE: der
Verlauf (dWind, auch Nebelbaender) nimmt die Farben aus --wnd0/1/2; in den dunklen Ansichten (Himmel, dunkel) fast weiss
(#e4ecf6 -> #fff) statt graublau (#8aa2bd -> #6d88a8), Pustestriche 1,95 statt 1,7 breit. Helle Ansicht: Farben wie bisher.
Geprueft (`e/t112.py`): Kopf und Stundenleiste alt/neu (Bild), Funkeln 40/100 % und Tempo x2 weich, Kopf im Gleichtakt.
v6.75 (Nutzer 13.11.: "bei Einstellungen sollte der Fertig-Knopf unten immer zu sehen sein, nicht nur ganz unten, wenn man
hinscrollt"): `kzFixPruefen()` - solange Kacheln waehlen / Einstellungen offen sind (_kzEdit) und "Fertig" im Fuss (#kzFertig)
nicht im Bild ist, schwebt unten in der Mitte ein zweites "Fertig" (#kzFertigFix, im <body>; in #hero ginge position:fixed
nicht - dort gilt will-change:transform seit v6.66), blendet in 0,2 s ein/aus, tut dasselbe wie der Knopf im Fuss. Geprueft
am Scroll-Ereignis (rAF), bei kzEditSetzen und am Zahnrad im Fuss; der Aussentipp-Schliesser kennt den Knopf. Hell: dunkler
Knopf, dunkle Ansichten: heller. Geprueft (`e/t113.py`, Himmel und hell): offen -> schwebt, Fuss im Bild -> weg, hoch -> wieder
da, Tipp -> Bearbeiten zu.
v6.76 (Nutzer 13.11., zwei iPhone-Bilder Buenos Aires v6.75: "Fertig fest als Sockel waere besser als der uebergeblendete
Knopf"): statt des schwebenden Knopfs (v6.75) eine feste Leiste ueber die ganze Breite am unteren Rand (#kzSockel, im
<body>, Polster + safe-area unten), solange Kacheln waehlen / Einstellungen offen sind; darin "Fertig" (breit, hoechstens
440 px). Der Knopf im Fuss entfaellt dann (html.kzsockel #kzFertig), der Body bekommt unten 76 px + safe-area Platz. Hell
weisse Leiste mit dunklem Knopf, dunkel/Himmel Glas mit hellem Knopf. Einblenden 0,22 s von unten. Geprueft (`e/t114.py`,
`e/t115.py`). Frage des Nutzers "Was macht der Einstellungen-Knopf da unten?" beantwortet (klappt den Einstellungsblock auf/zu;
im Kachel-Bearbeiten der Weg zu den Einstellungen); ob er bleibt, steht aus.
v6.77 (Nutzer 13.11., Bild Buenos Aires v6.76: "Einstellungen-Knopf weg machen" und "wenn wir bei Einstellungen sind,
sollte man unten am Ende enden und nicht im Wetter weiter nach unten scrollen"): (1) der Knopf "Einstellungen" im Fuss des
Bearbeitens (#kzZahn) ist entfernt - Kacheln waehlen und Einstellungen sind zwei Punkte im Menue am Zahnrad oben. (2) solange
Kacheln waehlen / Einstellungen offen sind (html.kzsockel), haben #content und der Quellenfuss Hoehe 0 (overflow hidden,
unsichtbar) und der Hinweis #heat (Frost/Hitze, liegt in #hero) ist aus - die Seite endet unter dem Fuss des Bearbeitens,
ueber dem Sockel. NICHT display:none: ein verstecktes Canvas waere 0 px breit (siehe "Die Falle"); geprueft: Breiten der
Diagramme vor und nach dem Schliessen gleich (`e/t116.py`, Himmel und hell; Seite 7855 -> 2898 px, nach Fertig wieder 7855).
v6.78 (Nutzer 13.11., Bild v6.77: "das Ziehen und Entfernen muss oben bei den Kacheln stehen"): der Hinweis "ziehen zum
Sortieren · ⊖ entfernt" steht direkt unter den Kacheln in eigenem Element #kzHint (zwischen #kz und #kzPool), nicht mehr im
Fuss unter den Einstellungen; der Fuss ist im Bearbeiten leer (Fertig im Sockel, v6.76). Der Aussentipp-Schliesser nimmt als
Unterkante das unterste sichtbare Teil (kz, kzHint, kzPool, kzReg, kzFoot); owZone kennt #kzHint. Im Himmel weiss wie der Fuss.
Geprueft (`e/t118.py`, Himmel und hell).
v6.79 (Nutzer 13.11., Bild 16-Tage-Liste Buenos Aires: "das Blau vom Regen hat teilweise nicht genug Kontrast"): in den
dunklen Ansichten stand dasselbe Blau wie hell (#2f86cf, Menge #3a7bd5) auf blauem/violettem Glas - um 2 : 1, in den blassen
Tagen 8-16 (Deckkraft .58) weniger. Jetzt Regenwahrscheinlichkeit, Menge und Balken in der 16-Tage-Liste UND die Zahl in der
Stundenleiste (`.col .pp`, gleiches Problem) hellblau: Himmel #b8dcff (Balken #a6d2ff), dunkel #9fd0ff (#8cc4ff); der kleine
Tropfen (`dropMini`) folgt der Schrift (currentColor - hell unveraendert #2f86cf). Blasse Tage im Dunklen .68 statt .58.
Geprueft (`e/t119.py`, eingespielte 16 Tage, alt/neu/dunkel).
v6.80 (Nutzer 13.11., zwei Bilder Buenos Aires v6.79: "kein Regenradar fuer Buenos Aires und bei der Landkarte kann man
den Text unten nicht lesen"): (1) Bright Sky antwortet ausserhalb des DWD-Radars mit HTTP 404 "lat/lon lies outside the radar
data range" (geprueft: Buenos Aires, Barcelona, auch PARIS; Wettenberg 200). Bis v6.79 stand dann eine leere graue Karte mit
"Radar nicht erreichbar (HTTP 404)". Jetzt `RK.aussen` (404 im Fehlertext), Klasse `rk-aussen` an #radarSec blendet Karte,
Schieber und Legende aus, `#rkNote` sagt in 14 px `RK_AUSSEN_TXT` ("Kein Regenradar fuer diesen Ort - das DWD-Radar reicht nur
ueber Deutschland und die Grenzgebiete. Die Wolkenkarte ... gibt es ueberall."); kein neuer Abruf fuer 5 min. Andere Fehler
(Netz, Zeitueberschreitung) wie bisher "Radar nicht erreichbar". Ein weltweites Radar gibt es in der App NICHT. (2) Beschriftung
der Wolkenregler (`.wolkctl`, "sichtbar ab / voll deckend ab") war fest #5b6879 - auf dunklem Glas unlesbar; jetzt --muted /
Zahl --ink in den dunklen Ansichten. Dazu war die gewaehlte Stufe (Schleier / Normal / Nur dicht, `.wpre.on`) im Dunklen nicht
markiert (`html.dunkel .wpre` schlug `.wpre.on`). Geprueft (`e/t120.py`, `e/t121.py`; im Pruefstand macht netz2 aus einem 404
einen Netzfehler - der Test spielt die echte 404-Antwort per eigener Route ein): Himmel / dunkel / hell, Wettenberg unveraendert.
v6.81 KONTRAST DER WETTERSYMBOLE (Nutzer 13.11., Bild Norden v6.79: "die Wolken in der stuendlichen Anzeige haben nicht
genuegend Kontrast - generell ueberall kontrollieren, Tag, Nacht, Wetterlagen"). GEMESSEN (`e/t122.py`: alle 12 Symbole als
Prognose-Zelle Tag/Nacht, Messzelle, Zelle "jetzt", 16-Tage-Liste nah/fern; Ansicht Himmel in 10 Lagen, dunkel, hell; je
Symbol Median-Kontrast der Symbolpixel gegen die Zelle, oberer Teil / unterer Teil = Niederschlag; `e/t122a.py` fasst
zusammen). Im Nutzerbild hatte die Wolke (172,193,224) auf (72,121,190): weiss mit 55 % Deckung - Ursache
`.col.fc .ic{opacity:.6}` (Prognose-Stunden gedimmt). Himmel vorher: Prognose-Wolken 2,2-2,4 : 1, Regenstriche (#3f8bd6
auf blauem Glas) 1,1-1,3, Schnee 1,4-1,8, Gewitterwolke 1,4-1,7. JETZT nur in den dunklen Ansichten (html.dunkel = Himmel und
dunkel): Prognose-Symbole voll deckend (Prognose erkennt man an der schraegen, blassen Uhrzeit und den gedimmten Werten),
Farben ueber CSS-Variablen in `iconTeile` (style= statt Attribut; Rueckfall = alte Farbe): Regen/Schneeregen `--icRe`
#c4e2ff, Flocken `--icSn` #eef7ff, Hagel `--icHa`/`--icHs`, Gewitterwolke `--icG0`/`--icG1` #e6eaf0 -> #b0bac8, Rand der Sonne
`--icS2` #ffbd38. Danach im Himmel: Wolken 3,3-3,9, Regenstriche 2,9-3,0 (in der Liste bei 26 px 2,2 - duenne Striche),
Schnee/Hagel 3,1-3,3, Sonne 2,6-2,9 und Gewitter 2,6 (Gelb bzw. Grau auf Blau - Farbkontrast hoch, Helligkeitskontrast
knapp). Dunkel: alles ueber 4. HELL UNVERAENDERT: weisse Wolken auf weisser Karte 1,1-1,6 : 1 - die Zeichnung (v4.08) lebt
dort vom Schatten; eine Kontur waere ein Gestaltungswechsel, dem Nutzer angeboten. 16-Tage-Liste ab Tag 8 bleibt gedimmt
(Absicht, v5.19). Bild alt/neu: `e/symbole_alt_neu.png` (wolkig, Nacht, bedeckt).
v6.82 (Nutzer 13.11.: "wenn nichts gemessen ist, lass die Zeile wegfallen und pruefe, ob wir woanders Daten herbekommen"):
ohne Messung heute (`d.hiMeas`/`d.loMeas` beide null) entfaellt "Heute bisher ↓ –° ↑ –°", ohne Wert von gestern (`dT`) die
Zeile "keine Vergleichsdaten von gestern" (style.display in paintHero). QUELLEN AUSSERHALB DES DWD (geprueft 13.11.): Bright
Sky `current_weather` liefert fuer Buenos Aires, Barcelona, Paris, New York, Dakar, Luxor, Tokio, Ayia Napa 404 - nur
MOSMIX-Vorhersage. aviationweather.gov (NOAA, METAR weltweit, auch `stationinfo?bbox=`) hat KEINEN CORS-Kopf - im Browser
nicht nutzbar. Iowa Environmental Mesonet (IEM, Iowa State University) hat CORS `*` und METAR weltweit:
`mesonet.agron.iastate.edu/api/1/currents.json?station=SABE` (letzte Meldung, `max_tmpf`/`min_tmpf` des Ortstags, Grad
Fahrenheit), `.../obhistory.json?station=SABE&network=AR__ASOS` (Meldungen des Tages), Stationsliste je Land
`.../geojson/network/AR__ASOS.geojson` (Netz = Laendercode + "__ASOS", USA je Bundesstaat). Geprueft: SABE, LEBL, LFPG,
GOOY, HELX, RJTT, LCLK frisch (09:00Z); KJFK so nicht (US-Kennung ohne K). METAR = Flughafen, meist stuendlich, GANZE Grad.
Nicht eingebaut - Entscheidung des Nutzers steht aus (fehlt: naechste Station zum Ort, z. B. feste Stationsliste im Repo).
v6.83 FLUGHAFEN-MESSUNG AUSSERHALB DES DWD-GEBIETS (Nutzer 13.11. auf den Vorschlag aus v6.82: "Mach es so"). Hat Bright
Sky keine Messung juenger als MESS_VOR_MIN (90 min) - im Ausland nur MOSMIX, z. B. Buenos Aires, Dakar, New York; auch wenn
eine SYNOP-Station dort nachts zuletzt gemeldet hat (Barcelona, Larnaka) -, holt `load()` die naechste METAR-Station vom Iowa
Environmental Mesonet (`metarLaden`, Modul `METAR` vor `render`): Station aus `metar-stationen.json` (5584 METAR/ASOS-Stationen,
die in 3 Tagen gemeldet haben, 228 KB / 100 KB gzip, gebaut von `tools/metar_stationen.py` aus IEM currents.json
networkclass=ASOS - von Hand neu bauen), hoechstens `METAR_KM` 40 km; dann obhistory.json fuer Ortstag heute und gestern (IEM
speichert 10 min, App ebenso). `metarPunkt` macht daraus Zeilen im Bright-Sky-Format (_fc:false, _metar:true): Grad F -> C
auf 0,1, Knoten -> km/h, Meilen -> m, Druck mslp sonst QNH, Bedeckung aus skyc (FEW 19 / SCT 44 / BKN 75 / OVC 100 %, CAVOK
0), Symbol und condition aus wxcodes (TS, GR/GS, FZRA/PL/RASN, SN, RA/DZ, FG ohne MI/BC/PR), sonst Bedeckung (< 25 klar,
< 80 teils, sonst bewoelkt; wie Bright Sky). `render()`: ist keine DWD-Messung frisch, nimmt `metarJetzt()` die juengste
Meldung (<= 90 min) als `_kopfMess` -> Kopf (Temperatur, Symbol, Wort, Gefuehlt, Wind fuer Kacheln, Himmel), Zelle "jetzt",
"Heute bisher" (Meldungen von heute), "Vergleich zu gestern" (`valueAt` 24 h zurueck), Luftdrucktrend. Abzeichen "Live ·
Flughafen", Stationszeile "Flughafen <Name> (<ICAO>) · 4,8 km". GANZE GRAD: ausserhalb der USA meldet METAR ganze Grad - ohne
T-Gruppe und bei ganzzahligem Wert (`_ganz`) stehen Temperatur, Heute bisher, Gefuehlt und Zelle "jetzt" ohne Nachkommastelle
("23 °C" statt "23,0"); US-Stationen haben Zehntel (T-Gruppe) und bleiben bei einer Stelle. Stundenleiste (ausser "jetzt") und
Temperaturverlauf bleiben MOSMIX. Kein Vorabruf fuer den Wisch-Nachbarn: nach einem Wisch in eine Stadt ohne DWD-Messung kann
oben kurz "Prognose" stehen, bis die Meldung da ist (`sanftAuf("metar")` haelt die Blende hoechstens SANFT_MAX). Quellvermerk
im Fuss, LIZENZEN.md (IEM: public domain, Nennung erwuenscht - gelesen 13.11.). Geprueft (`e/t124.py`, echte Daten 13.11.):
Buenos Aires SABE 4,8 km "23 °C Klar, Heute bisher 23/24, wie gestern"; Dakar GOOY 7,7 km 29 °C; New York JRB (Heliport Wall
Street) 1,3 km 7,8 °C Regen; Barcelona LEBL 13,6 km; Nissi Beach -> Larnaca LCLK 34,7 km; Wettenberg unveraendert (kein Abruf).
Pruefstand: `netz2.ALLE` braucht "iastate.edu". Nicht am iPhone geprueft.
v6.84 (Nutzer 13.11., Bilder Luxor und Norden: "wenn es fuer stuendlich international keine Sonnenminuten oder Wind gibt,
diesen Container kleiner machen"; "beim Temperaturverlauf einen Button fuer 7 Tage oben rechts"; "den aktuellen Tag den
Hintergrund etwas einfaerben und einen Knopf fuer wieder aktuelle Ansicht"). (1) STUNDENLEISTE: `renderStrip` merkt, ob
IRGENDEINE Zelle Regenwahrscheinlichkeit (`_hatPP`), Sonnenminuten (`_hatSS`) oder Boeen (`_hatBo`) hat, und setzt am
#strip `ohne-pp` / `ohne-ss` / `ohne-bo` - die leeren Zeilen fallen weg (Luxor 164 -> 111 px Zellhoehe). Innerhalb der Leiste
bleiben die Plaetze fest (v3.03). Folge: in Wettenberg faellt die %-Zeile weg, solange keine Stunde >= 20 % hat (7 px).
(2) TEMPERATURVERLAUF: links der Knopf "Jetzt" (Pfeil + Wort, `#chartZoom`, `recenterChart`) - sichtbar, sobald die Ansicht
nicht der Standard ist (anderer Zoom ODER mehr als 3 h von jetzt verschoben; `chartZoomPille` laeuft jetzt auch beim
Verschieben ueber `updateChartJump`); bis v6.83 stand dort die Spanne "7 Tage" + Pfeil und las sich wie eine Beschriftung.
Rechts der Knopf "7 Tage" (`#chart7`, `chart7Tage` = chartZoom(168) um jetzt), sichtbar, solange nicht 7 Tage zu sehen sind.
Das Wort "jetzt" an der Linie entfaellt, wenn es unter einen der Knoepfe fiele. (3) HEUTE: Hintergrund des heutigen Tags
(Mitternacht bis Mitternacht, Grenzen wie die Tageslinien) `CO.heute` - dunkel/Himmel 9 % Weiss, hell 12 % Gelb
(`CHART_HEUTE_A`, MEINE Wahl), Wochentag darunter fett in Schriftfarbe. Geprueft (`e/t125.py`: Luxor Himmel, Wettenberg Himmel
und hell): Knoepfe 48 h -> 7 Tage -> Jetzt -> 6 h verschoben -> Jetzt. Nicht am iPhone geprueft.
v6.85 KNOEPFE IM TEMPERATURVERLAUF NEU GEORDNET (Nutzer 13.11.: "7 Tage und Jetzt beide oben rechts, den Platz rechts
weg nehmen, der leer ist, und links lieber die Tage einblenden - ueberlegen, welche Logik und Steuerung Sinn macht"). ZWEI
Fragen, zwei Knoepfe, beide oben rechts in `#chartKn`: WIE VIEL = `#chartSp`, nennt das Ziel ("7 Tage" mit Lupe minus, in der
weiten Ansicht ab 100 h "2 Tage" mit Lupe plus; `chartSpanneWahl(h)` setzt Spanne UND natuerliche Lage). WO = "Jetzt"
(`#chartZoom`), nur sichtbar, wenn die Kurve von ihrer natuerlichen Lage weggeschoben ist (`chartWeg`: mehr als
max(3 h, 6 % der Breite)), fuehrt dorthin zurueck und LAESST den Zoom (v6.84 setzte auf 2 Tage zurueck). NATUERLICHE LAGE
(`chartNatur`): bis 60 h jetzt in der Mitte (Cursor auf jetzt, wie bisher); darueber das Ende der Vorhersage am rechten Rand
(`CHART_RAND_R` 6 px) - kein leerer Platz rechts, links dafuer mehr vergangene Tage (7 Tage in Wettenberg: So-Sa, jetzt bei
76 %; vorher jetzt bei 62 % und rechts 12 % leer). Jetzt nie naeher als 15 % am linken Rand. Zusammenziehen auf mehr als
60 h laesst das Ende ebenfalls am rechten Rand (vorher 88 %). Nach rechts schieben geht weiter wie bisher (bis das Ende
unter dem Cursor steht - der Wert der letzten Stunden ist sonst nicht ablesbar), dann erscheint "Jetzt". `drawChart` haelt
die natuerliche Lage, wenn die Kurve dort stand (neue Daten, nachgeladene 30 Tage); sonst wie bisher die Stelle.
DOPPELTIPP: erst zurueck zu jetzt, steht es schon dort, zurueck auf 2 Tage. VERWORFEN: Umschalter "2 Tage | 7 Tage" (zeigt
den Zustand, waere klarer) - neben "Jetzt" 24 px zu breit, er deckte bei 393 pt den Wert des Cursors. PLATZ (`chartKnMessen`,
bei jeder Aenderung der Knoepfe): stoesst die Gruppe an den Wert des Cursors (Mitte + 34 px), faellt zuerst die Lupe weg
(`eng1`, 393 pt mit "Jetzt"), dann das Wort "Jetzt" (`eng2`, 320 pt - nur das Zeichen). Das Wort "jetzt" an der Linie entfaellt
unter den Knoepfen (`_chartKnL`). Geprueft (`e/t126.py`: Himmel 393/320, hell; 7 Tage, -30 h, Jetzt, Zusammenziehen auf
400 h, +60 h, Doppeltipp zweimal, -8 h, Knopf): Ende 6 px vom Rand, Jetzt erscheint/verschwindet wie beschrieben, Abstand zum
Cursorwert 17-67 px. Luxor im Pruefstand ohne aeltere Werte (Open-Meteo gesperrt): Daten kuerzer als 7 Tage -> der Anfang
steht in der Mitte, rechts bleiben 80 px - mit den 30 Tagen (Open-Meteo) am Geraet nicht. Nicht am iPhone geprueft.
v6.86 STUFENSCHALTER UND CURSOR AUF JETZT (Nutzer 13.11., zwei iPhone-Bilder New York v6.85: "wenn man auf Jetzt drueckt,
muesste der Punkt mit dem weissen Rand auch auf jetzt springen"; "in der Standardstellung steht 7 Tage, auf 7 Tage steht
2 Tage - das ist das Ziel, man koennte aber denken, es ist die aktuelle Anzeige"; "Plus und Minus sind nicht schlecht - die
aktuelle Anzahl Tage einblenden wie frueher"). (1) STUFENSCHALTER `#chartSp`: Lupe minus (`#chartSpM`, mehr Tage) | aktuelle
Spanne (`#chartSpT`, `chartSpanne`, jetzt auch "1 Tag") | Lupe plus (`#chartSpP`, weniger Tage); Stufen `CHART_STUFEN` 12 h,
1, 2, 7, 14, 30 Tage (`chartStufe(r)`), am Ende gesperrt (blass). Zusammenziehen bleibt stufenlos, die Mitte nennt jede
Spanne ("4 Tage"). Aus der natuerlichen Lage fuehrt eine Stufe in die natuerliche Lage der neuen Spanne; ist die Kurve
verschoben, wird um den Cursor gezoomt (er bleibt auf seiner Zeit). (2) CURSOR beweglich: `chartCurF` = Anteil der Breite
(bis v6.85 fest 0,5). In der natuerlichen Lage steht er genau auf jetzt (`chartNaturF`: 2 Tage 50 %, 7 Tage 76 %, 14 Tage 87 %,
30 Tage 93 %); beim Schieben bleibt er an seiner Stelle auf dem Bildschirm, beim Zusammenziehen auch. "Jetzt" und der
Doppeltipp fuehren Kurve UND Cursor zurueck (`animateScrollTo(ziel,fZ)` blendet beides in 0,34 s). "Jetzt" erscheint, wenn
Kurve ODER Cursor von der natuerlichen Lage weg sind (`chartWeg`: Kurve > max(3 h, 6 %), Cursor > 4 % der Breite). Der
Cursorkasten (`.chart-cursor`) bekommt `left` in px (`g.offL` = Lage der Kurve in der Zeile + Breite x chartCurF); Wert und
Uhrzeit bleiben in der Karte (`updateCursor` verschiebt sie am Rand, gemessen nur in den aeusseren 85 px). (3) KNOEPFE in
einer eigenen Leiste UEBER der Kurve (`.chart-kn`, 26 px): rechts der Stufenschalter, links davon "Jetzt" - auf der Kurve
haetten sie den Cursor bei 76-93 % verdeckt. Damit entfallen `chartKnMessen`, `_chartKnL`, `eng1/eng2`; das Wort "jetzt" an der
Linie steht wieder immer (am Rand der Kurve hineingerueckt, vorher abgeschnitten "jet"). Die Karte ist 26 px hoeher.
Geprueft (`e/t127.py`: Himmel 393/320 pt, hell; Start, minus, -40 h, Jetzt, minus 14 / 30 (minus gesperrt), plus, -72 h,
plus verschoben, Doppeltipp zweimal, plus bis 12 h (plus gesperrt), Zusammenziehen auf 100 h): Cursor in natuerlicher Lage
0 min neben jetzt, Ende 6 px vom Rand, Pillen mindestens 11 px vom Kartenrand. Nicht am iPhone geprueft.
v6.87 (Nutzer 13.11.: "die 7-Tage-Einstellung als Standard beim Temperaturverlauf"): `CHART_VIEW_H` 168 statt 48 - Start,
"zurueck auf Standard" (Doppeltipp-Stufe 2) und load() ohne Beruehrung zeigen 7 Tage, Ende am rechten Rand, Cursor auf
jetzt (77 %). Damit links keine Luecke bleibt, laedt `chartHistLaden` die 30 Tage jetzt schon beim Start, sobald die Spanne
ueber 60 h liegt (vorher erst nach Beruehrung) - ein Abruf je Seitenaufruf, ~445 KB roh (Bright Sky). Geprueft (`e/t128.py`).
v6.88 (Nutzer 13.11.: "nur plus und minus mit einem Kreis drum, nicht die Lupe"): Stufenschalter im Temperaturverlauf
mit Kreis + Minus/Plus (SVG 15 px = Schrifthoehe, Kreis r 10,5, Strich 2,4) statt Lupen (15 px).
v6.89 (Nutzer 13.11.: "Kontrast Kachel/Container zum Hintergrund manchmal fast null - minimal hoeher und etwas plastisch,
bei allen Wetterlagen"): `hiGlasZiel` am Tag 1,12 : 1 dunkler als der mittlere Himmel (v6.43: 1,0), nachts unveraendert.
Karten und Kacheln oben (`.kz .ki`) im Himmel plastisch: Lichtkante oben (inset 1px weiss .2), Schattenkante unten
(inset -1px .18), weicher Schatten 0 3px 10px, dazu ein Verlauf oben hell -> unten minimal dunkler (background-image;
`.kz .ki` darum background-color). Geprueft (`e/t130.py`): klar, meist, bedeckt, Regen, Nacht, Abend.
v6.90 (Nutzer 13.11., Bild Erlental 14:23: "zweimal Frostwarnung", "die Frostwarnung oben macht das schoene Bild kaputt",
"die Sonne koennte je nach Uhrzeit von links nach rechts wandern"): (1) Steht eine DWD-Warnung zu Frost/Glaette/Glatteis
(`renderAlerts` setzt `html.warnfrost`), entfaellt der eigene Hinweis "Frost moeglich" (#heat.cold). (2) Warnkarte im Himmel
ruhiger: Rand 1 px (75 %), Balken 4 statt 7 px, kein farbiger Schein, Lichtkante + weicher Schatten wie die Karten (v6.89).
(3) `hiSonneX()`: Sonne nach dem Tagesanteil (Aufgang 12 %, Untergang 88 % der Kopfbreite, 2-%-Schritte, sunMoment); die
Klemme zwischen "Live" und Datum (v6.37) ist weg. Geprueft (`e/t131.py`): 9 / 12:30 / 16 Uhr -> 24 / 52 / 82 %, mit Warnung.
v6.91 (Nutzer 13.11. 14:34, Bild Erlental: in der Stundenleiste fehlten bei "13 Uhr" die Sonnenminuten): die Zelle T
nimmt die Sonne aus der Zeile T+1 (v4.29) und mischt Messung und Vorhersage nicht - die 14:00-Zeile war noch MOSMIX, die
Messung 14:00 stand nur oben (Live, `_kopfMess`). Jetzt nimmt die gemessene Zelle dann `sunshine` bzw. `_ss60` dieser
Live-Messung, wenn ihr Stempel genau T+1 ist. Nur Syntax und Laden ohne Fehler geprueft (Fall im Pruefstand nicht nachgestellt).
v6.92 (Nutzer 13.11., Bild Tokio 00:00): (1) TIEFE NACHT dunkler - in `hiFarben` ab Sonnenhoehe -10 Grad (voll ab -18)
Verlauf oben 50 % / unten 42 % Richtung (3,5,18) / (12,15,40), mal (1 - Grauanteil): klare Nacht dunkler, Sterne treten heraus,
bedeckt unveraendert. (2) Funkeln Voreinstellung 50 % (`HI_FK_STD`, Nutzerwahl). (3) "Fertig" nach Einstellungen / Kacheln
waehlen springt zurueck an die Scrollstelle, an der das Zahnrad-Menue geoeffnet wurde (`_kzScrollVor`). Geprueft (Playwright).
v6.93 MOND IM HIMMEL (Nutzer 13.11., Foto Mondsichel: "einblenden, wenn es klar oder teilweise bewoelkt ist - auch tagsueber,
wenn er weit genug weg ist von der Sonne"): `hiMond(L,B)` (altaz Mond/Sonne, moonInfo) -> Ebene `.hiMo` in jeder Szene unter den
Wolken. Ueber dem Horizont, nicht bei Regen/Nebel, Wolken blenden aus (1 - hiSm(.6,.92,N)); nachts voll (Sonne unter -8 Grad), am
Tag hoechstens 55 % und nur ab 35 Grad Abstand zur Sonne (voll ab 60) und ab 15 % beleuchtet (voll ab 40). Waagrecht nach Azimut
(O links 12 %, W rechts 88 %), mindestens 3,2 Sonnenradien neben der Sonne, Hoehe kb + 1,1 sr, Radius 0,75 sr. `hiMondSvg`: nur die
beleuchtete Seite (Maske = Gegenstueck der Schattenmaske von moonSvg), Drehung mondHellDreh, weicher Schein. Im Szenenschluessel
(`HI.M.k`). Liegt bei Warnkarten wie die Sonne hinter der ersten Karte. Schwellen MEINE Wahl. Geprueft 13.11. 17:00 (Sichel 17 %),
20.11. 21:00 (82 %), 20.11. 15:00 (Tag, blass).
v6.94 (Nutzer 13.11.: "Warnungen mit einem X wegdruecken"): jede echte Warnkarte hat rechts ein x (`.alx`, 32 px
Tippflaeche). Weggedrueckt bleibt sie aus bis zu ihrem Ende (`expires`, ohne Ende 24 h), Speicher `warnWeg` {Schluessel:
Ablauf}, Schluessel = Ereignis|Stufe|Beginn - wird die Warnung hochgestuft oder beginnt neu, erscheint sie wieder.
Testkarten (`?warntest`) ohne x. Geprueft (Playwright): x blendet aus, Neuzeichnen laesst sie weg.
v6.95 (Nutzer: "beim naechsten Oeffnen der App wieder anzeigen"): das x aus v6.94 gilt nur noch bis zum naechsten
Oeffnen - Merker im Speicher der Seite (`_warnWeg`), geleert beim Neuladen oder bei Rueckkehr nach >= 5 min im Hintergrund
(visibilitychange, `renderAlerts(_warnLetzt)`). Alter Eintrag `warnWeg` wird geloescht. Kuerzere Pausen (App kurz
gewechselt) lassen die Warnung weg - 5 min ist MEINE Wahl.
v6.96 FUNKELN IN ZWEI ARTEN (Nutzer 13.11.: "nur die kleinen ein- und ausblenden, bei 100 % ganz an und aus - Funkeln,
kein Blinken"): `hiSterne` markiert `data-k`: "g" = grosse Sterne (q > 0,8, 393 pt ~64) flackern schnell und leicht
(0,08-0,22 s je Schritt, Tiefe bis 50 % x Regler "Grosse Sterne" `himmelFlackern`, `HI_FL_STD` 40); "k" = jeder fuenfte kleine
Stern (~38) bleibt 2-7 s voll, sinkt in 0,8-2,4 s weich ab (Tiefe = Regler "Kleine Sterne", Schluessel weiter `himmelFunkeln`,
100 % = ganz weg), haelt 0,2-1 s, taucht ebenso weich wieder auf; eigener Takt je Stern, kein Groessenwechsel mehr. Tempo
teilt beide. Regler `hiRegFl` in der kzRegler-Liste. Geprueft (Playwright, ?himmel=nacht, 100/40 %): kleine bis 0,02, grosse
nicht unter 0,80. Werte MEINE Wahl. Nicht am iPhone geprueft.
v6.97 (Nutzer: "bei kleinen Sternen bei 0 und 100 % keinen Unterschied"): die blendenden kleinen Sterne waren 0,6 px
und oft blass (Deckkraft al) - ihr Verschwinden fiel nicht auf. Jetzt Radius 1,1 px, Deckkraft mindestens 0,75, jeder
vierte statt fuenfte kleine Stern (393 pt ~54).
v6.98 (Nutzer, Bild der Einstellungen: "als Standardeinstellung verwenden"): Sterne Voreinstellung Kleine Sterne 100 %
(`HI_FK_STD`), Grosse Sterne 40 % (unveraendert), Funkel-Tempo x1,5 (`HI_FK_TP_STD` 150). Wolken x2,0 und "Mit Sonne" waren
schon Voreinstellung. Gespeicherte Werte bleiben.
v6.99 (Nutzer, Bild Dakar 21:05: "wenn der Mond bald untergeht, weiter rechts und tiefer"): `hiMond` waagrecht 6-94 % statt
12-88 % der Kopfbreite (Osten links, Westen rechts), senkrecht tiefer, je tiefer er steht: y = kb + sr x (1,1 + 0,7 x (1 -
hiSm(2,35,Hoehe))) - ab 35 Grad wie bisher, am Horizont 0,7 Sonnenradien (~17 px) tiefer - mehr ueberdeckt die grosse Temperatur; im Westen tief zusaetzlich bis 10 % weiter rechts (neben das Grad-Zeichen). Werte MEINE Wahl.
v7.00 SUEDHALBKUGEL (Nutzer 13.11., Bilder Kapstadt/Luanda: "Norden in die Mitte?", "Mond nahe am Aequator von unten
angestrahlt?"): (1) PANORAMA: bei Breite < 0 Achse um 180 Grad verschoben (`PL_SH`, `PLS(az)`, `XS` = Achse im verschobenen
Raum, `X` = rohes Azimut), Mitte NORDEN, Westen links, Osten rechts; Kompass-Strich und -Pfeil ebenso. Himmelskarte/Blick
unveraendert. (2) HIMMEL: Mond (`hiMond`) nach verschobenem Azimut, tief im Westen nach LINKS geschoben; Sonne (`hiSonneX`,
`hiSued()`) laeuft rechts -> links. Vorher sprang der Mond auf der Suedhalbkugel beim Durchgang durch Norden vom linken an den
rechten Rand. (3) `mondHellDreh`: unter dem Horizont die Lage beim naechstgelegenen Unter-/Aufgang (Suche +-15 h, 10 min)
statt der Grundzeichnung (die war der Blick der Nordhalbkugel). Geprueft gegen PyEphem: Kapstadt 13.11. 20:10 Mond 36,1 Grad
260 Grad, Saturn 47,9/39; Luanda 22:08 (Mond unter) helle Seite -168 Grad vom Zenit (PyEphem -165). Wettenberg unveraendert.
v7.01 (Nutzer, Bild Bearbeiten: "kann den Mond nicht hinter den Wind setzen" + "Kachel auf eine andere: diese nach rechts,
die anderen verschieben"): `kzVerschieben` - auf eine Kachel fallen lassen FUEGT EIN (folgende ruecken bis zur ersten Luecke
nach rechts, die Luecke wird verbraucht) statt zu tauschen (v5.32). Breite Kacheln (Mond) zaehlen zwei Zellen: am alten Platz
bleiben zwei Luecken, am neuen wird eine folgende Luecke mit verbraucht - vorher blieb neben dem Mond eine Geisterluecke stehen
bzw. er rutschte in die naechste Reihe. Geprueft mit Node an drei Faellen; nicht am iPhone.
v7.02 (Nutzer, Bild Kapstadt 18:12: "Mond 50 % groesser oder ein Regler 0-100 %"): Regler Einstellungen > Himmel > Mond >
"Groesser" 0-100 % (`himmelMondGr`, `hiMondGr`, `HI_MO_STD` 50 = Voreinstellung), Radius = 0,75 sr x (1 + Wert/100), Radius im
Szenenschluessel. Geprueft: 54 -> 72 px bei 50 -> 100 %. Frage Suedhalbkugel beantwortet: Blick nach Norden, Osten (Aufgang)
rechts, Westen (Untergang) links - so seit v7.00.
v7.03 (Nutzer, Bild New York 07:56: Kachel Mond "↓ 20:46 · ↑ 12:01" - der Untergang war von GESTERN Abend): `moonPhys`
sucht ab Mitternacht des GERAETS (Berlin = NY 18 Uhr am Vortag). Die Kachel nimmt jetzt `mondNaechste(jetzt)`: naechster
Aufgang und naechster Untergang ab jetzt, zeitlich sortiert. Geprueft NY 15.11. 07:56: "↑ 12:01 · ↓ 21:49". Uhrzeiten in Ortszeit
(Nutzer: so lassen). Die Mondkarte unten (moonPhys) unveraendert.
v7.04 (Nutzer, Erlental 15.11. 17:54: "bewoelkt, aber Sterne"): Station meldete 88 %, die Wolkentextur liess 12 % Luecken
mit Sternen. Sterne jetzt x (1 - hiSm(.5,.85,N)) - ab 85 % Bedeckung keine.
v7.05 (Nutzer 17.11.: "auf die Pille mit dem Ortsnamen druecken -> Fenster nur mit den Orten, einhaendig"): #ortPkt
ist antippbar, solange sichtbar (pointerEvents nur bei Deckkraft > .3, nicht beim Ziehen), nach Ankunft 2,5 statt 1,3-1,7 s.
Tipp -> `ortWahlZeigen()`: Fenster #ortWahl (loc-ovl, UNTEN ausgerichtet fuer den Daumen), Liste owListe(), aktueller Ort
mit gruenem Punkt, Tipp -> ortGehen. Geprueft (Playwright): 3 Orte, Wechsel nach Norden.
v7.06 OPEN-METEO-TAGESLIMIT (Nutzer 18.11.: Wolkenkarte "Tageslimit erreicht", 10 Orte): Open-Meteo zaehlt je Punkt einer
Mehrorts-Abfrage. (1) Wolkenkarte 6x6 = 36 statt 100 Punkte (`WOLK` nx/ny, bikubisch hochgerechnet wie bisher), (2) nur in der
Ansicht "Wolken" geladen (`wolkenLaden()`, auch beim Umschalten in `karteModusSetzen`), (3) 60 statt 30 min frisch, Schluessel
`wolkCache7`. (4) Nachbar-Vorabruf (`vorabHolen(p,1)`) ohne Open-Meteo (Stundenregen, 16 Tage); der Vorabruf beim Ziehen holt
sie weiter. RASEN: Open-Meteo-Antworten im Geraet je Ort (`rzOmCache`, Stunden 2 h, Tagesmittel 6 h, je Art hoechstens 3 Orte) -
vorher holte jedes Neuladen beide neu; Klima-Archiv je Ort (`rzKlima_<lat>_<lon>`, 0,1 Grad) und nach Fehler 6 h Pause
(`rzKlimaFehl`) - im Pruefstand kam bei jedem Laden 429 und es wurde jedesmal neu versucht. Den Heimatort-Gedanken (Rasen nur an
einem Ort) nicht gebaut: es gibt keinen gespeicherten Rasen-Ort; der Zwischenspeicher deckt das Neuladen ab.
v7.07 (Nutzer 18.11., Bild 16-Tage-Liste Erlental: "bei null einen kleinen senkrechten weissen Strich, dann sieht man, wo der
Gefrierpunkt ist"): `renderForecast` legt in jede Temperaturbahn `<i class="fc0">` bei (0 - aMin)/span, nur wenn 0 Grad im
Bereich aller 16 Tage liegt (gleiche Stelle in jeder Zeile, auch ausserhalb des farbigen Balkens). 2 px, 3 px ueber/unter die
Bahn; dunkle Ansichten weiss mit dunklem Rand, hell graublau #55637a (weiss verschwand auf der hellen Bahn). Geprueft mit
eingespielten 16 Tagen (12..-5 Grad), Himmel und hell.
v7.08 MUELLABFUHR (Nutzer 20.11., Bild der EKW-App: "eine Karte, die sagt, wann der naechste Muell abgeholt wird").
QUELLE: der EKW Landkreis Giessen nutzt AWIDO (Link "lkgi.app.awido.de" auf lkgi.de/kalender-app-und-abfall-abc/). Der Dienst
`https://awido.cubefour.de/WebServices/Awido.Service.svc/secure/` antwortet mit CORS "*" - die App fragt DIREKT, keine Action:
getPlaces/client=lkgi (17 Gemeinden, die STADT Giessen fehlt - eigene Abfuhr), getGroupedStreets/<Gemeinde>?selectedOID=
<Gemeinde>&client=lkgi, getStreetAddons/<Strasse>?client=lkgi (ein Eintrag mit leerem Wert = ganze Strasse, sonst Hausnummern),
getData/<oid>?fractions=&client=lkgi (~130 KB: fracts = Tonnenarten mit snm RA2/RA4/AP/BA/GT/GA, son:true = Schadstoff-
Sondertermine; calendar dt "20261124", fr ["BA"]). Gemessen fuer Wettenberg/Weiherstrasse: Bio 24.11., Rest + Gelb 1.12.
(= EKW-App des Nutzers), Termine bis 28.12.2027, Feiertage schon verschoben (30.12., 6.1.). KACHEL `muell` ("Muellabfuhr",
Modul `MUELL`/`ml*` vor KZ_DEF): "MUELL / Di 24.11. / Punkt Bio", zweite Ansicht "Danach"; heute/morgen als Wort; ein Termin
zaehlt bis 12 Uhr des Tages; Unterzeile bis zwei Tonnen mit Namen, ab drei nur Punkte + "3 Tonnen". Farben `MUELL_FARBE`
(Rest grau, Bio gruen, Papier blau, Gelb gelb, Garten braun). Datum in deutscher Zeit (`mlTag`), egal welcher Ort oben steht -
die Adresse ist die der eigenen Tonnen (`muellAdr`), auf Reisen bleiben die Termine von zu Hause. Ohne Adresse "Adresse? /
antippen". GROSSANSICHT (`mlGross`): naechste 10 Termine mit "in X Tagen" und Pillen, aufklappbar "Tonnen und Adresse"
(Haekchen je Tonnenart an der Adresse, `muellFr`, Voreinstellung wie in der EKW-App des Nutzers Bio / Rest 2-woechentlich /
Gelb - Papier und Garten abgewaehlt, Rest 4-woechentlich auch) und "Adresse aendern"; Einrichtung mit drei Auswahllisten,
Gemeinde vorbelegt, wenn ihr Name im angezeigten Ort steht. Daten (`muellCache`, nur Datum + Tonnen) alle 12 h neu, nach
Fehler 3 min Pause, nur wenn die Kachel gewaehlt ist. Bestandsnutzer bekommen die Kachel einmalig (`kzMuellNeu`), wenn einer
ihrer Orte (LOC oder locZuletzt) im Umkreis von 25 km um Giessen liegt; neue Nutzer finden sie im Pool. Geprueft (Playwright,
echte AWIDO-Daten, Himmel und hell, 320/375/393 pt): Einrichtung Wettenberg -> Weiherstrasse, Liste, Papier dazu (8.12. Papier +
Bio), Kachel und "Danach"; bei 320 pt bricht "Rest Gelb" um (wie die Kachel Wind). Nicht am iPhone geprueft.
v7.09 (Nutzer zu v7.08: "nicht fuer alle Orte, sondern nur fuer den Heimat-Standort"): die Kachel `muell` erscheint nur,
wenn der angezeigte Ort (LOC) im Rahmen der Gemeinde der Muell-Adresse liegt, plus ~1,5 km Rand (`mlZuHause`, Rahmen der 17
Gemeinden `MUELL_GEM` aus OSM/Nominatim, abgefragt 20.11.2026). Wettenberg und Giessen-Mitte (1,1 km neben dem Rahmen): ja;
Huettenberg, Norden: nein. Ohne Adresse oder bei unbekannter Gemeinde: ueberall (sonst liesse sie sich nicht einrichten).
ALLGEMEIN neu: eine Kachel darf `weg()` liefern - `kzRender` setzt sie dann ausserhalb des Bearbeitens wie einen freien Platz
(Luecke bleibt, v5.32), am Ende faellt der Platz ganz weg (sonst bliebe eine leere Reihe). Im Bearbeiten steht sie da mit
"nur zu Hause", damit man sie verschieben oder entfernen kann. Weg = kein Abruf. Geprueft (Playwright, vier Orte): Kachelflaeche
214 -> 140 px, wenn die Muell-Kachel allein in der letzten Reihe stand.
v7.10 MUELL FUER ANDERE KREISE (Nutzer 20.11.: "was ist fuer Leute aus anderen Landkreisen, z. B. Norden?" -> "beides, erst die
AWIDO-Kreise"). (1) 48 AWIDO-GEBIETE waehlbar (`MUELL_KREISE` = Schluessel, Name, Rahmen S/N/W/O). Kundenliste aus dem Projekt
hacs_waste_collection_schedule (`source/awido_de.py`, per raw.githubusercontent geholt), jeder Kunde am 20.11. mit getPlaces UND
einer Beispieladresse bis getData geprueft (alle 48 liefern JSON; vier brauchten wegen Verbindungsabbruechen im Pruefstand einen
zweiten Versuch). Rahmen der Kreise aus Nominatim. Vorbelegt: kleinster Kreis-Rahmen um den angezeigten Ort; ueberlappen mehrere
(Huettenberg liegt in Giessen UND Lahn-Dill), gewinnt der Kreis mit einer Gemeinde dieses Namens (`mlKreisKand`, `mlOrtTreffer`,
laedt getPlaces der Kandidaten). Neue Felder in `muellAdr`: `k` (Kreis; alte Adressen ohne k = lkgi), `b` (Rahmen der Gemeinde
aus Nominatim, nur im Kreis-Rahmen gesucht, `mlGeo`, nach dem Uebernehmen; `mlNameRein` macht aus "SLF-RU-Allendorf" /
"VG Altenkirchen - Flammersfeld" einen suchbaren Namen). Heimat (`mlRahmen`): Gemeinde (Giessen-Tabelle bzw. `b`), sonst der
ganze Kreis; mindestens +-3 km um die Mitte. TONNEN nach Art statt Kennung (`MUELL_KAT`: Bio, Papier, Gelb, Rest, Garten, Glas,
Schadstoff, Sperrmuell - Regex auf den Namen; jeder Kreis hat eigene Kennungen), Namen per textarea entschluesselt ("Weihnachts&shy;
baeume"). VORWAHL ausser Giessen (dort weiter Bio/Rest 2W/Gelb): je Art die Tonne mit dem kuerzesten Namen, ohne Container/
1.100-Liter/Schadstoff/Sperrmuell/Unbekanntes ("Ferien", "Faelligkeit Abfallgebuehr", "Repair Cafe" stehen bei manchen Kreisen als
eigene Fraktion). Kachel nennt gleiche Kurznamen nur einmal. Bei Kreiswechsel wird `muellFr` verworfen. (2) NORDEN / LANDKREIS
AURICH: Abfuhrkalender ueber C-Trace (`apps.c-trace.de/web.aurich-abfallkalender`, OData.svc/Orte, /Strassen; Norden = Ort 19) -
OHNE CORS-Kopf, aus der App nicht abrufbar (geprueft 20.11.). Darum KALENDERDATEI: Auswahl "Anderer Kreis: Kalenderdatei"
(vorgewaehlt, wenn kein AWIDO-Kreis den Ort umfasst), Dateiwahl `#mlDatei` (FileReader, nichts wird hochgeladen), Heimatort aus
"Deine Orte" (`mlHeimOrte`, Kachel nur im Umkreis `MUELL_HEIM_KM` 6 km). `mlIcsLesen`: VEVENT/DTSTART/SUMMARY, ganztaegig,
Ortszeit oder UTC (23 Uhr UTC am Vortag -> deutscher Tag), RRULE DAILY/WEEKLY mit INTERVAL/COUNT/UNTIL, EXDATE, gefaltete Zeilen,
VALARM uebersprungen, " in <Ort>" und "; ..." am Namen abgeschnitten (AWIDO-Export "Gelbe Tonne in Wettenberg"), 7 Tage zurueck
bis 2 Jahre voraus. Adresse `{typ:"ics", o:"ics:<Zeit>", pn, sn: Dateiname, h:{lat,lon,n}}`, Termine in `muellCache`, kein
Nachladen; reicht die Datei weniger als 45 Tage, erinnert die Liste an die neue Datei, ohne Termine sagt die Kachel "neue Datei".
Geprueft (Playwright, echte Daten): Huettenberg -> Lahn-Dill vorgewaehlt, Gemeinde Huettenberg, Strasse, Rahmen per Nominatim,
Kachel "Fr 27.11. Bio / Mo 30.11. Papier"; Norden mit Testdatei (UTC, RRULE, EXDATE, Faltung, VALARM) und mit dem echten
AWIDO-ICS-Export Weiherstrasse 2026 (`awido.cubefour.de/Customer/lkgi/KalenderICS.aspx?oid=..&jahr=2026`, Warnhinweis
"reicht nur bis 30.12."); alte Giessen-Adresse ohne Kreis unveraendert. Am iPhone nicht geprueft (Dateiwahl aus "Dateien").
Bestandsnutzer in einem AWIDO-Gebiet ausser um Giessen bekommen die Kachel einmalig (`kzMuellNeu2`).
v7.11 MEHRERE MUELL-ADRESSEN (Nutzer 20.11.: "den Muell auch von woanders anzeigen lassen, wenn ich es unbedingt
einfuegen will - nicht standardmaessig in allen Orten"). Speicher `muellAdressen` = Liste (hoechstens `MUELL_MAX` 8), je
Adresse {o, typ, k, p, pn, s, sn, b|h, fr, ueberall}; Termine `muellTermine` = {o:{t,fr,d}} - bewusst OHNE "cache" im Namen,
sonst nimmt "Einstellungen sichern" (v6.44, laesst /cache/i weg) eine eingelesene Kalenderdatei nicht mit. Einmalige
Umstellung aus `muellAdr` / `muellFr` / `muellCache` (Tonnenwahl bleibt), danach werden die alten Schluessel geloescht.
KACHEL zeigt `mlAktiv()`: zuerst eine im Fenster gewaehlte Adresse (`MUELL.sel`, nur diese Sitzung), dann die Adresse, deren
Heimat (Gemeinde-Rahmen bzw. Umkreis der Kalenderdatei, v7.09/v7.10) den angezeigten Ort umfasst, dann eine Adresse mit
Haekchen "In der Kachel auch an allen anderen Orten zeigen" (`ueberall`) - sonst keine Kachel (weg(), Luecke). Zeigt sie eine
Adresse von woanders, steht deren Ort in der Beschriftung ("MUELL NORDEN", lange Namen allein: "WETTENBERG"). FENSTER: oben
Knoepfe je Adresse (gruener Punkt = Heimat ist hier), ein Tipp zeigt deren Termine von ueberall; Kopfzeile sagt "nur im Fenster,
nicht in der Kachel hier" bzw. "in der Kachel auch hier". Unter "Tonnen und Adresse": Tonnen je Adresse, Haekchen `ueberall`,
"Adresse aendern", "Weitere Adresse" (gleiche Einrichtung wie v7.10, AWIDO oder Kalenderdatei; doppelte Adresse wird
abgewiesen), "Diese Adresse loeschen" (Rueckfrage, nimmt Termine mit). Abrufe je Adresse (`MUELL.lade/versucht/fehler` nach o),
AWIDO nur fuer Adressen, die gerade gezeigt werden. Geprueft (Playwright `t711.py`, echte AWIDO-Daten + Kalenderdatei Norden):
Umstellung behaelt die Tonnenwahl; Kalenderdatei fuer Norden von Wettenberg aus angelegt; Kachel Wettenberg = Wettenberg,
Norden = Norden, Huettenberg ohne Kachel; Haekchen -> Huettenberg "WETTENBERG", Norden behaelt die eigene; Loeschen; keine
Fehler. Nicht am iPhone geprueft.
v7.12 (Nutzer zu v7.11, Bild des Muell-Fensters in Norden: "das Haekchen, die Karte auch an den anderen Orten anzeigen, macht
keinen Sinn - ich will nicht den Wettenberger Muell an anderen Orten; an anderen Orten muss ich den Muell unten anklicken
koennen, wenn er fuer diesen Ort vorhanden ist, und dann die Einstellung, dass es zu meiner Strasse passt"): Haekchen
`ueberall` ENTFERNT (gespeicherte Flags werden beim Start geloescht), die Kachel zeigt nur noch die Adresse des angezeigten Orts.
ANGEBOT unter "Kacheln waehlen" (Pool, an erster Stelle): "+ Muellabfuhr fuer Huettenberg" - nur, wenn es hier keine Adresse
gibt UND der Ort im AWIDO-Kalender steht (`mlHierPruefen`, einmal je Ort): eine Gemeinde eines Kandidaten-Kreises muss so heissen
wie der Ortsname, sonst wie die Gemeinde laut Nominatim reverse (zoom 10, `municipality`; Ortsteile). Der Kreis-RAHMEN allein
taugt nicht: Wetzlar liegt im Rahmen des Lahn-Dill-Kreises, hat aber eigene Abfuhr (fehlt in getPlaces wie die Stadt Giessen) -
dort kein Angebot. Norden (kein AWIDO): kein Angebot. Tipp -> `mlHierEinrichten`: Einrichtung mit Kreis und Gemeinde vorbelegt,
kurzer Text "Muellabfuhr fuer X: Strasse waehlen"; ist die Kachel noch nicht gewaehlt, traegt ihr eigener Pool-Eintrag diesen Namen
und oeffnet nach dem Hinzufuegen dieselbe Einrichtung. Das Fenster zeigt weiter alle gespeicherten Adressen per Knopf.
Geprueft (`t712.py`, echte AWIDO-Daten): Flag geloescht, Huettenberg ohne Kachel -> Angebot -> Lahn-Dill/Huettenberg vorbelegt ->
Strasse -> Kachel mit Huettenberger Terminen; Norden und Wetzlar ohne Angebot; Lollar ohne gewaehlte Kachel -> Eintrag "Muellabfuhr
fuer Lollar" -> Einrichtung Landkreis Giessen/Lollar; Wettenberg unveraendert. Nicht am iPhone geprueft.
v7.13 (Nutzer, zwei Bilder Huettenberg mit v7.12: "oben steht die Muellkachel schon an der Stelle, wo ich meinen eigenen
Muell habe, unten kommt 'Muell fuer Huettenberg' - oben muss die kleine Karte weg sein, wenn ich nicht auf meinem Heimatstandort
bin"; "bei der Strasse kommen die Ortschaften von Huettenberg, nicht die Strassen - das falsche Auswahlmenue"). (1) KACHELN:
eine Kachel mit weg() faellt in `kzRender` ganz heraus - auch IM BEARBEITEN und ohne Luecke (v7.09: Luecke ausserhalb, "nur zu
Hause" im Bearbeiten). Ihr Platz in `_kzWahl` bleibt; die Anzeige-Liste traegt je Kachel den ECHTEN Platz als data-slot, damit
Ziehen/Einfuegen weiter auf `kzSlots()` stimmen. Folge: an Orten ohne Adresse ruecken die Kacheln dahinter auf. (2) ORTSTEILE:
AWIDO fuehrt bei rund einem Drittel der 48 Kreise den Kalender je ORTSTEIL statt je Strasse (getGroupedStreets liefert dann
Ortsteile, getStreetAddons einen leeren Eintrag) - Lahn-Dill (Huettenberg: Huettenberg, Rechtenbach, Reiskirchen, Vollnkirchen,
Volpertshausen, Weidenhausen), Aschaffenburg, Coburg, Kelheim, Suedl. Weinstrasse ...; gemischt (Strassen + Weiler) z. B.
Ansbach, Rottal-Inn. Gezaehlt am 20.11. an je drei Gemeinden aller Kreise (`aw2/scan.py` im Scratchpad). Die Auswahl war also
richtig, nur falsch beschriftet. `mlStrArt(L)`: Anteil der Namen mit Strassenwort (Strasse, Weg, Gasse, Platz, Ring, Allee, "Am",
"An der" ...) < 30 % -> "Ortsteil", < 85 % -> "Strasse oder Ortsteil", sonst "Strasse"; ein einziger Eintrag -> Feld ausgeblendet.
Drittes Feld "Hausnummer", oder "Bereich", wenn die Eintraege nicht mit einer Ziffer beginnen (Neustadt/WN: "noerdlich der B 470").
(3) Die Pruefung "gibt es den Ort im AWIDO-Kalender" (`mlHierPruefen`) laeuft schon beim Laden, sobald die Muell-Kachel an diesem
Ort weg() ist, und wird je Ort 30 Tage gemerkt (`muellHier`, hoechstens 20 Orte; nur eindeutige Ergebnisse - scheitert
getPlaces oder Nominatim, wird beim naechsten Laden neu gefragt). In v7.12 stand "+ Muellabfuhr fuer ..." erst Sekunden nach dem
Oeffnen von "Kacheln waehlen" da. Geprueft (`t712b.py`, `t712.py`): Huettenberg normal und im Bearbeiten ohne Muell-Kachel, Plaetze
dahinter mit echtem data-slot, Pool-Eintrag sofort, Einrichtung "Ortsteil" -> Reiskirchen -> Kachel Do 26.11. Bio; Wettenberg weiter
"Strasse"; Wetzlar ok:false; Norden im Bearbeiten ohne Kachel. Nicht am iPhone geprueft.
v7.14 MUELL NORDEN AUTOMATISCH (Nutzer 20.11.: "fuer Norden eine Moeglichkeit finden, automatisch - du hattest vorhin die
Seite, wo ich den Muell abfrage, koennen wir das importieren?"). Der Landkreis Aurich fuehrt den Kalender ueber C-Trace
(`apps.c-trace.de/web.aurich-abfallkalender`, Sitzungs-ID im Pfad per Umleitung von /Abfallkalender); KEIN CORS-Kopf (am 20.11.
wieder geprueft: OData und Kalenderdatei). Darum DATEI-QUELLE: `muell_aurich.py` + Workflow `muell-aurich.yml` (Mo 02:17 UTC
+ Handstart mit "voll") schreiben `muell-aurich.json` auf main (wie pollen.json). Schnittstelle: OData.svc/Strassen
($filter Ort/Gebiet/Name, Ort/Name; Norden 584 Strassen), Funktion AktuelleObjekte?gemeinde=&ort=&strasse= (Hausnummern),
abfallkalender/cal?Ort=&Gemeinde=&Strasse=&Hausnr=&Abfall=0|1|...|299 = ICS je HAUSNUMMER (leere Hausnummer -> HTTP 500;
SUMMARY "Abfuhr: Biotonne|Blaue Tonne|Gelbe Tonne|Reststoff"; ~37 KB, nur das laufende Jahr - 2026 bis 24.-28.12.).
Keine Bezirke in der Schnittstelle -> je Strasse Stichproben: erste/mittlere/letzte Nummer, gerade und ungerade getrennt,
bei Abweichung halbieren. Verglichen werden nur Termine ab heute - 7 Tage (`AB_TAG`): neue Objekte haben Termine erst ab
Einzug (Alleestrasse 6a ab 28.08.) und galten sonst als "andere Abfuhr". Ergebnis echt verschieden: Altendeichsweg 5 (Blau
20.11., Gelb 27.11.) gegen 28 (Gelb 30.11., Blau 4.12.) - am Dienst gegengeprueft. FORMAT: fr = Tonnennamen, t = Kalender je
{Tonnen-Index: "JJJJMMTT d d d" (erstes Datum, dann Tagesabstaende)}, g.Norden = {o: Ort, b: Rahmen, s: {Strasse: Kalender
| [Standard, "h1|h2|...", {Hausnummer: Kalender}]}}. Voller Lauf nur ohne Datei, nach 35 Tagen oder wenn die Stichprobe
(6 Strassen) abweicht - so kommt der Jahreskalender 2027 von selbst; vergangene Termine der letzten Woche bleiben beim
Jahreswechsel stehen. Ein voller Lauf: ~5000 Abrufe, ~80 min (0,25 s Pause). Erster Lauf aus dem Pruefstand (siehe
Commit). APP: `MUELL_DATEI_K` = [Schluessel, Name, Rahmen, Datei, Quelle] (Kreis-Liste wie MUELL_KREISE, `mlKreis` sucht in
beiden), Adresse k "datei:aurich", o "datei:aurich|Norden|Strasse[|Hausnummer]", Rahmen = Gemeinde (kein Nominatim).
`mlOrteHolen/mlStrHolen/mlHnHolen` liefern AWIDO-Form (key/value) aus Dienst bzw. Datei; Hausnummer nur bei geteilten
Strassen; `mlDateiDaten` baut die Termine, Tonnen-Schluessel = NAME (Index wechselt je Lauf). Datei je Sitzung 6 h
zwischengespeichert. `mlHierPruefen`: liegt der Ort im Rahmen einer Datei-Quelle, sofort ok (kein Abruf) -> "+ Muellabfuhr
fuer Norden" unter "Kacheln waehlen", Einrichtung mit "Landkreis Aurich (Norden)" vorbelegt. Leere Termine (Jahresende vor
dem neuen Kalender) sind kein Fehler; Hinweis "Der Kalender reicht nur bis ... - der Landkreis hat das naechste Jahr noch nicht
veroeffentlicht", ab 30 Tagen vor dem Ende. Kalenderdatei-Import nimmt jetzt auch "Abfuhr: " vor dem Namen weg. Weitere
Gemeinden des Kreises: in `GEMEINDEN` (Python) UND im Rahmen von MUELL_DATEI_K eintragen. LIZENZEN.md: C-Trace ungeklaert,
AWIDO nachgetragen. Geprueft (`t714.py`, Testdatei 20 Strassen): Norden ohne Kachel -> Pool-Eintrag -> Landkreis Aurich /
Norden / Altendeichsweg / Hausnummer 28 -> Termine = Dienst, Kachel Mo 23.11. Bio; Wettenberg unveraendert. Nicht am iPhone
geprueft. HAUSNUMMERN OHNE PLAN (Nutzer: "Marschweg 3 wird gar nicht angeboten, da wohnt mein Freund"): der Dienst kennt das
Objekt (AktuelleObjekte: 1, 2, 3, 12, 13, 14, 16, 17), liefert fuer 3/14/16/17 aber HTTP 500 - auch seine eigene Seite zeigt
dort keinen Plan. Die Tonnen-Saetze unterscheiden sich je Haus (Nr. 1 ohne Biotonne; Gelbe Tonne 4-woechentlich in zwei Touren,
Nr. 13 in beiden) - eine Strasse "ohne Hausnummer" gibt es im Dienst nicht. Jetzt viertes Feld der geteilten Strasse = Nummern
ohne Plan ("3|14|16|17"); sie stehen in der Auswahl als "3 (kein eigener Plan)" und bekommen den Standard der Strasse, das Fenster
sagt das ("vor allem bei der Gelben Tonne kann es abweichen"). Der erste volle Lauf lief noch mit dem alten Skript, das vierte
Feld kam per einmaligem Nachlauf (je geteilte Strasse ein AktuelleObjekte-Abruf). Dazu holt `holen()` ueber EINE offene
Verbindung (`_get`, http.client mit Tunnel durch HTTPS_PROXY; Umleitung oder Fehler -> neuer Versuch ueber urlopen): 0,9 -> 0,68 s
je Abruf, der Rest ist der Dienst selbst. NACHBAR-REGEL (Nutzer: "bei 3 nehmen wir 1, bei 2 die 4"): eine Nummer ohne Plan bekommt in
der App (`mlDateiDaten`, `mlHnNr`) den Kalender des naechsten Hauses auf DERSELBEN Strassenseite (gleiche Paritaet, kleinster
Abstand, bei Gleichstand die kleinere Nummer), Tonnen, die es dort nicht gibt, aus dem Standard der Strasse (Marschweg 3 -> Nr. 1:
Gelbe Tonne 10.12., Biotonne aus dem Standard); der Hinweis nennt die Nummer. NUR WO NOETIG (Nutzer: "brauchen wir ueberhaupt
Hausnummern?"): `vereinen()` macht aus einer geteilten Strasse EINE, wenn sich die Haeuser nur in den Tonnen unterscheiden, nicht
in den Tagen (je Tonne gleiche Termine bei allen, die sie haben) - dann nur Strasse, Tonnen per Haken. In der Testdatei (20
Strassen) waren 6 geteilt, vereint wurde nur eine: die anderen haben echte Unterschiede (Altendeichsweg zwei Bezirke - Rest
18.11. gegen 25.11.; Gelbe Tonne in zwei Touren; Einzelobjekte mit Zusatzleerungen). ERST VEROEFFENTLICHT mit 21 Strassen
(Testdatei + Marschweg, Nutzer wollte probieren), die volle Datei folgte nach dem ersten vollen Lauf. ERSTER VOLLER LAUF
(20.11., aus dem Pruefstand, noch mit urlopen ohne offene Verbindung): 584 Strassen im Dienst, 7520 Abrufe, 7131 s (~2 h).
558 Strassen mit Kalender; 26 ohne (Sondereintraege wie "Div. Standorte Stadt Norden", "Kiosk/Wetterschutzgebäude",
"dummystrasse", Polder, Strassen ohne Objekte). 220 geteilt; der Nachlauf trug 798 Hausnummern ohne Plan in 155 Strassen ein
(Stichprobe 15 von 15 auch beim zweiten Abruf ohne Plan: Wohnungen "Whg. 13", "Baustelle", Haus B) und vereinte 84 Strassen,
die sich nur in den Tonnen unterschieden -> 136 Strassen brauchen eine Hausnummer, 422 nicht. 373 Kalender, Datei 82 KB
(21,6 KB gzip). Die Auswahl heisst in Norden "Strasse oder Ortsteil" (viele Namen ohne Strassenwort: Altenbürgerlande, Polder).
v7.15 (Nutzer, Bild der Einrichtung Norden/Marschweg 3: "die Strasse eintippen, dass automatisch in der Liste vorgescrollt
wird - bei 200 Strassen muss man unnoetig weit scrollen" und "wenn alles gueltig eingegeben ist, Uebernehmen gefaerbt mit einem
leichten Glanzdurchlauf von links nach rechts"): (1) SUCHFELD `#mlSq` ueber der Strassen-Auswahl, nur ab 13 Eintraegen
(`sucheSetz`). Ein <select> laesst sich am iPhone nicht antippen-und-tippen (es oeffnet das Rad) - darum filtert das Feld die
Auswahl selbst ("10 Treffer - waehlen") und zeigt bis 6 Vorschlaege als Zeilen darunter (`#mlSv`, "und 4 weitere in der Liste
darunter"); EIN Treffer ist sofort gewaehlt (Hausnummer erscheint). Vergleich ohne Gross/klein, Umlaute (ae/oe/ue/ss),
"Strasse"/"Straße"/"Str." = "str", Satzzeichen weg; Reihenfolge: Anfang des Namens, dann Wortanfang ("depser" ->
Alf-Depser-Straße), dann irgendwo. Leeres Feld = ganze Liste, die Wahl bleibt. Beschriftung folgt `mlStrArt` ("Ortsteil
eintippen ..."). (2) GLANZ: `mlGlanz(OK)` beobachtet das disabled-Attribut von "Uebernehmen" (MutationObserver - alle Wege,
die den Knopf freigeben, ohne Einzelaufrufe); frei -> Klasse `ml-bereit` (gruen #2e9e4a, Ring) und eine WEB-ANIMATION eines
Lichtstreifens `.ml-glanz` (2,6 s je Umlauf, Durchlauf 1,3 s, dann Pause). Web-Animation, weil die CSS-Sperre bei "Bewegung
reduzieren" (beim Nutzer vermutlich an, v6.66) eine CSS-Animation abschalten wuerde. Verlauf 105 Grad mit transparenten
Raendern ab 22/78 % - bei 0/100 % blieben an den Ecken des schraegen Streifens sichtbare Kanten. Geprueft (`t715.py`, hell und
Himmel, reduced_motion): "alt" -> 10 Treffer, "marschw" -> Marschweg gewaehlt, Hausnummer, Knopf gruen mit laufender Animation;
"xyz" -> nichts gefunden, Knopf aus; Vorschlag antippen waehlt. Nicht am iPhone geprueft.
v7.16 (Nutzer: "die alte gespeicherte Adresse ist gut, aber man muss sie trotzdem irgendwo aendern koennen"): Die Funktion gab
es seit v7.08, aber nur im ZUGEKLAPPTEN Teil "Tonnen und Adresse" - nicht gefunden. Jetzt Knopf "ändern" (Stift, Pille
`.ml-aend`, data-mlk="adr") direkt neben der Adresszeile im Fenster (`.ml-adrz`); oeffnet die Einrichtung mit der gespeicherten
Adresse vorbelegt (Abbrechen fuehrt zurueck), Uebernehmen ERSETZT sie. Bei Kalenderdatei heisst er "neue Datei". Adress-Knoepfe
oben nennen jetzt auch die Hausnummer (`mlLabel`). Hinweis bei Nummern ohne Plan: "ueber „ändern“ eine Nachbarnummer waehlen".
Geprueft (`t716.py`): Wettenberg Weiherstrasse -> "schul" -> Schulstrasse (ein Treffer, gleich gewaehlt) -> ersetzt, weiter 2
Adressen; Norden Marschweg 3 -> 1, Kachel folgt (Nr. 1 ohne Biotonne: "Do 3.12. Rest").
v7.17 (Nutzer: "wenn ich die Kachel loesche und wieder hinzufuege, die gespeicherte Adresse einblenden statt direkt zu
uebernehmen" + "nicht gefunden, dass ich erst den Muell einfuegen, dann auf die Kachel und dann auf die Einstellung tippen
muss"): Hinzufuegen aus "Kacheln waehlen" (`data-add="muell"`) oeffnet jetzt gleich das Fenster (`mlGespeichert`, Flag
`_mlBest`): oben ein Kasten "Kachel hinzugefuegt - sie zeigt deine gespeicherte Adresse: Norden, Marschweg 3" mit "Adresse
aendern" und "Passt so" (gruen mit Glanz, schliesst das Fenster). Keine Adresse hier, aber moeglich, oder noch gar keine ->
gleich die Einrichtung. Der Pool-Eintrag nennt die gespeicherte Adresse schon vorher ("Müllabfuhr · Marschweg 3",
`mlPoolName`). Dabei behoben: ein Tipp IN einem Fenster (`.loc-ovl`) beendete "Kacheln waehlen" (Aussentipp-Regel v4.81) -
nach "Passt so" stand man ploetzlich ausserhalb. Geprueft (`t717.py`, Himmel und hell): Minus -> Pool-Eintrag mit Adresse ->
Kasten -> Passt so (Fenster zu, Bearbeiten bleibt) -> nochmal -> Adresse aendern (vorbelegt Marschweg 3) -> Abbrechen; ohne
Adresse -> Einrichtung mit Landkreis Aurich vorbelegt.
v7.18 (Nutzer: "wenn ich in einem Ort die Muellkachel loesche, sollen sie an den anderen Orten stehen bleiben - sonst sind
die Kacheln gekoppelt, das ist auch gut so, aber Muell soll getrennt bleiben"; er hatte sie in Norden entfernt, dann fehlte sie
auch in Huettenberg und Erlental): Minus auf der MUELL-Kachel nimmt sie nicht mehr aus der Auswahl (`_kzWahl`, gilt fuer alle
Orte), sondern blendet sie nur am ANGEZEIGTEN Ort aus: Liste `muellAus` (mlHierKey = Breite/Laenge auf 0,001 Grad, hoechstens 40),
`mlAusHier()` macht `weg()` wahr. Im Pool steht sie dort wieder (oben, mit gespeicherter Adresse "Müllabfuhr · Marschweg 3");
Hinzufuegen hebt die Ausblendung NUR fuer diesen Ort auf, ohne einen zweiten Platz anzulegen (`mlAusSetz(false)`; ebenso
`mlHierEinrichten`). Alle anderen Kacheln bleiben gekoppelt wie bisher. Geprueft (`t718.py`): Norden Minus -> Norden weg,
Wettenberg und Krofdorf (gleiche Adresse) da; Norden wieder hinzugefuegt -> "Passt so"; Krofdorf Minus -> nur Krofdorf weg,
Wettenberg (500 m daneben, anderer Ort) bleibt; `t717.py` unveraendert. FOLGE fuer den Nutzer: seine alte Entfernung in Norden
(vor v7.18) hatte die Kachel aus der Auswahl genommen - nach dem Wieder-Hinzufuegen erscheint sie auch in Norden, dort einmal
entfernen.
v7.19 MOND-EREIGNISSE (Nutzer 24.11., Bild der Startseite am Vollmondtag: "Ereignisse wie Supermond oben in der Kachel
einblenden und evtl. zusaetzlich als Popup 2-3 Sekunden beim Oeffnen an solchen Tagen"). `mondVollmonde(jahr)` (Vollmonde per
Bisektion auf moonInfo().frac = 0,5, je Jahr gemerkt, 6-7 ms): SUPERMOND nach Espenak (EarthSky/Farmer's Almanac/Sky at Night) =
Vollmond naeher als Perigaeum + 10 % (Apogaeum - Perigaeum) des eigenen Umlaufs (+-15 Tage) - die feste Schwelle 361 500 km der
Mondkarte (bis v7.18) liess den 3.1.2026 (362 312 km) weg; BLAUER MOND = zweiter Vollmond im Kalendermonat; GROESSTER = naechster
Vollmond des Kalenderjahres. Gegen PyEphem: 2026 = 3.1., 24.11., 24.12. (groesster); 2027 = 22.1. (groesster), 21.2.; 2028 = 12.1.,
10.2., 11.3., 9.4.; Blauer Mond 31.5.2026, 31.12.2028. `mondEreignis(ms)`: Ortsdatum des Vollmonds gestern/heute/morgen ("morgen"
wird "heute Nacht", wenn er vor 12 Uhr faellt); sichtbare Mondfinsternis aus SKYEVENTS (big) geht vor - die Halbschatten-Finsternis
20.2.2027 nicht (kaum zu sehen, in derselben Nacht Supermond 21.2. 00:23). KACHEL Mond: Beschriftung "Supermond heute" / "Supermond
heute Nacht" / "Mondfinsternis morgen" (`mondKachelL`; 320 pt 9,5 px ohne Umbruch, 393 pt 155 von 196 px). MONDKARTE: Zeile
"Supermond heute · Vollmond Di 24.11. gegen 16:00 Uhr, 361.000 km entfernt (· groesster Vollmond des Jahres)". GERUNDET, weil die
verkuerzte Mondtheorie (moonPos/sunEcl) gegen PyEphem bis 8 min und 300 km daneben liegt (24.11.: 15:59 statt 15:53, 360 889 statt
360 765 km): Zeit auf die Viertelstunde, Entfernung auf 1000 km. HINWEIS beim Oeffnen: dieselbe Pille wie bei Finsternissen
(`evtToastBox`, jetzt mit zweiter Zeile `#evtToastS`), 3 s (`MOND_TOAST_MS`, Nutzer "2-3 Sekunden"), am Tag des Vollmonds bzw. in der
Nacht davor, je Ereignis einmal am Tag (`mondToastGesehen`), wartet bis der Inhalt eingeblendet ist (nach einem Wisch 2,6 s laenger -
dort steht unten die Orts-Pille). "Heute Supermond / Aufgang 15:46 · 361.000 km entfernt" (abends "jetzt am Himmel"), Tipp springt
zur Mondkarte. Am Tag eines Mond-Hinweises faellt der Finsternis-Hinweis (Vorlauf 20 Tage) aus. Geprueft (Playwright, Uhr 24.11.
13:26/21:30 und 23.11. 19:00, Himmel und hell; weitere Tage nur ueber `mondEreignis(ms)` - fuer Zukunftsdaten liefert Bright Sky
nichts). Nicht am iPhone geprueft.
v7.20 (Nutzer 24.11. nach v7.19: "es geht kein Pop-up zum Supermond auf"): Der Hinweis lief nur beim NEULADEN der Seite und
einmal am Tag (Merker im Geraet). Vom Home-Bildschirm laeuft die App meist aus dem Hintergrund weiter - beim "Oeffnen" lief kein
Script, es kam nie ein Hinweis [Wahrscheinlich die Ursache; am Geraet nicht nachgewiesen]. Jetzt bei JEDEM Oeffnen: beim Laden
und bei der Rueckkehr nach mindestens `MOND_TOAST_WEG` 5 min im Hintergrund (`_mondWeg`, wie das x der Warnungen v6.95); ist die
Seite beim Laden verborgen, merkt `_mondOffen` ihn fuer das Sichtbarwerden. Kein Merker mehr, `mondToastGesehen` wird geloescht.
LANGDRUCK auf die Versionsnummer (~1 s, `evtToastVorschau(null)`) zeigt an einem Mond-Ereignis-Tag DESSEN Hinweis (sonst wie
bisher die naechste Finsternis) - zum Nachsehen am Geraet. Geprueft (`t720.py`, `t720b.py`, Uhr 24.11. 15:10, sichtbarkeit per
Object.defineProperty nachgestellt): Laden mit altem Merker -> Hinweis; nach 3 s weg; Rueckkehr nach 1 min nichts, nach 6 min
Hinweis; Neuladen -> Hinweis; Langdruck -> Hinweis; verborgen geladen -> Hinweis beim Sichtbarwerden. Nicht am iPhone geprueft.
v7.21 (Nutzer 24.11., Bild v7.20 mit dunkler Pille unten: "1 Sekunde laenger, nicht auf haesslichem dunklem Hintergrund,
lieber weiter oben - da wo Frost steht oder ueber der Temperatur - mit einem X"): Der Ereignis-Hinweis (`#evtToast`, gilt fuer
Mond-Ereignisse UND Finsternisse) ist jetzt eine Karte mit Farbverlauf Indigo -> Violett (#4657cc -> #8d4cbc, weisse Schrift
~5 : 1), 18 px Ecken, OBEN: `evtToastBox` setzt top = Unterkante des Kopfs + 8 px (mindestens Statusleiste + 10), liegt damit
ueber der ersten Warnkarte bzw. der Zeile "Live"; gescrollt in den klassischen Ansichten oben am Rand. Mond-Ereignisse zeigen das
Mondfoto (`moonSvg`, 40 px mit warmem Schein, 5. Parameter `bild`), Finsternisse weiter das Zeichen. x rechts oben (`#evtToastX`,
32 px) schliesst ohne Sprung; Tipp auf die Karte springt wie bisher. Mond 4 statt 3 s (`MOND_TOAST_MS`), Finsternis wie bisher 4 s;
Schrift darf umbrechen ("361.000 km" mit festem Leerzeichen). Ein- und Ausblenden per WEB-ANIMATION (0,42 / 0,3 s, bei "Bewegung
reduzieren" nur Deckkraft) - die CSS-Uebergaenge der alten Pille schaltete die Sperrregel ab. Nach einem Wisch 1,3 statt 2,6 s
Vorlauf (die Orts-Pille unten stoert nicht mehr). Geprueft (`t721.py`, `t721b.py`, Uhr 24.11. 15:10): Himmel 393/320, hell, dunkel,
mit `?warntest`; sichtbar 4,2-4,3 s, x schliesst ohne zu scrollen, Tipp springt zur Mondkarte. Nicht am iPhone geprueft.
v7.22 (Nutzer zu v7.21: "zentral genau mittig ueber die Temperatur - wenn kein Frostsymbol ist, rutscht es mit nach oben"):
Die Hinweis-Karte steht mit ihrer Mitte auf der Mitte der grossen Zahl (`#temp`), nie unter dem Kopf (Kopf + 8 px) und nie ueber
den unteren Rand hinaus (innerHeight - Hoehe - 24); ist die Zahl nicht im Bild (gescrollt), direkt unter dem Kopf. Sie FOLGT der
Zahl, solange sie steht (`lage()` je Bild per rAF, setzt top nur bei Aenderung): im Test kam die echte Frostwarnung 1,2 s NACH dem
Einblenden (SANFT_MAX war abgelaufen) und schob die Zahl 71 px nach unten - ohne Nachfuehren stand die Karte dann ueber "Live".
Geprueft (`t722.py`, `t722b.py`): Mitte Karte = Mitte Zahl auf den Pixel in Himmel 393/320, hell, dunkel, mit und ohne Warnung.
v7.23 AUTOSCHEIBE (Nutzer 24./25.11.: "warum sind die Scheiben gefroren, obwohl es nachts kaum unter 0 Grad hatte - kann
man das vorhersagen?" -> "Ja bitte einbauen"). Kachel `scheibe` ("Autoscheibe · Eis am Morgen", Pool; Bestandsnutzer einmalig
per `kzScheibeNeu` angehaengt), Modul `SCH_P`/`sch*` vor KZ_DEF. ZIEL: vor 10 Uhr Ortszeit der heutige Morgen, sonst der naechste;
Fenster 17 Uhr am Vorabend bis 9 Uhr (`schFenster`). DATEN: `chartRows` (Bright Sky, Messung vor MOSMIX), volle Stunden.
MODELL: Oberflaeche = Luft 2 m - dT nur bei Nacht (`isNight`), dT = a + c*w + b*(1-N^p)*w, w = 1/(1+(v/v0)^q), N Bedeckung 0..1,
v Wind m/s; a .676, c .593, b 2.432, p 1.3, v0 3.75, q 2.5 - Kleinste Quadrate an 5776 Nachtstunden (Sonne < -3 Grad) der Station
01639, Ziel = TT_10 - TM5_10 (2 m gegen 5 cm ueber Gras, DWD-10-Minuten-Werte 23.05.2025-23.11.2026), N und Wind stuendlich
derselben Station (hourly/cloudiness, hourly/wind). Klar + still 3,7 K, bedeckt 1,2 K, klar bei 7 m/s 1,2 K; Stunden-R2 0,39.
WAHRSCHEINLICHKEIT, dass die Oberflaeche in der Nacht 0 Grad erreicht = Phi((0,2 - Min)/sigma): 349 Naechte Sep-Mai, sigma 1,05,
Brier 0,035 gegen 0,049 nur mit dem 2-m-Minimum (Skill 29 %) und 0,219 Klimatologie; Test Jun-Nov 2026 mit Fit bis Mai Brier
0,018. Geschaetzt < -1: 98 % Frost, 0..+2: 30 %, > +2: nie. VORHERSAGE: sigma = Hypot(1,05; 0,8 + 0,05 K je Stunde Vorlauf,
hoechstens 30 h) - MEINE Schaetzung aus der MOSMIX-Temperatur-MAE im RUC-Vergleich (0,66 K bei 1 h bis 1,09 K bei 13 h); der
Fehler der Bewoelkungsprognose steckt darin nur grob. FEUCHTE: in 116 von 117 Frostnaechten lag die Oberflaeche hoechstens 2 K
ueber dem 2-m-Taupunkt - erst darueber Abschlag 15 % je K (mindestens x0,4). KACHEL: "SCHEIBE / Eis 85 % / Mi ab ~3 Uhr"
(abends "ab ~21 Uhr", Frost schon ab Fensterbeginn "schon abends" / "schon jetzt" / heute "seit gestern"), unter 10 % "frei",
Schnee in der Nacht "Schnee"; zweite Ansicht geschaetzte Oberflaeche zur kaeltesten Stunde. Prozent auf 5 gerundet, 5-95.
GROSSANSICHT `schGross`: SVG Luft / Oberflaeche (+-1 sigma, nur nachts) / Taupunkt, Frostzone, jetzt-Strich, Tabelle alle 3 h
(Luft, Flaeche, Wolken, Wind), Begruendung (Wolken/Wind, Regen vorher = festes Eis, trockene Luft, Vorhersage-Unsicherheit),
aufklappbar "So wird gerechnet". GRENZEN (dem Nutzer gesagt): 5 cm ueber Gras ist nicht die Windschutzscheibe (die ist eher etwas
waermer - die Angabe ist vorsichtig), Carport/Baeume/Hauswand, eine Station, knapp zwei Herbste/Winter; ausserhalb Hessens nicht
geeicht. Auswertung: Scratchpad `frostsk/` (lade.py, fit.py, nacht2.py, feucht.py). Geprueft (`t723.py`, `t723b.py`): echte
Daten 25.11. 08:47 (heute, Messung: Eis 95 %, Oberflaeche -8,7) und 15:00 (morgen, MOSMIX), dazu Temperatur +3 / +6 K und klar +
still mit Regen eingespielt; Himmel 393/320, hell, dunkel; bei 320 pt wird der Wert auf 14 px verkleinert. Nicht am iPhone geprueft.
VARIANTENSEITE `scheibetest.html` (Nutzer 25.11., Bild 09:15 mit DWD-Karte "FROST bis Mi 12:00" und Kachel "Scheibe Eis 95 %":
"die Scheibe oben beim Frostschild integrieren - aufteilen, immer gemeinsam, oder einzeln, wenn nur eins gilt? Vorschlaege").
Die echte App im Rahmen, oben fuenf Vorschlaege: A Zusatzzeile in der Warnkarte, B Karte geteilt (links DWD, rechts
Scheibe), C Chip "95 %" in der Warnkarte (ohne Warnung schmale Zeile), D eigene eisblaue Karte unter der Warnung, E unten im
Kasten an der Stelle von "Frost moeglich" (#heat, liegt UNTER den Kacheln). Faelle Beides / Nur Scheibe / Nur Warnung / Echt.
Scheibe oben erst ab 50 % (Kachel ab 10 %). Tipp auf den Scheiben-Teil oeffnet `schGross()`. Die Seite blendet #alerts und
#heat der App aus und legt `#stBox` davor; die Ansicht setzt sie ueber ein ersetztes `ansichtGespeichert` (schreibt nichts in
den Speicher). DATEN (Station 01639, Naechte 17-09 Uhr Sep-Mai, 10-Minuten-Werte 23.05.2025-23.11.2026, 353 Naechte): Frost
in 2 m UND an der Oberflaeche (5 cm) 66, NUR Oberflaeche 51 (Luftminimum 0,0 bis +3,2 Grad), NUR Luft 0, keins 236 - Luftfrost
ohne Scheibenfrost kam nie vor. "Nur Warnung" entsteht darum nur ueber die Zeit (Warnung bis 12 Uhr, Scheibe rechnet ab 10 Uhr
fuer den naechsten Morgen) oder weil der DWD fuer den Kreis warnt und wir fuer den Punkt rechnen. Wahl steht aus.
v7.24 AUTOSCHEIBE OBEN (Nutzer 25.11.: "B bitte einbauen" nach `scheibetest.html`). Gibt es eine DWD-Warnung zu Frost/
Glaette (renderAlerts markiert die Karte mit `data-frost`, FROST vor GLAETTE), wird ihre Karte GETEILT (`.alsplit`: Grid
Zeichen | Warnung | `.alsch` | x): links die Warnung, rechts "SCHEIBE / Eis 95 % / seit gestern" (Texte aus `schKachel`).
Ohne solche Warnung eine eigene eisblaue Karte `.alert.eis` "AUTOSCHEIBE / Eis 95 % · seit gestern ›" hinter den DWD-Karten,
mit Zusatz "Luft bleibt (blieb) ueber 0 °C - die Scheibe friert (fror) trotzdem", wenn die Luft in allen Nachtstunden ueber
0,5 Grad liegt. Regeln (`schObenDaten`, MEINE Wahl, vom Nutzer nicht festgelegt): nur 17 bis 10 Uhr Ortszeit
(`SCH_OBEN_VON/BIS`), ab 50 % (`SCH_OBEN_P`, Kachel ab 10 %), bei Schnee in der Nacht immer. Tipp auf den Scheiben-Teil ->
`schGross()`. x der geteilten Karte blendet BEIDES aus, x der Eiskarte nur sie - bis zum naechsten Oeffnen (Schluessel
"SCHEIBE|<Zielmorgen>" in `_warnWeg`, v6.95). Steht die Scheibe oben (`html.scheibeoben`), entfaellt der eigene Hinweis
"Frost moeglich" (#heat.cold). Aufrufe: `renderAlerts` ist jetzt eine Huelle um `renderAlerts0` + `schOben(true)`;
`kzRender` ruft `schOben()` (zeichnet nur bei geaenderter Signatur), dazu einmal je Minute fuer die Zeitgrenzen. Unter 360 px
faellt das Scheibensymbol der rechten Haelfte weg (sonst drei Zeilen). Geprueft (Playwright, echte Daten 25.11., Uhr per
page.clock): 08:30 mit echter FROST-Warnung geteilt, ohne Warnung Eiskarte, 12:00 nichts, 17:30 "schon jetzt"; x, Neuzeichnen,
Grossansicht, ?warntest, Himmel/hell/dunkel, 393/320 pt. Nicht am iPhone geprueft.
v7.25 SCHEIBE AUCH TAGSUEBER (Nutzer 25.11. 10:16, Bild Erlental: oben nur "FROST bis Mi 12:00", die Scheibe fehlte - Grund
war die Zeitregel 17-10 Uhr aus v7.24, nicht die fehlende Kachel; die Anzeige oben haengt NICHT an der Kachel, geprueft mit
`kzScheibeNeu` gesetzt und ohne "scheibe" in kzWahl; "Ja, bau das bitte ein"): zwischen 10 und 17 Uhr liefert `schObenDaten`
jetzt `schTagsDaten()`: "SCHEIBE / noch Eis / Luft -3,0°" (geteilt) bzw. "AUTOSCHEIBE / noch Eis · Luft -3,0°", solange die
GEMESSENE Luft (`kzLetzte()`, keine Vorhersage, hoechstens MESS_VOR_MIN alt) bei `SCH_TAG_T` 0 Grad oder darunter liegt UND fuer
den Morgen von heute Eis zu erwarten war (`schRechnen(true)` - neuer Parameter `fz` in schFenster/schRechnen erzwingt den Morgen
von heute auch nach 10 Uhr - ab SCH_OBEN_P oder Schnee). Steigt die Luft ueber 0 Grad, verschwindet es mit der naechsten Messung
(schOben laeuft bei jedem kzRender und je Minute). x-Schluessel "SCHEIBE|tag|<Zielmorgen>". Im Schatten sicher, in der Sonne kann
die Scheibe schon frei sein. Geprueft (Playwright, echte Daten 25.11., Uhr 10:16): geteilt und eigene Karte, Himmel/hell, 393/320
pt; eingespielte Luft +1,2 -> nichts, -0,4 -> noch Eis; 08:30 unveraendert. Nicht am iPhone geprueft.
v7.26 SCHEIBE TAGSUEBER NACH FEUCHTTEMPERATUR (Nutzer 25.11. 10:47, Norden 1,0 Grad ohne Scheiben-Hinweis: "ist die Scheibe
nicht mehr vereist?"; dann: "bei 1 Grad, wenn es leicht abtaut, grenzwertig, laesst sich leicht wegkratzen - wichtig ist der
Hinweis, wenn es hart festgefroren ist"). (1) DATEN: "Norden" bekommt Temperatur/Taupunkt/Bedeckung von NORDERNEY (03631, Insel,
Bright-Sky-Ersatzquelle), Norden-Leybuchtpolder (02763) misst keine Temperatur; MOSMIX fuer Norden lag zur selben Zeit bei -1,0 /
-0,7 Grad. Nicht geaendert (eigene Baustelle). (2) `schTagsDaten` (10-17 Uhr) zweistufig: Luft <= 0 -> "noch Eis / fest gefroren"
(eigene Karte mit Zusatz "Luft -3,0 °C"); Luft ueber 0 -> "Eis, weich / geht leicht ab", bis seit der kaeltesten Stunde der Nacht
(R.m.t) `SCH_TAU_KH` 0,7 Grad-Stunden FEUCHTTEMPERATUR ueber 0 zusammenkommen (`schTauSumme`: gemessene volle Stunden + die Messung
oben anteilig; MEINE Schaetzung: Reif ~0,15 mm = 50 kJ/m2 bei ~20 W/m2K). `schFeucht(T,Td)` loest die Psychrometergleichung
(Bisektion, ueber Eis unter 0 Grad): Norden 10:30 Luft 1,0 / Taupunkt -1,8 -> -0,07 Grad (taut nicht); Luft 3 / Taupunkt -5 ->
+0,10. Die Stull-Naeherung gab dort -0,5 (im Chat 10:49 so genannt - zu tief, die Aussage "taut kaum" bleibt). Sonne zaehlt nicht
(Auto im Schatten). "leicht zu kratzen" brach in der halben Karte um, darum "geht leicht ab" (gemessen 393/375/320 pt einzeilig).
Geprueft (`e/t728.py`, echte Daten 10:47 Norden/Erlental, eingespielte Messungen -0,4/-2 fest, 1,2/-1 weich, 2,5/1,0 und getaute
Stunden -> nichts), Himmel/hell, 393/320. Nicht am iPhone geprueft.
v7.27 (Nutzer 25.11. 23:10, zwei Bilder: Erlental "SCHEIBE Eis 95 % / schon jetzt", Norden "SCHEIBE Eis 95 % / ab ~18 Uhr" -
"wo ist der Unterschied?"): KEINER in der Sache, beide Scheiben sind seit dem Abend vereist - "ab ~18 Uhr" war ein TEXTFEHLER.
`schKachel` pruefte nur fuer den Morgen von HEUTE, ob der Frostbeginn schon vorbei ist ("seit"); fuer den naechsten Morgen (nach
10 Uhr) stand immer "ab", auch um 23 Uhr fuer 18 Uhr. Jetzt fuer beide Ziele: Beginn vorbei -> "seit ~18 Uhr", sonst "ab ~18 Uhr";
Grossansicht ebenso ("seit etwa 18 Uhr"). "schon jetzt" bleibt fuer Frost schon in der ERSTEN Nachtstunde des Fensters (17 Uhr,
`R.abend`) - die Scheibe war da vermutlich schon vor 17 Uhr kalt genug, eine Uhrzeit waere zu genau. Zahlen 25.11.: Erlental 17 Uhr
Oberflaeche -1,8 (abend), Norden 17 Uhr +0,1 / 18 Uhr -0,1 (knapp, darum 18 Uhr). Geprueft (`e/t730.py`, Uhr 23:10 und 17:30).
v7.28 (Nutzer zu v7.27: "ob wir uns diese Prognose ueberhaupt antun muessen - es geht nur darum, ob ich morgens Eis kratzen
muss"): Kachel "Scheibe" und Scheiben-Teil oben nennen keine Uhrzeit des Frostbeginns mehr ("seit ~18 Uhr", "schon jetzt", "ab ~3
Uhr", "seit gestern" - alles weg), sondern den Morgen, um den es geht: "Eis 95 % / Do frueh" bzw. "heute frueh" (vor 10 Uhr), wie
bisher schon bei "frei" und "Schnee". Grund neben dem Wunsch: der Beginn hing oft an Zehntelgrad (Norden 25.11.: 17 Uhr +0,1 / 18
Uhr -0,1 bei sigma 1,05 K) - eine Genauigkeit, die das Modell nicht hat. Die Grossansicht nennt den Beginn weiter ("seit etwa 18
Uhr", Kurve), die zweite Kachelansicht weiter die kaelteste Stunde. Tagsueber (10-17 Uhr) unveraendert "noch Eis / fest gefroren"
bzw. "Eis, weich". Geprueft (`e/t730.py`, Uhr 23:10 Norden/Erlental, 08:30 Erlental).
v7.29 AUTOSCHEIBE NACH FROSTPUNKT (Nutzer 26.11. morgens: "heute Morgen kein Eis auf den Autos im Erlental und Umgebung" -
die App hatte 95 % gesagt). URSACHE: bis v7.28 war das ZIEL "Oberflaeche (5 cm) unter 0 Grad" - das ist nicht "Eis". Reif setzt
sich erst ab, wenn die Oberflaeche unter den FROSTPUNKT der Luft faellt (Taupunkt ueber Eis). Station 01639, 10-Minuten-Werte (TM5_10,
TD_10): Nacht 24./25.11. Oberflaeche die ganze Nacht 1-3,5 K unter dem Frostpunkt (Wind 2-2,5 m/s, klar) -> Reif; Nacht 25./26.11.
Oberflaeche bis -4,4 Grad, Frostpunkt -4,6 (Luft 78-86 %, Wind 5 m/s), nur ein 10-Minuten-Wert darunter -> kein Reif. Ueber 350
Naechte Sep-Mai: 114 mit 5 cm unter 0, davon 21 OHNE 30 min unter dem Frostpunkt ("trocken gefroren", z. B. 24.12.2025 -5,9 Grad).
JETZT `schRechnen`: je Stunde `fp` = schFrostpkt(Td), Reifgrenze `rg` = min(fp, 0) (Taupunkt ueber 0: Tau, friert bei 0), Marge
`mg` = Oberflaeche - rg; P = Phi((SCH_P.rc - kleinste Marge)/rs), rc -0,25 K, rs 0,65 K (gemessen) bzw. Hypot(0,65; 0,8 + 0,05 K je
Stunde Vorlauf). Fit auf Brier, Ziel >= 30 min Oberflaeche unter rg: 0,040 gegen 0,058 mit der alten Regel, Klimatologie 0,195;
Kalibrierung: Marge unter -1 K 91 % Eis, -0,5..0 47 %, 0..1 9 %, ueber 2 K nie. Test Jun-Nov 2026 (79 Naechte, wenig Frost) neu 0,039
gegen alt 0,038 - ausserhalb der Stichprobe NICHT besser belegt, nur gleich. Der alte Feuchte-Abschlag (Oberflaeche > Taupunkt + 2 K)
entfaellt. Beginn (`R.ab`) = erste Stunde mit Marge <= rc. Grossansicht: gestrichelte Linie "Reif ab (Frostpunkt)" statt Taupunkt,
Tabellenzeile "Reif ab", Satz "Die Luft ist trocken: Reif erst unter ... - die Scheibe kommt nur knapp heran ... auf der Kippe" bzw.
"Gegen X Uhr liegt die Oberflaeche ... K unter der Reifgrenze". Ergebnis fuer die Nacht 25./26.11. mit Messwerten: Erlental Marge
+0,06 K -> "Eis 30 %" (Kachel; oben keine Karte, die braucht 50 %), Nacht 24./25. -> 95 %; Norden 26.11. 08:00 -> "frei". GRENZEN:
Frostpunkt aus dem Taupunkt in 2 m, die Feuchte an der Scheibe kann anders sein; Taupunkt-Vorhersage von MOSMIX hat eigene Fehler.
Nebenbei: Kommentar v7.26 korrigiert (Feuchttemperatur Norden -0,07, nicht -0,5). Auswertung: Scratchpad `frostsk/eis.py`,
`frost26/nacht.py`. Geprueft (`e/t732.py`, Uhr 26.11. 08:00 / 25.11. 08:30 / 25.11. 23:10, Erlental und Norden).
v7.30 (Nutzer 26.11., Bild Erlental 10:42 mit Kachel "TAUPUNKT -4,0° / Feuchte 78 %": "die Luftfeuchtigkeit hinschreiben und
unten drunter klein den Taupunkt - genau umgekehrt wie jetzt"): Kachel `taupunkt` (Schluessel bleibt, gespeicherte Auswahl gilt
weiter) zeigt "FEUCHTE / 78 % / Taupunkt -4,0°", im Pool "Luftfeuchte / Taupunkt". Ohne Feuchtewert wie bisher der Taupunkt als
Wert. Beschriftung "Feuchte" statt "Luftfeuchte": "LUFTFEUCHTE" (11 Zeichen) wurde bei 375 pt auf 10 px verkleinert und brach bei
320 pt um. Gemessen (`e/t733.py`): 393/375 pt einzeilig, 320 pt bricht "Taupunkt -4,0°" um wie Wind und Luftdruck daneben.
v7.31 (Nutzer 06.12., Bild Bangkok: "die lokale Uhrzeit klein irgendwo oben hinschreiben, wenn es nicht die eigene
Uhrzeit ist"): Bis v7.30 stand nur der Versatz "Ortszeit +6 h" am ENDE der Stationszeile und wurde bei langen Stationsnamen
abgeschnitten ("Ortszeit +..."). Jetzt steht die Uhrzeit des Orts VORN, fett: "Ortszeit 22:39 (+6 h) · Flughafen Bangkok
(VTBD) · 21,2 km" (`stationSchreiben`, `tzVersatzTxt` ersetzt `tzSuffix`), abgeschnitten wird hinten (bei 393 pt die
Entfernung). Nur wenn die Zone des Orts von der des Geraets abweicht (`tzFremd`); zu Hause unveraendert. `ortszeitTakt` (alle
5 s geprueft, schreibt nur bei neuer Minute, auch beim Zurueckkehren in die App) haelt sie aktuell. Flughafen-Zeile ohne Hoehe
ueber `st.dataset.mh`. Beim Scrollen (Himmel) ersetzt weiter "29° | Klar" die Zeile - dort steht keine Uhrzeit. Geprueft
(`e/t731.py`, `e/t731c.py`): Bangkok 393/320 pt Himmel und hell, New York (-6 h), Neu-Delhi (+4,5 h), Erlental ohne Ortszeit,
Uhr 3 min vorgedreht -> 22:39/22:40/22:42.
v7.32 DURCHSICHT (Nutzer 21.12.: "gucken, ob du in der aktuellen Version noch irgendetwas verbessern kannst oder Ideen hast").
(1) AKKU: seit v6.72 (13.11.) zeichnete die Seite im Ruhezustand 60-mal je Sekunde neu. `hiPruefen` nahm beim Umbau des Himmels die
alte Szene aus dem Dokument, die ENDLOSEN Web-Animationen ihrer Sterne liefen aber verwaist weiter (schon die Startszene hat welche,
auch unter geschlossener Decke) - und jeder Neubau in der Daemmerung brachte bis zu 140 weitere. Jetzt `hiSzeneWeg(s)`: erst
`_fa.cancel()`, dann entfernen. Gemessen (Chromium ohne GPU, bedeckt, Ruhe): Hauptfaden 33 -> 3 %, 180 -> 14 Bilder in 3 s; klare
Nacht nach einem Neubau 289 -> 0 verwaiste Animationen, Sterne funkeln weiter. REGEL: wer ein Element mit `iterations:Infinity`
entfernt, beendet vorher die Animation; `document.getAnimations()` zeigt verwaiste NICHT an (darum fiel es nie auf) - gefunden ueber
die Ablaufspur ("Commit" je Sekunde) und Eingrenzen der Versionskopien. Glanz des Knopfs "Uebernehmen" endet nach 60 Umlaeufen.
(2) Boeenpfeil der Stundenleiste zeigt jetzt die Richtung, in die der Wind weht (`svgBoe(d)`, vorher immer nach NO, auch bei Ostwind);
ohne Richtung zwei Windstriche. (3) Temperaturverlauf: unter den Schildern des Cursors keine Beschriftung mehr ("jetzt", "Mo", "Di"
schauten angeschnitten hervor), jetzt-Linie in den dunklen Ansichten hell. (4) UV-Hinweis "Der Abruf haengt / x h alt" nur, wenn
mindestens 60 min TAGESLICHT fehlen (nachts ruht der Abruf mit Absicht). (5) Regenbilanz: 0,05-0,2 mm heisst "Heute nur ein paar
Tropfen." statt "Heute noch trocken." unter "heute 0,1 mm gefallen". (6) Regen im Umkreis: Standortpunkt aus den Koordinaten des Orts
(`radolanGitter`, gegen radolan_regen.py gleich) - war fest Erlental, in Huettenberg und Norden rund 0,9 km daneben; "Verteilung"
erst ab 1 mm Spanne mit voller Tiefe; Titel, Massstab, Windrose in den dunklen Ansichten lesbar. (7) Besondere Ereignisse:
Supermonde und Blaue Monde der naechsten 100 Tage (`mondEreignisse`, am 21.12. fehlte der vom 24.12.), dazu die kleine
Mondfinsternis 12.01.2028 (PyEphem: 5:13 MEZ, 6 %); Liste 6 statt 5. (8) Taupunkt unter 10 Grad: "Luft gesaettigt" (ab 97 %) bzw.
"nicht schwuel" statt "angenehm trocken" neben 100 % Feuchte. (9) Sonnenstunden "0 h" statt "-", wenn Daten da sind; Wort
"Sommerzeit" im Vitamin-D-Bild im Dunklen lesbar; haengende Punkte in der BfS-Notiz weg. Geprueft (Playwright, echte Daten):
Erlental Himmel 393, Huettenberg hell 393, Norden dunkel 320; UV-Hinweis mit abgeschnittener Stationsdatei. Nicht am iPhone geprueft.
PRUEFSTAND: Chromium kommt im neuen Container DIREKT ins Netz (kein netz2 mehr noetig), Playwright nur unter Node.
v7.33 WAECHTER (Nutzer 21.12.: "fang mit dem Waechter fuer die Datenabrufe an"): `waechter.py` + `waechter.yml` (05/11/17/21:23 UTC,
von GitHub oft Stunden spaeter gestartet) pruefen zehn Dinge und schreiben `waechter.json` auf main: Regensummen (Alter <= 8 h),
Sonnenmessung (4 h, nachts 15 h), Pollen (72 h), BfS-Achse (48 h), UV-Klarcheck (letzter Erfolg <= 54 h), UV-Prognose (84 h),
Radar-Eichung (48 h), Muellkalender Norden (Termine noch >= 14 Tage bei 80 % der Kalender UND Erfolg <= 9 Tage), BfS-Stationsliste (40 Tage),
Veroeffentlichung (Pages und version.json = Repo). Schwellen = groesste Luecke im Normalbetrieb plus Reserve, gemessen 21.12. (Radar 6 h,
Pollen 37 h, Achse 26 h, Eichung 28 h). Moeglichst das ERGEBNIS pruefen, nicht den gruenen Haken. Geschrieben wird nur bei Aenderung
oder nach 20 h (Lebenszeichen). GEGENPROBE an der Vergangenheit (`--jetzt 2026-11-12T18:00Z`): Klarcheck-Ausfall (ab 10.11.) waere am 12.11.
gemeldet worden, Muellkalender (ab 30.11.) am 02.12. ANZEIGE (`WT`/`wt*` vor `renderAlerts`): gelbe Karte in `#alerts` hinter den
Warnungen, x bis zum naechsten Tag oder bis etwas Neues ausfaellt (`waechterWeg`); nur wo eingeschaltet (`waechter`="1", Einstellungen >
Technik, Voreinstellung AUS - andere Nutzer koennen damit nichts anfangen); dort auch der Stand und "Testmeldung oben (20 s)". Ist
waechter.json aelter als 60 h, meldet die App den Waechter selbst. WARUM NICHT GITHUB-MAIL: alle geplanten Laeufe haben den Nutzer als
actor, die Fehlermails gingen also an sein Konto - 41 Tage ohne Wirkung. NEUER ABRUF: in `PRUEF` (waechter.py) eintragen, Schwelle aus den
bisherigen Luecken messen. Geprueft (Playwright): aus/an, ein und zwei Ausfaelle, alles gut, Waechter stumm, x, Neuladen, naechster Tag,
Vorschau; Himmel/hell/dunkel, 393/320 pt. Nicht am iPhone geprueft.
v7.34 ANSCHLUSS DER VORHERSAGE AN DIE MESSUNG (Nutzer 21.12.): `anschluss()` / `anschlussAnwenden()` / `ANS`. Fehler = Messung minus
MOSMIX DERSELBEN Station zur Zeit der Messung (Bright Sky `/weather?source_id=<Vorhersagequelle>` gibt die reine Vorhersage auch fuer die
letzten Stunden heraus, linear interpoliert), dazu exp(-h/7) auf alle Vorhersagezeilen von `chartRows`: Stundenleiste, Temperaturverlauf,
Autoscheibe. Taupunkt mit eigenem Fehler, nie ueber der Temperatur. Rohwerte `r._tRoh`/`r._dRoh`. GEMESSEN: Giessen 21 Tage Herbst (Zweig
ruc-daten) und ohne Nachstellen 75 Stationen am 20./21.12. (31 050 Paare): MAE nach 1/2/3/4 h 0,62/0,64/0,65/0,66 -> 0,33/0,45/0,53/0,58,
besser an 74/73/64/52 von 75 Stationen, ab ~6 h kein Gewinn, kein Schaden. tau 6-7 am besten (Dezember 7, Giessen 10 bei flachem
Optimum). Taupunkt 0,57 -> 0,30 nach 1 h. Uebertragung auf einen Nachbarort bis 35 km: Faktor 0,92 (`ANS_MAX_KM`). SOMMER NICHT GEPRUEFT -
`python3 tools/anschluss_pruefen.py` (~1 min) wiederholt den Vergleich mit den letzten zwei Tagen.
ORTSSTUFE, kein Vorhersagefehler: Norden 21.12. "jetzt 6,5 / 23 Uhr 4,9" - gemessen auf NORDERNEY, Vorhersage fuer Norden-Leybuchtpolder;
gegen die Vorhersage FUER Norderney lag die Messung nur 0,3 Grad daneben. Die Stufe bleibt (6,5 -> 5,2). Daten dazu (Paare bis 100 m
Hoehenunterschied, 20-35 km, nur 6 Paare): Messung der Nachbarstation als Wert fuer den Ort 1,06 Grad daneben, Messung + Unterschied der
beiden Vorhersagen 0,53 - dem Nutzer als naechster Schritt angeboten (oben "~5,2 geschaetzt" statt 6,5). NEBENFUND: die Stationszeile nannte in Norden
02763 Leybuchtpolder (misst nur Regen), die Temperatur kommt per `fallback_source_ids` von Norderney - jetzt steht die Station der
Temperatur da (`pt._tQ`). Bright Sky fuehrt je WMO-Nummer auch ABGELAUFENE Vorhersagequellen (Giessen 53136, HTTP 404) - `last_record`
in der Zukunft verlangen. BEOBACHTUNG fuer spaeter: Open-Meteo best_match lag in Giessen bei der Temperatur besser als MOSMIX (1 h 0,55 gegen
0,66, 6 h 0,72 gegen 0,96, 13 h 0,95 gegen 1,12) - die Stundenleiste nutzt MOSMIX. Stand der Korrektur: Einstellungen > Technik.
Geprueft (Playwright): Erlental, Huettenberg, Norden, Berlin, Buenos Aires (ohne Anschluss), Messung um +2 / -2 Grad verstellt, stilles Nachladen
ohne Aufflackern der Rohwerte; Himmel/hell/dunkel. Nicht am iPhone geprueft.
v7.35 GESCHAETZTE TEMPERATUR FUER ORTE OHNE STATION (Nutzer 21.12.: "ja, zeig fuer Norden oben den geschaetzten Wert an"): `SZ` / `sz*` vor
`tryCurrent`. Steht die Station, von der die Temperatur kommt, mindestens `SZ_KM` 12 km weg (Norden: Norderney 13,6), rechnet die App
T = OM(Ort) + Summe w * (Messung - OM(Station)), w ~ 1/Abstand^2, ueber die bis zu vier naechsten Stationen mit Thermometer (50 km). Taupunkt
ebenso. Gilt fuer die GANZE Reihe der letzten 74 h (Stundenleiste, "Heute bisher", "als gestern", Temperaturverlauf), Rohwerte `r._tM`/`r._dM`; in
den ersten 12 h der Reihe laeuft sie sanft ein (davor stehen die 30 Tage Messung). Oben "~6,4 Grad", Abzeichen "Geschaetzt · DWD", Stationszeile
"Geschaetzt aus 4 Stationen · Norderney 6,5 Grad", Liste der Stationen unter Einstellungen > Technik. Wind, Sicht, Druck bleiben gemessen. Die
Vorhersage (v7.34) schliesst dann an den SCHAETZWERT an, gegen die Vorhersage des Orts: 1 h 0,95 -> 0,78, 6 h 0,93 -> 0,87.
GEPRUEFT (`tools/schaetzung_pruefen.py nord|sued [taupunkt]`, ~30 s): jede Station einmal weggelassen, 22.11.-20.12.2026: Norden 62 Orte naechste
Messung 0,67, reines Mittel 0,50, App 0,38 (62 von 62 besser), mit OM vom Vortag 0,47 (vorsichtige Grenze: OM kennt evtl. die weggelassene
Station); Nordseekueste 0,74 -> 0,43; Sueden/Alpen 59 Orte 1,37 -> 0,73. SOMMER (Seewind) NICHT GEPRUEFT.
VERWORFENE FORMEL: Messung + Unterschied der MOSMIX-Vorhersagen Ort minus Station (so angekuendigt, "etwa 5,2 Grad"). MOSMIX-Punkte mit Messung
werden laufend nachgezogen, Punkte ohne (E103 Norden-Leybuchtpolder) nicht: am 21.12. 22 UTC massen Norderney, Emden, Wittmund, Borkum 6,4-6,6,
E103 sagte 4,9. Ueber 10 Tage ist E103 NICHT zu kalt (Mittel gleich Norderney), nur in den ersten ~24 h.
Abrufe: sources, je Station /weather 74 h, eine Open-Meteo-Abfrage (6 Punkte, 3 h gueltig); `ortSzCache` je Ort (hoechstens 4), 15 min frisch, beim
Start sofort die letzte Schaetzung. Haengt Open-Meteo laenger als 0,7 s, gilt das reine Mittel (nur wenn alle Stationen innerhalb 60 m Hoehe), das
Gelaende kommt nach (`SZ.nach`). `leer` = Stationen ohne Thermometer. OFFEN (alt): in den Bergen mischt Bright Sky Stationen - bei 47,55/10,0 kommt
die Stundenreihe von 1280 m, der Live-Wert von 508 m (-1,2 neben 3,1 Grad); SZ greift dort nicht (naechste Station 5,6 km).
Geprueft (Playwright): Norden Himmel/hell/dunkel 393/320 pt, ohne Open-Meteo, verzoegert, Neuladen, stilles Nachladen, 5-min-Pfad; Erlental,
Huettenberg (10,8 km) und Kiel unveraendert gemessen. Nicht am iPhone geprueft.
v5.26 (Nutzer: "auf Regen jetzt tippen soll das Diagramm oben aufgehen, nicht nach
unten verweisen"): `regen.gross()` -> `kzNowGross(_kz.nowcast)`: die 25 Radarschritte
gross, FESTE Skala 1/2/5/10... mm/h (nicht relativ zur Spitze wie in Kachel und
Abschnitt - gross ist Platz fuer eine Achse), Farben `regenFarbe`, Uhrzeiten alle
30 min ("jetzt" linksbuendig), Tag/Nacht-Hintergrund, Text = Ueberschrift und Zeile
des Abschnitts (`_kz.nowcast.summary/detail`, neu mitgegeben) plus "In den 2 Stunden
40 min Regen, zusammen ~1,1 mm" bzw. "Durchgehend Regen". Knopf "Radarkarte" ->
`radarSec`. Auch bei "Trocken" geht das Fenster auf (flache Linie, Text "Kein Regen").
