#!/usr/bin/env python3
"""Sube un largo horizontal a YouTube (22/12). Uso: subir_largo.py <video.mp4> <ficha.json>
Entra PRIVADO, pone la miniatura, espera que YouTube termine de procesarlo y ahí lo hace público.
No lo sube dos veces: si ya hay uno con ese título, sigue con ese. Deja el resultado en <carpeta de la ficha>/youtube.json"""
import json, sys, time
from pathlib import Path
from googleapiclient.http import MediaFileUpload
import generate as g
video, ficha = Path(sys.argv[1]), Path(sys.argv[2]); f = json.loads(ficha.read_text(encoding="utf-8")); yt = g.youtube_client()
ya = ficha.parent / "youtube.json"  # si ya se publicó, se sigue con ese id (aunque hayan cambiado el título): nunca se sube de nuevo
dup = [json.loads(ya.read_text(encoding="utf-8"))["id"]] if ya.exists() else g.recent_upload(yt, f["titulo"])
if dup:
    vid = dup[0]; print("Ya estaba subido:", vid)
else:
    req = yt.videos().insert(part="snippet,status", body={
        "snippet": {"title": f["titulo"], "description": f["descripcion"], "tags": f["tags"], "categoryId": f.get("categoria", "27"),
                    "defaultLanguage": "es", "defaultAudioLanguage": "es"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}},
        media_body=MediaFileUpload(str(video), chunksize=32 * 1024 * 1024, resumable=True))
    r = None
    while r is None:
        _, r = req.next_chunk(num_retries=5)
    vid = r["id"]; print("Subido (privado):", vid)
ch = yt.channels().list(part="snippet,status", mine=True).execute()["items"][0]
# longUploadsStatus: "allowed" = teléfono verificado; "eligible" = todavía falta verificarlo en youtube.com/verify
print("Canal:", ch["snippet"]["title"], ch["snippet"].get("customUrl"), ch["id"], "| verificación:", ch["status"].get("longUploadsStatus"), flush=True)
for n in range(int(f.get("reintentos_miniatura", 8))):
    try:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(ficha.parent / f["miniatura"]))).execute()
        mini = "ok"; break
    except Exception as e:
        mini = str(e)[:300]
        if "permissions" not in mini or not dup:
            break
        print("todavía no:", n + 1, flush=True); time.sleep(75)
print("Miniatura:", mini)
est = {}
for _ in range(50):
    it = yt.videos().list(part="status,processingDetails,contentDetails,snippet", id=vid).execute()["items"][0]
    est = {"subida": it["status"].get("uploadStatus"), "proceso": it.get("processingDetails", {}).get("processingStatus"), "dura": it["contentDetails"].get("duration")}
    if est["subida"] in ("failed", "rejected"):
        sys.exit(f"YouTube lo rechazó: {it['status']}")
    if est["proceso"] == "succeeded" or est["subida"] == "processed":
        break
    time.sleep(30)
else:
    sys.exit(f"No terminó de procesar, quedó PRIVADO: {vid} {est}")
if it["status"]["privacyStatus"] != "public":
    time.sleep(240)  # margen para que aparezca en HD
    yt.videos().update(part="status", body={"id": vid, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                                                                  "embeddable": True, "containsSyntheticMedia": False}}).execute()
    if f.get("comentario"):
        g.post_comment(yt, vid, {"question": f["comentario"]})
it = yt.videos().list(part="status,contentDetails", id=vid).execute()["items"][0]
out = {"id": vid, "url": f"https://youtu.be/{vid}", "privacidad": it["status"]["privacyStatus"], "calidad": it["contentDetails"].get("definition"), "dura": it["contentDetails"].get("duration"), "miniatura": mini}
print(out); (ficha.parent / "youtube.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
