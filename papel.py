"""papel.py: arma los videos en PAPEL NUEVO con un comando (acá o en GitHub, workflow papel.yml).

  papel.py taller                     prepara /home/claude/m y /home/claude/mus (motor, letra, efectos, música)
  papel.py nuevo    <c> <corto>       papel.json + dibujo + sonido para completar (lo llama canal.py nuevo)
  papel.py preparar <c>               subtítulos, tiempos y html desde la voz (sin voz: tiempos estimados, no gasta nada)
  papel.py hoja     <c> [seg …]       cuadros de prueba en una imagen (por defecto, 2 por escena)
  papel.py armar    <c>               voz ya hecha → sonido + filmación + mp4 + control → demo/plugin/<c>/video.mp4
  papel.py controlar <c> …            control automático: textos cortados o pisados, imagen quieta, negro, volumen.
                                      Si hay algo, deja UNA imagen solo con esos cuadros marcados en rojo
  papel.py miniatura <id> …           miniatura estilo C (línea en 2d/minic.js) → manual/miniaturas/<id>.jpg
  papel.py piezas   [palabra …]       dibujos ya hechos para reusar: función, archivo (= lib) y un ejemplo de uso
  papel.py efectos  [palabra …]       efectos de sonido que hay en el banco
  papel.py temas                      temas de música y en qué video se usó cada uno

demo/plugin/<c>/papel.json: {"corto","claves":[…],"libs":[…],"tema","frenadas":[[palabra,escena,corr,escena_que_vuelve,corr],…]}
Los hechos antes del 29/12 no tienen papel.json: `armar` los rehace con sus archivos guardados.
"""
import glob, json, os, re, shutil, subprocess as sp, sys, unicodedata

REPO = os.path.dirname(os.path.abspath(__file__))
P = f'{REPO}/demo/papel_nuevo'
M, MUS, NC, AS = '/home/claude/m', '/home/claude/mus', '/home/claude/nc', '/tmp/as'
MOTOR = 'https://github.com/i-afaqrashid/claude-animation-studio.git'
MOTOR_V = '84498ea4a1fd860ac96cf06a0a7b4cb7bde825d8'
LETRA = 'https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf'
FALTA = 'ESCRIBIR'
VIEJOS = {'loris': 'lori', 'camaron_mantis': 'mant', 'avestruz': 'aves', 'pez_globo': 'glob', 'pinguino': 'ping', 'rape': 'rape',
          'aranas': 'aran'}      # los que no dicen su nombre corto en el LEEME


def run(*a, cwd=M, check=True, env=None):
    r = sp.run([str(x) for x in a], cwd=cwd, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    if check and r.returncode:
        sys.exit(f'papel: falló {" ".join(map(str, a))[:160]}\n{(r.stdout + r.stderr)[-2500:]}')
    return r.stdout + r.stderr


def leer(p, defecto=None):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else defecto


def escribir(p, x, **k):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(x, f, ensure_ascii=False, **k)


def base_de(c):
    pj = leer(f'{REPO}/demo/plugin/{c}/plugin.json')
    return pj['base'] if pj else sys.exit(f'papel: no existe demo/plugin/{c}/plugin.json')


def original_de(c):
    """Las variantes mensuales (virales.py) usan los dibujos del original: plugin.json dice "variante_de"."""
    return (leer(f'{REPO}/demo/plugin/{c}/plugin.json') or {}).get('variante_de') or c


def corto_de(c):
    c = original_de(c)
    pj = leer(f'{REPO}/demo/plugin/{c}/papel.json')
    if pj:
        return pj['corto']
    if c in VIEJOS:
        return VIEJOS[c]
    m = re.search(rf'^\| \d+ \| {re.escape(c)} \((\w+)\)', open(f'{P}/LEEME.md', encoding='utf-8').read(), re.M)
    if not m:
        i = (leer(f'{REPO}/demo/plugin/{c}/plugin.json') or {}).get('id')
        m = re.search(rf"^{i}:\{{v:'(\w+)'", open(f'{P}/2d/minic.js', encoding='utf-8').read(), re.M)
    return m.group(1) if m else sys.exit(f'papel: no sé el nombre corto de {c}. Falta demo/plugin/{c}/papel.json')


# ---------------------------------------------------------------- taller
def taller(temas=()):
    for d in (f'{M}/sfx', f'{M}/voz', f'{M}/fr', f'{M}/assets', f'{MUS}/b', f'{MUS}/t', NC):
        os.makedirs(d, exist_ok=True)
    if not os.path.isdir(AS):
        run('git', 'clone', '-q', MOTOR, AS, cwd='/tmp'); run('git', 'checkout', '-q', MOTOR_V, cwd=AS)
    if not os.path.exists(f'{M}/engine'):
        os.symlink(f'{AS}/skills/animation-studio/engine', f'{M}/engine')
    if not os.path.exists(f'{M}/assets/Montserrat.ttf'):
        run('curl', '-fsSL', '--retry', '3', '-o', f'{M}/assets/Montserrat.ttf', LETRA)
    shutil.copy(f'{P}/mini/gabarito.woff2', f'{M}/assets/')
    if not os.path.isdir(f'{NC}/node_modules/@napi-rs/canvas'):
        run('npm', 'i', '--silent', '@napi-rs/canvas', cwd=NC)
    # el repo manda: lo que se edita vive en demo/papel_nuevo y acá se copia
    for s in glob.glob(f'{P}/2d/*') + glob.glob(f'{P}/sonido/*'):
        if os.path.isfile(s):
            shutil.copy(s, M)
    for s in glob.glob(f'{P}/musica/*'):
        shutil.copy(s, f'{MUS}/b')
    for n in ('sel.json', 'oye.json'):
        shutil.copy(f'{P}/musica/{n}', MUS)
    for s in glob.glob(f'{P}/sfx/*.ogg'):
        if not os.path.exists(f'{M}/sfx/{os.path.basename(s)}'):
            shutil.copy(s, f'{M}/sfx')
    sel = leer(f'{MUS}/sel.json')
    from urllib.parse import quote
    for h in temas:
        if h and not os.path.exists(f'{MUS}/t/{h}.mp3'):
            if h not in sel:
                sys.exit(f'papel: el tema {h} no está en musica/sel.json')
            run('curl', '-fsSL', '--retry', '3', '-o', f'{MUS}/t/{h}.mp3',
                'https://raw.githubusercontent.com/SoundSafari/CC0-1.0-Music/main/' + quote(sel[h]))



# ---------------------------------------------------------------- preparar: voz + subtítulos + html + receta de sonido
SIN = {'puta': 'p*ta', 'puto': 'p*to', 'reputa': 'rep*ta', 'boludo': 'b*ludo', 'boluda': 'b*luda', 'forro': 'f*rro',
       'forra': 'f*rra', 'forros': 'f*rros', 'forras': 'f*rras', 'concha': 'c*ncha', 'reconcha': 'rec*ncha',
       'mierda': 'm*erda', 'mierdita': 'm*erdita', 'pelotudo': 'pel*tudo', 'pelotuda': 'pel*tuda', 'pelotas': 'pel*tas',
       'culo': 'c*lo', 'orto': '*rto', 'ano': '*no', 'cagando': 'cag*ndo', 'cagar': 'c*gar', 'cagarse': 'c*garse',
       'cagarte': 'c*garte', 'cagada': 'c*gada', 'caga': 'c*ga', 'cagó': 'c*gó', 'cagaron': 'c*garon', 'cagazo': 'c*gazo',
       'cagones': 'c*gones', 'sorete': 's*rete', 'soretes': 's*retes', 'turra': 't*rra', 'turro': 't*rro',
       'turras': 't*rras', 'carajo': 'car*jo', 'pito': 'p*to', 'pija': 'p*ja', 'coge': 'c*ge', 'cogen': 'c*gen',
       'coger': 'c*ger', 'cogés': 'c*gés', 'cogieron': 'c*gieron', 'testículos': 'test*culos', 'pajeros': 'p*jeros',
       'pajero': 'p*jero', 'guacho': 'g*acho', 'bolas': 'b*las', 'hijo': 'hijo'}
UNE = set('el la los las un una de del en y a que con al por se su para muy más le te lo es como casi dos tres sin no mi '
          'tu cuando porque o cada tiene hay ni si'.split())


def limpio(s):
    s = unicodedata.normalize('NFD', s.lower().replace('ñ', 'n'))
    return re.sub(r'[^a-z0-9]', '', ''.join(x for x in s if not unicodedata.combining(x)))


def estimar(esc):
    """Tiempos sin voz (0,052 s por letra + pausas): sirven para dibujar y mirar antes de pagar ElevenLabs."""
    W, t = [], 0.0
    for i, s in enumerate(esc):
        for x in s['text'].split():
            n = re.sub(r'[^\wáéíóúñü]', '', x.lower())
            d = .052 * len(n) + .06
            W.append(dict(s=i, t=round(t, 3), e=round(t + d, 3), x=x, n=n))
            t += d + (.34 if re.search(r'[.?!:]$', x) else .12 if x.endswith(',') else 0)
    return W


def subtitulos(W, claves, cr):
    def cen(x):
        y = cr.get(x.lower(), x)
        return y[0].upper() + y[1:] if x[:1].isupper() else y
    O, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        n = W[i + 1] if i + 1 < len(W) else None
        fin = re.search(r'[,.:?!;]$', w['x'])
        largo = sum(len(q['x']) + 1 for q in cur)
        if fin and n and any('¿' in q['x'] for q in cur) and '?' not in w['x']:
            fin = None
        if fin or n is None or n['s'] != w['s']:
            O.append(cur); cur = []; continue
        if largo + len(n['x']) <= 27 and re.search(r'[,.:?!;]$', n['x']):
            continue
        if (largo + len(n['x']) > 21 and w['n'] not in UNE and len(cur) > 1) or (largo > 17 and w['n'] not in UNE and len(cur) > 2):
            O.append(cur); cur = []
    S = []
    for ch in O:
        q = []
        for x in ch:
            pre = re.match(r'^[¿¡]*', x['x']).group()
            pos = ''.join(re.findall(r'[?!]', x['x']))
            q.append([pre + cen(re.sub(r'[¿¡,.:;?!]', '', x['x'])) + pos, round(x['t'], 3), round(x['e'], 3),
                      int(limpio(x['x']) in claves)])
        S.append({'a': q[0][1], 'w': q})
    for i, x in enumerate(S):
        e = x['w'][-1][2]; n = S[i + 1]['a'] if i + 1 < len(S) else 99
        x['b'] = round(n if n - e < .6 else e + .4, 3)
    return S


def preparar(c, quiet=False):
    """Deja en el taller tl_, d_, html y v_ de <corto>. Devuelve (corto, hay_voz)."""
    v, b = corto_de(c), base_de(c)
    D = f'{REPO}/demo/manual/{b}'
    var = leer(f'{REPO}/demo/plugin/{c}/plugin.json') or {}
    var = var if var.get('variante_de') else {}
    pj = leer(f'{REPO}/demo/plugin/{original_de(c)}/papel.json')
    if pj and var:
        pj = dict(pj, tema=var['tema'])
    sb, tl = leer(f'{D}/storyboard.json'), leer(f'{D}/timeline.json')
    hay = bool(tl) and os.path.exists(f'{D}/voz_sola.m4a')
    if not pj:                               # hecho antes del 29/12: usa sus archivos guardados tal cual
        if not hay:
            sys.exit(f'papel: {c} no tiene voz_sola.m4a y timeline.json en demo/manual/{b}')
        vj = leer(f'{P}/sonido/v_{v}.json') or sys.exit(f'papel: falta sonido/v_{v}.json')
        if var:
            vj['tema'] = var['tema']
        taller([vj['tema']])
        tl['total'] = vj['END']
        escribir(f'{M}/tl_{v}.json', tl)
    else:
        W = tl['words'] if hay else estimar(sb['scenes'])
        if pj.get('corte'):
            W = [w for w in W if w['t'] < pj['corte']]
        fin = W[-1]['e']; END = round(fin + 1.0, 2); n = max(w['s'] for w in W) + 1
        T = [min(w['t'] for w in W if w['s'] == i) for i in range(n)]; T[0] = 0
        taller([pj['tema']])                 # primero el taller: en GitHub la carpeta todavía no existe
        escribir(f'{M}/tl_{v}.json', dict(words=W, total=END, scenes=[
            dict(key=f'e{i + 1}', a=T[i], b=T[i + 1] if i + 1 < n else END) for i in range(n)]))
        cr = dict(SIN)
        for a, z in sb.get('caption_replace') or []:
            if ' ' not in a:
                cr[a.lower()] = z
        S = subtitulos(W, {limpio(k) for k in pj.get('claves') or sb.get('keywords') or []}, cr)
        TL = dict(T=T, END=END, W=[[w['s'], w['t'], limpio(w['x'])] for w in W])
        with open(f'{M}/d_{v}.js', 'w', encoding='utf-8') as f:
            f.write('const SUB=' + json.dumps(S, ensure_ascii=False) + ';\nconst TL=' + json.dumps(TL) + ';')
        libs = ''.join(f'<script src="{x}.js"></script>' for x in ['comun', 'tanda'] + pj.get('libs', []))
        h = open(f'{P}/2d/mant.html', encoding='utf-8').read().replace('d_mant.js', f'd_{v}.js')
        h = h.replace('<script src="mant.js">', libs + f'<script src="{v}.js">')
        open(f'{M}/{v}.html', 'w', encoding='utf-8').write(h)
        # música: para en cada frenada y vuelve en la escena que se diga
        tr, a = [], 0
        for w, e, d, vu, x in pj.get('frenadas', []):
            hit = [q[1] for q in TL['W'] if q[0] == e and q[2] == limpio(w)]
            if not hit:
                sys.exit(f'papel: la frenada «{w}» no está en la escena {e}')
            if hit[0] + d - a > .9:
                tr.append([round(a, 2), round(hit[0] + d, 2)])
            a = T[vu] + x if vu is not None else None
            if a is None:
                break
        if a is not None:
            tr.append([round(a, 2), round(END - 1.3, 2)])
        vj = dict(END=END, fin=round(fin + .12, 2), tema=pj['tema'], fxg=pj.get('fxg', .68), tramos=tr, rem=round(END - .98, 2))
        vj.update({k: pj[k] for k in ('mus', 'filtro', 'palabra') if k in pj})
        if not quiet:
            print(' | '.join(' '.join(('^' if w[3] else '') + w[0] for w in x['w']) for x in S))
            print('voz REAL' if hay else 'voz ESTIMADA (sin gastar)', 'escenas en', [round(t, 2) for t in T], 'dura', END)
    # acabado de la variante: se agrega al html después de run.js (y se saca si el video es el original)
    h = re.sub(r'<script>VARIANTE=.*', '', open(f'{M}/{v}.html', encoding='utf-8').read(), flags=re.S).rstrip()
    if var:
        pulso = leer(f'{P}/musica/oye.json')[var['tema']]['P']            # para que la versión "baile" vaya al ritmo del tema
        h += f'<script>VARIANTE={{estilo:"{var["estilo"]}",pulso:{pulso:.4f},n:{int(var.get("vuelta", 2))}}}</script><script src="variante.js"></script>'
    open(f'{M}/{v}.html', 'w', encoding='utf-8').write(h + '\n')
    vj.update(voz=f'{M}/voz/{v}.wav', cues=f'{M}/cues_{v}.py', out=f'{M}/{v}.wav', tl=f'{M}/tl_{v}.json', d=f'{M}/d_{v}.js')
    escribir(f'{M}/v_{v}.json', vj)
    for s in glob.glob(f'{D}/sfx/*.wav'):    # los efectos propios del video le ganan al banco
        shutil.copy(s, f'{M}/sfx')
    if hay:
        run('ffmpeg', '-v', 'error', '-y', '-i', f'{D}/voz_sola.m4a', f'{M}/voz/{v}.wav')
    return v, hay


# ---------------------------------------------------------------- mirar y armar
def hoja(c, seg):
    v, _ = preparar(c, quiet=True)
    if not seg:
        for s in leer(f'{M}/tl_{v}.json')['scenes']:
            seg += [round(s['a'] + (s['b'] - s['a']) * k, 2) for k in (.3, .75)]
    for f in glob.glob(f'{M}/fr/{v}/test_*'):
        os.remove(f)
    out = run('node', 'shoot_nc.js', v, *seg)
    if 'ERR' in out:
        print(out[-1500:])
    from PIL import Image, ImageDraw
    fs = [(float(t), f'{M}/fr/{v}/test_{float(t):.2f}.jpg') for t in seg]
    dest = pegar([(f'{t:.1f}s', Image.open(f)) for t, f in fs if os.path.exists(f)], f'{M}/fr/hoja_{v}.jpg')
    print('hoja:', dest)


def pegar(cuadros, dest, ancho=230, cols=8):
    from PIL import Image, ImageDraw
    if not cuadros:
        return None
    al = round(ancho * 16 / 9); filas = -(-len(cuadros) // cols)
    H = Image.new('RGB', (ancho * min(cols, len(cuadros)), al * filas))
    for i, (txt, im) in enumerate(cuadros):
        im = im.convert('RGB').resize((ancho, al)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, ancho, 15], fill=(0, 0, 0)); d.text((3, 2), txt, fill=(255, 255, 255))
        H.paste(im, (i % cols * ancho, i // cols * al))
    H.save(dest, quality=88)
    return dest


def controlar(c, listo=False):
    """Devuelve la lista de problemas. Los textos se miden con el dibujo; lo quieto, lo negro y el volumen, con el mp4."""
    v = corto_de(c)
    if not listo:
        v, _ = preparar(c, quiet=True)
    sal = run('node', 'textos_nc.js', v).strip().splitlines()
    P_ = json.loads(sal[-1])
    for x in sal[:-1]:
        if x.startswith('ritmo:'):       # consejos absurdos (absu.js)
            print(x)
    mp4 = f'{M}/out_{v}.mp4' if os.path.exists(f'{M}/out_{v}.mp4') else f'{REPO}/demo/plugin/{c}/video.mp4'
    extra = []
    if os.path.exists(mp4):
        r = run('ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-af', 'ebur128=peak=true', '-vf',
                'scale=360:-1,freezedetect=n=0.001:d=0.6,blackdetect=d=0.2', '-f', 'null', '-')
        for x in re.findall(r'freeze_start: ([\d.]+)', r):
            P_.append(dict(tipo='quieto', a=float(x), b=float(x) + .6, textos=[], caja=[0, 0, 1080, 1920]))
        for x, y in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r):
            P_.append(dict(tipo='negro', a=float(x), b=float(y), textos=[], caja=[0, 0, 1080, 1920]))
        lu = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', r)[-1])
        if not -16 <= lu <= -12.5 or pk > -1:
            extra.append(f'volumen {lu} LUFS, pico {pk} dB (tiene que dar cerca de -14 y pico de -1 o menos)')
        d = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4))
        END = leer(f'{M}/tl_{v}.json')['total']
        if abs(d - END) > .15:
            extra.append(f'dura {d:.2f} s y tendría que durar {END} (video cortado o viejo)')
    P_.sort(key=lambda q: q['a'])
    L = [f"{q['tipo']} {q['a']:.1f}-{q['b']:.1f} s" + (': ' + ' / '.join(q['textos'])[:80] if q['textos'] else '') for q in P_] + extra
    if P_:
        from PIL import Image, ImageDraw
        ts = [round((q['a'] + q['b']) / 2, 2) for q in P_[:24]]
        run('node', 'shoot_nc.js', v, *ts, check=False)
        cu = []
        for q, t in zip(P_, ts):
            f = f'{M}/fr/{v}/test_{t:.2f}.jpg'
            if os.path.exists(f):
                im = Image.open(f).convert('RGB'); x0, y0, x1, y1 = q['caja']
                x0, y0, x1, y1 = max(6, x0 - 10), max(6, y0 - 10), min(1074, x1 + 10), min(1914, y1 + 10)
                if x1 > x0 and y1 > y0:
                    ImageDraw.Draw(im).rectangle([x0, y0, x1, y1], outline=(255, 0, 0), width=10)
                cu.append((f"{q['tipo']} {t:.1f}s", im))
        dest = pegar(cu, f'{M}/fr/problemas_{v}.jpg')
        if dest:
            L.append(f'MIRAR SOLO ESTO: {dest}')
    print(f'control {c}: ' + ('OK, nada para mirar' if not L else f'{len(P_) + len(extra)} cosas'))
    for x in L:
        print('  ' + x)
    return L


def armar(c):
    v, hay = preparar(c, quiet=True)
    if not hay:
        sys.exit(f'papel: {c} todavía no tiene voz. canal.py voz {c}')
    if os.path.exists(f'{M}/{v}.wav'):
        os.remove(f'{M}/{v}.wav')
    run('python3', 'mezcla2.py', f'v_{v}.json')
    out = run('bash', 'filmar.sh', v)
    if 'ERR' in out:
        sys.exit('papel: el dibujo falla\n' + out[-2000:])
    print(run('bash', 'junta2.sh', v).strip()[-400:])
    L = controlar(c, listo=True)
    d = f'{REPO}/demo/plugin/{c}'
    shutil.copy(f'{M}/out_{v}.mp4', f'{d}/video.mp4')
    shutil.rmtree(f'{M}/fr/f_{v}', ignore_errors=True)
    # qa.txt vacío = se puede publicar; si no, publicar lo frena
    grave = [x for x in L if not x.startswith('MIRAR')]
    open(f'{d}/qa.txt', 'w', encoding='utf-8').write('\n'.join(grave))
    f = f'{M}/fr/problemas_{v}.jpg'
    if grave and os.path.exists(f):
        shutil.copy(f, f'{d}/problemas.jpg')
    elif os.path.exists(f'{d}/problemas.jpg'):
        os.remove(f'{d}/problemas.jpg')
    if not os.path.exists(f'{d}/PAPEL_NUEVO'):
        open(f'{d}/PAPEL_NUEVO', 'w').write('Hecho en papel nuevo con papel.py.\n')
    print(f'armado: demo/plugin/{c}/video.mp4')


def miniatura(ids):
    taller()
    env = {'GA': f'{M}/assets/gabarito.woff2'}
    print(run('node', 'minic_nc.js', *ids, env=env).strip())
    os.makedirs(f'{REPO}/manual/miniaturas', exist_ok=True)
    reg = leer(f'{REPO}/miniaturas.json', {})
    src = open(f'{P}/2d/minic.js', encoding='utf-8').read()
    for i in ids:
        f = f'{M}/fr/minic/{i}.jpg'
        if not os.path.exists(f):
            sys.exit(f'miniatura: no salió la {i}')
        shutil.copy(f, f'{REPO}/manual/miniaturas/{i}.jpg')
        w = re.search(rf"^{i}:\{{v:'\w+',\s*w:'([^']*)'", src, re.M)
        reg[str(i)] = {'estilo': 'C', 'texto': [w.group(1) if w else '']}
        print(f'manual/miniaturas/{i}.jpg  (mirarla antes de publicar)')
    open(f'{REPO}/miniaturas.json', 'w', encoding='utf-8').write(json.dumps(reg, ensure_ascii=False, indent=2) + '\n')


# ---------------------------------------------------------------- qué hay para reusar
def piezas(que):
    hay, ej = {}, {}
    for f in sorted(glob.glob(f'{P}/2d/*.js')):
        n = os.path.basename(f)[:-3]
        if n.startswith(('d_', 'shoot', 'textos', 'minic')) or n in ('run', 'estilos'):
            continue
        s = open(f, encoding='utf-8').read()
        for m in re.finditer(r'(?:^|;|\n)\s*(?:const |function )([a-zA-Z_]\w*)(?:=\(([^)]*)\)=>|\(((?:[^()]|\([^()]*\))*)\)\{)', s):
            if not re.fullmatch(r'[a-z]\d', m.group(1)) and (m.group(2) or m.group(3) or '').count(',') >= 1:
                hay.setdefault((n, m.group(1)), m.group(2) or m.group(3))
        for l in re.findall(r'//\s*(.{4,160})', s):
            ej.setdefault(n, []).append(l.strip())
    K = [limpio(q) for q in que]
    for n in sorted({a for a, _ in hay}):
        fs = [(g, p) for (a, g), p in hay.items() if a == n]
        com = [l for l in ej.get(n, []) if not K or any(k in limpio(l) for k in K)]
        if K:
            en_n = any(k in limpio(n) for k in K)
            fs = [x for x in fs if en_n or com or any(k in limpio(x[0]) for k in K)]
            if not fs:
                continue
        print(f'{n}: ' + ('; '.join(com)[:200] + '\n    ' if com and K else '') +
              ' · '.join((f'{g}({p})' if K else g) for g, p in fs)[:900 if K else 260])


def efectos(que):
    l = sorted(os.path.basename(f)[:-4] for f in glob.glob(f'{P}/sfx/*.ogg'))
    print(' '.join(x for x in l if not que or any(limpio(q) in limpio(x) for q in que)) or 'ninguno')


def temas(imprimir=True):
    """Usos de cada tema, del menos al más usado."""
    sel = leer(f'{P}/musica/sel.json'); oye = leer(f'{P}/musica/oye.json'); uso = {h: [] for h in oye if h in sel}
    for f in glob.glob(f'{P}/sonido/v_*.json'):
        h = leer(f).get('tema'); uso.setdefault(h, []).append(os.path.basename(f)[2:-5])
    for f in glob.glob(f'{REPO}/demo/plugin/*/papel.json'):
        j = leer(f); uso.setdefault(j.get('tema'), []).append(j['corto'])
    o = sorted((h for h in uso if h in sel and h in oye), key=lambda h: len(uso[h]))
    if imprimir:
        for h in o:
            print(f'{h}  {oye[h]["bpm"]:.0f} BPM  {os.path.basename(sel[h])[:-4]}  → {", ".join(uso[h]) or "sin usar"}')
    return o


DIBUJO = """// {titulo}
// q = segundos desde que arranca la escena; K('palabra') = cuándo se dice; t = tiempo para que todo se mueva siempre.
// Buscar piezas hechas: python3 papel.py piezas <palabra> (y sumar el archivo a "libs" de papel.json)
{escenas}
VID=pel([{lista}],{{col:'20,12,10'}});
"""
SONIDO = """exec(open('/home/claude/m/lib_cues.py').read())
# K(escena,'palabra') = cuándo se dice. ad('efecto',segundo,volumen_dB). Efectos: python3 papel.py efectos [palabra]
{cortes}
fin_(END-.7,-8)
"""


def nuevo(c, v):
    d = f'{REPO}/demo/plugin/{c}'
    sb = leer(f'{REPO}/demo/manual/{base_de(c)}/storyboard.json')
    if not re.fullmatch(r'[a-z][a-z0-9]{2,5}', v) or os.path.exists(f'{P}/2d/{v}.js'):
        sys.exit(f'papel: el nombre corto «{v}» tiene que ser de 3 a 6 letras y no estar usado')
    n = len(sb['scenes'])
    escribir(f'{d}/papel.json', dict(corto=v, claves=[], libs=[], tema=temas(False)[0], frenadas=[]), indent=1)
    open(f'{d}/PAPEL_NUEVO', 'w').write('Hecho en papel nuevo con papel.py.\n')
    esc = [f"function c{i + 1}(q){{const t=q+(TL.T[{i}]||0),K=(w,n)=>k({i},w,n);setcam(0,-10,L(1.04,1.12,ss(q/3)));"
           f"sky([[0,'#64d6d8'],[1,'#0a3a62']]);layer(1,()=>{{/* {FALTA}: {s['key']} */}});vig(.3,'0,30,60')}}"
           for i, s in enumerate(sb['scenes'])]
    open(f'{P}/2d/{v}.js', 'w', encoding='utf-8').write(DIBUJO.format(
        titulo=sb['title'], escenas='\n'.join(esc), lista=','.join(f'c{i + 1}' for i in range(n))))
    open(f'{P}/sonido/cues_{v}.py', 'w', encoding='utf-8').write(SONIDO.format(
        cortes='\n'.join(f'corte(T[{i}])  # {FALTA}' for i in range(1, n))))
    print(f'papel: demo/papel_nuevo/2d/{v}.js, sonido/cues_{v}.py y demo/plugin/{c}/papel.json')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd, r = a[0], a[1:]
    if cmd == 'taller': taller(r)
    elif cmd == 'nuevo' and len(r) == 2: nuevo(*r)
    elif cmd == 'preparar' and r: [preparar(c) for c in r]
    elif cmd == 'hoja' and r: hoja(r[0], [float(x) for x in r[1:]])
    elif cmd == 'armar' and r: [armar(c) for c in r]
    elif cmd == 'controlar' and r: sys.exit(1 if any([controlar(c) for c in r]) else 0)
    elif cmd == 'miniatura' and r: miniatura(r)
    elif cmd == 'piezas': piezas(r)
    elif cmd == 'efectos': efectos(r)
    elif cmd == 'temas': temas()
    else: sys.exit(__doc__)
