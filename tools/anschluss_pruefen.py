#!/usr/bin/env python3
"""Gilt der Anschluss der Vorhersage an die Messung noch (index.html, ANS_TAU = 7 h)?

Holt die MOSMIX-Laeufe der letzten zwei Tage (mehr haelt der DWD nicht vor) fuer rund 75 deutsche Stationen und die Messungen
von Bright Sky und vergleicht je Vorlaufstunde: rohe Vorhersage gegen Vorhersage + Fehler von jetzt x exp(-h/tau).
"Steig." = Anteil des Fehlers, der nach h Stunden noch da ist - soll nahe exp(-h/7) liegen (0,87 / 0,75 / 0,65 / 0,56 ...).
Geprueft wurde bisher nur Herbst und Dezember 2026; im Sommer (Gewitter, starke Tagesgaenge) nachsehen.

Aufruf: python3 tools/anschluss_pruefen.py      (~1 min, braucht numpy)
"""
import urllib.request,zipfile,io,re,json,datetime as dt,numpy as np,os
from concurrent.futures import ThreadPoolExecutor
import tempfile; S=tempfile.mkdtemp()+'/'
J=dt.datetime.now(dt.timezone.utc).replace(minute=0,second=0,microsecond=0)
W="10015 10020 10022 10035 10046 10055 10091 10113 10129 10147 10162 10184 10200 10224 10249 10264 10270 10291 10315 10338 10348 10361 10379 10384 10393 10400 10410 10427 10438 10444 10453 10469 10488 10499 10501 10506 10513 10526 10532 10542 10544 10548 10554 10567 10577 10582 10609 10616 10628 10637 10655 10671 10675 10685 10688 10708 10724 10727 10729 10738 10763 10771 10776 10788 10803 10815 10818 10836 10852 10865 10870 10875 10895 10908 10929 10946 10948 10961 10962".split()
L=[t.strftime('%Y%m%d%H') for t in (J-dt.timedelta(hours=k) for k in range(48,3,-1)) if t.hour%6==3]
Z=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(dt.timezone.utc)
def hol(u,f):
    p=S+f
    if not os.path.exists(p):
        try: b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'wetter-app'}),timeout=25).read()
        except Exception: b=b''
        open(p,'wb').write(b)
    return open(p,'rb').read()
def st(w):
    o=hol(f"https://api.brightsky.dev/weather?wmo_station_id={w}&date={J-dt.timedelta(hours=48):%Y-%m-%dT%H:%MZ}&last_date={J:%Y-%m-%dT%H:%MZ}",f"o{w}.json")
    try: j=json.loads(o); q={s['id']:s['observation_type'] for s in j['sources']}
    except Exception: return []
    ob={Z(x['timestamp']):x['temperature'] for x in j['weather'] if x['temperature'] is not None and q[x['source_id']]!='forecast'}
    out=[]
    for l in L:
        b=hol(f"https://opendata.dwd.de/weather/local_forecasts/mos/MOSMIX_L/single_stations/{w}/kml/MOSMIX_L_{l}_{w}.kmz",f"{l}_{w}.kmz")
        if not b: continue
        x=zipfile.ZipFile(io.BytesIO(b)); x=x.read(x.namelist()[0]).decode('latin-1')
        t=[Z(a) for a in re.findall(r'<dwd:TimeStep>([^<]+)',x)][:40]; m=re.search(r'elementName="TTT">\s*<dwd:value>([^<]+)',x)
        if not m: continue
        v=[None if a=='-' else float(a)-273.15 for a in m.group(1).split()][:40]; fc=dict(zip(t,v)); I=dt.datetime.strptime(l,'%Y%m%d%H').replace(tzinfo=dt.timezone.utc)
        for n in range(2,8):
            t0=I+dt.timedelta(hours=n)
            if fc.get(t0) is None or t0 not in ob: continue
            e0=ob[t0]-fc[t0]
            for h in range(1,13):
                t1=t0+dt.timedelta(hours=h)
                if fc.get(t1) is not None and t1 in ob: out.append((int(w),h,e0,ob[t1]-fc[t1],int(l)))
    return out
with ThreadPoolExecutor(8) as e: X=np.array([r for q in e.map(st,W) for r in q],float)
print('Stationen',len(set(X[:,0])),'Paare',len(X))
print(' h   n    Steig. | MAE roh  exp(-h/7)  exp(-h/4) exp(-h/12)  | Stationen besser/schlechter (tau 7)')
for h in range(1,13):
    m=X[:,1]==h; x,y=X[m,2],X[m,3]; f=lambda T:np.abs(y-np.exp(-h/T)*x)
    s=X[m,0]; g=np.array([(np.abs(y)-f(7))[s==k].mean() for k in set(s)])
    print(f'{h:2d} {m.sum():5d}  {(x@y)/(x@x):5.2f} |  {np.abs(y).mean():.2f}    {f(7).mean():.2f}       {f(4).mean():.2f}      {f(12).mean():.2f}     | {(g>0).sum()}/{(g<0).sum()}')
