#!/usr/bin/env python3
"""Wie gut ist die geschaetzte Temperatur fuer Orte ohne eigene Station (index.html, SZ, seit v7.35)?

Jede Station einer Gegend wird einmal weggelassen und aus den bis zu vier naechsten (ab 12 km Abstand) geschaetzt:
T = OM(Ort) + Summe w * (Messung - OM(Station)), w ~ 1/Abstand^2. Verglichen mit der naechsten Messung (= was die App bis v7.34
zeigte), dem reinen Mittel und der vorsichtigen Fassung mit der Open-Meteo-Vorhersage vom Vortag (die kennt die weggelassene
Station sicher nicht). Bisher geprueft: 22.11.-20.12.2026, Norden 0,63 -> 0,39 Grad, Sueden/Alpen 1,37 -> 0,73. IM SOMMER NACHSEHEN
(Seewind an der Kueste).

Aufruf: python3 tools/schaetzung_pruefen.py [nord|sued] [taupunkt]      (~30 s, braucht numpy; letzte 28 Tage)
"""
import json, math, sys, time, urllib.request, datetime as dt, numpy as np
from concurrent.futures import ThreadPoolExecutor
SUED = 'sued' in sys.argv; F1 = 'dew_point' if 'taupunkt' in sys.argv else 'temperature'; F2 = F1 + '_2m'; LR = 0 if 'taupunkt' in sys.argv else .0065
E1 = dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1); A1 = E1 - dt.timedelta(days=28)
def get(u, to=40): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'wetter-app'}), timeout=to).read())
Z = lambda q: int(dt.datetime.fromisoformat(q.replace('Z', '+00:00')).timestamp())
km = lambda a, b: math.hypot((a[0]-b[0])*111.3, (a[1]-b[1])*111.3*math.cos(math.radians(a[0])))
P = {}
def umkreis(q):
    try: return get(f"https://api.brightsky.dev/sources?lat={q[0]}&lon={q[1]}&max_dist=110000")['sources']
    except Exception: return []
with ThreadPoolExecutor(8) as e:
    for L in e.map(umkreis, [(a, b) for a in ((47.6, 48.4) if SUED else (53.2, 54.3)) for b in (7.2, 8.9, 10.6, 12.3, 13.6)]):
        for x in L:
            if x['wmo_station_id'] and x['observation_type'] in ('current', 'synop') and (x['last_record'] or '') > f'{E1}' and (x['lat'] < 48.6 if SUED else x['lat'] > 52.9):
                P.setdefault(x['wmo_station_id'], (x['lat'], x['lon'], x['height'] or 0, x['station_name']))
N = sorted(P)
def mess(w):
    try:
        x = get(f"https://api.brightsky.dev/weather?wmo_station_id={w}&date={A1}&last_date={E1}"); q = {r['id']: r for r in x['sources']}
        return w, {Z(r['timestamp']): r[F1] for r in x['weather'] if q[r['source_id']]['observation_type'] != 'forecast' and not (r.get('fallback_source_ids') or {}).get(F1) and r[F1] is not None}
    except Exception: return w, {}
def modell(L):
    for _ in range(6):
        try:
            j = get("https://previous-runs-api.open-meteo.com/v1/forecast?latitude=" + ",".join(str(P[w][0]) for w in L) + "&longitude=" + ",".join(str(P[w][1]) for w in L) + f"&hourly={F2},{F2}_previous_day1&start_date={A1}&end_date={E1}&timeformat=unixtime")
            return {w: dict(zip(x['hourly']['time'], zip(x['hourly'][F2], x['hourly'][F2+'_previous_day1']))) for w, x in zip(L, j)}
        except Exception as f: err = f; time.sleep(1.5)
    print('Open-Meteo:', err); return {}
with ThreadPoolExecutor(16) as e: B = {w: x for w, x in e.map(mess, N) if len(x) > 400}
G = sorted(B); M = {}
with ThreadPoolExecutor(4) as e:
    for m in e.map(modell, [G[i:i+25] for i in range(0, len(G), 25)]): M.update(m)
G = [w for w in G if w in M]; T = sorted({t for w in G for t in B[w]}); ix = {t: i for i, t in enumerate(T)}
def reihe(d, k=None):
    a = np.full(len(T), np.nan)
    for t, v in d.items():
        v = v if k is None else v[k]
        if t in ix and v is not None: a[ix[t]] = v
    return a
O = {w: reihe(B[w]) for w in G}; M0 = {w: reihe(M[w], 0) for w in G}; M1 = {w: reihe(M[w], 1) for w in G}; R = []
for b in G:
    nb = sorted((km(P[b], P[a]), a) for a in G if a != b and 12 <= km(P[b], P[a]) < 50)[:4]
    if len(nb) < 2 or nb[0][0] >= 28: continue
    h = np.array([LR*(P[a][2]-P[b][2]) for _, a in nb])[:, None]; A = np.array([O[a] for _, a in nb]); ok = ~np.isnan(A)
    w = np.array([1/d**2 for d, _ in nb])[:, None]*ok; w = w/np.where(w.sum(0) > 0, w.sum(0), np.nan)
    s = lambda X: np.nansum(np.where(ok, X, 0)*w, 0); y = O[b]
    V = np.array([A[0]-y, s(A+h)-y, s(A)+M0[b]-s(np.array([M0[a] for _, a in nb]))-y, s(A)+M1[b]-s(np.array([M1[a] for _, a in nb]))-y]); V[:, np.isnan(V).any(0)] = np.nan
    R.append((P[b][3], P[nb[0][1]][3], nb[0][0], V))
X = np.concatenate([r[3] for r in R], 1); X = X[:, ~np.isnan(X[0])]
print(f"{'Sueden' if SUED else 'Norden'}, {F1}, {A1} bis {E1}: {len(R)} Orte, {X.shape[1]} Stunden")
for n, v in zip(('naechste Messung', 'reines Mittel', 'mit Open-Meteo (App)', 'mit Open-Meteo vom Vortag'), X):
    print(f'  {n:26s} mittlerer Fehler {np.abs(v).mean():.2f}   5 % der Stunden schlechter als {np.percentile(np.abs(v), 95):.1f}')
print('  App besser als naechste Messung an', sum(np.nanmean(np.abs(r[3][2])) < np.nanmean(np.abs(r[3][0])) for r in R), 'von', len(R), 'Orten')
