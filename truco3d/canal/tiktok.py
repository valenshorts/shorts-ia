#!/usr/bin/env python3
"""Shorts del canal de truco al TikTok de Proyecto Truco (aparte del de Boludatos). APAGADO hasta que se conecte.

Sube UN Short por corrida (los que ya salieron en YouTube, nunca los "largo") como PRIVADO ("Solo yo"), con la
descripción completa: Valentín lo pasa a público a mano desde la app. Nunca "Publicar ahora".
- Si el token tiene el permiso video.publish: publicación directa en privado, con descripción y hashtags.
- Si solo tiene video.upload: va a los borradores de TikTok (la descripción hay que pegarla en la app; queda en el log).
TikTok no tiene API para comentar: el comentario va a mano.

Usa la misma app de TikTok que Boludatos (secretos TIKTOK_CLIENT_KEY / TIKTOK_CLIENT_SECRET) con OTRA cuenta:
el token de la cuenta de truco se guarda cifrado en tt_token_truco.enc (workflow "Conectar canal de truco", campo tiktok).
Uso: python truco3d/canal/tiktok.py               (subir el próximo)
     python truco3d/canal/tiktok.py --conectar CODE (cambiar el código de autorización por el token)
"""
import datetime as dt, json, os, subprocess, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
C = Path(__file__).resolve().parent
ENC = C / "tt_token_truco.enc"
DONE = C / "tt_subidos.json"
CFG = json.loads((C / "config.json").read_text(encoding="utf-8"))
API = "https://open.tiktokapis.com/v2"
REDIRECT = os.environ.get("TIKTOK_REDIRECT", "https://valenshorts.github.io/")


def http(url, data=None, headers=None, method=None):
    if isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}, method=method),
                                    timeout=300) as r:
            b = r.read()
            return json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read().decode(errors="replace")[:400])


def _ssl(args, inp):
    return subprocess.run(["openssl", "enc", *args, "-aes-256-cbc", "-pbkdf2", "-a", "-A", "-pass", "env:K"],
                          input=inp, capture_output=True, text=True, check=True,
                          env={**os.environ, "K": "tttruco:" + os.environ["TIKTOK_CLIENT_SECRET"]}).stdout.strip()


def _token(body):
    return http(f"{API}/oauth/token/", body, headers={"Content-Type": "application/x-www-form-urlencoded"})


def conectar(code):
    if code == "evento":
        code = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["inputs"]["code"]
    code = urllib.parse.unquote(code.strip())
    print(f"::add-mask::{code}")
    if "code=" in code:   # pegaron el link entero
        code = urllib.parse.parse_qs(urllib.parse.urlparse(code).query).get("code", [""])[0]
    t = _token({"client_key": os.environ["TIKTOK_CLIENT_KEY"], "client_secret": os.environ["TIKTOK_CLIENT_SECRET"],
                "code": code, "grant_type": "authorization_code", "redirect_uri": REDIRECT})
    if "refresh_token" not in t:
        sys.exit(f"::error::TikTok no devolvió tokens: {t}")
    ENC.write_text(_ssl(["-salt"], t["refresh_token"]) + "\n")
    print(f"TikTok de truco conectado. Permisos: {t.get('scope')}")


def caption(x, subidos):
    largo = subidos.get(x.get("partido", ""), {}).get("youtube_id")
    base = x.get("tiktok") or x.get("instagram") or x["titulo"]
    extra = "\nPartido completo en YouTube: Proyecto Truco" + (f" (youtu.be/{largo})" if largo else "")
    tags = CFG.get("hashtags_tiktok", "#truco #trucoargentino #ia #claudevschatgpt #chatgpt #claude")
    return f"{base}{extra}\n\n{tags}\n\n{CFG['credito_cartas']}"[:2200]


def main():
    if not (ENC.exists() and os.environ.get("TIKTOK_CLIENT_KEY") and os.environ.get("TIKTOK_CLIENT_SECRET")):
        print("TikTok de truco: sin conectar, lo salteo"); return
    cola = json.loads((C / "cola.json").read_text(encoding="utf-8"))
    subidos = json.loads((C / "subidos.json").read_text(encoding="utf-8"))
    done = json.loads(DONE.read_text(encoding="utf-8")) if DONE.exists() else {}
    ahora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    pend = [x for x in cola if not x.get("largo") and x["id"] in subidos and x["id"] not in done
            and subidos[x["id"]].get("publish_at", "") <= ahora and (ROOT / x["archivo"]).exists()
            and done.get("_fallas", {}).get(x["id"], 0) < 3]
    if not pend:
        print("TikTok de truco: nada para subir"); return
    t = _token({"client_key": os.environ["TIKTOK_CLIENT_KEY"], "client_secret": os.environ["TIKTOK_CLIENT_SECRET"],
                "grant_type": "refresh_token", "refresh_token": _ssl(["-d"], ENC.read_text().strip() + "\n")})
    if "access_token" not in t:
        sys.exit(f"::error::TikTok de truco no renovó el token: {t}")
    if t.get("refresh_token"):
        ENC.write_text(_ssl(["-salt"], t["refresh_token"]) + "\n")
    at, scopes = t["access_token"], t.get("scope", "")
    H = {"Authorization": f"Bearer {at}", "Content-Type": "application/json; charset=UTF-8"}
    x = pend[0]
    video = ROOT / x["archivo"]
    size = video.stat().st_size                       # el original, sin recomprimir
    chunk = size if size <= 64 * 1024 * 1024 else 10 * 1024 * 1024
    count = 1 if chunk == size else size // chunk
    src = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": count}
    cap = caption(x, subidos)
    modo = "privado"
    try:
        if "video.publish" not in scopes:
            raise RuntimeError("sin permiso video.publish")
        info = http(f"{API}/post/publish/creator_info/query/", b"{}", H)["data"]
        if "SELF_ONLY" not in info.get("privacy_level_options", []):
            raise RuntimeError(f"la cuenta no ofrece 'Solo yo': {info.get('privacy_level_options')}")
        init = http(f"{API}/post/publish/video/init/", json.dumps({
            "post_info": {"title": cap, "privacy_level": "SELF_ONLY", "disable_comment": False,
                          "disable_duet": False, "disable_stitch": False},
            "source_info": src}).encode(), H)
    except Exception as e:
        print(f"[tt] publicación directa no disponible ({e}): va a borradores")
        modo = "borrador"
        init = http(f"{API}/post/publish/inbox/video/init/", json.dumps({"source_info": src}).encode(), H)
    url, data = init["data"]["upload_url"], video.read_bytes()
    try:
        for n in range(count):
            a = n * chunk
            b = size if n == count - 1 else a + chunk
            http(url, data=data[a:b], method="PUT",
                 headers={"Content-Type": "video/mp4", "Content-Range": f"bytes {a}-{b - 1}/{size}"})
        done[x["id"]] = {"publish_id": init["data"].get("publish_id"), "fecha": ahora, "modo": modo}
        print(f"[tt] {x['id']} subido en modo {modo}. Pasalo a público a mano desde la app.")
        if modo == "borrador":
            print(f"[tt] Descripción para pegar:\n{cap}")
    except Exception as e:
        done.setdefault("_fallas", {})[x["id"]] = done.get("_fallas", {}).get(x["id"], 0) + 1
        print(f"::error::TikTok de truco: {x['id']} falló ({e})")
    DONE.write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--conectar":
        conectar(sys.argv[2])
    else:
        main()
