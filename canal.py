"""canal.py — maneja el repo valenshorts/shorts-ia sin navegador (git + gh CLI) y hace las cuentas mecánicas.

Arranque de cada chat: add_repo(valenshorts, shorts-ia, access="push"), clon LIVIANO (ver CLAUDE.md: segundos, sin videos) y
`python3 canal.py estado`. Los videos y voces que hagan falta se bajan solos.

Video nuevo:
  canal.py nuevo "tema" [--pedido Nombre] [--carpeta x] [--serie] [--estrella] [--corto x]
                                    arma todo en PAPEL NUEVO: storyboard, dibujo y sonido con id y día libres; solo
                                    queda escribir (ESCRIBIR). --serie: "El bicho más hijo de puta #N" (numera solo,
                                    y va a las 13:00 de TikTok). --estrella: el fuerte del día (13:00 de TikTok)
  canal.py miniatura c SEGUNDO "LÍNEA 1" "LÍNEA 2" [zoom cx cy] [--suscriptor]   miniatura del Short (obligatoria para publicar)
  canal.py portada  carpetas…       portada para TikTok (cuadro del gancho + "#N" grande si es de la serie)
  canal.py recopilado [carpetas…]   video largo "Los 10 bichos más hijos de puta" con los ya hechos (#10→#1),
                                    sin voz nueva; lo deja en la cola de YouTube (sin #shorts)
  canal.py gancho   c "arranque nuevo"   prueba de ganchos: copia el video con otra primera frase (base nueva:
                                    gasta la voz entera en ElevenLabs) y esa versión va a YouTube en lugar del original
  canal.py corto    carpetas…       versión YouTube de 25-32 s (sin saludo ni las escenas más flojas), CERO
                                    ElevenLabs: recorta el video armado. Desde el 22/12 NO se sube (YouTube va completo)
  canal.py dibujos palabra…         busca dibujos ya hechos en los film.js (perro, mar, cerebro…) y los imprime
  canal.py dibujos                  catálogo: qué dibujos hay y en qué carpeta
  canal.py repetido "tema" …        ¿ya hay un video de esto?
  canal.py id                       próximo id libre
Tandas:
  canal.py guion    carpetas…       solo el storyboard: duración y reglas. Correrlo ANTES de dibujar el film.js
  canal.py validar  carpetas…       revisa storyboards y film.js ANTES de gastar una corrida (lo corre subir solo)
  canal.py subir    carpetas…       valida + commit + push de demo/plugin/<c> y demo/manual/<base>
  canal.py voz      c [--forzar]    cuenta cuánto gasta y paga la voz UNA vez; frena si no conviene (voz_freno.py)
  canal.py armar    carpetas…       filma en GitHub (papel nuevo: papel.yml; estilo viejo: plugin.yml)
  canal.py publicar carpetas…       lanza plugin.yml accion=publicar y marca hechos los pedidos de esos videos
  canal.py esperar  [id]            espera la corrida y dice si salió bien (si falla, muestra el error)
  canal.py revisar  carpetas…       duración, control, movimiento por escena y hoja chica (un cuadro por escena)
                                    (--tt: además versión TikTok < 3,7 MB para file_upload; --manual 125)
  canal.py todo     carpetas…       voz (si falta) + subir + armar + esperar + control. Solo se miran los cuadros con problemas
  canal.py escuchar carpetas…       earshot escucha el video en GitHub → demo/plugin/<c>/escucha.md (efectos, sync, volumen)
Estado:
  canal.py estado                   cola de YouTube, ids, armados sin publicar, TikTok, pedidos, corridas, notas
  canal.py nota "texto"             agrega una nota a notas.md (lo que antes se escribía a mano en 03_ESTADO)
  canal.py nota --borrar N          saca la nota N
  canal.py cierre                   escribe ESTADO.md en el repo (estado + notas) y lo sube. Al terminar cada chat
  canal.py resumen                  resumen de la semana (stats/resumen.md)
  canal.py virales …                 lo que explotó, puntaje de guiones y vuelta mensual (ver virales.py)
  canal.py pedido hecho texto       marca hecho el pedido cuyo autor o texto contiene "texto"
TikTok (registro en tiktok_programados.json del repo):
  canal.py tt plan [carpetas…]      huecos + descripción + línea JS que baja el video del repo y lo programa
                                    (sin file_upload, calidad completa) + la línea de respaldo
  canal.py tt archivo c [DD/MM HH:MM] [c2 …]   corta el video ORIGINAL en partes de 3,5 MB (calidad intacta),
                                    imprime js a (inputs), las partes para file_upload, js c (pega y programa) y el
                                    tt marcar. Acepta cualquier horario (ej. hoy). Ya no se comprime a 720p.
  canal.py tt semana [N]            paquete semanal para subir a mano: los N próximos (los "estrella" a las 13:00),
                                    cada uno con video original + portada + descripción y horario en semana.txt
  canal.py tt manual c [c2 …]       copia el video original a outputs + descripción, para que Valentín suba a mano
  canal.py tt textos [c…]           avisa cierres, hashtags o arranques repetidos (también lo hacen validar y tt plan)
  canal.py tt marcar c DD/MM HH:MM [c2 DD/MM HH:MM …]   anota lo programado (varios en un solo push)
  canal.py tt borrar DD/MM HH:MM    saca un programado del registro
"""
import shutil
import datetime as dt, glob, json, os, re, subprocess, sys, time, unicodedata

REPO = os.environ.get('CANAL_REPO', os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(REPO), 'revision')
TT = '/mnt/user-data/uploads/tt'
TT_SUBIR = '/home/claude/tt'           # copia para file_upload (Chrome no sube desde /mnt)
AR = dt.timezone(dt.timedelta(hours=-3))
TRAILER = '\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
RAW = 'https://raw.githubusercontent.com/valenshorts/shorts-ia'
PALABRAS_SEG = 3.0          # medido en 36 puteadores: 2,7–3,3 palabras por segundo
TT_FUERTE = '13:00'  # 23/12: hora del video fuerte del día (prueba desde el 28/12; antes 19:00). Ver CLAUDE.md
TT_HORAS = ['13:00', '19:00', '21:30']  # 15/12: Valentín pidió 3 por día
YT_POR_DIA = 3              # videos nuevos por día en la cola de YouTube (campo "desde")
MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre',
         'Noviembre', 'Diciembre']
SFX_TIPOS = {'bajada', 'boom', 'boom_grande', 'brillo', 'campana', 'clics', 'grave', 'subida', 'whoosh', 'wav'}
# 'wav' (15/12): efecto fabricado con earshot, guardado en demo/manual/<base>/sfx/ (mono 48 kHz 16 bit): {"tipo": "wav", "archivo": "sfx/x.wav", ...}
INSULTOS = ('boludo boluda pelotudo pelotuda salame gil nabo tarado tarada otario bobo boba ortiva forro forra '
            'sorete puta puto concha mierda termo salamín salamin pajero pajera tarúpido tarupido mogólico '
            'mogolico idiota imbécil imbecil gordo garca chanta logi pavote pava zapallo papafrita mamerto '
            'trolo turro turra cagón cagon cagar choto chota orto culo bestia animal burro burra').split()
VACIAS = set('de la el los las un una y o que en es se por con para del al su sus lo le más mas no si sí como '
             'cuando qué que porque por muy hay ser son está esta este eso esa todo todos tiene tienen pero sabías '
             'sabias sabés sabes así asi te tu tus vos mi me ya pedido pidio pidió'.split())
TITULAR_INSULTO = (r"p.ta|p.to\b|f.rr|b.lud|pel.tud|c.ncha|s.rete|m.erda|\bgil|termo|salame|hdp|garca|chanta|"
                   r"mamerto|pelandr|zapallo|papafrita|\borto|pajer|carajo|choto|cag[oó]n|mog.lic|turr|otario|tarad|nabo")
SERIE_PLAYLIST = 'El bicho más hijo de puta'
# 22/12 (análisis semanal, Valentín aprobó): los que más pegaron le hablan al espectador ("viven en TU cara",
# "te revolcaste en caca", "tiene menos cerebro que VOS") y cierran humillándolo en una línea completa.
VOS = set('vos te tu tus ti tuyo tuya tuyos tuyas sos tenes sabes estas mira acordate imaginate fijate '
          'agarrate hiciste tomas comes comiste vivis naciste querés queres podes estás tenés sabés mirá'.split())
NUEVAS_REGLAS_DESDE = 219   # ids desde acá: las reglas del 22/12 son ERROR; los anteriores solo avisan
FALTA = 'ESCRIBIR'          # marca que deja `nuevo`; validar no deja subir mientras quede alguna


# ---------------------------------------------------------------- utilidades
def sh(*a, check=True, cwd=REPO):
    r = subprocess.run(a, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f'ERROR en {" ".join(a)}:\n{r.stderr.strip() or r.stdout.strip()}')
    return r.stdout.strip()


def norm(s):
    s = unicodedata.normalize('NFD', str(s).lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def palabras(s):
    return re.findall(r"[a-záéíóúñü0-9]+", str(s).lower())


def leer(p, defecto=None):
    p = os.path.join(REPO, p)
    if not os.path.exists(p):
        return defecto
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def escribir(p, data):
    with open(os.path.join(REPO, p), 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


_INDICE = None


def hay(p):
    """¿Está en el repo? Mira el índice de git, así anda también en un clon liviano (sin los videos bajados)."""
    global _INDICE
    if _INDICE is None:
        _INDICE = set(sh('git', '-c', 'core.quotepath=off', 'ls-files').splitlines())
    return p in _INDICE or os.path.exists(os.path.join(REPO, p))


def videos_en_cola():
    hay('')
    return ({os.path.basename(f)[:-4] for f in _INDICE if re.fullmatch(r'manual/[^/]+\.mp4', f)} |
            {os.path.basename(f)[:-4] for f in glob.glob(f'{REPO}/manual/*.mp4')})


def bajar(p):
    """Trae un archivo pesado (video, voz) que el clon liviano no bajó. Devuelve True si quedó en disco."""
    r = os.path.join(REPO, p)
    if not os.path.exists(r) and hay(p):
        with open(r + '.tmp', 'wb') as f:
            ok = subprocess.run(['git', 'cat-file', 'blob', f'HEAD:{p}'], cwd=REPO, stdout=f).returncode == 0
        os.replace(r + '.tmp', r) if ok else os.remove(r + '.tmp')
    return os.path.exists(r)


def es_papel(c):
    return hay(f'demo/plugin/{c}/PAPEL_NUEVO')


def num(i):
    m = re.match(r'\d+', str(i))
    return int(m.group()) if m else -1


def ahora():
    return dt.datetime.now(AR)


def pull():
    global _INDICE
    _INDICE = None
    sh('git', 'pull', '--rebase', '--autostash', '-q', 'origin', 'main')


def push(rutas, mensaje):
    sh('git', 'add', '--sparse', *rutas)
    if not sh('git', 'diff', '--cached', '--name-only'):
        return False
    sh('git', '-c', 'user.name=shorts-bot', '-c', 'user.email=shorts-bot@users.noreply.github.com',
       'commit', '-q', '-m', mensaje + TRAILER)
    for _ in range(3):
        pull()
        r = subprocess.run(['git', '-c', 'push.negotiate=true', 'push', '-q', 'origin', 'HEAD:main'],
                           cwd=REPO, capture_output=True, text=True)
        if r.returncode == 0:
            return True
        time.sleep(5)
    sys.exit(f'falló el push\n{r.stderr}')


def plugin(c):
    try:
        return leer(f'demo/plugin/{c}/plugin.json')
    except Exception:
        return None


def storyboard(c):
    pj = plugin(c)
    try:
        return leer(f'demo/manual/{pj["base"]}/storyboard.json') if pj else None
    except Exception:
        return None


def carpetas_plugin():
    return [f.split('/')[-2] for f in glob.glob(f'{REPO}/demo/plugin/*/plugin.json')]


def todos_los_ids():
    ids = {str(x['id']) for x in leer('ideas.json', [])} | set(leer('done.json', {}))
    for c in carpetas_plugin():
        pj = plugin(c)
        if pj and pj.get('id'):
            ids.add(str(pj['id']))
    ids |= videos_en_cola()
    return ids


def proximo_id():
    return max(num(i) for i in todos_los_ids()) + 1


# ---------------------------------------------------------------- temas repetidos
def temas_publicados():
    """[(id, título, set de palabras)] de ideas.json + done.json."""
    vistos, out = set(), []
    for x in leer('ideas.json', []):
        out.append((str(x['id']), x.get('title', ''), x.get('yt_title', '') + ' ' + ' '.join(x.get('tags', []))))
        vistos.add(str(x['id']))
    for k, v in leer('done.json', {}).items():
        if k not in vistos:
            out.append((k, v.get('title', ''), ''))
    res = []
    for i, t, extra in out:
        w = {norm(p) for p in palabras(t + ' ' + extra) if len(p) > 3 and norm(p) not in VACIAS}
        w -= {'pedido', 'curiosidades', 'animales', 'ciencia', 'datos', 'cuerpo', 'humano', 'espacio', 'naturaleza', 'shorts'}
        res.append((i, t, w))
    return res


def parecidos(texto, excluir_id=None):
    temas = temas_publicados()
    df = {}
    for _, t, _w in temas:   # en cuántos títulos aparece cada palabra: las comunes ("gigante", "pone") no cuentan
        for p in {norm(p) for p in palabras(t)}:
            df[p] = df.get(p, 0) + 1
    q = {norm(p) for p in palabras(texto) if len(p) > 3 and norm(p) not in VACIAS and df.get(norm(p), 0) <= 4}
    hits = []
    for i, t, w in temas:
        if i == excluir_id or not q or not w:
            continue
        comun = q & w
        tit = {norm(p) for p in palabras(t) if len(p) > 3 and norm(p) not in VACIAS}
        if comun & tit:                  # comparten una palabra del título (el tema principal)
            hits.append((len(comun & tit) * 2 + len(comun), i, t))
    return sorted(hits, reverse=True)[:5]


def repetido(temas):
    for tema in temas:
        h = parecidos(tema)
        print(f'«{tema}»: ' + ('nada parecido, dale' if not h else 'OJO, ya hay:'))
        for _, i, t in h:
            print(f'   {i}  {t}')


# ---------------------------------------------------------------- nuevo video
def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', norm(s)).strip('_')[:24] or 'video'


def dia_libre():
    ideas, done = leer('ideas.json', []), leer('done.json', {})
    usados = {}
    for x in ideas:
        if str(x['id']) not in done and x.get('desde'):
            usados[x['desde']] = usados.get(x['desde'], 0) + 1
    for v in done.values():   # 09/12: lo ya subido y programado también ocupa el día (antes daba "libre" un día lleno)
        pa = v.get('publish_at')
        if pa:
            try:
                dia = (dt.datetime.fromisoformat(pa.replace('Z', '+00:00')).astimezone(AR)).date().isoformat()
                usados[dia] = usados.get(dia, 0) + 1
            except ValueError:
                pass
    d = ahora().date() + dt.timedelta(days=1)
    while usados.get(d.isoformat(), 0) >= YT_POR_DIA:
        d += dt.timedelta(days=1)
    return d.isoformat()


def ultimo_storyboard():
    """El storyboard del video con id más alto que tenga caption_replace (de ahí se copian censura y playlist)."""
    cs = sorted(carpetas_plugin(), key=lambda c: num((plugin(c) or {}).get('id')), reverse=True)
    for c in cs:
        sb = storyboard(c)
        if sb and sb.get('caption_replace'):
            return sb
    return {}


def nuevo(tema, pedido=None, carpeta=None, serie=False, estrella=False, corto=None):
    pull()
    h = parecidos(tema)
    if h:
        print('OJO, temas parecidos: ' + '; '.join(f'{i} «{t}»' for _, i, t in h[:3]))
    c = carpeta or slug(tema)
    if os.path.exists(f'{REPO}/demo/plugin/{c}'):
        sys.exit(f'nuevo: ya existe demo/plugin/{c} (usá --carpeta otro_nombre)')
    base = f'{c}_{ahora():%d%m}'
    cid = str(proximo_id())
    ref = ultimo_storyboard()
    titulo = tema[:1].upper() + tema[1:] + (f' (pedido de {pedido})' if pedido else '')
    keys = ['hook', 'dato1', 'dato2', 'dato3', 'dato4', 'cierre']
    textos = {k: FALTA for k in keys}
    textos['hook'] = f'Este hijo de puta {FALTA}'   # el insulto ES el hook (cucaracha 1,9 M, panda 1,2 M)
    nserie = None
    if serie:
        cfg = leer('config.json', {})
        nserie = int(cfg.get('serie_bichos', 1))
    if pedido:
        textos['cierre'] = f'Este video lo pidió {pedido}, {FALTA}'
    sb = {
        'id': cid, 'title': titulo, 'nota': f'Creado con canal.py nuevo el {ahora():%d/%m}.',
        'pause': ref.get('pause', 0.15), 'tail': ref.get('tail', 0.3),
        'scenes': [{'key': k, 'text': textos[k]} for k in keys],
        'keywords': [],
        'caption_replace': ref.get('caption_replace', []),
        # efectos hechos con earshot (15/12, estándar desde los ácaros): uno por escena, archivos en demo/manual/<base>/sfx/
        'sfx': [{'tipo': 'wav', 'archivo': 'sfx/' + FALTA + '.wav', 'escena': 0, 'gain': 0.55, 'palabra': FALTA}],
        'idea': {
            'title': titulo, 'yt_title': FALTA, 'narration': '(la completa subir con el guion)',
            'scenes': [{'image': f'cartoon {slug(tema).replace("_", " ")}'}],
            'tags': ['curiosidades', slug(tema).replace('_', ' ')],
            'playlist': (ref.get('idea') or {}).get('playlist', 'Curiosidades'),
            'highlight': [], 'question': FALTA, 'tiktok': FALTA,
            'desde': dia_libre(),
        },
    }
    if pedido:
        sb['pedido'] = pedido
    if nserie:
        sb['serie'] = nserie
        sb['estrella'] = True
        sb['idea']['tiktok'] = (f'Este bicho {FALTA} (pregunta propia de este video) '
                                f'El #{nserie + 1} lo eligen los subs 👑')
        sb['idea']['playlist'] = SERIE_PLAYLIST
        sb['idea']['question'] = f'¿Qué bicho querés que putee en el #{nserie + 1}? 👇'
    elif estrella:
        sb['estrella'] = True
    os.makedirs(f'{REPO}/demo/manual/{base}', exist_ok=True)
    os.makedirs(f'{REPO}/demo/plugin/{c}', exist_ok=True)
    escribir(f'demo/manual/{base}/storyboard.json', sb)
    escribir(f'demo/plugin/{c}/plugin.json', {'base': base, 'id': cid})
    if nserie:
        cfg = leer('config.json', {}); cfg['serie_bichos'] = nserie + 1; escribir('config.json', cfg)
    sb['sfx'] = []      # en papel nuevo el sonido va en cues_<corto>.py
    escribir(f'demo/manual/{base}/storyboard.json', sb)
    import papel
    corto = corto or next(x for x in [slug(tema).replace('_', '')[:4]] + [slug(tema).replace('_', '')[:3] + str(i) for i in range(2, 10)]
                          if not os.path.exists(f'{REPO}/demo/papel_nuevo/2d/{x}.js'))
    papel.nuevo(c, corto)
    print(f'nuevo: {c}  id {cid}  base {base}  corto {corto}  desde {sb["idea"]["desde"]}' + (f'  serie #{nserie}' if nserie else ''))
    print(f"""  1) guion:   demo/manual/{base}/storyboard.json → python3 canal.py guion {c}
  2) dibujo:  demo/papel_nuevo/2d/{corto}.js y sonido/cues_{corto}.py (papel.py piezas / efectos <palabra>)
     mirar:   python3 papel.py hoja {c}   (tiempos estimados: no gasta voz)
  3) todo:    python3 canal.py todo {c}   (cuenta y paga la voz una vez, filma en GitHub y controla)
  4) línea en 2d/minic.js → python3 papel.py miniatura {cid} → mirarla → canal.py publicar {c}""")


# ---------------------------------------------------------------- dibujos ya hechos
def _funciones(js):
    """[(nombre, comentario de arriba, código)] de las funciones de dibujo de un film.js."""
    out, lineas = [], js.split('\n')
    pat = re.compile(r'^\s*(?:function\s+(\w+)\s*\(|const\s+(\w+)\s*=\s*(?:\([^)]*\)|\w+)\s*=>)')
    for i, l in enumerate(lineas):
        m = pat.match(l)
        if not m:
            continue
        nombre = m.group(1) or m.group(2)
        if nombre in ('hook', 'cierre', 'BIG') or len(nombre) < 3:
            continue
        prof, cod = 0, []
        for l2 in lineas[i:]:
            cod.append(l2)
            prof += l2.count('{') - l2.count('}')
            if prof <= 0 and ('}' in l2 or '=>' in l2) and len(cod) >= 1 and (prof < 0 or l2.rstrip().endswith(('}', '};', '},', ';'))):
                break
            if len(cod) > 80:
                break
        com = lineas[i - 1].strip() if i and lineas[i - 1].strip().startswith('//') else ''
        if 'ctx' in cod[0] or 'ctx' in ''.join(cod[:3]):
            out.append((nombre, com, '\n'.join(cod)))
    return out


def dibujos(terminos):
    todas = []
    for c in sorted(carpetas_plugin()):
        p = f'{REPO}/demo/plugin/{c}/film.js'
        if os.path.exists(p):
            for n, com, cod in _funciones(open(p, encoding='utf-8').read()):
                todas.append((c, n, com, cod))
    if not terminos:
        cat = {}
        for c, n, _, _ in todas:
            cat.setdefault(n, []).append(c)
        print(f'{len(todas)} dibujos en {len({c for c, *_ in todas})} videos (nombre: carpetas)')
        print('; '.join(f'{n}: {",".join(cs[:3])}' for n, cs in sorted(cat.items())))
        print('Helpers comunes: C.text C.pill C.count C.bg C.glow C.person C.space C.earth C.astronaut C.film | G.ellipse G.poly G.rrect '
              'G.line G.limb G.heart (ver demo/plugin/_base/canal.js)')
        return
    ts = [norm(t) for t in terminos]
    hits = [(c, n, com, cod) for c, n, com, cod in todas
            if any(t in norm(n) or t in norm(com) or t == norm(c) for t in ts)]
    if not hits:
        print('No hay dibujos con ese nombre. Probá en inglés (dog, bird, brain, sea) o mirá el catálogo: canal.py dibujos')
        return
    vistos = set()
    for c, n, com, cod in hits[:6]:
        if cod in vistos:
            continue
        vistos.add(cod)
        print(f'// ===== {n}  (demo/plugin/{c}/film.js) {com}\n{cod}\n')
    if len(hits) > 6:
        print('También: ' + ', '.join(f'{n} ({c})' for c, n, _, _ in hits[6:20]))


# ---------------------------------------------------------------- validador
def validar(carpetas, solo_guion=False):
    """solo_guion=True (canal.py guion): revisa solo el storyboard, para chequear duración y reglas ANTES de dibujar."""
    errores, avisos = [], []
    ids_otros = {}
    for c0 in carpetas_plugin():
        pj0 = plugin(c0)
        if pj0 and pj0.get('id'):
            ids_otros.setdefault(str(pj0['id']), []).append(c0)
    ideas = leer('ideas.json', [])
    pendientes = [x for x in ideas if str(x['id']) not in leer('done.json', {})]
    hoy = ahora().strftime('%Y-%m-%d')
    for c in carpetas:
        E = lambda m: errores.append(f'{c}: {m}')
        A = lambda m: avisos.append(f'{c}: {m}')
        d = f'{REPO}/demo/plugin/{c}'
        if not os.path.isdir(d):
            E('no existe demo/plugin/' + c); continue
        try:
            pj = json.load(open(f'{d}/plugin.json', encoding='utf-8'))
        except Exception as e:
            E(f'plugin.json roto o falta ({e})'); continue
        if not pj.get('base') or not pj.get('id'):
            E('plugin.json necesita "base" e "id"'); continue
        cid = str(pj['id'])
        otros = [o for o in ids_otros.get(cid, []) if o != c]
        if otros:
            E(f'el id {cid} ya lo usa otra carpeta: {", ".join(otros)}')
        papel = es_papel(c)
        if solo_guion:
            pass
        elif papel:
            pn = leer(f'demo/plugin/{c}/papel.json')
            if pn:
                for f in (f'demo/papel_nuevo/2d/{pn["corto"]}.js', f'demo/papel_nuevo/sonido/cues_{pn["corto"]}.py'):
                    if not os.path.exists(f'{REPO}/{f}'):
                        E(f'falta {f}'); continue
                    t = open(f'{REPO}/{f}', encoding='utf-8').read()
                    if FALTA in t:
                        E(f'{f} todavía dice {FALTA} (línea {t[:t.index(FALTA)].count(chr(10)) + 1})')
                    r = subprocess.run(['node', '--check', f'{REPO}/{f}'] if f.endswith('.js') else
                                       [sys.executable, '-c', f'compile(open({f!r}).read(), {f!r}, "exec")'],
                                       cwd=REPO, capture_output=True, text=True)
                    if r.returncode:
                        E(f'{f} tiene un error de sintaxis: ' + next((l for l in r.stderr.splitlines() if 'Error' in l), '?')[:160])
        elif not os.path.exists(f'{d}/film.js'):
            E('falta film.js')
        else:
            r = subprocess.run(['node', '--check', f'{d}/film.js'], capture_output=True, text=True)
            if r.returncode:
                ls = r.stderr.strip().splitlines()
                err = next((l for l in ls if 'Error' in l), ls[-1] if ls else '?')
                donde = next((l.split(':')[-1] for l in ls if 'film.js:' in l), '?')
                E(f'film.js tiene un error de sintaxis (línea {donde}): {err[:160]}')
            js = open(f'{d}/film.js', encoding='utf-8').read()
            if FALTA in js:
                E(f'film.js todavía dice {FALTA} (línea {js[:js.index(FALTA)].count(chr(10)) + 1})')
            if re.search(r'ctx\.arc\([^;]*?-\s*[^;]*?\)', js) and 'Math.max(0' not in js:
                A('film.js tiene ctx.arc con restas y sin Math.max(0, …): ojo con radios negativos')
            # texto que se sale de su caja (globo/cartel de ancho fijo): pasó en 167 inodoro, Valentín pidió que NUNCA más
            for m in re.finditer(r'(?:function\s+|const\s+)(globo|bubble|burbuja|bocadillo|cartel|letrero|nube)\w*\s*(?:=\s*)?\(', js):
                linea = js[m.start():js.find('\n', m.start())]
                if 'C.globo' not in linea and 'C.cartel' not in linea:
                    E(f'film.js arma su propio {m.group(1)} (línea {js[:m.start()].count(chr(10)) + 1}): globos y carteles '
                      'SOLO con C.globo / C.cartel, que agrandan la caja según el texto (si no, el texto se sale)')
        armado = hay(f'demo/plugin/{c}/video.mp4')
        if not solo_guion and not papel and os.path.exists(f'{d}/film.js'):
            # 08/12: la puteada también EN PANTALLA en el primer segundo (mucha gente mira sin sonido).
            # En el titular se censura con # ("hija de p#ta"): el * marca la palabra amarilla.
            m0 = re.search(r"return\s*\[\s*(['\"`])(.*?)\1\s*,\s*(['\"`])(.*?)\3", js)
            if m0:
                t0 = (m0.group(2) + ' ' + m0.group(4)).lower().replace('*', '')
                if not re.search(TITULAR_INSULTO, t0):
                    (A if armado else E)('el titular de la escena 0 no putea («' + (m0.group(2) + ' / ' + m0.group(4))[:60] +
                      '»): el insulto también va en pantalla desde el primer segundo (ej. "Este hijo de p#ta / *vive sin cabeza*")')
        sbp = f'{REPO}/demo/manual/{pj["base"]}/storyboard.json'
        try:
            sb = json.load(open(sbp, encoding='utf-8'))
        except Exception as e:
            E(f'storyboard de demo/manual/{pj["base"]} roto o falta ({e})'); continue
        if FALTA in json.dumps(sb, ensure_ascii=False):
            E(f'el storyboard todavía dice {FALTA}')
        if str(sb.get('id', cid)) != cid:
            E(f'id distinto: plugin.json dice {cid} y el storyboard {sb.get("id")}')
        esc = sb.get('scenes') or []
        if not esc or not all(isinstance(s, dict) and s.get('text') for s in esc):
            E('"scenes" vacío o hay escenas sin "text"'); continue
        texto = ' '.join(s['text'] for s in esc)
        tn = norm(texto)
        seg = len(texto.split()) / PALABRAS_SEG
        if solo_guion:
            print(f'{c}: dura unos {seg:.0f} s' + ('  → RECORTAR antes de dibujar (regla 35-55 s)' if seg > 55 else
                  '  → alargar un poco (regla 35-55 s)' if seg < 35 and sb.get('formato') != 'consejo' else '  → bien, ya se puede dibujar'))
        if seg > 58:
            E(f'dura unos {seg:.0f} s: pasa el minuto de los Shorts')
        elif seg > 50 or seg < 15:
            A(f'dura unos {seg:.0f} s')
        primera = esc[0]['text'].strip()
        # 08/12: el llamado ("Escuchame, forro:") es opcional; lo que no puede faltar es una puteada en la primera frase
        # (fórmula de los mejores: dato fuerte + puteada al protagonista, como cucaracha/panda/ornitorrinco)
        frase1 = re.split(r'[.!?]', primera)[0]
        if sb.get('formato') == 'consejo':   # 23/12: arranca con el problema surrealista y putea al final de la frase
            if not any(norm(w) in {norm(i) for i in INSULTOS} for w in palabras(esc[0]['text'])):
                A('el problema del consejo no putea al que mira')
            # 29/12: versión rápida (reglas/consejos.md). "La mayoría" y "Esto es un error" son donde más gente se va
            for s_ in esc:
                if re.match(r'\W*esto es un error\W*$', s_['text'], re.I):
                    A('"Esto es un error" en una escena aparte: es donde más gente se va. Pegar "Error." al final de "La mayoría…"')
                m_ = re.match(r'\W*(la mayor[ií]a[^.!?]*)', s_['text'], re.I)
                if m_ and len(palabras(m_[1])) > 8:
                    A(f'"La mayoría…" tiene {len(palabras(m_[1]))} palabras (máx. 8)')
            if seg > 26:
                A(f'consejo de unos {seg:.0f} s: tiene que durar 18 a 26')
        elif not any(norm(w) in {norm(i) for i in INSULTOS} or norm(w) in {'forro', 'sorete', 'pajero', 'chanta'}
                   for w in palabras(frase1)):
            E('la primera frase tiene que pegar: dato fuerte + puteada (al protagonista o un llamado tipo "Escuchame, forro:"). '
              f'Arranca: «{primera[:50]}»')
        # 08/12 (Valentín, MUY importante): los que más vistas tuvieron putean DE ENTRADA. El insulto ES el hook
        # ("La cucaracha es la hija de puta…", "Este hijo de puta en blanco y negro…"). Puteada en las primeras 8 palabras.
        elif not any(norm(w) in {norm(i) for i in INSULTOS} or norm(w) in {'forro', 'forra', 'sorete', 'pajero', 'chanta'}
                     for w in palabras(frase1)[:8]):
            E('el insulto ES el hook: la puteada tiene que estar en las primeras 8 palabras '
              '(«La cucaracha es la hija de puta…», «Este hijo de puta en blanco y negro…»). '
              f'Arranca: «{primera[:60]}»')
        ins = [w for w in palabras(texto) if norm(w) in {norm(i) for i in INSULTOS}]
        if not ins:
            E('no tiene ninguna puteada (regla: ningún video sin puteadas)')
        elif len(ins) < len(esc) * 0.6:
            A(f'pocas puteadas: {len(ins)} en {len(esc)} escenas (la regla es casi una por frase)')
        # 22/12 (análisis semanal): reglas de lo que pega. Para ids viejos solo avisa (no frena la tanda 204-218).
        R = E if num(cid) >= NUEVAS_REGLAS_DESDE else A
        habla_a_vos = lambda t: any(norm(w) in {norm(v) for v in VOS} for w in palabras(t))
        if not habla_a_vos(' '.join(s['text'] for s in esc[:2])):
            A('el dato no le habla al espectador en las dos primeras frases (sin "tu/vos/te"): los hits lo meten '
              'adentro ("viven en TU cara", "te revolcaste en caca")')
        ultima = esc[-1]['text'].strip()
        if re.search(r'(\bporque|\.\.\.|…|,)\s*$', ultima, re.I) or not re.search(r'[.!?]\s*$', ultima):
            R(f'el cierre termina cortado («…{ultima[-40:]}»): remate completo contra el espectador, sin loop')
        elif not habla_a_vos(ultima):
            A(f'el cierre no humilla al espectador («…{ultima[-50:]}»): los hits terminan contra vos '
              '("tiene menos cerebro que vos", "a vos no te festejan ni el cumpleaños")')
        if len(palabras(ultima)) > 30:
            A(f'el cierre tiene {len(palabras(ultima))} palabras: tiene que entrar en una línea (máx. ~30)')
        frases = [f for f in re.split(r'[.!?]+', texto) if palabras(f)]
        cortitas = [f.strip() for f in frases if len(palabras(f)) <= 3]
        if len(cortitas) < 2:
            A(f'ritmo: {len(cortitas)} remate(s) de 1-3 palabras; poné al menos 2 ("Cero.", "Cuarenta.", "Y vive igual.")')
        for i, s_ in enumerate(esc[:3]):
            for f in re.split(r'[.!?]+', s_['text']):
                if len(palabras(f)) > 20:
                    A(f'escena {i}: frase de {len(palabras(f))} palabras en el arranque (máx. 20): cortala')
                    break
        for k in sb.get('keywords', []):
            if norm(k) not in tn:
                A(f'la palabra clave "{k}" no aparece en el guion (no se va a pintar)')
        if not sb.get('caption_replace'):
            A('falta caption_replace (los subtítulos van a mostrar las puteadas sin asterisco)')
        for fx in sb.get('sfx', []):
            if fx.get('tipo') not in SFX_TIPOS:
                E(f'efecto "{fx.get("tipo")}" no existe ({", ".join(sorted(SFX_TIPOS))})')
            elif fx.get('tipo') == 'wav' and not os.path.isfile(os.path.join(os.path.dirname(sbp), fx.get('archivo', '-'))):
                E(f'efecto wav: no está el archivo {fx.get("archivo")} en demo/manual/{pj["base"]}/')
            i = fx.get('escena', 0)
            if not isinstance(i, int) or not 0 <= i < len(esc):
                E(f'efecto en la escena {i}, pero hay {len(esc)}')
            elif 'palabra' in fx and norm(fx['palabra']) not in norm(esc[i]['text']):
                A(f'el efecto "{fx.get("tipo")}" busca "{fx["palabra"]}" y no está en la escena {i}')
        idea = sb.get('idea')
        ya = any(str(x['id']) == cid for x in ideas)
        if idea:
            falta = [k for k in ('title', 'yt_title', 'narration', 'tags', 'playlist', 'question', 'desde')
                     if not idea.get(k)]
            if falta:
                E('al bloque "idea" le falta: ' + ', '.join(falta))
            if not idea.get('tiktok'):
                A('falta "tiktok" en el bloque idea (la descripción de TikTok)')
            elif re.search(r'hij[oa] de p|\bhdp\b', idea['tiktok'], re.I) and num(cid) >= NUEVAS_REGLAS_DESDE:
                # 23/12: la serie con "hijo de puta" en el texto quedó en ~10 mil (medusa 22 % en Para ti) y los demás en ~70 mil
                E('"tiktok" dice "hijo de puta": en el TEXTO de TikTok no va (arrancá con "Este bicho…"); el insulto queda en el video')
            for m in (tt_repetido(idea['tiktok'], c) if idea.get('tiktok') else []):
                A(m)
            if idea.get('tiktok') and '?' not in idea['tiktok']:
                A('"tiktok" sin pregunta: terminala con una (ej. "¿Qué bicho querés que putee?") para sumar comentarios')
            if re.search(r'\(pedido', idea.get('yt_title', ''), re.I):
                A('yt_title con "(pedido de …)": en YouTube nadie conoce al seguidor (igual se saca solo al subir)')
            if len(idea.get('yt_title', '')) > 100:
                E(f'yt_title tiene {len(idea["yt_title"])} caracteres (YouTube corta en 100)')
            de = idea.get('desde', '')
            if de and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', de):
                E(f'"desde" tiene que ser AAAA-MM-DD (dice {de})')
            elif de and de < hoy:
                A(f'"desde" ({de}) ya pasó: sale en el próximo horario libre')
            elif de:
                mismo = [x['id'] for x in pendientes if x.get('desde') == de and str(x['id']) != cid]
                if len(mismo) >= 2:
                    A(f'el {de} ya tiene {len(mismo)} en la cola ({", ".join(map(str, mismo))})')
            if idea.get('playlist') and idea['playlist'] not in {x.get('playlist') for x in ideas}:
                A(f'playlist nueva: "{idea["playlist"]}"')
            if not ya:
                for _, i, t in parecidos(idea.get('title', ''), cid)[:2]:
                    A(f'tema parecido a {i} «{t}»')
        elif not ya:
            A('no trae bloque "idea" y el id no está en ideas.json: si se publica, no entra a la cola de YouTube')
    for a in avisos:
        print('  aviso  ', a)
    for e in errores:
        print('  ERROR  ', e)
    print(f'validar: {len(carpetas)} carpetas, {len(errores)} errores, {len(avisos)} avisos')
    return not errores


def completar(c):
    """Antes de subir: idea.narration = guion sin el llamado ni las puteadas fuertes, y keywords si están vacías."""
    pj = plugin(c)
    if not pj:
        return
    p = f'demo/manual/{pj["base"]}/storyboard.json'
    try:
        sb = leer(p)
    except Exception:
        return
    if not sb or FALTA in json.dumps(sb, ensure_ascii=False):
        return
    cambio = False
    idea = sb.get('idea') or {}
    if idea and (not idea.get('narration') or idea['narration'].startswith('(la completa')):
        txt = ' '.join(s['text'] for s in sb['scenes'][1:])
        idea['narration'] = txt[:900]; cambio = True
    if not sb.get('keywords'):
        cuenta = {}
        for w in palabras(' '.join(s['text'] for s in sb['scenes'])):
            if len(w) > 4 and norm(w) not in VACIAS and norm(w) not in {norm(i) for i in INSULTOS}:
                cuenta[w] = cuenta.get(w, 0) + 1
        sb['keywords'] = [w for w, _ in sorted(cuenta.items(), key=lambda kv: -kv[1])[:20]]; cambio = True
    if cambio:
        escribir(p, sb)


# ---------------------------------------------------------------- subir / lanzar / esperar / revisar
MOTOR = ['canal.py', 'demo/manual/render.py', 'demo/plugin/_base', 'demo/plugin/preparar.py', 'corto.py', 'music.py',
         'generate.py', 'escuchar.py', 'papel.py', 'voz_freno.py', 'demo/papel_nuevo', '.github/workflows/papel.yml',
         '.github/workflows/voz_sola.yml', '.github/workflows/plugin.yml', '.github/workflows/escuchar.yml']


def subir(carpetas, forzar=False):
    pull()
    for c in carpetas:
        completar(c)
    if not validar(carpetas) and not forzar:
        sys.exit('subir: no subo nada hasta arreglar los errores (o usar --forzar)')
    rutas = []
    for c in carpetas:
        # (15/12) si cambió el dibujo, el guion, la voz o los tiempos, el video armado quedó viejo: se borra para que
        # publicar lo vuelva a filmar (pasó con los ácaros: publicar copió la versión con loop)
        pj0 = plugin(c)
        vid = f'demo/plugin/{c}/video.mp4'
        cambios = sh('git', 'status', '--porcelain', '--', f'demo/plugin/{c}', *( [f'demo/manual/{pj0["base"]}'] if pj0 else []))
        if os.path.exists(f'{REPO}/{vid}') and any(l and not l.endswith(('video.mp4', 'qa.txt')) for l in cambios.splitlines()):
            sh('git', 'rm', '-q', '--cached', '--ignore-unmatch', vid); os.remove(f'{REPO}/{vid}')
            print(f'subir: {c} cambió → borro el video.mp4 viejo (armar/publicar lo filma de nuevo)')
        rutas.append(f'demo/plugin/{c}')
        pj = plugin(c)
        if pj and os.path.isdir(f'{REPO}/demo/manual/{pj["base"]}'):
            rutas.append(f'demo/manual/{pj["base"]}')
    # (15/12) los cambios del motor viajan SIEMPRE con el video: si no, la corrida arranca con el código viejo
    # (pasó con los ácaros: la voz se pagó dos veces)
    motor = [r for r in MOTOR if sh('git', 'status', '--porcelain', '--', r)]
    if motor:
        print('subir: también subo cambios del motor:', ' '.join(motor))
        rutas += motor
    if push(rutas, f'Tanda: {" ".join(carpetas)}'):
        print('subir: OK', sh('git', 'rev-parse', '--short', 'HEAD'))
    else:
        print('subir: nada nuevo')


def ultima_corrida(wf='plugin.yml'):
    return sh('gh', 'run', 'list', '-w', wf, '-L', '1', '--json', 'databaseId', '-q', '.[0].databaseId')


def disparar(wf, **inputs):
    """Lanza un workflow y devuelve el id de la corrida nueva."""
    antes = ultima_corrida(wf)
    a = ['gh', 'api', '-X', 'POST', f'repos/valenshorts/shorts-ia/actions/workflows/{wf}/dispatches', '-f', 'ref=main']
    for k, v in inputs.items():
        a += ['-f', f'inputs[{k}]={v}']
    for _ in range(4):
        r = subprocess.run(a, cwd=REPO, capture_output=True, text=True)
        if r.returncode == 0:
            break
        time.sleep(5)
    else:
        sys.exit(f'{wf}: no se pudo lanzar\n{r.stderr}')
    for _ in range(30):
        time.sleep(2)
        n = ultima_corrida(wf)
        if n != antes:
            print(f'{wf}: lanzado (corrida {n})'); return n
    print(f'{wf}: lanzado (todavía no aparece la corrida)')


def voz(c, forzar=False):
    """(29/12) Paga la voz UNA vez, después de contar cuánto gasta. Sin --forzar frena si no conviene (voz_freno.py)."""
    import voz_freno
    pull()
    pj = plugin(c) or sys.exit(f'voz: no existe {c}')
    if hay(f'demo/manual/{pj["base"]}/voz_sola.m4a') or hay(f'demo/manual/{pj["base"]}/voz.m4a'):
        print(f'voz: {c} ya la tiene, no se paga de nuevo'); return True
    if not validar([c], solo_guion=True) and not forzar:
        sys.exit('voz: arreglá el guion ANTES de pagar la voz')
    sb = storyboard(c)
    try:
        voz_freno.revisar(' '.join(x['text'] for x in sb['scenes']), largo=bool(sb.get('largo')), propia=pj['base'], forzar=forzar)
    except voz_freno.Freno as e:
        sys.exit(f'voz: FRENO. {e}')
    completar(c)
    push([f'demo/plugin/{c}', f'demo/manual/{pj["base"]}'] + [r for r in MOTOR if hay_cambios(r)], f'Guion: {c}')
    ok = esperar(disparar('voz_sola.yml', carpeta=c))
    pull()
    return ok


def hay_cambios(r):
    return bool(sh('git', 'status', '--porcelain', '--', r))


def lanzar(carpetas, accion):
    # (29/12) papel nuevo va por papel.yml (papel.py) y lo demás por plugin.yml: nunca se pisan los estilos
    nuevos = [c for c in carpetas if es_papel(c)]
    if nuevos and len(nuevos) < len(carpetas):
        sys.exit(f'{accion}: no mezclar estilos en un pedido. En papel nuevo: {", ".join(nuevos)}')
    if nuevos and accion == 'publicar':
        for c in nuevos:
            q = f'{REPO}/demo/plugin/{c}/qa.txt'
            if not hay(f'demo/plugin/{c}/video.mp4'):
                sys.exit(f'publicar: {c} no está armado')
            if os.path.exists(q) and open(q).read().strip():
                sys.exit(f'publicar: {c} tiene problemas sin arreglar:\n{open(q).read()}')
    if accion == 'publicar':  # 25/12 (Valentín): ningún Short sale sin miniatura
        sin = [c for c in carpetas if not hay(f'manual/miniaturas/{(plugin(c) or {}).get("id")}.jpg')]
        if sin:
            sys.exit(f'publicar: falta la miniatura de {", ".join(sin)}. canal.py miniatura <c> <segundo> "LÍNEA 1" "LÍNEA 2" '
                     '(mirarla y subirla al repo)')
    if nuevos:
        rid = disparar('papel.yml', carpeta=' '.join(carpetas), accion=accion)
        if accion == 'publicar':
            marcar_pedidos(carpetas)
        return rid
    antes = ultima_corrida()
    for intento in range(4):
        r = subprocess.run(['gh', 'api', '-X', 'POST',
                            'repos/valenshorts/shorts-ia/actions/workflows/plugin.yml/dispatches', '-f', 'ref=main',
                            '-f', f'inputs[carpeta]={" ".join(carpetas)}', '-f', f'inputs[accion]={accion}'],
                           cwd=REPO, capture_output=True, text=True)
        if r.returncode == 0:
            break
        time.sleep(5)
    else:
        sys.exit(f'{accion}: no se pudo lanzar\n{r.stderr}')
    if accion == 'publicar':
        marcar_pedidos(carpetas)
    for _ in range(30):
        time.sleep(2)
        nuevo_id = ultima_corrida()
        if nuevo_id != antes:
            print(f'{accion}: lanzado (corrida {nuevo_id})'); return nuevo_id
    print(f'{accion}: lanzado (todavía no aparece la corrida)')


def esperar(run_id=None):
    run_id = run_id or ultima_corrida()
    while True:
        st = sh('gh', 'run', 'view', str(run_id), '--json', 'status,conclusion', '-q', '.status+" "+.conclusion')
        if st.startswith('completed'):
            break
        time.sleep(30)
    ok = st.endswith('success')
    log = sh('gh', 'run', 'view', str(run_id), '--log', check=False)
    avisos = sorted({re.split(r'::warning::|##\[warning\]', l)[-1] for l in log.splitlines()
                     if ('::warning::' in l or '##[warning]' in l) and '\x1b[36;1m' not in l and 'Node.js 20' not in l})
    print(f'corrida {run_id}: {"OK" if ok else "FALLÓ"}')
    for a in avisos:
        print('  aviso:', a)
    if not ok:
        print(sh('gh', 'run', 'view', str(run_id), '--log-failed', check=False)[-3000:])
    return ok


def papel_resultado(carpetas):
    """Lo que hay que mirar después de armar en papel nuevo: nada si el control dio bien; si no, UNA imagen con los problemas."""
    pull()
    for c in carpetas:
        d = f'demo/plugin/{c}'
        q = open(f'{REPO}/{d}/qa.txt', encoding='utf-8').read().strip() if os.path.exists(f'{REPO}/{d}/qa.txt') else 'sin control'
        if not hay(f'{d}/video.mp4'):
            print(f'{c}: NO se armó'); continue
        print(f'{c}: ' + ('control OK, no hace falta mirar cuadros' if not q else f'ARREGLAR\n{q}' +
              (f'\nMIRAR SOLO: {REPO}/{d}/problemas.jpg' if hay(f'{d}/problemas.jpg') else '')))


def escuchar(carpetas):
    """(15/12) earshot escucha el video armado en GitHub (escuchar.yml: ahí sí llega a huggingface.co) y deja
    demo/plugin/<c>/escucha.md: qué suena en cada efecto, si cae en su palabra, volumen y puntaje general."""
    antes = ultima_corrida('escuchar.yml')
    r = subprocess.run(['gh', 'api', '-X', 'POST', 'repos/valenshorts/shorts-ia/actions/workflows/escuchar.yml/dispatches',
                        '-f', 'ref=main', '-f', f'inputs[carpeta]={" ".join(carpetas)}'], cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        print('escuchar: no se pudo lanzar', r.stderr.strip()); return False
    rid = None
    for _ in range(30):
        time.sleep(2)
        rid = ultima_corrida('escuchar.yml')
        if rid != antes:
            break
    print(f'escuchar: lanzado (corrida {rid}); tarda ~5-10 min la primera vez (baja los modelos)')
    ok = esperar(rid)
    pull()
    for c in carpetas:
        f = f'{REPO}/demo/plugin/{c}/escucha.md'
        print(open(f, encoding='utf-8').read() if os.path.exists(f) else f'{c}: sin escucha.md')
    return ok


def escenas_de(c):
    p = f'{REPO}/demo/plugin/{c}/assets/data.js'
    if not os.path.exists(p):
        return []
    s = open(p, encoding='utf-8').read()
    try:
        return json.loads(s[s.index('{'):s.rindex('}') + 1])['scenes']
    except Exception:
        return []


def movimiento(mp4, d):
    """Diferencia media entre cuadros (4 por segundo, 90x160, gris) → lista de (segundo, valor)."""
    import numpy as np
    w, h = 90, 160
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', f'fps=4,scale={w}:{h},format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8)[: len(raw) // (w * h) * w * h].reshape(-1, h, w).astype(np.int16)
    if len(fr) < 2:
        return []
    dif = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    return [((i + 1) / 4, float(v)) for i, v in enumerate(dif)]


def revisar(carpetas, manual=False, tt=False):
    from PIL import Image, ImageDraw
    pull()
    os.makedirs(OUT, exist_ok=True)
    filas = []
    for c in carpetas:
        mp4 = f'{REPO}/manual/{c}.mp4' if manual else f'{REPO}/demo/plugin/{c}/video.mp4'
        if not bajar(mp4[len(REPO) + 1:]):
            print(f'{c}: falta el video'); continue
        qa_f = f'{REPO}/demo/plugin/{c}/qa.txt'
        qa = open(qa_f).read().strip() if (not manual and os.path.exists(qa_f)) else ''
        d = float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4))
        esc = (escenas_de(c) if not manual else []) or [{'key': f'{i + 1}', 'a': d * i / 6, 'b': d * (i + 1) / 6}
                                                       for i in range(6)]
        mov = movimiento(mp4, d)
        cuadros, notas = [], []
        for s in esc:
            vals = [v for t, v in mov if s['a'] + 0.3 <= t <= s['b']]
            m = sum(vals) / len(vals) if vals else 0
            quieto = sum(1 for v in vals if v < 0.15) / 4        # segundos casi sin cambio
            if m < 0.6 or quieto >= 1.0:
                notas.append(f'{s["key"]} (mov {m:.1f}, {quieto:.1f} s casi quieto)')
            f = f'{OUT}/f_{c}_{s["key"]}.png'
            sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{(s["a"] + s["b"]) / 2:.2f}', '-i', mp4, '-frames:v', '1',
               '-vf', 'scale=180:-2', f)
            im = Image.open(f).convert('RGB')
            dr = ImageDraw.Draw(im)
            dr.rectangle([0, 0, im.width, 18], fill=(0, 0, 0))
            dr.text((3, 3), f'{s["key"]} {m:.1f}', fill=(255, 80, 80) if m < 0.6 else (255, 255, 255))
            cuadros.append(im)
        fila = Image.new('RGB', (sum(i.width for i in cuadros), max(i.height for i in cuadros)))
        x = 0
        for im in cuadros:
            fila.paste(im, (x, 0)); x += im.width
        filas.append(fila)
        extra = ''
        if tt:
            extra = f'  tiktok: {os.path.getsize(tt_comprimir(c, mp4, d)) // 1024} KB'
        print(f'{c}: {d:.1f} s  control: {"OK" if not qa else "TRAMOS QUIETOS: " + qa[:80]}  '
              f'movimiento: {"OK" if not notas else "MIRAR " + "; ".join(notas)}{extra}')
    if filas:
        hoja = Image.new('RGB', (max(i.width for i in filas), sum(i.height for i in filas)))
        y = 0
        for i in filas:
            hoja.paste(i, (0, y)); y += i.height
        hoja.save(f'{OUT}/hoja.png')
        print('hoja:', f'{OUT}/hoja.png', '(mirarla solo si algo dice MIRAR, o para chequear el dibujo una vez)')
    # 09/12 (Valentín: "se superponen las palabras al final del panda"): hoja densa, 1,5 cuadros por segundo, para
    # buscar textos que se pisan entre sí o tapan al bicho. MIRARLA SIEMPRE antes de publicar un video nuevo.
    for c in carpetas:
        mp4 = f'{REPO}/manual/{c}.mp4' if manual else f'{REPO}/demo/plugin/{c}/video.mp4'
        if os.path.exists(mp4):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vf', 'fps=1.5,scale=216:-1,tile=10x7',
                            '-frames:v', '1', f'{OUT}/denso_{c}.png'])
            print(f'MIRAR {OUT}/denso_{c}.png: ningún texto pisando otro texto ni la cara del bicho')


# ---------------------------------------------------------------- pedidos
def marcar_pedidos(carpetas):
    """Al publicar: los pedidos cuyo autor coincide con "pedido" del storyboard (o "pedido de X" del título) quedan hechos."""
    datos = leer('pedidos.json', {'pedidos': []})
    nombres = {}
    for c in carpetas:
        sb = storyboard(c) or {}
        n = sb.get('pedido') or (re.search(r'pedido de ([^)]+)\)', sb.get('title', '')) or [None, None])[1]
        if n:
            nombres[norm(n).strip()] = c
    if not nombres:
        return
    hechos = []
    for p in datos.get('pedidos', []):
        a = norm(p.get('autor', '')).lstrip('@')
        for n, c in nombres.items():
            if not p.get('hecho') and n and (n in a or a in n and len(a) > 2):
                p['hecho'] = True; p['video'] = p.get('video'); p['resuelto_con'] = c; hechos.append(p['autor'])
    if hechos:
        escribir('pedidos.json', datos)
        push(['pedidos.json'], 'Pedidos hechos: ' + ', '.join(hechos))
        print('pedidos: marcados hechos ' + ', '.join(hechos))
    else:
        print('pedidos: ' + ', '.join(nombres) + ' no está en pedidos.json (seguro vino de TikTok): nada que marcar')


def pedido_hecho(texto):
    pull()
    datos = leer('pedidos.json', {'pedidos': []})
    t = norm(texto)
    hits = [p for p in datos['pedidos'] if not p.get('hecho') and (t in norm(p.get('autor', '')) or t in norm(p.get('texto', '')))]
    for p in hits:
        p['hecho'] = True
    if hits:
        escribir('pedidos.json', datos)
        push(['pedidos.json'], f'Pedidos hechos: {texto}')
    print(f'pedido: {len(hits)} marcados hechos')


# ---------------------------------------------------------------- TikTok
def tt_reg():
    return leer('tiktok_programados.json', {'programados': [], 'no_publicar': []})


def tt_slots(dias=10):
    t0 = ahora()
    out = []
    for d in range(dias + 1):
        dia = (t0 + dt.timedelta(days=d)).date()
        for h in TT_HORAS:
            hh, mm = map(int, h.split(':'))
            t = dt.datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=AR)
            if t > t0 + dt.timedelta(minutes=30) and t <= t0 + dt.timedelta(days=10):
                out.append(t)
    return out


def tt_desc(c):
    sb = storyboard(c) or {}
    idea = sb.get('idea') or {}
    if idea.get('tiktok'):
        return idea['tiktok']
    pj = plugin(c) or {}
    x = next((i for i in leer('ideas.json', []) if str(i['id']) == str(pj.get('id'))), {})
    q = idea.get('question') or x.get('question') or ''
    return q or None


def _cierre_tt(d):
    """Última frase del texto, sin hashtags ni emojis, para comparar cierres."""
    d = re.sub(r'#\w+', '', d)
    fr = [f for f in re.split(r'(?<=[.!?])\s+|¿', d) if palabras(f)]
    return ' '.join(palabras(norm(fr[-1]))) if fr else ''


def _tags_tt(d):
    return {norm(x) for x in re.findall(r'#(\w+)', d)}


def tt_repetido(desc, c=None, n=8):
    """(29/12) Compara un texto con los n que salen antes: mismo cierre, mismos hashtags o mismo arranque."""
    reg = [p['carpeta'] for p in tt_reg()['programados']]
    ult = (reg[:reg.index(c)] if c in reg[1:] else [x for x in reg if x != c])[-n:]   # los n que salen antes que este
    otros = [(o, tt_desc(o) or '') for o in ult]
    cie, tg, arr = _cierre_tt(desc), _tags_tt(desc), palabras(norm(desc))[:4]
    m = []
    q = [o for o, d in otros if cie and _cierre_tt(d) == cie]
    if len(q) >= 2:
        m.append(f'texto de TikTok: el cierre «{cie}» ya está en {len(q)} de los últimos {len(otros)} ({", ".join(q[:4])}): poné otro')
    q = [o for o, d in otros if tg and len(tg & _tags_tt(d)) >= len(tg) - 1]
    if len(q) >= 3:
        fijos = set.intersection(tg, *[_tags_tt(d) for o, d in otros if o in q])
        m.append(f'texto de TikTok: hashtags casi iguales a {len(q)} de los últimos {len(otros)}. Se repiten siempre: '
                 f'{" ".join("#" + x for x in sorted(fijos))}: cambiá al menos dos por otros del tema')
    q = [o for o, d in otros if len(arr) == 4 and palabras(norm(d))[:4] == arr]
    if len(q) >= 2:
        m.append(f'texto de TikTok: arranca igual que {", ".join(q[:4])} («{" ".join(arr)}…»)')
    return m


def tt_textos(carpetas):
    """canal.py tt textos [carpetas…]: qué textos se repiten. Sin carpetas: todo lo que falta salir."""
    if not carpetas:
        t = ahora()
        def fecha(p):
            d, m = int(p['cuando'][:2]), int(p['cuando'][3:5])
            return dt.datetime(t.year + (m < t.month - 6), m, d, int(p['cuando'][6:8]), int(p['cuando'][9:11]), tzinfo=AR)
        carpetas = [p['carpeta'] for p in tt_reg()['programados'] if fecha(p) > t]
    malos = 0
    for c in carpetas:
        d = tt_desc(c)
        m = tt_repetido(d, c) if d else ['sin texto de TikTok']
        malos += bool(m)
        for x in m:
            print(f'  {c}: {x}')
    print(f'textos: {len(carpetas)} revisados, {malos} con algo repetido')


JS_SUBIR = ("(async()=>{{const r=await fetch({url});if(!r.ok)return 'no bajó el video: '+r.status;"
            "const b=await r.blob();const i=document.querySelector('input[type=file]');if(!i)return 'no encontré el input';"
            "const d=new DataTransfer();d.items.add(new File([b],{nombre},{{type:'video/mp4'}}));i.files=d.files;"
            "i.dispatchEvent(new Event('change',{{bubbles:true}}));await new Promise(s=>setTimeout(s,15000));"
            "const AF=Object.getPrototypeOf(async function(){{}}).constructor;"
            "new AF('DESC','DAY','MONTH','HH','MM',localStorage.__auto)({desc},'{dia}','{mes}','{hh}','{mm}');"
            "return 'subido '+(b.size/1048576).toFixed(1)+' MB, programando'}})()")


def tt_plan(carpetas):
    pull()
    reg = tt_reg()
    ocupados = {p['cuando'] for p in reg['programados']}
    hechos = {p['carpeta'] for p in reg['programados']}
    if not carpetas:   # por defecto: armados, sin tramos quietos, con id más nuevo que lo ya programado
        tope = max([num((plugin(p['carpeta']) or {}).get('id', -1)) for p in reg['programados']] + [0])
        carpetas = []
        for c in carpetas_plugin():
            pj = plugin(c) or {}
            if (num(pj.get('id')) > tope and str(pj.get('id')) not in map(str, reg['no_publicar'] + reg.get('esperan_ok', []))
                    and not ((storyboard(c) or {}).get('idea') or {}).get('solo_youtube')):
                carpetas.append(c)
        carpetas.sort(key=lambda c: num(plugin(c)['id']))
    listos, problemas = [], []
    for c in carpetas:
        qa = f'{REPO}/demo/plugin/{c}/qa.txt'
        if c in hechos:
            problemas.append(f'{c}: ya está programado')
        elif not hay(f'demo/plugin/{c}/video.mp4'):
            problemas.append(f'{c}: no está armado')
        elif os.path.exists(qa) and open(qa).read().strip():
            problemas.append(f'{c}: tiene tramos quietos')
        else:
            listos.append(c)
    libres = [t for t in tt_slots() if t.strftime('%d/%m %H:%M') not in ocupados]
    print(f'Huecos libres en los próximos 10 días: {len(libres)}' +
          (' → ' + ', '.join(t.strftime('%d/%m %H:%M') for t in libres[:12]) if libres else ''))
    for p in problemas:
        print('  ' + p)
    if not listos:
        print('No hay videos listos para programar.'); return
    print('\nEn tiktokstudio/upload (una pestaña nueva por video), correr la línea "js". Después leer window.__st.')
    # los "estrella" (serie o --estrella) van primero a la hora fuerte (TT_FUERTE; hasta el 23/12 era las 19:00)
    estrellas = [c for c in listos if (storyboard(c) or {}).get('estrella')]
    resto = [c for c in listos if c not in estrellas]
    l19 = [t for t in libres if t.strftime('%H:%M') == TT_FUERTE]
    lot = [t for t in libres if t.strftime('%H:%M') != TT_FUERTE]
    pares = list(zip(estrellas, l19)) + list(zip(resto, lot + l19[len(estrellas):]))
    sobran = [c for c in estrellas[len(l19):]]
    pares += list(zip(sobran, [t for t in lot if t not in {x[1] for x in pares}]))
    pares.sort(key=lambda x: x[1])
    marcar = []
    for c, t in pares:
        desc = tt_desc(c) or 'DESCRIPCIÓN'
        sha = sh('git', 'log', '-1', '--format=%H', '--', f'demo/plugin/{c}/video.mp4')
        url = f'{RAW}/{sha}/demo/plugin/{c}/video.mp4'
        args = dict(desc=json.dumps(desc, ensure_ascii=False), dia=t.day, mes=MESES[t.month - 1],
                    hh=f'{t:%H}', mm=f'{t:%M}')
        print(f'## {t:%d/%m %H:%M}  {c}' + ('   FALTA descripción ("tiktok" en el bloque idea)' if desc == 'DESCRIPCIÓN' else ''))
        print('   ' + desc.replace('\n', ' | '))
        for m in tt_repetido(desc, c):
            print('   ⚠️ ' + m)
        print('   js: ' + JS_SUBIR.format(url=json.dumps(url), nombre=json.dumps(f'{c}.mp4'), **args))
        print("   respaldo (si el fetch falla): canal.py revisar --tt " + c + " → file_upload de "
              f"{TT}/tt_{c}.mp4 → const AF=Object.getPrototypeOf(async function(){{}}).constructor; "
              f"new AF('DESC','DAY','MONTH','HH','MM',localStorage.__auto)({args['desc']},'{t.day}',"
              f"'{args['mes']}','{t:%H}','{t:%M}'); 'ok'")
        marcar.append(f'{c} {t:%d/%m %H:%M}')
    print('\nCuando estén todos programados: python3 canal.py tt marcar ' + ' '.join(marcar))
    if len(listos) > len(libres):
        print(f'\nSobran {len(listos) - len(libres)}: {", ".join(listos[len(libres):])} (TikTok deja hasta 10 días)')


def tt_comprimir(c, mp4=None, d=None):
    """Versión < 3,7 MB (720p, mala calidad). Solo respaldo: lo normal ahora es tt_partes (calidad original)."""
    mp4 = mp4 or f'{REPO}/demo/plugin/{c}/video.mp4'
    d = d or float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4))
    os.makedirs(TT, exist_ok=True); os.makedirs(TT_SUBIR, exist_ok=True)
    vb = int(3.6 * 8 * 1024 * 1024 / d - 96000)
    sh('ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-b:v', str(vb),
       '-maxrate', str(int(vb * 1.2)), '-bufsize', str(vb * 2), '-preset', 'slow', '-c:a', 'aac', '-b:a',
       '96k', '-movflags', '+faststart', f'{TT}/tt_{c}.mp4')
    shutil.copy(f'{TT}/tt_{c}.mp4', f'{TT_SUBIR}/tt_{c}.mp4')
    return f'{TT_SUBIR}/tt_{c}.mp4'


PARTE = int(3.5 * 1024 * 1024)   # file_upload de Claude in Chrome acepta hasta ~3,8 MB por llamada


def tt_partes(c, mp4=None):
    """Corta el video ORIGINAL (sin recomprimir) en pedazos de 3,5 MB para file_upload; en TikTok se pegan con JS."""
    mp4 = mp4 or f'{REPO}/demo/plugin/{c}/video.mp4'
    os.makedirs(TT_SUBIR, exist_ok=True)
    for f in os.listdir(TT_SUBIR):
        if f.startswith(f'tt_{c}.parte'):
            os.remove(f'{TT_SUBIR}/{f}')
    data = open(mp4, 'rb').read()
    rutas = []
    for k in range(0, len(data), PARTE):
        r = f'{TT_SUBIR}/tt_{c}.parte{k // PARTE + 1:02d}'
        open(r, 'wb').write(data[k:k + PARTE]); rutas.append(r)
    return rutas, len(data)


# 1) crea un input por parte (visibles arriba, para que find los encuentre)
JS_PARTES_CREAR = ("document.querySelectorAll('.__parte').forEach(e=>e.remove());"
                   "for(let k=1;k<={n};k++){{const i=document.createElement('input');i.type='file';"
                   "i.className='__parte';i.setAttribute('aria-label','parte '+k);i.title='parte '+k;"
                   "i.style.cssText='position:fixed;top:'+(k*22)+'px;left:0;z-index:999999;width:220px;height:20px';"
                   "document.body.appendChild(i)}}'creados {n}'")
# 2) pega las partes y las mete en el input de TikTok (NO programa)
JS_PARTES_PEGAR = ("(async()=>{{const ps=[...document.querySelectorAll('.__parte')];"
                   "if(ps.some(p=>!p.files.length))return 'faltan partes: '+ps.map((p,k)=>p.files.length?'':k+1).join(' ');"
                   "const b=new Blob(ps.map(p=>p.files[0]),{{type:'video/mp4'}});"
                   "if(b.size!=={total})return 'tamaño mal: '+b.size+' (esperaba {total})';"
                   "const i=[...document.querySelectorAll('input[type=file]')].find(x=>!x.classList.contains('__parte'));"
                   "if(!i)return 'no encontré el input de TikTok';"
                   "const d=new DataTransfer();d.items.add(new File([b],{nombre},{{type:'video/mp4'}}));i.files=d.files;"
                   "i.dispatchEvent(new Event('change',{{bubbles:true}}));ps.forEach(p=>p.remove());"
                   "await new Promise(s=>setTimeout(s,15000));"
                   "return 'cargado '+(b.size/1048576).toFixed(1)+' MB en calidad original: ahora la portada, después js e'}})()")
# 3) 25/12: aparte, para poder poner la portada propia antes de programar
JS_PROGRAMAR = ("const AF=Object.getPrototypeOf(async function(){{}}).constructor;"
                "new AF('DESC','DAY','MONTH','HH','MM',localStorage.__auto)({desc},'{dia}','{mes}','{hh}','{mm}');'programando'")


def tt_manual(args):
    """Para que Valentín lo suba a mano: deja el video ORIGINAL en outputs (no comprimido) y la descripción."""
    pull()
    for c in args:
        mp4 = f'{REPO}/demo/plugin/{c}/video.mp4'
        if not bajar(f'demo/plugin/{c}/video.mp4'):
            print(f'{c}: no está armado'); continue
        os.makedirs('/mnt/user-data/outputs', exist_ok=True)
        dst = f'/mnt/user-data/outputs/{c}.mp4'
        shutil.copy(mp4, dst)
        print(f'{c}: {dst} ({os.path.getsize(dst) / 1048576:.1f} MB, calidad original)')
        print('   descripción: ' + (tt_desc(c) or '(sin idea.tiktok)'))


def tt_archivo(args):
    """Plan B directo (el fetch del repo falla dentro de TikTok): comprime, deja el archivo listo para file_upload
    e imprime la línea JS de __auto y el tt marcar. Uso: tt archivo c [DD/MM HH:MM] [c2 [DD/MM HH:MM] …]
    Sin fecha usa el próximo hueco libre de la grilla. Acepta cualquier horario (ej. hoy 18:15)."""
    forzar = '--forzar' in args
    args = [a for a in args if a != '--forzar']
    pull()
    reg = tt_reg()
    ocupados = {p['cuando'] for p in reg['programados']}
    pedidos, i = [], 0
    while i < len(args):
        c = args[i]; i += 1
        cuando = None
        if i + 1 < len(args) and re.fullmatch(r'\d{1,2}/\d{1,2}', args[i]):
            cuando = tt_cuando(args[i], args[i + 1]); i += 2
        pedidos.append((c, cuando))
    libres = [t.strftime('%d/%m %H:%M') for t in tt_slots() if t.strftime('%d/%m %H:%M') not in ocupados]
    marcar = []
    print('Pasos por video (UNA pestaña de TikTok a la vez: en pestañas de fondo la revisión de contenido se traba):')
    print('  1) pestaña nueva en tiktok.com/tiktokstudio/upload  2) js a (crea los inputs de las partes)')
    print('  3) file_upload de cada parte  4) js c (las pega)  5) portada (d)  6) js e (programa)  7) esperar ~10-12 min (revisión de TikTok) y leer window.__st hasta "OK … programado"')
    print('  NO tocar "Programar" a mano antes: el cartel que sale ofrece "Publicar ahora" (prohibido).\n')
    for c, cuando in pedidos:
        if not bajar(f'demo/plugin/{c}/video.mp4'):
            print(f'{c}: no está armado'); continue
        if c in {p['carpeta'] for p in reg['programados']}:
            print(f'  ojo: {c} ya figura programado en TikTok')
        if not cuando:
            if not libres:
                print(f'{c}: no hay huecos libres en la grilla, pasale fecha y hora'); continue
            cuando = libres.pop(0)
        elif cuando in ocupados and not forzar:
            # 22/12: pato y bagre salieron juntos el 19/12 19:00 y se comieron entre ellos en TikTok (8-9 mil vs
            # 180 mil y 66 mil del mismo video en Instagram). Nunca dos en el mismo horario.
            otro = next(p['carpeta'] for p in reg['programados'] if p['cuando'] == cuando)
            print(f'{c}: NO. {cuando} ya lo tiene {otro}. Elegí otro horario (o --forzar si de verdad lo querés ahí)'); continue
        dd, mm_, hh, mi = map(int, re.split(r'[/ :]', cuando))
        rutas, total = tt_partes(c)
        desc = tt_desc(c) or 'DESCRIPCIÓN'
        print(f'## {cuando}  {c}  ({total / 1048576:.1f} MB, calidad original, {len(rutas)} partes)')
        print(f'   a) js: ' + JS_PARTES_CREAR.format(n=len(rutas)))
        print('   b) por cada parte: find "parte N" → file_upload del archivo:')
        for k, r in enumerate(rutas, 1):
            print(f'      parte {k}: {r}')
        print('   c) js: ' + JS_PARTES_PEGAR.format(total=total, nombre=json.dumps(f'{c}.mp4')))
        for png in portada([c]):
            print(f'   d) PORTADA: "Editar portada" → "Subir portada" → file_upload de {png} → confirmar. Captura: ¿se ve la nuestra?')
        print('   e) js: ' + JS_PROGRAMAR.format(desc=json.dumps(desc, ensure_ascii=False), dia=dd, mes=MESES[mm_ - 1], hh=f'{hh:02d}', mm=f'{mi:02d}'))
        print("   chequeo: JSON.stringify(window.__st)")
        print(f'   respaldo viejo (720p, peor calidad): file_upload de {tt_comprimir(c)} al input de TikTok\n')
        marcar.append(f'{c} {cuando}')
    if marcar:
        print('Cuando estén todos programados: python3 canal.py tt marcar ' + ' '.join(marcar))


def tt_cuando(fecha, hora):
    d, m = map(int, fecha.split('/'))
    hh, mm = map(int, hora.split(':'))
    return f'{d:02d}/{m:02d} {hh:02d}:{mm:02d}'


def tt_marcar(args):
    forzar = '--forzar' in args
    args = [a for a in args if a != '--forzar']
    if len(args) % 3:
        sys.exit('uso: canal.py tt marcar carpeta DD/MM HH:MM [carpeta DD/MM HH:MM …]')
    pull()
    reg = tt_reg()
    hechos = []
    for i in range(0, len(args), 3):
        c, fecha, hora = args[i:i + 3]
        cuando = tt_cuando(fecha, hora)
        # 22/12: antes pisaba en silencio lo que ya estaba a esa hora (así se perdió el bagre del registro y salieron
        # dos juntos el 19/12 19:00). Ahora frena: si de verdad se reemplaza, --forzar.
        otro = next((p['carpeta'] for p in reg['programados'] if p['cuando'] == cuando and p['carpeta'] != c), None)
        if otro and not forzar:
            sys.exit(f'tt marcar: {cuando} ya lo tiene {otro}. Nunca dos en el mismo horario: elegí otro '
                     '(o --forzar si borraste el otro en TikTok Studio)')
        reg['programados'] = [p for p in reg['programados'] if p['cuando'] != cuando]
        pj = plugin(c) or {}
        reg['programados'].append({'cuando': cuando, 'carpeta': c, 'id': str(pj.get('id', '')),
                                   'titulo': (storyboard(c) or {}).get('title') or c,
                                   'anotado': ahora().strftime('%Y-%m-%d')})
        hechos.append(f'{c} el {cuando}')
    tt_ordenar(reg)
    escribir('tiktok_programados.json', reg)
    push(['tiktok_programados.json'], 'TikTok: ' + ', '.join(hechos))
    print('tt: anotado ' + ', '.join(hechos))


def tt_borrar(fecha, hora):
    pull()
    reg = tt_reg()
    cuando = tt_cuando(fecha, hora)
    reg['programados'] = [p for p in reg['programados'] if p['cuando'] != cuando]
    escribir('tiktok_programados.json', reg)
    push(['tiktok_programados.json'], f'TikTok: libre el {cuando}')
    print(f'tt: liberado {cuando}')


def tt_ordenar(reg):
    año = ahora().year
    def clave(p):
        d, m = int(p['cuando'][:2]), int(p['cuando'][3:5])
        y = año + (1 if m < ahora().month - 6 else 0)
        return (y, m, d, p['cuando'][6:])
    reg['programados'].sort(key=clave)
    # se borran los que ya salieron hace más de 15 días (el registro no crece para siempre)
    lim = ahora() - dt.timedelta(days=15)
    reg['programados'] = [p for p in reg['programados']
                          if dt.datetime(clave(p)[0], clave(p)[1], clave(p)[2], tzinfo=AR) >= lim]


# ---------------------------------------------------------------- notas / estado / cierre
NOTAS = 'notas.md'


def corto(carpetas):
    """Versión YouTube (25-32 s) con corto.py; si el video ya está publicado (manual/<id>.mp4), la deja en
    manual/yt/<id>.mp4 y la sube: el diario usa esa para YouTube; TikTok e Instagram siguen con la completa."""
    pull()
    rutas = []
    for c in carpetas:
        pj = plugin(c) or {}
        r = subprocess.run([sys.executable, os.path.join(REPO, 'corto.py'), c], capture_output=True, text=True, cwd=REPO)
        print(f'{c}: ' + (r.stdout.strip() or r.stderr.strip()[-300:]))
        y = f'{REPO}/demo/plugin/{c}/video_yt.mp4'
        if r.stdout.startswith('OK') and pj.get('id') and hay(f'manual/{pj["id"]}.mp4'):
            os.makedirs(f'{REPO}/manual/yt', exist_ok=True)
            shutil.copy(y, f'{REPO}/manual/yt/{pj["id"]}.mp4')
            rutas.append(f'manual/yt/{pj["id"]}.mp4')
        if os.path.exists(y):
            os.remove(y)   # no se versiona en demo/: la copia buena queda en manual/yt/
    if rutas:
        push(rutas, 'Corto para YouTube: ' + ', '.join(carpetas))


BICHOS = ('ornitorrinco cucaracha panda calamar pulpo perezoso jirafa ajolote carpincho capibara caracol hipopotamo '
          'mosquito mosca cocodrilo yacare tiburon ballena orca delfin foca pinguino oso koala canguro wombat murcielago '
          'rata raton topo erizo zorrino mapache hiena leon tigre guepardo elefante rinoceronte gorila mono chimpance '
          'loro cotorra buho aguila condor buitre gallina pollo pato ganso flamenco avestruz pavo colibri pajaro '
          'serpiente vibora cobra boa iguana lagarto camaleon gecko tortuga sapo rana salamandra medusa estrella '
          'cangrejo langosta camaron gamba almeja ostra caracol babosa gusano lombriz sanguijuela araña escorpion '
          'alacran hormiga abeja avispa mariposa polilla escarabajo grillo cucaracha pulga piojo garrapata acaro '
          'termita libelula mantis cigarra luciernaga caballo burro vaca toro cerdo chancho oveja cabra perro gato '
          'conejo hamster cuis carpa piraña anguila pez tardigrado nutria castor ardilla tejon armadillo mulita '
          'tatu oso hormiguero llama alpaca guanaco vicuña puma yaguarete jaguar zorro lobo coyote ciervo alce '
          'reno jabali camello dromedario morsa manati narval cachalote kraken axolotl equidna hipocampo caballito').split()


def ranking_pedidos():
    """09/12: cuenta qué bichos se piden más en los comentarios (pedidos.json, los que no están hechos)."""
    cuenta = {}
    for p in leer('pedidos.json', {}).get('pedidos', []):
        if p.get('hecho'):
            continue
        t = norm(p.get('texto', ''))
        for b in set(BICHOS):
            if re.search(r'\b' + b + r'(s|es)?\b', t):
                cuenta[b] = cuenta.get(b, 0) + 1
    return sorted(cuenta.items(), key=lambda x: -x[1])


def miniatura_cmd(args):
    """canal.py miniatura <c> <segundo> "LÍNEA 1" "LÍNEA 2" [zoom] [cx] [cy]: la diseña y la deja en manual/miniaturas/<id>.jpg"""
    import miniatura as M
    sus = '--suscriptor' in args  # marco dorado y cartelito (regla del suscriptor)
    args = [a for a in args if a != '--suscriptor']
    c, t, l1, l2 = args[:4]
    pj = plugin(c) or {}
    iid = str(pj.get('id') or sys.exit(f'{c}: sin id'))
    d = {'t': float(t), 'texto': [l1, l2]}
    d.update({k: float(v) for k, v in zip(('zoom', 'cx', 'cy'), args[4:])})
    if sus:
        d['suscriptor'] = True
    todo = leer('miniaturas.json', {}); todo[iid] = d
    escribir('miniaturas.json', todo)
    print(M.hacer(iid, f'{REPO}/demo/plugin/{c}/video.mp4'), '→ mirarla, y commit + push de miniaturas.json y manual/miniaturas/')


def portada(carpetas, destino=None):
    """Portada para TikTok: un cuadro del gancho (titular con la puteada) y, si es de la serie, un "#N" enorme."""
    from PIL import Image, ImageDraw, ImageFont
    destino = destino or OUT
    os.makedirs(destino, exist_ok=True)
    hechas = []
    for c in carpetas:
        mp4 = f'{REPO}/demo/plugin/{c}/video.mp4'
        if not os.path.exists(mp4):
            print(f'{c}: no está armado'); continue
        sb = storyboard(c) or {}
        png = f'{destino}/portada_{c}.png'
        mini = f'{REPO}/manual/miniaturas/{(plugin(c) or {}).get("id")}.jpg'
        if os.path.exists(mini):  # 25/12: la misma miniatura de YouTube e Instagram
            Image.open(mini).save(png); hechas.append(png); print(f'{c}: portada {png}'); continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2.6', '-i', mp4, '-frames:v', '1', png], check=True)
        if sb.get('serie'):
            im = Image.open(png).convert('RGB'); d = ImageDraw.Draw(im)
            f = ImageFont.truetype(f'{REPO}/demo/plugin/hipopotamo/assets/Montserrat.ttf', 260)
            try:
                f.set_variation_by_axes([900])
            except Exception:
                pass
            d.text((540, 1600), f'#{sb["serie"]}', font=f, fill=(255, 210, 46), anchor='mm', stroke_width=18,
                   stroke_fill=(10, 16, 48))
            im.save(png)
        hechas.append(png)
        print(f'{c}: portada {png}')
    return hechas


def tt_pares(listos):
    """Reparte videos en los huecos de TikTok: los "estrella" primero a TT_FUERTE (como tt plan)."""
    reg = tt_reg()
    ocupados = {p['cuando'] for p in reg['programados']}
    libres = [t for t in tt_slots() if t.strftime('%d/%m %H:%M') not in ocupados]
    estrellas = [c for c in listos if (storyboard(c) or {}).get('estrella')]
    resto = [c for c in listos if c not in estrellas]
    l19 = [t for t in libres if t.strftime('%H:%M') == TT_FUERTE]
    lot = [t for t in libres if t.strftime('%H:%M') != TT_FUERTE]
    pares = list(zip(estrellas, l19)) + list(zip(resto, lot + l19[len(estrellas):]))
    usados = {x[1] for x in pares}
    pares += list(zip(estrellas[len(l19):], [t for t in lot if t not in usados]))
    return sorted(pares, key=lambda x: x[1])


def tt_semana(args):
    """Paquete para que Valentín programe la semana de TikTok de una sentada: video original + portada + texto."""
    pull()
    n = int(args[0]) if args else 8
    reg = tt_reg()
    hechos = {p['carpeta'] for p in reg['programados']}
    tope = max([num((plugin(p['carpeta']) or {}).get('id', -1)) for p in reg['programados']] + [0])
    listos = []
    for c in sorted(carpetas_plugin(), key=lambda c: num((plugin(c) or {}).get('id'))):
        pj = plugin(c) or {}
        qa = f'{REPO}/demo/plugin/{c}/qa.txt'
        if (c in hechos or num(pj.get('id')) <= tope or ((storyboard(c) or {}).get('idea') or {}).get('solo_youtube')
                or str(pj.get('id')) in map(str, reg['no_publicar'])
                or not bajar(f'demo/plugin/{c}/video.mp4') or (os.path.exists(qa) and open(qa).read().strip())):
            continue
        listos.append(c)
    pares = tt_pares(listos[:n])
    dst = '/mnt/user-data/outputs/semana_tiktok'
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    L, marcar = ['SEMANA DE TIKTOK (programar en este orden; cada video con su portada)', ''], []
    for i, (c, t) in enumerate(pares, 1):
        nombre = f'{i:02d}_{t:%d-%m_%H%M}_{c}'
        shutil.copy(f'{REPO}/demo/plugin/{c}/video.mp4', f'{dst}/{nombre}.mp4')
        for png in portada([c], dst):
            os.replace(png, f'{dst}/{nombre}_portada.png')
        L += [f'{i:02d}. {t:%d/%m %H:%M}  →  {nombre}.mp4', f'    {tt_desc(c) or "(sin descripción)"}', '']
        marcar.append(f'{c} {t:%d/%m %H:%M}')
    L += ['Cuando estén programados, decile a Claude: canal.py tt marcar ' + ' '.join(marcar)]
    open(f'{dst}/semana.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L)); print(f'\npaquete: {dst}')


def recopilado(carpetas):
    """Video largo "Los 10 bichos más hijos de puta" a la cola de YouTube, sin #shorts. Pesa ~400 MB (GitHub no deja
    más de 100 MB por archivo): en ideas.json va solo la RECETA ("recopilado": carpetas) y generate.py lo arma con
    recopilado.py en el momento de subirlo. Para verlo antes: python3 recopilado.py /tmp/x.mp4 [carpetas…]"""
    pull()
    import recopilado as R
    carpetas = carpetas or [c for c, _ in R.TOP]
    faltan = [c for c in carpetas if not bajar(f'demo/plugin/{c}/video.mp4')]
    if faltan:
        sys.exit('recopilado: no están armados: ' + ', '.join(faltan))
    cid = str(proximo_id())
    ideas = leer('ideas.json', [])
    ideas.append({'id': cid, 'title': 'Los 10 bichos más hijos de puta del planeta (recopilado)',
                  'yt_title': 'Los 10 bichos más hijos de p*ta del planeta 🤬🪳',
                  'narration': 'Cuenta regresiva de los 10 bichos más hijos de puta de Boludatos: la cucaracha que vive '
                               'sin cabeza, el panda carnívoro que come pasto, el calamar, el perezoso y más.',
                  'scenes': [{'image': 'recopilado'}], 'tags': ['curiosidades', 'animales', 'bichos', 'recopilado'],
                  'playlist': SERIE_PLAYLIST, 'highlight': [], 'question': '¿Qué bicho faltó en el top? Comentalo 👇',
                  'largo': True, 'recopilado': carpetas, 'desde': dia_libre()})
    escribir('ideas.json', ideas)
    push(['ideas.json'], f'Recopilado largo {cid} (receta)')
    print(f'recopilado: {cid} en la cola de YouTube desde {ideas[-1]["desde"]} (se arma al subirlo)')


def gancho(c, texto):
    """Prueba de ganchos: <c>_g con la primera frase cambiada. Al publicarla, su video reemplaza al de YouTube de <c>."""
    pull()
    pj = plugin(c)
    if not pj:
        sys.exit(f'gancho: no existe {c}')
    sb = storyboard(c)
    nc, nb = f'{c}_g', f'{pj["base"]}_g'
    if os.path.exists(f'{REPO}/demo/plugin/{nc}'):
        sys.exit(f'gancho: ya existe {nc}')
    shutil.copytree(f'{REPO}/demo/plugin/{c}', f'{REPO}/demo/plugin/{nc}',
                    ignore=shutil.ignore_patterns('video.mp4', 'video_yt.mp4', 'qa.txt'))
    sb['scenes'][0]['text'] = texto
    sb['gancho_de'] = pj['id']
    sb.pop('idea', None)
    os.makedirs(f'{REPO}/demo/manual/{nb}', exist_ok=True)
    escribir(f'demo/manual/{nb}/storyboard.json', sb)
    escribir(f'demo/plugin/{nc}/plugin.json', {'base': nb, 'id': f'{pj["id"]}g', 'yt_de': pj['id']})
    print(f'gancho: {nc} (arranque: «{texto}»). Ojo: el film.js usa cue(0, …) de la frase vieja: revisar la escena 0.')
    print(f'  después: canal.py todo {nc} y canal.py publicar {nc} (va solo a YouTube, en lugar del {pj["id"]})')


def notas():
    p = f'{REPO}/{NOTAS}'
    if not os.path.exists(p):
        return []
    return [l[2:].strip() for l in open(p, encoding='utf-8') if l.startswith('- ')]


def nota(args):
    pull()
    ns = notas()
    if args[:1] == ['--borrar']:
        i = int(args[1]) - 1
        print('nota borrada:', ns.pop(i))
    else:
        ns.append(f'{ahora():%d/%m} {" ".join(args)}')
    with open(f'{REPO}/{NOTAS}', 'w', encoding='utf-8') as f:
        f.write('# Notas para el próximo chat (canal.py nota "…" / canal.py nota --borrar N)\n\n' +
                ''.join(f'- {n}\n' for n in ns))
    push([NOTAS], 'Notas')
    print(f'notas: {len(ns)}')


def archivar_notas(dias=10):
    """(29/12) Las notas de más de `dias` días pasan solas a notas_archivo.md. Las que empiezan con "FIJA" se quedan."""
    t = ahora(); quedan, viejas = [], []
    for n in notas():
        m = re.match(r'(\d{2})/(\d{2}) ', n)
        if m and not re.match(r'\d{2}/\d{2} FIJA', n):
            d, me = int(m[1]), int(m[2])
            f = dt.datetime(t.year - (me > t.month), me, d, tzinfo=AR)
            if (t - f).days > dias:
                viejas.append(n); continue
        quedan.append(n)
    if viejas:
        with open(f'{REPO}/notas_archivo.md', 'a', encoding='utf-8') as f:
            f.write(''.join(f'- {n}\n' for n in viejas))
        with open(f'{REPO}/{NOTAS}', 'w', encoding='utf-8') as f:
            f.write('# Notas para el próximo chat (canal.py nota "…" / canal.py nota --borrar N)\n\n' + ''.join(f'- {n}\n' for n in quedan))
        print(f'notas: {len(viejas)} viejas pasaron a notas_archivo.md')
    return bool(viejas)


def estado(imprimir=True):
    pull()
    t = ahora()
    hoy = t.strftime('%Y-%m-%d')
    ideas, done = leer('ideas.json', []), leer('done.json', {})
    L = [f'# Estado automático ({t:%d/%m %H:%M})', '']
    L.append(f'**Próximo id libre: {proximo_id()}**  ·  próximo día libre en YouTube: {dia_libre()}')
    prog = {}
    for k, v in done.items():
        pa = v.get('publish_at')
        if pa:
            a = dt.datetime.fromisoformat(pa.replace('Z', '+00:00')).astimezone(AR)
            if a > t:
                prog.setdefault(a.strftime('%d/%m'), []).append(f'{a:%H:%M} {k}')
    pausados = [str(x['id']) for x in ideas if str(x['id']) not in done and x.get('pausa')]
    pend = [x for x in ideas if str(x['id']) not in done and not x.get('pausa')]
    cola = {}
    for x in pend:
        cola.setdefault(x.get('desde') or 'ya', []).append(str(x['id']))
    L += ['', '## YouTube']
    L.append('Programados: ' + ('; '.join(f'{d}: {", ".join(sorted(v))}' for d, v in sorted(
        prog.items(), key=lambda kv: kv[0][3:] + kv[0][:2])) or 'ninguno'))
    con_video = videos_en_cola()
    L.append(f'En cola sin subir: {len(pend)} ' + ('(' + '; '.join(
        f'{"ya" if d == "ya" else d[8:] + "/" + d[5:7]}: {", ".join(v)}' for d, v in sorted(cola.items())) + ')'
        if pend else ''))
    sin_mp4 = [str(x['id']) for x in pend if str(x['id']) not in con_video]
    if sin_mp4:
        L.append(f'En la cola sin manual/<id>.mp4 (los arma el generador automático): {", ".join(sin_mp4[:15])}')
    por_dia = len(leer('config.json', {}).get('publish_slots_ar') or [5])
    futuros = sum(len(v) for v in prog.values())
    dias = -(-(futuros + len(pend)) // por_dia)
    desdes = [dt.date.fromisoformat(d) for d in cola if d != 'ya']
    hasta = max([t.date() + dt.timedelta(days=dias)] + desdes)
    dias = (hasta - t.date()).days
    if pausados:
        L.append(f'En pausa (no salen): {", ".join(pausados)}')
    L.append(f'Hay material hasta el {hasta:%d/%m} ({dias} días)' + ('  ⚠️ se está por vaciar' if dias < 3 else ''))
    arm = []
    for c in carpetas_plugin():
        pj = plugin(c) or {}
        i = str(pj.get('id'))
        if hay(f'demo/plugin/{c}/video.mp4') and i not in con_video and i not in done:
            arm.append(f'{c} ({i})')
    reg = tt_reg()
    if arm:
        L.append('Armados sin publicar: ' + ', '.join(sorted(arm, key=lambda s: num(s.split('(')[-1]))))
    L.append('No publicar nunca: ' + ', '.join(map(str, reg.get('no_publicar', []))))
    L += ['', '## TikTok (programados a mano)']
    ocup = {p['cuando']: p for p in reg['programados']}
    vacios = []
    for d in range(8):
        dia = t + dt.timedelta(days=d)
        fila = []
        for h in TT_HORAS:
            k = f'{dia:%d/%m} {h}'
            if dt.datetime.strptime(f'{dia:%Y-%m-%d} {h}', '%Y-%m-%d %H:%M').replace(tzinfo=AR) < t:
                continue
            if k in ocup:
                fila.append(f'{h} {ocup[k]["carpeta"]}')
            else:
                fila.append(f'{h} **vacío**'); vacios.append(k)
        if fila:
            L.append(f'- {dia:%d/%m}: ' + ' | '.join(fila))
    L.append(f'Huecos en los próximos 8 días: {len(vacios)}')
    publicos = [k for k, v in done.items() if v.get('youtube_id') and
                dt.datetime.fromisoformat((v.get('publish_at') or (v.get('date', hoy) + 'T00:00:00Z'))
                                          .replace('Z', '+00:00')) <= t]
    import cola_ig
    igp, ttd = cola_ig.pendientes(), leer('tt_done.json', {})
    L += ['', '## Otras colas',
          f'Instagram: {len(igp)} en cola ({", ".join(k for k, _ in igp) or "nada"})' +
          (f'  ⚠️ {cola_ig.problema()}' if cola_ig.problema() else ''),
          f'TikTok (borradores del workflow): {len([k for k in publicos if k not in ttd and num(k) >= 4])} sin mandar']
    en_tt = {str(p.get('id')) for p in tt_reg()['programados']}
    ttr = [x for x in leer('tt_resubir.json', []) if str(x['id']) not in en_tt]
    if ttr:  # vuelta mensual de los virales (virales.py): falta programarlos en TikTok; salen solos de la lista con tt marcar
        L.append(f'Resubir en TikTok (vuelta mensual, virales.py): {len(ttr)} → ' +
                 ', '.join(x['carpeta'] for x in ttr) + '  (tt archivo …)')
    el = leer('stats/eleven.json', {})
    if el.get('limite'):
        resto = el['limite'] - el.get('usados', 0)
        L.append(f'ElevenLabs: quedan {resto:,} de {el["limite"]:,} caracteres (~{resto // 650} videos) hasta el '
                 f'{el.get("renueva", "?")}  (leído {el.get("leido", "?")})' + ('  ⚠️ queda poco' if resto < 3000 else ''))
    elif el.get('error'):
        L.append(f'ElevenLabs: no se pudo leer el saldo ({el["error"]})')
    rk = ranking_pedidos()
    if rk:
        L.append('Más pedidos por los seguidores: ' + ', '.join(f'{b} ({n})' for b, n in rk[:5]) + '  (ranking_pedidos)')
    ped = [p for p in leer('pedidos.json', {}).get('pedidos', []) if not p.get('hecho')]
    L.append(f'Pedidos de seguidores sin hacer: {len(ped)}' +
             (' → ' + '; '.join(f'{p["autor"]}: {p["texto"][:50]}' for p in ped[:5]) if ped else ''))
    r = subprocess.run(['gh', 'run', 'list', '-L', '40', '--json', 'name,conclusion,createdAt,status'],
                       cwd=REPO, capture_output=True, text=True)
    if r.returncode == 0:
        lim = (t - dt.timedelta(days=2)).astimezone(dt.timezone.utc).isoformat()
        mal = [x for x in json.loads(r.stdout) if x['conclusion'] == 'failure' and x['createdAt'] >= lim[:19]]
        L += ['', '## Corridas de GitHub (48 h)',
              'Todo OK' if not mal else 'Fallaron: ' + ', '.join(f'{x["name"]} ({x["createdAt"][5:16]})' for x in mal)]
    ns = notas()
    L += ['', '## Notas (canal.py nota)'] + ([f'{i + 1}. {n}' for i, n in enumerate(ns)] or ['ninguna'])
    texto = '\n'.join(L)
    if imprimir:
        print(texto)
    return texto


def cierre():
    pull()
    archivar_notas()
    texto = estado(imprimir=False)
    with open(f'{REPO}/ESTADO.md', 'w', encoding='utf-8') as f:
        f.write(texto + '\n')
    push(['ESTADO.md', NOTAS, 'notas_archivo.md'], 'Estado al cierre del chat')
    print('cierre: ESTADO.md actualizado en el repo')


# ---------------------------------------------------------------- resumen semanal
def resumen():
    pull()
    p = f'{REPO}/stats/resumen.md'
    if not os.path.exists(p) or os.path.getmtime(f'{REPO}/stats/semana.json') > os.path.getmtime(p):
        sh('python3', 'resumen.py')
    print(open(p, encoding='utf-8').read())


# ---------------------------------------------------------------- main
def opcion(args, nombre):
    if nombre in args:
        i = args.index(nombre)
        v = args[i + 1] if i + 1 < len(args) else None
        del args[i:i + 2]
        return v
    return None


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    forzar = '--forzar' in args
    args = [a for a in args if a != '--forzar']
    if cmd == 'validar': sys.exit(0 if validar(args) else 1)
    elif cmd == 'guion':
        ok = validar(args, solo_guion=True)
        subprocess.run([sys.executable, os.path.join(REPO, 'virales.py'), 'guion'] + args, cwd=REPO)  # 29/12: puntaje contra lo que explotó
        subprocess.run([sys.executable, os.path.join(REPO, 'variedad.py')] + args, cwd=REPO)  # 29/12: avisa si se parece a los últimos 10 (reglas/estructuras.md)
        sys.exit(0 if ok else 1)
    elif cmd == 'subir': subir(args, forzar)
    elif cmd in ('armar', 'publicar'): lanzar(args, cmd)
    elif cmd == 'voz' and args: sys.exit(0 if all([voz(c, forzar) for c in args]) else 1)
    elif cmd == 'esperar': sys.exit(0 if esperar(args[0] if args else None) else 1)
    elif cmd == 'revisar': revisar([a for a in args if not a.startswith('--')], '--manual' in args, '--tt' in args)
    elif cmd == 'todo':
        if args and all(es_papel(c) for c in args):
            for c in args:
                voz(c, forzar)
            subir(args, forzar)
            esperar(lanzar(args, 'armar'))
            papel_resultado(args)
        else:
            subir(args, forzar)
            rid = lanzar(args, 'armar')
            if esperar(rid):
                revisar(args)
                escuchar(args)
    elif cmd == 'escuchar' and args: escuchar(args)
    elif cmd == 'nuevo':
        ped, car, cor = opcion(args, '--pedido'), opcion(args, '--carpeta'), opcion(args, '--corto')
        ser, est = '--serie' in args, '--estrella' in args
        args = [a for a in args if a not in ('--serie', '--estrella')]
        nuevo(' '.join(args), ped, car, ser, est, cor)
    elif cmd == 'corto' and args: corto(args)
    elif cmd == 'miniatura' and len(args) >= 4: miniatura_cmd(args)
    elif cmd == 'portada' and args: portada(args, '/mnt/user-data/outputs')
    elif cmd == 'recopilado': recopilado(args)
    elif cmd == 'gancho' and len(args) >= 2: gancho(args[0], ' '.join(args[1:]))
    elif cmd == 'tt' and args[:1] == ['semana']: tt_semana(args[1:])
    elif cmd == 'dibujos': dibujos(args)
    elif cmd == 'repetido': repetido(args)
    elif cmd == 'id': print(proximo_id())
    elif cmd == 'estado': estado()
    elif cmd == 'virales': subprocess.run([sys.executable, os.path.join(REPO, 'virales.py')] + args, cwd=REPO)
    elif cmd == 'nota' and args: nota(args)
    elif cmd == 'cierre': cierre()
    elif cmd == 'resumen': resumen()
    elif cmd == 'pedido' and args[:1] == ['hecho'] and len(args) > 1: pedido_hecho(' '.join(args[1:]))
    elif cmd == 'tt' and args[:1] == ['plan']: tt_plan(args[1:])
    elif cmd == 'tt' and args[:1] == ['textos']: tt_textos(args[1:])
    # (22/12) --forzar se perdía acá arriba y estos dos comandos nunca lo veían: se les vuelve a pasar
    elif cmd == 'tt' and args[:1] == ['marcar']: tt_marcar(args[1:] + ['--forzar'] * forzar)
    elif cmd == 'tt' and args[:1] == ['archivo'] and len(args) > 1: tt_archivo(args[1:] + ['--forzar'] * forzar)
    elif cmd == 'tt' and args[:1] == ['manual'] and len(args) > 1: tt_manual(args[1:])
    elif cmd == 'tt' and args[:1] == ['borrar'] and len(args) == 3: tt_borrar(args[1], args[2])
    else:
        sys.exit(__doc__)
