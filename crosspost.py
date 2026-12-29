"""
Sube el Short del día también a Instagram Reels y a TikTok.
Lee output/meta.json (lo escribe generate.py). Si faltan los datos de una red, la saltea.

Instagram: IG_USER_ID + token (ig_token.enc, renovado cada mes por ig_token.yml; si no está, el secreto IG_TOKEN).
TikTok:    TIKTOK_CLIENT_KEY + TIKTOK_CLIENT_SECRET + tt_token.enc (refresh token cifrado; se crea con
           `python crosspost.py --tiktok-code CODIGO`). Queda en tus borradores de TikTok hasta que la app esté auditada.
"""
import json, os, re, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_M = ROOT / "output" / "meta.json"
META = json.loads(_M.read_text(encoding="utf-8")) if _M.exists() else {}
VIDEO = ROOT / "output" / META.get("file", "")
TT_TOKEN = ROOT / "tt_token.enc"  # refresh token de TikTok, cifrado con TIKTOK_CLIENT_SECRET
IG_API = "https://graph.instagram.com/v23.0"


def log(*a):
    print("[crosspost]", *a, flush=True)


def http(url, data=None, headers=None, method=None):
    if isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(req, timeout=300) as r:
        body = r.read()
    return json.loads(body) if body else {}


def temp_link(path):
    """Sube el video a un alojamiento temporal (se borra solo en pocas horas) y devuelve el link directo."""
    import subprocess
    ua = ["-A", "Mozilla/5.0 (X11; Linux x86_64)"]
    tries = [
        ("uguu", ["-F", f"files[]=@{path}", "https://uguu.se/upload"],
         lambda t: json.loads(t)["files"][0]["url"]),
        ("litterbox", ["-F", "reqtype=fileupload", "-F", "time=1h", "-F", f"fileToUpload=@{path}",
                       "https://litterbox.catbox.moe/resources/internals/api.php"], lambda t: t.strip()),
        ("catbox", ["-F", "reqtype=fileupload", "-F", f"fileToUpload=@{path}", "https://catbox.moe/user/api.php"],
         lambda t: t.strip()),
        ("tmpfiles", ["-F", f"file=@{path}", "https://tmpfiles.org/api/v1/upload"],
         lambda t: json.loads(t)["data"]["url"].replace("tmpfiles.org/", "tmpfiles.org/dl/", 1)),
    ]
    for name, args, parse in tries:
        out = subprocess.run(["curl", "-s", "-m", "240", *ua, *args], capture_output=True, text=True).stdout
        try:
            url = parse(out)
            if url.startswith("https://"):
                return url
        except Exception:
            pass
        log(f"{name} no funcionó: {out[:120]!r}")
    raise RuntimeError("No pude subir el video a ningún alojamiento temporal")


def _gh_link(path):
    """Sube el video como archivo de un release del repo (público) y devuelve el link de descarga."""
    import subprocess
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not (repo and os.environ.get("GH_TOKEN")):
        raise RuntimeError("sin GH_TOKEN/GITHUB_REPOSITORY")
    if subprocess.run(["gh", "release", "view", "ig-temp", "-R", repo], capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", "ig-temp", "-R", repo, "--title", "ig-temp", "--latest=false",
                        "--notes", "Videos temporales para Instagram (se borran solos después de subir)"], check=True)
    subprocess.run(["gh", "release", "upload", "ig-temp", str(path), "-R", repo, "--clobber"], check=True)
    return f"https://github.com/{repo}/releases/download/ig-temp/{Path(path).name}"


def _gh_clean(path):
    import subprocess
    repo = os.environ.get("GITHUB_REPOSITORY")
    if repo:
        subprocess.run(["gh", "release", "delete-asset", "ig-temp", Path(path).name, "-R", repo, "-y"],
                       capture_output=True)


def _portada():
    """25/12: miniatura propia del Reel (manual/miniaturas/<id>.jpg, link público del repo)."""
    return {"cover_url": META["cover"]} if META.get("cover") else {}


def _ig_sin_portada(uid, tok):
    """Último recurso: si Instagram rechaza la miniatura, el video sale igual."""
    if not META.pop("cover", None):
        raise RuntimeError("no había miniatura que sacar")
    log("::warning::Instagram: pruebo sin miniatura")
    return _ig_github(uid, tok)


def _ig_github(uid, tok):
    link = _gh_link(VIDEO)
    log("Link de GitHub listo:", link)
    c = http(f"{IG_API}/{uid}/media", {"media_type": "REELS", "video_url": link,
                                        "caption": META["caption"], "share_to_feed": "true", "access_token": tok, **_portada()})
    return c["id"]


def _ig_link(uid, tok):
    link = temp_link(VIDEO)
    log("Link temporal listo")
    c = http(f"{IG_API}/{uid}/media", {"media_type": "REELS", "video_url": link,
                                        "caption": META["caption"], "share_to_feed": "true", "access_token": tok, **_portada()})
    return c["id"]


def _ig_wait(cid, tok):
    for _ in range(60):  # Instagram procesa el video
        st = http(f"{IG_API}/{cid}?fields=status_code,status&access_token={tok}")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram rechazó el video: {st}")
        time.sleep(10)
    raise RuntimeError("Instagram no terminó de procesar el video en 10 minutos")


def _ig_mark(name, value):
    p = ROOT / name
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    if value is None:
        d.pop(META["id"], None)
    else:
        d[META["id"]] = value(d.get(META["id"]))
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")


def instagram():
    import igtoken  # el token más nuevo (lo renueva ig_token.yml cada mes); si no, el secreto IG_TOKEN
    uid, tok = os.environ.get("IG_USER_ID"), igtoken.load()
    if not (uid and tok):
        log("Instagram: sin datos, lo salteo.")
        return
    cid, errs = None, []
    for name, fn in (("github", _ig_github), ("link", _ig_link), ("sin miniatura", _ig_sin_portada)):
        try:
            c = fn(uid, tok)
            _ig_wait(c, tok)
            cid = c
            break
        except Exception as e:
            msg = e.read().decode()[:300] if hasattr(e, "read") else str(e)
            log(f"Instagram ({name}) falló: {msg}")
            errs.append(f"{name}: {msg}")
    _gh_clean(VIDEO)
    if not cid:  # anoto el fallo: a los 3 fallos la cola lo saltea para no trabar a los demás
        _ig_mark("ig_fail.json", lambda v: {"n": (v or {}).get("n", 0) + 1, "last": time.strftime("%Y-%m-%d"),
                                            "err": errs[-1][:200]})
        raise RuntimeError("Instagram: no se pudo subir por ningún método")
    res = http(f"{IG_API}/{uid}/media_publish", {"creation_id": cid, "access_token": tok})
    log("Instagram: publicado", res.get("id"), "con miniatura" if META.get("cover") else "SIN miniatura")
    _ig_mark("ig_done.json", lambda v: {"ig_id": res.get("id"), "date": time.strftime("%Y-%m-%d"),
                                         "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    _ig_mark("ig_fail.json", None)


def _tt_save(refresh, sec):
    import subprocess
    r = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-a", "-A", "-pass", "env:TTPASS"],
                       input=refresh, capture_output=True, text=True, env={**os.environ, "TTPASS": sec}, check=True)
    TT_TOKEN.write_text(r.stdout.strip() + "\n")


def _tt_load(sec):
    import subprocess
    r = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-a", "-A", "-pass", "env:TTPASS"],
                       input=TT_TOKEN.read_text().strip() + "\n", capture_output=True, text=True,
                       env={**os.environ, "TTPASS": sec}, check=True)
    return r.stdout.strip()


def _tt_token(body):
    return http("https://open.tiktokapis.com/v2/oauth/token/", body,
                headers={"Content-Type": "application/x-www-form-urlencoded"})


def tiktok_status():
    """Muestra qué pasó con cada envío a TikTok (se corre con code = estado)."""
    key, sec = os.environ["TIKTOK_CLIENT_KEY"], os.environ["TIKTOK_CLIENT_SECRET"]
    t = _tt_token({"client_key": key, "client_secret": sec, "grant_type": "refresh_token",
                   "refresh_token": _tt_load(sec)})
    if t.get("refresh_token"):
        _tt_save(t["refresh_token"], sec)
    log("Scopes del token:", t.get("scope"))
    d = json.loads((ROOT / "tt_done.json").read_text(encoding="utf-8")) if (ROOT / "tt_done.json").exists() else {}
    for iid, v in d.items():
        try:
            st = http("https://open.tiktokapis.com/v2/post/publish/status/fetch/",
                      data=json.dumps({"publish_id": v.get("publish_id")}).encode(),
                      headers={"Authorization": f"Bearer {t['access_token']}",
                               "Content-Type": "application/json; charset=UTF-8"})
            log(f"Estado {iid}: {json.dumps(st, ensure_ascii=False)}")
        except Exception as e:
            log(f"Estado {iid}: falló {e.read().decode()[:300] if hasattr(e, 'read') else e}")


def tiktok_connect(code):
    """Cambia el código de autorización por tokens y guarda el refresh token cifrado."""
    if code.strip().lower() == "estado":
        return tiktok_status()
    # 29/12: se puede pegar el link entero de la barra (…/?code=XXX&scopes=…) o solo el código, con o sin %2A
    from urllib.parse import unquote
    m = re.search(r"[?&]code=([^&#]+)", code)
    code = unquote(m.group(1) if m else code.strip())
    key, sec = os.environ["TIKTOK_CLIENT_KEY"], os.environ["TIKTOK_CLIENT_SECRET"]
    t = _tt_token({"client_key": key, "client_secret": sec, "code": code, "grant_type": "authorization_code",
                   "redirect_uri": os.environ.get("TIKTOK_REDIRECT", "https://valenshorts.github.io/")})
    if "refresh_token" not in t:
        raise RuntimeError(f"TikTok no devolvió tokens: {t}")
    _tt_save(t["refresh_token"], sec)
    log("TikTok conectado: token guardado (cifrado).")


def tiktok():
    key, sec = os.environ.get("TIKTOK_CLIENT_KEY"), os.environ.get("TIKTOK_CLIENT_SECRET")
    if not (key and sec and TT_TOKEN.exists() and META):
        log("TikTok: sin datos, lo salteo.")
        return
    t = _tt_token({"client_key": key, "client_secret": sec, "grant_type": "refresh_token",
                   "refresh_token": _tt_load(sec)})
    if "access_token" not in t:
        raise RuntimeError(f"TikTok no renovó el token: {t}")
    if t.get("refresh_token"):
        _tt_save(t["refresh_token"], sec)
    at = t["access_token"]
    size = VIDEO.stat().st_size  # el archivo original, sin recomprimir
    chunk = size if size <= 64 * 1024 * 1024 else 10 * 1024 * 1024
    count = 1 if chunk == size else size // chunk
    init = http("https://open.tiktokapis.com/v2/post/publish/inbox/video/init/",
                data=json.dumps({"source_info": {"source": "FILE_UPLOAD", "video_size": size,
                                                 "chunk_size": chunk, "total_chunk_count": count}}).encode(),
                headers={"Authorization": f"Bearer {at}", "Content-Type": "application/json; charset=UTF-8"})
    url, data = init["data"]["upload_url"], VIDEO.read_bytes()
    for n in range(count):
        a = n * chunk
        b = size if n == count - 1 else a + chunk
        http(url, data=data[a:b], method="PUT",
             headers={"Content-Type": "video/mp4", "Content-Range": f"bytes {a}-{b - 1}/{size}"})
    p = ROOT / "tt_done.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    d[META["id"]] = {"publish_id": init["data"].get("publish_id"), "date": time.strftime("%Y-%m-%d"), "mode": "borrador"}
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    log("TikTok: listo, el video está en tus borradores de TikTok (notificación en la app) para publicarlo.")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--tiktok-code":
        tiktok_connect(sys.argv[2])
        sys.exit(0)
    for fn in (instagram, tiktok):
        try:
            fn()
        except Exception as e:
            msg = e.read().decode()[:400] if hasattr(e, "read") else str(e)
            log(f"{fn.__name__} falló: {msg}")
