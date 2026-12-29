"""Historias de Instagram que salen solas (29/12, pedido de Valentín). Detalle: reglas/historias.md

  python3 historias.py                 la cola: qué sale, cuándo y qué ya salió
  python3 historias.py armar <id> …    dibuja y arma manual/historias/<id>.mp4 (no gasta voz ni créditos)
  python3 historias.py hoja <id> …     tres cuadros por historia en una imagen, para mirarla antes
  python3 historias.py publicar        lo corre historias.yml: publica lo que toca AHORA (nada si está apagado)
  python3 historias.py probar <id> …   ensayo en Instagram: carga el video y NO lo publica

historias.json: "activa" (llave general), "tandas" (cada una con "aprobada") y "historias":
  {"archivos": [uno o más, en orden], "cuando": "AAAA-MM-DD HH:MM" (hora argentina), "tanda": n, "necesita": id de un reel (opcional)}
Sale solo si: activa + tanda aprobada + ya es la hora (y no pasaron más de VENTANA horas) + el reel que nombra ya está en Instagram.
Nunca dos veces: antes de publicar se anota "intentando" en historias_done.json y se sube al repo; si eso falla, no se publica.
La API de Instagram no acepta stickers (encuesta, preguntas, link): por eso se contestan escribiendo."""
import json, os, subprocess as sp, sys, time, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AR = timezone(timedelta(hours=-3))
CUENTA = "boludatos.ok"   # el nombre actual (antes elporquedetodo.ok). Si el token es de otra cuenta, no publica
VENTANA = 3                     # horas: pasado eso la historia se pierde (mejor perderla que saludar el 31 el día 2)
REPO = os.environ.get("GITHUB_REPOSITORY", "valenshorts/shorts-ia")
DONE = ROOT / "historias_done.json"
HIST = ROOT / "demo/papel_nuevo/historias"


def leer(n, defecto):
    p = ROOT / n
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else defecto


def cuando(h):
    return datetime.strptime(h["cuando"], "%Y-%m-%d %H:%M").replace(tzinfo=AR)


def estado(ahora=None):
    """[(historia, archivos que faltan, situación)] en orden de hora."""
    ahora = ahora or datetime.now(timezone.utc)
    cfg, done, ig = leer("historias.json", {}), leer("historias_done.json", {}), leer("ig_done.json", {})
    r = []
    for h in sorted(cfg.get("historias", []), key=cuando):
        faltan = [a for a in h["archivos"] if done.get(a, {}).get("estado") != "publicada"]
        t = cuando(h)
        if not faltan:
            s = "publicada"
        elif ahora > t + timedelta(hours=VENTANA):
            s = "vencida"
        elif not cfg.get("activa"):
            s = "apagada"
        elif not cfg.get("tandas", {}).get(str(h["tanda"]), {}).get("aprobada"):
            s = "sin aprobar"
        elif any(done.get(a, {}).get("n", 0) >= 3 for a in faltan):
            s = "falló 3 veces"
        elif ahora < t:
            s = "programada"
        elif h.get("necesita") and str(h["necesita"]) not in ig:
            s = f"espera el reel {h['necesita']}"
        else:
            s = "toca"
        r.append((h, faltan, s))
    return r


def problema(ahora=None):
    """Para control.py: historias aprobadas que no salieron en las últimas 24 h."""
    ahora = ahora or datetime.now(timezone.utc)
    cfg = leer("historias.json", {})
    if not cfg.get("activa"):
        return None
    mal = [f"{'+'.join(f)} ({h['cuando']})" for h, f, s in estado(ahora)
           if cfg.get("tandas", {}).get(str(h["tanda"]), {}).get("aprobada")
           and (s == "vencida" and ahora - cuando(h) < timedelta(hours=24 + VENTANA) or s.startswith("falló"))]
    return "Historias de Instagram que no salieron: " + ", ".join(mal) if mal else None


# ---------------------------------------------------------------- Instagram
def _err(e):
    return e.read().decode(errors="replace")[:300] if hasattr(e, "read") else str(e)[:300]


def _credenciales():
    import crosspost, igtoken
    uid, tok = os.environ.get("IG_USER_ID"), igtoken.load()
    if not (uid and tok):
        sys.exit("::error::Historias: faltan los datos de Instagram")
    yo = crosspost.http(f"{crosspost.IG_API}/me?fields=user_id,username,account_type&access_token={tok}")
    print(f"[historias] Cuenta: @{yo.get('username')} ({yo.get('account_type')})", flush=True)
    if yo.get("username") != CUENTA:
        sys.exit(f"::error::Historias: el token es de @{yo.get('username')}, no de @{CUENTA}. No publico.")
    return crosspost, uid, tok


def _contenedor(cp, uid, tok, a):
    """Carga el video en Instagram sin publicarlo. Vence solo a las 24 h."""
    if not (ROOT / "manual/historias" / f"{a}.mp4").exists():
        raise RuntimeError(f"no existe manual/historias/{a}.mp4")
    url = f"https://raw.githubusercontent.com/{REPO}/{os.environ.get('GITHUB_SHA_VIDEO', 'main')}/manual/historias/{a}.mp4"
    cid = cp.http(f"{cp.IG_API}/{uid}/media", {"media_type": "STORIES", "video_url": url, "access_token": tok})["id"]
    cp._ig_wait(cid, tok)
    return cid


def _guardar(done, msg):
    """Escribe el registro y lo sube. Devuelve False si no pudo."""
    DONE.write_text(json.dumps(done, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not os.environ.get("GITHUB_ACTIONS"):
        return True
    git = lambda *a: sp.run(["git", *a], cwd=ROOT, capture_output=True, text=True).returncode == 0
    git("add", DONE.name)
    if not git("commit", "-m", f"Historias: {msg} [skip ci]"):
        return False
    for _ in range(5):
        if git("pull", "--rebase", "-q") and git("push", "-q"):
            return True
        git("rebase", "--abort")
        time.sleep(8)
    return False


def _publicar_una(cp, uid, tok, a, done):
    v = done.setdefault(a, {})
    if v.get("estado") == "intentando":   # quedó a medias: el mismo contenedor no se puede publicar dos veces
        try:
            st = cp.http(f"{cp.IG_API}/{v['contenedor']}?fields=status_code&access_token={tok}").get("status_code")
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"no sé si {a} salió, no la repito: {_err(e)}")
        if st == "PUBLISHED":
            v.update(estado="publicada", ts=v["intento"])
            return _guardar(done, f"{a} ya estaba publicada")
        if st != "FINISHED":
            raise RuntimeError(f"{a} quedó en {st}, no la repito")
        cid = v["contenedor"]
    else:
        cid = _contenedor(cp, uid, tok, a)
        v.update(estado="intentando", contenedor=cid, intento=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        if not _guardar(done, f"{a} saliendo"):
            raise RuntimeError(f"no pude guardar el registro: {a} NO se publicó")
    res = cp.http(f"{cp.IG_API}/{uid}/media_publish", {"creation_id": cid, "access_token": tok})
    v.update(estado="publicada", ig_id=res.get("id"), ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    print(f"[historias] PUBLICADA {a}: {res.get('id')}", flush=True)
    if not _guardar(done, f"{a} publicada"):
        print(f"::warning::{a} salió pero el registro quedó en 'intentando' (no se repite)")


def publicar():
    toca = [(h, f) for h, f, s in estado() if s == "toca"]
    if not toca:
        return print("[historias] Nada para publicar ahora")
    cp, uid, tok = _credenciales()
    mal = []
    for h, faltan in toca:
        for a in faltan:           # en orden; si una falla, la que sigue (la respuesta) no sale sola
            done = leer("historias_done.json", {})
            try:
                _publicar_una(cp, uid, tok, a, done)
            except Exception as e:
                msg = _err(e)
                done.setdefault(a, {})
                done[a].update(n=done[a].get("n", 0) + 1, err=msg.replace(tok, "***")[:200])
                _guardar(done, f"{a} falló")
                mal.append(f"{a}: {msg}".replace(tok, "***"))
                break
            time.sleep(5)
    if mal:
        sys.exit("::error::Historias que NO salieron: " + " | ".join(mal))


def probar(ids):
    cp, uid, tok = _credenciales()
    reels = {v.get("ig_id") for v in leer("ig_done.json", {}).values()}
    ult = [m["id"] for m in cp.http(f"{cp.IG_API}/{uid}/media?fields=id&limit=10&access_token={tok}").get("data", [])]
    print(f"[historias] Es la cuenta de los reels: {sum(i in reels for i in ult)} de los últimos {len(ult)} están en ig_done.json", flush=True)
    ids = ids or [a for h in leer("historias.json", {}).get("historias", []) for a in h["archivos"]]
    mal = 0
    for a in ids:
        try:
            _contenedor(cp, uid, tok, a)
            print(f"[historias] ENSAYO {a}: Instagram la aceptó como historia. NO se publicó.", flush=True)
        except Exception as e:
            mal += 1
            print(f"::error::ENSAYO {a}: {_err(e)}".replace(tok, "***"), flush=True)
    sys.exit(1 if mal else 0)


# ---------------------------------------------------------------- dibujar
def _taller(ids):
    import papel
    js = "const e=require('./escenas.js');console.log(JSON.stringify(Object.fromEntries(Object.entries(e).map(([k,v])=>[k,[v.musica,v.d]]))))"
    esc = json.loads(sp.check_output(["node", "-e", js], cwd=HIST))
    for i in ids:
        if i not in esc:
            sys.exit(f"historias: {i} no está en demo/papel_nuevo/historias/escenas.js")
    papel.taller(sorted({esc[i][0] for i in ids}))
    return esc


def armar(ids):
    _taller(ids)
    (ROOT / "manual/historias").mkdir(parents=True, exist_ok=True)
    for i in ids:
        sp.run(["node", "render.js", i, str(ROOT / "manual/historias" / f"{i}.mp4")], cwd=HIST, check=True)


def hoja(ids):
    from PIL import Image
    esc = _taller(ids)
    im = Image.new("RGB", (3 * 360, 640 * len(ids)), "white")
    for n, i in enumerate(ids):
        ts = [1, round(esc[i][1] / 2, 1), round(esc[i][1] - .4, 1)]
        sp.run(["node", "render.js", i, "x", *map(str, ts)], cwd=HIST, check=True)
        for k, t in enumerate(ts):
            im.paste(Image.open(f"/tmp/hist/{i}/{t}.jpg").resize((360, 640)), (k * 360, n * 640))
    im.save("/tmp/hist/hoja.jpg", quality=88)
    print("/tmp/hist/hoja.jpg")


if __name__ == "__main__":
    a = sys.argv[1:] or ["cola"]
    if a[0] == "cola":
        cfg = leer("historias.json", {})
        print("Historias:", "PRENDIDAS" if cfg.get("activa") else "APAGADAS")
        for h, f, s in estado():
            print(f"  {cuando(h):%d/%m %H:%M}  {' + '.join(h['archivos']):36} {s}")
    elif a[0] in ("armar", "hoja") and a[1:]:
        {"armar": armar, "hoja": hoja}[a[0]](a[1:])
    elif a[0] == "publicar":
        publicar()
    elif a[0] == "probar":
        probar([x.strip() for x in ",".join(a[1:]).split(",") if x.strip()])
    else:
        print(__doc__)
