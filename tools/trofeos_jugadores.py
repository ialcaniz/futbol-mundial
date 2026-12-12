# Genera trofeos-jugadores.json: títulos de cada jugador (con ID de ESPN en Wikidata) en las competiciones de TROPHIES.
# Wikidata limita el tiempo de consulta por usuario, así que se hace aquí una vez (≈20 min) y la web solo descarga el archivo.
# Uso: python tools/trofeos_jugadores.py [--todo]   (retoma lo que falte; --todo lo descarga todo de nuevo)
import json, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

RAIZ = __file__.replace('\\', '/').rsplit('/tools/', 1)[0]
html = open(RAIZ + '/index.html', encoding='utf-8').read()
bloque = html[html.index('const TROPHIES=['):html.index('];', html.index('const TROPHIES=['))]
COMPS = re.findall(r"\['(Q\d+)','[^']*','[^']*',(\d)", bloque)  # [(QID, nacional)]
CTRY = {'Q235': 'Q142', 'Q16': 'Q30', 'Q664': 'Q408', 'Q347': 'Q39'}  # igual que en la web

CONSULTA = '''SELECT ?sLabel ?d ?e ?pLabel ?st ?en ?b ?wc ?cc WHERE { ?s wdt:P3450 wd:%s; wdt:P1346 ?w.
  OPTIONAL{?s wdt:P582 ?d0} OPTIONAL{?s wdt:P580 ?d1} OPTIONAL{?s wdt:P585 ?d2} BIND(COALESCE(?d0,?d1,?d2) AS ?d) FILTER(BOUND(?d))
  ?m ps:P54 ?w; pq:P580 ?st. ?p p:P54 ?m; wdt:P3681 ?e. OPTIONAL{?m pq:P582 ?en} OPTIONAL{?p wdt:P569 ?b}
  FILTER(YEAR(?st)<=YEAR(?d) && (!BOUND(?en) || YEAR(?en)>=YEAR(?d)))
  OPTIONAL{?w wdt:P17 ?wc} OPTIONAL{wd:%s wdt:P17 ?cc}
  SERVICE wikibase:label{bd:serviceParam wikibase:language "es,en"} }'''

def sparql(q):
    url = 'https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={'User-Agent': 'FutbolMania-trofeos/1.0 (sitio estático de fútbol)', 'Accept': 'application/sparql-results+json'})
    for intento in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)['results']['bindings']
        except Exception as e:
            espera = 70 * (intento + 1)
            print(f'  error {e}; reintento en {espera} s', flush=True)
            time.sleep(espera)
    return None

v = lambda r, k: r.get(k, {}).get('value', '')
qid = lambda s: s.rsplit('/', 1)[-1] if s else ''

def fecha(s, fin=False):
    if not s: return None
    try: d = datetime.fromisoformat(s.replace('Z', '+00:00'))
    except ValueError: return None
    if s[5:19] == '01-01T00:00:00':  # solo año: los fichajes van de julio a junio
        return datetime(d.year, 6 if fin else 7, 30 if fin else 1, tzinfo=timezone.utc)
    return d

def temporada(label, d):
    m = re.search(r'(\d{4})\s*[-–/]\s*(\d{2,4})|\b(\d{4})\b', label or '')
    if m: return f'{m[1]}-{m[2][-2:]}' if m[1] else m[3]
    return (d or '?')[:4]

def mismo_pais(a, b):
    x, y = qid(a), qid(b)
    return not x or CTRY.get(x, x) == CTRY.get(y, y)

def guardar():
    salida = {'t': datetime.now(timezone.utc).strftime('%Y-%m-%d'), 'c': [q for q, _ in COMPS], 'ok': sorted(hechas),
              'p': [[e, n, [[c, ','.join(sorted(ts, reverse=True))] for c, ts in sorted(by.items())]] for e, (n, by) in jug.items()]}
    open(RAIZ + '/trofeos-jugadores.json', 'w', encoding='utf-8').write(json.dumps(salida, ensure_ascii=False, separators=(',', ':')))

# se puede retomar: las competiciones ya descargadas (lista «ok» del JSON) no se vuelven a pedir
jug, hechas = {}, set()
try:
    prev = json.load(open(RAIZ + '/trofeos-jugadores.json', encoding='utf-8'))
    if prev.get('c') == [q for q, _ in COMPS] and '--todo' not in sys.argv:
        hechas = set(prev.get('ok', []))
        for e, n, by in prev['p']:
            jug[e] = [n, {c: tags.split(',') for c, tags in by}]
except (FileNotFoundError, ValueError): pass
for i, (q, nac) in enumerate(COMPS):
    if i in hechas: continue
    t = time.time()
    filas = sparql(CONSULTA % (q, q))
    if filas is None:
        print(f'{i+1}/{len(COMPS)} {q}: SIN DATOS', flush=True); time.sleep(65); continue
    n = 0
    for r in filas:
        if nac == '1' and v(r, 'cc') and not mismo_pais(v(r, 'wc'), v(r, 'cc')): continue
        d, st, en = fecha(v(r, 'd')), fecha(v(r, 'st')), fecha(v(r, 'en'), True)
        if not d or not st or d < st or (en and d > en): continue
        b = fecha(v(r, 'b'))
        if b and (d - b).days / 365.25 < 17: continue  # cantera
        e, tag = v(r, 'e'), temporada(v(r, 'sLabel'), v(r, 'd'))
        p = jug.setdefault(e, [v(r, 'pLabel'), {}])
        ts = p[1].setdefault(i, [])
        if tag not in ts: ts.append(tag); n += 1
    hechas.add(i)
    print(f'{i+1}/{len(COMPS)} {q}: {n} títulos ({time.time()-t:.0f} s)', flush=True)
    guardar()
    time.sleep(65)  # Wikidata a veces limita a 1 consulta por minuto

print(f'Listo: {len(jug)} jugadores, {len(hechas)}/{len(COMPS)} competiciones', flush=True)
