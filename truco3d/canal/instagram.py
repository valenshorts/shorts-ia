#!/usr/bin/env python3
"""Reels del canal de truco en el Instagram de Proyecto Truco (aparte del de Boludatos).

Sube UN Short de truco3d/canal/cola.json por corrida: los que no son "largo", que ya salieron en YouTube
(publish_at de subidos.json ya pasó) y que no están en ig_subidos.json. Los partidos largos NO van a Instagram.
Texto: campo "instagram" de la cola (si no, el título + la descripción) + crédito de las cartas.

Token: "API con inicio de sesión de Instagram" (dura 60 días). Se carga UNA vez en el secreto IG_TOKEN_TRUCO;
este script lo renueva cada 7 días y guarda el nuevo cifrado en ig_token_truco.enc (clave "igtruco:" + YT_CLIENT_SECRET).
Sin token, avisa y no hace nada. Nunca toca el Instagram de Boludatos.
"""
import datetime as dt, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
C = Path(__file__).resolve().parent
API = "https://graph.instagram.com/v23.0"
ENC = C / "ig_token_truco.enc"
DONE = C / "ig_subidos.json"
CFG = json.loads((C / "config.json").read_text(encoding="utf-8"))


def http(url, data=None):
    if isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=300) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read().decode(errors="replace")[:300])


def _ssl(args, inp):
    return subprocess.run(["openssl", "enc", *args, "-aes-256-cbc", "-pbkdf2", "-a", "-A", "-pass", "env:K"],
                          input=inp, capture_output=True, text=True, check=True,
                          env={**os.environ, "K": "igtruco:" + os.environ["YT_CLIENT_SECRET"]}).stdout.strip()


def token(done):
    tok = None
    if ENC.exists():
        try:
            tok = _ssl(["-d"], ENC.read_text().strip() + "\n")
        except Exception:
            print("[ig] no pude leer ig_token_truco.enc: uso el secreto IG_TOKEN_TRUCO")
    tok = tok or os.environ.get("IG_TOKEN_TRUCO", "").strip()
    if not tok:
        return None
    hoy = dt.date.today().isoformat()
    ult = done.get("_token_renovado", "")
    if not ult or (dt.date.today() - dt.date.fromisoformat(ult)).days >= 7:
        try:
            new = http(f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={tok}")["access_token"]
            print(f"::add-mask::{new}")
            ENC.write_text(_ssl(["-salt"], new) + "\n")
            done["_token_renovado"] = hoy
            tok = new
            print("[ig] token renovado")
        except Exception as e:
            print(f"::warning::Instagram de truco: no se pudo renovar el token ({e})")
    return tok


def link(path):
    """Aloja el video como archivo de un release del repo (público) y devuelve el link directo."""
    repo = os.environ["GITHUB_REPOSITORY"]
    if subprocess.run(["gh", "release", "view", "ig-temp-truco", "-R", repo], capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", "ig-temp-truco", "-R", repo, "--title", "ig-temp-truco",
                        "--latest=false", "--notes", "Alojamiento temporal para Instagram (se borra solo)"], check=True)
    subprocess.run(["gh", "release", "upload", "ig-temp-truco", str(path), "-R", repo, "--clobber"], check=True)
    return f"https://github.com/{repo}/releases/download/ig-temp-truco/{path.name}"


def portada(k):
    """25/12: portada propia del Reel (truco3d/canal/miniaturas/<id>.jpg, la arma miniatura_short.py), si ya está en main."""
    url = f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/main/truco3d/canal/miniaturas/{k}.jpg"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30):
            return {"cover_url": url}
    except Exception:
        print(f"::warning::{k} sale en Instagram sin portada propia")
        return {}


def main():
    cola = json.loads((C / "cola.json").read_text(encoding="utf-8"))
    subidos = json.loads((C / "subidos.json").read_text(encoding="utf-8"))
    done = json.loads(DONE.read_text(encoding="utf-8")) if DONE.exists() else {}
    ahora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    pend = [x for x in cola if not x.get("largo") and x["id"] in subidos and x["id"] not in done
            and subidos[x["id"]].get("publish_at", "") <= ahora and (ROOT / x["archivo"]).exists()
            and done.get("_fallas", {}).get(x["id"], 0) < 3]
    if not pend:
        print("Instagram de truco: nada para subir"); return
    tok = token(done)
    DONE.write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not tok:
        print('::warning::Instagram de truco sin conectar: falta el secreto IG_TOKEN_TRUCO (ver truco3d/CANAL.md)'); return
    uid = http(f"{API}/me?fields=user_id,username&access_token={tok}")
    for x in pend[:int(os.environ.get("IG_POR_CORRIDA") or 2)]:
        subir(x, uid, tok, done, ahora)


def subir(x, uid, tok, done, ahora):
    texto = x.get("instagram") or f"{x['titulo']}\n\n{x.get('descripcion', '')}"
    cap = f"{texto}\n\n{CFG['credito_cartas']}"[:2150]
    video = ROOT / x["archivo"]
    print(f"[ig] subiendo {x['id']} a @{uid.get('username')}", flush=True)
    try:
        cid = http(f"{API}/{uid['user_id']}/media", {"media_type": "REELS", "video_url": link(video), "caption": cap, **portada(x["id"]),
                                                       "share_to_feed": "true", "access_token": tok})["id"]
        for _ in range(60):
            st = http(f"{API}/{cid}?fields=status_code,status&access_token={tok}")
            if st.get("status_code") == "FINISHED":
                break
            if st.get("status_code") == "ERROR":
                raise RuntimeError(f"Instagram rechazó el video: {st}")
            time.sleep(10)
        else:
            raise RuntimeError("Instagram no terminó de procesar el video en 10 minutos")
        res = http(f"{API}/{uid['user_id']}/media_publish", {"creation_id": cid, "access_token": tok})
        done[x["id"]] = {"ig_id": res.get("id"), "fecha": ahora}
        print(f"[ig] publicado {x['id']}: {res.get('id')}")
        com = x.get("instagram_comentario") or CFG.get("comentario_ig")
        if com and res.get("id"):   # comentario del propio perfil (necesita el permiso instagram_business_manage_comments)
            try:
                http(f"{API}/{res['id']}/comments", {"message": com, "access_token": tok})
                done[x["id"]]["comentado"] = True
                print("[ig] comentario puesto")
            except Exception as e:
                done[x["id"]]["comentado"] = False
                print(f"::warning::Instagram de truco: no pude comentar ({e})")
    except Exception as e:
        done.setdefault("_fallas", {})[x["id"]] = done.get("_fallas", {}).get(x["id"], 0) + 1
        print(f"::error::Instagram de truco: {x['id']} falló ({e})")
    finally:
        subprocess.run(["gh", "release", "delete-asset", "ig-temp-truco", video.name, "-R",
                        os.environ["GITHUB_REPOSITORY"], "-y"], capture_output=True)
        DONE.write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
