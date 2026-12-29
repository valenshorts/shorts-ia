"""Cola de Instagram: UNA sola definición de qué falta subir. La usan instagram.yml, control.py y canal.py.

24/12: Instagram copiaba a YouTube. Cuando YouTube bajó a 1 Short por día, Instagram bajó con él aunque TikTok
siguiera con 3. Ahora un video entra a la cola apenas salió en YouTube O en TikTok, lo que pase primero.
29/12 (Valentín): los consejos absurdos ("solo_youtube") ya NO van a Instagram: 1,7 y 2,2 mil vistas contra ~16 mil del resto.
Uso: python3 cola_ig.py            (muestra la cola)
     python3 cola_ig.py --decidir  (lo usa instagram.yml: escribe id=… en GITHUB_OUTPUT)"""
import json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AR = timezone(timedelta(hours=-3))
MIN_ENTRE = 150      # minutos entre dos subidas
MAX_DIA = 5          # subidas por día (hora AR): solo bichos, los consejos no van desde el 29/12
DESDE, HASTA = 10, 25  # solo se publica de 10:00 a 01:00 AR (25 = 1 de la madrugada)


def leer(n, defecto):
    p = ROOT / n
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else defecto


def _iso(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _tiktok(ahora):
    """id → primera vez que salió en TikTok. El registro no guarda el año: se toma el más cercano a hoy."""
    r = {}
    for p in leer("tiktok_programados.json", {}).get("programados", []):
        try:
            base = datetime.strptime(f"2000/{p['cuando']}", "%Y/%d/%m %H:%M")
            opc = []
            for a in (ahora.year - 1, ahora.year, ahora.year + 1):
                try:
                    opc.append(base.replace(year=a, tzinfo=AR))
                except ValueError:  # 29/02
                    pass
            t = min(opc, key=lambda x: abs(x - ahora))
        except (KeyError, ValueError):
            continue
        k = str(p.get("id"))
        r[k] = min(t, r.get(k, t))
    return r


def pendientes(ahora=None):
    """[(id, cuándo salió)] de lo que ya es público en YouTube o TikTok y falta en Instagram, el más viejo primero."""
    ahora = ahora or datetime.now(timezone.utc)
    done, ig, fail = leer("done.json", {}), leer("ig_done.json", {}), leer("ig_fail.json", {})
    _reg = leer("tiktok_programados.json", {})
    nunca = {str(x) for x in _reg.get("no_publicar", []) + _reg.get("no_ig", [])}  # no_ig: solo TikTok
    ideas = {str(i["id"]): i for i in leer("ideas.json", [])}
    salio = {k: _iso(v["publish_at"]) for k, v in done.items()
             if v.get("youtube_id") and v.get("style") == "manual" and v.get("publish_at")}
    for k, t in _tiktok(ahora).items():
        salio[k] = min(t, salio.get(k, t))
    r = []
    for k, t in salio.items():
        i = ideas.get(k)
        if (t > ahora or k in ig or k in nunca or not i or i.get("largo") or i.get("pausa") or i.get("solo_youtube")
                or fail.get(k, {}).get("n", 0) >= 3):
            continue
        r.append((k, t))
    return sorted(r, key=lambda x: (x[1], x[0]))


def subidas():
    return sorted(_iso(v["ts"]) for v in leer("ig_done.json", {}).values() if v.get("ts"))


def trabados():
    return sorted(k for k, v in leer("ig_fail.json", {}).items() if v.get("n", 0) >= 3)


def exactos(ahora):
    """[(id, hora)] con hora exacta ("publicar_ar" en ideas.json) que falta subir a Instagram, de las últimas 24 h en adelante."""
    ig, fail = leer("ig_done.json", {}), leer("ig_fail.json", {})
    r = [(str(i["id"]), datetime.strptime(i["publicar_ar"], "%Y-%m-%d %H:%M").replace(tzinfo=AR))
         for i in leer("ideas.json", []) if i.get("publicar_ar") and not i.get("solo_youtube")]
    return sorted([(k, t) for k, t in r if k not in ig and fail.get(k, {}).get("n", 0) < 3
                   and t > ahora - timedelta(hours=24)], key=lambda x: x[1])


def decidir(ahora=None):
    """(id o None, motivo)"""
    ahora = ahora or datetime.now(timezone.utc)
    ar = ahora.astimezone(AR)
    pend, ts = pendientes(ahora), subidas()
    h = ar.hour + (24 if ar.hour < DESDE else 0)
    for k, t in exactos(ahora):  # 25/12: los de hora exacta pasan primero, y no sale otro pegado antes
        if t <= ahora:
            return k, "hora exacta"
        if t - ahora < timedelta(minutes=MIN_ENTRE):
            return None, f"a las {t:%H:%M} sale {k}, los demás esperan"
    if not pend:
        return None, "la cola está vacía"
    if h >= HASTA:
        return None, f"son las {ar:%H:%M} AR, fuera de horario"
    if ts and ahora - ts[-1] < timedelta(minutes=MIN_ENTRE):
        return None, "todavía está fresca la última subida"
    dia = (ar - timedelta(hours=DESDE)).date()  # la 00:30 cuenta para el día anterior
    if sum((t.astimezone(AR) - timedelta(hours=DESDE)).date() == dia for t in ts) >= MAX_DIA:
        return None, f"ya salieron {MAX_DIA} hoy"
    return pend[0][0], "toca subir"


def problema(ahora=None):
    """Texto si Instagram está frenado de verdad; None si está todo bien. No depende de a qué hora corra el control."""
    ahora = ahora or datetime.now(timezone.utc)
    pend, ts = pendientes(ahora), subidas()
    viejos = [k for k, t in pend if ahora - t > timedelta(hours=20)]
    if viejos and (not ts or ahora - ts[-1] > timedelta(hours=20)):
        return f"Instagram FRENADO: última subida {ts[-1].astimezone(AR):%d/%m %H:%M} AR y esperan {', '.join(viejos)}" if ts else \
               f"Instagram FRENADO: nunca subió y esperan {', '.join(viejos)}"
    if len(pend) > 8:
        return f"Instagram atrasado: {len(pend)} videos en cola"
    if trabados():
        return f"Instagram: fallaron 3 veces y quedaron afuera: {', '.join(trabados())}"
    return None


if __name__ == "__main__":
    pend = pendientes()
    print(f"[ig] Cola ({len(pend)}): " + (", ".join(f"{k} (salió {t.astimezone(AR):%d/%m %H:%M})" for k, t in pend) or "vacía"))
    k, motivo = decidir()
    print(f"[ig] Decisión: {k or 'nada'} ({motivo})")
    if "--proximo-exacto" in sys.argv:  # lo usa instagram_hora.yml: "id segundos" del próximo de hora exacta
        ya = datetime.now(timezone.utc)
        fut = [(i, int((t - ya).total_seconds())) for i, t in exactos(ya) if t > ya]
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"id={fut[0][0] if fut else ''}\nfaltan={fut[0][1] if fut else 0}\n")
        print("Próximo de hora exacta:", fut[0] if fut else "ninguno")
        sys.exit()
    if "--decidir" in sys.argv:
        pedidos = [v.strip().zfill(3) for v in os.environ.get("VIDEOS", "").split(",") if v.strip()]
        manual = [v for v in pedidos if v not in leer("ig_done.json", {})]  # nunca dos veces el mismo video
        if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
            k = ",".join(manual) if pedidos else (pend[0][0] if pend else "")  # a mano: sin esperar horario
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"ids={k or ''}\n")
            f.write(f"exacto={int(motivo == 'hora exacta')}\n")  # sin espera al azar
