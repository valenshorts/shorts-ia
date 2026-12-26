#!/usr/bin/env python3
"""Todo lo mecanico de un video, sin gastar uso de Claude en leer ni en esperar. Solo usa Python, ffmpeg y node.
  arq.py indice                      firmas de la biblioteca (en vez de leer main5.js entero)
  arq.py chequear v5                 errores de indices, palabras, efectos y sintaxis ANTES de renderizar
  arq.py mandar v5                   EN PAUSA (render en GitHub, ver README)
  arq.py mandar v5 --cuadros 300:420 --sobre ID   rehace solo esos cuadros sobre una corrida anterior
  arq.py estado                      una linea: como va la ultima corrida
  arq.py revisar VIDEO [PORTADA [30]] control del archivo final (1080x1920 a 60) + una sola hoja de cuadros
  arq.py partes VIDEO                corta en partes de 3,6 MB y da el codigo listo para subirlo por Chrome"""
import sys, os, re, json, subprocess, tempfile, importlib.util, urllib.request
AQ = os.path.dirname(os.path.abspath(__file__))
REPO = 'valenshorts/shorts-ia'
FALLAS = []

def corre(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)
def falla(x): FALLAS.append(x)
def cerrar(ok):
    print('\n'.join('FALLA ' + x for x in FALLAS) if FALLAS else ok); sys.exit(bool(FALLAS))

def palabras(d):
    s = open(f'{d}/words.js', encoding='utf8').read().rstrip().rstrip(';').split(';window.')
    w, i, sen = (json.loads(x.split('=', 1)[1]) for x in s[:3])
    return w, i + [len(w)], sen

def biblioteca():
    s = open(f'{AQ}/main5.js', encoding='utf8').read()
    return s, s[:s.index('// ===== planos')] + s[s.index('const solids='):s.index('// mudanza de la casa')]

def indice():
    lib = biblioteca()[1]; print('# Biblioteca de main5.js: nombre(parametros)')
    for l in lib.split('\n'):
        if l.startswith('// '): print(l[:110])
        # solo lo declarado en el nivel de arriba del archivo
        prof = 0; ini = 0; trozos = []
        if not re.match(r'(const|let|function) ', l): continue
        for q, c in enumerate(l):
            if c in '([{': prof += 1
            elif c in ')]}': prof -= 1
            elif c in ',;' and prof == 0: trozos.append(l[ini:q]); ini = q + 1
        trozos.append(l[ini:]); f = []
        for t in trozos:
            m = re.match(r'\s*(?:const |let )?([\w$]+)=\s*(?:\(([^()]*(?:\([^)]*\)[^()]*)*)\)|([\w$]+))=>', t)
            if m: f.append(f'{m[1]}({m[2] if m[2] is not None else m[3]})')
        if f: print('  ' + '  '.join(f))

def chequear(v):
    d = f'{AQ}/{v}'; W, I, S = palabras(d); n = len(S)
    limpia = lambda x: x.lower().strip('¿?¡!,.:;')
    sp = importlib.util.spec_from_file_location('conf_v', f'{d}/conf.py'); c = importlib.util.module_from_spec(sp); sp.loader.exec_module(c)
    frase = lambda i: [limpia(w[2]) for w in W[I[i]:I[i + 1]]]
    for i, ks in c.KEY.items():
        if not 0 <= i < n: falla(f'conf KEY: no existe la frase {i}'); continue
        for k in ks:
            if k not in frase(i): falla(f'conf KEY: "{k}" no esta en la frase {i}: {" ".join(frase(i))}')
    for a, _ in c.CH:
        if not 0 <= a < n: falla(f'conf CH: no existe la frase {a}')
    fin = S[-1][1] + 3; usados = set()
    def wk(i, k):
        if not (0 <= i < n and 0 <= k < I[i + 1] - I[i]): falla(f'conf SFX: W({i},{k}) no existe'); return 0
        return W[I[i] + k][0]
    def fr(j):
        def g(i):
            if not 0 <= i < n: falla(f'conf SFX: no existe la frase {i}'); return 0
            return S[i][j]
        return g
    def put(f, t, db, pan=0, d=None, peak=True):
        usados.add(f)
        if not -.5 <= t <= fin: falla(f'conf SFX: {f} cae fuera del video ({t:.2f} s)')
    c.SFX(put, wk, fr(0), fr(1)); usados |= {'key', 'x7'}
    if os.path.isdir(f'{AQ}/a'):
        for f in sorted(usados):
            if not os.path.exists(f'{AQ}/a/{f}.wav'): falla(f'falta el efecto a/{f}.wav')
    for f in sorted(usados & {'can', 'clink', 'ham', 'who'}): print(f'AVISO: a/{f}.wav tiene restos de otros sonidos, mejor elegir otro efecto')
    e = open(f'{d}/escena.js', encoding='utf8').read()
    for a, b in set(re.findall(r'\b(?:w0|Wd)\((\d+),(\d+)\)', e)):
        a, b = int(a), int(b)
        if not (a < n and b < I[a + 1] - I[a]): falla(f'escena.js: w0({a},{b}) no existe')
    for a in set(re.findall(r'\b(?:s0|Sn|En)\((\d+)\)', e)):
        if int(a) >= n: falla(f'escena.js: no existe la frase {a}')
    s = biblioteca()[0]; full = biblioteca()[1] + e + s[s.index('window.EXP='):s.index('window.TT=')]
    with tempfile.TemporaryDirectory() as t:
        open(t + '/m.mjs', 'w', encoding='utf8').write(full); r = corre('node', '--check', t + '/m.mjs')
        if r.returncode: falla('escena.js no compila: ' + ' | '.join(x.strip()[:160] for x in r.stderr.split('\n')[1:5]))
    cerrar(f'OK {v}: {n} frases, {len(W)} palabras, {len(usados)} efectos')

def mandar(v, a):
    sys.exit('EN PAUSA: las reglas del proyecto dicen que el render no va en GitHub. Esperar la decision de Valentin.')
    r = corre(sys.executable, __file__, 'chequear', v); print(r.stdout.strip() or r.stderr[-600:])
    if r.returncode: sys.exit('No se mando: primero corregir lo de arriba')
    op = lambda k, df: a[a.index(k) + 1] if k in a else df
    c, s = op('--cuadros', '-'), op('--sobre', '-')
    if (c == '-') != (s == '-'): sys.exit('--cuadros y --sobre van juntos')
    if c != '-' and not re.fullmatch(r'\d+:\d+', c): sys.exit('--cuadros va como 300:420')
    rama = corre('git', '-C', AQ, 'rev-parse', '--abbrev-ref', 'HEAD').stdout.strip()
    if rama != 'arq-prueba': sys.exit(f'Estas en la rama {rama}: GitHub solo renderiza desde arq-prueba')
    # la ultima palabra cambia siempre, asi un segundo pedido igual tambien arranca
    import time
    open(f'{AQ}/render.txt', 'w').write(f'{v} {op("--muestras", "8")} {c} {s} {int(time.time())}\n')
    for g in (['add', 'render.txt', v], ['commit', '-qm', f'Render de {v}'], ['push', '-q', 'origin', 'arq-prueba']):
        r = corre('git', '-C', AQ, *g)
        if r.returncode: sys.exit('git ' + g[0] + ': ' + r.stderr[-400:])
    print('Mandado. No hace falta esperar ni mirar: `arq.py estado` cuando vuelvas.')

def api(p):
    r = corre('gh', 'api', f'repos/{REPO}/{p}') if corre('which', 'gh').returncode == 0 else None
    if r and r.returncode == 0: return json.loads(r.stdout)
    return json.load(urllib.request.urlopen(f'https://api.github.com/repos/{REPO}/{p}', timeout=30))

def estado():
    w = api('actions/workflows/arq_video.yml/runs?per_page=1')['workflow_runs']
    if not w: return print('Todavia no hay corridas')
    r = w[0]; j = api(f'actions/runs/{r["id"]}/jobs?per_page=100')['jobs']
    ok = sum(x['conclusion'] == 'success' for x in j); mal = [x for x in j if x['conclusion'] in ('failure', 'timed_out')]
    print(f'corrida {r["id"]}: {r["conclusion"] or r["status"]}, {ok}/{len(j)} trabajos listos')
    for x in mal[:3]: print('  fallo', x['name'], '->', next((s['name'] for s in x['steps'] if s['conclusion'] == 'failure'), '?'))

def revisar(vid, port=None, fps='60'):
    p = json.loads(corre('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', vid).stdout or '{}')
    if not p.get('streams'): falla(f'no se puede leer {vid}'); cerrar('')
    v = next((s for s in p['streams'] if s['codec_type'] == 'video'), None); a = [s for s in p['streams'] if s['codec_type'] == 'audio']; D = float(p['format']['duration'])
    if not v: falla('no tiene imagen'); cerrar('')
    if (v['width'], v['height']) != (1080, 1920): falla(f'mide {v["width"]}x{v["height"]}, no 1080x1920')
    if v['r_frame_rate'] != f'{fps}/1': falla(f'no esta a {fps} cuadros por segundo: ' + v['r_frame_rate'])
    faltan = round(D * int(fps)) - int(v.get('nb_frames', 0))
    if faltan > int(fps) // 10: falla(f'faltan {faltan} cuadros')
    if v['pix_fmt'] != 'yuv420p': falla('formato de color ' + v['pix_fmt'])
    if not a: falla('no tiene sonido')
    r = corre('ffmpeg', '-hide_banner', '-nostats', '-i', vid, '-filter_complex',
        '[0:v]scale=270:-2,split[x][y];[x]blackdetect=d=0.1:pix_th=0.06[bk];[y]freezedetect=n=0.0005:d=1.2[fz]', '-map', '[bk]', '-map', '[fz]',
        *(['-map', '0:a', '-af', 'ebur128=peak=true,silencedetect=n=-50dB:d=0.8'] if a else []), '-f', 'null', '-').stderr
    for x in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r): falla(f'pantalla negra de {x[0]} a {x[1]} s')
    for x in re.findall(r'freeze_start: ([\d.]+)', r): falla(f'imagen congelada desde {x} s')
    lu = pk = None
    if a:
        for x in re.findall(r'silence_start: ([\d.]+)', r): falla(f'silencio desde {x} s')
        lu = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
        if not -15.5 <= lu <= -13: falla(f'volumen {lu} LUFS (va cerca de -14)')
        if pk > -1: falla(f'pico {pk} dB (va por debajo de -1)')
    if port:
        q = json.loads(corre('ffprobe', '-v', 'error', '-show_streams', '-of', 'json', port).stdout or '{}').get('streams')
        if not q: falla('no se puede leer la portada')
        elif abs(q[0]['width'] / q[0]['height'] - 9 / 16) > .002 or q[0]['height'] < 1920: falla('la portada no es 9:16 de 1920 de alto o mas')
    hoja = os.path.splitext(vid)[0] + '_hoja.jpg'
    corre('ffmpeg', '-v', 'error', '-y', '-i', vid, '-vf', f'fps=12/{D:.3f},scale=200:-2,tile=6x2', '-frames:v', '1', '-q:v', '4', hoja)
    print(f'{D:.1f} s, {os.path.getsize(vid)/1e6:.1f} MB, {lu} LUFS, pico {pk} dB, hoja: {hoja}')
    cerrar('OK: no hace falta mirar cuadro por cuadro')

def partes(vid):
    d = tempfile.mkdtemp(prefix='partes_'); q = open(vid, 'rb').read(); T = 3600000
    n = [q[i:i + T] for i in range(0, len(q), T)]
    for i, x in enumerate(n): open(f'{d}/{i:02d}', 'wb').write(x)
    print(f'{d}  {len(n)} partes, {len(q)} bytes en total\n\n--- 1) correr en la pagina, despues subir cada parte a "Partes del video"')
    print('''(()=>{const i=document.createElement('input');i.type='file';i.multiple=true;i.setAttribute('aria-label','Partes del video');i.style.cssText='position:fixed;top:0;left:0;z-index:2147483647';window.__p={};i.onchange=()=>{for(const f of i.files)window.__p[f.name]=f};document.body.append(i);return 'listo'})()''')
    print('\n--- 2) con todas las partes subidas y el cuadro de subida de la pagina abierto')
    print('''(()=>{const k=Object.keys(window.__p).sort(),b=new Blob(k.map(x=>window.__p[x]));if(k.length!==%d||b.size!==%d)return 'FALTA: '+k.length+' partes, '+b.size+' bytes';const t=[...document.querySelectorAll('input[type=file]')].filter(e=>e.getAttribute('aria-label')!=='Partes del video'),e=t.find(x=>/video|mp4/.test(x.accept))||t[0];if(!e)return 'no hay donde ponerlo: abrir primero el cuadro de subida';const d=new DataTransfer();d.items.add(new File([b],%s,{type:'video/mp4'}));e.files=d.files;e.dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('[aria-label="Partes del video"]').remove();return 'OK '+b.size})()''' % (len(n), len(q), json.dumps(os.path.basename(vid))))

if __name__ == '__main__':
    A = sys.argv[1:]; f = dict(indice=indice, estado=estado, chequear=chequear, revisar=revisar, partes=partes)
    if not A or A[0] not in {*f, 'mandar'}: sys.exit(__doc__)
    if A[0] == 'mandar': mandar(A[1], A[2:])
    else: f[A[0]](*A[1:])
