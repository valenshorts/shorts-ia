#!/usr/bin/env python3
"""Subida diaria del canal de truco (aparte de Boludatos: su propia cola, su propio token, sus horarios).

Cola: truco3d/canal/cola.json, una entrada por video:
  {"id": "T001", "archivo": "truco3d/canal/videos/T001.mp4" (los videos del canal van en esa carpeta), "titulo": "...", "descripcion": "...",
   "tags": [...], "largo": true|false, "playlist": "Partidos completos" | "Manos picantes" | "Torneo de IAs",
   "desde": "AAAA-MM-DD" (opcional), "miniatura": "truco3d/canal/miniaturas/<id>.jpg" (opcional)}
Miniatura: si existe truco3d/canal/miniaturas/<id>.jpg (o la ruta del campo "miniatura") se carga con thumbnails.set
al subir; si falla (canal sin verificar por teléfono) o se agrega después, se reintenta en las corridas siguientes.
Se arma con truco3d/canal/marca/largo.py (python3 largo.py cola <id> <guion.json> "LÍNEA 1" "LÍNEA 2").
Sube UNO por corrida como programado (privado + publishAt) en el próximo horario libre de config.json, lo agrega a su
lista y anota en subidos.json. Token: truco3d/canal/yt_token_truco.enc (lo crea el workflow "Conectar canal de truco").
Sin token, avisa y no hace nada (el canal de Boludatos no se toca nunca desde acá).
"""
import datetime as dt, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
C = Path(__file__).resolve().parent
AR = dt.timezone(dt.timedelta(hours=-3))
CFG = json.loads((C / 'config.json').read_text(encoding='utf-8'))


def token():
    enc = C / 'yt_token_truco.enc'
    if not enc.exists():
        return None
    r = subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-a', '-A', '-pass', 'env:P'],
                       input=enc.read_text().strip() + '\n', capture_output=True, text=True, check=True,
                       env={**os.environ, 'P': 'truco:' + os.environ['YT_CLIENT_SECRET']})
    return r.stdout.strip() or None


def proximo_horario(subidos):
    usados = {v.get('publish_at') for v in subidos.values()}
    ahora = dt.datetime.now(AR)
    for d in range(CFG.get('dias_adelante', 3) + 1):
        dia = (ahora + dt.timedelta(days=d)).date()
        for h in CFG['horarios_ar']:
            hh, mm = map(int, h.split(':'))
            t = dt.datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=AR)
            pa = t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            if t > ahora + dt.timedelta(minutes=CFG.get('minimo_minutos_antes', 30)) and pa not in usados:
                return pa
    return None


REF = re.compile(r'\{link:([^}]+)\}')


def archivo(x):
    """El mp4 del video; si pesa más de 100 MB va partido en <archivo>.partNN (se pega acá)."""
    f = ROOT / x['archivo']
    if f.exists():
        return f
    partes = sorted(f.parent.glob(f.name + '.part*'))
    if not partes:
        return None
    out = Path('/tmp') / f.name
    if not out.exists():
        with open(out, 'wb') as o:
            for pt in partes:
                o.write(pt.read_bytes())
    return out


def links(txt, subidos):
    return REF.sub(lambda m: f"https://youtu.be/{subidos[m.group(1)]['youtube_id']}", txt)


def lista(yt, vid, nombre):
    if not nombre:
        return True
    try:
        r = yt.playlists().list(part='snippet', mine=True, maxResults=50).execute()
        pid = next((p['id'] for p in r.get('items', []) if p['snippet']['title'] == nombre), None)
        if not pid:
            pid = yt.playlists().insert(part='snippet,status', body={'snippet': {'title': nombre},
                                        'status': {'privacyStatus': 'public'}}).execute()['id']
        yt.playlistItems().insert(part='snippet', body={'snippet': {'playlistId': pid, 'resourceId': {
            'kind': 'youtube#video', 'videoId': vid}}}).execute()
        return True
    except Exception as e:
        print(f'  sin lista ({str(e)[:160]})')
        return False


def miniatura(x):
    f = ROOT / x['miniatura'] if x.get('miniatura') else C / 'miniaturas' / f"{x['id']}.jpg"
    return f if f.exists() else None


def poner_miniatura(yt, vid, f):
    from googleapiclient.http import MediaFileUpload
    try:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(f), mimetype='image/jpeg')).execute()
        print(f'  miniatura cargada ({f.name})')
        return True
    except Exception as e:
        print(f'::warning::Miniatura sin cargar ({str(e)[:200]}). Si dice que no tiene permiso: verificar el canal '
              'por teléfono en youtube.com/verify')
        return False


def comentar(yt, vid, texto):
    try:
        yt.commentThreads().insert(part='snippet', body={'snippet': {'videoId': vid, 'topLevelComment': {
            'snippet': {'textOriginal': texto}}}}).execute()
        return True
    except Exception as e:
        print(f'  sin comentario ({str(e)[:160]})')
        return False


def main():
    cola = json.loads((C / 'cola.json').read_text(encoding='utf-8'))
    sp = C / 'subidos.json'
    subidos = json.loads(sp.read_text(encoding='utf-8'))
    hoy = dt.datetime.now(AR).date().isoformat()
    pend = [x for x in cola if x['id'] not in subidos and x.get('desde', '') <= hoy and archivo(x)]
    if os.environ.get('SOLO_ARREGLOS'):
        pend = []
    ahora_z = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    por_id = {x['id']: x for x in cola}
    # lo que no se pudo con el video privado (comentario) o falló (lista): se reintenta cuando ya es público
    arreglos = [k for k, v in subidos.items() if k in por_id and v.get('publish_at', '') <= ahora_z
                and (v.get('comentado') is False or v.get('en_lista') is False)]
    # miniaturas nuevas o que fallaron: no hace falta esperar a que el video sea público
    arreglos += [k for k, v in subidos.items() if k in por_id and k not in arreglos
                 and miniatura(por_id[k]) and v.get('miniatura') != miniatura(por_id[k]).name]
    if not pend and not arreglos:
        print('Canal de truco: nada para subir'); return
    rt = token()
    if not rt:
        print('::warning::Canal de truco sin conectar: correr el workflow "Conectar canal de truco" (ver truco3d/CANAL.md)')
        return
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=rt, client_id=os.environ['YT_CLIENT_ID'],
               client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))
    for k in arreglos:
        v, x = subidos[k], por_id[k]
        if v.get('en_lista') is False and v.get('publish_at', '') <= ahora_z:
            v['en_lista'] = lista(yt, v['youtube_id'], x.get('playlist'))
        f = miniatura(x)
        if f and v.get('miniatura') != f.name:
            v['miniatura'] = f.name if poner_miniatura(yt, v['youtube_id'], f) else False
        if v.get('comentado') is False and v.get('publish_at', '') <= ahora_z:
            com = x.get('comentario') or CFG.get('comentario')
            v['comentado'] = comentar(yt, v['youtube_id'], links(com, subidos)) if com else True
        print(f"Canal de truco: arreglos de {k}: lista {v.get('en_lista')}, comentario {v.get('comentado')}, miniatura {v.get('miniatura')}")
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for x in pend[:int(os.environ.get('POR_CORRIDA') or CFG.get('por_corrida', 1))]:
        if not all(r in subidos for r in REF.findall(x.get('descripcion', '') + x.get('comentario', ''))):
            print(f"Canal de truco: {x['id']} espera a que se suba el video al que enlaza"); continue
        pa = x.get('publish_at') if x.get('publish_at', '') > dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') else None
        pa = pa or proximo_horario(subidos)
        if not pa:
            print('Canal de truco: no hay horario libre en los próximos días'); break
        titulo = x['titulo'] if x.get('largo') else f"{x['titulo']} #shorts"
        desc = links(f"{x.get('descripcion', '')}\n\n{CFG['credito_cartas']}", subidos)
        body = {'snippet': {'title': titulo[:100], 'description': desc[:4900], 'categoryId': '20',
                            'tags': (CFG['tags_base'] + x.get('tags', []))[:30], 'defaultLanguage': 'es'},
                'status': {'privacyStatus': 'private', 'publishAt': pa, 'selfDeclaredMadeForKids': False}}
        req = yt.videos().insert(part='snippet,status', body=body,
                                 media_body=MediaFileUpload(str(archivo(x)), chunksize=8 * 1024 * 1024, resumable=True))
        res = None
        while res is None:
            _, res = req.next_chunk()
        vid = res['id']
        print(f"Canal de truco: {x['id']} subido ({vid}), sale {pa}")
        en_lista = lista(yt, vid, x.get('playlist'))
        subidos[x['id']] = {'youtube_id': vid, 'publish_at': pa, 'titulo': x['titulo'],
                            'en_lista': en_lista, 'comentado': False}
        f = miniatura(x)
        if f:
            subidos[x['id']]['miniatura'] = f.name if poner_miniatura(yt, vid, f) else False
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
