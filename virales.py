#!/usr/bin/env python3
"""virales.py (29/12, pedido de Valentín): aprende de lo que explotó y lo vuelve a subir una vez por mes con la animación levemente distinta. No gasta voz.

  python3 virales.py analizar            junta YouTube + Instagram + TikTok, mide qué tienen los guiones que pegaron
                                         → stats/virales.json, stats/virales.md y reglas/receta.md (lo que se lee para escribir)
  python3 virales.py guion <c> …         puntaje 0-100 de un guion contra la receta y qué le falta (lo corre solo canal.py guion)
  python3 virales.py tt 170=451mil …     cargar vistas de TikTok a mano (hasta que la API tenga permiso)
  python3 virales.py viejos              virales del motor anterior que todavía no se rehicieron en papel nuevo
  python3 virales.py mes [--dias 7]      qué virales toca volver a subir (30 días desde la última vez, en cualquier red)
  python3 virales.py mes --preparar      crea las carpetas de esas variantes (mismo guion y voz; otra animación, música y texto)
  python3 virales.py encolar <c> …       ya armadas y con control OK → miniatura y cola de YouTube/Instagram
  python3 virales.py variante <c> <estilo> [AAAA-MM-DD]   una variante suelta

Lo corre solo virales.yml (lunes). Ajustes en config.json → "virales": estilos_ok (solo salen los que aprobó Valentín), minimo, cada_dias, por_semana.
"""
import datetime as dt, glob, json, os, random, re, shutil, statistics as st, subprocess, sys, unicodedata

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)
ESTILOS = ['espejo', 'baile', 'exagerado', 'cerca']    # versiones de animación de demo/papel_nuevo/2d/variante.js, en orden de rotación
COLORES = {'espejo': '#ff5a4e', 'baile': '#f2a03d', 'exagerado': '#7ed0b2', 'cerca': '#5b6be0'}   # círculo de la miniatura
NUNCA = {'135', '136', '140', '153', '198'}            # 198 bagre: TikTok lo censuró
AR = dt.timezone(dt.timedelta(hours=-3))


def leer(p, defecto=None):
    p = os.path.join(REPO, p)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else defecto


def escribir(p, x):
    with open(os.path.join(REPO, p), 'w', encoding='utf-8') as f:
        f.write((x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=2)).rstrip() + '\n')


def cfg():
    return dict({'estilos_ok': [], 'minimo': 85000, 'cada_dias': 30, 'por_semana': 5}, **(leer('config.json', {}).get('virales') or {}))


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if unicodedata.category(c) != 'Mn')


def pal(s):
    return re.findall(r'[a-z0-9ñ]+', norm(s))


def mil(n):
    return (f'{n / 1e6:.1f} M' if n >= 1e6 else f'{n / 1e3:.0f} mil' if n >= 1e4 else f'{n / 1e3:.1f} mil' if n >= 1e3 else str(int(n))).replace('.', ',')


# ---------------------------------------------------------------- datos
def plugins():
    r = {}
    for f in glob.glob(f'{REPO}/demo/plugin/*/plugin.json'):
        j = json.load(open(f, encoding='utf-8'))
        if j.get('id'):
            r[str(j['id'])] = dict(j, c=f.split('/')[-2])
    return r


def raices(P):
    """id → id del original. Un clásico rehecho o una variante mensual son la misma familia (mismo guion)."""
    por_c = {v['c']: k for k, v in P.items()}
    por_base = {v['base']: k for k, v in P.items() if not v.get('variante_de')}
    r = {k: k for k in P}
    r.update({'246': '170', '247': '113', '248': '123'})        # los tres primeros clásicos no están en clas_datos.py
    esp = {}
    exec(open(f'{REPO}/demo/papel_nuevo/2d/clas_datos.py', encoding='utf-8').read(), esp)
    for d in esp['D'].values():
        if d['c'] in por_c and d['de'] in por_base:
            r[por_c[d['c']]] = por_base[d['de']]
    for k, v in P.items():
        if v.get('variante_de') in por_c:
            r[k] = r[por_c[v['variante_de']]]
    return r


def vistas():
    """id → {'tt','ig','yt','comp'}. TikTok sale de la API si tiene permiso, del perfil público y de lo cargado a mano: vale el más alto."""
    V = {}
    def pon(i, k, n):
        if n:
            V.setdefault(str(i), {})[k] = max(n, V.get(str(i), {}).get(k, 0))
    for v in (leer('stats/semana.json') or {}).get('videos', []):
        ig = v.get('instagram') or {}
        pon(v['id'], 'yt', (v.get('youtube') or {}).get('vistas')); pon(v['id'], 'ig', ig.get('vistas')); pon(v['id'], 'comp', ig.get('compartidos'))
    for v in (leer('stats/tiktok_publico.json') or {}).get('videos', []):
        if v.get('id'):
            pon(v['id'], 'tt', v['vistas'])
    for i, n in ((leer('stats/tiktok_manual.json') or {}).get('vistas') or {}).items():
        pon(i, 'tt', n)
    api = (leer('stats/tiktok.json') or {}).get('videos') or []
    if api:                                                    # se reconocen por el arranque del texto de la publicación
        clave = lambda s: ' '.join(pal(re.sub(r'#\S+', '', s))[:9])
        T = {}
        for x in leer('ideas.json', []):
            if x.get('tiktok'):
                T[clave(x['tiktok'])] = x['id']
        for v in api:
            if clave(v['texto']) in T:
                pon(T[clave(v['texto'])], 'tt', v['vistas'])
    return V


def guion_de(p):
    s = leer(f'demo/manual/{p["base"]}/storyboard.json') or {}
    return s, [x['text'] for x in s.get('scenes') or [] if isinstance(x, dict) and x.get('text')]


def familias():
    """Una fila por guion con el mejor número de cada red, y cuántas veces la mediana del canal hizo en cada una."""
    P, V = plugins(), vistas(); R = raices(P); F = {}
    for k, p in P.items():
        s, esc = guion_de(p); r = R[k]
        if not esc or k in NUNCA or s.get('formato') == 'consejo' or re.match(r'consejo|truco|terror|partido|subs_', p['c']):
            continue
        f = F.setdefault(r, {'id': r, 'ids': [], 'tt': 0, 'ig': 0, 'yt': 0, 'comp': 0, 'papel': None})
        f['ids'].append(k)
        for n in ('tt', 'ig', 'yt', 'comp'):
            f[n] = max(f[n], V.get(k, {}).get(n, 0))
        if k == r:
            f.update(c=p['c'], texto=esc)
        if os.path.exists(f'{REPO}/demo/plugin/{p["c"]}/PAPEL_NUEVO') and not p.get('variante_de'):
            f['papel'] = p['c']
    F = {k: f for k, f in F.items() if f.get('texto')}
    for n in ('tt', 'ig', 'yt'):
        xs = [f[n] for f in F.values() if f[n] > (0 if n == 'tt' else 200)]
        m = st.median(xs) if xs else 1
        for f in F.values():
            f['x' + n] = round(f[n] / m, 2) if f[n] else None
    return F


# ---------------------------------------------------------------- qué tiene un guion que pega
INS = set('''puta puto putas putos reputa boludo boluda boludos pelotudo pelotuda forro forra forros sorete soretes mierda concha reconcha gil turra turro
chanta mamerto pelandrun pajero cagon ortiva salame zapallo papafrita termo garca choto carajo gila hdp'''.split())
VOS = set('vos te tu tus ti tuyo tuya sos tenes sabes estas mira acordate imaginate tomas comes naciste queres podes'.split())
def _frases(t): return [f.strip() for f in re.split(r'[.!?]+', t) if pal(f)]
def _hay(rx): return lambda E: bool(re.search(rx, norm(' '.join(E))))
def _ins(t): return sum(w in INS for w in pal(t))
RASGOS = {
 'insulto en las primeras 8 palabras': lambda E: _ins(' '.join(pal(E[0])[:8])) > 0,
 'te habla a vos en las dos primeras escenas': lambda E: bool(VOS & set(pal(' '.join(E[:2])))),
 'cierre contra vos': lambda E: bool(VOS & set(pal(E[-1]))),
 'sexo o reproducción': _hay(r'\b(cog\w+|sexo|sexual|pito|pija|huevos?|hembras?|machos?|prenad\w+|novi[oa]s?|semen|leche|virgen|bolas|testiculos?|aparea\w*)\b'),
 'caca, vómito o tripas': _hay(r'\b(cag\w+|caca|soretes?|culo|orto|vomit\w+|tripas|estomago|panza|mea|baba|moco|pus)\b'),
 'muerte, corte o amenaza al cuerpo': _hay(r'\b(muer\w+|mata\w*|cabeza|cort\w+|sangre|piel|derrit\w+|hierv\w+|hirviendo|explota|veneno|ciego)\b'),
 'mito que se da vuelta': _hay(r'(mentira|mintieron|te vendieron|en realidad|no es fe|carnivoro|pelicula|\bpeli\b|\bnemo\b|toda la vida|te cagaron|creias|ningun\w* cientific)'),
 'nombre famoso o caso real': _hay(r'\b(freud|aristoteles|nemo|mike|messi|darwin|platense|momo|colorado|guinness|marvel|disney|premio|record)\b'),
 'guiño argentino': _hay(r'\b(argentin\w+|platense|cordoba|asado|mate|fernet|boca|river|sanguche|choripan|conurbano|bondi|tucuman|misiones|quilmes|milanesa|alfajor|truco|chinchon)\b'),
 '2 o más remates de 1 a 3 palabras': lambda E: sum(len(pal(f)) <= 3 for f in _frases('. '.join(E))) >= 2,
 'primera frase de 14 palabras o menos': lambda E: len(pal(_frases(E[0])[0])) <= 14,
 'número en la primera escena': lambda E: bool(re.search(r'\d|\b(dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|cien|mil|millon\w*|metros?|semana|kilos?)\b', norm(E[0]))),
 'hace una pregunta en el medio': lambda E: '?' in ' '.join(E[1:-1]),
 'insulto en 3 de cada 4 escenas': lambda E: sum(_ins(e) > 0 for e in E) >= .75 * len(E),
 'ninguna frase de más de 20 palabras al arranque': lambda E: all(len(pal(f)) <= 20 for e in E[:3] for f in _frases(e)),
 'arranca con "el/la <bicho> es el/la…" o "este…"': lambda E: bool(re.match(r'(este|esta|(el|la) (\w+ ){1,3}(es|tiene|no|vive|nace|te|baja) )', norm(E[0]))),
}


A_OJO = {'nombre famoso o caso real', 'mito que se da vuelta'}


def medir(F):
    """Para cada rasgo: cuántas veces más (mediana) rinden los guiones que lo tienen, y en cuántos de 400 sorteos se mantiene el signo."""
    import math
    D = []
    # cada video se compara con sus vecinos (los 8 de antes y los 8 de después): si no, los de la época buena de TikTok ganan por la época
    orden = sorted((f for f in F.values() if f['tt'] and int(re.match(r'\d+', f['id']).group()) >= 113), key=lambda f: int(re.match(r'\d+', f['id']).group()))
    for i, f in enumerate(orden):
        vec = orden[max(0, i - 8):i] + orden[i + 1:i + 9]; ys = []
        for n in ('tt', 'ig'):
            m = [g[n] for g in vec if g[n]]
            if f[n] and len(m) >= 5:
                ys.append(math.log2(max(f[n] / st.median(m), .02)))
        if ys:
            D.append((st.mean(ys), {k: bool(g(f['texto'])) for k, g in RASGOS.items()}))
    rnd, out = random.Random(7), []
    for k in RASGOS:
        si, no = [y for y, r in D if r[k]], [y for y, r in D if not r[k]]
        if len(si) < 5 or len(no) < 5:
            out.append(dict(rasgo=k, con=len(si), sin=len(no), veces=None, firme=0)); continue
        d = st.mean(si) - st.mean(no)
        ok = sum((st.mean(rnd.choices(si, k=len(si))) - st.mean(rnd.choices(no, k=len(no)))) * d > 0 for _ in range(400)) / 400
        # las listas de palabras de estos dos se armaron mirando a los que explotaron: nunca pasan de "dudoso"
        ok = min(ok, .85) if k in A_OJO else ok
        out.append(dict(rasgo=k, con=len(si), sin=len(no), veces=round(2 ** d, 2), firme=round(ok, 2)))
    return len(D), sorted(out, key=lambda x: -(x['veces'] or 0))


def peso(m):
    """Suma lo que los números muestran que ayuda. Lo que no se puede medir (casi todos lo tienen) vale 1 por ser regla de la casa."""
    import math
    if m['veces'] is None:
        return 1.0 if m['con'] > m['sin'] else 0.0
    return round(max(0, math.log2(m['veces'])) * (1 if m['firme'] >= .95 else .5 if m['firme'] >= .75 else 0), 2)


def puntaje(E, M):
    total = sum(peso(m) for m in M) or 1
    tiene = {m['rasgo']: bool(RASGOS[m['rasgo']](E)) for m in M if m['rasgo'] in RASGOS}
    return round(100 * sum(peso(m) for m in M if tiene.get(m['rasgo'])) / total), tiene


def analizar():
    F = familias(); n, M = medir(F); c = cfg()
    mejor = lambda f: max(f['tt'], f['ig'])
    top = sorted(F.values(), key=mejor, reverse=True)
    for f in top:
        f['puntos'] = puntaje(f['texto'], M)[0]
        f['viral'] = mejor(f) >= c['minimo']
    vir = [f for f in top if f['viral']]
    escribir('stats/virales.json', {'generado': dt.datetime.now(AR).strftime('%Y-%m-%d %H:%M'), 'guiones': n, 'rasgos': M,
                                    'familias': [{k: v for k, v in f.items() if k != 'texto'} for f in top if mejor(f)]})
    pv = [f['puntos'] for f in vir]; pr = [f['puntos'] for f in top if f['tt'] and not f['viral']]
    fila = lambda m: f"| {m['rasgo']} | " + (f"x{m['veces']:.1f}".replace('.', ',') if m['veces'] else 'sin comparar') + \
        f" | {m['con']} con / {m['sin']} sin | " + ('firme' if m['firme'] >= .95 else 'dudoso' if m['firme'] >= .75 else 'no se sabe') + ' |'
    escribir('stats/virales.md', '\n'.join([
        f'# Virales del canal ({dt.datetime.now(AR):%d/%m/%Y})', '',
        f'Viral = {mil(c["minimo"])} vistas o más en TikTok o Instagram. Lo arma `virales.py analizar`.', '',
        '| Id | Video | TikTok | Instagram | YouTube | Puntaje | Papel nuevo |', '|---|---|---|---|---|---|---|'] +
        [f"| {f['id']} | {f['c']} | {mil(f['tt']) if f['tt'] else '-'} | {mil(f['ig']) if f['ig'] else '-'} | {mil(f['yt']) if f['yt'] else '-'} | {f['puntos']} | {f['papel'] or 'NO'} |" for f in top[:30]] +
        ['', f'## Qué tienen los que pegan ({n} guiones con número de TikTok)', '',
         'Cada video se compara con los que salieron cerca, para que no gane el que salió en una buena época.',
         'Cuántas veces más rinde un guion que lo tiene. Es coincidencia medida, no prueba de que sea la causa.', '',
         '| Rasgo | Rinde | Guiones | ¿Se mantiene? |', '|---|---|---|---|'] + [fila(m) for m in M] +
        ['', f'Puntaje del guion: los virales sacan {st.median(pv):.0f} de mediana y el resto {st.median(pr):.0f}.' if pv and pr else '']))
    buenos = [m for m in M if peso(m) > 0 and m['veces']]
    malos = [m for m in M if m['veces'] and m['veces'] < .8 and m['firme'] >= .75]
    ej = []
    for f in vir[:8]:
        ej += [f"- **{f['c']}** ({mil(mejor(f))}). Arranque: «{f['texto'][0]}» Cierre: «{f['texto'][-1]}»"]
    esc = leer('stats/escenas.json', [])
    ret = []
    if esc:
        for r, nom in (('sin_puteada', 'escena sin puteada'), ('saludo', 'arrancar saludando ("Escuchame…")'), ('pregunta', 'escena con pregunta'), ('numero', 'escena con número')):
            a, b = [e['fuga'] for e in esc if e['rasgos'][r]], [e['fuga'] for e in esc if not e['rasgos'][r]]
            if len(a) >= 5 and b:
                q = st.mean(a) / st.mean(b) - 1
                ret.append(f"- {nom}: se va {abs(q) * 100:.0f} % {'más' if q > 0 else 'menos'} gente por segundo ({len(a)} escenas)")
    escribir('reglas/receta.md', '\n'.join([
        '# Receta: lo que tienen los guiones que explotaron', '',
        f'La arma sola `virales.py analizar` cada lunes ({dt.datetime.now(AR):%d/%m}, {n} guiones). No editar a mano. `canal.py guion <c>` puntúa contra esto.', '',
        '## Meter (de lo que más rinde a lo que menos)', ''] + [f"- {m['rasgo']}: x{m['veces']:.1f}{'' if m['firme'] >= .95 else ' (dudoso)'}" for m in buenos] +
        (['', '## Rinden menos', ''] + [f"- {m['rasgo']}: x{m['veces']:.1f}{'' if m['firme'] >= .95 else ' (dudoso)'}" for m in malos] if malos else []) +
        (['', '## Retención en YouTube', ''] + ret if ret else []) +
        ['', '## Arranque y cierre de los más vistos', ''] + ej +
        ['', '## Cómo usarla', '', '1. Elegir el tema por lo de arriba (que el dato en sí tenga dos o más de esos rasgos), no maquillar un dato flojo.',
         '2. Copiar la FORMA de un arranque de la lista, con otro bicho y otro dato. Nunca la frase.', f'3. Apuntar a {st.median(pv):.0f} puntos o más (mediana de los virales).' if pv else '']))
    print(open(f'{REPO}/stats/virales.md', encoding='utf-8').read())


def guion(cs):
    J = leer('stats/virales.json')
    if not J:
        sys.exit('virales: primero python3 virales.py analizar')
    P = {v['c']: v for v in plugins().values()}
    ref = [f['puntos'] for f in J['familias'] if f['viral']]
    for c in cs:
        s, E = guion_de(P[c]) if c in P else ({}, [])
        if not E or s.get('formato') == 'consejo':
            continue
        n, tiene = puntaje(E, J['rasgos'])
        print(f'receta {c}: {n}/100 (los virales: mediana {st.median(ref):.0f})')
        falta = sorted((m for m in J['rasgos'] if peso(m) > 0 and not tiene.get(m['rasgo'])), key=lambda m: -peso(m))
        if falta:
            print('  le falta, de lo que más suma: ' + ' · '.join(m['rasgo'] for m in falta[:4]))
        flojas = [f'{i + 1}' for i, e in enumerate(E) if not _ins(e)]
        if flojas:
            print(f'  escenas sin puteada (ahí se va más gente): {", ".join(flojas)}')


def tt(args):
    J = leer('stats/tiktok_manual.json')
    for a in args:
        i, n = a.split('=')
        m = re.fullmatch(r'([\d.,]+)\s*(mil|k|m)?', n.lower()) or sys.exit(f'no entiendo {a}: es id=vistas (170=451mil)')
        v = float(m[1].replace(',', '.')) if m[2] else float(re.sub(r'[.,]', '', m[1]))
        J['vistas'][i] = int(v * {'mil': 1e3, 'k': 1e3, 'm': 1e6}.get(m[2], 1))
    J.setdefault('leido', {}).setdefault(dt.datetime.now(AR).strftime('%d/%m'), []).extend(a.split('=')[0] for a in args)
    escribir('stats/tiktok_manual.json', J)


def viejos():
    F = familias(); m = cfg()['minimo']
    L = sorted((f for f in F.values() if not f['papel'] and max(f['tt'], f['ig']) >= m / 2), key=lambda f: -max(f['tt'], f['ig']))
    print(f'Del motor anterior y sin rehacer, desde {mil(m / 2)} (rehacerlos lleva dibujo nuevo, no voz):')
    for f in L:
        print(f"  {f['id']} {f['c']}: TikTok {mil(f['tt'])}, Instagram {mil(f['ig'])}")
    return L


# ---------------------------------------------------------------- la vuelta mensual
def ultima_vez(f, P):
    """Última fecha en que salió o está programada CUALQUIER versión de ese guion, en cualquier red. None = tiene algo en cola sin fecha."""
    import cola_ig
    done, ig = leer('done.json', {}), leer('ig_done.json', {})
    ideas = {str(i['id']): i for i in leer('ideas.json', [])}
    F = []
    ahora = dt.datetime.now(dt.timezone.utc)
    tk = {}
    for p in leer('tiktok_programados.json', {}).get('programados', []):       # la más nueva, no la primera
        dd, mm = map(int, p['cuando'].split()[0].split('/'))
        c = [dt.date(a, mm, dd) for a in (ahora.year - 1, ahora.year, ahora.year + 1) if not (mm == 2 and dd == 29 and a % 4)]
        d = min(c, key=lambda x: abs((x - ahora.date()).days)); k = str(p.get('id')); tk[k] = max(d, tk.get(k, d))
    for i in f['ids']:
        v = done.get(i) or {}
        if v.get('publish_at'):
            F.append(cola_ig._iso(v['publish_at']).astimezone(AR).date())
        elif v.get('date'):
            F.append(dt.date.fromisoformat(v['date']))
        elif ideas.get(i, {}).get('desde'):
            F.append(max(dt.date.fromisoformat(ideas[i]['desde']), ahora.date()))
        if (ig.get(i) or {}).get('date'):
            F.append(dt.date.fromisoformat(ig[i]['date'][:10]))
        if i in tk:
            F.append(tk[i])
    return max(F) if F else None


def toca(dias):
    P, F, c = plugins(), familias(), cfg()
    hasta = dt.datetime.now(AR).date() + dt.timedelta(days=dias); L = []
    en_cola = {str(x['id']) for x in leer('ideas.json', [])}
    for f in F.values():
        if max(f['tt'], f['ig']) < c['minimo'] or not f['papel']:
            continue
        u = ultima_vez(f, P)
        d = (u or dt.datetime.now(AR).date()) + dt.timedelta(days=c['cada_dias'])
        hechas = [P[i].get('estilo') for i in sorted(f['ids'], key=int) if P[i].get('variante_de')]
        ok = [e for e in ESTILOS if e in c['estilos_ok']] or ESTILOS
        desfase = sorted(int(x['id']) for x in F.values() if x['papel']).index(int(f['id']))   # que no salgan todos con la misma animación
        L.append(dict(f=f, cuando=max(d, dt.datetime.now(AR).date() + dt.timedelta(days=1)), estilo=ok[(desfase + len(hechas)) % len(ok)], n=len(hechas) + 2, toca=d <= hasta,
                      frenada=next((P[i]['c'] for i in f['ids'] if P[i].get('variante_de') and i not in en_cola), None)))
    L.sort(key=lambda x: (x['cuando'], -max(x['f']['tt'], x['f']['ig'])))
    k = 0
    for x in L:                                                # tope por semana: lo que sobra pasa a la próxima
        x['toca'] = x['toca'] and not x['frenada'] and k < c['por_semana']; k += x['toca']
    return L


def tema_nuevo(c, usados=()):
    import papel
    orig = leer(f'demo/papel_nuevo/sonido/v_{papel.corto_de(c)}.json') or leer(f'demo/plugin/{c}/papel.json')
    oye = leer('demo/papel_nuevo/musica/oye.json'); b = oye[orig['tema']]['bpm']
    P = [json.load(open(f)) for f in glob.glob(f'{REPO}/demo/plugin/*/plugin.json')]
    T = [json.load(open(f)).get('tema') for f in glob.glob(f'{REPO}/demo/papel_nuevo/sonido/v_*.json') + glob.glob(f'{REPO}/demo/plugin/*/papel.json')]
    T += [p.get('tema') for p in P if p.get('variante_de')]
    propios = {p.get('tema') for p in P if p.get('variante_de') == c} | {orig['tema']} | set(usados)
    # solo temas que ya salieron en algún video (los otros nadie los escuchó en uno), de ritmo parecido y el menos usado
    o = [h for h in papel.temas(False) if h not in propios and h in T]
    return min(o, key=lambda h: (abs(oye[h]['bpm'] - b) > 15, T.count(h), abs(oye[h]['bpm'] - b)))


def variante(c, estilo, fecha=None, n=None):
    """Carpeta nueva con el mismo guion, tiempos y voz; cambia la animación, la música, el título y el texto."""
    import canal
    if estilo not in ESTILOS:
        sys.exit(f'estilos: {", ".join(ESTILOS)}')
    P = plugins(); pj = next(v for v in P.values() if v['c'] == c)
    n = n or 2 + sum(v.get('variante_de') == c for v in P.values())
    cn, b, bn, i = f'{c}_v{n}', pj['base'], f'{pj["base"]}_v{n}', str(canal.proximo_id())
    if os.path.exists(f'{REPO}/demo/plugin/{cn}'):
        print(f'{cn}: ya existe'); return cn
    for r in subprocess.run(['git', 'ls-tree', '-r', '--name-only', 'HEAD', f'demo/manual/{b}'], cwd=REPO, capture_output=True, text=True).stdout.split('\n'):
        if re.search(r'(voz_sola\.m4a|/sfx/[^/]+)$', r) and not os.path.exists(f'{REPO}/{r}'):    # clon liviano: la voz y los efectos no están bajados
            os.makedirs(os.path.dirname(f'{REPO}/{r}'), exist_ok=True)
            open(f'{REPO}/{r}', 'wb').write(subprocess.run(['git', 'show', f'HEAD:{r}'], cwd=REPO, capture_output=True, check=True).stdout)
    if not os.path.exists(f'{REPO}/demo/manual/{b}/voz_sola.m4a'):
        sys.exit(f'{c}: no hay voz_sola.m4a (nunca se paga otra)')
    shutil.copytree(f'{REPO}/demo/manual/{b}', f'{REPO}/demo/manual/{bn}')
    s = leer(f'demo/manual/{bn}/storyboard.json'); idea = dict(s.get('idea') or {})
    alt = (leer('virales_textos.json', {}).get(c) or [])
    v = alt[(n - 2) % len(alt)] if alt else {}
    idea.update({k: v[k] for k in ('yt_title', 'tiktok', 'question') if v.get(k)})
    idea['title'] = re.sub(r'\s*\((papel nuevo|versión[^)]*)\)$', '', idea.get('title', c)) + f' (versión {n})'
    idea['desde'] = str(fecha or dt.datetime.now(AR).date() + dt.timedelta(days=1))
    s.update(id=i, title=idea['title'], idea=idea, nota=f'Vuelta mensual de {c} con la animación {estilo}. Misma voz y guion (virales.py).')
    escribir(f'demo/manual/{bn}/storyboard.json', s)
    d = f'{REPO}/demo/plugin/{cn}'; os.makedirs(d)
    escribir(f'demo/plugin/{cn}/plugin.json', {'base': bn, 'id': i, 'variante_de': c, 'estilo': estilo, 'vuelta': n, 'tema': tema_nuevo(c)})
    escribir(f'demo/plugin/{cn}/PAPEL_NUEVO', 'Variante mensual hecha con virales.py.')
    # miniatura: el mismo dibujo con otro color de círculo
    f = f'{REPO}/demo/papel_nuevo/2d/minic.js'; t = open(f, encoding='utf-8').read()
    m = re.search(rf'^{pj["id"]}:\{{.*$', t, re.M)
    if m:
        nueva = re.sub(r"c:'#\w+'", f"c:'{COLORES[estilo]}'", re.sub(r'^\d+:', f'{i}:', m[0]), count=1)
        nueva += '' if nueva.endswith(',') else ','
        open(f, 'w', encoding='utf-8').write(t[:m.start()] + nueva + '\n' + t[m.start():])
    print(f'{cn}: id {i}, animación {estilo}, desde {idea["desde"]}')
    return cn


def encolar(cs):
    ok, ideas, P = cfg()['estilos_ok'], leer('ideas.json', []), {v['c']: v for v in plugins().values()}
    ttq = leer('tt_resubir.json', [])
    for c in cs:
        p, d = P[c], f'{REPO}/demo/plugin/{c}'
        if p.get('estilo') not in ok:
            print(f'{c}: armada pero NO sale: falta que Valentín apruebe la animación "{p.get("estilo")}"'); continue
        if not os.path.exists(f'{d}/video.mp4') or not os.path.exists(f'{d}/qa.txt') or open(f'{d}/qa.txt').read().strip():
            print(f'{c}: NO sale, el control encontró problemas'); continue
        if any(str(x['id']) == p['id'] for x in ideas):
            print(f'{c}: ya estaba en la cola'); continue
        import papel
        papel.miniatura([p['id']])
        os.makedirs(f'{REPO}/manual', exist_ok=True); shutil.copy(f'{d}/video.mp4', f'{REPO}/manual/{p["id"]}.mp4')
        idea = leer(f'demo/manual/{p["base"]}/storyboard.json')['idea']
        ideas.append(dict({'id': p['id']}, **idea)); escribir('ideas.json', ideas)
        ttq.append({'carpeta': c, 'id': p['id'], 'anotado': str(dt.date.today())}); escribir('tt_resubir.json', ttq)
        print(f'{c}: en la cola desde {idea["desde"]} (YouTube e Instagram solos; TikTok: canal.py tt archivo {c})')


def mes(args):
    dias = int(args[args.index('--dias') + 1]) if '--dias' in args else 7
    L = toca(dias); hechas = []
    print(f'Vuelta mensual (aprobados: {", ".join(cfg()["estilos_ok"]) or "ninguno todavía"})')
    for x in L:
        print(f"  {'→' if x['toca'] else ' '} {x['cuando']:%d/%m} {x['f']['papel']} ({mil(max(x['f']['tt'], x['f']['ig']))}) · {x['estilo']}" + (f"  ⚠️ {x['frenada']} está armada y no salió" if x['frenada'] else ''))
        if x['toca'] and '--preparar' in args and cfg()['estilos_ok']:
            hechas.append(variante(x['f']['papel'], x['estilo'], x['cuando']))
    if '--preparar' in args and os.environ.get('GITHUB_OUTPUT'):
        open(os.environ['GITHUB_OUTPUT'], 'a').write(f'carpetas={" ".join(hechas)}\n')


if __name__ == '__main__':
    cmd, a = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ('', [])
    if cmd == 'analizar': analizar()
    elif cmd == 'guion' and a: guion(a)
    elif cmd == 'tt' and a: tt(a)
    elif cmd == 'viejos': viejos()
    elif cmd == 'mes': mes(a)
    elif cmd == 'encolar' and a: encolar(a)
    elif cmd == 'variante' and len(a) >= 2: variante(*a[:3])
    else: sys.exit(__doc__)
