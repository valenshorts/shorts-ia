#!/usr/bin/env python3
"""Subida diaria del canal de truco (aparte de Boludatos: su propia cola, su propio token, sus horarios).

Cola: truco3d/canal/cola.json, una entrada por video:
  {"id": "T001", "archivo": "truco3d/canal/videos/T001.mp4" (los videos del canal van en esa carpeta), "titulo": "...", "descripcion": "...",
   "tags": [...], "largo": true|false, "playlist": "Partidos completos" | "Manos picantes" | "Torneo de IAs",
   "desde": "AAAA-MM-DD" (opcional)}
Sube UNO por corrida como programado (privado + publishAt) en el próximo horario libre de config.json, lo agrega a su
lista y anota en subidos.json. Token: truco3d/canal/yt_token_truco.enc (lo crea el workflow "Conectar canal de truco").
Sin token, avisa y no hace nada (el canal de Boludatos no se toca nunca desde acá).
"""
import datetime as dt, json, os, subprocess, sys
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


def main():
    cola = json.loads((C / 'cola.json').read_text(encoding='utf-8'))
    sp = C / 'subidos.json'
    subidos = json.loads(sp.read_text(encoding='utf-8'))
    hoy = dt.datetime.now(AR).date().isoformat()
    pend = [x for x in cola if x['id'] not in subidos and x.get('desde', '') <= hoy and (ROOT / x['archivo']).exists()]
    if not pend:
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
    for x in pend[:CFG.get('por_corrida', 1)]:
        pa = proximo_horario(subidos)
        if not pa:
            print('Canal de truco: no hay horario libre en los próximos días'); break
        titulo = x['titulo'] if x.get('largo') else f"{x['titulo']} #shorts"
        desc = f"{x.get('descripcion', '')}\n\n{CFG['credito_cartas']}"
        body = {'snippet': {'title': titulo[:100], 'description': desc[:4900], 'categoryId': '20',
                            'tags': (CFG['tags_base'] + x.get('tags', []))[:30], 'defaultLanguage': 'es'},
                'status': {'privacyStatus': 'private', 'publishAt': pa, 'selfDeclaredMadeForKids': False}}
        req = yt.videos().insert(part='snippet,status', body=body,
                                 media_body=MediaFileUpload(str(ROOT / x['archivo']), chunksize=8 * 1024 * 1024, resumable=True))
        res = None
        while res is None:
            _, res = req.next_chunk()
        vid = res['id']
        print(f"Canal de truco: {x['id']} subido ({vid}), sale {pa}")
        if x.get('playlist'):
            try:
                pid = None
                r = yt.playlists().list(part='snippet', mine=True, maxResults=50).execute()
                pid = next((p['id'] for p in r.get('items', []) if p['snippet']['title'] == x['playlist']), None)
                if not pid:
                    pid = yt.playlists().insert(part='snippet,status', body={'snippet': {'title': x['playlist']},
                                                'status': {'privacyStatus': 'public'}}).execute()['id']
                yt.playlistItems().insert(part='snippet', body={'snippet': {'playlistId': pid, 'resourceId': {
                    'kind': 'youtube#video', 'videoId': vid}}}).execute()
            except Exception as e:
                print(f'  sin lista ({str(e)[:120]})')
        subidos[x['id']] = {'youtube_id': vid, 'publish_at': pa, 'titulo': x['titulo']}
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
