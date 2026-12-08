"""Resubida mensual de los videos que mejor andan (pedido de Valentín, 08/12).

Uso:
  python mejores.py              ranking (no toca nada)
  python mejores.py --aplicar    los N mejores vuelven a la cola de YouTube (y de ahí a Instagram) y quedan
                                 anotados para TikTok en tt_resubir.json
  opciones: --n 4  --dias 30 (cada cuánto puede volver a salir el mismo video)

Cómo elige:
- Puntaje = vistas de YouTube + vistas de Instagram + 20 por cada compartido de Instagram, de stats/semana.json.
- TikTok: la API todavía no da estadísticas, así que los mejores de TikTok se cargan a mano en config.json
  ("tt_mejores": ids) y van siempre arriba. Cuando tt_stats.py tenga permisos, se suman sus vistas.
- Solo videos hechos a mano con el motor actual (demo/plugin/<carpeta>/video.mp4 con qa.txt vacío): nada del
  formato viejo. Nunca 135, 136, 140 ni 153 (exclusivos / rechazados).
- Un video vuelve a salir recién si pasaron --dias desde su publicación y desde su última resubida.

Reusa el MISMO archivo final (calidad original): no se rehace la voz, no gasta ElevenLabs.
En YouTube sale como un id nuevo (<id>r<AAMM>, ej. 113r2701) en el próximo día libre, uno por día.
"""
import datetime as dt, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NUNCA = {"135", "136", "140", "153"}


def cargar(p, defecto):
    p = ROOT / p
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else defecto


def guardar(p, data):
    (ROOT / p).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def carpetas():
    """id → carpeta de demo/plugin con video final del motor actual."""
    res = {}
    for pj in (ROOT / "demo" / "plugin").glob("*/plugin.json"):
        d = pj.parent
        try:
            i = str(json.loads(pj.read_text())["id"])
        except Exception:
            continue
        qa = d / "qa.txt"
        if (d / "video.mp4").exists() and (not qa.exists() or not qa.read_text().strip()):
            res.setdefault(i, d.name)
    return res


def ranking(dias):
    cfg = cargar("config.json", {})
    tt_top = [str(x) for x in cfg.get("tt_mejores", [])]
    stats = cargar("stats/semana.json", {}).get("videos", [])
    mens = cargar("resubidos_mensual.json", {})
    carp = carpetas()
    hoy = dt.date.today()
    filas = []
    for v in stats:
        i = str(v.get("id"))
        if i in NUNCA or i not in carp:
            continue
        yt = v.get("youtube") or {}
        ig = v.get("instagram") or {}
        pts = (yt.get("vistas") or 0) + (ig.get("vistas") or ig.get("plays") or 0) + 20 * (ig.get("compartidos") or ig.get("shares") or 0)
        if i in tt_top:
            pts += 1_000_000 - 50_000 * tt_top.index(i)  # los que Valentín marcó como mejores de TikTok van primero
        ultima = max([v.get("fecha") or "2000-01-01"] + mens.get(i, []))
        apto = (hoy - dt.date.fromisoformat(ultima[:10])).days >= dias
        filas.append((pts, i, v.get("titulo", ""), carp[i], apto, ultima))
    return sorted(filas, reverse=True)


def proximo_dia(ideas, done):
    """Primer día desde mañana sin ninguna idea pendiente con ese 'desde' (para no amontonar)."""
    ocupados = {x.get("desde") for x in ideas if x["id"] not in done}
    d = dt.date.today() + dt.timedelta(days=1)
    while d.isoformat() in ocupados:
        d += dt.timedelta(days=1)
    return d


def aplicar(filas, n):
    ideas = cargar("ideas.json", [])
    done = cargar("done.json", {})
    mens = cargar("resubidos_mensual.json", {})
    ttq = cargar("tt_resubir.json", [])
    por_id = {x["id"]: x for x in ideas}
    sufijo = "r" + dt.date.today().strftime("%y%m")
    elegidos = [f for f in filas if f[4]][:n]
    (ROOT / "manual").mkdir(exist_ok=True)
    for pts, i, titulo, carpeta, _, _ in elegidos:
        nid = i + sufijo
        if nid in por_id:
            print(f"{nid}: ya estaba en la cola"); continue
        base = dict(por_id.get(i) or {"title": titulo})
        base.update({"id": nid, "desde": proximo_dia(ideas, done).isoformat(), "resubida_de": i})
        shutil.copy(ROOT / "demo" / "plugin" / carpeta / "video.mp4", ROOT / "manual" / f"{nid}.mp4")
        ideas.append(base); por_id[nid] = base
        mens.setdefault(i, []).append(dt.date.today().isoformat())
        ttq.append({"carpeta": carpeta, "id": i, "anotado": dt.date.today().isoformat()})
        print(f"{nid}: {titulo} → YouTube desde {base['desde']} (y TikTok pendiente: canal.py tt archivo {carpeta} DD/MM HH:MM)")
    guardar("ideas.json", ideas); guardar("resubidos_mensual.json", mens); guardar("tt_resubir.json", ttq)
    return elegidos


def main(argv):
    n = int(argv[argv.index("--n") + 1]) if "--n" in argv else 4
    dias = int(argv[argv.index("--dias") + 1]) if "--dias" in argv else 30
    filas = ranking(dias)
    print("Ranking (puntaje · id · título · ¿puede volver a salir?):")
    for pts, i, t, c, apto, ult in filas[:15]:
        print(f"  {pts:>9,} · {i} · {t[:45]} · {'sí' if apto else 'no (salió ' + ult + ')'}")
    if "--aplicar" in argv:
        aplicar(filas, n)


if __name__ == "__main__":
    main(sys.argv[1:])
