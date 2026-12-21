#!/usr/bin/env python3
"""Waechter fuer die Datenabrufe (Nutzer 21.12.2026) -> waechter.json, das die App liest.

Anlass: uv_klarcheck.py brach vom 10.11. bis 20.12.2026 jeden Tag ab, muell_aurich.py seit 30.11. jede Woche - niemand
merkte es. GitHubs Fehlermails gehen an das Konto des Nutzers und haben nicht geholfen, darum steht die Meldung in der App
(Einstellungen > Technik > Waechter).

Geprueft wird moeglichst das ERGEBNIS (Alter der Daten), sonst der letzte erfolgreiche Lauf - ein gruener Lauf, der nichts
liefert, faellt so auch auf. Die Schwellen liegen ueber der groessten Luecke im Normalbetrieb (gemessen 21.12.2026: Radar 6 h,
Pollen 37 h, BfS-Achse 26 h, Radar-Eichung 28 h, Klarcheck 27 h).

waechter.json wird nur geschrieben, wenn sich ein Zustand aendert oder der letzte Stand aelter als LEBENSZEICHEN_H ist. Bleibt
das Lebenszeichen aus, meldet die App den Waechter selbst.

Aufruf: python3 waechter.py [--jetzt 2026-11-13T12:00Z] [--trocken]
        --jetzt: nur die Pruefungen ueber Laeufe, als waere es dieser Zeitpunkt (Gegenprobe an der Vergangenheit)
"""
import datetime as dt, json, os, re, sys, time, urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "luperttrading-lab/wetter")
API = "https://api.github.com/repos/" + REPO
SEITE = "https://luperttrading-lab.github.io/wetter/"
ROH = "https://raw.githubusercontent.com/" + REPO + "/"
DATEI = "waechter.json"
LEBENSZEICHEN_H = 20
UTC = dt.timezone.utc


def hol(url, api=False):
    h = {"User-Agent": "wetter-app waechter", "Cache-Control": "no-cache"}
    if api:
        h["Accept"] = "application/vnd.github+json"
        tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if tok:
            h["Authorization"] = "Bearer " + tok
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40) as f:
                return f.read()
        except Exception:
            if i == 2:
                raise
            time.sleep(4 * (i + 1))


def zeit(s):
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def datei(name):
    return json.load(open(name, encoding="utf-8"))


def std(jetzt, t):
    return (jetzt - t).total_seconds() / 3600


# --- Pruefungen: liefern (ok, seit [Zeit des letzten guten Stands], Text) ----------------------------------------------

def laeufe(wf, jetzt, grenze_h, probe=False):
    """Letzter erfolgreicher Lauf hoechstens grenze_h alt. Abgebrochene Laeufe zaehlen nicht."""
    q = "/actions/workflows/%s.yml/runs?per_page=1&status=success" % wf
    if probe:
        q += "&created=%3C" + jetzt.strftime("%Y-%m-%dT%H:%M:%SZ")
    r = json.loads(hol(API + q, True)).get("workflow_runs") or []
    if not r:
        return False, None, "kein erfolgreicher Lauf gefunden"
    t = zeit(r[0]["updated_at"])
    return std(jetzt, t) <= grenze_h, t, "kein erfolgreicher Lauf"


def radolan(jetzt):
    t = zeit(datei("radolan.json")["aktualisiert"])
    return std(jetzt, t) <= 8, t, "keine neuen Radarsummen"


def solar10(jetzt):
    t = zeit(json.loads(hol(ROH + "daten/solar10/stationen.json?t=%d" % time.time()))["aktualisiert"])
    ruhe = jetzt.hour >= 21 or jetzt.hour < 8        # nachts (21-04 UTC) ruht der Abruf mit Absicht
    return std(jetzt, t) <= (15 if ruhe else 4), t, "keine neuen 10-Minuten-Werte"


def pollen(jetzt):
    m = re.match(r"(\d{4}-\d\d-\d\d) (\d\d):(\d\d)", datei("pollen.json")["stand"])
    t = dt.datetime.fromisoformat("%sT%s:%s+01:00" % m.groups())
    return std(jetzt, t) <= 72, t, "kein neuer Pollenindex"


def bfs_achse(jetzt):
    t = zeit(datei("bfs-achse.json")["stand"])
    return std(jetzt, t) <= 48, t, "keine neuen Achsenwerte vom BfS"


def uv_prognose(jetzt):
    tag = max(k for k, v in datei("uv_prognose_log.json").items() if re.match(r"\d{4}-", k) and (v.get("abends") or v.get("morgens")))
    t = zeit(tag + "T12:00:00Z")
    return std(jetzt, t) <= 84, t, "keine neuen Eintr\u00e4ge"


def muell(jetzt):
    """Wichtiger als der letzte Lauf: reichen die gespeicherten Termine noch zwei Wochen?"""
    from muell_aurich import kal_auf
    d = datei("muell-aurich.json")
    enden = sorted(kal_auf(t, d["fr"])[-1][0] for t in d["t"] if t)
    bis = (jetzt + dt.timedelta(days=14)).strftime("%Y%m%d")
    knapp = [e for e in enden if e < bis]
    if len(knapp) > 0.2 * len(enden):
        e = enden[len(enden) // 2]
        return False, zeit(d["stand"]), "die Termine reichen nur noch bis etwa %s.%s." % (e[6:], e[4:6])
    return laeufe("muell-aurich", jetzt, 9 * 24)


def seite(jetzt):
    """Liefern GitHub Pages und version.json die Fassung, die im Repo liegt?"""
    v = re.search(r'class="ver">v([\d.]+)<', open("index.html", encoding="utf-8").read()).group(1)
    c = json.loads(hol(API + "/commits?path=index.html&per_page=1", True))
    t = zeit(c[0]["commit"]["committer"]["date"])
    m = re.search(rb'class="ver">v([\d.]+)<', hol(SEITE + "?nc=%d" % time.time()))
    live = m.group(1).decode() if m else "?"
    vj = datei("version.json").get("version")
    if live == v and vj == v or std(jetzt, t) <= 2:
        return True, t, ""
    return False, t, ("online steht v%s statt v%s" % (live, v)) if live != v else ("version.json nennt v%s statt v%s" % (vj, v))


PRUEF = [
    ("radolan", "Regensummen (Radar)", radolan),
    ("solar10", "Sonnenmessung (10 Minuten)", solar10),
    ("pollen", "Pollenflug", pollen),
    ("bfs-achse", "UV-Achse (BfS)", bfs_achse),
    ("uv-klarcheck", "UV-Klarcheck", lambda j: laeufe("uv-klarcheck", j, 54)),
    ("uv-prognose", "UV-Prognosevergleich", uv_prognose),
    ("regen-radar", "Radar-Eichung", lambda j: laeufe("regen-radar", j, 48)),
    ("muell-aurich", "M\u00fcllkalender Norden", muell),
    ("bfs-stationen", "BfS-Stationsliste", lambda j: laeufe("bfs-stationen", j, 40 * 24)),
    ("seite", "Ver\u00f6ffentlichung der App", seite),
]


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") if t else None


def main():
    if "--jetzt" in sys.argv:
        j = zeit(sys.argv[sys.argv.index("--jetzt") + 1])
        for wf, h in (("uv-klarcheck", 54), ("regen-radar", 48), ("muell-aurich", 9 * 24), ("bfs-stationen", 40 * 24)):
            ok, t, txt = laeufe(wf, j, h, True)
            print("%s  %-14s %s  letzter Erfolg %s" % (iso(j), wf, "ok   " if ok else "ALARM", iso(t)))
        return
    jetzt = dt.datetime.now(UTC)
    try:
        alt = datei(DATEI)
    except Exception:
        alt = {}
    frueher = {p["id"]: p for p in alt.get("p", [])}
    out = []
    for id_, name, f in PRUEF:
        vor = frueher.get(id_, {})
        try:
            ok, seit, txt = f(jetzt)
            e = {"id": id_, "name": name, "ok": bool(ok)}
            if not ok:
                e.update(seit=iso(seit), text=txt)
        except Exception as x:                      # die Pruefung selbst scheitert: erst beim zweiten Mal in Folge melden
            n = vor.get("fehler", 0) + 1
            e = {"id": id_, "name": name, "ok": n < 2, "fehler": n}
            if n >= 2:
                e.update(seit=vor.get("seit") or iso(jetzt), text="Pr\u00fcfung nicht m\u00f6glich (%s)" % type(x).__name__)
            print("Pruefung", id_, "gescheitert:", repr(x)[:200])
        out.append(e)
        print("%-14s %s %s %s" % (id_, "ok   " if e["ok"] else "ALARM", e.get("seit", ""), e.get("text", "")))
    gleich = out == alt.get("p")
    if gleich and std(jetzt, zeit(alt["stand"])) < LEBENSZEICHEN_H:
        print("unveraendert")
        return
    if "--trocken" in sys.argv:
        print(json.dumps(out, ensure_ascii=False))
        return
    json.dump({"stand": iso(jetzt), "p": out}, open(DATEI, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("geschrieben")


if __name__ == "__main__":
    main()
