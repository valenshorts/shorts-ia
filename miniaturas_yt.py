#!/usr/bin/env python3
"""Carga en YouTube las miniaturas de los Shorts (25/12). La corre miniaturas.yml.
Toma lo que está en done.json y tiene manual/miniaturas/<id>.jpg, y la pone cuando YouTube terminó de procesar el video
(antes no la toma). Registro: mini_yt.json (id → huella de la imagen; si la imagen cambia, se vuelve a cargar)."""
import hashlib, json, sys, time
from pathlib import Path
from googleapiclient.http import MediaFileUpload
import generate as g

ROOT = Path(__file__).resolve().parent
REG = ROOT / "mini_yt.json"
done = json.loads((ROOT / "done.json").read_text(encoding="utf-8"))
reg = json.loads(REG.read_text(encoding="utf-8")) if REG.exists() else {}
falta = {}
for k, v in done.items():
    f = ROOT / "manual" / "miniaturas" / f"{k}.jpg"
    if v.get("youtube_id") and f.exists():
        h = hashlib.sha1(f.read_bytes()).hexdigest()[:12] + ":" + v["youtube_id"]
        if reg.get(k) != h:
            falta[k] = (v["youtube_id"], f, h)
print("Faltan:", ", ".join(falta) or "ninguna")
yt, errores = g.youtube_client(), []
# control: "shortsAspectRatio" solo aparece si el Short tiene miniatura propia en vertical
ult = {done[k]["youtube_id"]: k for k in list(reg)[-20:] if k in done}
if ult:
    for it in yt.videos().list(part="snippet", id=",".join(ult)).execute().get("items", []):
        v = it["snippet"]["thumbnails"].get("shortsAspectRatio")
        print(f"control {ult[it['id']]}:", f"vertical {v.get('width')}x{v.get('height')}" if v else f"SIN vertical (tiene {list(it['snippet']['thumbnails'])})")
if not falta:
    sys.exit()
for vuelta in range(20):
    for k, (vid, f, h) in list(falta.items()):
        it = yt.videos().list(part="status,processingDetails", id=vid).execute().get("items")
        if not it:
            print(f"::warning::{k}: {vid} ya no está en YouTube"); del falta[k]; continue
        if it[0].get("processingDetails", {}).get("processingStatus") != "succeeded" and it[0]["status"].get("uploadStatus") != "processed":
            continue
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(f), mimetype="image/jpeg")).execute()
            time.sleep(4)
            th = yt.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]["thumbnails"]
            print(f"{k}: miniatura puesta en https://youtube.com/shorts/{vid} | tamaños: {list(th)}", flush=True)
            reg[k] = h
            REG.write_text(json.dumps(reg, indent=1), encoding="utf-8")
        except Exception as e:
            errores.append(f"{k}: {str(e)[:300]}")
        del falta[k]
    if not falta:
        break
    time.sleep(45)
if falta:
    print("Siguen procesándose (van en la próxima corrida):", ", ".join(falta))
if errores:
    sys.exit("::error::Miniaturas: " + " | ".join(errores))
