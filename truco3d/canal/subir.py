#!/usr/bin/env python3
"""Subida diaria del canal de truco (aparte de Boludatos: su propia cola, su propio token, sus horarios).

Cola: truco3d/canal/cola.json, una entrada por video:
  {"id": "T001", "archivo": "truco3d/canal/videos/T001.mp4" (los videos del canal van en esa carpeta), "titulo": "...", "descripcion": "...",
   "tags": [...], "largo": true|false, "playlist": "Partidos completos" | "Manos picantes" | "Torneo de IAs",
   "desde": "AAAA-MM-DD" (opcional), "version": 2 (opcional)}
Para cambiar un video ya programado que todavía no salió: reemplazar el mp4 y subirle "version". Se sube el nuevo en el mismo
horario y, cuando YouTube terminó de procesarlo, el anterior queda privado y sin programar (no se borra).
Sube UNO por corrida como programado (privado + publishAt) en el próximo horario libre de config.json, lo agrega a su
lista y anota en subidos.json. Token: truco3d/canal/yt_token_truco.enc (lo crea el workflow "Conectar canal de truco").
Sin token, avisa y no hace nada (el canal de Boludatos no se toca nunca desde acá).
"""
import datetime as dt, json, os, re, subprocess, sys, time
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


def links(txt, subidos, x=None):
    if x and x.get('partido'):
        txt = txt.replace('{link:partido}', '{link:' + x['partido'] + '}')
    return REF.sub(lambda m: f"https://youtu.be/{subidos[m.group(1)]['youtube_id']}", txt)


def comentario(x):
    """El comentario del canal: el propio del video, o el de su formato (largo / short con o sin partido)."""
    if x.get('comentario'):
        return x['comentario']
    if x.get('largo'):
        return CFG.get('comentario_largo')
    return CFG.get('comentario_short') if x.get('partido') else CFG.get('comentario_short_sin_partido')


def lista(yt, vid, nombre):
    if not nombre:
        return True
    try:
        r = yt.playlists().list(part='snippet', mine=True, maxResults=50).execute()
        pid = next((p['id'] for p in r.get('items', []) if p['snippet']['title'] == nombre), None)
        if not pid:
            pid = yt.playlists().insert(part='snippet,status', body={'snippet': {'title': nombre, 'description':
                                        CFG.get('descripcion_listas', {}).get(nombre, '')},
                                        'status': {'privacyStatus': 'public'}}).execute()['id']
            print(f'  lista nueva: {nombre}')
        esta = lambda: yt.playlistItems().list(part='id', playlistId=pid, videoId=vid).execute().get('items')
        for i in range(4):          # recién creada, YouTube puede contestar 409 aunque haya entrado (31/12): se mira y, si no está, se reintenta
            try:
                if not esta():
                    yt.playlistItems().insert(part='snippet', body={'snippet': {'playlistId': pid, 'resourceId': {
                        'kind': 'youtube#video', 'videoId': vid}}}).execute()
                break
            except Exception:
                if i == 3:
                    raise
                time.sleep(10)
        print(f'  {vid} en la lista {nombre}: https://www.youtube.com/playlist?list={pid}')
        return True
    except Exception as e:
        print(f'  sin lista ({str(e)[:160]})')
        return False


def listas_extra(k, x):
    """Además de su `playlist`: las de `listas` en la cola y las que le tocan por el comienzo del id (config.json, listas_por_id).
    31/12 (Valentín): todo lo que empieza con MUNDIAL entra solo en la lista del Mundial, episodios y shorts."""
    L = list(x.get('listas', [])) + [n for pre, n in CFG.get('listas_por_id', {}).items() if k.startswith(pre)]
    return [n for n in dict.fromkeys(L) if n != x.get('playlist')]


def huella(f):
    import hashlib
    return hashlib.sha1(f.read_bytes()).hexdigest()[:12]


def miniatura(yt, vid, k):
    """Miniatura propia: truco3d/canal/miniaturas/<id>.jpg (1280x720). Necesita el canal verificado por teléfono."""
    from googleapiclient.http import MediaFileUpload
    try:
        for _ in range(20):  # 25/12: en los Shorts YouTube solo la guarda cuando terminó de procesar el video
            it = yt.videos().list(part='processingDetails,status', id=vid).execute().get('items', [{}])[0]
            if (it.get('processingDetails', {}).get('processingStatus') == 'succeeded'
                    or it.get('status', {}).get('uploadStatus') == 'processed'):
                break
            time.sleep(15)
        else:
            raise RuntimeError('todavía se está procesando; va en la próxima corrida')
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(C / 'miniaturas' / f'{k}.jpg'),
                                                                   mimetype='image/jpeg')).execute()
        print(f'  miniatura de {k} cargada')
        return huella(C / 'miniaturas' / f'{k}.jpg')
    except Exception as e:
        print(f'  sin miniatura para {k} ({str(e)[:200]})')
        return False


def comentar(yt, vid, texto):
    try:
        yt.commentThreads().insert(part='snippet', body={'snippet': {'videoId': vid, 'topLevelComment': {
            'snippet': {'textOriginal': texto}}}}).execute()
        return True
    except Exception as e:
        print(f'  sin comentario ({str(e)[:160]})')
        return False


def comentar_una_vez(yt, vid, texto):
    """Comentario suelto del canal (campo `comentarios_extra`): solo si no está ya, y después se comprueba que se vea."""
    def esta():
        r = yt.commentThreads().list(part='snippet', videoId=vid, maxResults=100, textFormat='plainText').execute()
        T = [i['snippet']['topLevelComment'] for i in r.get('items', [])]
        return next((t['id'] for t in T if t['snippet']['textDisplay'].strip() == texto.strip()), None)
    try:
        if not esta():
            print('  comentario nuevo mandado:', yt.commentThreads().insert(part='snippet', body={'snippet': {'videoId': vid, 'topLevelComment': {
                'snippet': {'textOriginal': texto}}}}).execute()['id'])
            time.sleep(12)
        print(f"  comentario extra en {vid}, se ve: {esta()}")
        return True          # si ya se mandó no se manda otra vez, aunque YouTube tarde en mostrarlo
    except Exception as e:
        print(f'  sin comentario extra ({str(e)[:200]})')
        return False


def a_reemplazar(x, subidos, ahora_z):
    """¿Hay una versión nueva de un video que está subido pero todavía no salió?"""
    v = subidos.get(x['id'])
    return bool(v) and x.get('version', 1) > v.get('version', 1) and v.get('publish_at', '') > ahora_z


def desprogramar(yt, subidos, k, espera=900):
    """Saca de la programación la versión anterior de k, recién cuando la nueva está procesada. True si ya no queda pendiente."""
    v = subidos[k]
    viejo, fin = v['desprogramar'], time.time() + espera
    try:
        while True:
            it = yt.videos().list(part='status', id=v['youtube_id']).execute().get('items', [])
            st = it[0]['status'] if it else {}
            if st.get('uploadStatus') == 'processed' and (st.get('publishAt') or st.get('privacyStatus') == 'public'):
                break
            if st.get('uploadStatus') in (None, 'failed', 'rejected', 'deleted') or time.time() > fin:
                print(f"::error::{k}: la versión nueva no está lista ({st}); la anterior sigue programada")
                return False
            time.sleep(20)
        def estado(**kw):
            """Aplica el estado a la versión anterior y devuelve el que quedó (YouTube puede tardar unos segundos)."""
            yt.videos().update(part='status', body={'id': viejo, 'status': {'selfDeclaredMadeForKids': False, **kw}}).execute()
            for _ in range(4):
                time.sleep(5)
                st = yt.videos().list(part='status', id=viejo).execute()['items'][0]['status']
                if st['privacyStatus'] == kw['privacyStatus'] and not st.get('publishAt'):
                    break
            return st

        # con solo mandarlo privado, YouTube conserva publishAt (pasó el 22/12): "no listado" lo borra y después va a privado
        st = estado(privacyStatus='unlisted')
        assert not st.get('publishAt'), st
        st = estado(privacyStatus='private')
        assert st['privacyStatus'] == 'private' and not st.get('publishAt'), st
        print(f"  {k}: la versión anterior ({viejo}) quedó privada y sin programar; sale {v['youtube_id']}")
        return True
    except Exception as e:
        print(f"::error::{k}: no pude desprogramar la versión anterior {viejo} ({str(e)[:200]})")
        return False


def main():
    cola = json.loads((C / 'cola.json').read_text(encoding='utf-8'))
    sp = C / 'subidos.json'
    subidos = json.loads(sp.read_text(encoding='utf-8'))
    hoy = dt.datetime.now(AR).date().isoformat()
    ahora_z = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    pend = [x for x in cola if (x['id'] not in subidos or a_reemplazar(x, subidos, ahora_z))
            and x.get('desde', '') <= hoy and archivo(x)]
    if os.environ.get('SOLO_ARREGLOS') or os.environ.get('PUBLICAR_YA'):
        pend = []
    sacar = [k for k, v in subidos.items() if v.get('desprogramar')]
    por_id = {x['id']: x for x in cola}
    # lo que no se pudo con el video privado (comentario) o falló (lista): se reintenta cuando ya es público
    arreglos = [k for k, v in subidos.items() if k in por_id and v.get('publish_at', '') <= ahora_z
                and (v.get('comentado') is False or v.get('en_lista') is False)]
    retit = [k for k, v in subidos.items() if k in por_id and por_id[k]['titulo'] != v.get('titulo')]
    minis = [k for k, v in subidos.items() if (C / 'miniaturas' / f'{k}.jpg').exists()
             and v.get('miniatura') != huella(C / 'miniaturas' / f'{k}.jpg')]   # nueva o cambiada
    faltan = lambda k: [n for n in listas_extra(k, por_id[k]) if n not in subidos[k].get('listas_ok', [])]
    extras = lambda k: [c for c in por_id[k].get('comentarios_extra', []) if c not in subidos[k].get('extras_ok', []) and subidos[k].get('publish_at', '') <= ahora_z]
    if not pend and not arreglos and not any(k in por_id and (faltan(k) or extras(k)) for k in subidos) and not minis and not retit and not sacar and not os.environ.get('ARREGLAR_DESC') \
            and not os.environ.get('PUBLICAR_YA'):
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
    for k in sacar:
        if desprogramar(yt, subidos, k, espera=0):
            subidos[k]['reemplaza_a'] = subidos[k].pop('desprogramar')
            sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for k in retit:  # cambió el título en la cola: se actualiza en YouTube (sin tocar descripción ni etiquetas)
        x = por_id[k]
        try:
            sn = yt.videos().list(part='snippet', id=subidos[k]['youtube_id']).execute()['items'][0]['snippet']
            sn['title'] = (x['titulo'] if x.get('largo') else f"{x['titulo']} #shorts")[:100]
            yt.videos().update(part='snippet', body={'id': subidos[k]['youtube_id'], 'snippet': {
                k2: sn[k2] for k2 in ('title', 'description', 'tags', 'categoryId', 'defaultLanguage') if k2 in sn}}).execute()
            subidos[k]['titulo'] = x['titulo']
            print(f"  título de {k}: {sn['title']}")
        except Exception as e:
            print(f'  no pude cambiar el título de {k} ({str(e)[:200]})')
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for k in os.environ.get('ARREGLAR_DESC', '').split():  # rehace la descripción (por ejemplo, si cambió el link del partido)
        if k not in subidos or k not in por_id:
            continue
        x = por_id[k]
        try:
            sn = yt.videos().list(part='snippet', id=subidos[k]['youtube_id']).execute()['items'][0]['snippet']
            sn['description'] = links(f"{x.get('descripcion', '')}\n\n{CFG['credito_cartas']}", subidos, x)[:4900]
            yt.videos().update(part='snippet', body={'id': subidos[k]['youtube_id'], 'snippet': {
                k2: sn[k2] for k2 in ('title', 'description', 'tags', 'categoryId', 'defaultLanguage') if k2 in sn}}).execute()
            print(f'  descripción de {k} rehecha')
        except Exception as e:
            print(f'  no pude rehacer la descripción de {k} ({str(e)[:200]})')
    for k in os.environ.get('PUBLICAR_YA', '').split():  # programado que él pide que salga ya: pasa a público (25/12)
        if k not in subidos:
            print(f'  {k}: no está subido, no se toca'); continue
        yt.videos().update(part='status', body={'id': subidos[k]['youtube_id'], 'status': {
            'privacyStatus': 'public', 'selfDeclaredMadeForKids': False,
            'embeddable': True, 'publicStatsViewable': True}}).execute()   # sin esto, el cambio apaga insertar y las vistas públicas
        st = yt.videos().list(part='status', id=subidos[k]['youtube_id']).execute()['items'][0]['status']
        print(f"  {k}: {subidos[k]['youtube_id']} quedó {st}")
        assert st['privacyStatus'] == 'public', st
        subidos[k]['publish_at'] = min(ahora_z, subidos[k].get('publish_at') or ahora_z)
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        if k in por_id and subidos[k].get('comentado') is False and k not in arreglos:
            arreglos.append(k)
    for k in minis:
        subidos[k]['miniatura'] = miniatura(yt, subidos[k]['youtube_id'], k)
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for k in arreglos:
        v, x = subidos[k], por_id[k]
        if v.get('en_lista') is False:
            v['en_lista'] = lista(yt, v['youtube_id'], x.get('playlist'))
        if v.get('comentado') is False:
            com = comentario(x)
            v['comentado'] = comentar(yt, v['youtube_id'], links(com, subidos, x)) if com else True
        print(f"Canal de truco: arreglos de {k}: lista {v['en_lista']}, comentario {v['comentado']}")
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for x in pend[:int(os.environ.get('POR_CORRIDA') or CFG.get('por_corrida', 1))]:
        refs = (x.get('descripcion', '') + (comentario(x) or '')).replace('{link:partido}', '{link:' + x.get('partido', '') + '}')
        if not all(r in subidos for r in REF.findall(refs)):
            print(f"Canal de truco: {x['id']} espera a que se suba el video al que enlaza"); continue
        pa = x.get('publish_at') if x.get('publish_at', '') > dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') else None
        pa = pa or proximo_horario(subidos)
        if not pa:
            print('Canal de truco: no hay horario libre en los próximos días'); break
        titulo = x['titulo'] if x.get('largo') else f"{x['titulo']} #shorts"
        desc = links(f"{x.get('descripcion', '')}\n\n{CFG['credito_cartas']}", subidos, x)
        body = {'snippet': {'title': titulo[:100], 'description': desc[:4900], 'categoryId': '20',
                            'tags': (CFG['tags_base'] + x.get('tags', []))[:30], 'defaultLanguage': 'es'},
                'status': {'privacyStatus': 'private', 'publishAt': pa, 'selfDeclaredMadeForKids': False}}
        req = yt.videos().insert(part='snippet,status', body=body,
                                 media_body=MediaFileUpload(str(archivo(x)), chunksize=8 * 1024 * 1024, resumable=True))
        res = None
        try:
            while res is None:
                _, res = req.next_chunk()
        except Exception as e:      # 25/12: sin cupo no se cae la corrida (se perdería lo ya anotado); sigue la próxima
            if 'quota' not in str(e).lower() and 'uploadlimit' not in str(e).lower():
                raise
            print(f"::warning::Canal de truco: sin cupo de YouTube para {x['id']}; va en la próxima corrida"); break
        vid = res['id']
        print(f"Canal de truco: {x['id']} subido ({vid}), sale {pa}")
        en_lista = lista(yt, vid, x.get('playlist'))
        antes = subidos.get(x['id'])
        subidos[x['id']] = {'youtube_id': vid, 'publish_at': pa, 'titulo': x['titulo'],
                            'en_lista': en_lista, 'comentado': False}
        if (C / 'miniaturas' / f"{x['id']}.jpg").exists():
            subidos[x['id']]['miniatura'] = miniatura(yt, vid, x['id'])
        if x.get('version'):
            subidos[x['id']]['version'] = x['version']
        if antes:
            subidos[x['id']]['desprogramar'] = antes['youtube_id']
            sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            if desprogramar(yt, subidos, x['id']):
                subidos[x['id']]['reemplaza_a'] = subidos[x['id']].pop('desprogramar')
        sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for k in [k for k in subidos if k in por_id and faltan(k)]:          # al final, así entra también lo que se subió recién
        for n in faltan(k):
            if lista(yt, subidos[k]['youtube_id'], n):
                subidos[k].setdefault('listas_ok', []).append(n)
                sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for k in [k for k in subidos if k in por_id and extras(k)]:
        for c in extras(k):
            if comentar_una_vez(yt, subidos[k]['youtube_id'], c):
                subidos[k].setdefault('extras_ok', []).append(c)
                sp.write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
