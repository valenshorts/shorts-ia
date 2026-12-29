"""Control diario: ¿salió todo lo que tenía que salir hoy? Si algo anda mal, abre un issue (llega por mail).
Si todo está bien, cierra los issues de control viejos. Lo corre control.yml a las 23:40 AR.
Uso: python3 control.py   (necesita GH_TOKEN para issues y corridas; YT_* para chequear que los videos estén públicos)"""
import json, os, subprocess, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
AR = timezone(timedelta(hours=-3))
ahora = datetime.now(timezone.utc)
# 25/12: GitHub corre este control con horas de atraso (a veces a las 6 de la mañana) y miraba el día recién empezado,
# así que nunca veía horarios vacíos. Antes del mediodía se controla el día anterior, entero.
hoy = (ahora.astimezone(AR) - timedelta(hours=12)).date()
REPO = os.environ.get('GITHUB_REPOSITORY', 'valenshorts/shorts-ia')
cfg = json.loads((ROOT / 'config.json').read_text(encoding='utf-8'))
done = json.loads((ROOT / 'done.json').read_text(encoding='utf-8'))
ideas = json.loads((ROOT / 'ideas.json').read_text(encoding='utf-8'))
tt_done = json.loads((ROOT / 'tt_done.json').read_text(encoding='utf-8'))
problemas, notas = [], []


def gh(*a):
    r = subprocess.run(['gh', *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


def ar(iso):
    return datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(AR)


# 1) corridas que fallaron en las últimas 24 h
runs = json.loads(gh('run', 'list', '-R', REPO, '-L', '60', '--json', 'name,conclusion,createdAt,updatedAt,event,url') or '[]')
lim = (ahora - timedelta(hours=24)).isoformat()[:19]
for r in runs:
    if r['conclusion'] == 'failure' and r['createdAt'][:19] >= lim and r['name'] != 'Control diario':
        problemas.append(f'Falló «{r["name"]}» ({ar(r["createdAt"]):%d/%m %H:%M}): {r["url"]}')
    # GitHub marca como «cancelled» lo que se corta por tiempo: si era automática y corrió más de 5 min, es una falla
    elif (r['conclusion'] in ('cancelled', 'timed_out') and r.get('event') == 'schedule' and r['createdAt'][:19] >= lim
          and (ar(r['updatedAt']) - ar(r['createdAt'])).total_seconds() > 300):
        problemas.append(f'Se cortó por tiempo «{r["name"]}» ({ar(r["createdAt"]):%d/%m %H:%M}): {r["url"]}')

# 2) YouTube: lo programado para hoy, ¿está público?
hoy_yt = {k: v for k, v in done.items() if v.get('publish_at') and ar(v['publish_at']).date() == hoy
          and ar(v['publish_at']) <= ahora.astimezone(AR)}
ya_pasaron = [h for h in (cfg.get('publish_slots_ar') or [])
              if datetime.combine(hoy, datetime.strptime(h, '%H:%M').time(), AR) <= ahora.astimezone(AR)]
esperados = len(ya_pasaron)            # solo los horarios de hoy que ya pasaron
salieron = len(hoy_yt)
if salieron < esperados:
    problemas.append(f'YouTube: el {hoy:%d/%m} salieron {salieron} de {esperados} horarios '
                     f'({", ".join(sorted(f"{ar(v["publish_at"]):%H:%M} {k}" for k, v in hoy_yt.items())) or "ninguno"})')
if hoy_yt and os.environ.get('YT_CLIENT_ID'):
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from stats import yt_refresh_token
        creds = Credentials(None, refresh_token=yt_refresh_token(), client_id=os.environ['YT_CLIENT_ID'],
                            client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token')
        yt = build('youtube', 'v3', credentials=creds, cache_discovery=False)
        ids = {v['youtube_id']: k for k, v in hoy_yt.items() if v.get('youtube_id')}
        res = yt.videos().list(part='status', id=','.join(ids)).execute()
        vistos = {}
        for it in res.get('items', []):
            vistos[it['id']] = it['status'].get('privacyStatus')
        for vid, k in ids.items():
            st = vistos.get(vid)
            if st != 'public':
                problemas.append(f'YouTube: el {k} (https://youtube.com/shorts/{vid}) está {st or "borrado"}, no público')
    except Exception as e:
        notas.append(f'No pude chequear YouTube: {str(e)[:150]}')

# 3) Instagram: misma cola que usa el que sube (cola_ig.py). Antes contaba 4 videos viejos que no van nunca y avisaba todos los días
import cola_ig
if cola_ig.problema(ahora):
    problemas.append(cola_ig.problema(ahora) + ' @valenshorts')
import historias   # 29/12: historias de Instagram (historias.json)
if historias.problema(ahora):
    problemas.append(historias.problema(ahora) + ' @valenshorts')

#    TikTok (borradores): ¿subió algo hoy si había cola?
publicos = [k for k, v in done.items() if v.get('youtube_id') and ar(v.get('publish_at') or (v['date'] + 'T12:00:00Z')) <= ahora.astimezone(AR)]
for nombre, reg in (('TikTok (borradores)', tt_done),):
    cola = [k for k in publicos if k not in reg]
    hechos_hoy = [k for k, v in reg.items() if v.get('date') == hoy.isoformat()]
    if cola and not hechos_hoy:
        problemas.append(f'{nombre}: hoy no subió nada y hay {len(cola)} en cola')

# 4) ¿queda material?
pend = [x for x in ideas if str(x['id']) not in done and not x.get('pausa')]   # en pausa (desde 2099) no es material
por_dia = max(len(cfg.get('publish_slots_ar') or []), 1)
if len(pend) < 2 * por_dia:  # 25/12: se cuentan videos, no la última fecha (con uno por día parecía que sobraba)
    problemas.append(f'Quedan {len(pend)} videos para YouTube (salen {por_dia} por día): hace falta una tanda')

# 5) 29/12: ¿hay videos que salieron en TikTok hace más de una semana y en YouTube no? (11 bichos quedaron así sin que nadie avisara)
salio_tt = cola_ig._tiktok(ahora)
nunca = {str(x) for x in cola_ig.leer('tiktok_programados.json', {}).get('no_publicar', [])}
tarde = [str(x['id']) for x in pend if str(x['id']) in salio_tt and str(x['id']) not in nunca
         and salio_tt[str(x['id'])] < ahora - timedelta(days=7)]
if tarde:
    problemas.append(f'YouTube: {len(tarde)} videos salieron en TikTok hace más de 7 días y en YouTube todavía no ({", ".join(tarde[:15])})')

# ---------------------------------------------------------------- aviso
titulo = f'Control diario {hoy:%d/%m}'
abiertos = json.loads(gh('issue', 'list', '-R', REPO, '--state', 'open', '--search', 'Control diario in:title',
                         '--json', 'number,title') or '[]')
print('\n'.join(problemas + notas) or 'Todo OK')
if problemas:
    cuerpo = '\n'.join(f'- {p}' for p in problemas + notas) + '\n\n_Lo abrió control.py. Se cierra solo cuando un control sale bien._'
    if any(i['title'].startswith(titulo) for i in abiertos):
        n = next(i['number'] for i in abiertos if i['title'].startswith(titulo))
        gh('issue', 'comment', str(n), '-R', REPO, '-b', cuerpo)
    else:
        gh('issue', 'create', '-R', REPO, '-t', f'{titulo}: {len(problemas)} problema(s)', '-b', cuerpo)
else:
    for i in abiertos:
        gh('issue', 'close', str(i['number']), '-R', REPO, '-c', f'Control del {hoy:%d/%m}: todo OK.')
