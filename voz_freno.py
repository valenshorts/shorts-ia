"""voz_freno.py: antes de pagar una voz en ElevenLabs, cuenta cuánto gasta y frena si no conviene.

Frena si: 1) no alcanza el saldo dejando la reserva; 2) el guion es demasiado largo para un Short; 3) esa misma voz ya está hecha.
Lo usan canal.py voz (antes de lanzar) y demo/manual/render.py (en GitHub, justo antes de pagar).
Límites en config.json: "voz_reserva" (caracteres que siempre quedan, 3000) y "voz_max_short" (1200). Un largo lleva "largo": true
en el storyboard (el workflow de voz larga ya pone VOZ_LARGA=1). Para pasar igual, con OK de Valentín: VOZ_FORZAR=1 o --forzar.
"""
import glob, json, os, re, unicodedata, urllib.request

RAIZ = os.path.dirname(os.path.abspath(__file__))


class Freno(RuntimeError):
    pass


def _leer(p):
    try:
        return json.load(open(os.path.join(RAIZ, p), encoding='utf-8'))
    except Exception:
        return {}


def costo(texto):
    return len(texto)      # Eleven v4: 1 crédito por caracter


def saldo():
    """(libres, renueva, fuente): en vivo si hay clave; si no, lo último que guardó 'Saldo de ElevenLabs'. None si no se sabe."""
    k = os.environ.get('ELEVEN_API_KEY', '').strip()
    if k:
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://api.elevenlabs.io/v1/user/subscription', headers={'xi-api-key': k}), timeout=30).read())
            return r['character_limit'] - r['character_count'], None, 'en vivo'
        except Exception:
            pass
    e = _leer('stats/eleven.json')
    return (e['limite'] - e['usados'], e.get('renueva'), e.get('leido')) if e.get('limite') else (None, None, None)


def _plano(t):
    t = unicodedata.normalize('NFD', t.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in t if not unicodedata.combining(c)))


def ya_hecha(texto, propia=None):
    """Carpeta de demo/manual que ya tiene pagada esta misma voz (mismo guion)."""
    x = _plano(texto)
    for p in glob.glob(f'{RAIZ}/demo/manual/*/timeline.json'):
        b = os.path.basename(os.path.dirname(p))
        if b == propia:
            continue
        try:
            if _plano(' '.join(w['x'] for w in json.load(open(p, encoding='utf-8'))['words'])) == x:
                return b
        except Exception:
            pass
    return None


def revisar(texto, largo=False, propia=None, forzar=False, log=print):
    """Devuelve el costo o levanta Freno."""
    cfg = _leer('config.json'); g = costo(texto); libres, renueva, fuente = saldo()
    reserva, tope = cfg.get('voz_reserva', 3000), cfg.get('voz_max_short', 1200)
    if libres is None:
        log(f'voz: gasta {g} caracteres (no pude leer el saldo)')
    else:
        log(f'voz: gasta {g} caracteres; quedan {libres} ({fuente}) → {libres - g} después')
    if forzar or os.environ.get('VOZ_FORZAR') == '1':
        return g
    b = ya_hecha(texto, propia)
    if b:
        raise Freno(f'esta voz ya está pagada en demo/manual/{b}: copiar de ahí voz_sola.m4a y timeline.json')
    if not (largo or os.environ.get('VOZ_LARGA') == '1') and g > tope:
        raise Freno(f'{g} caracteres es demasiado para un Short (máximo {tope}): recortar el guion')
    if libres is not None and libres - g < reserva:
        raise Freno(f'no alcanza: quedarían {libres - g} y la reserva es {reserva}' + (f' (se renueva el {renueva})' if renueva else ''))
    return g
